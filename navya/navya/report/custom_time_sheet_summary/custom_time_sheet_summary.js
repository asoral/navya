// Copyright (c) 2016, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Custom time sheet summary"] = {
	"filters": [
		{
			fieldname: "employee",
			label: __("Employee"),
			fieldtype: "Link",
			options: "Employee"
		},
		{
			"fieldname":"filter_based_range",
			"label": __("Filter Based"),
			"fieldtype": "Select",
			"options": [" ","Date Default", "Date Range"],
			//"default": ["Date Default"],
			"reqd": 1,
			on_change: function() {
				let filter_based_on = frappe.query_report.get_filter_value('filter_based_range');
				frappe.query_report.toggle_filter_display('from_date', filter_based_on === 'Date Default');
				frappe.query_report.toggle_filter_display('to_date', filter_based_on === 'Date Default');
				frappe.query_report.toggle_filter_display('range_fixed', filter_based_on === 'Date Range');
				//frappe.query_report.toggle_filter_display('period_end_date', filter_based_on === 'Fiscal Year');

				frappe.query_report.refresh();
			}
		},
		{
                        fieldname: "project",
                        label: __("Project"),
                        fieldtype: "Link",
                        options: "Project"
                },

		{
			fieldname:"from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default:frappe.datetime.add_months(frappe.datetime.month_start(), -1),
			reqd: 1,
			"hidden":1
		},
		{
			fieldname:"to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default:frappe.datetime.add_days(frappe.datetime.month_start(), -1),
			reqd: 1,
			"hidden": 1
		},
		{
                        fieldname: "doctype",
                        label: __("Source DocType"),
                        fieldtype: "Select",
                        options: "\nJob Card\nPattern\nDrawing\nProject\nTask\nSample\nEvents\nSales Order\nItem\nDeveloper Forum",
			"default": " "
			//"on_change":frappe.query_report.refresh()
                },
		{
                        fieldname: "range_fixed",
                        label: __("Select Range"),
                        fieldtype: "Select",
                        options: "Today\nYesterday\nThis week\nLast week\nCurrent Month\nLast Month\nYear",
                        "default":"Today",
			"hidden": 1
			//"on_change":frappe.query_report.refresh()
                },


	],

	"on_change": function(query_report){
			//code that you want to execute on change
			frappe.query_report.refresh();
	}
}

