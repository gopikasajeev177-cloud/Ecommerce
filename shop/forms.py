from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms
class RegisterForm(UserCreationForm):
    class Meta:
        model=User
        fields=['username','password1','password2','email','first_name','last_name']

class LoginForm(forms.Form):
    username=forms.CharField()
    password=forms.CharField(widget=forms.PasswordInput)

from shop.models import Category
class AddCategoryForm(forms.ModelForm):
    class Meta:
       model=Category
       fields="__all__"
from shop.models import Product
class AddProductForm(forms.ModelForm):
    class Meta:
        model=Product
        fields=['name','description','image','price','stock','category']

class StockForm(forms.ModelForm):
    class Meta:
        model=Product
        fields=['stock']