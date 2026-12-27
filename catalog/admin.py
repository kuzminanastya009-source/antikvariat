"""Админ-панель для менеджера магазина."""

from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Era, Item


@admin.register(Era)
class EraAdmin(admin.ModelAdmin):
    """Эпохи."""


@admin.register(Item)
class ItemAdmin(SimpleHistoryAdmin):
    """Предметы и история их изменений."""

    history_list_display = ["min_offer", "sold"]
