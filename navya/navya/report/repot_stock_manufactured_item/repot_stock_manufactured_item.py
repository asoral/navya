# Copyright (c) 2023, Indictrans and contributors
# For license information, please see license.txt

# import frappe
import frappe
from frappe import _
from frappe.utils import flt, time_diff_in_hours


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data = get_data(filters)
	return columns, data









def get_data(filters):
	data=[]
	# record_filters = [
	# 	["docstatus", "=", 1],["work_order","iS","NUll"]]
		
		
	# if "bom" in filters:
	# 	record_filters.append(['bom_no',"=",str(filters.bom)])
		
	# if "type" in filters:
	# 	record_filters.append(["stock_entry_type", "=", filters.type])
	cond=[]
	if 'bom' in filters:
		cond.append("  docstatus=1 and work_order is null and bom_no='{}' and stock_entry_type in ('Manufacture','Material Transfer for Manufacture') ".format(filters.bom))
	else:
		cond.append(" docstatus=1 and  work_order is null  and stock_entry_type in ('Manufacture','Material Transfer for Manufacture') ")

	if "type" in filters:
		cond.insert(0,cond[0] + "   and stock_entry_type='{}'  ".format(filters.type))


	group=[]
	if "item_group" in filters:
		group.append(str(filters.item_group))
	

	


	se =frappe.db.sql("""select name ,bom_no from `tabStock Entry`  where  {}  """.format(cond[0]),as_dict=1)

	if se:
		for s in se:
			doc_se=frappe.get_doc("Stock Entry",s['name'])

			for i in doc_se.items:

				if not group:
					d={}
					d['stock_entry']=doc_se.name
					d['se_type']=doc_se.stock_entry_type
					d['item']=i.item_code
					d['item_name']=i.item_name
					d['se_warehouse']=i.s_warehouse
					d['tr_warehouse']=i.t_warehouse
					d['boms']=doc_se.bom_no

					if doc_se.stock_entry_type=="Manufacture":
						d['m_qty']=float(i.qty)
					if doc_se.stock_entry_type=="Material Transfer for Manufacture":
						d['mt_qty']=float(i.qty)
					data.append(d)
						
				if group:
					frappe.log_error(i.item_code,"item group")
					item_group=frappe.db.sql(""" select name from `tabItem` where item_code='{}'  and item_group='{}'   """.format(str(i.item_code),str(group[0])),as_dict=1)
					if item_group:
						d={}
						d['stock_entry']=doc_se.name
						d['se_type']=doc_se.stock_entry_type
						d['item']=i.item_code
						d['item_name']=i.item_name
						d['se_warehouse']=i.s_warehouse
						d['tr_warehouse']=i.t_warehouse
						d['boms']=doc_se.bom_no

						if doc_se.stock_entry_type=="Manufacture":
							d['m_qty']=float(i.qty)
						if doc_se.stock_entry_type=="Material Transfer for Manufacture":
							d['mt_qty']=float(i.qty)
							
						
						data.append(d)


	return data
	
		
		
		
		
def get_columns():
	return [
		{
			"label": ("Stock Entry"),
			"fieldtype": "Link",
			"fieldname": "stock_entry",
			"options": "Stock Entry",
			"width":150,
		},
		{
			"label": _("Stock Entry Type"),
			"fieldtype": "Link",
			"fieldname": "se_type",
			"options": "Stock Entry Type",
			"width":150,
			"hidden":1,
		},
		
		{
			"label": _("Item"),
			"fieldtype": "Link",
			"fieldname": "item",
			"options": "Item",
			"width":150,
		},
		{
			"label": _("Item Name"),
			"fieldtype": "data",
			"fieldname": "item_name",
			"width": 200,
		},
		{
			"label": _("BOM"),
			"fieldtype": "Link",
			"fieldname": "boms",
			"options": "BOM",
			"width":150,
		},
		
		{
			"label": _("QTY(Work Order Required)"),
			"fieldtype": "Data",
			"fieldname": "wo_qty",
			"width": 150,
			"hidden":1
		},

		{
			"label": _("QTY(Work Order Transferred)"),
			"fieldtype": "Int",
			"fieldname": "wot_qty",
			"width": 150,
			"hidden":1
		},

		{
			"label": _("QTY(Material Transfer for Manufacture)"),
			"fieldtype": "Data",
			"fieldname": "mt_qty",
			"width":300,
		},


		{
			"label": _("QTY(Manufacture)"),
			"fieldtype": "Data",
			"fieldname": "m_qty",
			"width": 200,
		},
		
		{
			"label": _("Source Warehouse"),
			"fieldtype": "data",
			"fieldname": "se_warehouse",
			"width": 150,
            "hidden":1,
		},
		{
			"label": _("Target Warehouse"),
			"fieldtype": "data",
			"fieldname": "tr_warehouse",
			"width": 150,
			"hidden":1
		},

	]
