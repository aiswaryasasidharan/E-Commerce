from django.shortcuts import render
from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    SignupSerializer, LoginSerializer, ForgotPasswordSerializer,
    VerifyOTPSerializer, ResendOTPSerializer, ResetPasswordSerializer,
    ChangePasswordSerializer
)
from .utils import set_and_send_otp

User = get_user_model()

def tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}

class SignupView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = SignupSerializer(data=request.data)
        if ser.is_valid():
            user = ser.save()
            return Response({"message": "Signup successful"}, status=201)
        return Response(ser.errors, status=400)

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = LoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)
        user = authenticate(
            request,
            username=ser.validated_data["username"],
            password=ser.validated_data["password"]
        )
        if not user:
            return Response({"detail": "Invalid credentials"}, status=401)
        return Response({"tokens": tokens_for_user(user)}, status=200)

class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = ForgotPasswordSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)
        email = ser.validated_data["email"]
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # Do not leak existence; still reply ok
            return Response({"message": "If that email exists, an OTP has been sent."}, status=200)

        if not user.can_resend_otp():
            return Response({"detail": "Please wait before requesting another OTP."}, status=429)

        set_and_send_otp(user, "Password Reset")
        return Response({"message": "OTP sent to email"}, status=200)

class VerifyOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = VerifyOTPSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)

        email = ser.validated_data["email"]
        otp = ser.validated_data["otp"]
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "Invalid OTP or email"}, status=400)

        user.otp_attempts += 1
        user.save(update_fields=["otp_attempts"])

        if user.otp_is_valid(otp):
            # mark OTP as consumed
            user.otp_code = None
            user.otp_created_at = None
            user.otp_attempts = 0
            user.save(update_fields=["otp_code", "otp_created_at", "otp_attempts"])
            return Response({"message": "OTP verified"}, status=200)

        return Response({"detail": "Invalid or expired OTP"}, status=400)

class ResendOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = ResendOTPSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)
        email = ser.validated_data["email"]
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"message": "If that email exists, an OTP has been sent."}, status=200)

        if not user.can_resend_otp():
            return Response({"detail": "Please wait before requesting another OTP."}, status=429)

        set_and_send_otp(user, "Password Reset")
        return Response({"message": "OTP resent"}, status=200)

class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = ResetPasswordSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)

        email = ser.validated_data["email"]
        otp = ser.validated_data["otp"]
        new_password = ser.validated_data["new_password"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "Invalid OTP or email"}, status=400)

        if not user.otp_is_valid(otp):
            return Response({"detail": "Invalid or expired OTP"}, status=400)

        user.set_password(new_password)
        # consume OTP
        user.otp_code = None
        user.otp_created_at = None
        user.otp_attempts = 0
        user.save()
        return Response({"message": "Password reset successful"}, status=200)

class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ser = ChangePasswordSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)

        user = request.user
        old = ser.validated_data["old_password"]
        new = ser.validated_data["new_password"]

        if not user.check_password(old):
            return Response({"detail": "Old password incorrect"}, status=400)

        user.set_password(new)
        user.save()
        return Response({"message": "Password changed"}, status=200)
