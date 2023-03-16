# Copyright (c) 2023, Indictrans and contributors
# For license information, please see license.txt

# import frappe
import frappe
from frappe import _
from frappe.utils import flt, time_diff_in_hours


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data = get_data(filters)
	return columns, data









def get_data(filters):
	data=[]
	# record_filters = [
	# 	["docstatus", "=", 1],["work_order","iS","NUll"]]
		
		
	# if "bom" in filters:
	# 	record_filters.append(['bom_no',"=",str(filters.bom)])
		
	# if "type" in filters:
	# 	record_filters.append(["stock_entry_type", "=", filters.type])
	cond=[]
	if 'bom' in filters:
		cond.append("  docstatus=1 and name='{}' ".format(filters.bom))
	else:
		cond.append(" docstatus=1 ")



	group=[]
	if "item_group" in filters:
		group.append(str(filters.item_group))
	

	


	bm=frappe.db.sql("""select name ,item from `tabBOM`  where  {}  """.format(cond[0]),as_dict=1)

	if bm:
		item_list=[]
		for s in bm:
			if frappe.db.exists("Item",s['item']):
				item_doc=frappe.get_doc("Item",s['item'])
				se_manu=frappe.db.sql("""select sum(fg_completed_qty) as qty,work_order,bom_no   from `tabStock Entry` where item_to_manufacture='{}' and docstatus=1 and stock_entry_type='Manufacture' """.format(s['item']),as_dict=1)
				se_mt=frappe.db.sql("""select sum(fg_completed_qty) as qty,work_order,bom_no  from `tabStock Entry` where item_to_manufacture='{}' and docstatus=1 and stock_entry_type='Material Transfer for Manufacture' """.format(s['item']),as_dict=1)
				if not group:
					d={}
					d['item']=s['item']
					d['item_name']=item_doc.item_name
					if se_mt:
						#print("88888888888")
						if se_mt[0]['qty']!=None:
							d['wo']=se_mt[0]['work_order']
							d['mt_qty']=se_mt[0]['qty']
							d['boms']=se_mt[0]['bom_no']
							
						else:
							get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Material Transfer for Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
							if len(get_child)!=0:
								if get_child[0]['parent']!=None:
									d['mt_qty']=len(get_child)
								else:
									d['mt_qty']=0

							else:
								d['mt_qty']=0


					else:
						get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Material Transfer for Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
						if len(get_child)!=0:
							if get_child[0]['parent']!=None:
								d['mt_qty']=len(get_child)
							else:
								d['mt_qty']=0

						else:
							d['mt_qty']=0
						
					if se_manu:
						#print("9333333333333333333")
						if se_manu[0]['qty']!=None:
							d['m_qty']=se_manu[0]['qty']
							d['wo']=se_manu[0]['work_order']
							d['boms']=se_manu[0]['bom_no']
							
						else:
							get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
							if len(get_child)!=0:
								if get_child[0]['parent']!=None:
									d['m_qty']=len(get_child)
								else:
									d['m_qty']=0
							else:
								d['m_qty']=0

					
					else:
						get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
						if len(get_child)!=0:
							if get_child[0]['parent']!=None:
								d['m_qty']=len(get_child)
							else:
								d['m_qty']=0

						else:
							d['m_qty']=0
					
					if s['item'] not in item_list:
						data.append(d)
						item_list.append(s['item'])
							
				if group:
					#frappe.log_error(i.item_code,"item group")
					item_group=frappe.db.sql(""" select name from `tabItem` where item_code='{}'  and item_group='{}'   """.format(s['item'],str(group[0])),as_dict=1)
					if item_group:
						d={}
						d['item']=s['item']
						d['item_name']=item_doc.item_name
						if se_mt:
							if se_mt[0]['qty']!=None:
								d['mt_qty']=se_mt[0]['qty']
								d['wo']=se_mt[0]['work_order']
								d['boms']=se_mt[0]['bom_no']
							
								
							else:
								get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Material Transfer for Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
								if len(get_child)!=0:
									if get_child[0]['parent']!=None:
										d['mt_qty']=len(get_child)
									else:
										d['mt_qty']=0

								else:
									d['mt_qty']=0


						else:
							get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Material Transfer for Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
							if len(get_child)!=0:
								if get_child[0]['parent']!=None:
									d['mt_qty']=len(get_child)
								else:
									d['mt_qty']=0

							else:
								d['mt_qty']=0
							
						if se_manu:
							if se_manu[0]['qty']!=None:
								d['m_qty']=se_manu[0]['qty']
								d['wo']=se_manu[0]['work_order']
								d['boms']=se_manu[0]['bom_no']
							
								
							else:
								get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
								if len(get_child)!=0:
									if get_child[0]['parent']!=None:
										d['m_qty']=len(get_child)
									else:
										d['m_qty']=0
								else:
									d['m_qty']=0

						
						else:
							get_child=frappe.db.sql("""select parent from `tabStock Entry Detail` where item_code='{}' and parent in  (select name from `tabStock Entry` where stock_entry_type='Manufacture' and docstatus=1 and bom_no='{}'   ) """.format(s['item'],s['name']),as_dict=1)
							if len(get_child)!=0:
								if get_child[0]['parent']!=None:
									d['m_qty']=len(get_child)
								else:
									d['m_qty']=0

							else:
								d['m_qty']=0
						
						if s['item'] not in item_list:
							data.append(d)
						item_list.append(s['item'])
						


	return data
	
		
		
		
		
def get_columns():
	return [
		{
			"label": ("Stock Entry"),
			"fieldtype": "Link",
			"fieldname": "stock_entry",
			"options": "Stock Entry",
			"width":150,
			"hidden":1,
		},
		{
			"label": _("Stock Entry Type"),
			"fieldtype": "Link",
			"fieldname": "se_type",
			"options": "Stock Entry Type",
			"width":150,
			"hidden":1,
		},
		
		{
			"label": _("Item"),
			"fieldtype": "Link",
			"fieldname": "item",
			"options": "Item",
			"width":150,
		},
		{
			"label": _("Item Name"),
			"fieldtype": "data",
			"fieldname": "item_name",
			"width": 200,
		},
		{
			"label": _("Work Order"),
			"fieldtype": "Link",
			"fieldname": "wo",
			"options": "Work Order",
			"width":150,
		},
		{
			"label": _("BOM"),
			"fieldtype": "Link",
			"fieldname": "boms",
			"options": "BOM",
			"width":150,
		},
		
		{
			"label": _("QTY(Work Order Required)"),
			"fieldtype": "Data",
			"fieldname": "wo_qty",
			"width": 150,
			"hidden":1
		},

		{
			"label": _("QTY(Work Order Transferred)"),
			"fieldtype": "Int",
			"fieldname": "wot_qty",
			"width": 150,
			"hidden":1
		},

		{
			"label": _("QTY(Material Transfer for Manufacture)"),
			"fieldtype": "Data",
			"fieldname": "mt_qty",
			"width":300,
		},


		{
			"label": _("QTY(Manufacture)"),
			"fieldtype": "Data",
			"fieldname": "m_qty",
			"width": 200,
		},
		
		{
			"label": _("Source Warehouse"),
			"fieldtype": "data",
			"fieldname": "se_warehouse",
			"width": 150,
            "hidden":1,
		},
		{
			"label": _("Target Warehouse"),
			"fieldtype": "data",
			"fieldname": "tr_warehouse",
			"width": 150,
			"hidden":1
		},

	]
