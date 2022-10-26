import frappe


#nto allow anything  to edit in  form
@frappe.whitelist()
def not_allow_to_edit(doc,method):
	logged_user=frappe.get_roles(frappe.session.user)
	super_role=['Administrator','Managing Director','Amintegral item manager','Accounts Manager']
	super_role_dict,logged_user_dict=set(super_role),set(logged_user)
	match_role=super_role_dict.intersection(logged_user_dict)
	if not match_role:
		doctype=["Salary Slip"]
		if doc.doctype=="Salary Slip":
			frappe.throw("Sorry,we can not allow to edit ")



@frappe.whitelist()
def new_from_not_create(doc,method):
	logged_user=frappe.get_roles(frappe.session.user)
	super_role=['Administrator','Managing Director','Amintegral item manager','Accounts Manager']
	super_role_dict,logged_user_dict=set(super_role),set(logged_user)
	match_role=super_role_dict.intersection(logged_user_dict)
	if not match_role:
		doctype=["Salary Slip"]
		if doc.doctype=="Salary Slip":
			frappe.throw("This user has insufficient permissions")

