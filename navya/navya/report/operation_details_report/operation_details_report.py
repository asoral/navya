import frappe
from frappe import _
from datetime import datetime



def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data = get_data(filters)
	return columns, data

def get_data(filters):
	data = []
	condition=" "
	condition_op="  "
	if filters.op:
		condition_op +="  where name='{}'  ".format(filters.op)
		condition +=" and operation='{}'  ".format(filters.op)

	print(condition_op,'condition_op')
	print(condition,'condition')
	#jc=frappe.db.sql("""select DISTINCT name,total_time_in_mins,expected_time from `tabJob Card` where  docstatus=0 {} """.format(condition),as_dict=1)
	getop=frappe.db.sql(""" select  DISTINCT name from `tabOperation`  {} """.format(condition_op),as_dict=1)
	for i in getop:
		operation=i['name']
		jc=frappe.db.sql("""select DISTINCT name,total_time_in_mins,expected_time from `tabJob Card` where  docstatus=0 and operation='{}'  """.format(operation),as_dict=1)
		print(operation,'aa')
		d={}
		d['op']=operation
		expected_to_complted=0
		total_time_use=0
		if len(jc)!=0:
			for j in jc:
				expected_to_complted +=j['expected_time']
				total_time_use +=j['total_time_in_mins']

		final_remain=expected_to_complted-total_time_use
		d['ttr']=final_remain
		hours=final_remain//60
		d['hr']=hours
		days=hours//9
		d['dl']=days
		data.append(d)
	return data










def get_columns():
	return [
		{
			"label":"Operation",
			"fieldtype": "Data",
			"fieldname": "op",
			"width":200,
		},

		{
			"label":"Minute Left",
			"fieldtype": "Float",
			"fieldname": "ttr",
			"width":200,
		},
		{
			"label":"Hours Left",
			"fieldtype": "Data",
			"fieldname": "hr",
			"width":200
		},
		{
			"label":"Days Left",
			"fieldtype": "Data",
			"fieldname": "dl",
			"width":200
		}

		]
