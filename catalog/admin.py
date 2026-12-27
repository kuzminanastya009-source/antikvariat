"""Админ-панель для менеджера магазина."""

from django.contrib import admin
from django.db.models import Count
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Era, Item, Offer
from .resources import ItemResource, OfferResource


class ItemInline(admin.TabularInline):
    """Предметы на странице эпохи."""

    model = Item
    extra = 0
    show_change_link = True


@admin.register(Era)
class EraAdmin(admin.ModelAdmin):
    """Эпохи вместе с их предметами."""

    list_display = ["name"]
    search_fields = ["name"]
    inlines = [ItemInline]


@admin.register(Item)
class ItemAdmin(ExportMixin, SimpleHistoryAdmin):
    """Каталог: поиск, фильтры, история и выгрузка в Excel."""

    list_display = [
        "title", "era", "year", "min_offer", "certified", "sold", "offers_count",
    ]
    search_fields = ["title"]
    list_filter = ["era", "certified", "sold"]
    list_select_related = ["era"]
    autocomplete_fields = ["era"]
    fieldsets = [
        ("Описание", {"fields": ["title", "era", "year"]}),
        ("Продажа", {"fields": ["min_offer", "certified", "sold"]}),
    ]
    history_list_display = ["min_offer", "sold"]
    resource_classes = [ItemResource]
    formats = [XLSX]

    def get_queryset(self, request):
        """Сразу посчитать предложения, чтобы не делать запрос на каждую строку."""
        return super().get_queryset(request).annotate(offers_total=Count("offers"))

    @admin.display(description="Предложений", ordering="offers_total")
    def offers_count(self, item):
        """Количество предложений по предмету."""
        return item.offers_total

    def get_export_queryset(self, request):
        """Выгружать только непроданные предметы."""
        return super().get_export_queryset(request).filter(sold=False)


@admin.register(Offer)
class OfferAdmin(ExportMixin, admin.ModelAdmin):
    """Предложения: менеджер их просматривает, но не меняет."""

    list_display = ["id", "item", "owner", "amount", "created_at"]
    search_fields = ["item__title", "owner__username", "owner__last_name"]
    list_filter = ["item__era", "created_at"]
    list_select_related = ["item", "owner"]
    resource_classes = [OfferResource]
    formats = [XLSX]

    def has_add_permission(self, request):
        """Предложения отправляют только коллекционеры через API."""
        return False

    def has_change_permission(self, request, obj=None):
        """Принятую сумму менять нельзя."""
        return False

    def get_export_queryset(self, request):
        """Выгружать только предложения по непроданным предметам."""
        queryset = super().get_export_queryset(request)
        return queryset.filter(item__sold=False).select_related("item", "owner")
