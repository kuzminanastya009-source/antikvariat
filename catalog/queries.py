"""Два сложных запроса с Q-объектами."""

from django.db.models import Q

from .models import Item


def certified_or_cheap(era_id, max_price):
    """Сертифицированные или доступные по цене предметы эпохи, кроме проданных."""
    return Item.objects.filter(
        Q(era_id=era_id)
        & (Q(certified=True) | Q(min_offer__lte=max_price))
        & ~Q(sold=True)
    )


def old_or_cheap(era_id, max_price):
    """Предметы до 1900 года или недорогие предметы эпохи, но только с сертификатом."""
    return Item.objects.filter(
        (Q(year__lt=1900) | (Q(era_id=era_id) & Q(min_offer__lte=max_price)))
        & ~Q(certified=False)
    )
