from __future__ import unicode_literals
import frappe
from frappe.model.mapper import get_mapped_doc, map_child_doc
from frappe.utils import flt, nowdate, getdate
from frappe import _


@frappe.whitelist()
def get_items_from_mr(source_name, target_doc=None):
    target_doc = get_mapped_doc("Material Request", source_name, {
         },
        "Material Request Item": {
            "doctype": "Project Item",
            "field_map": {
                "item_code": "item_code",
                "qty": "qty",
                "uom": "uom"
            }
        },target_doc)
    return target_doc
