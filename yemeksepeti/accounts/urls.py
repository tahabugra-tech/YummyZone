from django.urls import path
from .views import register_view, login_view, logout_view, update_address

urlpatterns = [
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("update-address/", update_address, name="update_address"),  # 🔥 BU SATIR
]