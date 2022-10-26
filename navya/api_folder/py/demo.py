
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



@frappe.whitelist()
def pattern_table_fetch():
	item=frappe.db.sql("""select name,item_code from `tabPattern` where docstatus!=2 """,as_dict=1)
	ptt=[]
	for i in item:
		doc=frappe.get_doc("Pattern",i['name'])
		if len(doc.patterns)==0:
			ptt.append(i['name'])

	for i in ptt:
		ei=frappe.db.sql("""select item_code,sheet_no from `tabPattern` where name='{}' """.format(i),as_dict=1)
		tem=frappe.db.sql("""select variant_of from `tabItem` where item_code='{}' """.format(ei[0]['item_code']),as_dict=1)
		if len(tem)!=0:
			tp=frappe.db.sql("""select name,sheet_no from `tabPattern` where item_code='{}' and sheet_no='{}' """.format(tem[0]['variant_of'],ei[0]['sheet_no']),as_dict=1)
			if len(tp)!=0:
				docp=frappe.get_doc("Pattern",tp[0]['name'])
				if len(docp.patterns)!=0:
					tyr=frappe.db.sql("""select * from `tabPattern` where item_code="{}" and sheet_no="{}"  """.format(ei[0]['item_code'],ei[0]['sheet_no']),as_dict=1)
					if len(tyr)!=0:
						lastp=frappe.get_doc("Pattern",tyr[0]['name'])
						if tyr[0]['customer_order_number']!=None:
							s=frappe.db.sql("""select name from `tabSales Order` where name="{}" and docstatus=2 """.format(tyr[0]['customer_order_number']),as_dict=1)
							if len(s)!=0:
								continue
						if tyr[0]['category']=='Graphic':
							continue
						if tyr[0]['parent_pattern']!=None:
							dp=frappe.db.sql("""select name from `tabPattern` where name="{}" and docstatus=2  """.format(tyr[0]['parent_pattern']),as_dict=1)
							if len(dp)!=0:
								continue
						if lastp.customer_order_number not in ['Test-ORD-2022-00016','SAL-ORD-2021-00063','SAL-ORD-2021-00096','SAL-ORD-2022-00024','SAL-ORD-2022-00180','SAL-ORD-2022-00179','Test-ORD-2022-00015','SAL-ORD-2022-00219','Testing-0065-']:
							lastp.patterns=[]
							for jk in docp.patterns:
								row = lastp.append("patterns",{})
								row.pattern_attachment=jk.pattern_attachment
								row.fabric_1=jk.fabric_1
								row.fabric_2=jk.fabric_1
								row.size=jk.size

							lastp.save()
							frappe.db.commit()




@frappe.whitelist()
def created_task():
	pr=frappe.db.sql("""select name from `tabProject` """,as_dict=1)
	d={"doctype":"Task","employee":"HR-EMP-00013","status":"Template","is_template":1,"subject":"Pattern Grading"}
	for i in pr:
		d['project']=i['name']
		tk=frappe.get_doc(d)
		tk.insert()
		frappe.db.commit()





@frappe.whitelist()
def bom_copy():
	itms=[]
	alls=frappe.db.sql("""select item_code from `tabItem` where variant_of is not null and  variant_of!="-243 P-366 SS18DBPP02.1"    """,as_dict=1)
	for ws in alls:
		ts=str(ws['item_code'])
		#print(ts)
		bm=frappe.db.sql("""select name from `tabBOM` where item='{}' and docstatus!=2 """.format(ts),as_dict=1)
		if len(bm)==0 and ts not in ['822 NAF19DBPDHE08.2B-TRNLON-TUR-M-BP','-247SS18DBPP09.1-MLT C-M-CHA-HHE-BP-K3','0032','NAF19DBPDHE08.2B-TRNLON-TUR-M-BP']:
			itms.append(ts)

	for mk in itms:
		print(mk,"555")
		gtv=frappe.db.sql("""select variant_of from `tabItem` where item_code="{}"  """.format(mk),as_dict=1)
		print(gtv,"gtv33333")
		if len(gtv)!=0:
			print(gtv,"gtv")

			doc=frappe.get_doc("Item",mk)
			if  doc.variant_of not in ['648 P-139 NAVDS19SBPP02.1','-247SS18DBPP09.1',"1113 NAVF20","1411 P-1235 Extra Long Embroidered Tunic"]:
				#print(doc.variant_of,"234")
				get_bom_name=frappe.db.sql("""select * from `tabBOM` where item="{}"  and is_default=1 limit 1  """.format(doc.variant_of),as_dict=1)
				if len(get_bom_name)!=0:
					if get_bom_name[0]['project'] not in ["Test-Pro-0001"]:
						continue
				if len(get_bom_name)!=0:
					frappe.logger().debug(f"pkijk----------oooooowwwooooo-------- {get_bom_name[0]['project']}")
					bom=frappe.get_doc({
						'doctype': 'BOM',
						'item':mk,
						"default_pattern":get_bom_name[0]['default_pattern'],
						#"project":get_bom_name[0]['project']
					})
					if get_bom_name[0]['project']!=None:
						bom.set("project",get_bom_name[0]['project'])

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
					frappe.db.commit()





@frappe.whitelist(allow_guest=True)
def create_item_price_all():
	gt=frappe.db.sql("""select name from `tabItem` where variant_of is not null  """,as_dict=1)
	for  i in gt:
		print(i['name'],222)
		if i['name'] not in ["0032 -103 DS18DBPF02.1-MLT C-S-MDAL","Item 0032","0008 P-1214 W/0271 -204-C-MUL-MDAL-0","Item 0032","0587SS18DBPP02.1-TUR-M-CHA\\","0008 P-1214 W/0271 -204-C-BLU-CTON-0"]:
			if frappe.db.exists("Item",i['name']):
				tyu=frappe.db.sql("""select name from `tabItem Price` where item_code='{}' """.format(i['name']),as_dict=1)
				if len(tyu)==0:
					doc=frappe.get_doc("Item",i['name'])
					if doc.variant_of:
						price=frappe.db.sql("""select name,price_list_rate,price_list from `tabItem Price` where item_code='{}' and workflow_state="Approved"  ORDER BY creation DESC limit 1""".format(doc.variant_of),as_dict=1)
						if len(price)!=0:
							d={"doctype":"Item Price", "item_code":doc.item_code,"price_list_rate":price[0]['price_list_rate'],"price_list":price[0]['price_list']}
							ip=frappe.get_doc(d)
							ip.insert()
							ip.db_set("workflow_state","Approved", update_modified=False)
							frappe.db.commit()
