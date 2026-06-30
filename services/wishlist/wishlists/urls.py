from django.urls import path

from wishlists.views import (
    InternalWishlistDetailView,
    WishlistDetailView,
    WishlistItemDetailView,
    WishlistItemListCreateView,
    WishlistListCreateView,
    WishlistSetPrimaryView,
)

urlpatterns = [
    path("", WishlistListCreateView.as_view(), name="wishlist-list"),
    path("<uuid:wishlist_id>/", WishlistDetailView.as_view(), name="wishlist-detail"),
    path("<uuid:wishlist_id>/set-primary/", WishlistSetPrimaryView.as_view(), name="wishlist-set-primary"),
    path("<uuid:wishlist_id>/items/", WishlistItemListCreateView.as_view(), name="wishlist-items"),
    path(
        "<uuid:wishlist_id>/items/<uuid:item_id>/",
        WishlistItemDetailView.as_view(),
        name="wishlist-item-detail",
    ),
    path("internal/<uuid:wishlist_id>/", InternalWishlistDetailView.as_view(), name="internal-wishlist"),
]
