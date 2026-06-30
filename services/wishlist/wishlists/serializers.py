from rest_framework import serializers

from wishlists.models import Wishlist, WishlistItem


class WishlistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WishlistItem
        fields = ["id", "title", "link", "description", "estimated_price", "created_at"]
        read_only_fields = ["id", "created_at"]


class WishlistSerializer(serializers.ModelSerializer):
    items = WishlistItemSerializer(many=True, read_only=True)

    class Meta:
        model = Wishlist
        fields = ["id", "user_id", "title", "description", "is_primary", "items", "created_at", "updated_at"]
        read_only_fields = ["id", "user_id", "is_primary", "created_at", "updated_at"]
