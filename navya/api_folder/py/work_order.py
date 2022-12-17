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


@frappe.whitelist()
def update_delivery_date_jc(name=None,dn=None):
	if name and dn:
		frappe.db.sql("""update `tabJob Card` set delivery_date="{}" where work_order="{}" and docstatus=0  """.format(dn,name))
		frappe.db.commit()
