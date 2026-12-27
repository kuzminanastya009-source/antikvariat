"""Модели: эпоха, предмет антиквариата и ценовое предложение."""

from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from simple_history.models import HistoricalRecords


class Era(models.Model):
    """Эпоха, к которой относится предмет."""

    name = models.CharField("название", max_length=100, unique=True)

    class Meta:
        verbose_name = "эпоха"
        verbose_name_plural = "эпохи"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Item(models.Model):
    """Предмет антиквариата в каталоге."""

    title = models.CharField("название", max_length=200)
    era = models.ForeignKey(
        Era, on_delete=models.PROTECT, related_name="items", verbose_name="эпоха"
    )
    min_offer = models.DecimalField(
        "минимальная цена, ₽",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    certified = models.BooleanField("есть сертификат", default=False)
    year = models.PositiveSmallIntegerField("год создания")
    sold = models.BooleanField("продан", default=False)

    history = HistoricalRecords(verbose_name="история предмета")

    class Meta:
        verbose_name = "предмет"
        verbose_name_plural = "предметы"
        # id нужен, чтобы порядок не менялся у предметов с одинаковым названием.
        ordering = ["title", "id"]
        indexes = [models.Index(fields=["year"], name="item_year_idx")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(min_offer__gt=0), name="min_offer_positive"
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.year})"


class Offer(models.Model):
    """Ценовое предложение коллекционера по предмету."""

    item = models.ForeignKey(
        Item, on_delete=models.PROTECT, related_name="offers", verbose_name="предмет"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="offers",
        verbose_name="покупатель",
    )
    amount = models.DecimalField("сумма, ₽", max_digits=12, decimal_places=2)
    created_at = models.DateTimeField("отправлено", auto_now_add=True)

    class Meta:
        verbose_name = "ценовое предложение"
        verbose_name_plural = "ценовые предложения"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Предложение №{self.pk}: {self.amount} ₽"
