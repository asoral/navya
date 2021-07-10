from __future__ import unicode_literals
import frappe
from frappe.model.mapper import get_mapped_doc
from frappe.utils import flt, nowdate, getdate
from frappe import _

@frappe.whitelist()
def set_items_on_project(source_name, target_doc=None):
    target_doc = get_mapped_doc("Material Request", source_name, {
        "Material Request": {
            "doctype": "Project",
            "validation": {
                "docstatus": ["=", 1]
            }
         },
        "Material Request Item": {
            "doctype": "BOM Item",
            "field_map": {
                "item_code": "item_code",
                "qty": "qty",
                "uom": "uom"
            }
        }
        },target_doc)
    return target_doc
