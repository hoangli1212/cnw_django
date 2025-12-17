from django.contrib import admin
from django.urls import path,include
from . import views
urlpatterns = [
    path('', views.home, name="home"),
    path('cart/', views.cart, name="cart"),
    path('checkout/', views.checkout, name="checkout"),        
    path('update_item/', views.updateItem, name="update_item"),
    path('register/', views.register, name="register"),        
    path('login/', views.loginPage, name="login"),        
    path('logout/', views.logoutPage, name="logout"),        
    path('search/', views.search, name="search"),        
    path('category/', views.category, name="category"),        
    path('detail/<slug:slug>/', views.detail, name='detail'),  # Đảm bảo có pattern này
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),

]
