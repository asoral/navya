import frappe



@frappe.whitelist()
def ruff_work_fetch_ptt():
	d=frappe.db.sql("""select name,item_code from `tabPattern` where docstatus!=2 """,as_dict=1)
	for i in d:
		item=frappe.db.sql("""select name,variant_of from `tabItem` where item_code="{}" and variant_of is  not null  """.format(i['item_code']),as_dict=1)
		if len(item)!=0:
			files=frappe.db.sql("""select *  from `tabFile` where attached_to_doctype="Pattern" and attached_to_name="{}"  """.format(i['name']),as_dict=1)
			if len(files)!=0:
				tem=frappe.db.sql("""select name from `tabPattern` where item_code="{}"  """.format(item[0]['variant_of']),as_dict=1)
				if len(tem)!=0:
					for  j in  files:
						print(j['name'])
						dl=frappe.db.sql("""select name from `tabFile` where attached_to_name="{}"  """.format(tem[0]['name']),as_dict=1)
						if len(dl)==0:
							fl = frappe.get_doc({"doctype":"File", "attached_to_doctype":"Pattern","attached_to_name":tem[0]['name'],"file_name":j['file_name'],"file_size":j['file_size'],"file_url":j['file_url']})
							fl.insert()
							frappe.db.commit()





@frappe.whitelist()
def pattern_ruff_create():
	d=frappe.db.sql("""select *  from `tabPattern` where docstatus!=2 """,as_dict=1)
	for i in d:
		item=frappe.db.sql("""select * from `tabItem` where item_code="{}" and variant_of is not  null  """.format(i['item_code']),as_dict=1)
		if len(item)!=0:
			v=frappe.db.sql("""select *  from `tabPattern` where item_code="{}"   """.format(item[0]['item_code']),as_dict=1)
			if len(v)!=0:
				for k in v:
					pkl=frappe.db.sql("""select * from `tabPattern` where item_code="{}" and sheet_no="{}"  """.format(item[0]['variant_of'],i['sheet_no']),as_dict=1)
					if len(pkl)==0:
						dc={"doctype":"Pattern", "sheet_no":i['sheet_no'],"item_code":item[0]['item_code'],"item_type":"Variant","pattern_image":i['pattern_image']}
						if i['naming_series']!=None:
							dc['naming_series:']=i['naming_series']
						todo = frappe.get_doc(dc)
						todo.insert()
						frappe.db.commit()
