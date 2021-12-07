import frappe
from erpnext.accounts.utils import get_fiscal_year
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint

#sales invoice automane
@frappe.whitelist()
def auto_name_si(doc,method):
	fy = get_fiscal_year()
	start_year = fy.get('year_start_date').strftime("%y")
	finish_year = fy.get('year_end_date').strftime("%y")
	doc.name = make_autoname("SI-"+ start_year + "/" + finish_year + "-.####")


@frappe.whitelist()
def auto_name_photo(doc,method):
	doc.name = make_autoname("Photo-"+ doc.item_code + "-.###")

def auto_name_project(doc,method):
        fy = get_fiscal_year()
        start_year = fy.get('year_start_date').strftime("%y")
        finish_year = fy.get('year_end_date').strftime("%y")
        doc.name = make_autoname("PROJ-" + ".####")


#fetch custom_attributes from drawing
@frappe.whitelist()
def drawing_custom_attribute(doc,method):
	if doc.customer_order_number:
		so=frappe.get_doc("Sales Order",doc.customer_order_number)
		for  item in so.items:
			if item.item_code==doc.item_code:
				item.db_set("custom_attributes",doc.custom_attributes, update_modified=False)

#fetch qty in  itme table
@frappe.whitelist()
def fetch_qty(item_code=None):
	d=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(item_code),as_dict=1)
	return d[0]['qty']

@frappe.whitelist()
def update_measurements(items=None,customer=None,doctype=None):
	ms=json.loads(items)
	#frappe.logger().debug(f"mdmdmd: {md[0]['name']}")
	if doctype=="Sales Order":
		cus=frappe.get_doc("Customer",customer)
		cus.measurement=[]
		for  i in  ms:
			row=cus.append("measurement",{})
			row.parameter=i['parameter']
			row.round=i['round']
			row.label=i['label']
		cus.save()

@frappe.whitelist()
def update_employee_jobcard(doc,method):
	if doc.workstation:
		wk=frappe.db.sql("""select default_employee from `tabWorkstation` where name="{}"  """.format(doc.workstation),as_dict=1)
		if len(wk)!=0:
			emp={}
			emp['employee']=wk[0]['default_employee']
			el=[]
			el.append(emp)
			em="{}".format(el)
			doc.set("employee",el)
                
@frappe.whitelist()
def set_emp_id(doc,method):
	try:
		if doc.__islocal==1:
			ids=frappe.db.sql("""select MAX(employee_id) as emp from `tabEmployee` """,as_dict=1)
			if len(ids)!=0:
				inc_id=ids[0]['emp']+1
				doc.set("employee_id",inc_id)
	except NameError:
		print()

@frappe.whitelist()
def fetch_custom_attributes(doc,method):
	if doc.sales_order:
		so=frappe.db.sql("""select custom_attributes from `tabSales Order Item` where parent="{}" and item_code="{}"  limit 1 """.format(doc.sales_order,doc.production_item),as_dict=1)
		if len(so)!=0:
			doc.set("custom_attributes",so[0]['custom_attributes'])
		so_doc=frappe.get_doc("Sales Order",doc.sales_order)
		doc.set('silhouette',so_doc.silhouette)
		if len(so_doc.measurements)!=0:
			for  i in  so_doc.measurements:
				row=doc.append("measurements_child",{})
				row.parameter=i.parameter
				row.round=i.round
				row.label=i.label

		#frappe.db.commit()

@frappe.whitelist()
def fetch_job_card(doc,method):
	if doc.work_order:
		so=frappe.db.sql("""select custom_attributes from `tabWork Order` where name="{}" and production_item="{}"  limit 1 """.format(doc.work_order,doc.production_item),as_dict=1)
		if len(so)!=0:
			doc.set("custom_attributes",so[0]['custom_attributes'])

		so_doc=frappe.get_doc("Work Order",doc.work_order)
		doc.set('silhouette',so_doc.silhouette)
		if len(so_doc.measurements_child)!=0:
			for  i in  so_doc.measurements_child:
				row=doc.append("measurements_type",{})
				row.parameter=i.parameter
				row.round=i.round
				row.label=i.label







@frappe.whitelist()
def make_timesheet(doctype, docname):
	doc = frappe.new_doc("Timesheet")
	if doctype=="Pattern":
		doc.set("pattern",docname)
		



@frappe.whitelist()
def make_template_item(doc,method):
	if doc.project_name:
		item = frappe.get_doc({
			'doctype': 'Item',
			'item_code':doc.project_name,
			'item_group':"Template",
			"has_variants":1,
                        "is_sub_contracted_item":1,
		})
		#row=item.append('attributes', {})
		ia=frappe.db.get_list('Item Attribute', pluck='name')
		for  i in  ia:
			row=item.append('attributes', {})
			row.attribute=i

		item.insert()
	doc.set("project_item",[{"item_code":item.name,"qty":1,"uom":"Nos","rate":1}])


@frappe.whitelist()
def project_item_po(project=None):
	if project:
		itm=frappe.db.sql("""select item_code,qty,uom,parent from `tabBOM Item` where parenttype="Project" and parent="{}"  """.format(project),as_dict=1)
		if len(itm)!=0:
			return  itm[0]






@frappe.whitelist()
def time_update(doc,method):
	if doc.start_time and doc.developer_date:
		tol=cint(time_diff_in_hours(doc.developer_date,doc.start_time))
		tl=cint(doc.total_time)
		toly=tl+tol
		doc.set("total_time",tol)





@frappe.whitelist()
def get_item_bom_project(doctype, txt, searchfield, page_len, start, filters):
	return frappe.db.sql(""" select item_code from `tabBOM Item`  where parenttype="Project" and parent="{}"    """.format(filters.get("project")))



@frappe.whitelist()
def bom_save_on_project(doc,method):
	if doc.project and doc.amended_from==None:
		frappe.logger().debug(f"daaa----------ooooooooooo-------- {doc.name}")
		pro=frappe.get_doc("Project",doc.project)
		for project in  pro.project_item:
			frappe.logger().debug(f"wwwoooo-------- {doc.name}")
			if project.item_code == doc.item and project.bom_no==None:
				frappe.logger().debug(f"pkijk----------ooooooooooo-------- {doc.name}")
				project.set("bom_no",doc.name)

		pro.save()




@frappe.whitelist()
def get_email_user():
	return frappe.db.get_list('User', pluck='name')






@frappe.whitelist()
def imageupload_photo(doc,method):
	for d in doc.patterns:
		if d.is_approved == 1:
			doc.photo_shoot_image = d.photo_pattern_attachment
			doc.attach_photo_shoot = doc.photo_shoot_image
		else:
			d.is_approved = 0





@frappe.whitelist()
def set_image_so_pattren(doc,method):
	if doc.__islocal==None and doc.sheet_no==1 and doc.customer_order_number:
		ptb=frappe.db.sql(""" select pattern_attachment from `tabChild Patterns` where is_approved=1 """,as_dict=1)
		if len(ptb)!=0:
			so=frappe.get_doc("Sales Order",doc.customer_order_number)
			for  pt in  so.items:
				if pt.pattern==doc.name:
					pt.db_set("pattern_image_",ptb[0]['pattern_attachment'], update_modified=False)
		

@frappe.whitelist()
def make_item(source_name, target_doc=None):
	target_doc = get_mapped_doc("Photo Shoot", source_name,
		{"Photo Shoot": {
			"doctype": "Item",
				"field_map": {
					"name": "photo_shoot",
					"unique_selling_point":"unique_selling_point"
			 },
				"field_no_map":['item_code'],


	}}, target_doc)
	return target_doc






@frappe.whitelist()
def update_notes(doc,method):
	if doc.item_code:
		item=frappe.get_doc("Item",doc.item_code)
		item.db_set("unique_selling_point",doc.unique_selling_point,update_modified=False)
	



@frappe.whitelist()
def image_view_project(project=None):
	if project!=None:
		all_tk=[]
		all_tk.append(project)
		tk_list=frappe.db.sql("""select name from `tabTask` where project="{}"  """.format(project),as_dict=1)
		if len(tk_list)!=0:
			for i in tk_list:
				all_tk.append(i['name'])

		pro=frappe.db.sql(""" select file_url,attached_to_doctype,attached_to_name from `tabFile` where attached_to_doctype in ("Project","Task") and attached_to_name in {}  """.format(tuple(all_tk)),as_dict=1)
		if len(pro)!=0:
			for j in pro:
				if project==j['attached_to_name']:
					ch1=frappe.db.sql("""select name from `tabImage View` where project="{}" and image="{}"  """.format(project,j['file_url']),as_dict=1)
					if len(ch1)==0:
						disp_1 = frappe.get_doc({
							'doctype': 'Image View',
							'project':project,
							"image":j['file_url']
				})
						disp_1.insert()
				else:
					ch2=frappe.db.sql("""select name from `tabImage View` where project="{}" and image="{}" and task="{}" """.format(project,j['file_url'],j['attached_to_name']),as_dict=1)
					if len(ch2)==0:
						disp_2 = frappe.get_doc({
							'doctype': 'Image View',
							'project':project,
							"image":j['file_url'],
							"task":j['attached_to_name']
				})
						disp_2.insert()






#sales invoice automane
@frappe.whitelist()
def auto_name_image_view(doc,method):
	if doc.task_name :
		doc.name = make_autoname(doc.task_name)
	else:
		if doc.project:
			doc.name = make_autoname(doc.project)
