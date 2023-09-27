import frappe
import datetime
from frappe import utils
from datetime import date, timedelta
from frappe.utils import today
from frappe.utils import add_days, getdate, formatdate,get_first_day
from frappe.utils import add_days, getdate, formatdate, get_first_day, date_diff,time_diff



@frappe.whitelist()
def add_deductions(doc,method):
	#if not doc.hour_rate:
	#	return



	hours=(doc.hour_rate/2)*25
	#if not doc.payroll_entry:
	#	return

	#comp=frappe.db.sql("""select name from `tabSalary Component` where name="Deduction for tea." """,as_dict=1)
	#if len(comp)!=0:
	row=doc.append("deductions",{})
	row.salary_component="Deduction for tea."
	row.amount=hours

	emp=frappe.db.sql("""select name from  `tabEmployee` where off_weekday="namazi" and employee="{}"  """.format(doc.employee),as_dict=1)
	if len(emp)!=0:
		amount=doc.hour_rate*4
		row=doc.append("deductions",{})
		row.salary_component="Deduction for namaaz"
		row.amount=amount

	check_advance=frappe.db.sql(""" select sum(advance_amount) as adm from `tabEmployee Advance` where posting_date="{}" and employee="{}"   """.format(doc.start_date,doc.employee),as_dict=1)
	if  len(check_advance)!=0 and check_advance[0]['adm']!=None:
		row=doc.append("deductions",{})
		row.salary_component="Advance Payment"
		row.amount=check_advance[0]['adm']


@frappe.whitelist()
def add_deductions_emp_changes_pe(doc,mthod):
	data=[]
	if doc.employee==None:
		return


	salary_struct=frappe.db.sql("""select salary_structure from `tabSalary Structure Assignment` where employee="{}" """.format(doc.employee),as_dict=1)
	if len(salary_struct)==0:
		return


	get_rate=frappe.db.sql("""select hour_rate from `tabSalary Structure` where name="{}" """.format(salary_struct[0]['salary_structure']),as_dict=1)
	if len(get_rate)==0:
		return


	hour_rate=get_rate[0]['hour_rate']
	hours=(hour_rate/2)*25
	import datetime
	import dateutil.relativedelta
	d = datetime.datetime.strptime(doc.start_date, "%Y-%m-%d")
	d2 = d - dateutil.relativedelta.relativedelta(months=1)
	d3=str(d2).split(" ")
	dd=d3[0]
	print(dd,"dd")
	comp=frappe.db.sql("""select name from `tabSalary Component` where name="Deduction for tea." """,as_dict=1)
	if len(comp)!=0:
		d={}
		d["salary_component"]="Deduction for tea."
		d["amount"]=hours
		d['date']=dd
		data.append(d)


	emps=frappe.db.sql("""select name from  `tabEmployee` where off_weekday="namazi" and employee="{}"  """.format(doc.employee),as_dict=1)
	if len(emps)!=0:
		d={}
		amount=hour_rate*4
		d["salary_component"]="Deduction for namaaz"
		d["amount"]=amount
		data.append(d)


	check_advance=frappe.db.sql(""" select sum(advance_amount) as adm from `tabEmployee Advance` where posting_date="{}" and employee="{}"   """.format(dd,doc.employee),as_dict=1)
	if  check_advance[0]['adm']!=None:
		d={}
		d["salary_component"]="Advance Payment"
		d["amount"]=check_advance[0]['adm']
		data.append(d)

	if len(data)!=0:
		#frappe.throw("aaaa")
		for i in data:
			row=doc.append("deductions",{})
			row.salary_component=i['salary_component']
			row.amount=i['amount']

		#doc.save()




@frappe.whitelist()
def add_deductions_emp_changes(emp=None,start_date=None,end_date=None):
	data=[]
	if emp==None:
		return



	salary_struct=frappe.db.sql("""select salary_structure from `tabSalary Structure Assignment` where employee="{}" """.format(emp),as_dict=1)
	if len(salary_struct)==0:
		return


	get_rate=frappe.db.sql("""select hour_rate from `tabSalary Structure` where name="{}" """.format(salary_struct[0]['salary_structure']),as_dict=1)
	if len(get_rate)==0:
		return



	#return emp,start_date,end_date
	hrr=frappe.db.sql("""select DISTINCT start_date from `tabTimesheet` where employee="{}" and start_date between "{}"  and "{}"  """.format(emp,start_date,end_date),as_dict=1)
	if len(hrr)!=0:
		hrss=len(hrr)
		#return hrss
	else:
		hrss=0
		#return 'hrss'


	#return hrss
	frappe.logger().debug(f"pppppppppppppppppppppppp {hrss}")
	hour_rate=get_rate[0]['hour_rate']
	hours=(hour_rate/2)*hrss
	import datetime
	import dateutil.relativedelta
	d = datetime.datetime.strptime(start_date, "%Y-%m-%d")
	d2 = d - dateutil.relativedelta.relativedelta(months=1)
	d3=str(d2).split(" ")
	dd=d3[0]
	print(dd,"dd")
	comp=frappe.db.sql("""select name from `tabSalary Component` where name="Deduction for tea." """,as_dict=1)
	if len(comp)!=0:
		d={}
		d["salary_component"]="Deduction for tea."
		d["amount"]=hours
		d['date']=dd
		data.append(d)

	emps=frappe.db.sql("""select name from  `tabEmployee` where off_weekday="namazi" and employee="{}"  """.format(emp),as_dict=1)
	if len(emps)!=0:
		d={}
		amount=hour_rate*4
		d["salary_component"]="Deduction for namaaz"
		d["amount"]=amount
		data.append(d)


	check_advance=frappe.db.sql(""" select sum(advance_amount) as adm from `tabEmployee Advance` where posting_date="{}" and employee="{}"   """.format(dd,emp),as_dict=1)
	if  check_advance[0]['adm']!=None:
		d={}
		d["salary_component"]="Advance Payment"
		d["amount"]=check_advance[0]['adm']
		data.append(d)

	#108 hours
	end_date=utils.today()
	start_date=str(get_first_day(end_date))
	hours_se=frappe.db.sql("""select sum(total_hours) as hrs from `tabTimesheet` where employee="{}" and start_date between "{}" and "{}" and docstatus=1 """.format(emp,start_date,end_date),as_dict=1)
	if len(hours_se)!=0:
		if hours_se[0]['hrs']!=None:
			frappe.logger("my").debug(f"hoursi....")
			if int(hours_se[0]['hrs'])<109:
				less_hours=108-hours_se[0]['hrs']
				#row=doc.append("deductions", {})
				ded_amount=less_hours*hour_rate
				if frappe.db.exists("Salary Component","Security Deduction"):
					frappe.logger("my").debug(f"new675.... {ded_amount}")
					d={}
					d["salary_component"]="Security Deduction"
					d["amount"]=ded_amount
					d['less_hours']=less_hours
					data.append(d)

	return  data

@frappe.whitelist()
def overtime_hours_ts(doc,method):
	return
	n =datetime.datetime.now()
	t_day=n.strftime("%A")
	to_time=str(doc.time_logs[0].to_time).split(" ")
	time_split=to_time[1].split(":")
	from frappe import utils
	if int(time_split[0])>19:
		t_time=str(doc.time_logs[0].to_time)
		f_time=utils.today()+" "+"19:35:00"
		get_hours=time_diff(t_time,f_time)
		hrsplit=str(get_hours).split(":")
		hrs=float(hrsplit[0]+"."+hrsplit[1])
		frappe.logger("my").debug(f"pppppppppwwwpppppphpours {get_hours}")
		frappe.logger("my").debug(f"pppppppppwwwpptmeepppphpours {f_time,t_time}")
		sas=frappe.db.sql("""select salary_structure  from `tabSalary Structure Assignment` where docstatus=1 and employee="{}"  """.format(doc.employee),as_dict=1)
		if len(sas)!=0:
			rate=frappe.db.sql("""select hour_rate from `tabSalary Structure` where  name="{}" """.format(sas[0]['salary_structure']),as_dict=1)
			if len(rate)!=0 and t_day!="Sunday":
				amount=rate[0]['hour_rate']*hrs
				frappe.logger("my").debug(f"pppppppppwwwpppppp {amount}")
				doc.set("over_amount",amount)
				doc.set("ohrs",hrs)
				doc.set("day",t_day)



@frappe.whitelist()
def sunday_compensation(doc,method):
	cdate=date.today().replace(day=1)
	todays=date.today()
	from_time= (todays - timedelta(days=todays.day)).replace(day=1)
	to_time=cdate - timedelta(days=1)
	print(from_time,'from time')
	print(to_time,'from timess')
	
	already_added=[]
	tea_added=[]
	for i in doc.earnings:
		if i.salary_component=="Sunday Compensation":
			already_added.append("Yes")
			
	
	for i in doc.deductions:
		if i.salary_component=="Deduction for tea.":
			tea_added.append("yes")
	




	working_days=[0]
	hrr=frappe.db.sql("""select DISTINCT start_date from `tabTimesheet` where employee="{}" and start_date between '{}'  and '{}'  """.format(doc.employee,doc.start_date,doc.end_date),as_dict=1)
	if len(hrr)!=0:
		working_days.append(len(hrr))
	
	print(working_days,'working_days')


			
	if doc.employee and not already_added:
		ts=frappe.db.sql(""" select DISTINCT start_date from `tabTimesheet` where employee='{}' and docstatus=1 and today_day='Sunday' and start_date between '{}' and '{}'  """.format(doc.employee,doc.start_date,doc.end_date),as_dict=1)
		print(len(ts))
		if len(ts)!=0:
			final_addition=2* len(ts)
			print(final_addition,'final_addition')
			final_lock=doc.hour_rate * final_addition
			print(doc.hour_rate,'hours rate')
			print(final_addition,'final_addition')
			row=doc.append("earnings",{})
			row.salary_component="Sunday Compensation"
			row.amount=final_lock
			
	if doc.employee and not tea_added:
		ded_amt=(doc.hour_rate/4)*sum(working_days)
		doc.deductions=[]
		row=doc.append("deductions",{})
		row.salary_component="Deduction for tea."
		row.amount=ded_amt

	doc.db_update()
