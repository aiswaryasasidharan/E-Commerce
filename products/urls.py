from django.urls import path
from .views import (
    CategoryListCreateView, CategoryDetailView,
    ProductListCreateView, ProductDetailView,
    ProductVariantListCreateView, ProductVariantDetailView,
    VariantOptionListCreateView, VariantOptionDetailView
)

urlpatterns = [
    # Categories
    path("categories/", CategoryListCreateView.as_view(), name="category-list"),
    path("categories/<int:pk>/", CategoryDetailView.as_view(), name="category-detail"),

    # Products
    path("products/", ProductListCreateView.as_view(), name="product-list"),
    path("products/<int:pk>/", ProductDetailView.as_view(), name="product-detail"),

    # Variants
    path("variants/", ProductVariantListCreateView.as_view(), name="variant-list"),
    path("variants/<int:pk>/", ProductVariantDetailView.as_view(), name="variant-detail"),

    # Options
    path("options/", VariantOptionListCreateView.as_view(), name="option-list"),
    path("options/<int:pk>/", VariantOptionDetailView.as_view(), name="option-detail"),
]

