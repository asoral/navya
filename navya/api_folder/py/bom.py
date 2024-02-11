import frappe


@frappe.whitelist()
def bom_copy_template(doc,method):
	get_v=frappe.db.sql("""select item_code from `tabItem` where item_code="{}" and has_variants=1 and variant_of is null """.format(doc.item),as_dict=1)
	if  len(get_v)!=0:
		get_bom_name=frappe.db.sql("""select * from `tabBOM` where item="{}"  and is_default=1 limit 1  """.format(doc.item),as_dict=1)
		if len(get_bom_name)!=0:
			bom=frappe.get_doc({
				'doctype': 'BOM',
				'item':doc.item,
				"default_pattern":get_bom_name[0]['default_pattern'],
				"project":get_bom_name[0]['project']
			})

			bom_tb=frappe.get_doc("BOM",get_bom_name[0]['name'])
			
			for item in   bom_tb.items:
				row=bom.append('items', {})
				row.item_code=item.item_code
				row.qty=item.qty
				row.uom=item.uom

			if len(bom_tb.scrap_items)!=0:
				for sc in bom_tb.scrap_items:
					row=bom.append('scrap_items', {})
					row.item_code=sc.item_code
					row.stock_qty=sc.stock_qty

			if len(bom_tb.exploded_items)!=0:
				for ei in bom_tb.exploded_items:
					row=bom.append('exploded_items', {})
					row.item_code=ei.item_code
					row.stock_qty=ei.stock_qty

			if bom_tb.operations:
				bom.routing=bom_tb.routing
				bom.set('operations',bom_tb.operations)
				bom.with_operations = 1

			bom.set('plc_conversion_rate',bom_tb.plc_conversion_rate)
			bom.conversion_rate=bom_tb.conversion_rate

			bom.insert()



@frappe.whitelist()
def fabric_qty(doc,method):
	if doc.items:
		item_doc=frappe.get_doc("Item",doc.item)
		#item_doc.db_set("fabric_composition",doc.items[0].item_code, update_modified=False)
		#item_doc.db_set("fabric_qty",doc.items[0].qty, update_modified=False)




@frappe.whitelist()
def pattern_required_bom(doc,method):
	if not doc.bom_creator:
		if not doc.get("__islocal") and doc.pattern_not_required==0:
			if doc.default_pattern:
				ptt=doc.default_pattern.strip()
				if not ptt:
					frappe.throw("Pattern is Required")
					
			if not doc.default_pattern:
				frappe.throw("Pattern is Required")



@frappe.whitelist()
def pattern_required_stage(doc,method):
	if not doc.get("__islocal") and doc.pattern_not_required==0:
		old_docs=doc.get_doc_before_save()
		if old_docs.workflow_state=="Authorised":
			if doc.default_pattern:
				ptt=doc.default_pattern.strip()
				if not ptt:
					frappe.throw("Pattern is Required")

			if not doc.default_pattern:
				frappe.throw("Pattern is Required")





@frappe.whitelist()
def set_pattern_links(doc,method):
	if doc.default_pattern:
		pattern_doc=frappe.get_doc("Pattern",doc.default_pattern)
		#pattern_doc.set("bom",doc.name)
		pattern_doc.db_set("bom",doc.name, update_modified=False)
		#pattern_doc.save(ignore_permissions=True)

