import frappe
from frappe.model.mapper import get_mapped_doc
from frappe import _, throw
from frappe import utils


@frappe.whitelist()
def make_timesheet(source_name, target_doc=None, ignore_permissions=False):
	def set_missing_values(source, target):
		target.append("time_logs", {
			"hours": source.actual_time,
			"completed": source.status == "Completed",
			"project": source.project,
			"task": source.name,
			"activity_type":"Execution"
		})

	doclist = get_mapped_doc("Task", source_name, {
			"Task": {
				"doctype": "Timesheet"
			}
		}, target_doc, postprocess=set_missing_values, ignore_permissions=ignore_permissions)

	return doclist



@frappe.whitelist()
def make_timesheet_job_card(doc,method):
	#doc=frappe.get_doc("Job Card","PO-JOB02518")
	frappe.logger().debug(f"testing  ----------")
	if  doc.time_logs and doc.status=="Completed" and doc.skip_timesheet==0:
		try:
			for  time in  doc.time_logs:
				if  time.to_time!=None and time.from_time!=None and time.employee!=None:
					make_timesheet = frappe.get_doc({
						 "doctype":"Timesheet",
						"job_card":doc.name,
						"employee":time.employee,


					})
					#if len(doc.employee)!=0:
					#	frappe.logger().debug(f"3=================")
					#	make_timesheet.set("employee",doc.employee[0].employee)
					row=make_timesheet.append('time_logs', {})
					row.activity_type="Job Card"
					frappe.logger().debug(f"0000000000=================")
					row.hours=float(time.time_in_mins/60.0)
					#frappe.logger().debug(f"dostttsstst=================")
					row.from_time=time.from_time
					row.completed=1
					row.to_time=time.to_time
					row.job_card=doc.name
					row.source_type="scheduled"
					make_timesheet.insert()
					make_timesheet.submit()
					#print(float(time.time_in_mins/60.0))
					#print(time.to_time,time.from_time)

		except  Exception as e:
			 pass







@frappe.whitelist()
def timesheet_submit_on_draft(doc,method):
	if doc.doctype=="Task" and  doc.status=="Completed":
		ts_all=frappe.db.sql(""" select name from `tabTimesheet` where task="{}" and docstatus=0 """.format(doc.name),as_dict=1)
		ts_a=frappe.db.sql(""" select parent from `tabTimesheet Detail` where task="{}" and to_time is null """.format(doc.name),as_dict=1)
		all_timesheet=[]
		if len(ts_all)!=0:
			for ts in ts_all:
				all_timesheet.append(ts['name'])
		if len(ts_a)!=0:
			for t in ts_a:
				all_timesheet.append(t['parent'])
		if len(all_timesheet)!=0:
			ts_list=list(set(all_timesheet))
			for  ts_submit in  ts_list:
				ts_doc=frappe.get_doc("Timesheet",ts_submit)
				ts_doc.submit()







@frappe.whitelist()
def make_timesheet_scheduled_timer(doc,method):
	#doc=frappe.get_doc("Job Card","PO-JOB02518")
	frappe.logger().debug(f"testing  ----------")
	if  doc.scheduled and doc.approved_by=="Approved":
		try:
			for  time in  doc.scheduled:
				if  time.to_time!=None and time.from_time!=None:
					make_timesheet = frappe.get_doc({
						 "doctype":"Timesheet",
						"employee":doc.employee


					})
					row=make_timesheet.append('time_logs', {})
					row.activity_type="Execution"
					frappe.logger().debug(f"0000000000=================")
					row.hours=float(time.hours)
					row.scheduled_timer=doc.name
					#frappe.logger().debug(f"dostttsstst=================")
					row.from_time=time.from_time
					row.completed=1
					row.to_time=time.to_time
					if doc.task:
						row.task=doc.task
					if doc.job_card:
						row.job_card=doc.name
					row.source_type="scheduled"
					make_timesheet.insert()
					#make_timesheet.submit()
					#print(float(time.time_in_mins/60.0))
					#print(time.to_time,time.from_time)

		except  Exception as e:
			 pass




@frappe.whitelist()
def check_completed_task_project(doc,method):
	if len(doc.time_logs)!=0:
		project=doc.time_logs[0].project
		task=doc.time_logs[0].task
		if project:
			pro=frappe.get_doc("Project",project)
			if pro.status  in ["Completed","Cancelled"] and "Managing Director" not  in frappe.get_roles(frappe.session.user):
				frappe.throw("Project complete हो चुका है ")
		if task:
			tk=frappe.get_doc("Task",task)
			if tk.status  in ["Completed","Cancelled"] and "Managing Director" not in frappe.get_roles(frappe.session.user):
				frappe.throw("Task complete हो चुका है ")

@frappe.whitelist()
def fetch_item_all_source(doc,method):
	user=frappe.session.user
	user_List=['pawasthy11@gmail.com',"amita@navya.biz"]
	if user in user_List:
		return

	
	if doc.pattern:
		source_doc=frappe.get_doc("Pattern",doc.pattern)
		doc.set("item",source_doc.item_code)

	if doc.sample:
		source_doc=frappe.get_doc("Sample",doc.sample)
		doc.set("item",source_doc.item_code)
	if doc.drawing:
		source_doc=frappe.get_doc("Drawing",doc.drawing)
		doc.set("item",source_doc.item_code)

	if doc.job_card:
		source_doc=frappe.get_doc("Job Card",doc.job_card)
		doc.set("item",source_doc.production_item)
		
	if doc.task:
		source_doc=frappe.get_doc("Task",doc.task)
		if source_doc.without_item==0:
			if not source_doc.item:
				if doc.without_source==0:
					frappe.throw("Sorry Item is required in Task")
			
		if source_doc.item:
			doc.set("item",source_doc.item)








@frappe.whitelist()
def completed_qty_not_zero(doc,method):
	total_qty=frappe.db.sql(""" select  sum(completed_qty) from `tabJob Card Time Log` where parent="{}"  """.format(doc.name),as_dict=1)
	if int(len(total_qty))==0:
		frappe.throw("Completed Qty not be less then one in time logs")




@frappe.whitelist()
def salary_slip_days_validate_12(doc,method):
	today_date=utils.today()
	split_date=today_date.split("-")
	end_date=split_date[0]+"-"+split_date[1]+"-"+"12"
	start_date=split_date[0]+"-"+split_date[1]+"-"+"08"
	data=frappe.db.sql("""select name from `tabTimesheet` where employee="{}" and start_date between "{}" and "{}" """.format(doc.employee, start_date,end_date),as_dict=1 )
	if len(data) <5:
		frappe.throw("You have not completed 12 days of this month..")






@frappe.whitelist()
def completed_qty_jc(doc,method):
	#frappe.throw("aaa")
	if doc.total_completed_qty==0:
		#frappe.throw("aa")
		for idx in doc.time_logs:
			if len(doc.time_logs)==idx.idx and not idx.to_time:
				frappe.throw("Check last row of time logs Table")
			if len(doc.time_logs)==idx.idx:
				idx.db_set("completed_qty",doc.for_quantity, update_modified=False)
				#doc.set("status","Completed")
				doc.db_set("status","Completed", update_modified=False)
				wo=frappe.get_doc("Work Order",doc.work_order)
				for i in  wo.operations:
					if doc.operation==i.operation:
						i.db_set("completed_qty",doc.for_quantity, update_modified=False)

		doc.set("total_completed_qty",doc.for_quantity)
