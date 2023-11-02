import frappe
from navya.utils.utils import fetch_item_price
from navya.utils.utils import fetch_qty
from erpnext.stock.dashboard.item_dashboard import get_data
import random
import json
import re
from erpnext.stock.doctype.serial_no.serial_no import auto_fetch_serial_number
from erpnext.stock.utils import get_incoming_rate
from frappe.utils import cstr, flt, now, nowdate, nowtime

@frappe.whitelist()
def create_tag_by_stock(doc,method):
	if doc.stock_entry_type=="Manufacture":
		print()


@frappe.whitelist()
def update_price(name=None):
	if name:
		doc=frappe.get_doc("Stock Entry",name)
		for j in doc.items:
			if j.item_code!=None:
				it=int(fetch_item_price(j.item_code))
				j.db_set("items_price",it, update_modified=False)
		doc.save()


@frappe.whitelist()
def update_qty_se(name=None):
	if name:
		doc=frappe.get_doc("Stock Entry",name)
		for j in doc.items:
			if j.item_code!=None:
				it=float(fetch_qty(j.item_code))
				j.db_set("qty",it, update_modified=False)
		doc.save()



@frappe.whitelist()
def update_price_sevents(name=None):
	if name:
		doc=frappe.get_doc("Events",name)
		if doc.event_item:
			for j in doc.event_item:
				it=int(fetch_item_price(j.item_code))
				j.db_set("rate",it, update_modified=False)
		if doc.event_items:
			for j in doc.event_items:
				it=int(fetch_item_price(j.item_code))
				j.db_set("rate",it, update_modified=False)
		doc.save()


@frappe.whitelist()
def update_qty_ses(name=None):
	if name:
		doc=frappe.get_doc("Events",name)
		if doc.event_item:
			for j in doc.event_item:
				it=float(fetch_qty(j.item_code))
				j.db_set("qty",it, update_modified=False)
		if doc.event_items:
			for j in doc.event_items:
				it=float(fetch_qty(j.item_code))
				j.db_set("qty",it, update_modified=False)
		doc.save()


@frappe.whitelist()
def make_reverse_se(name=None):
	if not name:
		return
	doc_old=frappe.get_doc("Stock Entry",name)
	if doc_old.reverse_entry==1:
		frappe.throw("It has already been created")
		
	if doc_old.reverse_stock_entry_from:
		frappe.throw("It is Reverse Entry")

	d={'reverse_stock_entry_from':doc_old.name,'doctype':"Stock Entry","stock_entry_type":"Material Transfer"}
	d['rfse']="Stock Transfer"
	d['rstocke']=doc_old.name
	if doc_old.from_bom:
		d['bom_no']=doc_old.bom_no
		d['from_bom']=1
		if doc_old.use_multi_level_bom:
			d['use_multi_level_bom']=doc_old.use_multi_level_bom
	if doc_old.work_order:
		d['work_order']=doc_old.work_order
	d['fg_completed_qty']=doc_old.fg_completed_qty
	if doc_old.event_name:
		d['event_name']=doc_old.event_name

	se=frappe.get_doc(d)
	for s in doc_old.items:
		row = se.append("items", {})
		row.item_code=s.item_code
		row.item_name=s.item_name
		row.t_warehouse=s.s_warehouse
		row.s_warehouse=s.t_warehouse
		row.qty=s.qty
		row.transfer_qty=s.transfer_qty
		row.uom=s.uom
		row.valuation_rate=s.valuation_rate
		row.stock_uom=s.stock_uom
		row.item_group=s.item_group
		row.is_scrap_item=s.is_scrap_item
		row.is_finished_item=s.is_finished_item
		row.cost_center=s.cost_center
		row.conversion_factor=s.conversion_factor
		row.amount=s.amount
		row.basic_rate=s.basic_rate
	se.insert(ignore_permissions=True)
	frappe.msgprint("Stock Entry created successfully")
	doc_old.db_set("reverse_entry",1, update_modified=False)



@frappe.whitelist()
def stock_reconcilation_match(event=None):
	if not event:
		return
	doc=frappe.get_doc("Events",event)
	all_items=[]
	stock_items=[]
	item_repeat=[]
	duplicate_item=[]
	child_w=frappe.db.sql("""select name from `tabWarehouse` where parent_warehouse="Santushti - NAVYA" and disabled=0  """,as_dict=1)
	s_w=[]
	for cm in child_w:
		s_w.append(cm['name'])
	for i in doc.event_item:
		from erpnext.stock.dashboard.item_dashboard import get_data
		data=get_data(item_code=i.item_code)
		if data and i.item_code not in duplicate_item:
			sent_qty=int(i.qty_sent)
			duplicate_item.append(i.item_code)
			for n in data:
				if not  n['actual_qty']<0 and sent_qty!=0 and n['warehouse'] not in s_w:
					actual_qty=int(n['actual_qty'])
					if actual_qty>=sent_qty:
						d={}
						item_doc=frappe.get_doc("Item",n['item_code'])
						d['item_code']=n['item_code']
						d['qty']=sent_qty
						d['valuation_rate']=item_doc.valuation_rate
						d['warehouse']=n['warehouse']
						#get rate serial no
						args={"item_code":n['item_code'],"qty":sent_qty}
						args['company']=frappe.defaults.get_user_default("Company")
						args['voucher_type']="Stock Entry"
						args['allow_zero_valuation']=1
						get_rate=get_incoming_rate(args)
						d['basic_rate']=get_rate
						d['conversion_factor']=1
						#get_srial_no=auto_fetch_serial_number(qty=sent_qty,item_code=n['item_code'],warehouse=n['warehouse'])
						#if len(get_srial_no)!=0:
							#d['serial_no']="\n".join(get_srial_no)
						stock_items.append(d)
						sent_qty=0
						continue
						
					else:
						d={}
						qty_adjust=actual_qty-sent_qty
						make_positive_no=abs(qty_adjust)
						item_doc=frappe.get_doc("Item",n['item_code'])
						d['item_code']=n['item_code']
						d['qty']=make_positive_no
						d['valuation_rate']=item_doc.valuation_rate
						d['warehouse']=n['warehouse']
						sent_qty=sent_qty-make_positive_no
						#------------------------
						args={"item_code":n['item_code'],"qty":make_positive_no}
						args['company']=frappe.defaults.get_user_default("Company")
						args['voucher_type']="Stock Entry"
						args['allow_zero_valuation']=1
						get_rate=get_incoming_rate(args)
						d['basic_rate']=get_rate
						d['conversion_factor']=1
						#get_srial_no=auto_fetch_serial_number(qty=make_positive_no,item_code=n['item_code'],warehouse=n['warehouse'])
						#if len(get_srial_no)!=0:
						#	d['serial_no']="\n".join(get_srial_no)
						stock_items.append(d)



	for i in doc.event_items:
		from erpnext.stock.dashboard.item_dashboard import get_data
		data=get_data(item_code=i.item_code)
		if data and i.item_code not in duplicate_item:
			sent_qty=int(i.qty_sent)
			duplicate_item.append(i.item_code)
			for n in data:
				if not  n['actual_qty']<0 and sent_qty!=0 and n['warehouse'] not in s_w:
					actual_qty=int(n['actual_qty'])
					if actual_qty>=sent_qty:
						d={}
						item_doc=frappe.get_doc("Item",n['item_code'])
						d['item_code']=n['item_code']
						d['qty']=sent_qty
						d['valuation_rate']=item_doc.valuation_rate
						d['warehouse']=n['warehouse']
						#---------------------------
						args={"item_code":n['item_code'],"qty":sent_qty}
						args['company']=frappe.defaults.get_user_default("Company")
						args['voucher_type']="Stock Entry"
						args['allow_zero_valuation']=1
						get_rate=get_incoming_rate(args)
						d['basic_rate']=get_rate
						d['conversion_factor']=1
						#get_srial_no=auto_fetch_serial_number(qty=sent_qty,item_code=n['item_code'],warehouse=n['warehouse'])
						#if len(get_srial_no)!=0:
						#	d['serial_no']="\n".join(get_srial_no)
						
						stock_items.append(d)
						sent_qty=0
						continue
					else:
						d={}
						qty_adjust=actual_qty-sent_qty
						make_positive_no=abs(qty_adjust)
						item_doc=frappe.get_doc("Item",n['item_code'])
						d['item_code']=n['item_code']
						d['qty']=make_positive_no
						d['valuation_rate']=item_doc.valuation_rate
						d['warehouse']=n['warehouse']
						d['conversion_factor']=1
						args={"item_code":n['item_code'],"qty":make_positive_no}
						args['company']=frappe.defaults.get_user_default("Company")
						args['voucher_type']="Stock Entry"
						args['allow_zero_valuation']=1
						get_rate=get_incoming_rate(args)
						d['basic_rate']=get_rate
						#get_srial_no=auto_fetch_serial_number(qty=make_positive_no,item_code=n['item_code'],warehouse=n['warehouse'])
						#if len(get_srial_no)!=0:
						#	d['serial_no']="\n".join(get_srial_no)
							
						stock_items.append(d)
						sent_qty=sent_qty-make_positive_no


					
	return stock_items



@frappe.whitelist()
def bulk_serial_no_create(event=None):
	return
	import re
	import random
	if not event:
		return
		
	doc=frappe.get_doc("Events",event)
	all_items=[]
	for i in doc.event_item:
		all_items.append(i.item_code)
		
	for j in doc.event_items:
		all_items.append(j.item_code)
		
	all_item=list(set(all_items))
	for m in all_item:
		print(m,'mmmmmmmmmmm')
		if frappe.db.exists("Item",m) and m not in ['0032 -103 DS18DBPF02.1-MLT C-S-MDAL']:
			doc_item=frappe.get_doc("Item",m)
			item_serial=re.findall(r'\d+',doc_item.item_code)
			n = str(random.random())
			serial_no="{}.####".format(item_serial[0] or n[2:])
			doc_item.db_set("has_serial_no",1, update_modified=False)
			doc_item.db_set("serial_no_series",serial_no, update_modified=False)
			doc_item.save(ignore_permissions=True)
			frappe.msgprint(" Serial No Created")




@frappe.whitelist()
def bulk_stock_reconcilation_for_serial(project=None):
	return
	get_project=frappe.db.sql("""select project from `tabStock Reconciliation` where project='{}'  """.format(project),as_dict=1)
	if len(get_project)!=0:
		frappe.msgprint("Already hai")
		return
		
	get_all_items=frappe.db.sql(""" select  item_code from `tabItem` where project='{}'   """.format(project),as_dict=1)
	all_items=[]
	for i in get_all_items:
		if frappe.db.exists("Item",i['item_code']):
			without_serial=frappe.db.sql(""" select name from `tabSerial No` where item_code='{}' and status="Active"    """.format(i['item_code']),as_dict=1)
			if len(without_serial)==0:
				all_items.append(i['item_code'])
			
	get_with_stocks=[]
	all_items=list(set(all_items))
	if all_items:
		for j in all_items:
			if frappe.db.exists("Item",j):
				print(j,'jjjjjjjjjjjj')
				create_serial_no_project(j)
				data=get_data(item_code=j)
				if data:
					for n in data:
						if not  n['actual_qty']<0:
							d={}
							item_doc=frappe.get_doc("Item",n['item_code'])
							d['item_code']=n['item_code']
							d['qty']=n['actual_qty']
							d['valuation_rate']=item_doc.valuation_rate
							d['warehouse']=n['warehouse']
							get_with_stocks.append(d)
		
	if get_with_stocks:
		make_se_with_zero(items=get_with_stocks,project=project)
		
	if get_with_stocks:
		print('  ')
		make_se_with_stock(items=get_with_stocks,project=project)

		
@frappe.whitelist()
def bulk_stock_reconcilation_for_serial_item(item=None):
	return
	print(item,'item')
	# if not item :
	# 	return

	all_items=[]
	without_serial=frappe.db.sql(""" select name from `tabSerial No` where item_code='{}' and status="Active"    """.format(item),as_dict=1)
	if len(without_serial)==0:
		print('yes seril')
		all_items.append(item)
	else:
		rtdoc=frappe.get_doc("Item",item)
		rtdoc.set('has_serial_no',1)
		item_serial=re.findall(r'\d+',item)
		if item_serial and not rtdoc.serial_no_series:
			n = str(random.random())
			serial_no="{}.####".format(item_serial[0] or n[2:])
			#doc_item.db_set("has_serial_no",1, update_modified=False)
			rtdoc.set("serial_no_series",serial_no)
			rtdoc.save(ignore_permissions=True)
			frappe.db.commit()
			#frappe.msgprint(" Serial progess")



		
	get_with_stocks=[]
	all_items=list(set(all_items))
	if all_items:
		for j in all_items:
			print(j,'jjjjjjjjjjjj')
			create_serial_no_project(j)
			if j not in ['1121 AF20-S-PEA-C-HS','1111 P-146 NAVF20-L-OFW-CHA-BP--SH','1003 AW19DS42-GLD-M','1003 AW19DS42-BLA-L-RAY','1003 AW19DS42-GLD-M']:
				data=get_data(item_code=j)
				if data:
					for n in data:
						rty=n['actual_qty']//10
						if not  n['actual_qty']<0 and rty!=0.0:
							d={}
							item_doc=frappe.get_doc("Item",n['item_code'])
							d['item_code']=n['item_code']
							d['qty']=n['actual_qty']
							d['valuation_rate']=item_doc.valuation_rate
							d['warehouse']=n['warehouse']
							get_with_stocks.append(d)
		
	if get_with_stocks:
		make_se_with_zero(items=get_with_stocks)
		
	if get_with_stocks:
		print('  ')
		make_se_with_stock(items=get_with_stocks)






@frappe.whitelist()
def make_se_with_zero(items=None,project=None):
	d={"doctype":"Stock Reconciliation","purpose":"Stock Reconciliation","project":project}
	se=frappe.get_doc(d)
	for i in items:
		row = se.append("items", {})
		row.item_code=i['item_code']
		row.qty=0
		row.valuation_rate=i['valuation_rate']
		row.warehouse=i['warehouse']
		
	if project:
		se.set("project",project)
		
	se.insert(ignore_permissions=True)
	se.submit()
	frappe.db.commit()
	#frappe.msgprint(" Serial progess")
	#se.submit()


@frappe.whitelist()
def make_se_with_stock(items=None,project=None):
	d={"doctype":"Stock Reconciliation","purpose":"Stock Reconciliation","project":project}
	se=frappe.get_doc(d)
	for i in items:
		row = se.append("items", {})
		row.item_code=i['item_code']
		row.qty=i['qty']
		row.valuation_rate=i['valuation_rate']
		row.warehouse=i['warehouse']

	if project:
		se.set("project",project)
		
	se.insert(ignore_permissions=True)
	se.submit()
	frappe.db.commit()
	#frappe.msgprint(" Serial progess")



@frappe.whitelist()
def create_serial_no_project(item=None):
	return
	print(item,999999999999)
	if not item and frappe.db.exists("Item",item):
		return
	
	if item not in ['1121 AF20-S-PEA-C-HS','1111 P-146 NAVF20-L-OFW-CHA-BP--','1111 P-146 NAVF20-L-OFW-CHA-BP--SH','1003 AW19DS42-GLD-M','1003 AW19DS42-BLA-L-RAY','0587SS18DBPP02.1-TUR-M-CHA.','0032 -103 DS18DBPF02.1-MLT C-S-MDAL','0587SS18DBPP02.1-TUR-M-CHA.']:
		doc_item=frappe.get_doc("Item",item)
		item_serial=re.findall(r'\d+',doc_item.item_code)
		n = str(random.random())
		if item_serial:
			serial_no="{}.####".format(item_serial[0] or n[2:])
			doc_item.db_set("has_serial_no",1, update_modified=False)
			doc_item.db_set("serial_no_series",serial_no, update_modified=False)
			doc_item.save(ignore_permissions=True)
			frappe.msgprint(" Serial progess")

					
@frappe.whitelist()
def combine_tag_sr(name=None):
	return
	if not name:
		return
	d=frappe.db.sql("""  select name,item_code from `tabSerial No` where  purchase_document_no='{}'   """.format(name),as_dict=1)
	m={"doctype":"Item Tag"}
	itag=frappe.get_doc(m)
	for i in d:
		doc=frappe.get_doc("Item",i['item_code'])
		row = itag.append("items", {})
		row.item_code=doc.name
		row.item_name=doc.item_name
		row.qty=1
		row.bcode=i['name']
		it=int(fetch_item_price(i['item_code']))
		row.rate=it
	itag.save(ignore_permissions=True)
	frappe.msgprint("Tag created")



@frappe.whitelist()
def fetch_item_barcode(barcode=None):
	val=frappe.db.sql(""" select parent from `tabItem Barcode` where barcode='{}' and parent in (select name from `tabItem` where item_group='Sample'  )   """.format(barcode),as_dict=1)
	if val:
		if frappe.db.exists("Item",val[0]['parent']):
			item=val[0]['parent']
			prices=frappe.db.sql("""select item_code from `tabItem Price` where item_code='{}'  and price_list_rate>14999  """.format(val[0]['parent']),as_dict=1)
			if len(prices)!=0:
				item=val[0]['parent']
				return item
			else:
				return item
		else:
			pass


@frappe.whitelist()
def stock_reconcilation_match_stock(event=None):
	if not event:
		return
	doc=frappe.get_doc("Events",event)
	all_items=[]
	stock_items=[]
	item_repeat=[]
	all_items=[]
	duplicate_item=[]
	for i in doc.event_item:
		if i.item_code not in all_items:
			all_items.append(i.item_code)
			
	for j in doc.event_items:
		if j.item_code not in all_items:
			all_items.append(j.item_code)

	

	for i in all_items:
		from erpnext.stock.dashboard.item_dashboard import get_data
		data=get_data(item_code=i)
		if data:
			for n in data:
				if not  n['actual_qty']<0:
					d={}
					item_doc=frappe.get_doc("Item",n['item_code'])
					d['item_code']=n['item_code']
					d['qty']=n['actual_qty']
					d['valuation_rate']=item_doc.valuation_rate
					d['warehouse']=n['warehouse']
					stock_items.append(d)
	


	return stock_items
							


@frappe.whitelist()
def combine_tag_mnaul(name=None):

	# items=[]
	# alls=[]
	df=frappe.get_doc("Item Tag",name)
	# for k in df.items:
	# 	alls.append(k.item_code)
	# # for j in alls:
	# 	d=frappe.db.sql("""  select name,item_code from `tabSerial No` where  item_code='{}'   """.format(j),as_dict=1)
	
	# 	for i in d:
	# 		doc=frappe.get_doc("Item",i['item_code'])
	# 		d={}
	# 		d['item_code']=doc.name
	# 		d['item_name']=doc.item_name
	# 		d['qty']=1
	# 		d['bcode']=i['name']
	# 		it=int(fetch_item_price(i['item_code']))
	# 		d['rate']=it
	# 		items.append(d)
	
	m={"doctype":"Item Tag"}
	itag=frappe.get_doc(m)
	for i in df.items:
		row = itag.append("items",{})
		row.item_code=i.item_code
		row.item_name=i.item_name
		row.qty=i.qty
		row.rate=i.rate
		row.bcode=i.bcode
	itag.insert(ignore_permissions=True)
	frappe.db.commit()


@frappe.whitelist()
def remain_item(se=None,ev=None):
	event_doc=frappe.get_doc("Events",ev)
	stock_doc=frappe.get_doc("Stock Entry",se)
	item_event_item=[]
	item_stock=[]
	item_event_items=[]
	qty_stock=[0]
	qty_event_item=[0]
	qty_event_items=[0]

	#stock
	for i in stock_doc.items:
		qty_stock.append(i.qty)
		item_stock.append(i.item_code)

	print(len(item_stock),'stock entry Item list Length')
	print(sum(qty_stock),'stock entry qty sum')

	#evnet
	table_1_duplicate=[]
	table_2_duplicate=[]
	dup1=[]
	dup2=[]
	for j in event_doc.event_item:
		if j.item_code not in dup1:
			qty_event_item.append(j.qty_sent)
			item_event_item.append(i.item_code)
			dup1.append(j.item_code)
		else:
			d={}
			d['rwo']=i.idx
			d['item']=j.item_code
			table_1_duplicate.append(d)


	
	for k in event_doc.event_items:
		if k.item_code not in dup2:
			qty_event_items.append(k.qty_sent)
			item_event_items.append(k.item_code)
			dup2.append(k.item_code)
		else:
			d={}
			d['rwo']=k.idx
			d['item']=k.item_code
			table_2_duplicate.append(d)

	

	print(sum(qty_event_item),"qty_event_item sum table 1")
	print(len(item_event_item),"item_event_item sum table 1")
	print(sum(qty_event_items),"qty_event_item sum table 2")
	print(len(item_event_items),"item_event_item sum table 2")
	print("event total item both table:-",len(item_event_items)+len(item_event_item))
	print("qty both table sum:-",sum(qty_event_item)+sum(qty_event_items))
	print(table_2_duplicate,'table_2_duplicate ')
	print(table_1_duplicate,"table_1_duplicate")
	both_items=len(set(dup1+dup2))
	print("total event items both table no dup:-",both_items)
	both_items_with_dup=item_event_items+item_event_item
	check_final_miss_item=[]
	for n in both_items_with_dup:
		if n not in item_stock:
			check_final_miss_item.append(n)
			
	print("missing item:-",check_final_miss_item)





@frappe.whitelist()
def set_serial_invoice(doc,method):
	return
	if doc.items:
		for i in doc.items:
			get_srial_no=auto_fetch_serial_number(qty=int(i.qty),item_code=i.item_code,warehouse=i.warehouse)
			if len(get_srial_no)!=0:
				serialno="\n".join(get_srial_no)
				doc.db_set("serial_no",serialno, update_modified=False)
						

@frappe.whitelist()
def wait_wsubmit(doc,method):
	if doc.name=="MAT-STE-2023-00944":
		frappe.throw("wait we are testing confirm ")



@frappe.whitelist(allow_guest=True)
def calculate_qty_of_item(item=None):
	if item:
		get_datas=get_data(item_code=item)
		qty=0
		if len(get_datas)!=0:
			for i in get_datas:
				if not i['actual_qty']<0:
					qty+=int(i['actual_qty'])
					
		return qty or 0
	return 0
					


@frappe.whitelist(allow_guest=True)
def update_item_group():
	frappe.db.sql("""update  `tabItem` set item_group="Sample"    where item_group="Template" and variant_of is not null   """)
	frappe.db.sql("""Update `tabItem` set item_group='Ready Stock'   where item_code like '%RTW' and variant_of is not null  """)
	frappe.db.sql("""Update `tabItem` set item_group='Sample'   where item_code like '%SMPL' and variant_of is not null  """)
	frappe.db.commit()



@frappe.whitelist(allow_guest=True)
def history_sizes(doc,method):
	d={"doctype":"Measurement History","customer":doc.customer,"sales_order":doc.name}
	d['overall_fit']=doc.outfit
	d['silhouette']=doc.silhouette
	d['overall_fit']=doc.outfit
	mh=frappe.get_doc(d)
	for i in doc.items:
		row = mh.append("sizes_attributes", {})
		row.item=i.item_code
		row.custom_attributes=i.custom_attributes
		row.tdress=i.tdress
		row.bottom_length=i.bottom_length
		row.bottom_waist=i.bottom_waist
		row.sleeve_length=i.sleeve_length
	
	for j in doc.measurements:
		row = mh.append("measure", {})
		row.parameter=j.parameter
		row.label=j.label
		row.round=j.round
		
	mh.save(ignore_permissions=True)


@frappe.whitelist(allow_guest=True)
def get_items(item=None):
	if not item:
		return
	items_stock=[]
	doc=frappe.get_doc("Item",item)
	if(doc.variant_of):
		parent_doc=frappe.get_doc("Item",doc.variant_of)
		project=parent_doc.project
		val=[]
		for i in doc.attributes:
			if i.attribute!="Size":
				val.append(i.attribute_value)
		val_tuple=tuple(val)
		if len(val)!=1:
			all_item=frappe.db.sql("""select DISTINCT parent  from  `tabItem Variant Attribute` where variant_of='{}' and attribute_value in {} """.format(parent_doc.name,val_tuple),as_dict=1)
		else:
			if val:
				all_item=frappe.db.sql("""select DISTINCT parent  from  `tabItem Variant Attribute` where variant_of='{}' and attribute_value='{}'  """.format(parent_doc.name,val[0]),as_dict=1)
		if len(all_item)!=0:
			for k in all_item:
				if frappe.db.exists("Item",k['parent']):
					data=get_data(item_code=k['parent'])
					if len(data)!=0:
						for n in data:
							d={}
							d['qty']=n['actual_qty']
							d['warehouse']=n['warehouse']
							d['item']=k['parent']
							items_stock.append(d)
	else:
		if frappe.db.exists("Item",doc.name):
			data=get_data(item_code=doc.name)
			if len(data)!=0:
				for n in data:
					d={}
					d['qty']=n['actual_qty']
					d['warehouse']=n['warehouse']
					d['item']=doc.name
					items_stock.append(d)
					
	if items_stock:
		print(items_stock,'9999999999')
		return items_stock
	else:
		frappe.msgprint("Stock not Found")



@frappe.whitelist()
def create_serial_no_items(doc,method):
	return
	if doc.item_code:
		item_serial=re.findall(r'\d+',doc.item_code)
		n = str(random.random())
		if item_serial:
			serial_no="{}.####".format(item_serial[0] or n[2:])
			doc_item.db_set("has_serial_no",1, update_modified=False)
			doc_item.db_set("serial_no_series",serial_no, update_modified=False)
			doc_item.save(ignore_permissions=True)
			#frappe.msgprint(" Serial progess")




@frappe.whitelist()
def set_serial_no_enabled(doc,method):
	return
	if doc.item_group not in ['Raw Material'] and not doc.variant_of:
		item=doc.item_code
		item_serial=re.findall(r'\d+',item)
		if item_serial and not doc.serial_no_series:
			n = str(random.random())
			serial_no="{}.####".format(item_serial[0] or n[2:])
			doc.db_set("has_serial_no",1, update_modified=False)
			doc.db_set("serial_no_series",serial_no, update_modified=False)



@frappe.whitelist()
def se_transer_check(doc,method):
	if not doc.get("__islocal"):
		print('docs')
		if doc.docstatus==0 and doc.stock_entry_type=="Material Transfer for Manufacture":
			for i in doc.items:
				w_check=[]
				qty_list=[]
				data=get_data(item_code=i.item_code)
				if len(data)!=0:
					print('data enter')
					for n in data:
						if n['warehouse']==i.s_warehouse:
							if n['actual_qty']>=i.qty:
								print('data enter yes')
								w_check.append('Yes')
							else:
								qty_list.append(n['actual_qty'])
								
				else:
					frappe.throw("Item {} Out of Stock, Items Row {} ".format(i.item_code,i.idx))

				if not w_check:
					if qty_list:
						wqty="{}({})".format(i.s_warehouse,qty_list[0])
						msg="आपका के पास Stock  नहीं है ,इस Item {} के लिए |इसके Warehouse:-{} मैं इतना है |आपको जरूरत है इतने की {}|| Item row : {}".format(i.item_code,wqty,i.qty,i.idx)
						frappe.throw(msg)
			



#target warehouse stock entry
@frappe.whitelist()
def set_target_warehouse(doc,method):
	if doc.stock_entry_type=="Manufacture" and doc.work_order:
		wo=frappe.get_doc("Work Order",doc.work_order)
		if wo.sales_order:
			for i in doc.items:
				if frappe.db.exists("Warehouse","Courier Station - NAVYA"):
					if i.t_warehouse:
						if i.t_warehouse!="Courier Station - NAVYA":
							i.set("t_warehouse","Courier Station - NAVYA")
				else:
					frappe.msgprint("Courier Station - NAVYA is not Found")
					
		else:
			for j in doc.items:
				if frappe.db.exists("Warehouse","New added rack  - NAVYA"):
					if j.t_warehouse:
						if j.t_warehouse!="New added rack  - NAVYA":
							j.set("t_warehouse","New added rack  - NAVYA")
						
				else:
					frappe.msgprint("New added rack  - NAVYA is not Found")



@frappe.whitelist()
def set_target_warehouse_wo(doc,method):
	if doc.sales_order:
		if frappe.db.exists("Warehouse","Courier Station - NAVYA"):
			doc.set("fg_warehouse","Courier Station - NAVYA")
		else:
			frappe.msgprint("Courier Station - NAVYA is not Found")
	
	else:
		if frappe.db.exists("Warehouse","New added rack  - NAVYA"):
			doc.set("fg_warehouse","New added rack  - NAVYA")
			
		else:
			frappe.msgprint("New added rack  - NAVYA is not Found")


# @frappe.whitelist()
# def workflow_conditions_stock(doc,method):
# 	condition=["Authorisation Pending",'Authorised']







				

@frappe.whitelist()
def set_delivery_type(doc,method):
	#frappe.msgprint("aa")
	so=[]
	if doc.items:
		for i in doc.items:
			if i.against_sales_order:
				soname=frappe.get_doc("Sales Order",i.against_sales_order)
				if soname.delivery_type:
					so.append(soname.delivery_type)
					
	if so:
		#frappe.msgprint("{}".format(so[0]))
		doc.set("delivery_type",so[0])

