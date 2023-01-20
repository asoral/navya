// Copyright (c) 2022, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["PO Item Description Report"] = {
	"filters": [
		{
			"fieldname":"supplier",
			"label": __("Supplier"),
			"fieldtype": "Link",
			"options": "Supplier",
			"reqd": 1
		},

	]
};
