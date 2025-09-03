from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('accounts.urls')),  # all auth endpoints
    path('cart/', include('cart.urls')),
    path('products/', include('products.urls')),
    path('payments/', include('payments.urls')),


]
