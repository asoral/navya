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
	# if filters.from_date > filters.to_date:
	# 	frappe.msgprint(_("From Date can not be greater than To Date"))
	# 	return data


	# record_filters = [
	# 	["start_date", "<=", filters.to_date],
	# 	["start_date", ">=", filters.from_date],
	# 	["docstatus", "=", 1],

	# ]
	# record_filters = [

	# ]

	# if "employee" in filters:
	# 	record_filters.append(["employee", "=", filters.employee])


	# if "item" in filters:
	# 	record_filters.append(["item", "=", filters.item])

	# from datetime import date, timedelta
	# frm=filters.from_date.split("-")
	# to=filters.to_date.split("-")
	# d1 = date(int(frm[0]),int(frm[1]),int(frm[2]))
	# d2 = date(int(to[0]),int(to[1]),int(to[2]))
	# delta = d2 - d1
	# dates=[]
	# for i in range(delta.days + 1):
	# 	dates.append(str(d1 + timedelta(days=i)))

	# dd=list(set(dates))
	items_ts=frappe.db.sql("""select item,employee from `tabTimesheet` where item is not null and  employee is not null and start_date between "{}" and "{}"  """.format(filters.from_date,filters.to_date),as_dict=1)
	items_list=[]
	emp_list=[]
	for d in  items_ts:
		items_list.append(d['item'])
		emp_list.append(d['employee'])
	items=list(set(items_list))
	emps=list(set(emp_list))
	print(items)
	print(emps)

	if not filters.item and not filters.employee and not filters.item_type:
		print(68)
		for item_2 in items:
			for e_1 in emps:
				tsd=frappe.db.sql("""select item,employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" and employee="{}" and docstatus=1 and item is not null and employee is not null and start_date between "{}" and "{}" """.format(item_2,e_1,filters.from_date,filters.to_date),as_dict=1)
				if len(tsd)!=0:
					if tsd[0]['employee']!=None and tsd[0]['item']!=None:
						d={}
						d['employee']=tsd[0]['employee']
						d['employee_name']=tsd[0]['employee_name']
						d['hours']=tsd[0]['hrs']
						d['item']=tsd[0]['item']
						if len(d)!=0:
							print(d,22)
							data.append(d)

	
	
	elif filters.item and filters.employee and filters.item_type:
		print(82)
		tsd=frappe.db.sql("""select item,employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" and employee="{}" and docstatus=1 and item is not null and  employee is not null and start_date between "{}" and "{}" """.format(filters.item,filters.employee,filters.from_date,filters.to_date),as_dict=1)
		if len(tsd)!=0:
			if tsd[0]['employee']!=None and tsd[0]['item']!=None:
				d={}
				d['employee']=tsd[0]['employee']
				d['employee_name']=tsd[0]['employee_name']
				d['hours']=tsd[0]['hrs']
				d['item']=tsd[0]['item']
				if filters.item_type=="template":
					types=frappe.db.sql("""select name from `tabItem` where has_variants=1 and item_code="{}" """.format(filters.item),as_dict=1)
					if len(types)!=0:
						data.append(d)
				if filters.item_type=="variant":
					types=frappe.db.sql("""select name from `tabItem` where variant_of is not null and item_code="{}" """.format(filters.item),as_dict=1)
					if len(types)!=0:
						data.append(d)

				if filters.item_type=="Enabled":
					types=frappe.db.sql("""select name from `tabItem` where has_variants=0 and variant_of is not null and item_code="{}" """.format(filters.item),as_dict=1)
					if len(types)!=0:
						data.append(d)

	elif filters.item and filters.employee and not filters.item_type:
		print(104)
		tsd=frappe.db.sql("""select item,employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" and employee="{}" and docstatus=1 and item is not null and  employee is not null and  start_date between "{}" and "{}" """.format(filters.item,filters.employee,filters.from_date,filters.to_date),as_dict=1)
		if len(tsd)!=0:
			if tsd[0]['employee']!=None and tsd[0]['item']!=None:
				d={}
				d['employee']=tsd[0]['employee']
				d['employee_name']=tsd[0]['employee_name']
				d['hours']=tsd[0]['hrs']
				d['item']=tsd[0]['item']
				if len(d)!=0:
					data.append(d)
	elif not filters.item and filters.employee and not filters.item_type:
		print(115)
		for item_1 in items:
			tsd=frappe.db.sql("""select item,employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" and employee="{}" and docstatus=1 and item is not null and  employee is not null and start_date between "{}" and "{}" """.format(item_1,filters.employee,filters.from_date,filters.to_date),as_dict=1)
			if len(tsd)!=0:
				if  tsd[0]['employee']!=None and tsd[0]['item']!=None:
					d={}
					d['employee']=tsd[0]['employee']
					d['employee_name']=tsd[0]['employee_name']
					d['hours']=tsd[0]['hrs']
					d['item']=tsd[0]['item']
					if len(d)!=0:
						data.append(d)


	elif filters.item and not filters.employee and not filters.item_type:
		print(128)
		for e in emps:
			tsd=frappe.db.sql("""select item,employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" and employee="{}" and docstatus=1 and item is not null and  employee is not null and start_date between "{}" and "{}" """.format(filters.item,filters.from_date,filters.to_date),as_dict=1)
			if len(tsd)!=0:
				if tsd[0]['employee']!=None and tsd[0]['item']!=None:
					d={}
					d['employee']=tsd[0]['employee']
					d['employee_name']=tsd[0]['employee_name']
					d['hours']=tsd[0]['hrs']
					d['item']=tsd[0]['item']
					if len(d)!=0:
						data.append(d)

	

	elif not filters.item and not filters.employee and filters.item_type:
		print(140)
		for item_2 in items:
			for e_1 in emps:
				tsd=frappe.db.sql("""select item,employee,employee_name,sum(total_hours) as hrs from `tabTimesheet` where item="{}" and employee="{}" and docstatus=1 and item is not null and  employee is not null and start_date between "{}" and "{}" """.format(item_2,e_1,filters.from_date,filters.to_date),as_dict=1)
				if len(tsd)!=0:
					if tsd[0]['employee']!=None and tsd[0]['item']!=None:
						d={}
						d['employee']=tsd[0]['employee']
						d['employee_name']=tsd[0]['employee_name']
						d['hours']=tsd[0]['hrs']
						d['item']=tsd[0]['item']
						if filters.item_type=="template":
							types=frappe.db.sql("""select name from `tabItem` where has_variants=1 and item_code="{}" """.format(item_2,e_1),as_dict=1)
							if len(types)!=0:
								data.append(d)
						if filters.item_type=="variant":
							types=frappe.db.sql("""select name from `tabItem` where variant_of is not null and item_code="{}" """.format(item_2,e_1),as_dict=1)
							if len(types)!=0:
								data.append(d)

						if filters.item_type=="Enabled":
							types=frappe.db.sql("""select name from `tabItem` where has_variants=0 and variant_of is not null and item_code="{}" """.format(item_2,e_1),as_dict=1)
							if len(types)!=0:
								data.append(d)



			

				



				
	frappe.logger().debug(f"reportsss........")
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




