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


@frappe.whitelist()
def make_reverse_se(name=None):
	if not name:
		return
	doc_old=frappe.get_doc("Stock Entry",name)
	if doc_old.reverse_entry==1:
		frappe.throw("its made(Reverse Entry)")
		
	if doc_old.reverse_stock_entry_from:
		frappe.throw("It is Reverse Entry")

	d={'reverse_stock_entry_from':doc_old.name,'doctype':"Stock Entry","stock_entry_type":"Material Transfer for Manufacture"}
	if doc_old.from_bom:
		d['bom_no']=doc_old.bom_no
		d['from_bom']=1
		if doc_old.use_multi_level_bom:
			d['use_multi_level_bom']=doc_old.use_multi_level_bom
	if doc_old.work_order:
		d['work_order']=doc_old.work_order
	d['fg_completed_qty']=doc_old.fg_completed_qty
	if doc_old.event_name:
		d['event_name']=doc_old.event_name

	se=frappe.get_doc(d)
	for s in doc_old.items:
		row = se.append("items", {})
		row.item_code=s.item_code
		row.item_name=s.item_name
		row.t_warehouse=s.s_warehouse
		row.s_warehouse=s.t_warehouse
		row.qty=s.qty
		row.transfer_qty=s.transfer_qty
		row.uom=s.uom
		row.valuation_rate=s.valuation_rate
		row.stock_uom=s.stock_uom
		row.item_group=s.item_group
		row.is_scrap_item=s.is_scrap_item
		row.is_finished_item=s.is_finished_item
		row.cost_center=s.cost_center
		row.conversion_factor=s.conversion_factor
		row.amount=s.amount
		row.basic_rate=s.basic_rate
	se.insert(ignore_permissions=True)
	frappe.msgprint("Stock Entry created successfully")
	doc_old.db_set("reverse_entry",1, update_modified=False)
