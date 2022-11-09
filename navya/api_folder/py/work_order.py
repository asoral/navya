import frappe
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint
from datetime import date


#sales invoice automane
@frappe.whitelist()
def auto_name_wo(doc,method):
	if not doc.production_plan and doc.project:
		doc.name = make_autoname(doc.project +"/"+ ".####")

