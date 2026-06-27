from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Product, Payment, Cart
from django.contrib import messages
from django.conf import settings
import json
import uuid
from .utils import create_order, capture_order 
from django.http import JsonResponse
from django.urls import reverse

def products(request):
    context = {
        'products': Product.objects.all()
    }
    return render(request, 'products.html', context)

def product_detail(request, product_id):
    product = Product.objects.get(id=product_id)
    context = {
        'product': product
    }
    return render(request, 'product-detail.html', context)

@login_required
def cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    context = {
        'cart': cart,
        'paypal_client_id': settings.PAYPAL_CLIENT_ID
    }
    return render(request, 'cart.html', context)

@login_required
def add_product_to_cart(request, product_id):
    product = Product.objects.get(id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    cart.checkout_price += product.price
    cart.products.add(product)
    cart.save()
    messages.success(request, f'{product.name} added to cart')
    return redirect('products')

@login_required
def transactions(request):

    payments = Payment.objects.filter(user=request.user).order_by('-timestamp')
    context = {
        'transactions': payments
    }
    return render(request, 'transactions.html', context)

@login_required
def remove_item_from_cart(request):

    cart, created = Cart.objects.get_or_create(user=request.user)
    if not created:
        product_id = request.GET.get('product_id')

        if product_id == 'all':
            cart.products.clear()
            cart.checkout_price = 0.00
            cart.save()
            
            messages.success(request, 'Cart cleaerd successfully')
        else:
            product = Product.objects.get(id=product_id)
            cart.products.remove(product)   
            cart.checkout_price -= product.price
            cart.save()
            
            messages.success(request, f'{product.name} removed from cart successfully')

    return redirect('cart')

@login_required  
def payment_success(request, payment_id):

    payment = Payment.objects.get(user=request.user, payment_id=payment_id)

    context = {
        'payment': payment
    }
    return render(request, 'payment-success.html', context)

@login_required
def create_paypal_order(request):
    
    data = json.loads(request.body)

    cart_id = data.get('cart_id')
    cart = Cart.objects.get(id=cart_id)

    reference_id = str(uuid.uuid4())

    order = create_order(
        cart_id = cart_id, 
        amount = str(cart.checkout_price),
        reference_id = reference_id
    )

    print(f'\n\nOrder details: {order}')

    order_id = order.get('id')
    
    return JsonResponse({
        'id': order_id
    })

@login_required
def capture_paypal_order(request):

    data = json.loads(request.body)
    order_id = data.get('order_id')

    result = capture_order(
        order_id=order_id
    )

    print(f'\n\nCaptured data response: {result}')

    order_status = result.get('status')
    order_id = result.get("id")
    
    capture = result["purchase_units"][0]["payments"]["captures"][0]
    capture_status = capture.get("status")

    if order_status == "COMPLETED" and capture_status == "COMPLETED":

        cart_id = capture.get("custom_id")
        cart = Cart.objects.get(id=cart_id)

        payment = Payment.objects.create(
            user = request.user,
            payment_id = order_id,
            amount = cart.checkout_price
        )

        payment.products.set(cart.products.all())
        payment.save()

        # Email user and perform processing 

        # empty cart
        cart.products.clear()
        cart.checkout_price = 0
        cart.save()

        return JsonResponse({
            "success": True,
            "redirect_url": reverse("payment_success", kwargs={"payment_id": order_id}),
        })

    return JsonResponse({
        "success": False,
        "message": "An error occured!"
    })