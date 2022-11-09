import frappe

@frappe.whitelist()
def create_item_from_kit(start,end):
	item=frappe.db.sql("""select item_code from `tabItem` where project is not null and item_group in ('Sample','Template')  """,as_dict=1)
	alls=[]
	for i in item:alls.append(i['item_code'])
	ranges=alls[int(start):int(end)]
	print(len(alls))
	m=0
	for k in ranges:
		print(k)
		m+=m+1
		print(m)
		if m  not in [3035420144102701673311659229411748291628760686018968001955956890217037945633138278]:
			if k not in ["822 NAF19DBPDHE08.2B-TRNLON-TUR-M-BP","6666","-247SS18DBPP09.1-MLT C-M-CHA-HHE-BP-K3","0032","0587SS18DBPP02.1-TUR-M-CHA\\"]:
				docs=frappe.get_doc("Item",k)
				d={'doctype':"Item","kit_item":1,"kit_for":k,"item_group":docs.item_group,"stock_uom":"Meter","item_code":k+"-Kit","image":docs.image}
				n=frappe.get_doc(d)
				e=frappe.db.sql("""select name from `tabItem` where  kit_for="{}"   """.format(k),as_dict=1)
				if len(e)==0:
					n.insert()
					frappe.db.commit()


@frappe.whitelist()
def create_item():
	item=frappe.db.sql("""select parent from `tabItem Variant Attribute` where parenttype="Item" and attribute="Custom" and variant_of is not null  """,as_dict=1)
	alls=[]
	for i in item:
		if frappe.db.exists("Item",i['parent']):
			doc=frappe.get_doc("Item",i['parent'])
			if doc.item_group!="Customise":
				alls.append(i['parent'])

	for j in alls:
		print(j)
		if j not in  ["1554 -51 Foil Jacqard-Bell Bottom Pants"]:
			frappe.db.sql("""update `tabItem` set item_group="Customise" where item_code="{}" """.format(j))
			frappe.db.commit()
@frappe.whitelist()
def image_addd(start,end):
	g=frappe.db.sql("""select item_code from `tabItem` where image is null and has_variants=0 and variant_of is not null  """,as_dict=1)
	a=[]
	for i in g:
		#print(i)
		a.append(i['item_code'])
	al=a[int(start):int(end)]
	l=len(a)
	print(l)
	for k in al:
		print(k)
		vo=frappe.db.sql("""select variant_of from `tabItem` where item_code="{}" """.format(k),as_dict=1)
		file=frappe.db.sql("""select  file_url from `tabFile` where attached_to_name="{}" ORDER BY creation limit 2""".format(vo[0]['variant_of']),as_dict=1)
		if len(file)!=0:
			if file[0]['file_url']!=None:
				if frappe.db.exists("Item",k) and k not in ['new pardep template','1548 -22 Roll Collar -Skirt-CL']:
					print(file[0]['file_url'])
					d=frappe.get_doc("Item",k)
					d.set("image",file[0]['file_url'])
					d.ave()
					frappe.db.commit()


@frappe.whitelist()
def create_bom(start,end):
	m=frappe.db.sql("""select item_code from `tabItem` where item_code not in ('64') and has_variants=1 and item_code in (select item from `tabBOM` where is_default=1)""",as_dict=1)
	t=[]
	for i in m:t.append(i['item_code'])
	temp=t[int(start):int(end)]
	for k in temp:
		print(k,"tenplate")
		#if k not in ['1444 Nature in Dark and Blue Set tenplate']:
		#bom=frappe.db.sql("""select name from  `tabBOM` where item="{}" and is_default=1 limit 1""",format(k),as_dict=1)
		v=frappe.db.sql("""select item_code from `tabItem` where variant_of="{}" and item_group="Customise"  """.format(k),as_dict=1)
		if len(v)!=0:
			for  c in  v:
				print(c,33333333)
				if c not in ["1"]:
					r=frappe.db.sql("""select name from `tabBOM` where item="{}" """.format(c))
					if len(r)==0:
						bom_copy(c['item_code'])



@frappe.whitelist()
def bom_copy(v):
	doc=frappe.get_doc("Item",v)
	#if doc.project  in ['PROJ-1554']:
	#	continue
	if  doc.variant_of:
		get_bom_name=frappe.db.sql("""select * from `tabBOM` where item="{}"  and is_default=1 limit 1  """.format(doc.variant_of),as_dict=1)
		if len(get_bom_name)!=0:
			frappe.logger().debug(f"pkijk----------oooooowwwooooo-------- {get_bom_name[0]['project']}")
			bom=frappe.get_doc({
				'doctype': 'BOM',
				'item':doc.item_code,
				"default_pattern":get_bom_name[0]['default_pattern'],
				#"project":get_bom_name[0]['project']
			})
			if get_bom_name[0]['project']!=None:
				if get_bom_name[0]['project'] not in ['PROJ-1554']:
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




@frappe.whitelist()
def create_ptt(start,end):
	m=frappe.db.sql("""select item_code from `tabItem` where item_code not in ('64') and has_variants=1 """,as_dict=1)
	t=[]
	for i in m:t.append(i['item_code'])
	temp=t[int(start):int(end)]
	print(len(t))
	for k in temp:
		print(k,"tenplate")
		#if k not in ['1444 Nature in Dark and Blue Set tenplate']:
		#bom=frappe.db.sql("""select name from  `tabBOM` where item="{}" and is_default=1 limit 1""",format(k),as_dict=1)
		v=frappe.db.sql("""select item_code from `tabItem` where variant_of="{}" and item_group="Customise"  """.format(k),as_dict=1)

		if len(v)!=0:
			for  c in  v:
				print(c,33333333)
				if c not in ["1"]:
					r=frappe.db.sql("""select name from `tabBOM` where item="{}" """.format(c))
					if len(r)==0:
						make_pattren_from_variant(c['item_code'])




@frappe.whitelist()
def  make_pattren_from_variant(v):
	doc=frappe.get_doc("Item",v)
	if not doc.variant_of:
		return

	check_pattern_template=frappe.get_all('Pattern', filters ={'item_code':doc.variant_of,"workflow_state":"Approved"},fields = ['name','sheet_no'])
	variant_exits_sheet=[]
	if check_pattern_template:
		sheet_no_temp=[num for num in range(1,len(check_pattern_template)+1)]
		for sheet_num in sheet_no_temp:
			sheet_exits_variant=frappe.get_all('Pattern', filters ={'item_code':doc.item_code,'sheet_no':sheet_num,"workflow_state":"Approved"},fields = ['project','sheet_no'])
			if not sheet_exits_variant:
				frappe.logger().debug(f"jjjjjjjjjjjjjjjjjjjj---------- {sheet_num}")
				variant_exits_sheet.append(sheet_num)
		frappe.logger().debug(f"qqqqqqqqqqq---------- {variant_exits_sheet}")
		if variant_exits_sheet:
			frappe.logger().debug(f"ttttttttttttt--------------- {variant_exits_sheet}")
			for sheet_no in variant_exits_sheet:
				frappe.logger().debug(f"ssssssssss---------- {sheet_no}")
				make_pattern= frappe.get_doc({
					'doctype': 'Pattern',
					'item_code':doc.item_code,
					"sheet_no":sheet_no,
                                        "created_on":"automated",
					#"naming_series":check_pattern_template[0]['name']+"-"
				})
				temp_prt=frappe.get_all('Pattern', filters ={'item_code':doc.variant_of,'sheet_no':sheet_no,"workflow_state":"Approved"},fields = ['name','pattern_image'])
				if len(temp_prt)!=0:
					if temp_prt[0]['pattern_image']!=None:
						make_pattern.set('pattern_image',temp_prt[0]['pattern_image'])
						get_doc=frappe.get_doc("Pattern",temp_prt[0]['name'])
						siz=get_doc.sizes
						ptr=get_doc.patterns
						if len(ptr)!=0:
							for p in ptr:
								rows=make_pattern.append("patterns",{})
								rows.size=p.size
								rows.pattern_attachment=p.pattern_attachment
								rows.fabric_1=p.fabric_1
								rows.fabric_2=p.fabric_2
						if len(siz)!=0:
							for s in  siz:
								row=make_pattern.append("sizes",{})
								row.size=s.size
								row.image_ptrn=s.image_ptrn
				make_pattern.insert()
				frappe.db.commit()
