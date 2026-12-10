from odoo import fields,models

class EstatePropertTag(models.Model):
    _name="estate.property.tag"
    _description="Gayrimenkul Tag tablosu"

    name =fields.Char(required=True)
    color=fields.Integer("Color")