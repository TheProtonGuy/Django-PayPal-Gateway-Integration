from django.urls import path
from . import views

urlpatterns = [
    path('', views.products, name='products'),
    path('detail/<int:product_id>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:product_id>/', views.add_product_to_cart, name='add_product_to_cart'),
    path('cart/remove/', views.remove_item_from_cart, name='remove_item_from_cart'),
    
    path('transactions/', views.transactions, name='transactions'),
    path('checkout/success/<str:payment_id>/', views.payment_success, name='payment_success'),


    path('checkout/order/', views.create_paypal_order, name='create_paypal_order'),
    path('checkout/order/capture/', views.capture_paypal_order, name='capture_paypal_order'),

]