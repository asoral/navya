import frappe
import datetime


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
