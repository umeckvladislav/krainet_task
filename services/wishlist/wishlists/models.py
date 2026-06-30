import uuid
from decimal import Decimal

from django.db import models


class Wishlist(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id = models.UUIDField(db_index=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "wishlists"
        ordering = ["-is_primary", "-created_at"]

    def __str__(self) -> str:
        return self.title


class WishlistItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    wishlist = models.ForeignKey(Wishlist, related_name="items", on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    link = models.URLField(blank=True, default="")
    description = models.TextField(blank=True, default="")
    estimated_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "wishlist_items"
        ordering = ["created_at"]

    def __str__(self) -> str:
        return self.title
