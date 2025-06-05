// Copyright (c) 2025, Indictrans and contributors
// For license information, please see license.txt

frappe.query_reports["Production and Work Order Report"] = {
	"filters": [
		{
            "fieldname": "company",
            "label": __("Company"),
            "fieldtype": "Link",
            "options": "Company",
        },
        // {
		// 	fieldname: "from_date",
		// 	label: __("From Date"),
		// 	fieldtype: "Date",
		// 	width: "80",
		// 	reqd: 1,
		// 	default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
		// },
		// {
		// 	fieldname: "to_date",
		// 	label: __("To Date"),
		// 	fieldtype: "Date",
		// 	width: "80",
		// 	reqd: 1,
		// 	default: frappe.datetime.get_today(),
		// },
		{
            "fieldname": "production_plan",
            "label": __("Production Plan"),
            "fieldtype": "Link",
            "options": "Production Plan",
        },
		{
            "fieldname": "item_to_manufacture",
            "label": __("Item to Manufacture"),
            "fieldtype": "Link",
            "options": "Item",
        },
		{
            "fieldname": "project",
            "label": __("Project"),
            "fieldtype": "Link",
            "options": "Project",
        },
	]
};
