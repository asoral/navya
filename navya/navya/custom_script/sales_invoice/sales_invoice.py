from __future__ import unicode_literals
import frappe
from frappe import _
from frappe.utils import flt, getdate, add_months, get_last_day, fmt_money, nowdate
from frappe.model.naming import make_autoname
from erpnext.accounts.utils import get_fiscal_year
from frappe.model.document import Document

#@frappe.whitelist()
#def autoname(doc, method=None):
#	fy = get_fiscal_year()
#	start_year = fy.get('year_start_date').strftime("%y")
#	finish_year = fy.get('year_end_date').strftime("%y")
#	doc.name = make_autoname("SI-."+ start_year + "./." + finish_year + ".-.####")

@frappe.whitelist()
def fetch_items(doc):
    doc = frappe.parse_json(doc)
    # doc.get("custom_invoice_line_details") = doc.custom_primary_sales_invoice
    # doc["custom_invoice_line_details"] = doc.get("custom_primary_sales_invoice")
    return frappe.db.get_all("Sales Invoice Item",{"parent":doc.get("custom_primary_sales_invoice")},["barcode"])

@frappe.whitelist()
def set_invoices(doc):
    doc = frappe.parse_json(doc)
    return doc.get("custom_primary_sales_invoice")
