# Copyright (c) 2022, Indictrans and contributors
# For license information, please see license.txt
import frappe
from frappe import _
from frappe.utils import flt, time_diff_in_hours


def execute(filters=None):
	columns, data = [], []
	data = get_data(filters)
	columns = get_columns(filters)
	return columns, data



def get_data(filters):
	data=[]
	record_filters=[]
	if "item" in filters:
		record_filters.append(["item_code", "=", filters.item])
		record_filters.append(["docstatus", "!=", 2])

	if record_filters:
		patt = frappe.get_all(
			"Pattern", filters=record_filters, fields=["item_code","name","sheet_no","workflow_state","item_type"])

		d={}
		if len(patt)!=0:
			for  l in   patt:
				if l['sheet_no']==1:
					d['sheet_1']=l['name']

				if l['sheet_no']==2:
					d['sheet_2']=l['name']
				if l['sheet_no']==3:
					d['sheet_3']=l['name']
				if l['sheet_no']==4:
					d['sheet_4']=l['name']

				d['item_type']=l['item_type']
		else:
			d['sheet_1'],d['sheet_2'],d['sheet_3'],d['sheet_4']=" "

		d['item']=filters.item
		bm=frappe.db.sql("""select name from `tabBOM` where item="{}" and docstatus!=2 """.format(filters.item),as_dict=1)
		if bm:
			d['bom']="Yes"
			d['bom_name']=bm[0]['name']
		else:
			d['bom']="No"

		data.append(d)
		#return data


	if len(record_filters)==0:
		items=[]
		ite=frappe.db.sql("""select item_code from `tabItem` where docstatus=0 """,as_dict=1)
		for  t in  ite:
			if t['item_code']!="0587SS18DBPP02.1-TUR-M-CHA\\":
				items.append(str(t['item_code']))

		for i in items:
			d={}
			frappe.logger("my").debug(f"pppppppppwwwpppppphpours {i}")
			patrn=frappe.db.sql("""select item_code,sheet_no,name from `tabPattern` where item_code='{}' and docstatus!=2  """.format(i),as_dict=1)
			if len(patrn)!=0:
				d={}
				for pt in patrn:
					if len(d)==0:
						type=frappe.db.sql("""select name from `tabItem` where variant_of is not null and item_code="{}" """.format(pt['item_code']),as_dict=1)
						if len(type)!=0:
							d['item_type']="Variant"
						else:
							d['item_type']="Template"

						b=frappe.db.sql("""select name from `tabBOM` where item="{}" and docstatus!=2 limit  1 """.format(pt['item_code']),as_dict=1)
						if len(b)!=0:
							d['bom']="Yes"
							d['bom_name']=b[0]['name']
						else:
							d['bom']="No"
							#d['bom_name']=b[0]['name']
					if  pt['sheet_no']==1:
						d['item']=pt['item_code']
						d['sheet_1']=pt['name']
					if  pt['sheet_no']==2:
						d['item']=pt['item_code']
						d['sheet_2']=pt['name']
					if  pt['sheet_no']==3:
						d['item']=pt['item_code']
						d['sheet_3']=pt['name']
					if  pt['sheet_no']==4:
						d['item']=pt['item_code']
						d['sheet_4']=pt['name']
			else:
				d['item']=i
			if len(d)!=0:
				data.append(d)

	return data



def get_columns(filters):
	return [
				{
					"label": _("Item"),
					"fieldname": "item",
					"fieldtype": "Link",
					"options": "Item",
					"width":200,
				},
				{
					"label": _("Sheet 1"),
					"fieldname": "sheet_1",
					"fieldtype": "Link",
					"options":"Pattern",
					"width":180,
				},
				{
					"label": _("Sheet 2"),
					"fieldname": "sheet_2",
					"fieldtype": "Link",
					"options":"Pattern",
					"width":200,
				},
				{
					"label": _("Sheet 3"),
					"fieldname": "sheet_3",
					"fieldtype": "Link",
					"options":"Pattern",
					"width":180,
				},
				{
					"label": _("Sheet 4"),
					"fieldname": "sheet_4",
					"fieldtype": "Link",
					"options":"Pattern",
					"width":180,
				},

				{
					"label": _("BOM"),
					"fieldtype": "data",
					"fieldname": "bom",
					"width":120,
				},
				{
					"label": _("BOM"),
					"fieldtype": "Link",
					"fieldname": "bom_name",
					"options": "BOM",
					"width": 200,
				},
				{
					"label": _("Item Type"),
					"fieldtype": "Data",
					"fieldname": "item_type",
					"width":120,
				},
				{
					"label": _("Status"),
					"fieldtype": "Data",
					"fieldname": "status",
					"width":150,
				},

				]


