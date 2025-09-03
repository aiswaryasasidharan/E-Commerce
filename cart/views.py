from django.shortcuts import render
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Cart, CartItem, Wishlist
from .serializers import CartSerializer, CartItemSerializer, WishlistSerializer
from django.shortcuts import get_object_or_404
from products.models import Product, VariantOption


class GetOrCreateCartMixin:
    def get_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

# Cart  list (single cart per user)
class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        cart = Cart.objects.get_or_create(user=request.user)[0]
        ser = CartSerializer(cart)
        return Response(ser.data)


# Add item to cart
class AddCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        # expected: product_id, quantity, options: [option_ids]
        data = request.data.copy()
        cart = Cart.objects.get_or_create(user=request.user)[0]
        data['cart'] = cart.id  #  use in serializer
        data['product_id'] = data.get('product_id') or data.get('product')
        # serializer create we need cart pass via context
        ser = CartItemSerializer(data=data, context={'request': request})
        if ser.is_valid():
            # override create to attach cart instance
            validated = ser.validated_data
            # Manual create ( ManyToMany options)
            product = validated['product']
            quantity = validated.get('quantity', 1)
            options = validated.get('options', [])
            item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': quantity})
            if not created:
                item.quantity = quantity
                item.save()
            # serializer returned objects
            item.options.set(options)
            item.save()
            return Response(CartItemSerializer(item).data, status=201)
        return Response(ser.errors, status=400)


# Update cart item
class UpdateCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def put(self, request, pk):
        cart = Cart.objects.get_or_create(user=request.user)[0]
        item = get_object_or_404(CartItem, pk=pk, cart=cart)
        ser = CartItemSerializer(item, data=request.data, partial=True, context={'request': request})
        if ser.is_valid():
            ser.save()
            return Response(ser.data)
        return Response(ser.errors, status=400)


# Remove cart item
class RemoveCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def delete(self, request, pk):
        cart = Cart.objects.get_or_create(user=request.user)[0]
        item = get_object_or_404(CartItem, pk=pk, cart=cart)
        item.delete()
        return Response({'message':'removed'}, status=204)


# Wishlist endpoints
class WishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        ser = WishlistSerializer(wishlist)
        return Response(ser.data)

class AddToWishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        product_id = request.data.get('product_id')
        if not product_id:
            return Response({'detail':'product_id required'}, status=400)
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        product = get_object_or_404(Product, pk=product_id)
        wishlist.products.add(product)
        return Response({'message':'added'}, status=201)

class RemoveFromWishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        product_id = request.data.get('product_id')
        if not product_id:
            return Response({'detail':'product_id required'}, status=400)
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        product = get_object_or_404(Product, pk=product_id)
        wishlist.products.remove(product)
        return Response({'message':'removed'}, status=200)
