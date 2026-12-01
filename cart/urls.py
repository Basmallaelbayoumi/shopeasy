from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.CartDetailsView.as_view(), name='cart_detail'),
    path('add/<int:product_id>/', views.add_to_cart, name='cart_add'),
    path('remove/<int:product_id>/', views.remove_from_cart, name='cart_remove'),  
    path('clear/', views.clear_cart, name='cart_clear'),  
    path('increase/<int:product_id>/', views.UpdateCartQuantityView.as_view(), {'action': 'increase'}, name='cart_increase'),
    path('decrease/<int:product_id>/', views.UpdateCartQuantityView.as_view(), {'action': 'decrease'}, name='cart_decrease'),
]