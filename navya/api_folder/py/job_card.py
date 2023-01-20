import frappe
import datetime
from frappe import utils
from frappe.model.mapper import get_mapped_doc
import json
from frappe.utils import add_days, getdate, formatdate, get_first_day, date_diff,time_diff
#from erpnext.manufacturing.doctype.job_card.job_card import get_job_details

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


@frappe.whitelist()
def set_sequence_color(doc,method):
	if method=="before_submit" and doc.color:
		doc.set('color',None)
	if doc.work_order:
		wk=frappe.get_doc("Work Order",doc.work_order)
		for i in wk.operations:
			if method=="before_submit":
				if i.completed_qty==0 and i.operation!=doc.operation:
					print(i.operation,1111111111)
					get_op=frappe.db.sql("""select name from `tabJob Card` where operation="{}" and work_order="{}"  """.format(i.operation,doc.work_order),as_dict=1)
					if len(get_op)!=0:
						print('9777777777',get_op[0]['name'])
						jc=frappe.get_doc('Job Card',get_op[0]['name'])
						jc.db_set("color","#ECAD4B", update_modified=False)
						jc.db_update()
						#frappe.db.commit()
						break
			else:
				print(i.operation,"after")
				if i.completed_qty==0:
					get_op=frappe.db.sql("""select name from `tabJob Card` where operation="{}" and work_order="{}"  """.format(i.operation,doc.work_order),as_dict=1)
					if len(get_op)!=0:
						print('9777777777',get_op[0]['name'])
						jc=frappe.get_doc('Job Card',get_op[0]['name'])
						jc.db_set("color","#ECAD4B", update_modified=False)
						jc.db_update()
						#frappe.db.commit()
						break





@frappe.whitelist()
def get_job_details(start, end, filters=None):
	#frappe.throw("color")
	events = []

	event_color = {
		"Completed": "#cdf5a6",
		"Material Transferred": "#ffdd9e",
		"Work In Progress": "#D3D3D3",
	}

	from frappe.desk.reportview import get_filters_cond

	conditions = get_filters_cond("Job Card", filters, [])

	job_cards = frappe.db.sql(
		""" SELECT `tabJob Card`.name,`tabJob Card`.customer_name,`tabJob Card`.item_name, `tabJob Card`.work_order,`tabJob Card`.color
                        ,CONCAT_WS('\n',`tabJob Card`.customer_name,`tabJob Card`.item_name,`tabJob Card`.operation,`tabJob Card`.delivery_date) as subject,
			`tabJob Card`.status, ifnull(`tabJob Card`.remarks, ''),
			min(`tabJob Card Time Log`.from_time) as from_time,
			max(`tabJob Card Time Log`.to_time) as to_time
		FROM `tabJob Card` , `tabJob Card Time Log`
		WHERE
			`tabJob Card`.name = `tabJob Card Time Log`.parent {0}
			group by `tabJob Card`.name""".format(
			conditions
		),
		as_dict=1,
	)


	for d in job_cards:
		subject_data = []
		for field in ["name", "work_order", "remarks"]:
			if not d.get(field):
				continue

			subject_data.append(d.get(field))

		color = event_color.get(d.status)
		job_card_data = {
			"from_time": d.from_time,
			"to_time": d.to_time,
			"name": d.name,
			"subject": "\n".join(subject_data),
		}
		if not d.color:
			job_card_data['color']=color if color else "#89bcde"
		else:
			job_card_data['color']=d.color
		print(job_card_data,1111111111111111111555555555555555)

		events.append(job_card_data)

	return events



@frappe.whitelist()
def set_record_po(doc,method):
	if doc.jc_order:
		if doc.items:
			for i in doc.items:
				i.db_set("sales_order",doc.jc_order, update_modified=False)
	# if doc.so_customer:
	# 	if frappe.db.exists("Customer",doc.so_customer):
	# 		cus=frappe.get_doc("Customer",doc.so_customer)
	# 		cus.db_set("purchase_order",doc.name, update_modified=False)


#fetch from purchase order
@frappe.whitelist()
def fetch_jc_so(doc,method):
	if doc.items:
		po=doc.items[0].purchase_order
		docpo=frappe.get_doc("Purchase Order",po)
		if docpo.job_card:
			doc.set("jc_no",docpo.job_card)
		if docpo.so_customer:
			doc.set("jc_customer",docpo.so_customer)
		if docpo.jc_order and doc.doctype=="Purchase Invoice":
			doc.set("jc_so",docpo.jc_order)
		if docpo.jc_order and doc.doctype=="Purchase Receipt":
			doc.set("jc_order",docpo.jc_order)

