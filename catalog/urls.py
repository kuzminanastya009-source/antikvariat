"""Адреса API."""

from rest_framework.routers import DefaultRouter

from .views import ItemViewSet, OfferViewSet

router = DefaultRouter()
router.register("items", ItemViewSet)
router.register("offers", OfferViewSet, basename="offer")

urlpatterns = router.urls
