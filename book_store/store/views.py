from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, BookForm, CategoryForm, UsedBookForm
from .models import User, Book, UsedBook, Category, Cart, UsedBookCart, Order, OrderItem, Wishlist


# ─── REGISTER ─────────────────────────────────────────────────
def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'customer'
            user.save()
            messages.success(request, 'Account created! Please login.')
            return redirect('login')
    return render(request, 'store/register.html', {'form': form})


# ─── LOGIN ────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user     = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if user.is_admin():
                    return redirect('admin_dashboard')
                else:
                    return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
    return render(request, 'store/login.html', {'form': form})


# ─── LOGOUT ───────────────────────────────────────────────────
def logout_view(request):
    logout(request)
    return redirect('login')


# ─── HOME ─────────────────────────────────────────────────────
@login_required
def home_view(request):
    if request.user.is_admin():
        return redirect('admin_dashboard')
    books      = Book.objects.filter(stock__gt=0)
    categories = Category.objects.all()
    category_id = request.GET.get('category')
    search      = request.GET.get('search')
    if category_id:
        books = books.filter(category_id=category_id)
    if search:
        books = books.filter(title__icontains=search) | books.filter(author__icontains=search)
    cart_count = Cart.objects.filter(user=request.user).count()
    wishlist_ids = Wishlist.objects.filter(user=request.user).values_list('book_id', flat=True)
    return render(request, 'store/home.html', {
        'books'       : books,
        'categories'  : categories,
        'cart_count'  : cart_count,
        'wishlist_ids': wishlist_ids,
    })


# ─── ADMIN DASHBOARD ──────────────────────────────────────────
@login_required
def admin_dashboard_view(request):
    if not request.user.is_admin():
        return redirect('home')
    total_books      = Book.objects.count()
    total_orders     = Order.objects.count()
    pending_orders   = Order.objects.filter(order_status='Pending').count()
    pending_usedbooks = UsedBook.objects.filter(status='Pending').count()
    total_users      = User.objects.filter(role='customer').count()
    recent_orders    = Order.objects.order_by('-order_date')[:5]
    return render(request, 'store/admin_dashboard.html', {
        'total_books'      : total_books,
        'total_orders'     : total_orders,
        'pending_orders'   : pending_orders,
        'pending_usedbooks': pending_usedbooks,
        'total_users'      : total_users,
        'recent_orders'    : recent_orders,
    })

# ─── BOOK DETAIL ──────────────────────────────────────────────
@login_required
def book_detail_view(request, pk):
    book       = get_object_or_404(Book, pk=pk)
    cart_count = Cart.objects.filter(user=request.user).count()
    in_wishlist = Wishlist.objects.filter(user=request.user, book=book).exists()
    return render(request, 'store/book_detail.html', {
        'book'       : book,
        'cart_count' : cart_count,
        'in_wishlist': in_wishlist,
    })


# ─── WISHLIST TOGGLE ──────────────────────────────────────────
@login_required
def toggle_wishlist_view(request, pk):
    book = get_object_or_404(Book, pk=pk)
    obj, created = Wishlist.objects.get_or_create(user=request.user, book=book)
    if not created:
        obj.delete()
        messages.success(request, f'"{book.title}" removed from wishlist.')
    else:
        messages.success(request, f'"{book.title}" added to wishlist.')
    return redirect('book_detail', pk=pk)


# ─── WISHLIST PAGE ────────────────────────────────────────────
@login_required
def wishlist_view(request):
    wishlist   = Wishlist.objects.filter(user=request.user)
    cart_count = Cart.objects.filter(user=request.user).count()
    return render(request, 'store/wishlist.html', {
        'wishlist'  : wishlist,
        'cart_count': cart_count,
    })


# ─── ADD TO CART ──────────────────────────────────────────────
@login_required
def add_to_cart_view(request, pk):
    book = get_object_or_404(Book, pk=pk)
    cart_item, created = Cart.objects.get_or_create(user=request.user, book=book)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'"{book.title}" added to cart!')
    return redirect('cart')


# ─── CART ─────────────────────────────────────────────────────
@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total      = sum(item.get_total() for item in cart_items)
    cart_count = cart_items.count()
    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total'     : total,
        'cart_count': cart_count,
    })


# ─── UPDATE CART ──────────────────────────────────────────────
@login_required
def update_cart_view(request, pk):
    cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
    action    = request.POST.get('action')
    if action == 'increase':
        if cart_item.quantity < cart_item.book.stock:
            cart_item.quantity += 1
            cart_item.save()
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    return redirect('cart')


# ─── REMOVE FROM CART ─────────────────────────────────────────
@login_required
def remove_from_cart_view(request, pk):
    cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


# ─── CHECKOUT ─────────────────────────────────────────────────
@login_required
def checkout_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('cart')
    total = sum(item.get_total() for item in cart_items)
    if request.method == 'POST':
        shipping_address = request.POST.get('shipping_address')
        if not shipping_address:
            messages.error(request, 'Please enter a shipping address.')
            return redirect('checkout')
        # Create order
        order = Order.objects.create(
            user             = request.user,
            total_amount     = total,
            shipping_address = shipping_address,
            order_status     = 'Pending',
        )
        # Create order items & reduce stock
        for item in cart_items:
            OrderItem.objects.create(
                order    = order,
                book     = item.book,
                quantity = item.quantity,
                price    = item.book.price,
            )
            item.book.stock -= item.quantity
            item.book.save()
        # Clear cart
        cart_items.delete()
        messages.success(request, f'Order #{order.id} placed successfully!')
        return redirect('my_orders')
    cart_count = cart_items.count()
    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total'     : total,
        'cart_count': cart_count,
    })


# ─── MY ORDERS ────────────────────────────────────────────────
@login_required
def my_orders_view(request):
    orders     = Order.objects.filter(user=request.user).order_by('-order_date')
    cart_count = Cart.objects.filter(user=request.user).count()
    return render(request, 'store/my_orders.html', {
        'orders'    : orders,
        'cart_count': cart_count,
    })


# ─── USED BOOKS MARKETPLACE ───────────────────────────────────
@login_required
def used_books_view(request):
    used_books = UsedBook.objects.filter(status='Approved')
    cart_count = Cart.objects.filter(user=request.user).count()
    return render(request, 'store/used_books.html', {
        'used_books': used_books,
        'cart_count': cart_count,
    })


# ─── SELL USED BOOK ───────────────────────────────────────────
@login_required
def sell_used_book_view(request):
    form = UsedBookForm()
    if request.method == 'POST':
        form = UsedBookForm(request.POST, request.FILES)
        if form.is_valid():
            used_book = form.save(commit=False)
            used_book.seller = request.user
            used_book.status = 'Pending'
            used_book.save()
            messages.success(request, 'Book listed! Waiting for admin approval.')
            return redirect('my_used_books')
    cart_count = Cart.objects.filter(user=request.user).count()
    return render(request, 'store/sell_used_book.html', {
        'form'      : form,
        'cart_count': cart_count,
    })


# ─── MY USED BOOK LISTINGS ────────────────────────────────────
@login_required
def my_used_books_view(request):
    my_books   = UsedBook.objects.filter(seller=request.user).order_by('-created_at')
    cart_count = Cart.objects.filter(user=request.user).count()
    return render(request, 'store/my_used_books.html', {
        'my_books'  : my_books,
        'cart_count': cart_count,
    })


# ─── DELETE MY USED BOOK LISTING ──────────────────────────────
@login_required
def delete_used_book_view(request, pk):
    book = get_object_or_404(UsedBook, pk=pk, seller=request.user)
    if book.status == 'Pending':
        book.delete()
        messages.success(request, 'Listing deleted.')
    else:
        messages.error(request, 'Cannot delete an approved or sold listing.')
    return redirect('my_used_books')

# ─── ADMIN: MANAGE BOOKS ──────────────────────────────────────
@login_required
def admin_books_view(request):
    if not request.user.is_admin():
        return redirect('home')
    books = Book.objects.all().order_by('-created_at')
    return render(request, 'store/admin_books.html', {'books': books})


@login_required
def admin_add_book_view(request):
    if not request.user.is_admin():
        return redirect('home')
    form = BookForm()
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.added_by = request.user
            book.save()
            messages.success(request, 'Book added successfully!')
            return redirect('admin_books')
    return render(request, 'store/admin_book_form.html', {
        'form': form, 'title': 'Add Book'
    })


@login_required
def admin_edit_book_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(instance=book)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully!')
            return redirect('admin_books')
    return render(request, 'store/admin_book_form.html', {
        'form': form, 'title': 'Edit Book'
    })


@login_required
def admin_delete_book_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    book = get_object_or_404(Book, pk=pk)
    book.delete()
    messages.success(request, 'Book deleted.')
    return redirect('admin_books')


# ─── ADMIN: MANAGE CATEGORIES ─────────────────────────────────
@login_required
def admin_categories_view(request):
    if not request.user.is_admin():
        return redirect('home')
    categories = Category.objects.all()
    form       = CategoryForm()
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('admin_categories')
    return render(request, 'store/admin_categories.html', {
        'categories': categories,
        'form'      : form,
    })


@login_required
def admin_edit_category_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    category = get_object_or_404(Category, pk=pk)
    form     = CategoryForm(instance=category)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated!')
            return redirect('admin_categories')
    return render(request, 'store/admin_category_form.html', {
        'form': form, 'title': 'Edit Category'
    })


@login_required
def admin_delete_category_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    messages.success(request, 'Category deleted.')
    return redirect('admin_categories')


# ─── ADMIN: MANAGE ORDERS ─────────────────────────────────────
@login_required
def admin_orders_view(request):
    if not request.user.is_admin():
        return redirect('home')
    orders = Order.objects.all().order_by('-order_date')
    return render(request, 'store/admin_orders.html', {'orders': orders})


@login_required
def admin_order_detail_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        order.order_status = status
        order.save()
        messages.success(request, f'Order #{order.id} updated to {status}.')
        return redirect('admin_orders')
    return render(request, 'store/admin_order_detail.html', {'order': order})


# ─── ADMIN: MANAGE USED BOOKS ─────────────────────────────────
@login_required
def admin_used_books_view(request):
    if not request.user.is_admin():
        return redirect('home')
    used_books = UsedBook.objects.all().order_by('-created_at')
    return render(request, 'store/admin_used_books.html', {
        'used_books': used_books
    })


@login_required
def admin_approve_used_book_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    book = get_object_or_404(UsedBook, pk=pk)
    book.status = 'Approved'
    book.save()
    messages.success(request, f'"{book.title}" has been approved!')
    return redirect('admin_used_books')


@login_required
def admin_reject_used_book_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    book = get_object_or_404(UsedBook, pk=pk)
    book.status = 'Rejected'
    book.save()
    messages.success(request, f'"{book.title}" has been rejected.')
    return redirect('admin_used_books')


# ─── ADMIN: MANAGE USERS ──────────────────────────────────────
@login_required
def admin_users_view(request):
    if not request.user.is_admin():
        return redirect('home')
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'store/admin_users.html', {'users': users})


@login_required
def admin_toggle_user_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    user = get_object_or_404(User, pk=pk)
    if user != request.user:
        user.is_active = not user.is_active
        user.save()
        status = 'activated' if user.is_active else 'deactivated'
        messages.success(request, f'User "{user.username}" {status}.')
    return redirect('admin_users')