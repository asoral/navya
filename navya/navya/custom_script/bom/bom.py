import  frappe


@frappe.whitelist()
def pattern_query_bom(doctype, txt, searchfield, start, page_len, filters):
    return  frappe.db.sql("""select name,CONCAT("sheet_no:"+ sheet_no) as "sheet_no" from `tabPattern`  where item_code="{}" and workflow_state="Approved"   """.format(filters.get('item_code')),as_list=1)


@frappe.whitelist()
def sheet_approved(doc,method):
	return
	if doc.default_pattern and doc.pattern_not_required==0:
		pt=frappe.db.sql("""select name from `tabPattern` where name='{}' and workflow_state='Approved' and item_code='{}' """.format(doc.default_pattern,doc.item),as_dict=1)
		if len(pt)==0:
			frappe.throw("Pattern not Approved")

		ls=["Hand Embroidery","Machine Embroidery","Block Print"]
		flags=[]
		for i in doc.operations:
			if i.operation  in  ls:
				flags.append(i.operation)

		if len(flags)!=0:
			pts=frappe.db.sql("""select name from `tabPattern` where sheet_no=4 and workflow_state="Approved" and name="{}"  """.format(doc.default_pattern),as_dict=1)
			if len(pts)==0:
				frappe.throw("Please select sheet no:4,3>> Pattern Approved")
