from django.contrib import admin
from .models import Product, Order, OrderItem, ShippingAddress, Category

# Tùy chỉnh admin cho OrderItem để chỉ hiển thị Order ID
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order_id',)

    # Tạo thuộc tính để hiển thị order.id thay vì toàn bộ object Order
    def order_id(self, obj):
        return obj.order.id if obj.order else None
    order_id.short_description = 'Order ID'  # Tiêu đề cột "Order ID"

# Đăng ký các mô hình và tùy chỉnh hiển thị trong admin
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(OrderItem, OrderItemAdmin)
admin.site.register(ShippingAddress)
admin.site.register(Category)
