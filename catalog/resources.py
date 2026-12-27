"""Настройка выгрузки в Excel."""

from import_export import fields, resources
from import_export.widgets import DecimalWidget, IntegerWidget

from .models import Item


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

    class Meta:
        model = Item
        fields = [
            "id", "title", "era", "year", "certified", "min_offer", "offers_count",
        ]
        export_order = fields

    def dehydrate_certified(self, item):
        """Показать «Да» или «Нет» вместо True и False."""
        return "Да" if item.certified else "Нет"

    def dehydrate_offers_count(self, item):
        """Посчитать предложения по предмету."""
        return item.offers.count()
