import frappe
from frappe.model.mapper import get_mapped_doc
from frappe import utils
from frappe.utils import time_diff,now,today,time_diff_in_hours

@frappe.whitelist()
def check_from_time_ts(doc,method):
	pass
	#if doc.time_logs:
	#	if doc.time_logs[0].from_time=!=None:
	#		check=frappe.db.sql(""" select parent from `tabTimesheet Detail` where  from_time="{}" between   """)





@frappe.whitelist()
def check_urgent_task(doc,method):
	logged_user=frappe.get_roles(frappe.session.user)
	admin_roles=['Administrator','Managing Director','Amintegral item manager']
	logged_user_dict,admin_roles_dict=set(logged_user),set(admin_roles)
	super_role=list(admin_roles_dict.intersection(logged_user_dict))
	return
	if doc.job_card==None and doc.task and doc.without_source==0:
		tk=frappe.db.sql("""select name,to_continue,is_urgent from `tabTask` where name="{}"    """.format(doc.task),as_dict=1)
		if len(tk)!=0:
			if tk[0]['is_urgent']==0:
				if tk[0]['to_continue']==0:
					frappe.throw("ये जरुरी Task  नहीं है ")





@frappe.whitelist()
def check_source_type(doc,method):
	logged_user=frappe.get_roles(frappe.session.user)
	#admin_roles=['Administrator','Managing Director','Amintegral item manager']
	admin_roles=["task"]
	logged_user_dict,admin_roles_dict=set(logged_user),set(admin_roles)
	super_role=list(admin_roles_dict.intersection(logged_user_dict))
	if doc.developer_forum==None and doc.sample==None and doc.drawing==None and doc.without_source==0 and doc.maintenance_visit==None and  doc.task==None and doc.event_name==None and  doc.event==None and doc.job_card==None and  doc.sales_order==None and doc.pattern==None and doc.photos_shoot==None:
		frappe.throw("कोई भी Source Type  नहीं है ")



@frappe.whitelist()
def item_required_ts(doc,method):
	if doc.task:
		tk=frappe.db.sql("""select name from `tabTask` where name="{}" and is_template=1 """.format(doc.task),as_dict=1)
		if len(tk)!=0:
			return

	tk_item=frappe.db.sql("""select name from `tabTask` where name="{}" and without_item=1 or item is null  """.format(doc.task),as_dict=1)
	if not doc.item and doc.without_source==0 and len(tk_item)==0:
		frappe.throw("आइटम नहीं है आपके Timesheet में।")



@frappe.whitelist()
def submit_timesheet_friday():
	import datetime
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	if t_day=="Friday":
		ts=frappe.db.sql("""select name,employee from `tabTimesheet` where docstatus=0 """,as_dict=1)
		if len(ts)!=0:
			for  i in  ts:
				emp=frappe.db.sql("""select  name from `tabEmployee` where off_weekday="namazi" and name="{}"  """.format(i['employee']),as_dict=1)
				if len(emp)!=0:
					tdoc=frappe.get_doc("Timesheet",i['name'])
					tdoc.submit()







@frappe.whitelist()
def make_ts_events(source_name, target_doc=None):

	target_doc = get_mapped_doc("Events", source_name,
                {"Events": {
                        "doctype": "Timesheet",
                                "field_map": {
                                "event_name": "event_name"

                         }


	}}, target_doc)
	return target_doc







@frappe.whitelist()
def missing_time_slot(doc,method):
	duty_time=[9,10,11,12,13,14,15,16,17,18,19,20,21,22]
	from_time=doc.time_logs[0].from_time
	to_time=doc.time_logs[0].to_time
	f_two=from_time.split(" ")
	t_to=to_time.split(" ")
	f_date=f_two[0]
	t_date=t_to[0]
	f_time=f_two[1].split(":")
	t_time=t_to[1].split(":")
	f_min=int(f_time[1])
	t_min=int(t_time[1])
	f_hr=int(f_time[0])
	t_hr=int(t_time[0])
	f_idx=duty_time.index(f_hr)
	t_idx=duty_time.index(t_hr)
	miss_from=duty_time[:f_idx]
	miss_to=duty_time[:t_idx]
	if len(miss_from)>1:
		f_min_sub=f_min-2
		from_time_add=f_date+" "+str(f_min_sub)+":"+"01"+":"+"00"




@frappe.whitelist()
def  validate_overtime(doc,method):
	to_time_now=now()
	split=to_time_now.split(" ")
	get_time_split=split[1].split(":")
	hour=int(get_time_split[0])
	minute=int(get_time_split[1])
	import datetime
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	if t_day=="Sunday":
		checkovertime(doc.employee,doc.start_date)

	else:
		if hour==19 and  minute>28:
			checkovertime(doc.employee,doc.start_date)
		if  hour >19 :
			checkovertime(doc.employee,doc.start_date)






@frappe.whitelist()
def checkovertime(employee=None,start_date=None):
	if employee and start_date:
		schduled_date=frappe.db.sql("""select name from `tabScheduled Planner` where "{}" between from_date and to_date limit 1 """.format(start_date),as_dict=1)
		if len(schduled_date)!=0:
			get_sp=frappe.get_doc("Scheduled Planner",schduled_date[0]['name'])
			emp=[]
			for e in  get_sp.employee:
				emp.append(e.employee)

			frappe.logger().debug(f"jkkkkkkk-------- {emp}")
			if  employee not in emp:
				frappe.throw("Overtime आपको  आज लगाने की अनुमति नहीं है ")

		else:
			frappe.throw("Overtime आपको  आज लगाने की अनुमति नहीं है ")





@frappe.whitelist()
def only_make_template_ts(doc,method):
	#user=frappe.db.get_value("User",{"name":frappe.session.user},"email")
	if doc.employee=="HR-EMP-00017":
		if not doc.item:
			frappe.throw("Item required for Timesheet")
		if doc.item:
			tm=frappe.db.sql("""select name from `tabItem` where name="{}"  and has_variants=1 and variant_of is null  """.format(doc.item),as_dict=1)
			if len(tm)==0:
				frappe.throw("Choose only template Item")





@frappe.whitelist()
def get_item_sorces(doc,method):
	if doc.maintenance_visit:
		get_item=frappe.db.sql("""select item_code from `tabMaintenance Visit Purpose` where parent="{}" limit 1 """.format(doc.maintenance_visit),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])

	if doc.pattern:
		get_item=frappe.db.sql("""select item_code from `tabPattern` where name="{}" limit 1 """.format(doc.pattern),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])

	if doc.sample:
		get_item=frappe.db.sql("""select item_code from `tabSample` where name="{}" limit 1 """.format(doc.sample),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])

	if doc.drawing:
		get_item=frappe.db.sql("""select item_code from `tabDrawing` where name="{}" limit 1 """.format(doc.drawing),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])




@frappe.whitelist()
def today_day(doc,method):
	import datetime
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	doc.set("today_day",t_day)





@frappe.whitelist()
def set_from_time_slot(doc,method):
	from frappe import utils
	nows=str(utils.now())
	n_split=nows.split(" ")
	n_time=n_split[1]
	n_split_time=n_time.split(":")
	n_hr=int(n_split_time[0])
	last_ts=frappe.db.sql("""select name from `tabTimesheet` where employee="{}" and docstatus=1 and start_date="{}"   ORDER BY creation DESC limit 1""".format(doc.employee,utils.today()),as_dict=1)
	#print(last_ts,29)
	if len(last_ts)!=0:
		dc=frappe.get_doc("Timesheet",last_ts[0]['name'])
		times=str(dc.time_logs[0].to_time)
		print(dc.name,"yims")
		s_times=times.split(" ")
		tsplit=s_times[1].split(":")
		hours=int(tsplit[0])
		min=int(tsplit[1])+2
		if min>56:
			return
		dt=s_times[0]
		print(times,36)
		if hours!=13:
			if n_hr>13 and hours<13:
				print()
			else:
				custom_ft=dt+" "+str(hours)+":"+str(min)+":"+"00"
				print(custom_ft,"38")
				for i in doc.time_logs:
					i.db_set("from_time",custom_ft, update_modified=False)




@frappe.whitelist()
def lunch_time_not_add(doc,method):
	from frappe import utils
	times=utils.now()
	s_times=times.split(" ")
	tsplit=s_times[1].split(":")
	hours=int(tsplit[0])
	min=int(tsplit[1])+1
	if hours==13 and min>35:
		frappe.throw("Lunch Time not include in Timesheet")


@frappe.whitelist()
def set_to_time_none_before_insert(doc,method):
	if doc.time_logs and doc.without_source==0:
		tnow=utils.now()
		for i in doc.time_logs:
			i.db_set("to_time",None, update_modified=False)
			i.db_set("from_time",tnow, update_modified=False)
			i.db_set("completed",0, update_modified=False)
			i.db_set("hours",0, update_modified=False)
			
		doc.db_set("total_hours",0, update_modified=False)


@frappe.whitelist()
def set_to_time_none_before_submit(doc,method):
	if doc.time_logs and doc.without_source==0:
		tnow=utils.now()
		for i in doc.time_logs:
			hours=float(time_diff_in_hours(tnow,i.from_time))
			# if hours<0:
			# 	doc.delete()
			# 	return
			# if hours<10:
			# 	doc.delete()
			# 	return
				
			i.db_set("to_time",tnow, update_modified=False)
			i.db_set("hours",hours, update_modified=False)
			