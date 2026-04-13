from django.urls import path
from . import views
from .views import rate_order


urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('checkout/<int:restaurant_id>/', views.checkout, name='checkout'),
    path('order_summary/<int:order_id>/', views.order_summary, name='order_summary'),
    path('clear_cart/', views.clear_cart, name='clear_cart'),
    path('add_to_cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/<int:restaurant_id>/', views.view_cart, name='view_cart'),
    path("rate/<int:order_id>/", rate_order, name="rate_order"),
    path('order/<int:item_id>/', views.order_view, name='order'),  # ✅ 'order' name burada olmalı
    path('menu/<int:restaurant_id>/', views.restaurant_menu, name='restaurant_menu'),
]


