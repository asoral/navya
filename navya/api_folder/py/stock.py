import frappe

@frappe.whitelist()
def create_tag_by_stock(doc,method):
	if doc.stock_entry_type=="Manufacture":
		print()
