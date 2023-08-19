import frappe


@frappe.whitelist()
def click_save():
	s=frappe.db.sql(""" select name from `tabItem` where ignore_project=0 and variant_of is not null """,as_dict=1)
	for i in s:
		print(i['name'])
		doc=frappe.get_doc("Item",i['name'])

		if doc.ignore_project==0:
			doc.set("ignore_project",1)

		try:
			doc.save()
			frappe.db.commit()
		except:
			pass
