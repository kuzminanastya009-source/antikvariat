"""Настройка приложения «Каталог»."""

from django.apps import AppConfig
from django.db.backends.signals import connection_created

from .sqlite_search import register_like


class CatalogConfig(AppConfig):
    """Каталог антиквариата и ценовые предложения."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "catalog"
    verbose_name = "Антиквариат"

    def ready(self):
        """При каждом подключении к базе включить поиск без учёта регистра."""
        connection_created.connect(register_like)
