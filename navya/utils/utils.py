import frappe
from erpnext.accounts.utils import get_fiscal_year
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint
import frappe.desk.form.meta
import frappe.desk.form.load
from datetime import date
from frappe.model.naming import make_autoname
from navya.api_folder.py.item_variants import create_multiple_variants_custom
from erpnext.controllers.item_variant import create_multiple_variants,generate_keyed_value_combinations,get_variant,create_variant


#sales invoice automane
@frappe.whitelist()
def auto_name_si(doc,method):
	fy = get_fiscal_year()
	year_flag=fy.get('year_start_date').strftime("%Y")
	todays_date = date.today()
	today_year=str(todays_date.year)
	if year_flag!=today_year:
		frappe.throw("Current year not equal to fiscal Start year")
	if doc.company=="NAVYA":
		start_year = fy.get('year_start_date').strftime("%y")
		finish_year = fy.get('year_end_date').strftime("%y")
		doc.name = make_autoname("SI-"+ start_year + "/" + finish_year + "-.####")
	elif doc.company=="Amintegral":
		start_year=fy.get('year_start_date').strftime("%y")
		last_year=fy.get('year_end_date').strftime("%y")
		doc.name = make_autoname("SI/"+ start_year + "-" + last_year + "/.####")


@frappe.whitelist()
def auto_name_photo(doc,method):
	doc.name = make_autoname("Photo/"+ doc.photo_shoot_name + "/.####")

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
	if item_code:
		from navya.api_folder.py.stock import calculate_qty_of_item
		data=calculate_qty_of_item(item=item_code)
		return data or 0.0

@frappe.whitelist()
def update_measurements(items=None,customer=None,doctype=None,silhouette=None):
	if items!=None and silhouette!=None:
		measurements=json.loads(items)
		if doctype in ["Sales Order","Estimate Sheet"]:
			if frappe.db.exists("Customer",customer):
				customer=frappe.get_doc("Customer",customer)
				cus_dict=customer.as_dict()
				ms=str(cus_dict['measurement'])
				customer.set("silhouette",silhouette)
				customer.set("measurement_history",ms)
				if customer.silhouette!=None:
					customer.measurement=[]
					for  measurement in  measurements:
						row=customer.append("measurement",{})
						row.parameter=measurement['parameter']
						row.round=measurement['round']
						row.label=measurement['label']
						
				customer.save()

@frappe.whitelist()
def update_employee_jobcard(doc,method):
	if doc.workstation:
		work_order=frappe.db.sql("""select default_employee from `tabWorkstation` where name="{}"  """.format(doc.workstation),as_dict=1)
		if len(work_order)!=0:
			emp={}
			emp['employee']=work_order[0]['default_employee']
			emp_list=[]
			emp_list.append(emp)
			emp_dict="{}".format(emp_list)
			doc.set("employee",emp_list)
                
@frappe.whitelist()
def set_emp_id(doc,method):
	try:
		if doc.__islocal==1:
			emp_id=frappe.db.sql("""select MAX(employee_id) as emp from `tabEmployee` """,as_dict=1)
			if len(emp_id)!=0:
				emp_id_sum=emp_id[0]['emp']+1
				doc.set("employee_id",emp_id_sum)
	except NameError:
		print()

@frappe.whitelist()
def fetch_custom_attributes(doc,method):
	if doc.sales_order:
		docso=frappe.get_doc("Sales Order",doc.sales_order)
		so=frappe.db.sql("""select bottom_waist,sleeve_length,custom_attributes,bottom_length,tdress,plus,minus   from `tabSales Order Item` where parent="{}" and item_code="{}"  limit 1 """.format(doc.sales_order,doc.production_item),as_dict=1)
		if len(so)!=0 and docso.customise_d==1:
			if so[0]['custom_attributes']!=None:
				doc.set("custom_attributes",so[0]['custom_attributes'])
			
			if so[0]['bottom_waist']!=None:
				doc.set("bottom_waist",so[0]['bottom_waist'])

			if so[0]['sleeve_length']!=None:
				doc.set("sleeve_length",so[0]['sleeve_length'])
			
			if so[0]['bottom_length']!=None:
				doc.set("bottom_length",so[0]['bottom_length'])


			if so[0]['tdress']!=None:
				doc.set("tdress",so[0]['tdress'])
				
			if so[0]['plus']!=None:
				doc.set("plus",so[0]['plus'])
			
			if so[0]['minus']!=None:
				doc.set("minus",so[0]['minus'])




			
		so_doc=frappe.get_doc("Sales Order",doc.sales_order)
		if len(so_doc.measurements)!=0 and so_doc.made_to_measure==1:
			doc.set('silhouette',so_doc.silhouette)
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
	if doc.project_silhoutte and doc.stop_automate==0:
		template_dict=[]
		variant_dict=[]
		for  pslvit in doc.project_silhoutte:
			p_name=doc.project_name.split(" ")
			get_no=frappe.db.sql(""" select silhouette_no from `tabSilhouette`  where name="{}" """.format(pslvit.silhoutte),as_dict=1)
			strip_no=get_no[0]['silhouette_no'].strip()
			p_name.insert(1,strip_no)
			project_name_doc="-".join(p_name)
			

			if doc.project_name:
				item = frappe.get_doc({
					'doctype': 'Item',
					'item_code':project_name_doc+"-"+pslvit.silhoutte,
					'item_group':"Template",
					"has_variants":1,
					"project":doc.name,
					"is_sub_contracted_item":1,
					"automate":1,
				})

				all_names=[]
				for  item_attribute in  doc.project_item_attribute:
					all_names.append(item_attribute.attribute)
					
				if all_names and "Item Group" in all_names:
					if all_names[-1]!="Item Group":
						all_names.remove("Item Group")
						all_names.append("Item Group")


				print(all_names,'all_names')
				for  item_attribute in  all_names:
					#if item_attribute.attribute_values!=None:
					row=item.append('attributes', {})
					frappe.logger().debug(f"hyyyyyyyyyy {item_attribute}")
					row.attribute=item_attribute
					#row.project_name=doc.name
				item.insert()
				#template_dict.append({"item_code":item.name,"qty":1,"uom":"Nos","rate":1})
				multiple_variant={}
				for i in doc.project_item_attribute:
					if i.attribute_values!=None:
						multiple_variant[i.attribute]=i.attribute_values.split(',')

				#multiple_variant['Custom']=['Custom x small','Custom small','Custom medium','Custom large','Custom x large','Custom xx large']
				parent=item.name
				m_str=json.dumps(multiple_variant)
				if parent:
					#create_multiple_variants(parent,m_str)
					create_multiple_variants_custom(parent,m_str)


	doc.reload()

@frappe.whitelist()
def project_item_po(project=None):
	if project:
		item=frappe.db.sql("""select item_code,qty,uom,parent from `tabBOM Item` where parenttype="Project" and parent="{}"  """.format(project),as_dict=1)
		#if len(item)!=0:
		#	return  item[0]






@frappe.whitelist()
def time_update(doc,method):
	if doc.start_time and doc.developer_date:
		tol=cint(time_diff_in_hours(doc.developer_date,doc.start_time))
		tl=cint(doc.total_time)
		toly=tl+tol
		doc.set("total_time",tol)





@frappe.whitelist()
def get_item_bom_project(doctype, txt, searchfield, page_len, start, filters):
	return frappe.db.sql(""" select item_code from `tabProject Item`  where parenttype="Project" and parent="{}"    """.format(filters.get("project")))



@frappe.whitelist()
def bom_save_on_project(doc,method):
	if doc.project and doc.amended_from==None:
		frappe.logger().debug(f"daaa----------ooooooooooo-------- {doc.name}")
		if doc.project:
			pro=frappe.get_doc("Project",doc.project)
			for project in  pro.project_item:
				frappe.logger('my').debug(f"wwwoooo-------- {doc.name}")
				if project.item_code == doc.item and project.bom_no==None:
					frappe.logger().debug(f"pkijk----------ooooooooooo-------- {doc.name}")
					project.set("bom_no",doc.name)
			#pro.save(ignore_permissions=True)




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
	




#image view displaying
@frappe.whitelist()
def image_view_project(project=None,doctype=None):
	if project!=None and doctype!="Events":
		task_name=frappe.db.sql("""select name from `tabTask` where project="{}"  """.format(project),as_dict=1)
		drawing_name=frappe.db.sql("""select name from `tabDrawing` where project="{}"  """.format(project),as_list=1)
		pattern_name=frappe.db.sql("""select name from `tabPattern` where project="{}"  """.format(project),as_list=1)
		flat_list_pattern= [item for sublist in pattern_name for item in sublist]
		flat_list_drawing = [item for sublist in drawing_name for item in sublist]
		task_list= [item for sublist in task_name for item in sublist]
		all_doctype_name=flat_list_pattern+flat_list_drawing+task_list
		all_doctype_name.append(project)
		if len(all_doctype_name)!=0:
			frappe.logger().debug(f"all_doctype_name...{all_doctype_name}")
			if len(all_doctype_name)==1:
				all_doctype_name.append(all_doctype_name[0])
			project_file_name=frappe.db.sql(""" select name,file_url,attached_to_doctype,attached_to_name from `tabFile` where attached_to_doctype in ("Project","Task","Pattern","Drawing") and attached_to_name in {}  """.format(tuple(all_doctype_name)),as_dict=1)
			if len(project_file_name)!=0:
				frappe.logger().debug(f"all_doctype_name...{project_file_name}")
				for file_project in project_file_name:
					if project==file_project['attached_to_name']:
						flag_images_exists=frappe.db.sql("""select * from `tabImage View` where project="{}" and image="{}"  """.format(project,file_project['file_url']),as_dict=1)
						if len(flag_images_exists)==0:
							disp_1 = frappe.get_doc({
								'doctype': 'Image View',
								'project':project,
								"image":file_project['file_url'],
								"fid":file_project['name']
				})
							disp_1.insert()
					elif file_project['attached_to_doctype']=="Task":
						flag_images_exists1=frappe.db.sql("""select name from `tabImage View` where project="{}" and image="{}" and task="{}" """.format(project,file_project['file_url'],file_project['attached_to_name']),as_dict=1)
						if len(flag_images_exists1)==0:
							disp_2 = frappe.get_doc({
								'doctype': 'Image View',
								'project':project,
								"image":file_project['file_url'],
								"task":file_project['attached_to_name'],
								"fid":file_project['name']
				})
							disp_2.insert()

					elif file_project['attached_to_doctype']=="Drawing":
						flag_images_exists2=frappe.db.sql("""select name from `tabImage View` where project="{}" and image="{}" and drawing="{}" """.format(project,file_project['file_url'],file_project['attached_to_name']),as_dict=1)
						if len(flag_images_exists2)==0:
							disp_3 = frappe.get_doc({
								'doctype': 'Image View',
								'project':project,
								"image":file_project['file_url'],
								"drawing":file_project['attached_to_name'],
								"fid":file_project['name']
				})
							disp_3.insert()

					elif file_project['attached_to_doctype']=="Pattern":
						flag_images_exists3=frappe.db.sql("""select name from `tabImage View` where project="{}" and image="{}" and pattern="{}" """.format(project,file_project['file_url'],file_project['attached_to_name']),as_dict=1)
						if len(flag_images_exists3)==0:
							disp_4 = frappe.get_doc({
								'doctype': 'Image View',
								'project':project,
								"image":file_project['file_url'],
								"pattern":file_project['attached_to_name'],
								"fid":file_project['name']
				})
							disp_4.insert()

	elif doctype=="Events" and project!=None:
		frappe.logger().debug(f"all_doctype_name...{project}")
		#print("alone_99")
		#image created for item
		events_table_images(project)









#sales invoice automane
@frappe.whitelist()
def auto_name_image_view(doc,method):
	if doc.item:
		doc.name = make_autoname(doc.item + "-.####")
	elif doc.project:
		doc.name = make_autoname(doc.project +"-.###")

	else:
		doc.name = make_autoname("IMG" +"-.###")





@frappe.whitelist()
def fetch_item_price(item_code=None):
	if item_code:
		d=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and item_code="{}" ORDER BY modified DESC """.format(item_code),as_dict=1)
		if len(d)!=0:
			if d[0]['price_list_rate']!=None:
				return d[0]['price_list_rate']
			#else:
			#	frappe.throw("Price Not available for this Item :-{}".format(item_code))
		#else:
		#	frappe.throw("Price Not available for this Item :-{}".format(item_code))
		#	return 0.0



	return 0.0

@frappe.whitelist()
def project_save_item(project=None,items=None,so=None):
	items=json.loads(items)
	if project!=None and  len(items)!=0:
		pro=frappe.get_doc("Project",project)
		pro.set("sales_order",so)
		for i in items:
			row=pro.append("project_item",{})
			row.item_code=i['item_code']
			row.item_name=i['item_name']
			row.qty=i['qty']
			row.uom=i['uom']
			row.rate=i['rate']
		pro.save()





@frappe.whitelist()
def pe_from_events(source_name, target_doc=None):
        target_doc = get_mapped_doc("Events", source_name,
                {"Events": {
                        "doctype": "Payment Entry",
                                "field_map": {
                                        "event_name": "event_name",
					"supplier":"party"
                                        
                         }
                          


        }}, target_doc)
        return target_doc





@frappe.whitelist()
def stock_from_events(source_name, target_doc=None):
	target_doc = get_mapped_doc("Events", source_name,
                {"Events": {
                        "doctype": "Stock Entry",
                                "field_map": {
                                        "event_name": "event_name",
										"events_warehouse":"to_warehouse"
   					}                                     

                         },
			"Event Item": {
            			"doctype": "Stock Entry Detail",
            			"field_map": {
               					"item_code":"item_code",
						"qty_sent":"qty",
						"uom":"uom",
						"rate":"items_price",
                        "source_warehouse":"s_warehouse"
				}
            		},
				"Event Child 2": {
            					"doctype": "Stock Entry Detail",
           						 "field_map": {
									"item_code":"item_code",
                      			  "qty_sent":"qty",
                      		  "uom":"uom",
								"rate":"items_price",
                      		  "source_warehouse":"s_warehouse"

           		 }



        }}, target_doc)
	
	return target_doc


#Events table images on image view
@frappe.whitelist()
def events_table_images(project=None):
	table_1="Table No.1"
	table_2="Table No.2"
	table_3="Table No.3"
	table_3_list=frappe.db.sql("""select item_code from `tabEvent Item` where parent="{}" and parenttype="Events"  """.format(project),as_list=1)
	table_1_list=frappe.db.sql("""select item_code from `tabEvent Item` where parent="{}" and parenttype="Events"  """.format(project),as_list=1)
	table_2_list=frappe.db.sql("""select item_code from `tabEvent Child 2` where parent="{}" and parenttype="Events"  """.format(project),as_list=1)
	if table_1 and len(table_1_list)!=0:
		frappe.logger().debug(f"table_1...{table_1}")
		if len(table_1_list)!=0:
			table_1_item= [item for sublist in table_1_list for item in sublist]
			if len(table_1_item)==1:
				if table_1_item[0]!=None:
					table_1_item.append(table_1_item[0])

			#return 
			#print(table_1_item,"gemy")
			frappe.logger().debug(f"xxsssssss {table_1_item}")
			#return
			table_1_item=[i for i in table_1_item if i] 
			project_list=frappe.db.sql(""" select name,file_url,attached_to_doctype,attached_to_name from `tabFile` where attached_to_doctype in ("Item") and attached_to_name in {}  """.format(tuple(table_1_item)),as_dict=1)
			if len(project_list)!=0:
				frappe.logger().debug(f"table_1...{project_list}")
				for project_img in project_list:
					if project_img ['attached_to_doctype']=="Item":
						#print("alone_1")
						check_imges=frappe.db.sql("""select name from `tabImage View` where image="{}" and item="{}" and doctypes="Events" """.format(project_img['file_url'],project_img['attached_to_name']),as_dict=1)
						if len(check_imges)==0:
							#print("alone_2")
							disp_4 = frappe.get_doc({
								'doctype': 'Image View',
								'doctypes':"Events",
								"image":project_img['file_url'],
								"item":project_img['attached_to_name'],
								"event":project,
								"events":"Table No.1",
                                                                "fid":project_img['name']
							})
							disp_4.insert(ignore_permissions=True)


	if table_3 and len(table_3_list)!=0:
		frappe.logger().debug(f"table_3...{table_3_list}")
		if (table_3_list)!=0:
			table_3_item= [item for sublist in table_3_list for item in sublist]
			if len(table_3_item)==1:
				if table_3_item[0]!=None:
					table_3_item.append(table_3_item[0])
			table_3_item= [i for i in table_3_item if i]
			project_list=frappe.db.sql(""" select name,file_url,attached_to_doctype,attached_to_name from `tabFile` where attached_to_doctype in ("Item") and attached_to_name in {}  """.format(tuple(table_3_item)),as_dict=1)
			if len(project_list)!=0:
				frappe.logger().debug(f"project_list atble 3...{project_list}")
				for project_img in project_list:
					if project_img ['attached_to_doctype']=="Item":
						#print('alone_5')
						check_imges=frappe.db.sql("""select name from `tabImage View` where image="{}" and item="{}" and doctypes="Events" """.format(project_img['file_url'],project_img['attached_to_name']),as_dict=1)
						if len(check_imges)==0:
							#print("alone_3")
							disp_7 = frappe.get_doc({
								'doctype': 'Image View',
								'doctypes':"Events",
								"image":project_img['file_url'],
								"item":project_img['attached_to_name'],
								"event":project,
								"events":"Table No.3",
                                                                "fid":project_img['name']
							})
							disp_7.insert(ignore_permissions=True)
	if table_2 and len(table_2_list)!=0:
		frappe.logger().debug(f"table_2...{table_2_list}")
		if (table_2_list)!=0:
			table_2_item= [item for sublist in table_2_list for item in sublist]
			if len(table_2_item)==1:
				if table_2_item[0]!=None:
					table_2_item.append(table_2_item[0])
			table_2_item= [i for i in table_2_item if i]
			project_list=frappe.db.sql(""" select name,file_url,attached_to_doctype,attached_to_name from `tabFile` where attached_to_doctype in ("Item") and attached_to_name in {}  """.format(tuple(table_2_item)),as_dict=1)
			if len(project_list)!=0:
				frappe.logger().debug(f"project_list atble 2...{project_list}")
				for project_img in project_list:
					if project_img ['attached_to_doctype']=="Item":
						#print('alone_5')
						check_imges=frappe.db.sql("""select name from `tabImage View` where image="{}" and item="{}" and doctypes="Events" """.format(project_img['file_url'],project_img['attached_to_name']),as_dict=1)
						if len(check_imges)==0:
							#print("alone_3")
							disp_5 = frappe.get_doc({
								'doctype': 'Image View',
								'doctypes':"Events",
								"image":project_img['file_url'],
								"item":project_img['attached_to_name'],
								"event":project,
								"events":"Table No.2",
                                                                "fid":project_img['name']
							})
							disp_5.insert(ignore_permissions=True)





	events=frappe.db.sql(""" select name,file_url,attached_to_doctype,attached_to_name from `tabFile` where  attached_to_doctype= "Events"   and  attached_to_name="{}"  """.format(project),as_dict=1)
	if len(events)!=0:
		frappe.logger().debug(f"events..............{events}")
		for project_img in events:
			if project_img ['attached_to_doctype']=="Events":
				check_imges=frappe.db.sql("""select name from `tabImage View` where image="{}" """.format(project_img ['file_url']),as_dict=1)
				if len(check_imges)==0:
					print("alone_9")
					disp_8 = frappe.get_doc({
                                                                'doctype': 'Image View',
                                                                'doctypes':"Events",
                                                                "image":project_img['file_url'],
                                                               # "item":project_img['attached_to_name'],
                                                                "event":project,
                                                                "events":"Table No.2",
                                                                "fid":project_img['name']
                                                        })
					disp_8.insert()









@frappe.whitelist()
def remove_attach():
	"""remove attachment"""
	fid = frappe.form_dict.get('fid')
	#custom_code for image view doctpe
	get_file_image=frappe.db.sql(""" select name from `tabImage View` where fid="{}" """.format(fid),as_dict=1)
	if len(get_file_image)!=0:
		frappe.delete_doc('Image View',get_file_image[0]['name'])
	
	file_name = frappe.form_dict.get('file_name')
	frappe.delete_doc('File', fid)





#image view displaying
@frappe.whitelist()
def image_view_project_item(project=None):
	if project:
		item_list=[]
		get_items=frappe.db.sql("""select name,image from `tabItem` where project='{}' and disabled=0 and image is not null  """.format(project),as_dict=1)
		if get_items:
			for i in get_items:
				item=i['name']
				exists_img=frappe.db.sql("""select name from `tabImage View` where project="{}" and image='{}' and item='{}'  """.format(project,i['image'],i['name']),as_dict=1)
				if not exists_img and item not in item_list:
					#frappe.nsgprint("en")
					d={"doctype":"Image View","project":project}
					d['image']=i['image']
					d['item']=i['name']
					d['project_item']=1
					img_doc=frappe.get_doc(d)
					img_doc.insert()
					item_list.append(item)


						
