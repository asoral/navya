# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt


from __future__ import unicode_literals
import frappe
from frappe import _
from frappe.utils import time_diff_in_hours, flt
from frappe.utils import (flt, getdate, get_first_day, add_months, add_days, formatdate, cstr, cint)
from frappe.utils import today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	frappe.logger().debug(f"filtersssssss: {filters}")
	columns = get_columns()
	today_date=today()
	if filters.filter_based_range=="Date Default":
		filters.from_date=today_date
		filters.to_date=today_date
	data = get_data(filters)
	return columns, data

def get_columns():
	return [
		{
			"label": _("Employee ID"),
			"fieldtype": "Link",
			"fieldname": "employee",
			"options": "Employee",
			"width": 300
		},
                {
                        "label": _("Working Hours"),
                        "fieldtype": "Float",
                        "fieldname": "total_hours",
                        "width": 150
                },
                {
                    "label": _("Extra Time"),
                    "fieldtype": "Data",
                    "fieldname": "extra_time",
                    "width": 150

                },
                {
                        "label": _("Project"),
                        "fieldtype": "Link",
                        "options":"Project",
                        "fieldname":"project",
                        "width": 150
                },

		{
                        "label": _("Sales Order"),
                        "fieldtype": "Link",
                        "options":"Sales Order",
                        "fieldname":"sales_order",
                        "width": 150
                },


                {
                        "label": _("Task"),
                        "fieldtype":"Link",
                        "options":"Task",
                        "fieldname": "task",
                        "width": 150
                },
                {
                        "label": _("Subject"),
                        "fieldtype": "Data",
                        "fieldname": "task_name",
                        "width": 150
                },

		{
			"label": _("Timesheet"),
			"fieldtype": "Link",
			"fieldname": "timesheet",
			"options": "Timesheet",
			"width": 150
		},

		{
                        "label": _("Item"),
                        "fieldtype": "Link",
                        "fieldname": "item",
                        "options": "Item",
                        "width": 150
                },

		
		{
			"label": _("Pattern"),
			"fieldtype": "Link",
			"options":"Pattern",
			"fieldname": "pattern",
			"width": 150
		},
		{
			"label": _("Drawing"),
			"fieldtype": "Link",
			"options":"Drawing",
			"fieldname": "drawing",
			"width": 150
		},
		{
			"label": _("Job Card"),
			"fieldtype": "Link",
			"options":"Job Card",
			"fieldname":"job_card",
			"width": 150
		},
		{
                        "label": _("Events"),
                        "fieldtype": "Link",
			"options":"Events",
                        "fieldname":"event_name",
                        "width": 150
                },
                {
                        "label": _("Sample"),
                        "fieldtype": "Link",
                        "options":"Sample",
                        "fieldname":"sample",
                        "width": 150
                },


                {
                         "label": _("From DateTime"),
                        "fieldtype": "data",
                        "fieldname": "from_time",
                        "width": 200
                },
                {
                        "label": _("To DateTime"),
                        "fieldtype": "data",
                        "fieldname": "to_time",
                        "width": 200
                },
                {
                        "label": _("Employee Name"),
                        "fieldtype": "data",
                        "fieldname": "employee_name",
                        "hidden": 1,
                        "width": 200
                },
		{
                        "label": _("Developer Forum"),
                        "fieldtype": "Link",
                        "options":"Developer Forum",
                        "fieldname":"developer_forum",
                        "width": 150
                }





	]

def get_data(filters):
	if not filters.filter_based_range:
		frappe.msgprint(_("Please select any filter"))
	data = []
	if(filters.from_date > filters.to_date):
		frappe.msgprint(_("From Date can not be greater than To Date"))
		return data

	timesheets = get_timesheets(filters)

	filters.from_date = frappe.utils.get_datetime(filters.from_date)
	filters.to_date = frappe.utils.add_to_date(frappe.utils.get_datetime(filters.to_date), days=1, seconds=-1)
	frappe.logger().debug(f"time===from: {filters.from_date}")
	frappe.logger().debug(f"time===to: {filters.to_time}")

	timesheet_details = get_timesheet_details(filters, timesheets.keys())
	frappe.logger().debug(f"timesheet_details==========: {timesheet_details}")

	for ts, ts_details in timesheet_details.items():
		#print(ts)
		#print(timesheet_details)
		total_hours = 0
		total_billing_hours = 0
		total_amount = 0

		for row in ts_details:
			frappe.logger().debug(f"time row333===from: {row.from_date}")
			frappe.logger().debug(f"time rwo===to: {row.to_time}")
			from_time, to_time = filters.from_date, filters.to_date

			if row.to_time < from_time or row.from_time > to_time:
				continue

			if row.from_time > from_time:
				from_time = row.from_time

			if row.to_time < to_time:
				to_time = row.to_time

			activity_duration, billing_duration = get_billable_and_total_duration(row, from_time, to_time)

			total_hours += activity_duration
			total_billing_hours += billing_duration
			total_amount += billing_duration * flt(row.billing_rate)

		if total_hours:
			frappe.logger().debug(f"hello {ts}")
			data.append({
					"employee": timesheets.get(ts).employee,
					"employee_name": timesheets.get(ts).employee_name,
					"timesheet": ts,
					#"total_billable_hours": total_billing_hours,
					"total_hours":total_hours,
					#"amount": total_amount,
					"job_card":timesheets.get(ts).job_card,
					"task":timesheets.get(ts).task,
					"task_name":timesheets.get(ts).task_name,
					"drawing":timesheets.get(ts).drawing,
					"pattern":timesheets.get(ts).pattern,
					"event_name":timesheets.get(ts).event_name,
					"from_time":timesheet_details.get(ts)[0]['from_time'],
					"to_time":timesheet_details.get(ts)[0]['to_time'],
					"project":timesheet_details.get(ts)[0]['project'],
					"sales_order":timesheets.get(ts).sales_order,
					"item":timesheets.get(ts).item,
                                        "extra_time":timesheets.get(ts).extra_time,
					"developer_forum":timesheets.get(ts).developer_forum
			})





	return data

def get_timesheets(filters):
	record_filters = [
			["start_date", "<=", filters.to_date],
			["end_date", ">=", filters.from_date],
			["docstatus", "=", 1]
		]

	if "employee" in filters:
		record_filters.append(["employee", "=", filters.employee])

	if "doctype" in filters and "project" not  in filters:
		if filters.doctype=="Job Card":
			#frappe.throw("sdsd")
			#frappe.logger().debug(f"doctyeeee: {filters.doctype}")
			record_filters.append(["job_card", "is","set"])

		elif filters.doctype=="Sales Order":
			record_filters.append(["sales_order", "is",'set'])

		elif filters.doctype=="Item":
			record_filters.append(["item", "is",'set'])
			#timesheets = frappe.get_all("Timesheet", filters=record_filters, fields=["employee", "employee_name", "name","job_card"])
		elif filters.doctype=="Drawing":
			#frappe.logger().debug(f"doctyeeee: {filters.doctype}")
			record_filters.append(["drawing", "is",'set'])
			#timesheets = frappe.get_all("Timesheet", filters=record_filters, fields=["employee", "employee_name", "name","drawing"])
		elif filters.doctype=="Task":
			#frappe.logger().debug(f"doctyeeee: {filters.doctype}")
			record_filters.append(["task", "is",'set'])
			#timesheets = frappe.get_all("Timesheet", filters=record_filters, fields=["employee", "employee_name", "name","task"])

		elif filters.doctype=="Pattern":
			#frappe.logger().debug(f"doctyeeee: {filters.doctype}")
			record_filters.append(["pattern", "is",'set'])
			#timesheets = frappe.get_all("Timesheet", filters=record_filters, fields=["employee", "employee_name", "name","pattern"])
		elif filters.doctype=="Events":
			record_filters.append(["event_name", "is",'set'])
			#timesheets = frappe.get_all("Timesheet", filters=record_filters, fields=["employee", "employee_name", "name","event_name"])
		elif filters.doctype=="Sample":
			record_filters.append(["sample", "is",'set'])
			#timesheets = frappe.get_all("Timesheet", filters=record_filters, fields=["employee", "employee_name", "name","sample"])

	timesheets = frappe.get_all("Timesheet", filters=record_filters, fields=["employee","item", "employee_name", "name","task","task_name",'event_name','job_card','drawing','pattern','sample','sales_order','extra_time','developer_forum'])
	frappe.logger().debug(f"hello 1 {timesheets}")
	timesheet_map = frappe._dict()
	for d in timesheets:
		timesheet_map.setdefault(d.name, d)

	frappe.logger().debug(f"hello 2 {timesheet_map}")

	return timesheet_map

def get_timesheet_details(filters, timesheet_list):
	timesheet_details_filter = {
		"parent": ["in", timesheet_list]
	}


	if "project" in filters:
		timesheet_details_filter["project"] = filters.project

	if "doctype" in filters:
		if "project" not  in filters and filters.doctype=="Project":
			timesheet_details_filter["project"] = ["is","set"]


	timesheet_details = frappe.get_all(
		"Timesheet Detail",
		filters = timesheet_details_filter,
		fields=["from_time", "to_time", "hours", "is_billable", "billing_hours", "billing_rate", "parent","project"]

	)

	timesheet_details_map = frappe._dict()
	for d in timesheet_details:
		timesheet_details_map.setdefault(d.parent, []).append(d)

	return timesheet_details_map

def get_billable_and_total_duration(activity, start_time, end_time):
	precision = frappe.get_precision("Timesheet Detail", "hours")
	activity_duration = time_diff_in_hours(end_time, start_time)
	billing_duration = 0.0
	if activity.is_billable:
		billing_duration = activity.billing_hours
		if activity_duration != activity.billing_hours:
			billing_duration = activity_duration * activity.billing_hours / activity.hours

	return flt(activity_duration, precision), flt(billing_duration, precision)

