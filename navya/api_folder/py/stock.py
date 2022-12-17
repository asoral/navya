import frappe
from navya.utils.utils import fetch_item_price
from navya.utils.utils import fetch_qty

@frappe.whitelist()
def create_tag_by_stock(doc,method):
	if doc.stock_entry_type=="Manufacture":
		print()


@frappe.whitelist()
def update_price(name=None):
	if name:
		doc=frappe.get_doc("Stock Entry",name)
		for j in doc.items:
			if j.item_code!=None:
				it=int(fetch_item_price(j.item_code))
				j.db_set("items_price",it, update_modified=False)
		doc.save()


@frappe.whitelist()
def update_qty_se(name=None):
	if name:
		doc=frappe.get_doc("Stock Entry",name)
		for j in doc.items:
			if j.item_code!=None:
				it=float(fetch_qty(j.item_code))
				j.db_set("qty",it, update_modified=False)
		doc.save()



@frappe.whitelist()
def update_price_sevents(name=None):
	if name:
		doc=frappe.get_doc("Events",name)
		if doc.event_item:
			for j in doc.event_item:
				it=int(fetch_item_price(j.item_code))
				j.db_set("rate",it, update_modified=False)
		if doc.event_items:
			for j in doc.event_items:
				it=int(fetch_item_price(j.item_code))
				j.db_set("rate",it, update_modified=False)
		doc.save()


@frappe.whitelist()
def update_qty_ses(name=None):
	if name:
		doc=frappe.get_doc("Events",name)
		if doc.event_item:
			for j in doc.event_item:
				it=float(fetch_qty(j.item_code))
				j.db_set("qty",it, update_modified=False)
		if doc.event_items:
			for j in doc.event_items:
				it=float(fetch_qty(j.item_code))
				j.db_set("qty",it, update_modified=False)
		doc.save()
