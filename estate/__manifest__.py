{
    "name": "Real Estate",
    "version": "19.0.1.1.0",
    "summary": "Emlak ilanlari, teklifler ve satis sureci yonetimi",
    "category": "Real Estate",
    "author": "Azad Aygun",
    "license": "LGPL-3",
    "depends": ["base"],
    "application": True,
    "installable": True,
    "data": [
        "security/ir.model.access.csv",
        "views/estate_property_views.xml",
        "views/estate_property_type_views.xml",
        "views/estate_property_offer_views.xml",
        "views/estate_property_tag_views.xml",
        "views/estate_menus.xml",
    ],
    "demo": [
        "data/estate_demo.xml",
    ],
}
