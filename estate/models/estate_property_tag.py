from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Gayrimenkul Etiket Tablosu"

    name = fields.Char(required=True)
    color = fields.Integer("Color")
