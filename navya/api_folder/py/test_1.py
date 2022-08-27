import frappe




@frappe.whitelist()
def pattern_fetch_images():
	item=frappe.db.sql("""select item_code from `tabItem` where variant_of is null and has_variants=1 """,as_dict=1)
	for i in item:
		ptr=frappe.db.sql("""select name from `tabPattern` where item_code="{}" and docstatus!=2 and parent_pattern is null  """.format(i['item_code']),as_dict=1)
		if len(ptr)!=0:
			for j in ptr:
				docs=frappe.get_doc("Pattern",j['name'])
				ptb=docs.patterns
				if len(ptb)!=0:
					for k in  ptb:
						if k.is_approved==1:
							row =docs.append("sizes", {})
							row.image_ptrn=k.pattern_attachment

				docs.save()
				frappe.db.commit()
