from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View
# Create your views here.
import uuid
from shop.models import Product
from cart.models import Cart
from cart.models import OrderItem
# to add items to cart table

@method_decorator(login_required,name='dispatch')
class AddtoCart(View):
    def get(self,request,i):
        p=Product.objects.get(id=i) #product
        u=request.user   #current logged user
        try:
            c=Cart.objects.get(user=u,product=p)    #check whether that product is already placed into cart table by the user if yes
            c.quantity+=1                           # increments quantity by 1
            c.save()
        except: # else if product does not exist
            c=Cart.objects.create(user=u,product=p,quantity=1)   #creates new record with quantity 1
            c.save()
        return redirect('cart:cartview')

@method_decorator(login_required,name='dispatch')
class QuantityMinus(View):
    def get(self,request,i):
        try:
          c=Cart.objects.get(id=i)
          if c.quantity>1:
            c.quantity-=1
            c.save()
          else:
              c.delete()
        except:
            pass
        return redirect('cart:cartview')

# to display cart items selected by the current user
@method_decorator(login_required,name='dispatch')
class CartView(View):
    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)
        total=0
        for i in c:
            total+=i.subtotal()
        context={'cart':c,'total':total}
        return render(request,'cart.html',context)
@method_decorator(login_required,name='dispatch')
class CartRemove(View):
    def get(self,request,i):
        c=Cart.objects.get(id=i)
        c.delete()
        return redirect('cart:cartview')
import razorpay
from cart.forms import OrderForm
# Shows the checkout form
#
# Creates an order
#
# Calculates total price from cart
#
# Handles Online payment (Razorpay) and Cash on Delivery (COD)
@method_decorator(login_required,name='dispatch')
class Checkout(View):         #    Used for online payment ,Form to collect order details (address, payment method, etc.)
    def get(self,request):      #Creates an empty OrderForm ,Sends it to checkout.html ,User sees the checkout page and fills the form
        form_instance=OrderForm()
        context={'form':form_instance}
        return render(request,'checkout.html',context)
    def post(self,request):
        print(request.POST)        #Gets all submitted form data ,Creates form instance with submitted data
        form_instance=OrderForm(request.POST)
        if form_instance.is_valid():    #Ensures all required fields are filled correctly
            o=form_instance.save(commit=False)    #commit=False → lets you modify data before saving,Assigns the logged-in user to the order
            u=request.user  #user is added
            o.user=u
            #order amount
            c=Cart.objects.filter(user=u)     #Gets all cart items for the user,Adds up the subtotal of each cart item
            total=0
            for i in c:
                total+=i.subtotal()
            print(total)
            o.amount=int(total)  #Saves total amount in order, Saves the order in database
            o.save()
            if(o.payment_method=="ONLINE"):
                # razorpay client connection set
                client=razorpay.Client(auth=('rzp_test_S68SkKhFenRifI','KdFy8CgghxwtyvmXeFUpdyce'))   #Connects Django with Razorpay
                print(client)


                # place order
                response_payment=client.order.create(dict(amount=o.amount*100,currency='INR')) #Razorpay expects amount in paise, so multiply by 100,Creates a payment order in Razorpay
                print(response_payment)
                id=response_payment['id']
                o.order_id=id
                o.save()      #aves Razorpay order ID in your database
                context={'payment':response_payment}
                return render(request, 'payment.html', context)

            else:
                id=uuid.uuid4().hex[:14]  #manually crates orderid     #Else: Cash on Delivery (COD),Generate Manual Order ID
                o.order_id='order_COD'+id
                o.is_ordered=True           #Creates a random order ID,Marks order as confirmed
                o.save()
                  #Each cart item becomes an OrderItem Product stock is reduced 1️⃣1️⃣ Clear Cart After Order

                    #Deletes all cart items after successful order
                for i in c:
                    item=OrderItem.objects.create(order=o,product=i.product,quantity=i.quantity)
                    item.save()
                    item.product.stock -= i.quantity
                    item.product.save()

                c.delete()
                return render(request,'payment.html')
# Checkout Page
#    ↓
# Form Submitted
#    ↓
# Validate Form
#    ↓
# Calculate Cart Total
#    ↓
# Create Order
#    ↓
# ONLINE → Razorpay Payment
# COD → Confirm Order
#    ↓
# Reduce Stock
#    ↓
# Clear Cart
#    ↓
# Order Completed

from cart.models import Order
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
# Razorpay sends payment data from outside your site
#
# Django blocks it by default (CSRF protection)
#
# csrf_exempt allows Razorpay to send POST data
@method_decorator(login_required,name='dispatch')
@method_decorator(csrf_exempt,name='dispatch')
class PaymentSuccess(View):
    def post(self,request,i):        #This method runs after successful online payment ,i → username passed in the URL
        u=User.objects.get(username=i)
        login(request,u)              #Finds user using username ,Logs the user into the session ,Needed because Razorpay response is not from browser directly
        print(request.POST)
        id=request.POST['razorpay_order_id']   #Razorpay sends payment data in POST ,Extracts the Razorpay order ID
        o=Order.objects.get(order_id=id)
        o.is_ordered=True                  #Finds the order using Razorpay order ID ,Marks order as successfully placed
        o.save()
        c=Cart.objects.filter(user=request.user)    #Fetches all cart items for the logged-in user

        for i in c:    #Each cart item becomes an OrderItem ,Links product and quantity to the order
            item = OrderItem.objects.create(order=o, product=i.product, quantity=i.quantity)
            item.save()
            item.product.stock-=i.quantity      #Reduces available stock after purchase
            item.product.save()

        c.delete()   #Deletes all cart items after order completion

        return render(request,'paymentsuccess.html')
# Online Payment Done
#      ↓
# Razorpay sends POST data
#      ↓
# User logged in
#      ↓
# Order marked as completed
#      ↓
# Cart items → Order items
#      ↓
# Stock reduced
#      ↓
# Cart cleared
#      ↓
# Success page shown

# #Handles Razorpay success response
#
# Confirms order
# 
# Moves cart items to order
#
# Clears cart
#
# Shows success page

# This view displays all completed orders of the logged-in user.
#Shows all completed orders for logged-in user
@method_decorator(login_required,name='dispatch')
class OrderSummary(View):
    def get(self,request):    #Runs when user opens Order Summary / My Orders page
        u=request.user    #Gets the logged-in user ,Fetches only successful orders
        o=Order.objects.filter(user=u,is_ordered=True) #order placed by current user
        context={'orders':o}
        return render(request,'ordersummary.html',context)    #Sends order list to template ,Displays all orders of the user