from __future__ import unicode_literals
import frappe
import datetime
import json
from frappe import utils
from frappe import _, bold
from frappe.model.mapper import get_mapped_doc
from frappe.model.document import Document
from frappe.utils import (flt, cint, time_diff_in_hours, get_datetime, getdate,
	get_time, add_to_date, time_diff, add_days, get_datetime_str, get_link_to_form, time_diff_in_seconds)




@frappe.whitelist()
def create_timesheets_log(error_result=None,from_time=None,to_time=None,jc=None,method=None,ts_name=None,Error=None,overlap=None):
	user=frappe.session.user
	emp=frappe.db.sql("""select name from `tabEmployee` where user_id="{}" and status="Active" """.format(user),as_dict=1)
	if len(emp)!=0:
		docs={"doctype":"Timesheet Logs","from_time":from_time,"to_time":to_time,"employee":emp[0]['name'],"methods":method,"error_result":error_result}
		if jc:
			docs['job_card']=jc
			docs['source']="Job Card"
		if ts_name:
			docs['timesheet']=ts_name
		if overlap:
			docs['overlap']=overlap
		doc=frappe.get_doc(docs)
		doc.insert()



	else:
		frappe.throw("Employee is not Active")

	