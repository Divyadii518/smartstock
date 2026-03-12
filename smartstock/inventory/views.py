from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages


from .models import Product, Purchase
from .forms import ProductForm, PurchaseForm
from .forms import ForgotPasswordForm


# ✅ Helper function: check if user is admin/superuser
def is_admin(user):
    return user.is_superuser or user.is_staff


# ✅ Custom login/logout views
class CustomLoginView(LoginView):
    template_name = 'inventory/login.html'


class CustomLogoutView(LogoutView):
    next_page = 'login'  # Redirect to login after logout


# ✅ Register view
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'inventory/register.html', {'form': form})


# ✅ Dashboard view
@login_required
def dashboard(request):
    return render(request, 'inventory/dashboard.html')


# ✅ Add Product (only admin/superuser)
@user_passes_test(is_admin, login_url='dashboard')
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully.')
            return redirect('dashboard')
    else:
        form = ProductForm()
    return render(request, 'inventory/add_product.html', {'form': form})



@login_required
def purchase_product(request):
    from django.db.models import F  # (optional if we later do atomic updates)

    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        if form.is_valid():
            product = form.cleaned_data['product']
            quantity_requested = form.cleaned_data['quantity']

            if product.quantity >= quantity_requested:
                product.quantity -= quantity_requested
                product.save()

                total_price = product.price * quantity_requested
                Purchase.objects.create(
                    user=request.user,
                    product=product,
                    quantity=quantity_requested,
                    total_price=total_price
                )

                messages.success(request, f"Purchased {quantity_requested} × {product.name}.")
                return redirect('purchase_list')
            else:
                messages.error(
                    request,
                    f"Product not available. Only {product.quantity} units of {product.name} in stock."
                )
        else:
            messages.error(request, "Invalid form submission.")
    else:
        form = PurchaseForm()

    # 👇 Pass all products so stock info can be shown
    products = Product.objects.all()

    return render(request, 'inventory/purchase_product.html', {
        'form': form,
        'products': products
    })


# ✅ Purchase List (history)
@login_required
def purchase_list(request):
    purchases = Purchase.objects.filter(user=request.user).order_by('-purchased_at')
    return render(request, 'inventory/purchase_list.html', {'purchases': purchases})


# ✅ Product List (only admin/superuser)
@user_passes_test(is_admin, login_url='dashboard')
def product_list(request):
    products = Product.objects.all()

    # Calculate total price for each product and add as attribute
    for product in products:
        product.total = product.price * product.quantity

    # Calculate total value
    total_value = sum(product.total for product in products)

    return render(request, 'inventory/product_list.html', {
        'products': products,
        'total_value': total_value
    })


# ✅ Edit Product (only admin/superuser)
@user_passes_test(is_admin, login_url='dashboard')
def edit_product(request, product_id):
    product = Product.objects.get(id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully.')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'inventory/edit_product.html', {'form': form, 'product': product})


# ✅ Delete Product (only admin/superuser)
@user_passes_test(is_admin, login_url='dashboard')
def delete_product(request, product_id):
    product = Product.objects.get(id=product_id)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully.')
        return redirect('product_list')
    return render(request, 'inventory/confirm_delete.html', {'product': product})

def forgot_password(request):
    if request.method == "POST":
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            confirm_password = form.cleaned_data['confirm_password']

            if new_password != confirm_password:
                messages.error(request, "Passwords do not match!")
                return redirect('forgot_password')

            # Here: for demo, assume logged-in user resets password.
            # OR you can select a user by username/email for real use.
            user = request.user  

            if user.is_authenticated:
                user.set_password(new_password)
                user.save()
                messages.success(request, "Password updated successfully. Please log in again.")
                return redirect('login')
            else:
                messages.error(request, "You must be logged in to change password directly.")
    else:
        form = ForgotPasswordForm()

    return render(request, "inventory/forgot_password.html")
