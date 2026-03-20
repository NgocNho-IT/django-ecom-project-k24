from django.urls import path
from . import views
urlpatterns = [
   path('', views.home, name='home'),
   path('about/', views.about, name='about'),
   path('login/', views.login_user, name='login'),
   path('logout/', views.logout_user, name='logout'),
   path('register/', views.register_user, name='register'),
   path('update_password/', views.update_password, name='update_password'),
   path('update_user/', views.update_user, name='update_user'),
   path('category/<str:foo>/', views.category, name='category'),
   path('category_summary/', views.category_summary, name='category_summary'),
   path('product/<int:pk>/', views.product_detail, name='product'),
   path('ajax/get-variant-price/', views.get_variant_price, name='get_variant_price'),
   path('ajax/add-review/', views.add_review, name='add_review'),
   path('search/', views.search, name='search'),
   path('orders/', views.orders, name='orders'),
   path('order/<int:pk>/', views.order_detail, name='order_detail'),
   path('search-autocomplete/', views.search_autocomplete, name='search_autocomplete'),
   # QUẢN TRỊ DASHBOARD
   path('nnit-admin/', views.admin_dashboard, name='admin_dashboard'),
    
    # QUẢN LÝ ĐƠN HÀNG
   path('ship-order/<int:pk>/', views.ship_order, name='ship_order'),
   path('edit-order/<int:pk>/', views.edit_order, name='edit_order'),
   path('delete-order/<int:pk>/', views.delete_order, name='delete_order'),

    # QUẢN LÝ SẢN PHẨM
   path('add-product/', views.add_product, name='add_product'),
   path('edit-product/<int:pk>/', views.edit_product, name='edit_product'),
   path('delete-product/<int:pk>/', views.delete_product, name='delete_product'),
    
   path('export-excel/', views.export_revenue_excel, name='export_revenue_excel'),
   path('add-category/', views.add_category, name='add_category'),
   path('edit-category/<int:pk>/', views.edit_category, name='edit_category'),
   path('delete-category/<int:pk>/', views.delete_category, name='delete_category'),
   
]