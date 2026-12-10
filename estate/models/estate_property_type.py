from odoo import fields,models,api

class EstatePropertType(models.Model):
    _name="estate.property.type"
    _description="Gayrimenkul tipi tablosu"

    name =fields.Char()




_unique_selling_price = models.Constraint(
            'UNIQUE(name)',
            'gayrimenkul farklı olmalı'
        )