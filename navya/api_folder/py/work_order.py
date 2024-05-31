import frappe
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint
from datetime import date


#sales invoice automane
@frappe.whitelist()
def auto_name_wo(doc,method):
	if not doc.production_plan and doc.project:
		doc.name = make_autoname(doc.project +"/"+ ".####")


@frappe.whitelist()
def update_delivery_date_jc(name=None,dn=None):
	if name and dn:
		frappe.db.sql("""update `tabJob Card` set delivery_date="{}" where work_order="{}" and docstatus=0  """.format(dn,name))
		frappe.db.commit()


@frappe.whitelist()
def fetch_item_mr_jc(source_name, target_doc=None):
        target_doc = get_mapped_doc("Job Card", source_name,
                {"Job Card": {
                        "doctype":"Material Request",
                                "field_map": {
                                        "job_card":"name"
   					}                                     

                         },
			"Job Card": {
            			"doctype": "Material Request Item",
            			"field_map": {
               				"item_code":"item_code",
							"delivery_date":"schedule_date"
				}
            		}
				


        }, target_doc)
        return target_doc


#work order fetch default qty in `Required Items`
@frappe.whitelist()
def fetch_warehouse_wo(doc,method):
	if doc.required_items:
		for i in doc.required_items:

			warehouses=frappe.db.sql("""select warehouse,actual_qty from `tabBin` where item_code='{}' and  actual_qty>0 and warehouse in (select name from `tabWarehouse` where is_group=0 )   """.format(i.item_code),as_dict=1)
			if len(warehouses)!=0:
				w=[]
				get_qty=[]

				for qty in warehouses:
					if qty['actual_qty']!=None:
						get_qty.append(qty['actual_qty'])
						w.append(qty['warehouse'])
					
				qty_all=max(get_qty)

				get_warehouses=frappe.db.sql("""select warehouse from `tabBin` where item_code='{}' and actual_qty='{}' and warehouse not in ('Sampling Unit - NAVYA','Libberheri Work In Progress - NAVYA','Courier Station - NAVYA','Libberheri  - NAVYA')  """.format(i.item_code,qty_all),as_dict=1)
				if get_warehouses:
					i.db_set("source_warehouse",get_warehouses[0]['warehouse'], update_modified=False)
				#else:
					#frappe.throw(" {} {} =={} ".format(i.item_code,warehouse,qty_max))			
			else:
				msg="Insufficient stock for this Item({})".format(i.item_code)
				#frappe.throw(msg)
			
			





@frappe.whitelist()
def wrong_bom(doc,method):
	if doc.production_item and doc.bom_no:
		bom=frappe.db.sql("""select name from `tabBOM`  where item="{}" and name="{}" and docstatus=1   """.format(doc.production_item,doc.bom_no),as_dict=1)
		if len(bom)==0:
			msg="Either BOM is not approved or Select Right BOM for Item:--{}".format(doc.production_item)
			frappe.throw(msg)


@frappe.whitelist()
def bom_submit(doc,method):
	if doc.item and doc.kit_item==0:
		item=frappe.db.sql(""" select name from `tabItem` where item_code='{}' and item_group in  ("M kit","DPK","HEK","BPK")  and disabled=0  """.format(doc.item),as_dict=1)
		if len(item)!=0:
			doc.set("kit_item",1)
			

