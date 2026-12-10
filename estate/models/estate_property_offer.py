from odoo import fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Gayrimenkul Teklif Tablosu"

    price = fields.Float(required=True)
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    status = fields.Selection(
        selection=[
            ("accepted", "Kabul Edildi"),
            ("refused", "Reddedildi"),
        ],
    )

    _check_offer_price = models.Constraint(
        "CHECK(price > 0)",
        "Teklif fiyati 0'dan buyuk olmali",
    )

    def refuse_offer(self):
        for record in self:
            if record.status == "accepted":
                raise UserError("Kabul edilmis teklif reddedilemez")
            record.status = "refused"

    def accept_offer(self):
        for record in self:
            if record.property_id.state == "offer_accepted":
                raise UserError("Bu gayrimenkulun zaten kabul edilmis bir teklifi var")
            record.status = "accepted"
            record.property_id.write({
                "buyer_id": record.partner_id.id,
                "selling_price": record.price,
                "state": "offer_accepted",
            })
