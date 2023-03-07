// Copyright (c) 2023, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Repot Stock Manufactured Item"] = {
	"filters": [
		{
			"fieldname":"work_order",
			"label": __("Work Order"),
			"fieldtype": "Link",
			"options": "Work Order",
			"hidden":1,
		},
		{
			"fieldname":"bom",
			"label": __("BOM"),
			"fieldtype": "Link",
			"options": "BOM"
		},
		{
			"fieldname":"item_group",
			"label": __("Item Group"),
			"fieldtype": "Link",
			"options":"Item Group"
		},
		{
			"fieldname": "type",
			"label": __("Stock Type Entry"),
			"fieldtype": "Select",
			"options": ["", "Material Transfer for Manufacture","Manufacture"],
			"hidden":1
		},

		{
			"fieldname":"item",
			"label": __("Item"),
			"fieldtype": "Link",
			"options": "Item",
			//"reqd": 1
			"hidden":1
		},
		{
			"fieldname":"warehouse",
			"label": __("Warehouse"),
			"fieldtype": "Link",
			"options": "Warehouse",
			"hidden":1
		},


	]
};
