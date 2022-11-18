import frappe
from frappe.utils import today


@frappe.whitelist()
def scheduled_date_jc_color():
	jc=frappe.db.sql("""select name from `tabJob Card` where color is not null and docstatus=0  """,as_dict=1)
	if len(jc)!=0:
		for i in jc:
			frappe.db.sql("""update `tabJob Card` set scheduled_date="{}"  where name="{}"  """.format(today(),i['name']))
			frappe.db.commit()
