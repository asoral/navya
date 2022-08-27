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
	items=[]
	if filters.item:
		data.append(filters.item)


	if len(items)==0:
		ite=frappe.db.sql("""select item_code from `tabItem` where docstatus=0 """,as_dict=1)
		for  t in  ite:
			if t['item_code']!="0587SS18DBPP02.1-TUR-M-CHA\\":
				items.append(str(t['item_code']))

	#items_lists=list(set(items))
	#items_list=[m for m in items_lists if m is not None]
	if len(items)!=0:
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
						else:
							d['bom']="No"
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
					"label": _("Item Type"),
					"fieldtype": "data",
					"fieldname": "item_type",
					"width":120,
				},

				]


