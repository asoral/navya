from __future__ import unicode_literals
import frappe, erpnext
from frappe import utils
from frappe.utils import date_diff
from frappe import msgprint, _
from frappe.utils.background_jobs import enqueue




@frappe.whitelist()
def get_value_attribute(att=None):
	values_list=[]
	if  att!=None:
		values=frappe.db.sql("""select * from `tabItem Attribute Value` where parent="{}"  """.format(att),as_dict=1)
		for  v in  values:values_list.append(v['attribute_value'])

	if values_list:
		return  sorted(values_list)
	else:
		return []



@frappe.whitelist()
def bom_copy(doc,method):
	splitname=doc.name.split("-")
	if 'SMPL' not in  splitname:
		return
	if  doc.variant_of:
		get_bom_name=frappe.db.sql("""select * from `tabBOM` where item="{}"  and is_default=1 limit 1  """.format(doc.variant_of),as_dict=1)
		if len(get_bom_name)!=0:
			frappe.logger().debug(f"pkijk----------oooooowwwooooo-------- {get_bom_name[0]['project']}")
			bom=frappe.get_doc({
				'doctype': 'BOM',
				'item':doc.item_code,
				"default_pattern":get_bom_name[0]['default_pattern'],
				#"project":get_bom_name[0]['project']
			})
			if get_bom_name[0]['project']!=None:
				bom.set("project",get_bom_name[0]['project'])

			bom_tb=frappe.get_doc("BOM",get_bom_name[0]['name'])
			
			for item in   bom_tb.items:
				row=bom.append('items', {})
				row.item_code=item.item_code
				row.qty=item.qty
				row.uom=item.uom

			if len(bom_tb.scrap_items)!=0:
				for sc in bom_tb.scrap_items:
					row=bom.append('scrap_items', {})
					row.item_code=sc.item_code
					row.stock_qty=sc.stock_qty

			if len(bom_tb.exploded_items)!=0:
				for ei in bom_tb.exploded_items:
					row=bom.append('exploded_items', {})
					row.item_code=ei.item_code
					row.stock_qty=ei.stock_qty

			if bom_tb.operations:
				bom.routing=bom_tb.routing
				bom.set('operations',bom_tb.operations)
				bom.with_operations = 1

			bom.set('plc_conversion_rate',bom_tb.plc_conversion_rate)
			bom.conversion_rate=bom_tb.conversion_rate

			bom.insert(ignore_permissions=True)

@frappe.whitelist()
def check_pro_task(doc,method):
	if len(doc.time_logs)!=0:
		task=doc.time_logs[0].task
		if task:
			task_flag=frappe.db.sql(""" select project,item from `tabTask` where name="{}" and without_project=0  """.format(task),as_dict=1)
			if len(task_flag)!=0:
				if  task_flag[0]['item']==None and "Managing Director" not  in frappe.get_roles(frappe.session.user):
					frappe.throw("टास्क मैं प्रोजेक्ट और आइटम  नहीं  है ")






@frappe.whitelist()
def attribute_list(values=None):
	all_values=[]
	if values!=None:
		data=frappe.db.sql(""" select attribute_value from `tabItem Attribute Value` where parent="{}"  """.format(values),as_dict=1)
		if len(data)!=0:
			for v in data:all_values.append(v['attribute_value'])


	if all_values:
		return  all_values

@frappe.whitelist()
def add_project_item(doc,method):
	if doc.project_attribute and doc.old_project==0:
		for  v in  doc.project_attribute:
			item_doc=frappe.get_doc("Item",v.item_code)
			item_doc.db_set("project",doc.name, update_modified=False)
	if doc.project_item:
		for  t in  doc.project_item:
			item_docs=frappe.get_doc("Item",t.item_code)
			item_docs.db_set("project",doc.name, update_modified=False)


@frappe.whitelist()
def make_empty_tb_js(doc,method):
	doc.set("time_logs",[])




@frappe.whitelist()
def make_validate_with_jc(doc,method):
	if len(doc.time_logs)!=0:
		from_time=doc.time_logs[0].from_time
		flag_js=frappe.db.sql("""select parent  from `tabJob Card Time Log` where employee="{}" and  "{}" between from_time and to_time limit 1 """.format(doc.employee,from_time),as_dict=1)
		if len(flag_js)!=0 and "Managing Director" not in frappe.get_roles(frappe.session.user):
			frappe.throw("आपका टाइम जॉब कार्ड के साथ ओवरलैप  हो रहा है")






@frappe.whitelist()
def attendence_status_update_ts(doc,method):
	emp_absent=frappe.db.sql(""" select name from `tabAttendance` where status="Absent" and employee="{}" and attendance_date="{}"  """.format(doc.employee,doc.start_date),as_dict=1)
	if len(emp_absent)!=0:
		doc.set("attendance_status","Absent")







@frappe.whitelist()
def attendence_status_update_ts_from_att(doc,method):
	if doc.status=="Absent":
		emp_absent=frappe.db.sql(""" select name from `tabTimesheet` where employee="{}" and start_date="{}"  """.format(doc.employee,doc.attendance_date),as_dict=1)
		if len(emp_absent)!=0:
			for i in  emp_absent:
				frappe.db.sql(""" update `tabTimesheet`  set attendance_status="Absent"  where name="{}"  """.format(i['name']))
			frappe.db.commit()

@frappe.whitelist()
def nine_hours_validation(doc,method):
	hours=doc.total_hours
	if int(hours)>1000 and "Managing Director" not in frappe.get_roles(frappe.session.user):
		frappe.throw("आपके 9 से ज्यादा घंटा हो गया है")



@frappe.whitelist()
def work_order_start(doc,method):
	if doc.work_order:
		get_wo=frappe.get_doc("Work Order",doc.work_order)
		if  get_wo.status=="Not Started":
			frappe.throw("Work Order not started")






@frappe.whitelist()
def check_today_total_hrs(doc,method):
	if doc.shift_time=="General":
		total_hours=frappe.db.sql(""" select sum(total_hours) as "total" from `tabTimesheet` where start_date="{}" and docstatus=1 and employee="{}"  """.format(utils.today(),doc.employee),as_dict=1)
		if len(total_hours)!=0:
			if int(total_hours[0]['total'])>9 and "Managing Director" not in frappe.get_roles(frappe.session.user):
				frappe.throw("आज के काम के घंटा पूरा हो गया है ")







@frappe.whitelist()
def send_email_pi():
	sender=frappe.db.sql(""" select email_id  from `tabEmail Account` where always_use_account_email_id_as_sender=1 limit 1  """,as_dict=1)
	recipient=["amita@navya.biz"]
	url="https://erp.navyacustom.com/app/purchase-invoice/"
	pi_list=[]
	sub="These Purchase Invoice  have due for payment .Only two days are remaining."
	pi_dict=frappe.db.sql(""" select name,due_date from `tabPurchase Invoice` where status in ("Draft","Unpaid","Submitted")  """,as_dict=1)
	if len(pi_dict)!=0:
		for pi in pi_dict:
			days=date_diff(pi['due_date'],utils.today())
			if days==2:
				pi_list.append(url+pi['name'])
	email_args = {
			"recipients": ["amita@navya.biz"],
			"message": _("Pending Payment Due Purchase Invoice"),
			"subject":sub,
			"all_purchase_invoice":pi_dict
			}
	enqueue(method=frappe.sendmail, queue='short', timeout=300, **email_args)
	#frappe.sendmail(sender=sender[0]['email_id'], recipients=recipient, content=pi_list, subject=sub)




@frappe.whitelist()
def add_so_in_pattern(doc,method):
	for item in doc.items:
		frappe.db.sql("""  update `tabPattern` set customer_order_number="{}" where item_code="{}"  """.format(doc.name,item.item_code))
	frappe.db.commit()




@frappe.whitelist()
def sheet_no_approved(doc,method):
	if doc.workflow_state=="Approved":
		sheet=doc.sheet_no
		sheet_flag=frappe.db.sql(""" select name,workflow_state from `tabPattern` where sheet_no={} and item_code="{}" and workflow_state!="Cancelled"   """.format(sheet-1,doc.item_code),as_dict=1)
		if len(sheet_flag)!=0 and doc.custom_automated==0:
			if sheet_flag[0]['workflow_state']!="Approved":
				msg="Sheet No {} is not approved.".format(sheet-1)
				frappe.throw(msg)




@frappe.whitelist()
def so_link_pattern(doc,method):
	items=frappe.db.sql("""select item_code from `tabSales Order Item` where parent="{}"   """.format(doc.name),as_dict=1)
	for item in items:
		pattren=frappe.db.sql(""" select name from `tabPattern` where item_code="{}" and customer_order_number is null and docstatus=0  """.format(item['item_code']),as_dict=1)
		if len(pattren)!=0:
			for  pt in  pattren:
				pt_doc=frappe.get_doc("Pattern",pt['name'])
				pt_doc.set("customer_order_number",doc.name)
				pt_doc.save(ignore_permissions=True)
			doc.set("pattern",pattren[0]['name'])









@frappe.whitelist()
def idx_row_job_card(cdt=None,cdn=None):
	data=frappe.db.sql("""select idx from `tabJob Card Time Log` where name="{}"  """.format(cdn),as_dict=1)
	if len(data)!=0:
		if data[0]['idx']==1:
			return 1




@frappe.whitelist()
def set_items_project(doc,method):
	data=frappe.db.sql("""select name,variant_of,stock_uom from `tabItem` where project="{}"  """.format(doc.name),as_dict=1)
	if len(data)!=0:
		for  i in  data:
			if i['variant_of']==None:
				row=doc.append('project_item', {})
				row.item_code=i['name']
				row.qty=1
				row.uom=i['stock_uom']
			else:
				row=doc.append('project_attribute', {})
				row.item_code=i['name']
				row.qty=1
				row.uom=i['stock_uom']






@frappe.whitelist()
def bom_approval_so(doc,method):
	#items=frappe.db.sql("""select item_code from `tabSales Order Item` where parent="{}"   """.format(doc.name),as_dict=1)
	for item in doc.items:
		itemdoc=frappe.get_doc("Item",item.item_code)
		bom=frappe.db.sql(""" select name from `tabBOM` where item="{}" and docstatus=0  """.format(item.item_code),as_dict=1)
		if len(bom)!=0:
			for  b in  bom:
				bm_doc=frappe.get_doc("BOM",b['name'])
				if itemdoc.item_group=="Customise":
					bm_doc.set("so_approve",1)
					bm_doc.save(ignore_permissions=True)



@frappe.whitelist()
def bom_from_bom_approval(doc,method):
	docitem=frappe.get_doc("Item",doc.item)
	if docitem.item_group=="Customise" and doc.so_approve==0:
		items=frappe.db.sql("""select parent from `tabSales Order Item` where item_code="{}"   """.format(doc.item),as_dict=1)
		if len(items)!=0  and doc.docstatus==0:
			doc.db_set("so_approve",1, update_modified=False)




@frappe.whitelist(allow_guest=True)
def warehouse_set_in_se(doctype, txt,searchfield,start,page_len,filters):
	return  frappe.db.sql("""select warehouse,CONCAT('Qty-') ,actual_qty from `tabBin` where item_code="{}" and actual_qty!=0  ORDER BY modified  DESC   limit 10""".format(filters.get('item')))





@frappe.whitelist(allow_guest=True)
def automate_customer_contact(doc,method):
	return
	if doc.doctype!="Customer":
		return 
	conact_exists=frappe.db.sql("""select parent from `tabDynamic Link` where link_doctype="Customer" and link_name="{}" """.format(doc.customer_name),as_dict=1)
	if len(conact_exists)==0:
		if doc.customer_mobile_no:
			num_exists=frappe.db.sql("""select parent,phone from `tabContact Phone` where phone="{}"  """.format(doc.customer_mobile_no),as_dict=1)
			if len(num_exists)==0:
				customer={"doctype": "Contact","first_name":doc.customer_name,"is_billing_contact":1,
				"is_primary_contact":1}
				contact= frappe.get_doc(customer)
				if not doc.customer_mobile_no:
					frappe.throw("Please Enter Mobile no")

				if doc.customer_mobile_no:
					row = contact.append("phone_nos",{})
					row.phone=doc.customer_mobile_no
					row.is_primary_phone==1
					row.is_primary_mobile_no=1

				if doc.customer_email:
					row_email= contact.append("email_ids",{})
					row_email.email_id=doc.customer_email
					row_email.is_primary=1

				customer['mobile_no']=doc.customer_mobile_no
				customer['phone']=doc.customer_mobile_no

				links=contact.append("links",{})
				links.link_doctype="Customer"
				links.link_name=doc.customer_name
				contact.insert(ignore_permissions=True)
				#docs.db_set("status",, update_modified=False)


	if len(conact_exists)!=0:
		cont_doc=frappe.get_doc("Contact",conact_exists[0]['parent'])
		num_exists=frappe.db.sql("""select phone from `tabContact Phone` where phone="{}"  """.format(doc.customer_mobile_no),as_dict=1)
		if len(num_exists)==0:
			ph= cont_doc.append("phone_nos",{})
			ph.phone=doc.customer_mobile_no
			cont_doc.set("mobile_no",doc.customer_mobile_no)
			cont_doc.set("phone",doc.customer_mobile_no)
			cont_doc.save(ignore_permissions=True)

		doc.set("customer_primary_contact",conact_exists[0]['parent'])
		doc.set("mobile_no",doc.customer_mobile_no)



#when we would be create Training Program same create record as warehouse
@frappe.whitelist(allow_guest=True)
def create_warehouse_events(doc,method):
	if doc.training_program:
		warehouse_data={"doctype": "Warehouse","warehouse_name":doc.training_program}
		if not frappe.db.exists('Warehouse',doc.training_program):
			create_warehouse=frappe.get_doc(warehouse_data)
			create_warehouse.insert(ignore_permissions=True)





#create stock entry from events---
@frappe.whitelist()
def create_stock_entry_automate(doc,method):
	if doc.docstatus==1:
		stock_date={"doctype":"Stock Entry","stock_entry_type":"Material Transfer"}




@frappe.whitelist()
def set_silvit_no(doc,method):
	data=frappe.db.sql(""" select max(CAST(silhouette_no AS int)) as sil from `tabSilhouette` """,as_dict=1)
	doc.set('silhouette_no',data[0]['sil']+1)
