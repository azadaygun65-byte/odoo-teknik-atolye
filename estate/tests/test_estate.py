from psycopg2 import IntegrityError

from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestEstate(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buyer = cls.env["res.partner"].create({"name": "Test Alici"})
        cls.other_buyer = cls.env["res.partner"].create({"name": "Diger Alici"})
        cls.property = cls.env["estate.property"].create({
            "name": "Test Ilan",
            "expected_price": 1_000_000,
            "living_area": 120,
            "garden_area": 30,
        })

    def _offer(self, price, partner=None):
        return self.env["estate.property.offer"].create({
            "property_id": self.property.id,
            "partner_id": (partner or self.buyer).id,
            "price": price,
        })

    def test_total_area_is_computed(self):
        self.assertEqual(self.property.total_area, 150)
        self.property.garden_area = 50
        self.assertEqual(self.property.total_area, 170)

    def test_new_property_defaults_to_new_state(self):
        self.assertEqual(self.property.state, "new")

    def test_accept_offer_sets_buyer_and_price(self):
        offer = self._offer(950_000)
        offer.accept_offer()
        self.assertEqual(offer.status, "accepted")
        self.assertEqual(self.property.state, "offer_accepted")
        self.assertEqual(self.property.buyer_id, self.buyer)
        self.assertEqual(self.property.selling_price, 950_000)

    def test_cannot_accept_two_offers(self):
        self._offer(950_000).accept_offer()
        with self.assertRaises(UserError):
            self._offer(990_000, self.other_buyer).accept_offer()

    def test_cannot_refuse_accepted_offer(self):
        offer = self._offer(950_000)
        offer.accept_offer()
        with self.assertRaises(UserError):
            offer.refuse_offer()

    def test_refuse_offer(self):
        offer = self._offer(800_000)
        offer.refuse_offer()
        self.assertEqual(offer.status, "refused")

    def test_selling_price_below_90_percent_is_rejected(self):
        with self.assertRaises(ValidationError):
            self._offer(850_000).accept_offer()

    def test_sell_and_cancel_rules(self):
        self.property.sell_property()
        self.assertEqual(self.property.state, "sold")
        with self.assertRaises(UserError):
            self.property.cancel_property()

        cancelled = self.property.copy({"name": "Iptal Ilan"})
        cancelled.cancel_property()
        self.assertEqual(cancelled.state, "cancelled")
        with self.assertRaises(UserError):
            cancelled.sell_property()

    @mute_logger("odoo.sql_db")
    def test_expected_price_must_be_positive(self):
        with self.assertRaises(IntegrityError):
            with self.env.cr.savepoint():
                self.env["estate.property"].create({"name": "Bedava", "expected_price": 0})
