from django.urls import path
from . import views

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────
    path('register/', views.register_view, name='register'),
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),

    # ── Customer ──────────────────────────────────────────────
    path('',                           views.home_view,             name='home'),
    path('book/<int:pk>/',             views.book_detail_view,      name='book_detail'),
    path('wishlist/',                  views.wishlist_view,          name='wishlist'),
    path('wishlist/toggle/<int:pk>/',  views.toggle_wishlist_view,  name='toggle_wishlist'),
    path('cart/',                      views.cart_view,             name='cart'),
    path('cart/add/<int:pk>/',         views.add_to_cart_view,      name='add_to_cart'),
    path('cart/update/<int:pk>/',      views.update_cart_view,      name='update_cart'),
    path('cart/remove/<int:pk>/',      views.remove_from_cart_view, name='remove_from_cart'),
    path('checkout/',                  views.checkout_view,         name='checkout'),
    path('my-orders/',                 views.my_orders_view,        name='my_orders'),
    path('used-books/',                views.used_books_view,       name='used_books'),
    path('used-books/sell/',           views.sell_used_book_view,   name='sell_used_book'),
    path('used-books/my-listings/',    views.my_used_books_view,    name='my_used_books'),
    path('used-books/delete/<int:pk>/',views.delete_used_book_view, name='delete_used_book'),

    # ── Admin ─────────────────────────────────────────────────
    path('dashboard/',                          views.admin_dashboard_view,       name='admin_dashboard'),

    # Books
    path('dashboard/books/',                    views.admin_books_view,           name='admin_books'),
    path('dashboard/books/add/',                views.admin_add_book_view,        name='admin_add_book'),
    path('dashboard/books/edit/<int:pk>/',      views.admin_edit_book_view,       name='admin_edit_book'),
    path('dashboard/books/delete/<int:pk>/',    views.admin_delete_book_view,     name='admin_delete_book'),

    # Categories
    path('dashboard/categories/',               views.admin_categories_view,      name='admin_categories'),
    path('dashboard/categories/edit/<int:pk>/', views.admin_edit_category_view,   name='admin_edit_category'),
    path('dashboard/categories/delete/<int:pk>/',views.admin_delete_category_view,name='admin_delete_category'),

    # Orders
    path('dashboard/orders/',                   views.admin_orders_view,          name='admin_orders'),
    path('dashboard/orders/<int:pk>/',          views.admin_order_detail_view,    name='admin_order_detail'),

    # Used Books
    path('dashboard/used-books/',               views.admin_used_books_view,      name='admin_used_books'),
    path('dashboard/used-books/approve/<int:pk>/',views.admin_approve_used_book_view,name='admin_approve_used_book'),
    path('dashboard/used-books/reject/<int:pk>/', views.admin_reject_used_book_view, name='admin_reject_used_book'),

    # Users
    path('dashboard/users/',                    views.admin_users_view,           name='admin_users'),
    path('dashboard/users/toggle/<int:pk>/',    views.admin_toggle_user_view,     name='admin_toggle_user'),
]