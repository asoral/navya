import frappe
from frappe import _
from frappe.utils import today,flt
from frappe import _
from datetime import date
from datetime import date, timedelta
from erpnext.stock.dashboard.item_dashboard import get_data



def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns =get_columns(filters)
	data =get_data_custom(filters)
	return columns,data




def get_columns(filters):
	columns = [
		{"label": _("Item"), "options": "Item", "fieldname": "name", "fieldtype": "Link", "width": 140},
		{
			"label": _("Item Name"),
			"fieldname": "item_name",
			"fieldtype": "Data",
			"width":300,
		},
		{
			"label": _("Initial Stock"),
			"fieldname": "stock_available",
			"fieldtype": "Float",
			"width": 140,
		},

		{
			"label": _("Received/Stock"),
			"fieldname": "tday",
			"fieldtype": "Float",
			"width": 140,
		},
		{
			"label": _("Total/Stock"),
			"fieldname": "tstock",
			"fieldtype": "Float",
			"width": 140,
		},

		{
			"label": _("Today/SO"),
			"fieldname": "so",
			"fieldtype": "Float",
			"hidden":1,
			"width": 140,
		},
		{
			"label": _("Without So(SI)"),
			"fieldname": "wosi",
			"fieldtype": "Float",
			"hidden":1,
			"width": 140,
		},
		{
			"label": _("POS Qty"),
			"fieldname": "pos",
			"fieldtype": "Float",
			"width": 140,
		},

		{
			"label": _("With/So(SI)"),
			"fieldname": "wsi",
			"fieldtype": "Float",
			"hidden":1,
			"width": 140,
		},
		{
			"label": _("With/So(DN)"),
			"fieldname": "wdn",
			"fieldtype": "Float",
			"width": 140,
		},
		{
			"label": _("Without/So(DN)"),
			"fieldname": "wodn",
			"fieldtype": "Float",
			"width": 140,
		},
]
	return columns




def get_data_custom(filters):
	data=[]
	today=date.today()
	last_date=today - timedelta(days = 1)
	warehouse_filter=[]
	if filters.get("warehouse"):
		warehouse_filter.append(filters.get("warehouse"))

	if warehouse_filter:
		warehouse_name=warehouse_filter[0]
		print(warehouse_name,'warehouse_name')
		get_items_sle=frappe.db.sql(""" SELECT DISTINCT item_code from `tabStock Ledger Entry` where warehouse='{}' and is_cancelled=0 and docstatus<2  """.format(warehouse_name),as_dict=1)
		if len(get_items_sle)!=0:
			print(get_items_sle,'get_items_sle')
			for i in get_items_sle:
				item=i.item_code
				d={}
				itemdoc=frappe.get_doc("Item",item)
				print(item,'item')
				data_warehouse=get_data(item_code=item,warehouse=warehouse_name)

				#today transfer stock
				get_stocks_today=frappe.db.sql("""select sum(qty) as qty from `tabStock Entry Detail` where docstatus<2 and item_code='{}' and t_warehouse='{}' and parent in ( select name from `tabStock Entry` where posting_date='{}' and docstatus<2 and stock_entry_type in ('Manufacture','Material Transfer for Manufacture','Material Receipt') ) """.format(item,warehouse_name,today),as_dict=1)
				if len(get_stocks_today)!=0:
					if get_stocks_today[0]['qty']!=None:
						d['tday']=get_stocks_today[0]['qty']
					else:
						d['tday']=0

				if len(data_warehouse)!=0:
					if data_warehouse[0]['actual_qty']!=None and data_warehouse[0]['actual_qty']>0:
						if len(get_stocks_today)!=0:
							if get_stocks_today[0]['qty']!=None:
								d['stock_available']=data_warehouse[0]['actual_qty']-get_stocks_today[0]['qty']
							else:
								d['stock_available']=data_warehouse[0]['actual_qty']

						else:
							d['stock_available']=data_warehouse[0]['actual_qty']
					else:
						d['stock_available']=0




				else:
					d['stock_available']=0


				d['name']=item
				d['item_name']=itemdoc.item_name
				if len(data_warehouse)!=0:
					d['tstock']=data_warehouse[0]['actual_qty']
				else:
					d['tstock']=0


				get_so=frappe.db.sql("""select sum(qty) as qty from `tabSales Order Item` where docstatus<2 and item_code='{}' and warehouse='{}' and parent in ( select name from `tabSales Order` where transaction_date='{}' and docstatus<2 ) """.format(item,warehouse_name,today),as_dict=1)
				if len(get_so)!=0:
					if get_so[0]['qty']!=None:
						d['so']=get_so[0]['qty']
					else:
						d['so']=0
				else:
					d['so']=0


				get_wosi=frappe.db.sql("""select sum(qty) as qty from `tabSales Invoice Item` where sales_order is null and docstatus<2 and item_code='{}' and warehouse='{}' and parent in ( select name from `tabSales Invoice` where posting_date='{}' and docstatus<2 ) """.format(item,warehouse_name,today),as_dict=1)
				if len(get_wosi)!=0:
					if get_wosi[0]['qty']!=None:
						d['wosi']=get_wosi[0]['qty']
					else:
						d['wosi']=0

				else:
					d['wosi']=0


				get_wsi=frappe.db.sql("""select sum(qty) as qty from `tabSales Invoice Item` where sales_order is not null and docstatus<2 and item_code='{}' and warehouse='{}' and parent in ( select name from `tabSales Invoice` where posting_date='{}' and docstatus<2 ) """.format(item,warehouse_name,today),as_dict=1)
				if len(get_wsi)!=0:
					if get_wsi[0]['qty']!=None:
						d['wsi']=get_wsi[0]['qty']
					else:
						d['wsi']=0

				else:
					d['wsi']=0


				get_wodn=frappe.db.sql("""select sum(qty) as qty from `tabDelivery Note Item` where against_sales_order is null and docstatus<2 and item_code='{}' and warehouse='{}' and parent in ( select name from `tabDelivery Note` where posting_date='{}' and docstatus<2 ) """.format(item,warehouse_name,today),as_dict=1)
				if len(get_wodn)!=0:
					if get_wodn[0]['qty']!=None:
						d['wodn']=get_wodn[0]['qty']
					else:
						d['wodn']=0

				else:
					d['wodn']=0


				get_wdn=frappe.db.sql("""select sum(qty) as qty from `tabDelivery Note Item` where against_sales_order is not null and docstatus<2 and item_code='{}' and warehouse='{}' and parent in ( select name from `tabDelivery Note` where posting_date='{}' and docstatus<2 ) """.format(item,warehouse_name,today),as_dict=1)
				if len(get_wodn)!=0:
					if get_wodn[0]['qty']!=None:
						d['wdn']=get_wdn[0]['qty']
					else:
						d['wdn']=0

				else:
					d['wdn']=0
				

				pos=frappe.db.sql("""select sum(qty) as qty from `tabPOS Invoice Item` where docstatus<2 and item_code='{}' and warehouse='{}' and parent in ( select name from `tabPOS Invoice` where posting_date='{}' and docstatus<2 ) """.format(item,warehouse_name,today),as_dict=1)
				if len(pos)!=0:
					if pos[0]['qty']!=None:
						d['pos']=pos[0]['qty']
					else:
						d['pos']=0

				else:
					d['pos']=0








				print(d,'dddddddd')
				data.append(d)


	return data
