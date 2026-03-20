from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Customer, Color, Storage, Product, ProductVariant, Order, Review, OrderItem


admin.site.site_header = "HỆ THỐNG QUẢN TRỊ NNIT SHOP"
admin.site.site_title = "Admin NNIT"
admin.site.index_title = "Chào mừng Đặng Ngọc Nhớ đến với bảng điều khiển"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'hex_code', 'color_preview')
    search_fields = ('name',)

    def color_preview(self, obj):
        if obj.hex_code:
            return format_html(
                '<div style="width: 25px; height: 25px; background-color: {}; border-radius: 50%; border: 1px solid #ccc;"></div>', 
                obj.hex_code
            )
        return "-"
    color_preview.short_description = 'Hiển thị'

@admin.register(Storage)
class StorageAdmin(admin.ModelAdmin):
    list_display = ('capacity',)
    search_fields = ('capacity',)


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ('color', 'storage', 'network', 'price', 'stock', 'is_sale', 'sale_price')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('display_image', 'name', 'category', 'total_variants')
    list_display_links = ('display_image', 'name') 
    list_filter = ('category',) 
    search_fields = ('name', 'cpu', 'screen') 
    inlines = [ProductVariantInline]

    def display_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="40" height="40" style="border-radius:5px; object-fit:cover;" />', obj.image.url)
        return "No Image"
    display_image.short_description = 'Ảnh'

    def total_variants(self, obj):
        return obj.variants.count()
    total_variants.short_description = 'Số biến thể'

@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ('product', 'color', 'storage', 'price', 'sale_price', 'stock', 'is_sale')
    list_editable = ('price', 'sale_price', 'stock', 'is_sale')
    list_filter = ('is_sale', 'product__category', 'color', 'storage')
    search_fields = ('product__name',)
    
    autocomplete_fields = ('product',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('variant', 'quantity', 'price')
    can_delete = False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'amount_paid', 'shipped', 'date_ordered')
    list_editable = ('shipped',) 
    list_filter = ('shipped', 'date_ordered')
    search_fields = ('full_name', 'email', 'id')
    readonly_fields = ('amount_paid', 'date_ordered')
    inlines = [OrderItemInline]


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'phone')
    search_fields = ('first_name', 'last_name', 'phone', 'email')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'rating', 'is_active', 'created_at')
    list_editable = ('is_active',)
    list_filter = ('is_active', 'rating', 'created_at')
    search_fields = ('name', 'content', 'product__name')