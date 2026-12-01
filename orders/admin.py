from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'price', 'quantity']
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['short_number', 'customer', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order_number', 'customer__email', 'full_name']
    readonly_fields = ['order_number', 'customer', 'total_price', 'created_at']
    inlines = [OrderItemInline]

    def has_add_permission(self, request):
        return False
