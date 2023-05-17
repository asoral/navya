// Copyright (c) 2023, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Worker Details List"] = {
	"filters": [{
		fieldname: "employee",
		label: __("Employee"),
		fieldtype: "Link",
		hidden:1,
		options: "Employee"
	}

	]
};
