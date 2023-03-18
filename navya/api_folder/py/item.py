import frappe
import json 
import re 
import random
from frappe.model.mapper import get_mapped_doc
from frappe.model.naming import make_autoname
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
		rate=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and item_code="{}" ORDER BY creation DESC limit 1""".format(item_code),as_dict=1)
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
		make_variant_item_code(template.item_code, template.item_name, variant)
		variant.save(ignore_permissions=True)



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
def make_price_doc(doc,metod):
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
					
				child_doc.insert()
				child_doc.db_set("workflow_state","Approved", update_modified=False)
				child_doc.db_set("valid_from",before_2_days, update_modified=False)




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
def make_price_doc_save(doc,metod):
	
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
					
				child_doc.save(ignore_permissions=True)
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
		size=frappe.db.sql("""select attribute_value from `tabItem Variant Attribute` where attribute="Size" and parent='{}'  """.format(doc.name),as_dict=1)
		if not size:
			data="Stock:{},Size:{}".format(doc.net_stock_value or 0,'None')
			doc.set('custom_title',data)
			
		if size:
			size=size[0]['attribute_value']
			data="Stock:{},Size:{}".format(doc.net_stock_value or 0,size)
			doc.set('custom_title',data) 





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
	if doc.item:
		items=frappe.get_doc("Item",doc.item)
		if items.has_variants==0 and not items.variant_of:
			doc.set('pattern_not_required',1)







@frappe.whitelist(allow_guest=True)
def serial_no_gen(doc,method):
	item_serial=doc.item_code.split(" ")
	serial_no="{}.####".format(item_serial[0])
	doc.db_set("has_serial_no",1, update_modified=False)
	doc.db_set("serial_no_series",serial_no, update_modified=False)



@frappe.whitelist(allow_guest=True)
def barcode_serial_sle(doc,method):
	doc.queue_action('set_barcode_and_serial', timeout=30000)



@frappe.whitelist(allow_guest=True)
def set_barcode_and_serial(doc,method=None):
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
				row = item_doc.append("barcodes", {})
				row.barcode=son_doc.name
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
	doc_all=frappe.db.sql("""select name from `tabItem` where has_variants=0 and disabled=0 """,as_dict=1)
	for i in doc_all:
		print(i['name'],'name')
		if frappe.db.exists("Item",i['name']):
			doc=frappe.get_doc("Item",i['name'])
			#current_val=float(doc.qty_after_transaction)
			bin=frappe.db.sql("""select sum(qty_after_transaction) as qty from `tabStock Ledger Entry` where item_code='{}'  and docstatus=1  """.format(doc.item_code),as_dict=1)
			if len(bin)!=0:
				if bin[0]['qty']!=None:
					latest_stock=float(bin[0]['qty'])
					doc.db_set("net_stock_value",latest_stock, update_modified=False)
					doc.save()
					frappe.db.commit()





