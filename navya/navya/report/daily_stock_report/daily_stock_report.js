// Copyright (c) 2023, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["DAILY STOCK REPORT"] = {
	"filters": [
		{
			fieldname: "warehouse",
			label:"Warehouse",
			fieldtype: "Link",
			options: "Warehouse",
			default:"SStore - NAVYA"
		}

	]
};
