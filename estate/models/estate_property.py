from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Gayrimenkul Tablosu"

    # Temel bilgiler
    name = fields.Char(required=True)
    description = fields.Text()
    date_availability = fields.Date()
    expected_price = fields.Float()
    selling_price = fields.Float()
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    has_garden = fields.Boolean()
    garden_area = fields.Integer()
    total_area = fields.Integer(compute="_compute_total_area")

    # İlişkiler
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    buyer_id = fields.Many2one("res.partner", string="Musteri")
    sales_person_id = fields.Many2one("res.users", string="Emlakci")
    offer_ids = fields.One2many("estate.property.offer", "property_id", string="Offers")
    tag_ids = fields.Many2many("estate.property.tag", string="Tags")

    state = fields.Selection(
        selection=[
            ("new", "Yeni"),
            ("offer_received", "Teklif Alindi"),
            ("offer_accepted", "Teklif Kabul Edildi"),
            ("sold", "Satildi"),
            ("cancelled", "Iptal Edildi"),
        ],
        default="new",
    )

    # SQL kısıtları
    _check_expected_price = models.Constraint(
        "CHECK(expected_price > 0)",
        "Beklenen fiyat 0'dan buyuk olmali",
    )
    _check_selling_price = models.Constraint(
        "CHECK(selling_price >= 0)",
        "Satis fiyati negatif olamaz",
    )

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    # Satış fiyatı, beklenen fiyatın %90'ından düşük olamaz
    @api.constrains("expected_price", "selling_price")
    def _check_valid_selling_price(self):
        for record in self:
            if float_is_zero(record.selling_price, precision_digits=2):
                continue
            if float_compare(record.selling_price, 0.9 * record.expected_price, precision_digits=2) < 0:
                raise ValidationError("Satis fiyati, beklenen fiyatin yuzde 90'indan asagi olamaz")

    def sell_property(self):
        for record in self:
            if record.state == "cancelled":
                raise UserError("Iptal edilmis gayrimenkuller satilamaz")
            record.state = "sold"

    def cancel_property(self):
        for record in self:
            if record.state == "sold":
                raise UserError("Satilmis gayrimenkuller iptal edilemez")
            record.state = "cancelled"
