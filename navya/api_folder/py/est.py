import frappe

@frappe.whitelist()
def fetch_advance_in_esitmate(doc,method):
	if doc.estimate_sheet:
		est=frappe.get_doc("Estimate Sheet",doc.estimate_sheet)
		est.db_set("base_net_total",doc.paid_amount, update_modified=False)
