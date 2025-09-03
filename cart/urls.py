from django.urls import path
from .views import (
    CartView, AddCartItemView, UpdateCartItemView, RemoveCartItemView,
    WishlistView, AddToWishlistView, RemoveFromWishlistView
)

urlpatterns = [
    path('', CartView.as_view(), name='cart-detail'),
    path('items/add/', AddCartItemView.as_view(), name='cart-add'),
    path('items/<int:pk>/update/', UpdateCartItemView.as_view(), name='cart-item-update'),
    path('items/<int:pk>/remove/', RemoveCartItemView.as_view(), name='cart-item-remove'),

    path('wishlist/', WishlistView.as_view(), name='wishlist-detail'),
    path('wishlist/add/', AddToWishlistView.as_view(), name='wishlist-add'),
    path('wishlist/remove/', RemoveFromWishlistView.as_view(), name='wishlist-remove'),
]
