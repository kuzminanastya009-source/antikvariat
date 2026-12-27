"""Тесты API."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from rest_framework.test import APITestCase

from .models import Era, Item, Offer


class OfferTests(APITestCase):
    """Предложения коллекционеров."""

    def setUp(self):
        """Создать двух пользователей и предмет с ценой в копейках."""
        user_model = get_user_model()
        self.anna = user_model.objects.create_user(username="anna")
        self.boris = user_model.objects.create_user(username="boris")
        self.era = Era.objects.create(name="Модерн")
        self.item = Item.objects.create(
            title="Ваза", era=self.era, min_offer=Decimal("15000.05"), year=1905
        )

    def test_create_offer(self):
        """Верный запрос: 201, в базе одна запись с правильным владельцем."""
        self.client.force_authenticate(user=self.anna)
        payload = {"item": self.item.pk, "amount": "20000.00"}
        response = self.client.post("/api/offers/", payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Offer.objects.get().owner, self.anna)

    def test_minimum_price(self):
        """На копейку ниже порога — 400, ровно порог — 201."""
        self.client.force_authenticate(user=self.anna)
        payload = {"item": self.item.pk, "amount": "15000.04"}
        bad = self.client.post("/api/offers/", payload)
        self.assertEqual(bad.status_code, 400)
        self.assertIn("amount", bad.data)
        self.assertEqual(Offer.objects.count(), 0)

        payload["amount"] = "15000.05"
        good = self.client.post("/api/offers/", payload)
        self.assertEqual(good.status_code, 201)
        self.assertEqual(Offer.objects.get().amount, Decimal("15000.05"))

    def test_guest_cannot_create_offer(self):
        """Без входа: 403, запись не появилась."""
        payload = {"item": self.item.pk, "amount": "20000.00"}
        response = self.client.post("/api/offers/", payload)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Offer.objects.count(), 0)

    def test_user_sees_only_own_offers(self):
        """В списке только свои записи, в базе остаются обе."""
        own = Offer.objects.create(item=self.item, owner=self.anna, amount=16000)
        Offer.objects.create(item=self.item, owner=self.boris, amount=17000)
        self.client.force_authenticate(user=self.anna)
        response = self.client.get("/api/offers/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([row["id"] for row in response.data["results"]], [own.pk])
        self.assertEqual(Offer.objects.count(), 2)

    def test_sold_item(self):
        """По проданному предмету предложение не принимается."""
        self.item.sold = True
        self.item.save()
        self.client.force_authenticate(user=self.anna)
        payload = {"item": self.item.pk, "amount": "20000.00"}
        response = self.client.post("/api/offers/", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("item", response.data)
        self.assertEqual(Offer.objects.count(), 0)

    def test_min_offer_is_positive(self):
        """Менеджер не может добавить предмет с нулевой ценой."""
        manager = get_user_model().objects.create_user(username="manager")
        manager.user_permissions.add(Permission.objects.get(codename="add_item"))
        self.client.force_authenticate(user=manager)
        payload = {
            "title": "Монета", "era": self.era.pk, "min_offer": "0.00", "year": 1750,
        }
        bad = self.client.post("/api/items/", payload)
        self.assertEqual(bad.status_code, 400)
        self.assertIn("min_offer", bad.data)
        self.assertEqual(Item.objects.count(), 1)

        payload["min_offer"] = "0.01"
        self.assertEqual(self.client.post("/api/items/", payload).status_code, 201)

    def test_create_offers_action(self):
        """Предмет берётся из адреса, владелец — вошедший пользователь."""
        url = f"/api/items/{self.item.pk}/create-offers/"
        self.assertEqual(self.client.post(url, {"amount": "20000"}).status_code, 403)

        self.client.force_authenticate(user=self.anna)
        self.assertEqual(self.client.post(url, {"amount": "1.00"}).status_code, 400)
        self.assertEqual(Offer.objects.count(), 0)

        self.assertEqual(self.client.post(url, {"amount": "20000"}).status_code, 201)
        offer = Offer.objects.get()
        self.assertEqual(offer.item, self.item)
        self.assertEqual(offer.owner, self.anna)
