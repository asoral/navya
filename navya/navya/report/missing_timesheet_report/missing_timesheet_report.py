# Copyright (c) 2022, s and contributors
# For license information, please see license.txt
import frappe
from frappe import _
from frappe.utils import flt
from frappe import utils
from frappe.utils import add_days, getdate, formatdate, get_first_day, date_diff,time_diff


def execute(filters=None):
		columns, data = [], []
		data = get_data(filters)
		columns = get_columns(filters)
		data=[dict(t) for t in {tuple(d.items()) for d in data}]
		return columns, data



def get_data(filters):
	from frappe import utils
	t_day=utils.today()
	name=[]
	data=[]
	if filters.from_date > filters.to_date:
			frappe.msgprint(_("From Date can not be greater than To Date"))
			return data
	query_filters = {}
	query_filters["start_date"] = (">=", filters.get("from_date"))
	query_filters["start_date"] = ("<=", filters.get("to_date"))
	#query_filters["docstatus"]=1
	#query_filters["total_hours"]=("<",9)
	all_slot=["09-10","10-11","11-12","12-13","13-14","14-15","15-16","16-17","17-18","18-19"]
	today=utils.today().split("-")
	t_year=int(today[0])
	t_month=int(today[1])-1
	from datetime import date, timedelta
	frm=filters.from_date.split("-")
	to=filters.to_date.split("-")
	d1 = date(int(frm[0]),int(frm[1]),int(frm[2]))
	d2 = date(int(to[0]),int(to[1]),int(to[2]))
	delta = d2 - d1
	dates=[]
	for i in range(delta.days + 1):
			dates.append(str(d1 + timedelta(days=i)))
			
	dd=list(set(dates))
	print(dd)
	for j in dd:
			print(j)
			emp=[]
			if filters.get("employee"):
				emp.append(filters.get("employee"))
			else:
				#emp=frappe.db.get_list('Employee', pluck='name')
				#emp=list(set(emp))
				emps=frappe.db.sql("""select employee,name from `tabTimesheet` where start_date="{}" and docstatus=1  """.format(j),as_dict=1)
				if len(emps)!=0:
					for m in  emps:
						emp.append(m['employee'])
			if emp:
				for i in  emp:
					all_from_time=[]
					all_to_time=[]
					from_time_digit=[]
					to_time_digit=[]
					ts=frappe.db.sql("""select  name from `tabTimesheet` where employee="{}" and start_date="{}" and docstatus=1 """.format(i,j),as_dict=1)
					print(ts,i,j,'ts')
					for t in ts:
						tl=frappe.db.sql("""select from_time,to_time from `tabTimesheet Detail` where parent="{}"  """.format(t['name']),as_dict=1)
						from_time=str(tl[0]['from_time']).split(" ")
						to_time=str(tl[0]['to_time']).split(" ")
						f_time=from_time[1].split(":")
						if int(f_time[1])!=0:
							if int(f_time[1])>9:
								f_time_m=int(f_time[1])-2
							else:
								f_time_m="0"+str(abs(int(f_time[1])-2))
								print(f_time_m,'aa')			
						else:
							f_time_m="00"
						#f_str=f_time[0]+":"+f_time
						all_from_time.append(str(f_time[0])+":"+str(f_time_m)+":"+"00")
						t_time=to_time[1].split(":")
						if int(t_time[1])!=0:
							if int(t_time[1])<55:
								if int(t_time[1])>9:
									t_time_m=abs(int(t_time[1])+2)
								else:
									t_time_m="0"+str(abs(int(t_time[1])+2))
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
					emp_name=frappe.db.sql("""select employee_name from `tabEmployee` where name="{}" """.format(i),as_dict=1)

					if len(sort_end_digit)==1 and  len(sort_start_digit)==1:
						if int(sort_start_digit[0])<14:
							from_time_final=[]
							if int(sort_start_digit[0])!=13:
								d={}
								d['employee']=i
								d['from_time']=j+" "+sort_start[0]
								d['to_time']=j+" "+"13:30:00"
								from_time_final.append(d)
								d1={}
								d1['employee']=i
								d1['from_time']=j+" "+"14:00:00"
								d1['to_time']=j+" "+"19:30:00"
							else:
								print('aaaaaaaaa')
								d={}
								d['from_time']=j+" "+"14:00:00"
								d['to_time']=j+" "+"19:30:00"
								from_time_final.append(d)
							for g in from_time_final:
								diff=str(time_diff(g['to_time'],g['from_time']))
								diffs=diff.split(":")
								h_str=float(diffs[0]+"."+diffs[1])
								data.append({"employee":i,"from_time":g['from_time'],"to_time":g['to_time'],"employee_name":emp_name[0]['employee_name'],"hours":h_str})


								

						if int(sort_start_digit[0])>13:
							from_time_final=[]
							if int(sort_start_digit[0]) not in [19,20,21,22,23]:
								d={}
								d['employee']=i
								d['from_time']=j+" "+sort_start[0]
								d['to_time']=j+" "+"19:30:00"
								from_time_final.append(d)

							for g in from_time_final:
								diff=str(time_diff(g['to_time'],g['from_time']))
								diffs=diff.split(":")
								h_str=float(diffs[0]+"."+diffs[1])
								data.append({"employee":i,"from_time":g['from_time'],"to_time":g['to_time'],"employee_name":emp_name[0]['employee_name'],"hours":h_str})


					if len(sort_end_digit)==2 and len(sort_start_digit)==2:
						from_time_final=[]
						if int(sort_start_digit[0]==int(sort_start_digit[1])) and int(sort_start_digit[1])<14:
							d={}
							d['from_time']=j+" "+sort_start[1]
							d['to_time']=j+" "+"13:30:00"

						if int(sort_start_digit[0]==int(sort_start_digit[1])) and int(sort_start_digit[1])>13:
							d={}
							d['from_time']=j+" "+sort_start[1]
							d['to_time']=j+" "+"13:30:00"

						if int(sort_start_digit[0])<14 and int(sort_start_digit[0]!=int(sort_start_digit[1])):
							if int(sort_start_digit[0])!=13:
								d={}
								d['from_time']=j+" "+sort_start[0]
								d['to_time']=j+" "+"13:30:00"
								from_time_final.append(d)
						if int(sort_start_digit[1])>13 and int(sort_start_digit[1]) not in [14,19,20,21,22]:
							d={}
							d['from_time']=j+" "+sort_start[1]
							d['to_time']=j+" "+"19:30:00"
							from_time_final.append(d)
						if int(sort_start_digit[1])<14 and int(sort_start_digit[0]!=int(sort_start_digit[1])):
							d={}
							d['from_time']=j+" "+"14:00:00"
							d['to_time']=j+" "+"19:30:00"
							from_time_final.append(d)



						from_time_final=[dict(t) for t in {tuple(d.items()) for d in from_time_final}]
						for g in from_time_final:
							diff=str(time_diff(g['to_time'],g['from_time']))
							diffs=diff.split(":")
							h_str=float(diffs[0]+"."+diffs[1])
							data.append({"employee":i,"from_time":g['from_time'],"to_time":g['to_time'],"employee_name":emp_name[0]['employee_name'],"hours":h_str})


					if len(sort_end_digit)==3 and len(sort_start_digit)==3:
						from_time_final=[]
						if  int(sort_start_digit[0])!=int(sort_end_digit[1]) and int(sort_end_digit[1]) not in [13,14]:
							d={}
							d['from_time']=j+" "+sort_start[0]
							d['to_time']=j+" "+sort_end[1]
							from_time_final.append(d)
						if  int(sort_start_digit[1])!=int(sort_end_digit[2]) and int(sort_end_digit[2]) not in [14,19,20,21,22]:
							d={}
							d['from_time']=j+" "+sort_start[1]
							d['to_time']=j+" "+sort_end[2]
							from_time_final.append(d)

						if  int(sort_start_digit[2])!=int(sort_end_digit[2]) and int(sort_start_digit[2]) not in [14,19,20,21,22]:
							d={}
							d['from_time']=j+" "+sort_start[2]
							d['to_time']=j+" "+"19:30:00"
							from_time_final.append(d)

						for g in from_time_final:
							diff=str(time_diff(g['to_time'],g['from_time']))
							diffs=diff.split(":")
							h_str=float(diffs[0]+"."+diffs[1])
							data.append({"employee":i,"from_time":g['from_time'],"to_time":g['to_time'],"employee_name":emp_name[0]['employee_name'],"hours":h_str})
			
	return data

def get_columns(filters):
		return [
				{
					"label": _("Employee"),
					"fieldname": "employee",
					"fieldtype": "Link",
					"options": "Employee",
					"width":120,
				},
				{
					"label": _("Employee Name"),
					"fieldname": "employee_name",
					"fieldtype": "Data",
					"width":120,
				},
				{
					"label": _("From Time"),
					"fieldname": "from_time",
					"fieldtype": "Data",
					"width":200,
				},
				{
					"label": _("To Time"),
					"fieldname": "to_time",
					"fieldtype": "Data",
					"width":180,
				},
				{
					"label": _("Hours"),
					"fieldname": "hours",
					"fieldtype": "Data",
					"width":180,
				},
				# {
				# 	"label": _("availability"),
				# 	"fieldname": "aval",
				# 	"fieldtype": "Data",
				# 	"width":120,
				# },

]
