from django.contrib.auth import views as auth_views
from django.urls import path
from . import views 

from .views import (
    CustomLoginView,
    CustomLogoutView,
    register,
    dashboard,
    add_product,
    edit_product,
    delete_product,
    product_list,
    purchase_product,
    purchase_list,
)

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('register/', register, name='register'),
    path('', dashboard, name='dashboard'),

    # ✅ Product URLs
    path('products/', product_list, name='product_list'),
    path('products/add/', add_product, name='add_product'),
    path('products/<int:product_id>/edit/', edit_product, name='product_edit'),
    path('products/<int:product_id>/delete/', delete_product, name='product_delete'),

    # ✅ Purchase URLs
    path('purchase/', purchase_product, name='purchase_product'),
    path('purchases/', purchase_list, name='purchase_list'),

    path('forgot-password/', views.forgot_password, name='forgot_password'),
]


