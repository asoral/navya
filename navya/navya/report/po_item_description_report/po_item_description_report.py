# Copyright (c) 2022, Indictrans and contributors
# For license information, please see license.txt
import frappe
from frappe import _
import re


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()

	data = get_data(filters)
	return columns, data



def get_data(filters):
	data=[]
	tag=re.compile(r'<[^>]+>')
	record_filters=[["docstatus", "=", 1],]
	if "supplier" in filters:
		record_filters.append(["supplier","=",filters.supplier])
	else:
		return []
		
		
	get_po = frappe.get_all("Purchase Order", filters=record_filters, fields=["name"])
	for i in get_po:
		d={}
		doc=frappe.get_doc("Purchase Order",i['name'])
		
		for j in doc.items:
			d={}
			d['po']=doc.name
			d['po_date']=doc.transaction_date
			d['item']=j.item_code
			d['item_name']=j.item_name
			d['supplier']=doc.supplier
			if j.description:
				desc=tag.sub(' ',j.description)
				d['description']=desc
			pr=frappe.db.sql("""select parent from `tabPurchase Receipt Item` where docstatus=1 and purchase_order="{}" """.format(doc.name),as_dict=1)
			if pr:
				d['pr']=pr[0]['parent']
			pi=frappe.db.sql("""select parent from `tabPurchase Invoice Item` where docstatus=1 and purchase_order="{}" """.format(doc.name),as_dict=1)
			pe_po=frappe.db.sql("""select parent from `tabPayment Entry Reference` where reference_doctype="Purchase Order" and docstatus=1 and reference_name="{}" """.format(doc.name),as_dict=1)
			if pi:
				pe_pi=frappe.db.sql("""select parent from `tabPayment Entry Reference` where reference_doctype="Purchase Invoice" and docstatus=1 and reference_name="{}" """.format(pi[0].parent),as_dict=1)
				if len(pe_pi)!=0:
					pedoc=frappe.get_doc("Payment Entry",pe_pi[0]['parent'])
					d['pei']=pe_pi[0]['parent']
					d['pi_amt']=pedoc.paid_amount
			if pi:
				d['pi']=pi[0]['parent']
			if len(pe_po)!=0:
				pedocs=frappe.get_doc("Payment Entry",pe_po[0]['parent'])
				d['pe']=pe_po[0]['parent']
				d['po_amt']=pedocs.paid_amount

			
	
			data.append(d)
	return data









def get_columns():
	return [
		{
			"label": _("Date"),
			"fieldtype": "data",
			"fieldname": "po_date",
			"width": 150,
		},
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
			"label": _("Item Description"),
			"fieldtype": "data",
			"fieldname": "description",
			"width": 500,
		},
		{
			"label": _("Purchase Order"),
			"fieldtype": "Link",
			"fieldname": "po",
			"options": "Purchase Order",
			"width":200,
		},
		{
			"label": _("Purchase Receipt"),
			"fieldtype": "Link",
			"fieldname": "pr",
			"options": "Purchase Receipt",
			"width":200,
		},
		{
			"label": _("Purchase Invoice"),
			"fieldtype": "Link",
			"fieldname": "pi",
			"options": "Purchase Invoice",
			"width":200,
		},
		{
			"label": _("Payment Entry for PO"),
			"fieldtype": "Link",
			"fieldname": "pe",
			"options": "Payment Entry",
			"width":200,
		},
		{
			"label": _("Payment Entry for PO Amount"),
			"fieldtype": "data",
			"fieldname": "po_amt",
			"width":100,
			""
		},

		{
			"label": _("Payment Entry for PI"),
			"fieldtype": "Link",
			"fieldname": "pei",
			"options": "Payment Entry",
			"width":180,
		},
		{
			"label": _("Payment Entry for PI Amount"),
			"fieldtype": "data",
			"fieldname": "pi_amt",
			"width":100,
		},

	]










