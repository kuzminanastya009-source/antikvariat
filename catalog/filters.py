"""Фильтры каталога."""

from django_filters import rest_framework as filters

from .models import Item


class ItemFilter(filters.FilterSet):
    """Пять фильтров: era, certified, year_max, price_max, sold."""

    year_max = filters.NumberFilter(field_name="year", lookup_expr="lte")
    price_max = filters.NumberFilter(field_name="min_offer", lookup_expr="lte")

    class Meta:
        model = Item
        fields = ["era", "certified", "sold"]
