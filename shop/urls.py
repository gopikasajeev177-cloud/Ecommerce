"""
URL configuration for ecommerce project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf.urls.static import static
from django.conf import settings
from shop import views
app_name='shop'
urlpatterns = [
    path('',views.CategoryView.as_view(),name="categories"),
    path('products/<int:i>',views.CategoryProducts.as_view(),name="products"),
    path('details/<int:i>', views.CategoryDetail.as_view(), name="details"),
    path('register',views.Register.as_view(),name="register"),
    path('login', views.Login.as_view(), name="login"),
    path('logout', views.Logout.as_view(), name="logout"),
    path('addcategory',views.AddCategory.as_view(),name='addcategory'),
    path('addproducts',views.AddProduct.as_view(),name="addproducts"),
    path('stock/<int:i>',views.Stock.as_view(),name='stock')

]
