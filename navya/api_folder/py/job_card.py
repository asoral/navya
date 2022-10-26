import frappe
import datetime
from frappe import utils
from frappe.model.mapper import get_mapped_doc
import json
from frappe.utils import add_days, getdate, formatdate, get_first_day, date_diff,time_diff

@frappe.whitelist()
def stitching_jc_flag(doc,method):
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	if len(doc.time_logs)>1 and doc.operation=="Stitching":
		from_time=str(doc.time_logs[-1].from_time)
		time_split=from_time.split(" ")
		get_time=time_split[1].split(":")
		sum_t=int(get_time[0])+int(get_time[1])
		if sum_t <48 and doc.to_continue==0:
			if doc.operation=="Stitching" and t_day!="Sunday":
				frappe.throw("Stitching 7:30 के बाद  शुरुआत कर सकते  हो .")




@frappe.whitelist()
def craete_timesheet_jc(doc,method):
	if doc.get("__islocal"):
		return
	old_docs=doc.get_doc_before_save()
	old_logs=old_docs.time_logs
	new_logs=doc.time_logs
	now_time=utils.now()
	check_to_logs=[]
	if new_logs[-1].to_time==None and new_logs[-1].employee!=None:
			frappe.logger("my").debug(f"check888888888888888")
			check_to_logs.append("hey")
			ts=frappe.db.sql("""select name from `tabTimesheet` where job_card="{}" and docstatus=0 and employee="{}"  """.format(doc.name,new_logs[-1].employee),as_dict=1)
			if len(ts)!=0:
				ts_doc=frappe.get_doc("Timesheet",ts[0]['name'])
				for j in ts.time_logs:
					row=ts_doc.append("time_logs",{})
					if j.from_time!=None:
						row.to_time=now_time
						row.completed=1
						df=str(time_diff(j.to_time,j.from_time))
						df_split=df.split(":")
						df_hr=df_split[0]+"."+df_split[1]
						hrs=float(df_hr)
						row.hours=hrs
				ts_doc.submit()
				#frappe.db.commit()

	if new_logs[-1].from_time!=None and  new_logs[-1].to_time==None:
		frappe.logger("my").debug(f"check loggerssssssssssss")
		emp=new_logs[-1].employee
		if emp:
			df={"doctype":"Timesheet", "employee":emp,"start_date":utils.today(),"end_date":utils.today(),"job_card":doc.name}
			tin=frappe.get_doc(df)
			row=tin.append("time_logs",{})
			row.from_time=now_time
			row.activity_type="Job Card"
			tin.insert()
			frappe.db.commit()







@frappe.whitelist()
def make_issue_jc(source_name, target_doc=None):
	target_doc = get_mapped_doc("Job Card", source_name,
                {"Job Card": {
                        "doctype": "Issue",
                                        "field_map": {
                                        "name":"job_card"
                        },


	}}, target_doc)

	return target_doc
