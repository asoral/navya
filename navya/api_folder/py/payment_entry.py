import frappe


@frappe.whitelist()
def cheque_amount_due():
	total_amount=frappe.db.sql(""" select sum(paid_amount) as amount from `tabPayment Entry` where docstatus=0 and mode_of_payment="Cheque"  """,as_dict=1)
	account_balance = total_amount[0]['amount']
	return {
		"value":account_balance,
		"fieldtype": "Currency"
	}
