"""Сериализаторы и бизнес-правила."""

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
        extra_kwargs = {
            "min_offer": {
                "error_messages": {
                    "min_value": "Минимальная цена должна быть больше нуля."
                }
            }
        }


class OfferSerializer(serializers.ModelSerializer):
    """Предложение: предмет передаётся в JSON."""

    item_title = serializers.CharField(source="item.title", read_only=True)
    owner = serializers.CharField(source="owner.username", read_only=True)

    class Meta:
        model = Offer
        fields = ["id", "item", "item_title", "owner", "amount", "created_at"]

    def validate(self, attrs):
        """Проверить, что предмет не продан и сумма не ниже минимальной."""
        item = attrs["item"]
        if item.sold:
            raise serializers.ValidationError(
                {"item": "Предмет продан, предложения по нему закрыты."}
            )
        if attrs["amount"] < item.min_offer:
            raise serializers.ValidationError(
                {"amount": f"Предложение должно быть не ниже {item.min_offer} ₽."}
            )
        return attrs


class ItemOfferSerializer(OfferSerializer):
    """Предложение для create-offers: предмет берётся из адреса."""

    class Meta(OfferSerializer.Meta):
        read_only_fields = ["item"]

    def validate(self, attrs):
        """Добавить предмет из адреса и выполнить те же проверки."""
        attrs["item"] = self.context["item"]
        return super().validate(attrs)
