import frappe

@frappe.whitelist()
def test_ask():
	nte=frappe.get_doc({
		'doctype': 'Item',
		'item_code':'pkkkesdsds',
		"item_group":"All Item Groups"

})
	nte.insert()
	frappe.logger().debug(f"fuels")
	frappe.db.commit()
