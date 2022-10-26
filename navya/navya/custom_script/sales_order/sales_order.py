from __future__ import unicode_literals
import frappe
from frappe.model.mapper import get_mapped_doc
from frappe.utils import flt, nowdate, getdate
from frappe import _

@frappe.whitelist()
def add_items_on_project(source_name, target_doc=None):
    target_doc = get_mapped_doc("Sales Order", source_name, {
        "Sales Order": {
            "doctype": "Project",
            "validation": {
                "docstatus": ["=", 1]
            }
         },
        "Sales Order Item": {
            "doctype": "Project Item",
            "field_map": {
                "item_code": "item_code"
            }
        }
    },target_doc)
    return target_doc
