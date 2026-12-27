"""Админ-панель для менеджера магазина."""

from django.contrib import admin
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Era, Item
from .resources import ItemResource


@admin.register(Era)
class EraAdmin(admin.ModelAdmin):
    """Эпохи."""


@admin.register(Item)
class ItemAdmin(ExportMixin, SimpleHistoryAdmin):
    """Предметы, история и выгрузка в Excel."""

    history_list_display = ["min_offer", "sold"]
    resource_classes = [ItemResource]
    formats = [XLSX]

    def get_export_queryset(self, request):
        """Выгружать только непроданные предметы."""
        return super().get_export_queryset(request).filter(sold=False)
