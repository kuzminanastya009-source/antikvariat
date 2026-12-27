"""Настройка выгрузки в Excel."""

from django.utils import timezone
from import_export import fields, resources
from import_export.widgets import DecimalWidget, IntegerWidget

from .models import Item, Offer


class ItemResource(resources.ModelResource):
    """Каталог непроданных предметов."""

    id = fields.Field(
        attribute="id", column_name="№ предмета", widget=IntegerWidget()
    )
    title = fields.Field(attribute="title", column_name="Предмет")
    era = fields.Field(attribute="era__name", column_name="Эпоха")
    year = fields.Field(attribute="year", column_name="Год", widget=IntegerWidget())
    certified = fields.Field(column_name="Сертификат")
    min_offer = fields.Field(
        attribute="min_offer", column_name="Минимальная цена, ₽", widget=DecimalWidget()
    )
    offers_count = fields.Field(column_name="Предложений")
    best_offer = fields.Field(column_name="Лучшее предложение, ₽")

    class Meta:
        model = Item
        fields = [
            "id", "title", "era", "year", "certified",
            "min_offer", "offers_count", "best_offer",
        ]
        export_order = fields

    def dehydrate_certified(self, item):
        """Показать «Да» или «Нет» вместо True и False."""
        return "Да" if item.certified else "Нет"

    def dehydrate_offers_count(self, item):
        """Посчитать предложения по предмету."""
        return item.offers.count()

    def dehydrate_best_offer(self, item):
        """Найти самую высокую предложенную сумму."""
        best = item.offers.order_by("-amount").first()
        return best.amount if best else "нет"


class OfferResource(resources.ModelResource):
    """Предложения по непроданным предметам."""

    id = fields.Field(
        attribute="id", column_name="№ предложения", widget=IntegerWidget()
    )
    item = fields.Field(attribute="item__title", column_name="Предмет")
    owner = fields.Field(column_name="Покупатель")
    created_at = fields.Field(column_name="Дата")
    min_offer = fields.Field(
        attribute="item__min_offer",
        column_name="Минимальная цена сейчас, ₽",
        widget=DecimalWidget(),
    )
    amount = fields.Field(
        attribute="amount", column_name="Предложено, ₽", widget=DecimalWidget()
    )
    status = fields.Field(column_name="Статус")

    class Meta:
        model = Offer
        fields = ["id", "item", "owner", "created_at", "min_offer", "amount", "status"]
        export_order = fields

    def dehydrate_owner(self, offer):
        """Показать имя и фамилию, а если их нет — логин."""
        return offer.owner.get_full_name() or offer.owner.username

    def dehydrate_created_at(self, offer):
        """Показать дату в виде ДД.ММ.ГГГГ."""
        return timezone.localtime(offer.created_at).strftime("%d.%m.%Y")

    def dehydrate_status(self, offer):
        """Сравнить сумму с минимальной ценой, которая действует сейчас."""
        if offer.amount < offer.item.min_offer:
            return "Ниже текущей цены"
        return "Подходит"
