# Copyright (c) 2022, Indictrans and contributors
# For license information, please see license.txt
import frappe
from frappe import _




def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data = get_data(filters)
	frappe.logger().debug(f"reportsss...... {data}")
	return columns, data







def get_data(filters):
	data = []
	item=[]
	if filters.from_date > filters.to_date:
		frappe.msgprint(_("From Date can not be greater than To Date"))
		return data


	record_filters = [
		["start_date", "<=", filters.to_date],
		["start_date", ">=", filters.from_date],
		["docstatus", "=", 1],

	]

	if "employee" in filters:
		record_filters.append(["employee", "=", filters.employee])


	if "item" in filters:
		record_filters.append(["item", "=", filters.item])

	from datetime import date, timedelta
	frm=filters.from_date.split("-")
	to=filters.to_date.split("-")
	d1 = date(int(frm[0]),int(frm[1]),int(frm[2]))
	d2 = date(int(to[0]),int(to[1]),int(to[2]))
	delta = d2 - d1
	dates=[]
	for i in range(delta.days + 1):
		dates.append(str(d1 + timedelta(days=i)))

	dd=list(set(dates))


	ts=frappe.get_all("Timesheet", filters=record_filters, fields=["name","total_hours","employee","employee_name","item"])
	for i in  ts:item.append(i['item'])
	item=list(set(item))
	if dd:
		for date in  dd:
			if filters.employee:
				tsd=frappe.db.sql("""select employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" and employee="{}"  """.format(iem,filters.employee),as_dict=1)
				if len(tsd)!=0:
					d={}
					d['employee']=tsd[0]['employee']
					d['employee_name']=tsd[0]['employee_name']
					d['hours']=tsd[0]['hrs']
					d['item']=iem
					data.append(d)
			else:

				tsd=frappe.db.sql("""select employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" """.format(iem),as_dict=1)
				if len(tsd)!=0:
					d={}
					d['employee']=tsd[0]['employee']
					d['employee_name']=tsd[0]['employee_name']
					d['hours']=tsd[0]['hrs']
					d['item']=iem
					data.append(d)
	frappe.logger().debug(f"reportsss...... {ts}")
	return data

def get_columns():
	return [
		{
			"label": _("Employee ID"),
			"fieldtype": "Link",
			"fieldname": "employee",
			"options": "Employee",
			"width": 300,
		},
		{
			"label": _("Employee Name"),
			"fieldtype": "data",
			"fieldname": "employee_name",
			#"hidden": 1,
			"width": 200,
		},
		{
			"label": _("Total Hours"),
			"fieldtype": "Float",
			"fieldname": "hours",
			"width": 150,
		},
			{
			"label": _("Item"),
			"fieldtype": "Link",
			"fieldname": "item",
			"options": "Item",
			"width": 300,
		},
	]



