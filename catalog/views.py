"""Представления API."""

from rest_framework import viewsets

from .models import Item
from .serializers import ItemSerializer


class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог: список и карточка предмета, доступны без входа."""

    queryset = Item.objects.select_related("era")
    serializer_class = ItemSerializer
