from odoo import fields, models
from odoo.exceptions import UserError

class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Gayrimenkul Teklif Tablosu"

    price = fields.Float()
    partner_id = fields.Many2one("res.partner")
    property_id = fields.Many2one("estate.property")
    status=fields.Selection(


        selection=[('accepted','kabul edildi'),('refused','reddedildi')]
                )


    

    #ben senin evine 15 milyon teklif veriyorum
    

    #sdfgs
    def refuse_offer(self):
                for record in self:
                    if record.status == 'accepted':
                        raise UserError("kabul edilmiş teklifi reddedezsin")
                    else:
                        record.status = 'refused'

    #accept offer fon yaz 
        
    def accept_offer(self):
        for record in self:
            if record.property_id.state == 'offer_accepted':
                raise UserError("Bu Gayrimenkulun zaten kabul edilmis teklifi var, baska kapiya yallah.")
            record.status = 'accepted'
            record.property_id.write({
                "buyer_id": record.partner_id.id,
                "selling_price": record.price,
                "state": "offer_accepted",
            })


    _check_offer_price = models.Constraint(
            'CHECK(price > 0)',
            'Teklif fiyati 0 dan buyuk olmali'
        )
        
