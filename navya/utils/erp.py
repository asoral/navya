import frappe


@frappe.whitelist()
def check_cron():
	d= frappe.get_doc({
		'doctype': "Developer Forum",
		"developer_forum_subject":"newss"

	})
	d.insert()
	frappe.db.commit()
