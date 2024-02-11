import frappe
from frappe.utils import date_diff
from frappe.model.naming import make_autoname
from frappe.utils import time_diff_in_hours
from frappe.utils import today
from frappe.utils import now
from frappe import _, scrub
from frappe.utils import get_url
from navya.api_folder.py.logs import create_timesheets_log


#fetch images from project to salees order
@frappe.whitelist()
def  fetch_images_so(doc,method):
	""" fetch Images on Authorized"""
	if len(doc.project_item)!=0 and doc.sales_order and doc.workflow_state=="Authorized":
		print()
		#get_sales_order=frappe.get_doc("Sales Order",doc.sales_order)
		#for item in doc.project_item:
		#	if item.image:
		#		frappe.db.sql(""" UPDATE `tabSales Order Item` SET project_image="{}" where parent="{}" and item_code="{}"   """.format(item.image,doc.sales_order,item.item_code))
		#frappe.db.commit()


	if doc.unlock_attribute==1:
		doc.db_set("unlock_attribute",0, update_modified=False)




@frappe.whitelist()
def  make_task_alteration(doc,method):
	if doc.custom_order_type=="Alteration":
		if doc.alteration_sales:
			if doc.alteration_sales[0].silhouette:
				make_task = frappe.get_doc({
					'doctype': 'Task',
					'subject':doc.alteration_sales[0].silhouette,
					"alteration_sales":doc.name

                })
				make_task.insert()
			else:
				frappe.throw("Please Select Alteration")
		else:
			frappe.throw("Please Select Alteration")





@frappe.whitelist()
def  update_patterns_all(doc,method):
	if doc.item_code and doc.patterns:
		item_doc=frappe.get_doc("Item",doc.item_code)
		item_doc.child_patterns=[]
		for pttren  in doc.patterns:
			if  pttren.is_approved==1:
				row =item_doc.append('child_patterns', {})
				row.created_on=pttren.created_on
				row.is_approved=pttren.is_approved
				row.pattern_attachment=pttren.pattern_attachment
				row.pattern_name=pttren.pattern_name
		item_doc.save()





@frappe.whitelist()
def make_pattren_from_variant(doc,method):
	if not doc.variant_of:
		return

	splitname=doc.name.split("-")
	if 'SMPL' not in  splitname:
		return

	check_pattern_template=frappe.get_all('Pattern', filters ={'item_code':doc.variant_of,"workflow_state":"Approved"},fields = ['name','sheet_no'])
	variant_exits_sheet=[]
	if check_pattern_template:
		sheet_no_temp=[num for num in range(1,len(check_pattern_template)+1)]
		for sheet_num in sheet_no_temp:
			sheet_exits_variant=frappe.get_all('Pattern', filters ={'item_code':doc.item_code,'sheet_no':sheet_num,"workflow_state":"Approved"},fields = ['project','sheet_no'])
			if not sheet_exits_variant:
				frappe.logger().debug(f"jjjjjjjjjjjjjjjjjjjj---------- {sheet_num}")
				variant_exits_sheet.append(sheet_num)
		frappe.logger().debug(f"qqqqqqqqqqq---------- {variant_exits_sheet}")
		if variant_exits_sheet:
			frappe.logger().debug(f"ttttttttttttt--------------- {variant_exits_sheet}")
			for sheet_no in variant_exits_sheet:
				frappe.logger().debug(f"ssssssssss---------- {sheet_no}")
				
				temp_prt=frappe.get_all('Pattern', filters ={'item_code':doc.variant_of,'sheet_no':sheet_no,"workflow_state":"Approved"},fields = ['name','pattern_image'])
				size_list_items=[]

				for sze in doc.attributes:
					if sze.attribute=="Size":
						size_list_items.append(sze.attribute_value)
				
				

				if len(temp_prt)!=0 and size_list_items:

					if temp_prt[0]['pattern_image']!=None:


						make_pattern= frappe.get_doc({
							'doctype': 'Pattern',
							'item_code':doc.item_code,
							"sheet_no":sheet_no,
                    		"created_on":"automated",
							
							
						})
						
						make_pattern.set('pattern_image',temp_prt[0]['pattern_image'])
						make_pattern.set("custom_automated",1)
						get_doc=frappe.get_doc("Pattern",temp_prt[0]['name'])
						siz=get_doc.sizes
						ptr=get_doc.patterns
						patten_size_match=[]

						#project
						if doc.project:
							make_pattern.set('project',doc.project)

								


						if len(ptr)!=0:
							for p in ptr:
								if p.size in size_list_items:
									patten_size_match.append('Yes')


								rows=make_pattern.append("patterns",{})
								rows.size=p.size
								rows.pattern_attachment=p.pattern_attachment
								rows.fabric_1=p.fabric_1
								rows.fabric_2=p.fabric_2
						if len(siz)!=0:
							for s in  siz:
								row=make_pattern.append("sizes",{})
								row.size=s.size
								row.image_ptrn=s.image_ptrn
								
						if patten_size_match:
							make_pattern.insert()
	


@frappe.whitelist()
def update_po_amount(doc,method):
	doc.order_amount=0
	doc.petty_amount=0
	to_bill_and_received=frappe.db.sql(""" select sum(grand_total) as total from  `tabPurchase Order` where status="To Receive and Bill" """,as_dict=1)
	to_bill_and_received_total=int(to_bill_and_received[0]['total'])
	from erpnext.accounts.utils import get_balance_on
	petty_account=frappe.db.sql("""select name from `tabAccount` where account_type="Cash" and company="NAVYA" and parent_account="1102020000 - Cash on Hand - NAVYA" and root_type="Asset" and account_name="Petty Cash"   """,as_dict=1)
	petty_account_name=petty_account[0]['name']
	account_balance = get_balance_on(petty_account_name)
	doc.db_set("order_amount",to_bill_and_received_total, update_modified=False)
	doc.db_set("petty_amount",int(account_balance), update_modified=False)
	return {
			"value":account_balance,
			"Petty Cash": "Petty cash"
		}




@frappe.whitelist()
def petty_amount():
	from erpnext.accounts.utils import get_balance_on
	petty_account=frappe.db.sql("""select name from `tabAccount` where account_type="Cash" and company="NAVYA" and parent_account="1102020000 - Cash on Hand - NAVYA" and root_type="Asset" and account_name="Petty Cash"   """,as_dict=1)
	petty_account_name=petty_account[0]['name']
	account_balance = get_balance_on(petty_account_name)
	return {
			"value":account_balance,
			"fieldtype": "Currency"	
		}





@frappe.whitelist()
def update_patterns_job(doc,method):
	if doc.item_code and doc.patterns and doc.sheet_no==1:
		job_list=frappe.get_all('Job Card', filters= {"production_item":doc.item_code,"status":["!=","Completed"]},fields=['name'])
		if job_list:
			for job_card in  job_list:
				jc_doc=frappe.get_doc("Job Card",job_card['name'])
				jc_doc.child_patterns=[]
				for pttren  in doc.patterns:
					if  pttren.is_approved==1:
						row =jc_doc.append('child_patterns', {})
						row.created_on=pttren.created_on
						row.is_approved=pttren.is_approved
						row.pattern_attachment=pttren.pattern_attachment
						row.pattern_name=pttren.pattern_name
				jc_doc.save()






@frappe.whitelist()
def sheet_no_validate(doc,method):
	exists_sheet=frappe.get_all('Pattern', filters ={'item_code':doc.item_code,'sheet_no':doc.sheet_no,'workflow_state':["!=","Cancelled"]},fields = ['name'])
	if not doc.get("__islocal") and exists_sheet:
		frappe.throw('Sheet no Already exists for Item')






#project  naming  if from so
@frappe.whitelist()
def so_project_name(doc,method):
	if doc.sales_order:
		doc.set("name",doc.project_name)



@frappe.whitelist()
def make_item_price(doc,method):
	frappe.logger().debug(f"api call make item------------------")
	if doc.workflow_state=="Approved" and doc.with_operations==1 and doc.operations:
		frappe.logger().debug(f"make item price approved-------------")
		op_flag=frappe.db.sql(""" select parent from `tabBOM Operation` where parent="{}" and operation="Hand Embroidery"  """.format(doc.name),as_dict=1)
		if len(op_flag)!=0 and int(doc.total_cost)>10000:
			cost_multiply=doc.total_cost*float(doc.price_multiplier)
		else:
			cost_multiply=doc.total_cost*float(doc.price_multiplier)

		gst=(cost_multiply*12)/100
		import math
		gst_cost=round(math.ceil(gst+cost_multiply),-2)
		check_if_template=frappe.db.sql("""select name from `tabItem` where  item_code="{}" and has_variants=1  """.format(doc.item),as_dict=1)
		price_exists=frappe.get_all('Item Price', filters ={'item_code':doc.item,'bom_name':doc.name},fields = ['name'])
		if not price_exists and len(check_if_template)!=0:
			frappe.logger().debug(f"price exists------------------")
			make_item_price= frappe.get_doc({
				'doctype': 'Item Price',
				'item_code':doc.item,
				"price_list":"Selling",
				"price_list_rate":gst_cost,
				"bom_name":doc.name,
				#"workflow_state":"Approved"
			})
			make_item_price.insert()
			make_item_price.db_set("workflow_state","Approved", update_modified=False)
			get_all_child=frappe.db.sql("""select item_code from `tabItem` where has_variants=0 and variant_of="{}"  """.format(doc.item),as_dict=1)
			if get_all_child and make_item_price.name:
				for  ip in get_all_child:
					prices=frappe.get_all('Item Price', filters ={'item_code':ip['item_code'],'bom_name':doc.name},fields = ['name'])
					print(prices,'prices',ip['item_code'])
					if not prices and frappe.db.exists("Item",ip["item_code"]):
						child_doc= frappe.get_doc({
							'doctype': 'Item Price',
							'item_code':ip['item_code'],
							"price_list":"Selling",
							"price_list_rate":gst_cost,
							"bom_name":doc.name,
						})
						child_doc.insert()
						child_doc.db_set("workflow_state","Approved", update_modified=False)






@frappe.whitelist()
def create_timesheet_from_jc(doc,method):
	frappe.logger().debug(f"testing  ----------")
	if  doc.time_logs and doc.status=="Completed":
		frappe.logger().debug(f"position 1---------- ")
		get_date=frappe.db.sql(""" select cast(from_time as date) as from_date,cast(to_time as date) as to_date  from `tabJob Card Time Log`  where parent="{}" and employee is not null  """.format(doc.name),as_dict=1)
		all_dates=[]
		for dt in get_date:
			if dt['from_date']!=None and dt['to_date']!=None:
				all_dates.append(str(dt['from_date']))
				all_dates.append(str(dt['to_date']))
				frappe.logger().debug(f"position 2---------- ")

		duplicate_remove_date=list(set(all_dates))
		if len(duplicate_remove_date)!=0:
			for dates in duplicate_remove_date:
				frappe.logger().debug(f"position 3---------{type(dates)}")
				frappe.logger().debug(f"position 5550---------{dates}")
				dt_hours=frappe.db.sql(""" select min(from_time) as from_date,max(to_time) as to_date ,sum(time_in_mins)/60.0 as total_hours from `tabJob Card Time Log`  where parent="{}" and cast(to_time as date)="{}" and employee is not null  """.format(doc.name,dates),as_dict=1)
				frappe.logger().debug(f"1dt_hours-----------------  {dt_hours}")
				#time_hours=frappe.db.sql("""  select  sum(time_in_mins)/60.0 as thours from `tabJob Card Time Log` where parent="{}" """.format(doc.name),as_dict=1)
				make_timesheet = frappe.get_doc({
						'doctype': 'Timesheet',
						"job_card":doc.name
				})
				if len(doc.employee)!=0:
					frappe.logger().debug(f"3=================")
					make_timesheet.set("employee",doc.employee[0].employee)
					frappe.logger().debug(f"32222=================")
				frappe.logger().debug(f"qqqqqqqqqqqqqqqqqqqq222================={dt_hours}")
				#frappe.logger().debug(f"2=================")
				if  dt_hours[0]['from_date']!=None and dt_hours[0]['to_date']!=None:
					row=make_timesheet.append('time_logs', {})
					row.activity_type="Job Card"
					frappe.logger().debug(f"0000000000=================")
					row.hours=float(dt_hours[0]['total_hours'])
					frappe.logger().debug(f"dostttsstst=================")
					row.from_time=dt_hours[0]['from_date']
					row.completed=1
					row.to_time=dt_hours[0]['to_date']
				try:
					make_timesheet.insert()
					make_timesheet.submit()
				except  Exception as e:
					#create_timesheets_log(method="submit",jc=ts.job_card,from_time=ts.time_logs[0].from_time,to_time=to_time,error_result=e)
					pass






@frappe.whitelist()
def allow_approved_bom(sales_order=None):
	frappe.db.sql("""UPDATE `tabBOM` SET allow_approve=1  where item  in (select item_code from `tabSales Order Item`  where parent="{}") """.format(sales_order))
	frappe.db.commit()





@frappe.whitelist()
def submit_timesheet_bulk():
	frappe.logger().debug(f"yogins    ----------")
	from frappe.utils import today
	from frappe.utils import now
	to_time_now=now()
	now_split=to_time_now.split(" ")
	time_split=now_split[1].split(":")
	ts_draft=frappe.get_all('Timesheet', filters ={'start_date':today(),'docstatus':0},fields = ['name'])


	#ts_draft=[{'name':'TS-2022-2023-05854'}]
	if len(ts_draft)!=0:
		#print(ts_draft)
		frappe.logger().debug(f"sarukhs--- --{ts_draft} ---------- ")
		for ts in ts_draft:
			ts_doc=frappe.get_doc('Timesheet',ts['name'])
			ts_doc.set("without_source",1)
			check_ts=0
			for td in ts_doc.time_logs:
				ddiff=int(date_diff(str(to_time_now),str(td.from_time)))
				if ddiff>0:
					print()
					continue


				fs9=str(td.from_time).split(" ")
				get_timel=fs9[1].split(":")
				hourl=int(get_timel[0])
				minutel=int(get_timel[1])
				if hourl==13:
					if 44>minutel:
						continue

				td_close=str(to_time_now).split(" ")
				td_closet=td_close[1].split(":")
				if 13>hourl and int(td_closet[0])>13:
					continue

				hours=time_diff_in_hours(to_time_now,td.from_time)
				if td.from_time and 10>int(hours)>0:
					check_ts +=1
					frappe.logger().debug(f"sandeep------{to_time_now}  ---------- ")
					time_name=ts['name']
					frappe.logger().debug(f"manjeet------{time_name}  ---------- ")
					td.set("to_time",to_time_now)
					td.set("completed",1)
					td.set("source_type","scheduled")
					td.set("hours",float(hours))
			if check_ts>0:
				try:
					ts_doc.submit()
					frappe.db.commit()
				except  Exception as e:
					from navya.api_folder.py.logs import create_timesheets_log
					create_timesheets_log(method="submit",from_time=td.from_time,to_time=to_time_now,error_result=e)
					continue
			else:
				create_timesheets_log(method="submit",from_time=td.from_time,to_time=to_time_now,error_result="time is not corect")






@frappe.whitelist()
def timesheet_connection(doc,method):
	if doc.task:
		task_doc=frappe.get_doc("Task",doc.task)
		doc.set("task_name",task_doc.subject)
		task_doc.db_set("timesheet",doc.name, update_modified=False)
		#frappe.db.set_value("Task", doc.task, "timesheet",doc.name)
	if doc.job_card:
		jc=frappe.get_doc("Job Card",doc.job_card)
		jc.db_set("timesheet",doc.name, update_modified=False)
		#frappe.db.set_value("Job Card", doc.job_card, "timesheet",doc.name)
	if doc.drawing:
		#frappe.db.set_value("Drawing", doc.drawing, "timesheet",doc.name)
		dr=frappe.get_doc("Drawing",doc.drawing)
		dr.db_set("timesheet",doc.name, update_modified=False)
	if doc.pattern:
		pt=frappe.get_doc("Pattern",doc.pattern)
		pt.db_set("timesheet",doc.name, update_modified=False)
		#frappe.db.set_value("Pattern",doc.pattern,"timesheet",doc.name)
	if doc.event_name:
		frappe.db.set_value("Events",doc.event_name,"timesheet",doc.name)
	if doc.sample:
		frappe.db.set_value("Sample",doc.sample,"timesheet",doc.name)


@frappe.whitelist()
def check_to_time(doc,method):
	to_time_now=now()
	for time in doc.time_logs:
		if time.to_time==None:
			frappe.throw("टेबल के अंदर TO Time फील्ड है,ये फील्ड खाली नहीं होनी  चाहिए। पहले इसको भरना है,टेबल ओपन करो,तो टाइम फील्ड को click कर के निचे,Today का बटन दिखाई देगा ,नीला रंग का ,उस पे करते ही ,ये फील्ड भर  जाएगी |,तब Timesheet होगा .submit.")
			time.set("to_time",to_time_now)
		#else:
		#	frappe.throw("Missing To Time")




@frappe.whitelist()
def sheet_wise_pt_in_jc(doc,method):
	if doc.get("__islocal"):
		return

	sheet_all=frappe.db.sql(""" select *  from `tabPattern`  where item_code="{}" and workflow_state!="Cancelled"  """.format(doc.production_item),as_dict=1)
	
	if sheet_all:
		#if doc.operation in ["Marking","Stitching","Alteration"] and sheet_all[0]['sheet_no']!=1:
		#	frappe.throw("Defaut pattern not correct")

		#if doc.operation in ["Marking","Stitching","Alteration"] and sheet_all[0]['sheet_no']!=1:
		#	frappe.throw("Defaut pattern not correct")
		for  sheet in  sheet_all:
			if sheet['pattern_image']!=None  and  sheet['sheet_no']==1:
				if doc.operation=="Marking":
					doc.set("pattern_bom",sheet['name'])
					doc.set("sheet_no",sheet['pattern_image'])

				if doc.operation=="Stitching":
					doc.set("pattern_bom",sheet['name'])
					doc.set("sheet_no",sheet['pattern_image'])

				if doc.operation=="Alteration":
					doc.set("sheet_no",sheet['pattern_image'])
					doc.set("pattern_bom",sheet['name'])

			elif sheet['pattern_image']!=None  and  sheet['sheet_no']==2:
				if doc.operation=="Cutting":
					doc.set("pattern_bom",sheet['name'])
					doc.set("sheet_no",sheet['pattern_image'])
				if doc.operation=="Marking":
					doc.set("pattern_bom",sheet['name'])
					doc.set("sheet_no",sheet['pattern_image'])

			elif sheet['pattern_image']!=None  and  sheet['sheet_no']==3:
				if doc.operation=="Stitching":
					doc.set("sheet_no",sheet['pattern_image'])
					doc.set("pattern_bom",sheet['name'])
				if doc.operation=="Alteration":
					doc.set("sheet_no",sheet['pattern_image'])
					doc.set("pattern_bom",sheet['name'])

			elif sheet['pattern_image']!=None  and  sheet['sheet_no']==4:
				if doc.operation=="Block Print":
					doc.set("sheet_no",sheet['pattern_image'])
					doc.set("pattern_bom",sheet['name'])

				if doc.operation=="Hand Embroidery":
					doc.set("sheet_no",sheet['pattern_image'])
					doc.set("pattern_bom",sheet['name'])

				if doc.operation=="Hand Work without Adda":
					doc.set("sheet_no",sheet['pattern_image'])
					doc.set("pattern_bom",sheet['name'])

		doc.db_update()


@frappe.whitelist()
def throw_pop_up_timesheet(doc,method):
	ts_task=frappe.get_all('Timesheet', filters ={'task':doc.task,'docstatus':0},fields = ['name'])
	if len(ts_task)!=0 and doc.doctype=="Timesheet" and doc.without_source==0:
		frappe.throw("Timesheet Already Exists")




@frappe.whitelist()
def validate_before_submit(task=None):
	if task:
		task_completed=frappe.get_all('Task', filters ={'name':task,'status':['not in',["Completed","Cancelled"]]},fields = ['name'])
		if len(task_completed)!=0:
			return 1
		else:
			return 0





@frappe.whitelist()
def submit_task_from_tk(doc,method):
	if doc.timesheet and  doc.doctype=="Task" and  doc.status=="Completed":
		ts=frappe.get_doc("Timesheet",doc.timesheet)
		ts.submit()


@frappe.whitelist()
def rename_job_card_emp(doc,method):
	if len(doc.employee)!=0:
		if doc.employee[0].employee!=None and doc.employee[0].employee!="None":
			doc.set("employees",doc.employee[0].employee)


@frappe.whitelist()
def timesheet_validate_doc(doc,method):
	from frappe import utils
	domain_erp=get_url()
	if doc.employee:
		ts_draft=frappe.get_all('Timesheet', filters ={'employee':doc.employee,'docstatus':0},fields = ['name'])


		if len(ts_draft)!=0 and doc.without_source==0:
			hyper=domain_erp+"/app/timesheet/{}".format(ts_draft[0]['name'])
			msg="आपकी Timesheet पहले से Draft मैं है .<a href='{}'>{}</a> पहले इसको बंद करो..".format(hyper,ts_draft[0]['name'])
			msg_1="\n<h2> ये Step फॉलो करो </h2>"
			msg_2=msg_1+"<ol><li>लिंक पे click करो </li><li>Timesheet sheets वाला टेबल खोलो |</li>To time वाली फील्ड पे click करो ,तो आपके सामने एक बॉक्स खुलेगा ,निचे की साइड,वह निचे आपको एक `Today` वाला बटन दिखेगा उसपे click करो,अब submit कर दो।  </li></ol>"
			frappe.throw(msg+"\n"+msg_2)

@frappe.whitelist()
def create_planner_work(doc,method):
	if doc.planner and doc.scheduled==0:
		for tk in doc.planner:
			make_timer = frappe.get_doc({
                                                'doctype': 'Scheduled Timer',
                                                "employee":tk.employee,
						"hift_type":doc.hift_type,
						"schduled_doctype":tk.source_doctype,
						"posting":doc.scheduled_date
                               })
			if tk.source_doctype=="Task":
				make_timer.set('task',tk.define_work)
			elif tk.source_doctype=="Job Card":
				make_timer.set('job_card',tk.define_work)
			make_timer.insert()

		doc.set("scheduled",1)



@frappe.whitelist()
def set_source_timesheet(doc,method):
	if doc.task:
		doc.set("source_type","Task")

	if doc.maintenance_visit:
		doc.set("source_type","Maintenance Visit")

	if doc.job_card:
		doc.set("source_type","Job Card")
	if doc.pattern:
		doc.set("source_type","Pattern")

	if doc.sample:
		doc.set("source_type","Sample")

	if doc.sales_order:
		doc.set("source_type","Sales Order")

	if doc.event:
		doc.set("source_type","Event")

	if doc.event_name:
		doc.set("source_type","Events")

	if doc.drawing:
		doc.set("source_type","Drawing")





@frappe.whitelist()
def set_shift_type(doc,method):
	schduled_date=frappe.db.sql("""select name from `tabScheduled Planner` where "{}" between from_date and to_date limit 1 """.format(doc.start_date),as_dict=1)
	if len(schduled_date)!=0:
		get_sp=frappe.get_doc("Scheduled Planner",schduled_date[0]['name'])
		emp=[]
		for e in  get_sp.employee:
			emp.append(e.employee)
		frappe.logger().debug(f"jkkkkkkk-------- {emp}")
		if  doc.employee in emp:
			frappe.logger().debug(f"pkkkkkkk----{emp}")
			from frappe import utils
			to_time_now=utils.now()
			split=to_time_now.split(" ")
			get_time_split=split[1].split(":")
			hour=int(get_time_split[0])
			minute=int(get_time_split[1])
			if int(hour)==19 and int(minute)<30:
				frappe.throw("Sorry  7:30 के बाद ही overtime  लगा सकते हो  ")
			if hour>=19:
				doc.db_set("shift_time","overtime", update_modified=False)


@frappe.whitelist()
def not_allow_timesheet(doc,method):
	#from frappe.utils import today
	from frappe.utils import now
	to_time_now=now()
	now_split=to_time_now.split(" ")
	time_split=now_split[1].split(":")
	int_time=int(time_split[0])
	if  int_time  >=7 and doc.shift_time!="overtime":
		frappe.throw("Not allowed after 7")



@frappe.whitelist()
def project_fetch_item(doc,method):
	if doc.variant_of:
		project=frappe.db.sql("""select project from  `tabItem` where name="{}"  """.format(doc.variant_of),as_dict=1)
		if len(project)!=0:
			doc.db_set("project",project[0]['project'], update_modified=False)




@frappe.whitelist()
def  check_to_time_jc(doc,method):
	to_time_now=now()
	for time in doc.time_logs:
		if time.to_time==None:
			frappe.throw("To Time missing")
			#time.set("to_time",to_time_now)




@frappe.whitelist()
def check_to_time_jc_flag(doc,method):
	get_url=frappe.get_doc("Server Info","Server Info")
	if len(doc.employee)!=0:
		doc.set("employeee",doc.employee[0].employee)
	if doc.get("__islocal"):
		return

	if doc.time_logs and len(doc.employee)!=0:
		frappe.logger().debug(f"pppppppppppppppppppppppp ")
		if len(doc.time_logs)>1:
			frappe.logger().debug(f"pppppppppppppppppppppppp {doc.employee[0].employee}")
			flags=frappe.db.sql("""select parent from `tabJob Card Time Log` where parent!="{}" and   to_time is null and from_time is not null  and  employee="{}" and parent in (select name from `tabJob Card` where status!="Completed")  """.format(doc.name,doc.employee[0].employee),as_dict=1)
			frappe.logger().debug(f"pppppppppppppppppppppppp1233  {flags} ")
			if not doc.get("__islocal") and len(flags)!=0:
				#get_url=frappe.get_doc("Server Info","Server Info")
				frappe.throw(_("पहले Job Card Number <a href='{}job-card/{}'>{}</a> को बंद कीजिए").format(get_url.url,flags[0]['parent'],flags[0]["parent"]))
		ts_run=frappe.db.sql("""select  parent from `tabTimesheet Detail` where from_time is not null and to_time is null and parent in (select name from `tabTimesheet` where employee="{}") """.format(doc.employee[0].employee),as_dict=1)
		#if len(ts_run)!=0:
			#frappe.throw(_("पहले Timesheet  <a href='{}timesheet/{}'>{}</a> को बंद कीजिए ").format(get_url.url,ts_run[0]["parent"],ts_run[0]["parent"]))




@frappe.whitelist()
def delete_price_bom(doc,method):
	if doc.workflow_state=="Rejected":
		get_price=frappe.db.sql("""select name from `tabItem Price` where bom_name="{}"   """.format(doc.name),as_dict=1)
		if len(get_price)!=0:
			doc_price=frappe.get_doc("Item Price",get_price[0]['name'])
			doc_price.delete()




@frappe.whitelist()
def fetch_qty_pattern(ptt=None,item=None):
	if item:
		get_group=frappe.db.sql("""select name from `tabItem` where name="{}" and item_group="Fabric"   """.format(item),as_dict=1)
		if len(get_group)!=0:
			get_qty=frappe.db.sql("""select fabric_1,fabric_2 from `tabChild Patterns` where parent="{}"   """.format(ptt),as_dict=1)
			if len(get_qty)!=0:
				if get_qty[0]['fabric_1']!=None:
					return float(get_qty[0]['fabric_1'])


@frappe.whitelist()
def fetch_project_ptt(doc,method):
	if doc.get("__islocal"):
		return
	if doc.item_code and not doc.project:
		docs=frappe.get_doc("Item",doc.item_code)
		doc.set("project",docs.project)
