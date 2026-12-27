"""Команда загружает каталог, пользователей и предложения для проверки."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.core.management.base import BaseCommand

from catalog.models import Offer

DEMO_PASSWORD = "Antik-2026"
USERS = [
    ("anna", "Анна", "Белова"),
    ("boris", "Борис", "Орлов"),
    ("manager", "Мария", "Котова"),
    ("admin", "Главный", "Администратор"),
]
OFFERS = [
    ("anna", 7, "15000.00"),
    ("anna", 1, "46000.00"),
    ("boris", 7, "17500.00"),
    ("boris", 10, "9000.00"),
]


class Command(BaseCommand):
    """Заполнить базу тестовыми данными."""

    help = "Загружает тестовые данные"

    def handle(self, *args, **options):
        """Выполнить команду. При повторном запуске ничего не менять."""
        user_model = get_user_model()
        if user_model.objects.filter(username="anna").exists():
            self.stdout.write("Тестовые данные уже загружены.")
            return

        call_command("loaddata", "demo")
        # Записать в историю начальное состояние предметов.
        call_command("populate_history", "--auto")
        for username, first_name, last_name in USERS:
            user_model.objects.create_user(
                username=username,
                password=DEMO_PASSWORD,
                first_name=first_name,
                last_name=last_name,
                is_staff=username in ("manager", "admin"),
                is_superuser=username == "admin",
            )

        # Менеджер ведёт каталог, а предложения только смотрит.
        permissions = Permission.objects.filter(
            codename__in=[
                "view_era", "add_era", "change_era",
                "view_item", "add_item", "change_item",
                "view_offer",
            ]
        )
        user_model.objects.get(username="manager").user_permissions.set(permissions)

        for username, item_id, amount in OFFERS:
            Offer.objects.create(
                owner=user_model.objects.get(username=username),
                item_id=item_id,
                amount=Decimal(amount),
            )
        self.stdout.write("Пользователи и предложения созданы.")
