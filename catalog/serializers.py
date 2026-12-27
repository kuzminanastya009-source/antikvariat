"""Сериализаторы."""

from rest_framework import serializers

from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    """Предмет каталога."""

    era_name = serializers.CharField(source="era.name", read_only=True)

    class Meta:
        model = Item
        fields = [
            "id", "title", "era", "era_name", "min_offer", "certified", "year", "sold",
        ]
