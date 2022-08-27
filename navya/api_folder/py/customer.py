import frappe



@frappe.whitelist()
def set_silvit_cus(doc,method):
	if doc.silhouette:
		mes=frappe.db.sql("""select DISTINCT name,round,level from `tabMeasurements`  """,as_dict=1)
		doc.measurement=[]
		for m  in mes:
			if frappe.db.exists("Measurements",m['name']):
				#frappe.logger("my").debug(f"pppppppppwwwpppppphpours {m['silhouette']}")
				row = doc.append("measurement", {})
				row.parameter = m['name']
				row.round=m['round']
				row.label=m['level']

	else:
		doc.set("silhouette","Dress")
		mes=frappe.db.sql("""select name,round,level from `tabMeasurements` """,as_dict=1)
		for i  in mes:
			row = doc.append("measurement", {})
			row.parameter = i['name']
			row.round=i['round']
			row.label=i['level']


