from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),

    # User
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Cart
    path('cart/', views.cart_page, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('increase/<int:cart_id>/', views.increase_quantity, name='increase'),
    path('decrease/<int:cart_id>/', views.decrease_quantity, name='decrease'),

    # Payment
    path('payment/<int:cart_id>/', views.payment_page, name='payment'),
    path('confirm-payment/<int:cart_id>/', views.confirm_payment, name='confirm_payment'),
    path('payment-success/<int:purchase_id>/', views.payment_success, name='payment_success'),

    # Invoice (⭐ missing earlier – now added)
    path('invoice/<int:purchase_id>/', views.download_invoice, name='download_invoice'),


    # History
    path('history/', views.purchase_history, name='history'),
    path('buy-all/', views.buy_all, name='buy_all'),
    path('payment-all/', views.payment_all, name='payment_all'),
    path('confirm-all-payment/', views.confirm_all_payment, name='confirm_all_payment'),



]

