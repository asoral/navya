import frappe
from frappe import _
import collections, functools, operator


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()

	data = get_data(filters)
	return columns, data



def get_data(filters):
	data=[]
	condition=" "
	
	if "item" in filters:
		condition+="  where item_code='{}' ".format(filters.item)
	
	if "item_group" in filters and "item" in filters:
		condition+="  and  item_group='{}' ".format(filters.item_group)
	if "item_group" in filters and not "item" in filters:
		condition+=" where item_group='{}' ".format(filters.item_group)
		
	if "uom" in filters:
		condition+="   and stock_uom='{}'  ".format(filters.uom)
	


	
	
	
	items = frappe.db.sql("""select item_size,item_code,item_name,net_stock_value,item_group from `tabItem`  {}  """.format(condition),as_dict=1)
	for i in items:
		d={}
		d['item']=i['item_code']
		d['item_name']=i['item_name']
		d['total']=i['net_stock_value']
		d['item_group']=i['item_group']
		if i['item_size']:
			d['size']=i['item_size']
			

		price=frappe.db.sql(""" select price_list_rate from `tabItem Price` where item_code='{}'  """.format(str(i["item_code"])),as_dict=1)
		if price:
			d['price']=price[0]['price_list_rate']
		data.append(d)
	
	return data


def get_columns():
	return [
		{
			"label": _("Item Code"),
			"fieldtype": "Link",
			"fieldname": "item",
			"options": "Item",
			"width": 300,
		},
		{
			"label": _("Item Name"),
			"fieldtype": "data",
			"fieldname": "item_name",
			"width": 200,
		},
		{
			"label": _("Item Group"),
			"fieldtype": "Link",
			"fieldname": "item_group",
			"options": "Item Group",
			"width":200,
		},
		{
			"label": _(" Item Price"),
			"fieldtype": "Float",
			"fieldname": "price",
			"width": 150,
		},
		{
			"label": _(" Item Size"),
			"fieldtype": "Data",
			"fieldname": "size",
			"width": 150,
		},

		{
			"label": _(" Net Stock Total"),
			"fieldtype": "Float",
			"fieldname": "total",
			"width": 150,
		},

]
