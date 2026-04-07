from django.db import models
from django.contrib.auth.models import AbstractUser


# ─── 1. USER ──────────────────────────────────────────────────
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin',    'Admin'),
        ('customer', 'Customer'),
    )
    phone   = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    role    = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')

    def __str__(self):
        return f"{self.username} ({self.role})"

    def is_admin(self):
        return self.role == 'admin' or self.is_superuser


# ─── 2. CATEGORY ──────────────────────────────────────────────
class Category(models.Model):
    category_name = models.CharField(max_length=100)
    description   = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.category_name


# ─── 3. BOOK (added by admin) ─────────────────────────────────
class Book(models.Model):
    title       = models.CharField(max_length=150)
    author      = models.CharField(max_length=100)
    publisher   = models.CharField(max_length=100, blank=True, null=True)
    price       = models.DecimalField(max_digits=8, decimal_places=2)
    stock       = models.IntegerField(default=0)
    category    = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    description = models.TextField(blank=True, null=True)
    cover_image = models.ImageField(upload_to='books/', blank=True, null=True)
    added_by    = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ─── 4. USED BOOK (listed by customer) ────────────────────────
class UsedBook(models.Model):
    CONDITION_CHOICES = (
        ('New',  'New'),
        ('Good', 'Good'),
        ('Old',  'Old'),
    )
    STATUS_CHOICES = (
        ('Pending',  'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Sold',     'Sold'),
    )
    seller      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='used_books')
    title       = models.CharField(max_length=150)
    author      = models.CharField(max_length=100)
    price       = models.DecimalField(max_digits=8, decimal_places=2)
    condition   = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='Good')
    description = models.TextField(blank=True, null=True)
    image       = models.ImageField(upload_to='used_books/', blank=True, null=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — {self.seller.username} ({self.status})"


# ─── 5. CART (new books) ──────────────────────────────────────
class Cart(models.Model):
    user     = models.ForeignKey(User, on_delete=models.CASCADE)
    book     = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.book.title}"

    def get_total(self):
        return self.book.price * self.quantity


# ─── 6. USED BOOK CART ────────────────────────────────────────
class UsedBookCart(models.Model):
    user      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='used_cart')
    used_book = models.ForeignKey(UsedBook, on_delete=models.CASCADE)
    added_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.used_book.title}"

    def get_total(self):
        return self.used_book.price


# ─── 7. ORDER ─────────────────────────────────────────────────
class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending',   'Pending'),
        ('Packed',    'Packed'),
        ('Shipped',   'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )
    user             = models.ForeignKey(User, on_delete=models.CASCADE)
    order_date       = models.DateTimeField(auto_now_add=True)
    total_amount     = models.DecimalField(max_digits=10, decimal_places=2)
    order_status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    shipping_address = models.TextField()

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


# ─── 8. ORDER ITEMS ───────────────────────────────────────────
class OrderItem(models.Model):
    order    = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book     = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price    = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.book.title} × {self.quantity}"

    def get_total(self):
        return self.price * self.quantity


# ─── 9. WISHLIST ──────────────────────────────────────────────
class Wishlist(models.Model):
    user     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    book     = models.ForeignKey(Book, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'book')

    def __str__(self):
        return f"{self.user.username} ♥ {self.book.title}"