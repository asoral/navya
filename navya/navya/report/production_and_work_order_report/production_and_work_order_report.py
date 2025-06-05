# Copyright (c) 2025, Indictrans and contributors
# For license information, please see license.txt

import frappe
from erpnext.accounts.doctype.pos_invoice.pos_invoice import get_stock_availability
from fashion_navya.utils.overides.pos import get_stock_availability_custom
def execute(filters=None):
	columns = get_columns(filters)
	data = get_data(filters)
	return columns, data




def get_data(filters):
	data = []
	conditions = []
	filters_dict = {"status": ["not in", ["Completed", "Cancelled"]]}

	# if filters.get("from_date") and filters.get("to_date"):
	# 	from_date = frappe.db.escape(filters.get("from_date"))  
	# 	to_date = frappe.db.escape(filters.get("to_date"))
		# filters_dict["planned_start_date"] = ["between", [filters.get("from_date"), filters.get("to_date")]]

	if filters.get("project"):
		conditions.append(f"wo.project = '{filters.get('project')}'")
		filters_dict["project"] = filters.get("project")


	if filters.get("company"):
		conditions.append(f"wo.company = '{filters.get('company')}'")
		filters_dict["company"] = filters.get("company")

	if filters.get("production_plan"):
		conditions.append(f"wo.production_plan = '{filters.get('production_plan')}'")
		filters_dict["production_plan"] = filters.get("production_plan")

	if filters.get("item_to_manufacture"):
		conditions.append(f"wo.production_item = '{filters.get('item_to_manufacture')}'")
		filters_dict["production_item"] = filters.get("item_to_manufacture")

	conditions_str = " AND ".join(conditions) if conditions else "1=1"

	work_orders = frappe.get_all(
		"Work Order",
		filters=filters_dict,
		distinct=True,
		fields=["production_plan", "production_item", "qty", "project", "name"],
	)
	

	raw_materials = frappe.db.sql(
		f"""
		SELECT DISTINCT woi.parent AS work_order,
						woi.item_code AS item_code,
						woi.required_qty, 
						wo.production_plan,
						wo.production_item, 
						wo.qty,
						wo.project
		FROM `tabWork Order` wo
		JOIN `tabWork Order Item` woi ON woi.parent = wo.name
		WHERE {conditions_str} 
		""",
		as_dict=True,
	)

	raw_material_map = {}
	for rm in raw_materials:
		if rm.work_order not in raw_material_map:
			raw_material_map[rm.work_order] = []
		raw_material_map[rm.work_order].append(rm)

	for wo in work_orders:
		total_sum = 0
		doc = frappe.get_doc("Work Order", wo.name)
		material_request_order = frappe.get_value("Material Request",{"work_order":wo.get("name")},"per_ordered")
		stock_entry_trans = frappe.get_value("Stock Entry", {"work_order":wo.get("name")},"per_transferred")

		data.append(
			{
				"production_plan": wo.get("production_plan"),
				"project": wo.get("project"),
				"work_order": wo.get("name"),
				"item_to_manufacture": wo.get("production_item"),
				"qty_to_manufacture": wo.get("qty"),
				"per_ordered":material_request_order,
				"per_transferred":stock_entry_trans,
			}
		)

		for total in doc.required_items:
			total_sum = total.required_qty
			item_code = total.item_code
			warehouse = frappe.get_value(
				"Warehouse", {"name": total.source_warehouse}, "parent_warehouse"
			)



			raw_warehouse = frappe.get_value("Warehouse",{"name":"Raw material station  - NAVYA"},"parent_warehouse")
			# if warehouse:
			# 	stock_availability = get_stock_availability_custom(item_code, warehouse)
			# raw_material_station = get_stock_availability_custom(item_code,raw_warehouse)
			# raw_material_station_data = raw_material_station[0]
			# available_stock = stock_availability[0]


			if warehouse:
				stock_availability = get_stock_availability_custom(item_code, warehouse)
				if isinstance(stock_availability, tuple):  # Check if the result is a tuple
					available_stock = stock_availability[0]  
				else:
					available_stock = stock_availability  # If it's an int, use it directly

			raw_material_station = get_stock_availability_custom(item_code, raw_warehouse)
			if isinstance(raw_material_station, tuple):  # Check if the result is a tuple
				raw_material_station_data = raw_material_station[0]
			else:
				raw_material_station_data = raw_material_station





			shortage = round(available_stock - total_sum, 3)
			if shortage<0:
				shortage = shortage
			else:
				shortage = ""
			data.append(
				{
					"indent": 1.0,
					"raw_material_item": item_code,
					"rm_item_qty": total_sum,
					"available_stock_in_group_wh":available_stock,
					"shortage":shortage,
					"raw_material_station_stock":raw_material_station_data
				}
			)
	print("data-------------------------------------_>",data)
	return data



def get_columns(filters):
	columns = [
		{
			"label": "Production Plan",
			"fieldname": "production_plan",
			"fieldtype": "Link",
			"options": "Production Plan",
			"width": 200
		},
		{
			"label": "Project",
			"fieldname": "project",
			"fieldtype": "Link",
			"options": "Project",
			"width": 200
		},
		{
			"label": "Work Order",
			"fieldname": "work_order",
			"fieldtype": "Link",
			"options": "Work Order",
			"width": 200
		},
		{
			"label": "Item to Manufacture",
			"fieldname": "item_to_manufacture",
			"fieldtype": "Link",
			"options": "Item",
			"width": 200
		},
		{
			"label": "Qty to Manufacture",
			"fieldname": "qty_to_manufacture",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"label": "% Ordered",
			"fieldname": "per_ordered",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"label": "% Transferred",
			"fieldname": "per_transferred",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"label": "Raw Material Item",
			"fieldname": "raw_material_item",
			"fieldtype": "Link",
			"options": "Item",
			"width": 200
		},
		{
			"label": "RM Item Qty",
			"fieldname": "rm_item_qty",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"label": "Available Stock in Group WH",
			"fieldname": "available_stock_in_group_wh",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"label": "Shortage",
			"fieldname": "shortage",
			"fieldtype": "Data",
			"width": 200
		},
		{
			"label": "Raw Material Station Stock",
			"fieldname": "raw_material_station_stock",
			"fieldtype": "Data",
			"width": 200
		},
		
		
	]
	return columns