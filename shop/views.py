from django.contrib.auth import authenticate
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views import View
# Create your views here.
from shop.models import Category

#all categories
from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

from shop.models import Category, Product
from shop.forms import (
    RegisterForm,
    LoginForm,
    AddCategoryForm,
    AddProductForm,
    StockForm
)

from shop.decorator import admin_required


# -------------------- #
# CATEGORY VIEWS
# -------------------- #

class CategoryView(View):
    def get(self, request):
        c = Category.objects.all()
        context = {'categories': c}
        return render(request, 'categories.html', context)


# All products under specific category
class CategoryProducts(View):
    def get(self, request, i):
        c = Category.objects.get(id=i)
        context = {'category': c}
        return render(request, 'products.html', context)


# Single product detail
class CategoryDetail(View):
    def get(self, request, i):
        p = Product.objects.get(id=i)
        context = {'products': p}
        return render(request, 'details.html', context)


# -------------------- #
# AUTHENTICATION
# -------------------- #

class Register(View):
    def get(self, request):
        form_instance = RegisterForm()
        context = {'form': form_instance}
        return render(request, 'register.html', context)

    def post(self, request):
        form_instance = RegisterForm(request.POST)

        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:login')

        context = {'form': form_instance}
        return render(request, 'register.html', context)


class Login(View):
    def get(self, request):
        form_instance = LoginForm()
        context = {'form': form_instance}
        return render(request, 'login.html', context)

    def post(self, request):
        form_instance = LoginForm(request.POST)

        if form_instance.is_valid():
            data = form_instance.cleaned_data
            u = data['username']
            p = data['password']

            user = authenticate(username=u, password=p)

            if user:
                login(request, user)
                return redirect('shop:categories')
            else:
                messages.error(request, 'Invalid username or password')
                return redirect('shop:login')


class Logout(View):
    def get(self, request):
        logout(request)
        return redirect('shop:login')


# -------------------- #
# PRODUCT MANAGEMENT
# -------------------- #

class AddProduct(View):
    def get(self, request):
        form_instance = AddProductForm()
        context = {'form': form_instance}
        return render(request, 'addproducts.html', context)

    def post(self, request):
        form_instance = AddProductForm(request.POST, request.FILES)

        if form_instance.is_valid():
            form_instance.save()

        return redirect('shop:categories')


@method_decorator(login_required, name='dispatch')
@method_decorator(admin_required, name='dispatch')
class AddCategory(View):
    def get(self, request):
        form_instance = AddCategoryForm()
        context = {'form': form_instance}
        return render(request, 'addcategory.html', context)

    def post(self, request):
        form_instance = AddCategoryForm(request.POST, request.FILES)

        if form_instance.is_valid():
            form_instance.save()

        return redirect('shop:categories')


class Stock(View):
    def get(self, request, i):
        s = Product.objects.get(id=i)
        form_instance = StockForm(instance=s)
        context = {'form': form_instance}
        return render(request, 'stock.html', context)

    def post(self, request, i):
        s = Product.objects.get(id=i)
        form_instance = StockForm(request.POST, instance=s)

        if form_instance.is_valid():
            form_instance.save()

        return redirect('shop:categories')
