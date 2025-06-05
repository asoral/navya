import frappe
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint,flt
from datetime import date


@frappe.whitelist()
def make_stock_entry(work_order_id, purpose, qty=None, target_warehouse=None):
	work_order = frappe.get_doc("Work Order", work_order_id)
	if not frappe.db.get_value("Warehouse", work_order.wip_warehouse, "is_group"):
		wip_warehouse = work_order.wip_warehouse
	else:
		wip_warehouse = None

	stock_entry = frappe.new_doc("Stock Entry")
	stock_entry.purpose = purpose
	stock_entry.work_order = work_order_id
	stock_entry.company = work_order.company
	stock_entry.from_bom = 1
	stock_entry.bom_no = work_order.bom_no
	stock_entry.use_multi_level_bom = work_order.use_multi_level_bom
	stock_entry.custom_linked_production_plan = work_order.production_plan
	# accept 0 qty as well
	stock_entry.fg_completed_qty = (
		qty if qty is not None else (flt(work_order.qty) - flt(work_order.produced_qty))
	)

	if work_order.bom_no:
		stock_entry.inspection_required = frappe.db.get_value("BOM", work_order.bom_no, "inspection_required")

	if purpose == "Material Transfer for Manufacture":
		stock_entry.to_warehouse = wip_warehouse
		stock_entry.project = work_order.project
	else:
		stock_entry.from_warehouse = wip_warehouse
		stock_entry.to_warehouse = work_order.fg_warehouse
		stock_entry.project = work_order.project

	if purpose == "Disassemble":
		stock_entry.from_warehouse = work_order.fg_warehouse
		stock_entry.to_warehouse = target_warehouse or work_order.source_warehouse

	stock_entry.set_stock_entry_type()
	stock_entry.get_items()

	if purpose != "Disassemble":
		stock_entry.set_serial_no_batch_for_finished_good()

	return stock_entry.as_dict()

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
			


@frappe.whitelist()
def create_pick_list(source_name, target_doc=None, for_qty=None):
	for_qty = for_qty or json.loads(target_doc).get("for_qty")
	max_finished_goods_qty = frappe.db.get_value("Work Order", source_name, "qty")
	pro_plan = frappe.get_value("Work Order", source_name, "production_plan")

	def update_item_quantity(source, target, source_parent):
		pending_to_issue = flt(source.required_qty) - flt(source.transferred_qty)
		desire_to_transfer = flt(source.required_qty) / max_finished_goods_qty * flt(for_qty)
		

		qty = 0
		if desire_to_transfer <= pending_to_issue:
			qty = desire_to_transfer
		elif pending_to_issue > 0:
			qty = pending_to_issue

		if qty:
			target.qty = qty
			target.stock_qty = qty
			target.uom = frappe.get_value("Item", source.item_code, "stock_uom")
			target.stock_uom = target.uom
			target.conversion_factor = 1
		else:
			target.delete()

	doc = get_mapped_doc(
		"Work Order",
		source_name,
		{
			"Work Order": {"doctype": "Pick List", "validation": {"docstatus": ["=", 1]}},
			"Work Order Item": {
				"doctype": "Pick List Item",
				"postprocess": update_item_quantity,
				"condition": lambda doc: abs(doc.transferred_qty) < abs(doc.required_qty),
			},
		},
		target_doc,
	)

	doc.custom_production_plan = pro_plan
	doc.for_qty = for_qty

	doc.set_item_locations()

	return doc