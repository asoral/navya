import frappe


@frappe.whitelist()
def completed_job_Card(jc=None):
	if jc:
		jcdoc=frappe.get_doc("Job Card",jc)
		for i in jcdoc.time_logs:
			if len(jcdoc.time_logs)==i.idx:
				i.db_set("completed_qty",jcdoc.for_quantity, update_modified=False)
				wk=frappe.get_doc("Work Order",jcdoc.work_order)
				for j in wk.operations:
					if jcdoc.operation==j.operation:
						j.db_set("completed_qty",jcdoc.for_quantity, update_modified=False)


		jcdoc.db_set("total_completed_qty",jcdoc.for_quantity, update_modified=False)
		jcdoc.db_set("status","Completed", update_modified=False)
		frappe.db.commit()



@frappe.whitelist()
def word_order_completed(wc=None):
	if wc:
		wcd=frappe.get_doc("Work Order",wc)
		for i in wcd.operations:
			j=frappe.db.sql("""select name from `tabJob Card` where work_order="{}" and operation="{}"  """.format(wcd.name,i.operation),as_dict=1)
			if len(j)!=0:
				jc=frappe.get_doc("Job Card",j[0]['name'])
				tg=jc.time_logs
				if len(tg)!=0:
					for k in  tg:
						if len(tg)==k.idx:
							k.db_set("completed_qty",jc.for_quantity, update_modified=False)

					for j in wcd.operations:
						if jc.operation==j.operation:
							j.db_set("completed_qty",jc.for_quantity, update_modified=False)

				else:
					p=str(jc.posting_date)
					f=p+" "+"09:04:00"
					t=p+" "+"09:08:00"
					emp=jc.employee[0].employee
					tb=[{"from_time":f,"to_time":t,"completed_qty":jc.for_quantity}]	
					jc.set("time_logs",tb)
					jc.save()
					jc.submit()			

				jc.db_set("total_completed_qty",jc.for_quantity, update_modified=False)
				jc.db_set("status","Completed", update_modified=False)
				frappe.db.commit()






@frappe.whitelist()
def completed_job_Cardisy(jc=None):
	print(jc)
	return 
	check_type=type(jc)
	if check_type!="list":

		if jc:
			jcdoc=frappe.get_doc("Job Card",jc)
			for i in jcdoc.time_logs:
				if len(jcdoc.time_logs)==i.idx:
					i.db_set("completed_qty",jcdoc.for_quantity, update_modified=False)
					wk=frappe.get_doc("Work Order",jcdoc.work_order)
					for j in wk.operations:
						if jcdoc.operation==j.operation:
							j.db_set("completed_qty",jcdoc.for_quantity, update_modified=False)


			jcdoc.db_set("total_completed_qty",jcdoc.for_quantity, update_modified=False)
			jcdoc.db_set("status","Completed", update_modified=False)
			frappe.db.commit()


	if check_type=="list":
		if jc:
			for k in jc:
				jcdoc=frappe.get_doc("Job Card",k)
				if len(jcdoc.time_logs)!=0:
					for i in jcdoc.time_logs:
						if len(jcdoc.time_logs)==i.idx:
							i.db_set("completed_qty",jcdoc.for_quantity, update_modified=False)
							wk=frappe.get_doc("Work Order",jcdoc.work_order)
							for j in wk.operations:
								if jcdoc.operation==j.operation:
									j.db_set("completed_qty",jcdoc.for_quantity, update_modified=False)
				else:
					p=str(jcdoc.posting_date)
					f=p+" "+"09:04:00"
					t=p+" "+"09:08:00"
					emp=jcdoc.employee[0].employee
					tb=[{"from_time":f,"to_time":t,"completed_qty":jcdoc.for_quantity}]
					jcdoc.set("time_logs",tb)
					jcdoc.save()


				jcdoc.db_set("total_completed_qty",jcdoc.for_quantity, update_modified=False)
				jcdoc.db_set("status","Completed", update_modified=False)
				frappe.db.commit()




@frappe.whitelist()
def delete_test_data(email=None):
	doc_list=["Item","BOM","Sales Order","Project","Work Order","Sales Invoice",
	"Purchase Receipt","Purchase Order","Purchase Invoice","Opportunity","Payment Entry","Payment Request","GL Entry",
	"Stock Entry","Stock Ledger Entry","Bin","Quotation","Delivery Note","Delivery Trip","Supplier Quotation","Photos Shoot"]
	if email:
		for i in doc_list:
			frappe.db.sql(""" DELETE FROM `tab{}` WHERE owner="{}"  """.format(i,email))

		frappe.db.commit()



@frappe.whitelist()
def delete_draft_ts(doc,method):
	ts=frappe.db.sql(""" select parent from `tabTimesheet Detail` where from_time is null and docstatus=0  """,as_dict=1)
	if len(ts)!=0:
		for i in ts:
			#tm=frappe.get_doc("Timesheet",i['parent'])
			frappe.db.delete('Timesheet',i['parent'])




@frappe.whitelist()
def create_copy_task_template(doc,method):
	if doc.copy_task==1:
		get_temp=frappe.get_doc('Project Template',doc.project_template)
		if len(get_temp.tasks)!=0:
			#for i in  get_temp.tasks:
			tk={"doctype":"Task", "project":doc.name,"subject":"No Task"}
			tasks=frappe.get_doc(tk)
			tasks.insert()
		doc.db_set("copy_task",0, update_modified=False)

	if doc.is_urgent==1:
		task_list=frappe.db.sql("""select  name from `tabTask` where project="{}"   """.format(doc.name),as_dict=1)
		if len(task_list)!=0:
			for  j in task_list:
				tks=frappe.get_doc("Task",j['name'])
				#tks.db_set("is_urgent",1, update_modified=False)
		
