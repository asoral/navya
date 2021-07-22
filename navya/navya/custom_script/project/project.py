from __future__ import unicode_literals
import frappe
from frappe.model.mapper import get_mapped_doc
from frappe.utils import flt, nowdate, getdate
from frappe import _
from erpnext.accounts.utils import get_fiscal_year
from frappe.model.naming import make_autoname

@frappe.whitelist()
def set_items_on_sales_order(source_name, target_doc=None):
    target_doc = get_mapped_doc("Project", source_name, {
        "Project": {
            "doctype": "Sales Order",
            "validation": {
                "docstatus": ["=", 0]
            }

         },
        "BOM Item": {
            "doctype": "Sales Order Item",
            "field_map": {
                "item_code": "item_code",
                "item_name": "item_name",
                "description": "description",
                "qty": "qty",
                "uom": "uom",
                "rate":"rate",
                "amount":"amount"
            }
        }
        },target_doc)
    return target_doc

@frappe.whitelist()
def set_items_on_material_request(source_name, target_doc=None):
    target_doc = get_mapped_doc("Project", source_name, {
        "Project": {
            "doctype": "Material Request",
            "validation": {
                "docstatus": ["=", 0]
            }

         },
        "BOM Item": {
            "doctype": "Material Request Item",
            "field_map": {
                "item_code": "item_code",
                "item_name": "item_name",
                "description": "description",
                "qty": "qty",
                "uom": "uom",
                "rate":"rate",
                "amount":"amount"
            }
        }
        },target_doc)
    return target_doc

@frappe.whitelist()
def autoname(doc, method=None):
    fy = get_fiscal_year()
    start_year = fy.get('year_start_date').strftime("%y")
    finish_year = fy.get('year_end_date').strftime("%y")
    doc.name = make_autoname("SO-.####.-."+ start_year + "./." + finish_year )