from frappe import _

def get_data():
    return [{
        "label": _("Neo Dual Series"),
        "items": [{
            "type": "doctype",
            "name": "Dual Series Policy",
            "label": _("Dual Series Policy"),
            "description": _("Configure draft/final series per DocType with scope by company/dimensions.")
        }]
    }]
