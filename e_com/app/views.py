from django.shortcuts import render,redirect,HttpResponse
from django.views import View
from .models import Customer , Product , Cart , OrderPlaced,Directbuy
from .forms import CustomerRegistraionForm,CustomerProfilefForm
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
import os
import razorpay
from django.views.decorators.csrf import csrf_exempt



class ProductView(View):
    def get(self,request):
        mobiles=Product.objects.filter(category='M')
        laptops=Product.objects.filter(category='L')
        topwears=Product.objects.filter(category='TW')
        bottomwears=Product.objects.filter(category='BW')
        return render (request ,'app/home.html',{'mobiles':mobiles,'laptops':laptops,'topwears':topwears,'bottomwears':bottomwears})

class ProductDetailView(View):
    def get(self,request,pk):
        product=Product.objects.get(pk=pk)
        item_already_in_cart = False
        if request.user.is_authenticated:
            item_already_in_cart = Cart.objects.filter(Q(product=product.id) & Q(user=request.user)).exists()
        return render(request,'app/productdetail.html',{'product':product,'item_already_in_cart':item_already_in_cart})

@login_required
def add_to_cart(request):
    user=request.user
    product_id=request.GET.get('prod_id')
    product=Product.objects.get(id=product_id)
    Cart(user=user,product=product).save()
    return redirect('/cart')

@login_required
def show_cart(request):
    if request.user.is_authenticated:
        user= request.user
        cart=Cart.objects.filter(user=user)
        amount=0.0
        shiping_amount=70
        total_amount=0.0
        cart_product=[p for p in Cart.objects.all() if p.user==user]
        if cart_product:
            for p in cart_product:
                tempamount=(p.quantity * p.product.discounted_price)
                amount += tempamount
                total_amount= amount + shiping_amount
            return render(request,'app/addtocart.html',{'carts':cart, 'total_amount':total_amount , 'amount':amount})
        else:
            return render(request, 'app/emptycart.html')

@login_required
def plus_cart(request):
    if request.method=="GET":
        prod_id= request.GET ['prod_id']
        c=Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        c.quantity+=1
        c.save()
        amount=0.0
        shiping_amount=70
        cart_product=[p for p in Cart.objects.all() if p.user==request.user]
        if cart_product:
            for p in cart_product:
                tempamount=(p.quantity * p.product.discounted_price)
                amount += tempamount 

            data = {
                'quantity' : c.quantity,
                'amount' : amount, 
                'total_amount' :amount + shiping_amount  
                } 
            return JsonResponse(data)

@login_required
def minus_cart(request):
    if request.method=="GET":
        prod_id= request.GET ['prod_id']
        c=Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        c.quantity-=1
        c.save()
        amount=0.0
        shiping_amount=70
        cart_product=[p for p in Cart.objects.all() if p.user==request.user]
        if cart_product:
            for p in cart_product:
                tempamount=(p.quantity * p.product.discounted_price)
                amount += tempamount

            data = {
                'quantity' : c.quantity,
                'amount' : amount, 
                'total_amount' :amount + shiping_amount  
                } 
            return JsonResponse(data)


@login_required
def remove_cart(request):
    if request.method=="GET":
        prod_id= request.GET ['prod_id']
        c=Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        c.delete()
        amount=0.0
        shiping_amount=70
        cart_product=[p for p in Cart.objects.all() if p.user==request.user]
        if cart_product:
            for p in cart_product:
                tempamount=(p.quantity * p.product.discounted_price)
                amount += tempamount

            data = { 
                'amount' : amount, 
                'total_amount' :amount + shiping_amount  
                } 
            return JsonResponse(data)
        else:
            return redirect('cart/')


@login_required
def add_to_buy(request):
    user=request.user
    product_id=request.GET.get('prod_id')
    product=Product.objects.get(id=product_id)
    Directbuy(user=user,product=product).save()
    return redirect('/buynow')



@login_required
def buy_now(request):
    if request.user.is_authenticated:
        user=request.user
        buy=Directbuy.objects.all()
        amount=0.0
        shiping_amount=70.0
        total_amount=0.0
        buynow_product=[b for b in Directbuy.objects.all() if b.user==user]
        if buynow_product:
            for b in buynow_product:
                tempamount=(b.cart.quantity * b.product.discounted_price)
                amount +=tempamount
                total_amount= amount + shiping_amount
        return render(request,'app/buynow.html',{'buy':buy,'user':user,'total_amount':total_amount})


@login_required
def address(request):
    add=Customer.objects.filter(user=request.user)
    return render(request, 'app/address.html',{'add':add, 'active':'btn-primary'})


@login_required
def orders(request):
    user=request.user
    op=OrderPlaced.objects.filter(user=user)
    return render(request, 'app/orders.html', {'order_placed':op})


def mobile(request,data=None):
    mobiles={}
    if data == None:
        mobiles['mobiles']=Product.objects.filter(category='M')
    elif data == 'Apple':
        mobiles['mobiles']=Product.objects.filter(category='M').filter(brand=data)
    elif  data == 'Samsung':
        mobiles['mobiles']=Product.objects.filter(category='M').filter(brand=data)
        return render(request,'app/mobile.html',mobiles)
    elif  data == 'below':
        mobiles['mobiles']=Product.objects.filter(category='M').filter(selling_price__lt=40000)
    elif  data == 'above':
        mobiles['mobiles']=Product.objects.filter(category='M').filter(selling_price__gt=40000)
    return render(request,'app/mobile.html',mobiles)

def laptop(request,data=None):
    laptop={}
    if data == None:
        laptop['laptop']=Product.objects.filter(category='L')
        return render(request,'app/laptop.html',laptop)
    elif data == 'Apple':
        laptop['laptop']=Product.objects.filter(category='L').filter(brand=data)
        return render(request,'app/laptop.html',laptop)
    elif data == 'Asus':
        laptop['laptop']=Product.objects.filter(category='L').filter(brand=data)
        return render(request,'app/laptop.html',laptop)
    elif data == 'HP':
        laptop['laptop']=Product.objects.filter(category='L').filter(brand=data)
        return render(request,'app/laptop.html',laptop)
    elif  data == 'Dell':
        laptop['laptop']=Product.objects.filter(category='L').filter(brand=data)
        return render(request,'app/laptop.html',laptop)
    elif  data == 'below':
        laptop['laptop']=Product.objects.filter(category='L').filter(selling_price__lt=50000)
        return render(request,'app/laptop.html',laptop)
    elif  data == 'above':
        laptop['laptop']=Product.objects.filter(category='L').filter(selling_price__gt=50000)
        return render(request,'app/laptop.html',laptop)
    return render(request,'app/laptop.html',laptop)


def topwear(request,data=None):
    topwear={}
    if data == None:
        topwear['topwear'] = Product.objects.filter(category='TW')
        return render(request,'app/topwear.html',topwear)
    elif data == 'Redox':
        topwear['topwear']=Product.objects.filter(category='TW').filter(brand=data)
        return render(request,'app/topwear.html',topwear)
    elif data == 'Lee':
        topwear['topwear']=Product.objects.filter(category='TW').filter(brand=data)
        return render(request,'app/topwear.html',topwear)
    elif data == 'mufti':
        topwear['topwear']=Product.objects.filter(category='TW').filter(brand=data)
        return render(request,'app/topwear.html',topwear)
    elif  data == 'Allensolly':
        topwear['topwear']=Product.objects.filter(category='TW').filter(brand=data)
        return render(request,'app/topwear.html',topwear)
    elif  data == 'below':
        topwear['topwear']=Product.objects.filter(category='TW').filter(selling_price__lt=1000)
        return render(request,'app/topwear.html',topwear)
    elif  data == 'above':
        topwear['topwear']=Product.objects.filter(category='TW').filter(selling_price__gt=1000)
        return render(request,'app/topwear.html',topwear)
    return render(request,'app/topwear.html',topwear)

def bottomwear(request,data=None):
    bottomwear={}
    if data == None:
        bottomwear['bottomwear']=Product.objects.filter(category='BW')
        return render(request,'app/bottomwear.html',bottomwear)
    elif data == 'Spiker':
        bottomwear['bottomwear']=Product.objects.filter(category='BW').filter(brand=data)
        return render(request,'app/bottomwear.html',bottomwear)
    elif data == 'Lee':
        bottomwear['bottomwear']=Product.objects.filter(category='BW').filter(brand=data)
        return render(request,'app/bottomwear.html',bottomwear)
    elif data == 'Fox':
        bottomwear['bottomwear']=Product.objects.filter(category='BW').filter(brand=data)
        return render(request,'app/bottomwear.html',bottomwear)
    elif  data == 'Levis':
        bottomwear['bottomwear']=Product.objects.filter(category='BW').filter(brand=data)
        return render(request,'app/bottomwear.html',bottomwear)
    elif  data == 'below':
        bottomwear['bottomwear']=Product.objects.filter(category='BW').filter(selling_price__lt=2000)
        return render(request,'app/bottomwear.html',bottomwear)
    elif  data == 'above':
        bottomwear['bottomwear']=Product.objects.filter(category='BW').filter(selling_price__gt=2000)
        return render(request,'app/bottomwear.html',bottomwear)
    return render(request,'app/bottomwear.html',bottomwear)
    

def login(request):
 return render(request, 'app/login.html')

class CustomerRegistraionView(View):
    def get(self,request):
        form=CustomerRegistraionForm()
        return render(request, 'app/customerregistration.html',{'form':form})
    
    def post(self,request):
        form=CustomerRegistraionForm(request.POST)
        if form.is_valid():
            messages.success(request,"Congratulation ! Registration Successfull")
            form.save()
        return render(request, 'app//customerregistration.html',{'form':form})



@method_decorator(login_required,name='dispatch')
class ProfileView(View):
    def get(self,request):
        form = CustomerProfilefForm()
        return render (request,'app/profile.html',{'form':form ,'active':'btn-primary'})

    def post(self,request):
        form = CustomerProfilefForm(request.POST)
        if form.is_valid():
            usr = request.user
            name = form.cleaned_data['name']
            locality = form.cleaned_data['locality']
            city = form.cleaned_data['city']
            state = form.cleaned_data['state']
            zipcode = form.cleaned_data['zipcode']
            data=Customer(user=usr,name=name,locality=locality,city=city,state=state,zipcode=zipcode)
            data.save()
            messages.success(request,'Congratulations!!Profile updation is successfully.')
        return render (request ,'app/profile.html',{'form':form ,'active':'btn-primary'})


     
@login_required
def checkout(request):
    user = request.user
    add = Customer.objects.filter(user=user)
    cart_items = Cart.objects.filter(user=user)
    amount=0.0
    shiping_amount=70
    totalamount=0.0
    cart_product=[p for p in Cart.objects.all() if p.user==request.user]
    if cart_product:
        for p in cart_product:
            tempamount=(p.quantity * p.product.discounted_price)
            amount += tempamount
            totalamount= amount + shiping_amount
            
    #return redirect('payment_done')
    return render(request, 'app/checkout.html',{'add':add , 'totalamount':totalamount ,'cart_items':cart_items})

@login_required
def payment_done(request):
    user = request.user
    custid = request.GET.get('custid')
    #custome= Customer.objects.get(id=custid)
    cart = Cart.objects.filter(user=user)
    for c in cart:
        OrderPlaced(user=user, product=c.product, quantity=c.quantity).save()
        
    return redirect ('payment')

def payment(request):
    user = request.user
    add = Customer.objects.filter(user=user)
    cart_items = Cart.objects.filter(user=user)
    amount=0.0
    shiping_amount=70
    totalamount=0.0
    cart_product=[p for p in Cart.objects.all() if p.user==request.user]
    if cart_product:
        for p in cart_product:
            tempamount=(p.quantity * p.product.discounted_price)
            amount += tempamount
        totalamount= amount + shiping_amount
    amount = totalamount*100 #100 here means 1 dollar,1 rupree if currency INR
    client = razorpay.Client(auth=('rzp_test_8qIZHpYGKINGSf', 'FnjPC1ov8YeXJFPcScPyILw1'))
    response = client.order.create({'amount':amount,'currency':'USD','payment_capture':1})
    print(response)
    total=totalamount
    return render(request,"app/payment.html",{'response':response,'amount':amount,'cart_items':cart_items,'add':add,'total':total})


@csrf_exempt
def payment_success(request):
    if request.method =="POST":
        user = request.user
        add = Customer.objects.filter(user=user)
        cart_items = Cart.objects.filter(user=user)
        cart_items.delete()
        print(request.POST)
        return render(request,"app/donepayment.html")










