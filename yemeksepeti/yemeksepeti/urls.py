from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('order/', include("order.urls")),
    path('accounts/', include("accounts.urls")),
]

if settings.DEBUG:  # sadece development için
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)