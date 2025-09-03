from rest_framework import generics
from .models import Category, Product, ProductVariant, VariantOption
from .serializers import (
    CategorySerializer, ProductSerializer,
    ProductVariantSerializer, VariantOptionSerializer
)

# Category CRUD
class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


# Product CRUD 
class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.all().order_by("-created_at")
    serializer_class = ProductSerializer


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


# Product Variants 
class ProductVariantListCreateView(generics.ListCreateAPIView):
    queryset = ProductVariant.objects.all()
    serializer_class = ProductVariantSerializer


class ProductVariantDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ProductVariant.objects.all()
    serializer_class = ProductVariantSerializer


# Variant Options 
class VariantOptionListCreateView(generics.ListCreateAPIView):
    queryset = VariantOption.objects.all()
    serializer_class = VariantOptionSerializer


class VariantOptionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = VariantOption.objects.all()
    serializer_class = VariantOptionSerializer
