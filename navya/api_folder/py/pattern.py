import frappe


@frappe.whitelist()
def sheet_not_duplicate(doc,method):
	old_docs=doc.get_doc_before_save()
	a=1
	if not doc.get("__islocal"):
		ptt=frappe.db.sql("""select name from `tabPattern` where sheet_no="{}" and item_code="{}" and docstatus!=2 and name!="{}"  """.format(doc.sheet_no,doc.item_code,doc.name),as_dict=1)
		frappe.logger("my").debug(f"newttttttttt........  {doc.sheet_no}")
		frappe.logger("my").debug(f"old sheet no {old_docs.sheet_no}")
		frappe.logger("my").debug(f"newhii............. {ptt}")
		if len(ptt)!=0 and doc.sheet_no!=1:
			frappe.throw("Sheet No Already use for Item")



@frappe.whitelist()
def pattern_not_Approved_old(item=None):
	data=[]
	if item!=None:
		ptt=frappe.db.sql("""select name from `tabPattern` where item_code="{}" and docstatus!=2 and workflow_state!="Approved"  """.format(item),as_dict=1)
		if len(ptt)!=0:
			return  1





@frappe.whitelist()
def sample_not_approved(doc,method):
	if doc.sheet_no==4 and len(doc.pattern_sample)==0 and doc.sample_not==0:
		frappe.throw("Sample is required for sheet no 4")


@frappe.whitelist()
def add_size_from_ppt(doc,method):
	if doc.patterns:
		for i in doc.patterns:
			if i.is_approved==1:
				fg=frappe.db.sql("""select parent from `tabPattern Size`  where parent='{}' and image_ptrn='{}'  """.format(doc.name,i.pattern_attachment),as_dict=1)
				if len(fg)==0:
					frappe.logger("my").debug(f"pppppppppppppppppppppppp {i.size}")
					row = doc.append("sizes",{})
					row.size=i.size
					row.image_ptrn=i.pattern_attachment
					row.fabric_1=i.fabric_1
					row.width_fabric=i.width
					row.fabric_2=i.fabric_1

		#doc.patterns=[]





@frappe.whitelist()
def pattern_not_Approved_sheets(doc,method):
	sheets=[]
	if doc.sheet_no!=1:
		sheetno=doc.sheet_no-1
		ptt=frappe.db.sql("""select sheet_no from `tabPattern` where name!="{}" and item_code="{}" and docstatus!=2 and workflow_state!="Approved" and sheet_no="{}"   """.format(doc.name,doc.item_code,sheetno),as_dict=1)
		if len(ptt)!=0:
			for  i in   ptt:
				sheets.append(str(i['sheet_no']))
	if sheets:
		sheet=",".join(sheets)
		msg="sheet :-{} are not approved for this Item.".format(sheet)
		frappe.throw(msg)



@frappe.whitelist()
def pattern_create_for_this(item="",variant_of=None):
	if variant_of:
		data=frappe.db.sql("""select name from `tabPattern` where docstatus=1 and item_code="{}"  """.format(variant_of),as_dict=1)
		if data:
			for i in data:
				print('79')
				ptt_doc=frappe.get_doc("Pattern",i.name)
				pkl=frappe.db.sql("""select name from `tabPattern` where item_code="{}" and sheet_no={}  """.format(item,ptt_doc.sheet_no),as_dict=1)
				if len(pkl)==0:
					dc={"doctype":"Pattern", "sheet_no":ptt_doc.sheet_no,"item_code":item,"item_type":"Variant","pattern_image":ptt_doc.pattern_image}
					if ptt_doc.naming_series!=None:
						dc['naming_series']=ptt_doc.naming_series
						
					if ptt_doc.project:
						dc['project']=ptt_doc.project
						
					dc['patterns']=ptt_doc.patterns
					dc['sizes']=ptt_doc.sizes
					todo = frappe.get_doc(dc)
					todo.insert()
					frappe.db.commit()
					
		return frappe.msgprint("Pattern Sync successfully")




@frappe.whitelist()
def pattern_create_for_this_temp(item=None):
	print(item,"item")
	get_all_variants=frappe.db.sql("""select name from `tabItem` where variant_of='{}'   """.format(item),as_dict=1)
	if get_all_variants:
		print(get_all_variants,'get_all_variants')
		for k in get_all_variants:
			get_all_pattern=[]
			data=frappe.db.sql("""select name from `tabPattern` where docstatus=1 and item_code="{}" """.format(k['name']),as_dict=1)
			if len(data)!=0:
				for j in data:
					get_all_pattern.append(j['name'])
					
			if get_all_pattern:
				for i in get_all_pattern:
					print(i,'116')
					ptt_doc=frappe.get_doc("Pattern",i)
					print(ptt_doc.sheet_no,'ptt_doc')
					pkl=frappe.db.sql("""select name from `tabPattern` where item_code="{}" and sheet_no={}  """.format(item,ptt_doc.sheet_no),as_dict=1)
					print(pkl,"pkl")
					if len(pkl)==0:
						print(1200000)
						dc={"doctype":"Pattern","sheet_no":ptt_doc.sheet_no,"item_code":k['name'],"item_type":"Variant","pattern_image":ptt_doc.pattern_image}
						if ptt_doc.naming_series!=None:
							dc['naming_series']=ptt_doc.naming_series
							
						if ptt_doc.project:
							dc['project']=ptt_doc.project
						
						dc['patterns']=ptt_doc.patterns
						dc['sizes']=ptt_doc.sizes
						todo = frappe.get_doc(dc)
						todo.save(ignore_permissions=True)
						frappe.db.commit()
						return frappe.msgprint("Pattern Sync successfully")


from datetime import date
@frappe.whitelist()
def create_asset(name,item_code):
	new_doc = frappe.new_doc("Asset")
	new_doc.is_existing_asset = 1
	new_doc.item_code = "Pattern Asset"
	new_doc.location = "Sampling Unit, Sainik Farms"
	new_doc.custom_target_location = "New Rack"
	new_doc.custom_pattern =  name
	new_doc.gross_purchase_amount = 1000
	new_doc.available_for_use_date = date.today()
	new_doc.asset_name = item_code
	new_doc.insert()
	new_doc.save(ignore_permissions = True)
	new_doc.submit()
	frappe.msgprint(f"Asset '{new_doc.name}' created successfully.")