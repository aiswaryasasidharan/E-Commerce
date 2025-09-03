import razorpay , json
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Order
from cart.models import Cart
from decimal import Decimal


class CheckoutView(APIView):
    def post(self, request):
        cart = Cart.objects.get(user=request.user)

        total = cart.total_price or Decimal("0.00") # Ensure total is a valid number

        if total <= 0:
            return Response({"error": "Cart is empty"}, status=400)

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))  # Razorpay client

        # Create Razorpay order
        razorpay_order = client.order.create({
            "amount": int(total ),  # paise
            "currency": "INR",
            "payment_capture": 1
        })

        # Save in DB
        order, created = Order.objects.get_or_create(
            cart=cart,
            defaults={
               "user": request.user,
               "total_amount": total,
               "razorpay_order_id": razorpay_order["id"],
               "status": "CREATED"
            }
        )

        return Response({
            "order_id": razorpay_order["id"],
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "amount": int(total ),
            "currency": "INR"
        })



class PaymentVerifyView(APIView):
    def post(self, request):
        data = request.data
        print("Received payment data:\n", json.dumps(data, indent=4))
  # check signature in console

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        try:
            # Collect values from frontend
            razorpay_order_id =  request.data.get("razorpay_order_id")
            razorpay_payment_id =  request.data.get("razorpay_payment_id")
            razorpay_signature =  request.data.get("razorpay_signature")

            if not all([razorpay_order_id, razorpay_payment_id, razorpay_signature]):
                return Response({"status": "Payment failed", "error": "Missing fields"}, status=400)

            # Verify signature
            try:
                client.utility.verify_payment_signature({
                    "razorpay_order_id": razorpay_order_id,
                    "razorpay_payment_id": razorpay_payment_id,
                    "razorpay_signature": razorpay_signature
                })
            except razorpay.errors.SignatureVerificationError:
                print("Signature verification failed!")
                print("Order ID:", razorpay_order_id)
                print("Payment ID:", razorpay_payment_id)
                print("Signature:", razorpay_signature)
                return Response({"status": "Invalid signature"}, status=400)

            # Update order in DB
            try:
                order = Order.objects.get(razorpay_order_id=razorpay_order_id)
            except Order.DoesNotExist:
                return Response({"status": "Payment failed", "error": "Order not found"}, status=404)

            order.razorpay_payment_id = razorpay_payment_id
            order.razorpay_signature = razorpay_signature
            order.status = "PAID"
            order.save()

            return Response({"status": "Payment successful"})

        except Exception as e:
            return Response({"status": "Payment failed", "error": str(e)}, status=400)
