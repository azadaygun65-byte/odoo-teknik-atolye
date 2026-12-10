from odoo import fields,models,api
from odoo.exceptions import UserError,ValidationError
from odoo.tools import float_is_zero , float_compare
class EstateProperty(models.Model):
    _name="estate.property"
    _description="Gayrimenkul Tablosu"

    #gayrimenkul tablosu

    name=fields.Char()
    description=fields.Text()
    date_availability=fields.Date()
    expected_price = fields.Float()
    selling_price = fields.Float()
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    has_garden = fields.Boolean()
    garden_area = fields.Integer()
    total_area=fields.Integer(compute="_compute_total_area")
    property_type_id = fields.Many2one("estate.property.type")
    buyer_id=fields.Many2one("res.partner",string="musteri")
    sales_person_id=fields.Many2one("res.users",string="Emlakci")
    offer_ids=fields.One2many("estate.property.offer","property_id")
    tag_ids=fields.Many2many("estate.property.tag")
    state=fields.Selection(
        selection=[('new','Yeni'),('offer_recieved','Teklif alindi'),('offer_accepted','Teklif kabul edildi'),('sold','satildi'),('cancelled',' Iptal Edildi',)]
        ,default='new')
    

    @api.depends("living_area","garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area=record.garden_area + record.living_area


    def sell_property(self):
        for record in self:
            if record.state == 'cancelled':
                raise UserError("iptal edilmiş gayrimenkuller satilmaz")
            else:
                record.state = 'sold'

    #cancel property(fonksiyon ismi ) için  fonk oluştur
    def cancel_property(self):
            for record in self:
                if record.state == 'sold':
                    raise UserError("satılmiş gayrimenkuller iptal edilemez")
                else:
                    record.state = 'cancelled'
    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)',
        'beklenen fiyat 0 dan buyuk olmalı'
    )
    _check_selling_price = models.Constraint(
            'CHECK(selling_price >= 0)',
            'beklenen fiyat 0 dan buyuk olmalı'
        )
    #teklif fiyati 0 dan buyuk olmalı

    #selling price 0 olmamalı
    #selling price >
    
        #teklif fiyati 0'dan buyuk olmali (DONE)

    #satis fiyatim beklenen fiyatimin yuzde 90'indan asagi olamaz
    #selling price 0 olmalali
    #selling price < 0.9*expected_price  = error verdir


    #from odoo.tools import float_is_zero, float_compare
    @api.constrains("exptected_price","selling_price")
    def check_valid_selling_price(self):
        for record in self:
            if float_compare(record.selling_price,0.9*record.expected_price,precision_digits=2) < 0 and not float_is_zero(record.selling_price, precision_digits=2):
                raise ValidationError("Satis fiyatim beklenen fiyatimin yuzde 90'indan asagi olamaz")
