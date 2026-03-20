from django.shortcuts import render, get_object_or_404, redirect
from .cart import Cart
from store.models import ProductVariant, Order, OrderItem 
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
@login_required(login_url='login')
def cart_summary(request):
    cart = Cart(request)
    cart_variants = cart.get_variants()
    quantities = cart.get_quans()
    totals = cart.cart_total()
    
    formatted_totals = "{:,.0f}".format(totals).replace(",", ".") if totals > 0 else "0"
    
    return render(request, 'cart_summary.html', {
        'cart_variants': cart_variants, 
        'quantities': quantities, 
        'totals': formatted_totals
    })


def cart_add(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Vui lòng đăng nhập để thêm sản phẩm vào giỏ hàng!'})
    cart = Cart(request)
    if request.POST.get('action') == 'post':
        variant_id = int(request.POST.get('variant_id'))
        product_qty = int(request.POST.get('product_qty'))
        
        variant = get_object_or_404(ProductVariant, id=variant_id)
        cart.add(variant=variant, quantity=product_qty)
        
        cart_quantity = len(cart)
        response = JsonResponse({'qty': cart_quantity })
        messages.success(request, "Thêm sản phẩm vào giỏ hàng thành công!")
        return response
    
def cart_delete(request):
    cart = Cart(request)
    if request.POST.get('action') == 'post':
        variant_id = int(request.POST.get('variant_id'))
        cart.delete(variant=variant_id)

        response = JsonResponse({'variant': variant_id })
        messages.info(request, "Bạn vừa xóa 1 sản phẩm ra khỏi giỏ hàng!")
        return response

def cart_update(request):
    cart = Cart(request)
    if request.POST.get('action') == 'post':
        variant_id = int(request.POST.get('variant_id'))
        product_qty = int(request.POST.get('product_qty'))

        cart.update(variant=variant_id, quantity=product_qty)
        response = JsonResponse({'qty': product_qty })
        messages.success(request, "Giỏ hàng của bạn đã được cập nhật!")
        return response
    
def checkout(request):
    cart = Cart(request)
    cart_variants = cart.get_variants()
    quantities = cart.get_quans()
    totals = cart.cart_total()

    formatted_totals = "{:,.0f}".format(totals).replace(",", ".") if totals > 0 else "0"
    
    return render(request, "checkout.html", {
        "cart_variants": cart_variants,
        "quantities": quantities,
        "totals": formatted_totals
    })
    
def process_order(request):
    if request.POST.get('action') == 'post':
        cart = Cart(request)
        cart_variants = cart.get_variants()
        quantities = cart.get_quans()
        totals = cart.cart_total()


        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        shipping_address = f"{request.POST.get('address')}, {request.POST.get('city')}"
        amount_paid = totals

        user = request.user if request.user.is_authenticated else None
        
        create_order = Order(
            user=user, 
            full_name=full_name, 
            email=email, 
            shipping_address=shipping_address, 
            amount_paid=amount_paid
        )
        create_order.save()


        order_id = create_order.pk
        for variant in cart_variants:
            v_id = variant.id
            price = variant.sale_price if variant.is_sale else variant.price
            
   
            qty = 0
            for key, value in quantities.items():
                if int(key) == v_id:
                    qty = value
                    break
            
            if qty > 0:
      
                OrderItem.objects.create(
                    order_id=order_id, 
                    variant=variant, 
                    quantity=qty, 
                    price=price, 
                    user=user
                )
                
  
                variant.stock -= qty
                variant.save()


        for key in list(request.session.keys()):
            if key == 'session_key':
                del request.session[key]

        messages.success(request, "Đơn hàng đã được đặt thành công!")
        return JsonResponse({'success': True})
    

def orders(request):
    if request.user.is_authenticated:
        customer_orders = Order.objects.filter(user=request.user).order_by('-date_ordered')
        return render(request, 'orders.html', {'orders': customer_orders})
    else:
        messages.error(request, "Bạn cần đăng nhập để xem lịch sử đơn hàng!")
        return redirect('home')