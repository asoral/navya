// Copyright (c) 2023, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */
frappe.query_reports["Report Project Wise BOM"] = {
	"filters": [
		{
			fieldname: "project",
			label: __("Project"),
			fieldtype: "Link",
			options: "Project",
			reqd: 1
		},

	]
};

