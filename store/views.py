from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.timezone import localtime
import openpyxl
from django.http import HttpResponse
from .models import Order, Color, Storage, Category



from django.db.models import Q, Sum
from django.db.models.functions import TruncDay
from django.utils import timezone
from datetime import timedelta


from .models import Product, Category, ProductVariant, Review, Customer, Order, OrderItem
from .forms import SignUpForm, UpdateUserForm, ChangePasswordForm, OrderForm, ProductForm, CategoryForm



@staff_member_required
def admin_dashboard(request):
    total_revenue = Order.objects.filter(shipped=True).aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
    total_orders = Order.objects.count()
    pending_count = Order.objects.filter(shipped=False).count()
    shipped_count = Order.objects.filter(shipped=True).count()

    
    now = localtime(timezone.now())
    today = now.date()
    start_date = today - timedelta(days=6)
    
    daily_sales = Order.objects.filter(
        date_ordered__date__gte=start_date,
        shipped=True
    ).annotate(day=TruncDay('date_ordered')).values('day').annotate(daily_revenue=Sum('amount_paid')).order_by('day')
    
    days_list = []
    revenues_list = []
    for i in range(7):
        current_date = start_date + timedelta(days=i)
        days_list.append(current_date.strftime('%d/%m'))
        revenue_today = 0
        for sale in daily_sales:
            if sale['day'].date() == current_date:
                revenue_today = int(sale['daily_revenue'])
                break
        revenues_list.append(revenue_today)

  
    orders_data = Order.objects.all().order_by('-date_ordered')[:20]
    products_data = Product.objects.all().order_by('-id')[:20]

    context = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'pending_count': pending_count,
        'shipped_count': shipped_count,
        'days_list': days_list,
        'revenues_list': revenues_list,
        'orders': orders_data,
        'products': products_data,
    }
    return render(request, 'admin_dashboard.html', context)


@staff_member_required
def ship_order(request, pk):
    order = get_object_or_404(Order, id=pk)
    order.shipped = True
    order.save()
    messages.success(request, f"Đã xác nhận giao hàng cho đơn #{order.id}")
    return redirect('admin_dashboard')

@staff_member_required
def edit_order(request, pk):
    order = get_object_or_404(Order, id=pk)
    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f"Cập nhật đơn hàng #{order.id} thành công!")
            return redirect('admin_dashboard')
    else:
        form = OrderForm(instance=order)
    return render(request, 'edit_order.html', {'form': form, 'order': order})

@staff_member_required
def delete_order(request, pk):
    order = get_object_or_404(Order, id=pk)
    order.delete()
    messages.warning(request, f"Đã xóa đơn hàng #{pk} khỏi hệ thống!")
    return redirect('admin_dashboard')


@staff_member_required
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
   
            product = form.save()
            
            
            color_id = request.POST.get('color')
            storage_id = request.POST.get('storage')
            price = request.POST.get('price')
            stock = request.POST.get('stock')
            is_sale = request.POST.get('is_sale') == 'on'
            sale_price = request.POST.get('sale_price')

        
            if color_id and storage_id and price:
                ProductVariant.objects.create(
                    product=product,
                    color_id=color_id,
                    storage_id=storage_id,
                    price=price,
                    stock=stock if stock else 0,
                    is_sale=is_sale,
                    sale_price=sale_price if sale_price else 0
                )
            
            messages.success(request, f"Đã thêm thành công máy {product.name} và giá bán!")
            return redirect('admin_dashboard')
    else:
        form = ProductForm()
    
   
    context = {
        'form': form,
        'title': 'Thêm sản phẩm mới',
        'colors': Color.objects.all(),
        'storages': Storage.objects.all(),
    }
    return render(request, 'add_product.html', context)


@staff_member_required 
def edit_product(request, pk):
    product = get_object_or_404(Product, id=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Đã cập nhật sản phẩm: {product.name}")
            return redirect('admin_dashboard')
    else:
        form = ProductForm(instance=product)
        
  
    context = {
        'form': form, 
        'product': product, 
        'title': 'Sửa sản phẩm',
        'colors': Color.objects.all(),
        'storages': Storage.objects.all(),
    }
    return render(request, 'add_product.html', context)

@staff_member_required
def delete_product(request, pk):
    product = get_object_or_404(Product, id=pk)
    product.delete()
    messages.warning(request, f"Đã xóa sản phẩm {product.name}")
    return redirect('admin_dashboard')


def update_password(request):
    if request.user.is_authenticated:
        current_user = request.user
        if request.method == 'POST':
            form = ChangePasswordForm(current_user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Mật khẩu đã được cập nhật!')
                login(request, current_user)
                return redirect('update_user')
            else:
                for error in list(form.errors.values()): messages.error(request, error)
                return redirect('update_password')
        else:
            return render(request, 'update_password.html', {'form': ChangePasswordForm(current_user)})
    return redirect('home')

def update_user(request):
    if request.user.is_authenticated:
        current_user = User.objects.get(id=request.user.id)
        user_form = UpdateUserForm(request.POST or None, instance=current_user)
        if user_form.is_valid():
            user_form.save()
            login(request, current_user)
            messages.success(request, 'Cập nhật tài khoản thành công!')
            return redirect('home')
        return render(request, 'update_user.html', {'user_form': user_form})
    return redirect('home')

def register_user(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Chào mừng bạn đến với NNIT Shop!")
            return redirect('home')
        else:
            messages.error(request, "Lỗi đăng ký. Vui lòng kiểm tra lại.")
            return render(request, 'register.html', {'form': form})
    return render(request, 'register.html', {'form': SignUpForm()})

def login_user(request):
    if request.method == "POST":
        u = request.POST['username']; p = request.POST['password']
        user = authenticate(request, username=u, password=p)
        if user:
            login(request, user); messages.success(request, "Đăng nhập thành công")
            return redirect('home')
        messages.error(request, "Tên đăng nhập hoặc mật khẩu không đúng.")
    return render(request, 'login.html', {})

def logout_user(request):
    logout(request); messages.info(request, "Bạn đã đăng xuất.")
    return redirect('home')


def home(request):

    sale_products = Product.objects.filter(variants__is_sale=True).distinct()[:5]
  
    products = Product.objects.all().order_by('-id')
    

    categories = Category.objects.all()

    return render(request, 'home.html', {
        'products': products,
        'sale_products': sale_products,
        'categories': categories
    })

def category_summary(request):
    return render(request, 'category_summary.html', {'categories': Category.objects.all()})

def category(request, foo):
    foo = foo.replace('-', ' ')
    try:
        category = Category.objects.get(name__iexact=foo)
        products = Product.objects.filter(category=category)
        return render(request, 'category.html', {'category': category, 'products': products})
    except Category.DoesNotExist:
        messages.error(request, 'Danh mục không tồn tại!')
        return redirect('home')

def product_detail(request, pk):
    product = get_object_or_404(Product, id=pk)
   
    variants = product.variants.all()
    
    related = Product.objects.filter(category=product.category).exclude(id=pk).order_by('?')[:4]
   
    return render(request, 'product.html', {
        'product': product, 
        'variants': variants, 
        'related_products': related
    })

def orders(request):
    if request.user.is_authenticated:
        all_orders = Order.objects.filter(user=request.user).order_by('-date_ordered')
        return render(request, 'orders.html', {'orders': all_orders})
    return redirect('home')

def order_detail(request, pk):
    if request.user.is_authenticated:
        order = get_object_or_404(Order, id=pk, user=request.user)
        items = OrderItem.objects.filter(order=order)
        return render(request, 'order_detail.html', {'order': order, 'items': items})
    return redirect('home')



def search(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.filter(Q(name__icontains=query) | Q(description__icontains=query)).distinct() if query else []
    return render(request, 'search.html', {'products': products, 'query': query})

def search_autocomplete(request):
    term = request.GET.get('term', '')
    products = Product.objects.filter(name__icontains=term)[:5]
    results = []
    for p in products:
        v = p.variants.first()
        price = "{:,.0f}".format(v.sale_price if v and v.is_sale else (v.price if v else 0)).replace(",", ".")
        results.append({'id': p.id, 'label': p.name, 'value': p.name, 'image': p.image.url if p.image else '', 'price': price})
    return JsonResponse(results, safe=False)

def get_variant_price(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        v = get_object_or_404(ProductVariant, id=request.GET.get('variant_id'))
        return JsonResponse({'is_sale': v.is_sale, 'price': v.formatted_price, 'sale_price': v.formatted_sale_price})
    return JsonResponse({'error': 'Invalid'}, status=400)

def add_review(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        parent_id = request.POST.get('parent_id') 
        content = request.POST.get('content')
        
        product = get_object_or_404(Product, id=product_id)
  
        if parent_id:
            parent_review = get_object_or_404(Review, id=parent_id)
            Review.objects.create(
                product=product,
                parent=parent_review,
        
                name=request.user.username if request.user.is_authenticated else "Admin NNIT Shop",
                content=content,
                rating=5 
            )
            return JsonResponse({'status': 'success'})

  
        name = request.POST.get('name')
        phone = request.POST.get('phone', '')
        email = request.POST.get('email', '')
        rating = request.POST.get('rating', 5)

        Review.objects.create(
            product=product,
            name=name,
            phone=phone,
            email=email,
            content=content,
            rating=rating
        )
        
        return JsonResponse({'status': 'success'})
        
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

def about(request):
    return render(request, 'about.html', {})


@staff_member_required
def export_revenue_excel(request):
  
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bao Cao Doanh Thu NNIT"

  
    headers = ['Mã Đơn', 'Khách Hàng', 'Ngày Đặt', 'Tổng Tiền (VNĐ)', 'Trạng Thái']
    ws.append(headers)


    orders = Order.objects.filter(shipped=True).order_by('-date_ordered')
    
    for order in orders:
        ws.append([
            order.id,
            order.full_name,
            order.date_ordered.strftime('%d/%m/%Y %H:%M'),
            float(order.amount_paid),
            "Đã giao"
        ])


    total = sum(order.amount_paid for order in orders)
    ws.append(['', '', 'TỔNG CỘNG:', float(total), ''])


    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=Bao_Cao_Doanh_Thu_NNIT.xlsx'
    
    wb.save(response)
    return response



@staff_member_required
def add_category(request):
    form = CategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Đã thêm danh mục mới!")
        return redirect('admin_dashboard')
    return render(request, 'add_category.html', {'form': form, 'title': 'Thêm danh mục'})

@staff_member_required
def edit_category(request, pk):
    cat = get_object_or_404(Category, id=pk)
    form = CategoryForm(request.POST or None, instance=cat)
    if form.is_valid():
        form.save()
        messages.success(request, "Cập nhật danh mục thành công!")
        return redirect('admin_dashboard')
    return render(request, 'add_category.html', {'form': form, 'cat': cat, 'title': 'Sửa danh mục'})

@staff_member_required
def delete_category(request, pk):
    cat = get_object_or_404(Category, id=pk)
    cat.delete()
    messages.warning(request, "Đã xóa danh mục!")
    return redirect('admin_dashboard')