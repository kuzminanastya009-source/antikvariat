"""Представления API."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, viewsets
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated

from .filters import ItemFilter
from .models import Item, Offer
from .serializers import ItemSerializer, OfferSerializer


class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог: список и карточка предмета, доступны без входа."""

    queryset = Item.objects.select_related("era")
    serializer_class = ItemSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = ItemFilter
    search_fields = ["title"]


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
