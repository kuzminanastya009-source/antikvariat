"""Настройка приложения «Каталог»."""

from django.apps import AppConfig


class CatalogConfig(AppConfig):
    """Каталог антиквариата и ценовые предложения."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "catalog"
    verbose_name = "Антиквариат"
