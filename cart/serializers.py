from rest_framework import serializers
from .models import Cart, CartItem, Wishlist
from products.serializers import ProductSerializer, VariantOptionSerializer
from products.models import Product, VariantOption



class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), write_only=True, source='product')
    options = serializers.PrimaryKeyRelatedField(queryset=VariantOption.objects.all(), many=True, required=False)

    class Meta:
        model = CartItem
        fields = ['id','product','product_id','options','quantity']

    def create(self, validated_data):
        options = validated_data.pop('options', [])
        cart = validated_data['cart']
        product = validated_data['product']
        #  update quantity OR create new
        item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': validated_data.get('quantity',1)})
        if not created:
            item.quantity = validated_data.get('quantity', item.quantity)
            item.save()
        # replace options 
        item.options.set(options)
        return item

    def update(self, instance, validated_data):
        options = validated_data.get('options', None)
        qty = validated_data.get('quantity', instance.quantity)
        instance.quantity = qty
        instance.save()
        if options is not None:
            instance.options.set(options)
        return instance


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id','user','items','total']

    def get_total(self, obj):
        return obj.total_price


class WishlistSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)
    product_ids = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), many=True, write_only=True, required=False)

    class Meta:
        model = Wishlist
        fields = ['id','products','product_ids']

    def update(self, instance, validated_data):
        pids = validated_data.get('product_ids', None)
        if pids is not None:
            instance.products.set(pids)
        return instance
