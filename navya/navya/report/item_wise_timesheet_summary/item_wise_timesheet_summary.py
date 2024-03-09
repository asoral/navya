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






def get_conditions(filters):
	conditions = ""
	
	if filters.get("employee"):
		conditions += "  and employee = %(employee)s"
	
	if filters.get("item"):
		conditions += "  and item = %(item)s"
	
	
	if filters.get("from_date"):
		conditions += "  and start_date>=%(from_date)s"
	if filters.get("to_date"):
		conditions += "  and start_date<=%(to_date)s"

	return conditions



def get_data(filters):
	data = []
	
	conditions = get_conditions(filters)
	records=frappe.db.sql(
		"""select item, name,employee,start_date,employee_name,
		total_hours
		from `tabTimesheet`
		where docstatus=1 %s order by start_date  """
		% conditions,
		filters,
		as_dict=1,
	)

	items_list=[]
	for i in records:
		d={}
		if  not filters.get("item_type"):
			d['item']=i.item
			d['hours']=i.total_hours
			d['employee']=i.employee
			d['employee_name']=i.employee_name
			data.append(d)
			
		if  filters.get("item_type") and i.item:
			itemdoc=frappe.get_doc("Item",i.item)
			if itemdoc.has_variants==1 and filters.get("item_type")=="template":
				d['item']=i.item
				d['hours']=i.total_hours
				d['employee']=i.employee
				d['employee_name']=i.employee_name
				data.append(d)
			
			if itemdoc.has_variants==0 and itemdoc.variant_of and filters.get("item_type")=="variant":
				d['item']=i.item
				d['hours']=i.total_hours
				d['employee']=i.employee
				d['employee_name']=i.employee_name
				data.append(d)
			
			if itemdoc.has_variants==0 and not itemdoc.variant_of and filters.get("item_type")=="Enabled" :
				d['item']=i.item
				d['hours']=i.total_hours
				d['employee']=i.employee
				d['employee_name']=i.employee_name
				data.append(d)







	
	return data
def get_columns():
	return [
		{
			"label": _("Item"),
			"fieldtype": "Link",
			"fieldname": "item",
			"options": "Item",
			"width": 300,
		},
		{
			"label": _("Total Hours"),
			"fieldtype": "Float",
			"fieldname": "hours",
			"width": 150,
		},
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
		
			
	]




