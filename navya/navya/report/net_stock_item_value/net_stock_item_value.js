// Copyright (c) 2023, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Net Stock Item Value"] = {
	"filters": [
		{
			"fieldname":"item",
			"label": __("Item"),
			"fieldtype": "Link",
			"options": "Item"
		},
		{
			"fieldname":"item_group",
			"label": __("Item Group"),
			"fieldtype": "Link",
			"options": "Item Group",
		},
		{
			"fieldname":"uom",
			"label": __("Stock UOM"),
			"fieldtype": "Link",
			"options": "UOM",
		},

	]
};
