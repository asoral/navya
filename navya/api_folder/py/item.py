import frappe
import json 
import re 
import random
from frappe.model.mapper import get_mapped_doc
from frappe.model.naming import make_autoname
from erpnext.stock.utils import get_latest_stock_qty
from erpnext.stock.dashboard.item_dashboard import get_data
from erpnext.stock.doctype.serial_no.serial_no import auto_fetch_serial_number
from navya.api_folder.py.item_variants import create_multiple_variants_custom,make_variant_item_code_custom
from erpnext.controllers.item_variant import (create_multiple_variants,generate_keyed_value_combinations,get_variant,create_variant,
			copy_attributes_to_variant,make_variant_item_code)








@frappe.whitelist(allow_guest=True)
def set_project_att(doc,method):
	if doc.project and doc.variant_of:
		for i in  doc.attributes:
			i.db_set("project",doc.project, update_modified=False)



@frappe.whitelist(allow_guest=True)
def set_price_tag(item_code=None):
	if item_code!=None:
		rate=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and item_code='{}' ORDER BY modified DESC   """.format(item_code),as_dict=1)
		if len(rate)!=0:
			return  rate[0]['price_list_rate']
		else:
			return 0

@frappe.whitelist(allow_guest=True)
def create_item_price(doc,method):
	if doc.variant_of:
		price=frappe.db.sql("""select name,price_list_rate,price_list from `tabItem Price` where item_code='{}' and workflow_state="Approved"  ORDER BY creation DESC limit 1""".format(doc.variant_of),as_dict=1)
		if len(price)!=0:
			d={"doctype":"Item Price", "item_code":doc.item_code,"price_list_rate":price[0]['price_list_rate'],"price_list":price[0]['price_list']}
			ip=frappe.get_doc(d)
			ip.insert()
			ip.db_set("workflow_state","Approved",update_modified=False)
			#frappe.db.commit()




@frappe.whitelist(allow_guest=True)
def change_group(doc,method):
	return
	if doc.variant_of:
		doc.set('item_group',"Sample")
		doc.update()



frappe.whitelist(allow_guest=True)
def price_update_variant(doc,method):
	if doc.item_code:
		template=frappe.db.sql("""select item_code from `tabItem` where has_variants=1 and item_code="{}" """.format(doc.item_code),as_dict=1)
		if template:
			get_variant=frappe.db.sql("""select name from `tabItem Price`   where item_code in (select item_code from `tabItem` where variant_of="{}" and has_variants=0 ) """.format(doc.item_code),as_dict=1)
			if get_variant:
				for j in get_variant:
					doc_price=frappe.get_doc("Item Price",j['name'])
					doc_price.db_set("price_list_rate",doc.price_list_rate, update_modified=False)


@frappe.whitelist(allow_guest=True)
def create_variant_project(item, args):

	print(item,"111122222222222ssssssssssssss")
	
	items=json.loads(item)
	for item in items:
		if isinstance(args, str):
			args = json.loads(args)

		template = frappe.get_doc("Item", item)
		variant = frappe.new_doc("Item")
		variant.variant_based_on = "Item Attribute"
		variant_attributes = []
		added_atributes=[]

		for d in template.attributes:
			if d.attribute not in added_atributes:
				variant_attributes.append({"attribute": d.attribute, "attribute_value": args.get(d.attribute)})
				added_atributes.append(d.attribute)

		variant.set("attributes", variant_attributes)
		copy_attributes_to_variant(template, variant)
		#make_variant_item_code(template.item_code, template.item_name, variant)
		make_variant_item_code_custom(template.item_code, template.item_name, variant)
		variant.save(ignore_permissions=True)
		frappe.msgprint("Item Created")



@frappe.whitelist()
def remove_duplicate(doc,metod):
	if doc.variant_of:
		c=[]
		u=[]
		a=[]
		uoms_doc=doc.uoms
		doc.uoms=[]

		item_defaults_doc=doc.item_defaults
		doc.item_defaults=[]
		attributes_doc=doc.attributes
		doc.attributes=[]
		for i in uoms_doc:
			if i.uom not in u:
				row=doc.append("uoms",{})
				row.uom=i.uom
				row.conversion_factor=i.conversion_factor
				u.append(i.uom)
		for i in item_defaults_doc:
			if i.company not in c:
				row=doc.append("item_defaults",{})
				row.company=i.company
				row.default_warehouse=i.default_warehouse
				c.append(i.company)
		if doc.variant_of:
			for i in attributes_doc:
				if i.attribute not in a:
					row=doc.append("attributes",{})
					row.attribute=i.attribute
					row.attribute_value=i.attribute_value
					a.append(i.attribute)



@frappe.whitelist()
def make_price_doc(doc,method):
	from datetime import datetime
	from frappe.utils import add_to_date
	today = datetime.now().strftime('%Y-%m-%d')
	before_2_days = add_to_date(datetime.now(), days=-2, as_string=True)
	if doc.item_code:
		get_variant_price=frappe.db.sql(""" select name from `tabItem Price`  where item_code="{}"  """.format(doc.item_code),as_dict=1)
		if  not get_variant_price and  doc.variant_of:
			get_price=frappe.db.sql("""select name from `tabItem Price` where item_code="{}" """.format(doc.variant_of),as_dict=1)
			if get_price:
				price_doc=frappe.get_doc("Item Price",get_price[0]['name'])
				child_doc= frappe.get_doc({
					'doctype': 'Item Price',
					'item_code':doc.item_code,
					"price_list":price_doc.price_list,
					"price_list_rate":price_doc.price_list_rate,
					"valid_from":before_2_days,
					
					})
					
				child_doc.insert(ignore_permissions=True)
				child_doc.db_set("workflow_state","Approved", update_modified=False)
				child_doc.db_set("valid_from",before_2_days, update_modified=False)
				frappe.db.commit()
			else:
				frappe.msgprint("Price is not found for Template")




@frappe.whitelist()
def item_auto_name(doc,method):
	n = random.randint(0,500)  
	if doc.project:
		doc_project=frappe.get_doc("Project",doc.project)
		get_no=re.findall(r'\d+',doc_project.project_name)
		if len(get_no)!=0:
			doc.name = make_autoname(str(get_no[0]) +"-" + ".#####")
		else:
			doc.name = make_autoname(str(n) + "-" + ".#####")
	else:
		doc.name = make_autoname(str(n) + "-" + ".#####")


@frappe.whitelist()
def stock_value_update(doc,method):
	if doc.item_code and doc.is_cancelled==0:
		doc_item=frappe.get_doc("Item",doc.item_code)
		if doc.qty_after_transaction!=None:
			current_val=float(doc.qty_after_transaction)
			bin=frappe.db.sql("""select sum(qty_after_transaction) as qty from `tabStock Ledger Entry` where item_code='{}' and name!='{}' and docstatus=1  """.format(doc.item_code,doc.name),as_dict=1)
			if len(bin)!=0:
				if bin[0]['qty']!=None:
					latest_stock=float(bin[0]['qty'])+current_val
					doc_item.db_set("net_stock_value",latest_stock, update_modified=False)



@frappe.whitelist(allow_guest=True)
def make_price_doc_save(doc,method):
	if doc.get("__islocal"):
		return
	if frappe.db.exists("Item",doc.name):
		return
	
	if not doc.get("__islocal") and doc.variant_of:
		get_variant_price=frappe.db.sql(""" select name from `tabItem Price`  where item_code="{}"  """.format(doc.name),as_dict=1)
		if  not get_variant_price:
			get_price=frappe.db.sql("""select name from `tabItem Price` where item_code='{}'   """.format(doc.variant_of),as_dict=1)
			if get_price:
				price_doc=frappe.get_doc("Item Price",get_price[0]['name'])
				child_doc= frappe.get_doc({
					'doctype': 'Item Price',
					"item_code":doc.name,
					"price_list":price_doc.price_list,
					"price_list_rate":price_doc.price_list_rate,
					
					})
					
				child_doc.save()
				child_doc.db_set("workflow_state","Approved", update_modified=False)


@frappe.whitelist(allow_guest=True)
def make_price_doc_save_cs(name=None):
	if not name:
		return
		
	doc=frappe.get_doc("Item",name)
	
	if not doc.get("__islocal"):
		get_variant_price=frappe.db.sql(""" select name from `tabItem Price`  where item_code="{}"  """.format(doc.item_code),as_dict=1)
		if  not get_variant_price and  doc.variant_of:
			get_price=frappe.db.sql("""select name from `tabItem Price` where item_code="{}" """.format(doc.variant_of),as_dict=1)
			if get_price:
				price_doc=frappe.get_doc("Item Price",get_price[0]['name'])
				child_doc= frappe.get_doc({
					'doctype': 'Item Price',
					'item_code':doc.item_code,
					"price_list":price_doc.price_list,
					"price_list_rate":price_doc.price_list_rate,
					
					})
					
				child_doc.insert(ignore_permissions=True)
				child_doc.db_set("workflow_state","Approved", update_modified=False)
				frappe.msgprint("Price Created successfully")
		else:
			frappe.msgprint("Already exists price")



@frappe.whitelist(allow_guest=True)
def stock_value_update_manual(item=None):
	if not item:
		return
		
	doc=frappe.get_doc("Item",item)
	if not doc.get("__islocal"):
		bin=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code='{}' """.format(doc.item_code),as_dict=1)
		if len(bin)!=0:
			if bin[0]['qty']!=None:
				doc.db_set("net_stock_value",bin[0]['qty'], update_modified=False)




@frappe.whitelist(allow_guest=True)
def stock_value_update_bin(doc,method):
	if not doc.get("__islocal"):
		bin=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code='{}' """.format(doc.item_code),as_dict=1)
		if len(bin)!=0:
			if bin[0]['qty']!=None:
				doc_item=frappe.get_doc("Item",doc.item_code)
				doc_item.set('net_stock_value',bin[0]['qty'])
				doc_item.save(ignore_permissions=True)



@frappe.whitelist(allow_guest=True)
def custom_title_fields(doc,method):
	if not doc.get("__islocal"):
		nety=doc.net_stock_value or 0
		net_int=int(nety)

		#net stock latest fetch
		from erpnext.stock.dashboard.item_dashboard import get_data
		net_stock=0
		net_stock_list=[0]
		sstock=[0]
		sw=[]
		wsw=[0]
		project_qty=[0]
		get_child=frappe.db.sql("""select name from `tabWarehouse` where parent_warehouse='Santushti - NAVYA' and disabled=0  """,as_dict=1)
		if get_child:
			for w in get_child:
				if w['name']:
					sw.append(w['name'])

		get_stock=get_data(item_code=doc.item_code)
		santushti_stock_bal=[0]
		for sws in get_child:
			if frappe.db.exists("Warehouse",sws['name']):
				s_qty=get_latest_stock_qty(item_code=doc.name,warehouse=sws['name'])
				if s_qty:
					santushti_stock_bal.append(s_qty)



		so_qty=[0]
		get_total_bal=get_latest_stock_qty(item_code=doc.name) or 0
		so_per_dl=frappe.db.sql("""select item_code,parent,qty from `tabSales Order Item` where  docstatus=1 and item_code='{}'  and parent in (select name from `tabSales Order` where docstatus=1 and per_delivered <90 and status not in ('Closed','Completed') )  """.format(doc.name),as_dict=1)
		

		prices=set_price_tag(item_code=doc.item_code)
		doc.set('net_stock_value',0)
		if prices:
			doc.set("custom_rate",prices)
			get_discounted_amount=(prices*doc.max_discount)/100
			doc.set("custom_discount_amount",get_discounted_amount)
			discounted_prices=prices-get_discounted_amount
			doc.set("custom_discounted_price",discounted_prices)
		TAG_RE = re.compile(r'<[^>]+>')
		des=TAG_RE.sub(',',doc.description)
		doc.set("custom_cdes",des)

		nts=abs(sum(net_stock_list)-sum(so_qty))
		doc.db_set("net_stock_value",get_total_bal, update_modified=False)
		rvqty=reserve_qty(item_code=doc.item_code) or 0
		net_total_res=get_total_bal-rvqty
		penqty=get_pending_qty(item_code=doc.name)
		doc.set("custom_ps",0)
		doc.set("custom_ps",float(penqty))
		doc.set("custom_as",0)
		doc.set("custom_as",float(net_total_res))
		doc.set("custom_ws",0)
		doc.set("custom_ws",float(sum(santushti_stock_bal)))
		#-------end-------------
		color_1=frappe.db.sql("""select attribute_value from `tabItem Variant Attribute` where attribute="Colour" and parent='{}'  """.format(doc.name),as_dict=1)
		assemb_production_plan_doc_query = frappe.db.sql(f"""
			SELECT pp.name from `tabProduction Plan` pp
			join `tabProduction Plan Item` ppi ON ppi.parent = pp.name
			where ppi.item_code = '{doc.name}' 
			""",as_dict = True)
		
		sub_assemb_production_plan_doc_query = frappe.db.sql(f"""
		SELECT pp.name from `tabProduction Plan` pp
		join `tabProduction Plan Sub Assembly Item` ppsai ON ppsai.parent = pp.name
		where ppsai.production_item = '{doc.name}'	  
		""",as_dict = True)

		size=frappe.db.sql("""select attribute_value from `tabItem Variant Attribute` where attribute="Size" and parent='{}'  """.format(doc.name),as_dict=1)
		if not size:
			data="SS:{},NS:{},AS:{},WS:{},RS:{},₹{},{}%".format(sum(santushti_stock_bal),get_total_bal,net_total_res,penqty,rvqty,prices,doc.max_discount)
			
			for pro in sub_assemb_production_plan_doc_query:
				production_doc = frappe.get_doc("Production Plan",pro.get("name"))
				for assemb in production_doc.po_items:
					if assemb.item_code == doc.name:
						assemb.db_set("custom_net_stock",data, update_modified=False)
				for sub_assemb in production_doc.sub_assembly_items:
					if sub_assemb.production_item == doc.name:
						sub_assemb.db_set("custom_net_stock",data, update_modified=False)
			doc.set('custom_title',data)

		if size:
			size=size[0]['attribute_value']
			get_sizes=frappe.db.sql("""select abbr from `tabItem Attribute Value` where parent="Size" and attribute_value='{}' """.format(size),as_dict=1)
			abr=[]
			if get_sizes:
				abr.append(get_sizes[0]['abbr'][:3])
			else:
				abr.append("NT")
			data="SS:{},NS:{},AS:{},WS:{},RS:{},{},₹{},{}%".format(sum(santushti_stock_bal),get_total_bal,net_total_res,penqty,rvqty,abr[0],prices,doc.max_discount)

			for pro in assemb_production_plan_doc_query:
				production_doc = frappe.get_doc("Production Plan",pro.get("name"))
				for assemb in production_doc.po_items:
					if assemb.item_code == doc.name:
						assemb.db_set("custom_net_stock",data, update_modified=False)
				for sub_assemb in production_doc.sub_assembly_items:
					if sub_assemb.production_item == doc.name:
						sub_assemb.db_set("custom_net_stock",data, update_modified=False)

			doc.db_set("custom_title",data, update_modified=False)
			if frappe.db.exists("Clothing sizes",size):
				doc.db_set("product_size",size, update_modified=False)

		if len(color_1)!=0:
			if color_1[0]['attribute_value']!=None:
				colors=color_1[0]['attribute_value'].strip()
				if frappe.db.exists("Clothes Color",colors):
					doc.db_set("product_color",colors, update_modified=False)






@frappe.whitelist(allow_guest=True)
@frappe.validate_and_sanitize_search_inputs
def filter_item_code_drw(doctype, txt, searchfield, start, page_len, filters):
	if filters.get('customer_order_number'):
		return frappe.db.sql("""select item_code from `tabSales Order Item` where parent='{}' """.format(filters.get('customer_order_number')) )



@frappe.whitelist(allow_guest=True)
def stock_reconcilation_ev(source_name, target_doc=None):
        target_doc = get_mapped_doc("Events", source_name,
                {"Events": {
                        "doctype": "Stock Reconciliation",
                                "field_map": {
                                        "event_name": "event_name"
   					}                                     

                         },
			"Event Item": {
            			"doctype": "Stock Reconciliation Item",
            			"field_map": {
               				"item_code":"item_code",
                            "source_warehouse":"warehouse"
				}
            		},
				"Event Child 2": {
            				"doctype": "Stock Reconciliation Item",
           				 	"field_map": {
									"item_code":"item_code",
                        			"source_warehouse":"warehouse"

           		 }



        }}, target_doc)
        return target_doc



@frappe.whitelist(allow_guest=True)
def check_item_disabled(doc,method):
	if not doc.get("__islocal"):
		if doc.workflow_state in ['Authorisation Pending','Authorised','Send For Authorisation']:
			prod=frappe.get_doc("Item",doc.item)
			if prod.disabled==1:
				frappe.throw("Production Item is disabled")
				
			for i in doc.items:
				item_doc=frappe.get_doc("Item",i.item_code)
				if item_doc.disabled==1:
					msg="Item {} is disabled row: {}".format(i.item_code,i.idx)
					frappe.throw(msg)

@frappe.whitelist(allow_guest=True)
def pattern_not_required(doc,method):
	if doc.item and not doc.get("__islocal"):
		items=frappe.get_doc("Item",doc.item)
		if items.has_variants==0 and not items.variant_of and items.item_group in ["M kit","DPK","BPK","HEK"]:
			doc.db_set("pattern_not_required",1, update_modified=False)







@frappe.whitelist(allow_guest=True)
def serial_no_gen(doc,method):
	return
	item_serial=re.findall(r'\d+',doc.item_code)
	n = str(random.random())
	if len(item_serial)!=0:
		serial_no="{}.####".format(item_serial[0])
		doc.db_set("has_serial_no",1, update_modified=False)
		doc.db_set("serial_no_series",serial_no, update_modified=False)



# @frappe.whitelist(allow_guest=True)
# def barcode_serial_sle(doc,method):
# 	doc.queue_action('set_barcode_and_serial', timeout=30000)



@frappe.whitelist(allow_guest=True)
def set_barcode_and_serial(doc,method=None):
	return
	#----------------barcode save-------
	if doc.serial_no:
		#frappe.throw("lllllll")
		doc_no=doc.serial_no
		split_son=doc_no.split("\n")
		for s in split_son:
			son_doc=frappe.get_doc("Serial No",s)
			item_doc=frappe.get_doc("Item",son_doc.item_code)
			br_exists=frappe.db.sql("""select parent from `tabItem Barcode` where barcode='{}' """.format(son_doc.name),as_dict=1)
			if len(br_exists)==0:
				#row = item_doc.append("barcodes", {})
				#row.barcode=son_doc.name
				item_doc.save(ignore_permissions=True)

			tag_exists=frappe.db.sql("""select name from `tabItem Tag` where tag_item_serial='{}' """.format(son_doc.item_code),as_dict=1)
			if len(tag_exists)!=0:
				tag_doc=frappe.get_doc("Item Tag",tag_exists)
				check_bcode=frappe.db.sql("""select name from `tabItem tag child` where  bcode='{}'  and parent='{}'  """.format(son_doc.name,tag_doc),as_dict=1)
				if len(check_bcode)==0:
					row = tag_doc.append("items", {})
					row.item_code=son_doc.item_code
					row.bcode=son_doc.name
					row.qty=1
					tag_doc.save(ignore_permissions=True)
			else:
				tags = frappe.get_doc({"doctype":"Item Tag","tag_item_serial":son_doc.item_code})
				row = tags.append("items", {})
				row.item_code=son_doc.item_code
				row.bcode=son_doc.name
				row.qty=1
				tags.save(ignore_permissions=True)


@frappe.whitelist()
def stock_value_command_line():
	doc_all=frappe.db.sql(""" select name,project,variant_of from `tabItem` where has_variants=0 and disabled=0 and ignore_project=1 and item_code like "1540%" """,as_dict=1)
	disks=[]
	print(len(doc_all),'doc_all')
	for i in doc_all:
		print(i['name'],'name')
		if i['project']:
			if not frappe.db.exists("Project",i['project']):
				continue
		if i['variant_of']:
			if not frappe.db.exists("Item",i['variant_of']):
				continue



	
		if i['name'] not in ['841 -M-PEA-CTON-BP-k','841 -L-SK BL-CTON-BP-k','682NAVDS19DBPDHE02.1T-DPCH-M-CTON-BP-SHW-KFBPHW','840-M-BLU-BP-k','841 -L-PEA-CTON-BP-k','591 NAVDS19DBPPMEHE03.1T-PLIN-OFW-S','2SOZS7"','2SOZS14"','2SOZG7"','2SOZG14"','2" Trim GLD','1576 -71 Peonica-Coll-2 Pc Cullote Set-L-BLU-CTON-DP-HE-CTM-k','1576 -71 Peonica-Coll-2 Pc Cullote Set-L-BLU-CTON-DP-HE-CTM','1564 -27 Femyna-Long Top-M-YEL-CCREP-BP-CTM-k','1576 -47 Peonica-Maxi Dress-XS-BLU-CHA-CTM-HE-DP','1540 -55 Moroccan-2 piece Pant Set-M-MDAL-BP','1540 -55 Moroccan-2 piece Pant Set-L-MDAL-WHI-BP','1515 Jaipore Lehnga Set-C-PIS GRE-CHA-BP-MHW','1502 -1 Patch Match -Dress-M-OR-CHA-BP-RTW','1472 -47 Paisley -Coll-Maxi Dress-S-MDAL-BLA-BP-DP','1472 -47 Paisley -Coll-Maxi Dress-M-MDAL-BLA-BP-DP','1472 -47 Paisley -Coll-Maxi Dress-L-MDAL-BLA-BP-DP','1310 Periwinkle Paisley Garara-M-CHA-HE-PCHPNK','1310 Periwinkle Paisley Anarkali-M-CHA-PCHPNK-HE-MEMB-BP','1304 P193-DR-193','1284 AF20-JRSY-BLA-XS','1284 AF20-JRSY-BLA-XS','123 -1 test -Dress-M-INK BL','1131 NAVF20 P-614-XS-CHA-BP-PEA-','1130NAVSS20D-XS-CHA-PCHPNK-BP','1111 P-146 NAVF20-L-OFW-CHA-BP--','0587SS18DBPP02.1-TUR-M-CHA.','0483-BLA-C-CAS P-740-Kit','0483-BLA-C-CAS P-740','0032 -103 DS18DBPF02.1-MLT C-S-MDAL','0032','2" Trim','1.25" Elastic','1.25" Trim','1003 AW19DS42-BLA-L-RAY','1003 AW19DS42-CL-GRY-LNT-TNC','1003 AW19DS42-CS-GRY-LNT-TNC']:
			if frappe.db.exists("Item",i['name']):
				doc=frappe.get_doc("Item",i['name'])
				if doc.ignore_project==0:
					net_stock=0
					from erpnext.stock.dashboard.item_dashboard import get_data
					get_stock=get_data(item_code=doc.item_code)
					for jk in get_stock:
							if not jk['actual_qty']<0:
								net_stock+=jk['actual_qty']
								
					doc.db_set("net_stock_value",net_stock, update_modified=False)
					doc.db_set("ignore_project",1, update_modified=False)
					try:
						doc.save()
						frappe.db.commit()
					except:
						from navya.api_folder.py.test_1 import remove_duplicate_attribute
						m=[]
						#d={'item_code':i['name']}
						#m.append(d)
						#remove_duplicate_attribute(m)
						continue





@frappe.whitelist()
def net_stock_update_data(item=None):
	if not item:
		return
	
	doc=frappe.get_doc("Item",item)
	old_stock=int(doc.net_stock_value)
	from erpnext.stock.dashboard.item_dashboard import get_data
	net_stock=0
	get_stock=get_data(item_code=doc.item_code)
	for jk in get_stock:
		if not jk['actual_qty']<0:
			net_stock+=jk['actual_qty']
			
	if old_stock!=int(net_stock):
		doc.db_set("net_stock_value",net_stock, update_modified=False)
		doc.save(ignore_permissions=True)
		return 1
		



@frappe.whitelist()
def total_save_estimate(doc,method):
	if doc.items:
		amount=[0]
		for i in doc.items:
			amount.append(i.amount)
			
		doc.set("total_amount",sum(amount))




@frappe.whitelist()
def update_valuation_rate(name=None):
	if name:
		doc=frappe.get_doc("Events",name)
		if doc.event_item:
			for j in doc.event_item:
				itemdoc=frappe.get_doc("Item",j.item_code)
				j.db_set("valuation_rate",itemdoc.valuation_rate, update_modified=False)
		if doc.event_items:
			for j in doc.event_items:
				itemdoc=frappe.get_doc("Item",j.item_code)
				j.db_set("valuation_rate",itemdoc.valuation_rate, update_modified=False)
		doc.save()
		frappe.msgprint("Rate updated")



@frappe.whitelist()
def day_subtract_price(doc,method):
	from datetime import datetime
	from frappe.utils import add_to_date
	today = datetime.now().strftime('%Y-%m-%d')
	before_03_days = add_to_date(datetime.now(), days=-3, as_string=True)
	doc.db_set("valid_from",before_03_days, update_modified=False)



@frappe.whitelist()
def make_price_for_child(doc,method):
	get_parent_child=frappe.db.sql("""select name from `tabItem` where parent_item='{}'  """.format(doc.item_code),as_dict=1)
	if len(get_parent_child)!=0:
		for i in get_parent_child:
			d={"doctype":"Item Price","price_list":"Selling","price_list_rate":doc.price_list_rate}
			d['item_code']=i['name']
			check_price_exists=frappe.db.sql("""select name from `tabItem Price` where item_code='{}'  """.format(i['name']),as_dict=1)
			if len(check_price_exists)==0:
				child_price=frappe.get_doc(d)
				child_price.insert(ignore_permissions=True)
				child_price.db_set("workflow_state","Approved",update_modified=False)
			else:
				frappe.db.sql("""update `tabItem Price` set price_list_rate='{}' where item_code='{}' """.format(doc.price_list_rate,i['name']))
				frappe.db.commit()




@frappe.whitelist()
def make_muli_variants_pro(values=None):
	if not values:
		return
	val=json.loads(values)
	templates=val['template']
	print(templates,999999999)
	del val['template']
	print(val,'val')
	for i in templates:
		print(i,'aaaaaaaawwwwwwww')
		create_multiple_variants_custom(i,val)




@frappe.whitelist()
def finding_warehouse_si(qty=None,item=None):
	if not qty and not item:
		return
	
	doc=frappe.get_doc("Item",item)
	qty_count=[]
	get_stock=get_data(item_code=doc.item_code)
	for jk in get_stock:
		if not jk['actual_qty']<0:
			if int(jk['actual_qty'])>int(qty):
				qty_count.append("wwww")
				return jk['warehouse']
	if not qty_count:
		frappe.msgprint("Not Stock")

	

@frappe.whitelist()
def finding_warehouse_si_before_insert(doc,method):
	qty_count=[]
	if doc.items:
		for i in doc.items:
			get_stock=get_data(item_code=i.item_code)
			for jk in get_stock:
				if not jk['actual_qty']<0:
					if int(jk['actual_qty'])>=int(i.qty):
						qty_count.append("wwww")
						i.db_set("warehouse",jk['warehouse'], update_modified=False)
						get_srial_no=auto_fetch_serial_number(qty=int(i.qty),item_code=i.item_code,warehouse=jk['warehouse'])
						if len(get_srial_no)!=0:
							sr="\n".join(get_srial_no)
							i.db_set("serial_no",sr, update_modified=False)
							
					frappe.msgprint("Item not in Stock")





@frappe.whitelist()
def finding_warehouse_si_before_insert_so(doc,method):
	return
	stock_val=[]
	idx_count=[]
	not_stock=[]
	if doc.items:
		for i in doc.items:
			get_stock=get_data(item_code=i.item_code)
			not_stock=[]
			idx_count=[]
			qtys=[]
			if len(get_stock)!=0:
				for jk in get_stock:
					if not jk['actual_qty']<0:
						if int(jk['actual_qty'])>=int(i.qty):
							qtys.append(i.idx)
							i.db_set("warehouse",jk['warehouse'], update_modified=False)
							
						else:
							idx_count.append(i.idx)
			else:
				msg="Row {} Item Out of stock".format(i.idx)
				frappe.msgprint(msg)
				
			if not qtys:
				msg="Row {} Item Out of stock".format(i.idx)
				frappe.msgprint(msg)


@frappe.whitelist()
def reserve_qty(item_code=None):
	rqty=[0]
	if item_code:
		get_so=frappe.db.sql("""select parent,qty from `tabSales Order Item` where docstatus=1 and item_code='{}' and  parent in (select name from `tabSales Order` where docstatus=1 and per_delivered<90 )   """.format(item_code),as_dict=1)
		if len(get_so)!=0:
			for i in  get_so:
				qty_so=i['qty']
				dn=frappe.db.sql("""select item_code,qty from `tabDelivery Note Item` where docstatus=1 and against_sales_order='{}' and item_code='{}'  """.format(i['parent'],item_code),as_dict=1)
				if len(dn)==0:
					rqty.append(qty_so)
				if len(dn)!=0:
					dn_qty=[0]
					for j in dn:
						dn_qty.append(j['qty'])
					oqty=qty_so-sum(dn_qty)
					rqty.append(oqty)
	return sum(rqty)


@frappe.whitelist()
def get_pending_qty(item_code=None):
	pqty=[0]
	if item_code:
		get_wo=frappe.db.sql("""select  name,qty,produced_qty from `tabWork Order` where production_item='{}' and docstatus=1 and produced_qty!=qty and status not in ('Completed','Closed')   """.format(item_code),as_dict=1)
		if len(get_wo)!=0:
			for i in get_wo:
				pending_qty_to_produce = float(i['qty']) - float(i['produced_qty'])
				pqty.append(pending_qty_to_produce)

	return sum(pqty)


@frappe.whitelist()
def create_asset_tag(items):
    items = json.loads(items)
    asset_tag_doc = frappe.new_doc("Asset Tag")
    for docs in items:
        asset_doc = frappe.get_doc("Asset",docs.get("name"))
        item_code_data = asset_doc.asset_name
        item_code = item_code_data[:-5]
        asset_tag_doc.append("items",{
            "item_code" : item_code,
            "qty" : 1,
            "asset" : docs.get("name"),
            "asset_category":asset_doc.asset_category,
            "location":asset_doc.location,
            "custodian":asset_doc.custodian,
            "silhouette_code":asset_doc.custom_silhouette_code,
            "silhouette_name":asset_doc.custom_silhouette_name,
            "pattern":asset_doc.custom_pattern,
            "imageb":asset_doc.image,
			"custom_no_of_component":asset_doc.custom_no_of_component
        })
    asset_tag_doc.insert()
    asset_tag_doc.submit()
    return asset_tag_doc.name



@frappe.whitelist()
def consolidate_asset_movement(asset_movement_names):
	asset_movement_names = json.loads(asset_movement_names)
	if not asset_movement_names:
		frappe.throw("No Asset Movements selected for consolidation.")

	consolidated = frappe.new_doc("Asset Movement")
	consolidated.purpose = "Transfer"

	for name in asset_movement_names:
		movement = frappe.get_doc("Asset Movement", name)

		for row in movement.assets:
			consolidated.append("assets", {
				"asset": row.asset,
				"source_location": row.source_location,
				"target_location": row.target_location,
				"to_employee": row.to_employee,
				"from_employee":row.from_employee,
				"custom_no_of_component":row.custom_no_of_component
			})

	consolidated.insert(ignore_permissions=True)
	return consolidated.name