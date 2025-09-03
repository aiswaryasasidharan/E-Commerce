from django.urls import path
from .views import CheckoutView, PaymentVerifyView

urlpatterns = [
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("verify-payment/", PaymentVerifyView.as_view(), name="payment-verify"),
]

