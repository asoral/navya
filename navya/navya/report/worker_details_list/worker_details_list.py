# Copyright (c) 2023, Indictrans and contributors
# For license information, please see license.txt
import frappe
from frappe import _
from frappe.utils import flt, time_diff_in_hours
from frappe.utils import (flt, getdate, get_first_day, add_months, add_days, formatdate, cstr, cint)
from frappe.utils import today
from datetime import date
import datetime
from datetime import date, timedelta
from navya.navya.report.missing_timesheet_report.missing_timesheet_report import find_missing_time_of_emp






def execute(filters=None):
	filters = frappe._dict(filters or {})
	print(filters,'777777')
	data=get_data(filters)
	columns=get_columns()


	return columns, data

def get_columns():
	return [
		{
			"label": _("Employee ID"),
			"fieldtype": "Link",
			"fieldname": "employee",
			"options": "Employee",
			"width": 300,
		},
		{
			"label": _("Employee Name"),
			"fieldtype": "data",
			"fieldname": "employee_name",
			"hidden": 1,
			"width": 200,
		},
		{"label": _("Current Months Hours"), "fieldtype": "Float", "fieldname": "total_hours_c", "width": 150},
		{"label": _("Last Months Hours"), "fieldtype": "Float", "fieldname": "total_hours_l", "width": 150},
		{"label": _("Estimate Net pay"), "fieldtype": "Float", "fieldname": "net_pay", "width": 150},
		{"label": _("Mhrs,LM"), "fieldtype": "Float", "fieldname": "miss_l", "width": 150},
		{"label": _("Mhrs.CM"), "fieldtype": "Float", "fieldname": "miss_c", "width": 150},
		{"label": _("MReport.hrs"), "fieldtype": "Float", "fieldname": "miss_r", "width": 150},
		
		]



def get_data(filters):
	data = []
	
	emps_list=[]
	remove_emp=['HR-WRK-00035','HR-WRK-00003','HR-EMP-00034','HR-EMP-00001','HR-WRK-00025','HR-WRK-00040','HR-WRK-00053','HR-EMP-00002','HR-EMP-00031','HR-EMP-00030','HR-EMP-00033']
	emp=frappe.db.get_list('Employee', pluck='name')
	emp_sql=frappe.db.sql("""select name from `tabEmployee` where status="Active"  """,as_dict=1)
	for emp1 in emp_sql:
		if emp1['name'] not in remove_emp:
			emps_list.append(emp1['name'])



	remove_emp=['HR-WRK-00025','HR-WRK-00040','HR-WRK-00053','HR-EMP-00002','HR-EMP-00031','HR-EMP-00030','HR-EMP-00033']
	for i in remove_emp:
		emp.remove(i)
	emp=list(set(emp))
	print(emp)
	#emps_list=['HR-WRK-00017']
	if emps_list:
		for e in emps_list:
			filters = frappe._dict()
			current_month_first_day=date.today().replace(day=1)
			current_month_last_day=today()
			todays=date.today()
			pervious_month_first_day= (todays - timedelta(days=todays.day)).replace(day=1)
			pervious_month_last_day=current_month_first_day - timedelta(days=1)
			filters['current_month_first_day']=current_month_first_day
			filters['current_month_last_day']=current_month_last_day
			filters['pervious_month_first_day']=pervious_month_first_day
			filters['pervious_month_last_day']=pervious_month_last_day
	
			total_hour_current=[0]
			total_hour_last=[0]
			filters['employee']=e
			#timesheets= get_timesheets(filters)
			timesheets_current=get_timesheets_current(filters)
			timesheets_last=get_timesheets_last(filters)

			filters.current_month_first_day = frappe.utils.get_datetime(filters.current_month_first_day)
			filters.current_month_last_day = frappe.utils.add_to_date(
				frappe.utils.get_datetime(filters.current_month_last_day), days=1, seconds=-1
			)

			filters.pervious_month_first_day = frappe.utils.get_datetime(filters.pervious_month_first_day)
			filters.pervious_month_last_day = frappe.utils.add_to_date(
				frappe.utils.get_datetime(filters.pervious_month_last_day), days=1, seconds=-1
			)
			#timesheet_details = get_timesheet_details(filters, timesheets.keys())
			timesheet_details_current = get_timesheet_details_current(filters, timesheets_current.keys())
			timesheet_details_last= get_timesheet_details_last(filters, timesheets_last.keys())

			#for current hours
			c=[0]
			for ts, ts_details in timesheet_details_current.items():
				total_hours = 0
				for row in ts_details:
					from_time, to_time = filters.current_month_first_day, filters.current_month_last_day

					if row.to_time < from_time or row.from_time > to_time:
						continue

					if row.from_time > from_time:
						from_time = row.from_time

					if row.to_time < to_time:
						to_time = row.to_time

					activity_duration, billing_duration= get_billable_and_total_duration(row, from_time, to_time)
					total_hours += activity_duration

				
				total_hour_current.append(total_hours)
					

				

				#for last hours
			for ts, ts_details in timesheet_details_last.items():
				total_hours_1 = 0

				for row in ts_details:
					from_time, to_time = filters.pervious_month_first_day, filters.pervious_month_last_day

					if row.to_time < from_time or row.from_time > to_time:
						continue

					if row.from_time > from_time:
						from_time = row.from_time

					if row.to_time < to_time:
						to_time = row.to_time

					activity_duration, billing_duration= get_billable_and_total_duration(row, from_time, to_time)
					total_hours_1 += activity_duration
					
				total_hour_last.append(total_hours_1)
				
					


			dicy={}
			if total_hour_last:
				amt=[0]
				miss_l=[0]
				miss_c=[0]
				hours_sum=[0]
				get_all_hours=find_missing_time_of_emp(emp=e)
				for i in get_all_hours:
					hours_sum.append(i['hours'])
				
				m_l=frappe.db.sql("""select miss_hours from `tabTimesheet Missing` where employee='{}' and  added=0 and  docstatus<2 and posting between '{}' and '{}' """.format(e,pervious_month_first_day,pervious_month_last_day),as_dict=1)
				if len(m_l)!=0:
					for m in m_l:
						if m['miss_hours']!=None:
							miss_l.append(float(m['miss_hours']))
							
				m_c=frappe.db.sql("""select miss_hours from `tabTimesheet Missing` where employee='{}' and added=0 and docstatus<2 and posting between '{}' and '{}' """.format(e,current_month_first_day,current_month_last_day),as_dict=1)
				if len(m_c)!=0:
					for c in m_c:
						if c['miss_hours']!=None:
							miss_c.append(float(c['miss_hours']))
				

				dicy['miss_l']=sum(miss_l)
				dicy['miss_c']=sum(miss_c)
				dicy['miss_r']=sum(hours_sum)
				
				

				sa=frappe.db.sql(""" select salary_structure from `tabSalary Structure Assignment` where employee='{}' and docstatus=1   """.format(e),as_dict=1)
				if len(sa)!=0:
					hour_rate=frappe.db.sql(""" select hour_rate from `tabSalary Structure` where name='{}' and docstatus=1 """.format(sa[-1]['salary_structure']),as_dict=1)
					if len(hour_rate)!=0:
						rate=hour_rate[0]['hour_rate']
						ts_sun=frappe.db.sql(""" select DISTINCT start_date from `tabTimesheet` where employee='{}' and docstatus=1 and today_day='Sunday' and start_date between '{}' and '{}'  """.format(e,pervious_month_first_day,pervious_month_last_day),as_dict=1)
						sunday_days=2* len(ts_sun)
						total_amt_sunday=rate * sunday_days
						a=sum(total_hour_last)*rate
						print(a,'aaaaaaaaaaa')
						print(rate)
						print(sunday_days,'sunday_days')
						a_amt_final=a+total_amt_sunday
						working_days_last=[0]
						hr_dys=frappe.db.sql("""select DISTINCT start_date from `tabTimesheet` where employee="{}" and start_date between "{}"  and "{}"  """.format(e,pervious_month_first_day,pervious_month_last_day),as_dict=1)
						if len(hr_dys)!=0:
							working_days_last.append(len(hr_dys))
							
						ded_amts=(rate/4)*sum(working_days_last)
						print(hr_dys,'hr_dys')
						print(working_days_last,'working_days_last')
						print(pervious_month_first_day,'pervious_month_first_day')
						print(pervious_month_last_day,'pervious_month_last_day')
							
						finala=a_amt_final-ded_amts
						print(rate,'rate')
						print(sum(total_hour_last),'total_hour_last')
						print(ded_amts,'deduaaaaaaaac')
						print(total_amt_sunday,'sunday_days')
						print(finala,'finala')
						if finala>0:
							amt.append(finala)
				
				
				tshours=set_time_sheet(emp=e,from_time=pervious_month_first_day,to_time=pervious_month_last_day)


				get_slp=frappe.db.sql(""" select * from `tabSalary Slip`  where start_date='{}' and docstatus<2 and employee='{}'  """.format(pervious_month_first_day,e),as_dict=1)	
				ts_all=frappe.db.sql(""" select start_date from `tabTimesheet` where employee='{}' and docstatus=1 and start_date between '{}' and '{}'  """.format(e,pervious_month_first_day,pervious_month_last_day),as_dict=1)
				if len(ts_all)!=0:
					if len(get_slp)!=0:
						dicy['total_hours_l']=get_slp[0]['total_working_hours']
						dicy['net_pay']=get_slp[0]['net_pay']
					else:
						print()
						#frappe.msgprint("First Create salary slip for {}".format(e))
				else:
					dicy['total_hours_l']=0
					dicy['net_pay']=0
			else:
				dicy['total_hours_l']=0
			
			if total_hour_current:
				dicy['total_hours_c']=sum(total_hour_current)
			else:
				dicy['total_hours_c']=0
			
			dicy['employee']=e
			ename=frappe.db.sql(""" select employee_name from `tabEmployee` where name='{}'  """.format(e),as_dict=1)
			dicy['employee_name']=ename[0]['employee_name']
			data.append(dicy)
			







				

	return data


def get_timesheets_current(filters):
	record_filters = [
		["start_date", "<=", filters.current_month_last_day],
		["end_date", ">=", filters.current_month_first_day],
		["docstatus", "=", 1],
		["employee","=",filters.employee],
	]

	timesheets = frappe.get_all(
		"Timesheet", filters=record_filters, fields=["employee", "employee_name", "name"]
	)
	
	timesheet_map = frappe._dict()
	for d in timesheets:
		timesheet_map.setdefault(d.name, d)

	return timesheet_map

def get_timesheets_last(filters):
	print(filters,999999999999999)
	record_filters = [
		["start_date", "<=", filters.current_month_last_day],
		["end_date", ">=", filters.pervious_month_first_day],
		["docstatus", "=", 1],
		["employee","=",filters.employee],
	]

	timesheets = frappe.get_all(
		"Timesheet", filters=record_filters, fields=["employee", "employee_name", "name"]
	)
	
	timesheet_map = frappe._dict()
	for d in timesheets:
		timesheet_map.setdefault(d.name, d)

	return timesheet_map



def get_timesheet_details_current(filters, timesheet_list):
	timesheet_details_filter = {"parent": ["in", timesheet_list]}

	
	timesheet_details = frappe.get_all(
		"Timesheet Detail",
		filters=timesheet_details_filter,
		fields=[
			"from_time",
			"to_time",
			"hours",
			"is_billable",
			"billing_hours",
			"billing_rate",
			"parent",
		],
	)

	timesheet_details_map = frappe._dict()
	for d in timesheet_details:
		timesheet_details_map.setdefault(d.parent, []).append(d)

	return timesheet_details_map



def get_timesheet_details_last(filters, timesheet_list):
	timesheet_details_filter = {"parent": ["in", timesheet_list]}

	
	timesheet_details = frappe.get_all(
		"Timesheet Detail",
		filters=timesheet_details_filter,
		fields=[
			"from_time",
			"to_time",
			"hours",
			"is_billable",
			"billing_hours",
			"billing_rate",
			"parent",
		],
	)

	timesheet_details_map = frappe._dict()
	for d in timesheet_details:
		timesheet_details_map.setdefault(d.parent, []).append(d)

	return timesheet_details_map



def get_billable_and_total_duration(activity, start_time, end_time):
	precision = frappe.get_precision("Timesheet Detail", "hours")
	activity_duration = time_diff_in_hours(end_time, start_time)
	billing_duration = 0.0
	if activity.is_billable:
		billing_duration = activity.billing_hours
		if activity_duration != activity.billing_hours:
			billing_duration = activity_duration * activity.billing_hours / activity.hours

	return flt(activity_duration, precision), flt(billing_duration, precision)


def set_time_sheet(emp=None,from_time=None,to_time=None):
	if not emp:
		return
	
	totals=[0]
	Timesheet = frappe.qb.DocType("Timesheet")
	timesheets = (frappe.qb.from_(Timesheet)
				.select(Timesheet.star)
				.where(
					(Timesheet.employee ==emp)
					& (Timesheet.start_date.between(from_time,to_time))
					& ((Timesheet.status == "Submitted") | (Timesheet.status == "Billed"))
				)
			).run(as_dict=1)
	
	for data in timesheets:
		totals.append(data.total_hours)
	
	return sum(totals)
