import frappe



@frappe.whitelist()
def save_measurements(ms=None,customer=None):
	frappe.logger("my").debug(f"att_to_add.... {ms}")
	frappe.logger("my").debug(f"att_to_add.... {customer}")
