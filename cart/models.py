from django.db import models
from django.conf import settings
from products.models import Product, VariantOption

User = settings.AUTH_USER_MODEL


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cart")
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def total_price(self):
        """Return total price of all items in the cart"""
        return sum(item.total_price for item in self.items.all())

    def __str__(self):
        return f"Cart({self.user})"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    options = models.ManyToManyField(VariantOption, blank=True)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def unit_price(self):
        """Base price + extra_price of selected options"""
        opt_extra = sum(o.extra_price for o in self.options.all())
        return self.product.base_price + opt_extra

    @property
    def total_price(self):
        """Price × Quantity"""
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    class Meta:
        unique_together = ("cart", "product")


class Wishlist(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="wishlist")
    products = models.ManyToManyField(Product, blank=True, related_name="wishlisted_by")

    def __str__(self):
        return f"Wishlist({self.user})"


