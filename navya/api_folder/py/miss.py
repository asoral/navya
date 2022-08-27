import frappe
from frappe.utils import add_days, getdate, formatdate, get_first_day, date_diff,time_diff

@frappe.whitelist()
def check_slot_time(doc,method):
	totl=frappe.db.sql("""select sum(total_hours) as hrs from `tabTimesheet` where employee="{}" and start_date="{}" """.format(doc.employee,doc.posting),as_dict=1)
	if totl[0]['hrs']!=None:
		if int(totl[0]['hrs']) < 9:
			total_actual=round(9.0-totl[0]['hrs'],2)
			y_miss=round(9.0-doc.miss_hours,2)
			ta=str(total_actual)
			ya=str(y_miss)+"."+str(doc.minute)
			frappe.logger().debug(f"ppppppppppppppppppppppta {ta}")
			frappe.logger("my").debug(f"ppppppppppppppppppppppppya {ya}")
			if int(total_actual)==int(y_miss):
				doc.db_set("verified",1, update_modified=False)
			doc.db_set("total_remain",ta, update_modified=False)
			doc.db_set("yours_miss",ya, update_modified=False)


@frappe.whitelist()
def automate_timesheet():
	from frappe import utils
	t_day=utils.today()
	t_day='2022-08-09'
	emp=[]
	name=[]
	emps=frappe.db.sql("""select employee,name from `tabTimesheet` where start_date="{}" and docstatus=1  """.format(t_day),as_dict=1)
	if len(emps)!=0:
		for j in  emps:
			emp.append(j['employee'])

	if emp:
		for i in  emp:
			all_from_time=[]
			all_to_time=[]
			from_time_digit=[]
			to_time_digit=[]
			ts=frappe.db.sql("""select  name from `tabTimesheet` where employee="{}" and start_date="{}" and docstatus=1 """.format(i,t_day),as_dict=1)
			for t in ts:
				tl=frappe.db.sql("""select from_time,to_time from `tabTimesheet Detail` where parent="{}"  """.format(t['name']),as_dict=1)
				from_time=str(tl[0]['from_time']).split(" ")
				to_time=str(tl[0]['to_time']).split(" ")
				f_time=from_time[1].split(":")
				if int(f_time[1])!=0:
					if int(f_time[1])>9:
						f_time_m=int(f_time[1])-2
					else:
						f_time_m="0"+str(int(f_time[1])-2)				
				else:
					f_time_m="00"
				#f_str=f_time[0]+":"+f_time
				all_from_time.append(str(f_time[0])+":"+str(f_time_m)+":"+"00")
				t_time=to_time[1].split(":")
				if int(t_time[1])!=0:
					if int(t_time[1])<55:
						if int(t_time[1])>9:
							t_time_m=int(t_time[1])+2
						else:
							t_time_m="0"+str(int(t_time[1])+2)
					else:
						t_time_m="00"

				else:
					t_time_m="00"

				all_to_time.append(str(t_time[0])+":"+str(t_time_m)+":"+"00")
				fd=from_time[1].split(":")
				ft=to_time=to_time[1].split(":")
				from_time_digit.append(fd[0])
				to_time_digit.append(ft[0])

			sort_end=sorted(all_from_time)
			sort_start=sorted(all_to_time)
			sort_end_digit=sorted(from_time_digit)
			sort_start_digit=sorted(to_time_digit)
			print(sort_end,"sort end")
			print(sort_start,"sort start")
			print(sort_end_digit,"sort end digit")
			print(sort_start_digit,"sort_start_digt")

			if len(sort_end_digit)==1 and  len(sort_start_digit)==1:
				if int(sort_start_digit[0])<14:
					from_time_final=[]
					if int(sort_start_digit[0])!=13:
						d={}
						d['employee']=i
						d['from_time']=t_day+" "+sort_start[0]
						d['to_time']=t_day+" "+"13:30:00"
						from_time_final.append(d)
						d1={}
						d1['employee']=i
						d1['from_time']=t_day+" "+"14:00:00"
						d1['to_time']=t_day+" "+"19:30:00"
					else:
						d={}
						d['from_time']=t_day+" "+"14:00:00"
						d['to_time']=t_day+" "+"19:30:00"
						from_time_final.append(d)



					from_time_finals=[dict(t) for t in {tuple(d.items()) for d in from_time_final}]
					for g in from_time_finals:
						df={"doctype":"Timesheet", "employee":i,"start_date":t_day,"end_date":t_day,"missing":1}
						tin=frappe.get_doc(df)
						row=tin.append("time_logs",{})
						row.from_time=g['from_time']
						row.to_time=g['to_time']
						diff=str(time_diff(g['to_time'],g['from_time']))
						diffs=diff.split(":")
						h_str=float(diffs[0]+"."+diffs[1])
						row.hours=h_str
						tin.insert()
						frappe.db.commit()

				if int(sort_start_digit[0])>13:
					from_time_final=[]
					if int(sort_start_digit[0]) not in [19,20,21,22]:
						d={}
						d['employee']=i
						d['from_time']=t_day+" "+sort_start[0]
						d['to_time']=t_day+" "+"19:30:00"
						from_time_final.append(d)



					from_time_finals=[dict(t) for t in {tuple(d.items()) for d in from_time_final}]
					for g in from_time_finals:
						df={"doctype":"Timesheet", "employee":i,"start_date":t_day,"end_date":t_day,"missing":1}
						tin=frappe.get_doc(df)
						row=tin.append("time_logs",{})
						row.from_time=g['from_time']
						row.to_time=g['to_time']
						diff=str(time_diff(g['to_time'],g['from_time']))
						diffs=diff.split(":")
						h_str=float(diffs[0]+"."+diffs[1])
						row.hours=h_str
						print(df,"df 1")
						print(g,"g 1")
						tin.insert()
						frappe.db.commit()

			if len(sort_end_digit)==2 and len(sort_start_digit)==2:
				from_time_final=[]
				if int(sort_start_digit[0])<14:
					if int(sort_start_digit[0])!=13:
						d={}
						d['from_time']=t_day+" "+sort_start[0]
						d['to_time']=t_day+" "+"13:30:00"
						from_time_final.append(d)
				if int(sort_start_digit[1])>13 and int(sort_start_digit[1]) not in [14,19,20,21,22]:
					d={}
					d['from_time']=t_day+" "+sort_start[1]
					d['to_time']=t_day+" "+"19:30:00"
					from_time_final.append(d)
				if int(sort_start_digit[1])<14:
					d={}
					d['from_time']=t_day+" "+"14:00:00"
					d['to_time']=t_day+" "+"19:30:00"
					from_time_final.append(d)


				from_time_finals=[dict(t) for t in {tuple(d.items()) for d in from_time_final}]
				for g in from_time_finals:
					df={"doctype":"Timesheet", "employee":i,"start_date":t_day,"end_date":t_day,"missing":1}
					tin=frappe.get_doc(df)
					row=tin.append("time_logs",{})
					row.from_time=g['from_time']
					row.to_time=g['to_time']
					diff=str(time_diff(g['to_time'],g['from_time']))
					diffs=diff.split(":")
					h_str=float(diffs[0]+"."+diffs[1])
					row.hours=h_str
					print(df,"2")
					print(g,"2g")

					if int(diffs[0])==0:
						if int(diffs[1])>27:
							tin.insert()
							frappe.db.commit()
					else:
						tin.insert()
						frappe.db.commit()

			if len(sort_end_digit)==3 and len(sort_start_digit)==3:
				from_time_final=[]
				if  int(sort_start_digit[0])!=int(sort_end_digit[1]) and int(sort_end_digit[1]) not in [13,14]:
					d={}
					d['from_time']=t_day+" "+sort_start[0]
					d['to_time']=t_day+" "+sort_end[1]
					from_time_final.append(d)
				if  int(sort_start_digit[1])!=int(sort_end_digit[2]) and int(sort_end_digit[2]) not in [19,20,21,22]:
					d={}
					d['from_time']=t_day+" "+sort_start[1]
					d['to_time']=t_day+" "+sort_end[2]
					from_time_final.append(d)

				if  int(sort_start_digit[2])!=int(sort_end_digit[2]) and int(sort_start_digit[2]) not in [19,20,21,22]:
					d={}
					d['from_time']=t_day+" "+sort_start[2]
					d['to_time']=t_day+" "+"19:30:00"
					from_time_final.append(d)
				from_time_finals=[dict(t) for t in {tuple(d.items()) for d in from_time_final}]
				for g in from_time_finals:
					df={"doctype":"Timesheet", "employee":i,"start_date":t_day,"end_date":t_day,"missing":1}
					tin=frappe.get_doc(df)
					row=tin.append("time_logs",{})
					row.from_time=g['from_time']
					row.to_time=g['to_time']
					diff=str(time_diff(g['to_time'],g['from_time']))
					diffs=diff.split(":")
					h_str=float(diffs[0]+"."+diffs[1])
					row.hours=h_str
					print(df,"df3")
					print(g,"g3")
					if int(diffs[0])==0:
						if int(diffs[1])>27:
							tin.insert()
							frappe.db.commit()

					else:
						tin.insert()
						frappe.db.commit()
