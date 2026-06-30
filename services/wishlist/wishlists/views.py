from uuid import UUID

from django.db import transaction
from django.shortcuts import get_object_or_404
from pydantic import ValidationError as PydanticValidationError
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from shared.permissions import IsInternalService
from wishlists.models import Wishlist, WishlistItem
from wishlists.schemas import (
    WishlistCreateRequest,
    WishlistItemCreateRequest,
    WishlistItemUpdateRequest,
    WishlistUpdateRequest,
)
from wishlists.serializers import WishlistItemSerializer, WishlistSerializer


def pydantic_error_response(exc: PydanticValidationError) -> Response:
    return Response({"detail": exc.errors()}, status=status.HTTP_400_BAD_REQUEST)


def get_user_wishlist(user_id: UUID, wishlist_id: UUID) -> Wishlist:
    return get_object_or_404(Wishlist, id=wishlist_id, user_id=user_id)


class WishlistListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wishlists = Wishlist.objects.filter(user_id=request.user.id).prefetch_related("items")
        return Response(WishlistSerializer(wishlists, many=True).data)

    def post(self, request):
        try:
            payload = WishlistCreateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        with transaction.atomic():
            is_first = not Wishlist.objects.filter(user_id=request.user.id).exists()
            wishlist = Wishlist.objects.create(
                user_id=request.user.id,
                title=payload.title,
                description=payload.description,
                is_primary=is_first,
            )
        return Response(WishlistSerializer(wishlist).data, status=status.HTTP_201_CREATED)


class WishlistDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, wishlist_id: UUID):
        wishlist = get_user_wishlist(request.user.id, wishlist_id)
        return Response(WishlistSerializer(wishlist).data)

    def patch(self, request, wishlist_id: UUID):
        try:
            payload = WishlistUpdateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        wishlist = get_user_wishlist(request.user.id, wishlist_id)
        if payload.title is not None:
            wishlist.title = payload.title
        if payload.description is not None:
            wishlist.description = payload.description
        wishlist.save()
        return Response(WishlistSerializer(wishlist).data)

    def delete(self, request, wishlist_id: UUID):
        wishlist = get_user_wishlist(request.user.id, wishlist_id)
        was_primary = wishlist.is_primary
        user_id = wishlist.user_id
        wishlist.delete()
        if was_primary:
            next_wishlist = Wishlist.objects.filter(user_id=user_id).first()
            if next_wishlist:
                next_wishlist.is_primary = True
                next_wishlist.save(update_fields=["is_primary"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class WishlistSetPrimaryView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, wishlist_id: UUID):
        wishlist = get_user_wishlist(request.user.id, wishlist_id)
        Wishlist.objects.filter(user_id=request.user.id, is_primary=True).update(is_primary=False)
        wishlist.is_primary = True
        wishlist.save(update_fields=["is_primary"])
        return Response(WishlistSerializer(wishlist).data)


class WishlistItemListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, wishlist_id: UUID):
        try:
            payload = WishlistItemCreateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        wishlist = get_user_wishlist(request.user.id, wishlist_id)
        item = WishlistItem.objects.create(
            wishlist=wishlist,
            title=payload.title,
            link=payload.link,
            description=payload.description,
            estimated_price=payload.estimated_price,
        )
        return Response(WishlistItemSerializer(item).data, status=status.HTTP_201_CREATED)


class WishlistItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, wishlist_id: UUID, item_id: UUID):
        try:
            payload = WishlistItemUpdateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        wishlist = get_user_wishlist(request.user.id, wishlist_id)
        item = get_object_or_404(WishlistItem, id=item_id, wishlist=wishlist)
        if payload.title is not None:
            item.title = payload.title
        if payload.link is not None:
            item.link = payload.link
        if payload.description is not None:
            item.description = payload.description
        if payload.estimated_price is not None:
            item.estimated_price = payload.estimated_price
        item.save()
        return Response(WishlistItemSerializer(item).data)

    def delete(self, request, wishlist_id: UUID, item_id: UUID):
        wishlist = get_user_wishlist(request.user.id, wishlist_id)
        item = get_object_or_404(WishlistItem, id=item_id, wishlist=wishlist)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class InternalWishlistDetailView(APIView):
    permission_classes = [IsInternalService]

    def get(self, request, wishlist_id: UUID):
        user_id = request.query_params.get("user_id")
        queryset = Wishlist.objects.prefetch_related("items")
        if user_id:
            wishlist = get_object_or_404(queryset, id=wishlist_id, user_id=user_id)
        else:
            wishlist = get_object_or_404(queryset, id=wishlist_id)
        return Response(WishlistSerializer(wishlist).data)
