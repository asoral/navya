import frappe
from frappe.model.mapper import get_mapped_doc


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
	if doc.job_card==None and doc.task and not super_role:
		tk=frappe.db.sql("""select name,to_continue,is_urgent from `tabTask` where name="{}"    """.format(doc.task),as_dict=1)
		if len(tk)!=0:
			if tk[0]['is_urgent']==0:
				if tk[0]['to_continue']==0:
					frappe.throw("ये जरुरी Task  नहीं है ")





@frappe.whitelist()
def check_source_type(doc,method):
	logged_user=frappe.get_roles(frappe.session.user)
	admin_roles=['Administrator','Managing Director','Amintegral item manager']
	logged_user_dict,admin_roles_dict=set(logged_user),set(admin_roles)
	super_role=list(admin_roles_dict.intersection(logged_user_dict))
	if not super_role and doc.maintenance_visit==None and  doc.task==None and doc.event_name==None and  doc.event==None and doc.job_card==None and  doc.sales_order==None and doc.pattern==None and doc.photos_shoot==None:
		frappe.throw("कोई भी Source Type  नहीं है ")





@frappe.whitelist()
def submit_timesheet_friday():
	import datetime
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	if t_day=="Friday":
		ts=frappe.db.sql("""select name,employee from `tabTimesheet` where docstatus=0 """,as_dict=1)
		if len(ts)!=0:
			for  i in  ts:
				emp=frappe.db.sql("""select  name from `tabEmployee` where religion="Muslim" and name="{}"  """.format(i['employee']),as_dict=1)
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
