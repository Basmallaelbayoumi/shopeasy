from django.contrib import admin

from .models import CartItem, UserCart


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(UserCart)
class UserCartAdmin(admin.ModelAdmin):
    list_display = ('user',)
    search_fields = ('user__email',)
    inlines = [CartItemInline]
