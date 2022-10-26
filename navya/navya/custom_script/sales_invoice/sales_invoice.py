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
