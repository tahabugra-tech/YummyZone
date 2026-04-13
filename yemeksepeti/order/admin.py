from django.contrib import admin
from .models import Order, restaurantMenu
from .models import Restaurant


admin.site.register(Order)
admin.site.register(Restaurant)
admin.site.register(restaurantMenu)

