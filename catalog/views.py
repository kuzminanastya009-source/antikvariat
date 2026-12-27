"""Представления API."""

from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.permissions import (
    DjangoModelPermissionsOrAnonReadOnly,
    IsAuthenticated,
)
from rest_framework.response import Response

from .filters import ItemFilter
from .models import Item, Offer
from .serializers import ItemOfferSerializer, ItemSerializer, OfferSerializer


class ItemViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.ReadOnlyModelViewSet,
):
    """Каталог: читают все, добавляет и меняет только сотрудник с правами."""

    queryset = Item.objects.select_related("era")
    serializer_class = ItemSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = ItemFilter
    search_fields = ["title"]

    @action(methods=["GET"], detail=False)
    def certified(self, request):
        """Предметы с сертификатом."""
        items = self.filter_queryset(self.get_queryset()).filter(certified=True)
        page = self.paginate_queryset(items)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(
        methods=["POST"],
        detail=True,
        url_path="create-offers",
        permission_classes=[IsAuthenticated],
        serializer_class=ItemOfferSerializer,
    )
    def create_offers(self, request, pk=None):
        """Отправить ценовое предложение (item берётся из URL)."""
        context = self.get_serializer_context()
        context["item"] = get_object_or_404(Item, pk=pk)
        serializer = self.get_serializer(data=request.data, context=context)
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OfferViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Личные предложения вошедшего пользователя."""

    serializer_class = OfferSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Вернуть только предложения вошедшего пользователя."""
        offers = Offer.objects.filter(owner=self.request.user)
        return offers.select_related("item", "owner")

    def perform_create(self, serializer):
        """Владельцем всегда становится вошедший пользователь."""
        serializer.save(owner=self.request.user)
