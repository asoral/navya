# Copyright (c) 2022, s and contributors
# For license information, please see license.txt
import frappe
from frappe import _
from frappe.utils import flt
from frappe import utils


def execute(filters=None):
		columns, data = [], []
		data = get_data(filters)
		columns = get_columns(filters)
		return columns, data



def get_data(filters):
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
		emp=[]
		if filters.get("employee"):
				emp.append(filters.get("employee"))
		else:
				emp=frappe.db.get_list('Employee', pluck='name')
				emp=list(set(emp))
		#if not emp_filter:
		for i in ["2022-06-02"]:
				for e in emp:
						end_point_date=[]
						start_point_date=[]
						end_point_digit=[]
						start_point_digit=[]
						slot_time=[9,10,11,12,13,14,15,16,17,18,19]
						#print(i,e)
						ts=frappe.db.sql("""select name,total_hours,employee,employee_name  from `tabTimesheet` where employee="{}" and start_date="{}" and docstatus=1   """.format(e,i),as_dict=1)
						#print(ts,i,e)
						hrs=0
						if len(ts)!=0:
								for hr in ts:
										hrs+=hr['total_hours']
						#print(hrs,"hrs")
						if len(ts)!=0 and int(hrs)<8:
								for m in ts:
										#print(m['name'],"111111111")
										td=frappe.db.sql("""select  from_time,to_time from `tabTimesheet Detail` where parent="{}"  """.format(m['name']),as_dict=1)
										print(len(td),"length")
										from_date_split=str(td[0]['from_time']).split(" ")
										end_point_date.append(from_date_split[1][:5]+":00")
										split_time_from=from_date_split[1].split(":")
										end_point_digit.append(split_time_from[0])
										#from_minute_split=split_time_from[1]
										#to time
										to_date_split=str(td[0]['to_time']).split(" ")
										start_point_date.append(to_date_split[1][:5]+":00")
										split_time_to=to_date_split[1].split(":")
										to_time_minute_split=split_time_to[1]
										start_point_digit.append(split_time_to[0])


						sort_end_point_date=sorted(end_point_date)
						sort_start_point_date=sorted(start_point_date)
						sort_end_point_digit=sorted(end_point_digit)
						sort_start_point_digit=sorted(start_point_digit)
						print(sort_end_point_date,"sort_end_point_date",88)
						print(sort_start_point_date,"sort_end_point_date",89)
						print(sort_end_point_digit,"sort_end_point_digit",90)
						print(sort_start_point_digit,"sort_start_point_digit",91)
						from_time_after_lunch=str(i)+" "+"14:00:00"
						to_time_after_lunch=str(i)+" "+"19:30:00"
						pair_slot=["10-11","11-12","12-13","14-15","15-16","16-17","17-18","18-19"]
						emp_name=frappe.db.sql("""select employee_name from `tabEmployee` where name="{}" """.format(e),as_dict=1)


						if len(sort_end_point_digit)==1 and len(sort_start_point_digit)==1:
								print("section 1")
								result=get_digit_result(sort_end_point_digit,sort_start_point_digit,i,e,sort_end_point_date,sort_start_point_date)
								for rs in result:
										data.append(rs)
						if len(sort_end_point_digit)==2 and len(sort_start_point_digit)==2:
								print("section 2")
								result=get_digit_result(sort_end_point_digit,sort_start_point_digit,i,e,sort_end_point_date,sort_start_point_date)
								for rs in result:
										data.append(rs)
						if len(sort_end_point_digit)==3 and len(sort_start_point_digit)==3:
								print("section 3")
								result=get_digit_result(sort_end_point_digit,sort_start_point_digit,i,e,sort_end_point_date,sort_start_point_date)
								for rs in result:
										data.append(rs)



						if len(sort_end_point_digit)==2 and len(sort_start_point_digit)==1:
								print("section 4")
								result=get_digit_result(sort_end_point_digit,sort_start_point_digit,i,e,sort_end_point_date,sort_start_point_date)
								for rs in result:
										data.append(rs)





						if len(sort_end_point_digit)==1 and len(sort_start_point_digit)==2:
								print("section 5")
								result=get_digit_result(sort_end_point_digit,sort_start_point_digit,i,e,sort_end_point_date,sort_start_point_date)
								for rs in result:
										data.append(rs)




















		return data




def get_digit_result(sort_end_point_digit,sort_start_point_digit,i,e,sort_end_point_date,sort_start_point_date):
		data=[]
		emp_name=frappe.db.sql("""select employee_name from `tabEmployee` where name="{}" """.format(e),as_dict=1)
		print("section 111",i)
		before_lunch=["10-11","11-12","12-13"]
		after_lunch=["14-15","15-16","16-17","17-18","18-19"]
		make_pair_before_lunch=[]
		make_pair_after_lunch=[]
		print(before_lunch,"105")
		print(after_lunch,"106 ")
		for mts in range(len(sort_end_point_digit)):
				for rh in range(int(sort_end_point_digit[mts]),int(sort_start_point_digit[mts])):
						ri=str(rh)+"-"+str(rh+1)
						print(ri,rh)
						if ri!="13-14":
								if rh<14:
										make_pair_before_lunch.append(ri)
								else:

										make_pair_after_lunch.append(ri)

		print(make_pair_after_lunch,"make_pair_after_lunch")
		print(make_pair_before_lunch,"make_pair_before_lunch")
		#make_pair.append(sort_end_point_digit[1]+"-"+sort_start_point_digit[1])
		for p in make_pair_after_lunch:
				if p in after_lunch:
						after_lunch.remove(p)
		for pk in make_pair_before_lunch:
				if pk in before_lunch:
						before_lunch.remove(pk)
		print(after_lunch,"final list after lunch")
		print(before_lunch,"final list besfore lunch")
		#if len(after_lunch)==0 and len(before_lunch)!=0:
		#data.append({"employee":e,"from_time":from_time_after_lunch,"to_time":to_time_after_lunch,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time_after_lunch,to_time_after_lunch),"aval":"Yes"})



		if len(before_lunch)==1:
				print("before lunch lenght 1")
				if before_lunch[0]=="10-11":
						if "10" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("10")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"10:00:00"
						if "11" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("11")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"11:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})
						#data.append({"employee":e,"from_time":from_time_after_lunch,"to_time":to_time_after_lunch,"employee_name":m['employee_name'],"hours":hours_diff(from_time_after_lunch,to_time_after_lunch),"aval":"Yes"})

				if before_lunch[0]=="11-12":
								if "11" in sort_start_point_digit:
										index_1=sort_start_point_digit.index("11")
										from_time=i+" "+sort_start_point_date[index_1]
								else:
										from_time=i+" "+"11:00:00"
								if "12" in sort_end_point_digit:
										index_2=sort_end_point_digit.index("12")
										to_time=i+" "+sort_end_point_date[index_2]
								else:
										to_time=i+" "+"12:00:00"
								data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})
								#data.append({"employee":e,"from_time":from_time_after_lunch,"to_time":to_time_after_lunch,"employee_name":m['employee_name'],"hours":hours_diff(from_time_after_lunch,to_time_after_lunch),"aval":"Yes"})

				if before_lunch[0]=="12-13":
								if "12" in sort_start_point_digit:
										index_1=sort_start_point_digit.index("12")
										from_time=i+" "+sort_start_point_date[index_1]
								else:
										from_time=i+" "+"12:00:00"
								if "13" in sort_end_point_digit:
										index_2=sort_end_point_digit.index("13")
										to_time=i+" "+sort_end_point_date[index_2]
								else:
										to_time=i+" "+"13:30:00"
								data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})
								#data.append({"employee":e,"from_time":from_time_after_lunch,"to_time":to_time_after_lunch,"employee_name":m['employee_name'],"hours":hours_diff(from_time_after_lunch,to_time_after_lunch),"aval":"Yes"})


		if len(before_lunch)==2:
				print("before lunch lenght 2")
				if before_lunch[0]=="10-11" and before_lunch[1]=="11-12":
						print(before_lunch,"10-11 length 2")
						if "10" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("10")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"10:00:00"
						if "12" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("12")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"12:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})
						#data.append({"employee":e,"from_time":from_time_after_lunch,"to_time":to_time_after_lunch,"employee_name":m['employee_name'],"hours":hours_diff(from_time_after_lunch,to_time_after_lunch),"aval":"Yes"})
				if before_lunch[0]=="11-12" and before_lunch[1]=="12-13":
						print(before_lunch,"11-12,12-13")
						if "11" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("11")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
							from_time=i+" "+"11:00:00"

						to_time=i+" "+"13:30:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})
						#data.append({"employee":e,"from_time":from_time_after_lunch,"to_time":to_time_after_lunch,"employee_name":m['employee_name'],"hours":hours_diff(from_time_after_lunch,to_time_after_lunch),"aval":"Yes"})




		if len(after_lunch)==1:
				print("after lunch lenght 1")
				if after_lunch[0]=="14-15":
						if "14" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("14")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"14:00:00"
						if "15" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("15")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"15:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="15-16":
						if "15" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("15")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"15:00:00"
						if "16" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("16")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"16:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})


				if after_lunch[0]=="16-17":
						if "16" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("16")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"16:00:00"
						if "17" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("17")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"17:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="17-18":
						if "17" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("17")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"17:00:00"
						if "18" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("18")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"18:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="18-19":
						if "18" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("18")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"18:00:00"
						#if "17" in sort_end_point_digit:
						#		to_time=i+" "+sort_end_point_date[0]
						#else:
						to_time=i+" "+"19:30:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})



		if len(after_lunch)==2:
				print("after lunch lenght 2")
				if after_lunch[0]=="14-15" and after_lunch[1]=="15-16":
						if "14" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("14")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"14:00:00"
						if "16" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("16")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"16:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="15-16" and after_lunch[1]=="16-17":
						if "15" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("15")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"15:00:00"
						if "17" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("17")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"17:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="16-17" and after_lunch[1]=="17-18":
						if "16" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("16")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"16:00:00"
						if "18" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("18")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"18:00:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="17-18" and after_lunch[1]=="18-19":
						if "17" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("17")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"17:00:00"
						#if "19" in sort_end_point_digit:
						#		to_time=i+" "+sort_end_point_date[0]
					#	else:
						to_time=i+" "+"19:30:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

		if len(after_lunch)==3:
				print("after lunch lenght 3")
				if after_lunch[0]=="14-15" and after_lunch[1]=="15-16" and after_lunch[2]=="16-17":
						if "14" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("14")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"14:00:00"
						if "17" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("17")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"17:00:00"

						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="15-16" and after_lunch[1]=="16-17" and after_lunch[2]=="17-18":
						if "15" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("15")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"15:00:00"
						if "18" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("18")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"18:00:00"

						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="16-17" and after_lunch[1]=="17-18" and after_lunch[2]=="18-19":
						if "16" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("16")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"16:00:00"
						to_time=i+" "+"19:30:00"

						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

		if len(after_lunch)==4:
				print("after lunch lenght 4")
				if after_lunch[0]=="14-15" and after_lunch[1]=="15-16" and after_lunch[2]=="16-17" and after_lunch[2]=="17-18":
						if "14" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("14")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"14:00:00"
						if "18" in sort_end_point_digit:
								index_2=sort_end_point_digit.index("18")
								to_time=i+" "+sort_end_point_date[index_2]
						else:
								to_time=i+" "+"18:00:00"

						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

				if after_lunch[0]=="15-16" and after_lunch[1]=="16-17" and after_lunch[2]=="17-18" and after_lunch[2]=="18-19":
						if "14" in sort_start_point_digit:
								index_1=sort_start_point_digit.index("14")
								from_time=i+" "+sort_start_point_date[index_1]
						else:
								from_time=i+" "+"14:00:00"

						to_time=i+" "+"19:30:00"
						data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

		if len(after_lunch)==5:
				if "14" in sort_start_point_digit:
						index_1=sort_start_point_digit.index("14")
						from_time=i+" "+sort_start_point_date[index_1]
				else:
						from_time=i+" "+"14:00:00"
				to_time=i+" "+"19:30:00"
				data.append({"employee":e,"from_time":from_time,"to_time":to_time,"employee_name":emp_name[0]['employee_name'],"hours":hours_diff(from_time,to_time),"aval":"Yes"})

		return data


def hours_diff(from_date=None,to_date=None):
	from datetime import datetime
	if from_date and to_date:
		date_format_str = '%Y-%m-%d %H:%M:%S'
		start = datetime.strptime(from_date, date_format_str)
		end =   datetime.strptime(to_date, date_format_str)
		# Get interval between two timstamps as timedelta objec
		diff = end - start
		# Get interval between two timstamps in hours
		diff_in_hours = abs(diff.total_seconds() / 3600)
		return round(diff_in_hours,2)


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
