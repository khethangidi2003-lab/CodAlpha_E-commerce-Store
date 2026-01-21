from django.urls import path
from .views import product_list, add_to_cart, cart_detail, checkout, register

urlpatterns = [
    path('', product_list, name='product_list'),
    path('add/<int:pk>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart_detail, name='cart_detail'),
    path('checkout/', checkout, name='checkout'),

    # 🔐 Register
    path('register/', register, name='register'),
]