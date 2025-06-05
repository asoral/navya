// Copyright (c) 2024, Indictrans and contributors
// For license information, please see license.txt

frappe.query_reports["Production Plan Consolidated Summary"] = {
	"filters": [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			width: "80",
			reqd: 1,
			default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			width: "80",
			reqd: 1,
			default: frappe.datetime.get_today(),
		},
		{
			fieldname: "project",
			label: __("Project"),
			fieldtype: "Link",
			width: "80",
			options: "Project",
		},
		{
			fieldname: "sales_order",
			label: __("With Sales Order"),
			fieldtype: "Select",
			width: "80",
			options: ["","With Sales Order","Without Sales Order"],
		},
		{
			fieldname: "status",
			label: __("Status"),
			fieldtype: "MultiSelectList",
			options: [
				{ value: "Draft", label: __("Draft") },
				{ value: "Submitted", label: __("Submitted") },
				{ value: "Not Started", label: __("Not Started") },
				{ value: "In Process", label: __("In Process") },
				{ value: "Completed", label: __("Completed") },
				{ value: "Closed", label: __("Closed") },
				{ value: "Cancelled", label: __("Cancelled") },
				{ value: "Material Requested", label: __("Material Requested") }
			],
			default: []
		},
		// {
        //     fieldname: "started",
        //     label: __("Started"),
        //     fieldtype: "Check",
        //     default: 0
        // }
		
	]
};
