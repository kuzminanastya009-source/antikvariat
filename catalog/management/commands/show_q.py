"""Команда показывает результат двух запросов с Q-объектами."""

from django.core.management.base import BaseCommand

from catalog.models import Item
from catalog.queries import certified_or_cheap, old_or_cheap

ERA_ID = 2
MAX_PRICE = 20000


class Command(BaseCommand):
    """Вывести, какие предметы попали в выборку, а какие нет."""

    help = "Показывает результат запросов с Q-объектами"

    def handle(self, *args, **options):
        """Выполнить оба запроса для эпохи 2 и цены 20000."""
        self.show("Запрос 1", certified_or_cheap(ERA_ID, MAX_PRICE))
        self.show("Запрос 2", old_or_cheap(ERA_ID, MAX_PRICE))

    def show(self, name, found):
        """Напечатать каждый предмет с пометкой + или -."""
        self.stdout.write(f"\n{name}: эпоха {ERA_ID}, цена до {MAX_PRICE}")
        found_ids = set(found.values_list("id", flat=True))
        for item in Item.objects.order_by("id"):
            mark = "+" if item.id in found_ids else "-"
            self.stdout.write(
                f"{mark} id={item.id} {item.title}: эпоха={item.era_id}, "
                f"год={item.year}, цена={item.min_offer}, "
                f"сертификат={item.certified}, продан={item.sold}"
            )
