import frappe

@frappe.whitelist()
def test_photo():
	doc=frappe.db.sql("""select *   from `tabPhoto Shoot` """,as_dict=1)
	for i in  doc:
		dicts={}
		dicts['attach_photo_shoot']=i['attach_photo_shoot']
		dicts['doctype']="Photos Shoot"
		dicts['category']=i['category']
		dicts['docstatus']=i['docstatus']
		dicts['is_customer_provided']=i['is_customer_provided']
		dicts['restrict_external_transmittal']=i['restrict_external_transmittal']
		dicts['sheet_no']=i['sheet_no']
		dicts['silhouette']=i['silhouette']
		#dicts['workflow_state']=i['workflow_state']
		dicts['item_code']=i['item_code']
		dicts['owner']=i['owner']
		dicts['photo_shoot_image']=i['photo_shoot_image']
		dicts['photo_shoot_name']=i['photo_shoot_name']
		todo = frappe.get_doc(dicts)
		s=frappe.get_doc("Photo Shoot",i['name'])
		dicts['patterns']=s.patterns
		#row = self.append('deductions', {})
	#row.salary_component = “Attendance Violation”
	#row.amount = Math.round(deduction_amount)
		todo.insert()

