from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Book, UsedBook, Cart, UsedBookCart, Order, OrderItem, Wishlist


# ─── USER ─────────────────────────────────────────────────────
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display  = ('username', 'email', 'role', 'phone', 'is_active')
    list_filter   = ('role',)
    search_fields = ('username', 'email')
    fieldsets     = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone', 'address')}),
    )


# ─── CATEGORY ─────────────────────────────────────────────────
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ('category_name', 'description')
    search_fields = ('category_name',)


# ─── BOOK ─────────────────────────────────────────────────────
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display   = ('title', 'author', 'category', 'price', 'stock', 'created_at')
    list_filter    = ('category',)
    search_fields  = ('title', 'author')
    readonly_fields = ('created_at',)


# ─── USED BOOK ────────────────────────────────────────────────
@admin.register(UsedBook)
class UsedBookAdmin(admin.ModelAdmin):
    list_display  = ('title', 'seller', 'price', 'condition', 'status', 'created_at')
    list_filter   = ('status', 'condition')
    search_fields = ('title', 'seller__username')
    readonly_fields = ('created_at',)


# ─── CART ─────────────────────────────────────────────────────
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'quantity', 'added_at')


# ─── USED BOOK CART ───────────────────────────────────────────
@admin.register(UsedBookCart)
class UsedBookCartAdmin(admin.ModelAdmin):
    list_display = ('user', 'used_book', 'added_at')


# ─── ORDER ITEMS INLINE ───────────────────────────────────────
class OrderItemInline(admin.TabularInline):
    model       = OrderItem
    extra       = 0
    readonly_fields = ('book', 'quantity', 'price')


# ─── ORDER ────────────────────────────────────────────────────
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display    = ('id', 'user', 'total_amount', 'order_status', 'order_date')
    list_filter     = ('order_status',)
    search_fields   = ('user__username',)
    readonly_fields = ('order_date', 'total_amount', 'user', 'shipping_address')
    inlines         = [OrderItemInline]


# ─── WISHLIST ─────────────────────────────────────────────────
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'added_at')