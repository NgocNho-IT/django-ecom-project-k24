from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import re

class Category(models.Model):
    name = models.CharField(max_length=50)
    
    def __str__(self):
        return self.name
        
    class Meta:
        verbose_name_plural = 'categories'

class Customer(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    email = models.EmailField(max_length=100)
    password = models.CharField(max_length=100)

    def __str__(self):
        return f'{self.last_name} {self.first_name}'

class Color(models.Model):
    name = models.CharField(max_length=50)
    hex_code = models.CharField(max_length=7, default='#000000')
    
    def __str__(self):
        return self.name

class Storage(models.Model):
    capacity = models.CharField(max_length=20)
    
    def __str__(self):
        return self.capacity

class Product(models.Model):
    name = models.CharField(max_length=150)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    description = models.TextField(default='', blank=True)
    image = models.ImageField(upload_to='uploads/product/')
    

    screen = models.CharField(max_length=255, blank=True, null=True, verbose_name="Màn hình")
    os = models.CharField(max_length=100, blank=True, null=True, verbose_name="Hệ điều hành")
    camera_back = models.CharField(max_length=255, blank=True, null=True, verbose_name="Camera sau")
    camera_front = models.CharField(max_length=255, blank=True, null=True, verbose_name="Camera trước")
    cpu = models.CharField(max_length=100, blank=True, null=True, verbose_name="CPU")
    battery = models.CharField(max_length=100, blank=True, null=True, verbose_name="Pin & Sạc")
    
   
    youtube_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="Video Review (YouTube)")


    def save(self, *args, **kwargs):
        if self.youtube_id:
        
            match = re.search(r'(?:v=|\/)([0-9A-Za-z_-]{11})', self.youtube_id)
            if match:
                self.youtube_id = match.group(1)
        super(Product, self).save(*args, **kwargs)

    def __str__(self):
        return self.name

class ProductVariant(models.Model):
    product = models.ForeignKey(Product, related_name='variants', on_delete=models.CASCADE)
    color = models.ForeignKey(Color, on_delete=models.SET_NULL, null=True)
    storage = models.ForeignKey(Storage, on_delete=models.SET_NULL, null=True)
    network = models.CharField(max_length=10, choices=[('4G', '4G'), ('5G', '5G')], default='4G')
    
    price = models.DecimalField(default=0, max_digits=12, decimal_places=0)
    is_sale = models.BooleanField(default=False)
    sale_price = models.DecimalField(default=0, max_digits=12, decimal_places=0)
    stock = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.product.name} ({self.storage.capacity} - {self.color.name})"
    
    @property
    def formatted_price(self):
        return "{:,.0f}".format(self.price).replace(",", ".")
    
    @property
    def formatted_sale_price(self): 
        return "{:,.0f}".format(self.sale_price).replace(",", ".")

class Order(models.Model):
    # Thông tin khách hàng
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=250)
    email = models.EmailField(max_length=250)
    shipping_address = models.TextField(max_length=15000)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    date_ordered = models.DateTimeField(auto_now_add=True)    
    shipped = models.BooleanField(default=False)
    date_shipped = models.DateTimeField(blank=True, null=True)
    
    full_name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255)
    address = models.CharField(max_length=255, null=True, blank=True) # Thêm cái này
    city = models.CharField(max_length=255, null=True, blank=True)                 # Thêm cái này
    state = models.CharField(max_length=255, null=True, blank=True)                # Thêm cái này
    zipcode = models.CharField(max_length=255, null=True, blank=True)              # Thêm cái này
    shipped = models.BooleanField(default=False)
    
    def __str__(self):
        return f'Order - {str(self.id)}'

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True)
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveBigIntegerField(default=1)
    price = models.DecimalField(max_digits=12, decimal_places=0)

    def __str__(self):
        return f'Order Item - {str(self.id)}'

class Review(models.Model):
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    
    name = models.CharField(max_length=50)
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(max_length=100, blank=True)
    content = models.TextField()
    rating = models.IntegerField(default=5)
    
    parent = models.ForeignKey('self', null=True, blank=True, related_name='replies', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.name} on {self.product.name}"
    
    @property
    def is_parent(self):
        return self.parent is None