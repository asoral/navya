// Copyright (c) 2022, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */


frappe.query_reports["Missing timesheet Report"] = {
	"filters": [
		{
			label: __('Employee'),
			fieldtype: 'Link',
			fieldname: 'employee',
			options: 'Employee'

		},
		{
			label: __('From Date'),
			fieldtype: 'Date',
			fieldname: 'from_date',
			reqd: 1,
			default:frappe.datetime.add_months(frappe.datetime.month_start(), -1),
			hidden:1,
		},
		{
			label: __('To Date'),
			fieldtype: 'Date',
			fieldname: 'to_date',
			reqd: 1,
			hidden:1,
			default:frappe.datetime.add_days(frappe.datetime.month_start(), -1),
		}
	],
	"on_change": function(query_report){
                        //code that you want to execute on change
                        frappe.query_report.refresh();
        }

};

