"""Сериализаторы."""

from rest_framework import serializers

from .models import Item, Offer


class ItemSerializer(serializers.ModelSerializer):
    """Предмет каталога."""

    era_name = serializers.CharField(source="era.name", read_only=True)

    class Meta:
        model = Item
        fields = [
            "id", "title", "era", "era_name", "min_offer", "certified", "year", "sold",
        ]


class OfferSerializer(serializers.ModelSerializer):
    """Предложение: предмет передаётся в JSON."""

    item_title = serializers.CharField(source="item.title", read_only=True)
    owner = serializers.CharField(source="owner.username", read_only=True)

    class Meta:
        model = Offer
        fields = ["id", "item", "item_title", "owner", "amount", "created_at"]
