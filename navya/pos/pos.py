import frappe
import json



@frappe.whitelist()
def save_measurements(ms=None,customer=None,silhouette=None):
	frappe.logger("my").debug(f"att_to_add.... {ms}")
	frappe.logger("my").debug(f"att_to_addddd.... {type(ms)}")
	frappe.logger("my").debug(f"att_to_add.... {customer}")
	tb=json.loads(ms)
	frappe.logger("my").debug(f"att_to_add222222.... {tb}")
	if not customer:
		frappe.throw("Please Select Customer")

	if tb:
		if frappe.db.exists("Customer",customer):
			cus=frappe.get_doc("Customer",customer)
			cus.measurement=[]
			cus.silhouette=silhouette
			remove_zero_ms=[]
			do_commit=[]
			for i in tb:
				m=list(i.keys())
				if "parameter" in  m:
					if "round" in m and "label" in m:
						if int(i['round'])!=0 or int(i['label'])!=0:
							frappe.logger("my").debug("att_777777777....")
							row=cus.append("measurement",{})
							row.parameter=i['parameter']
							row.round=i['round']
							row.label=i['label']
							#---------------
							#pm=frappe.db.sql("""select parent from `tabMeasurements Type` where parameter="{}" and parent="{}"  """.format(i['parameter'],customer),as_dict=1)
							#if len(pm)!=0:
							#	do_commit.append("2")
							#	if int(i['round'])!=0 and  int(i['level'])==0:
							#		frappe.db.sql("""update `tabMeasurements Type` set round="{}" where parent="{}" and parameter="{}" """.format(i['round'],customer,i['parameter']))
							#	if int(i['round'])==0 and int(['level'])!=0:
							#		frappe.db.sql("""update `tabMeasurements Type` set label="{}"  where parent="{}" and parameter="{}"  """.format(i['level'],customer,i['parameter'])) 
							#	if int(i['round'])!=0 and  int(i['level'])!=0:
							#		frappe.db.sql("""update `tabMeasurements Type` set round="{}" ,label="{}"  where parent="{}" and parameter="{}" """.format(i['round'],i['level'],customer,i['parameter']) )
							#else:
							#	row=cus.append("measurement",{})
							#	row.parameter=i['parameter']
							#	row.round=i['round']
							#	row.label=i['level']


			cus.save(ignore_permissions=True)
			#if len(do_commit)!=0:
				#frappe.db.commit()

		else:
			frappe.throw("Please Create Customer First")

	else:
		frappe.throw("Please Select Measurement Details")
