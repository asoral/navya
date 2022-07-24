# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _
from navya.navya.report.custom_time_sheet_summary.employee_billing import get_columns, get_data
from frappe.utils import (flt, getdate, get_first_day, add_months,get_last_day, add_days, formatdate, cstr, cint)
from frappe.utils import today
from datetime import date
import datetime
from erpnext.accounts.utils import get_fiscal_year
from datetime import date, timedelta

def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	first_day_of_this_month = date.today().replace(day=1) 
	last_day_prev_month = first_day_of_this_month - timedelta(days=1) 
	prev_month_name = last_day_prev_month.strftime("%B")
	todays_date = date.today()
	months_list={"January":31,"February":28,"March":31,"April":30,"May":31,"June":30,"July":31,"August":31,"September":30,"October":31,"November":30,"December":31} 
	days_last={"Monday":2,"Tuesday":3,"Wednesday":4,"Thursday":5,"Friday":6,"Saturday":7}
	days_current={"Monday":0,"Tuesday":1,"Wednesday":2,"Thursday":3,"Friday":4,"Saturday":5}
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	td=today()
	to_day_week_last=add_days(td,-days_last[t_day])
	from_day_week_last=add_days(to_day_week_last,-5)
	current_from_day_week=add_days(td,-days_current[t_day])
	if filters.filter_based_on=="Today":
		filters['from_date']=td
		filters['to_date']=td
	elif filters.filter_based_on=="Current Month":
		start_date=str(get_first_day(td))
		filters['from_date']=start_date
		filters['to_date']=td
	elif filters.filter_based_on=="Year":
		fy=get_fiscal_year()
		start_year=fy.get('year_start_date')
		finish_year = fy.get('year_end_date')
		filters['from_date']=start_year
		filters['to_date']=finish_year
	#elif filters.filter_based_on=="Last Month":
	#	date_list=[]
	#	date_list.append(todays_date.year)
	#	fetch_months=todays_date.month-1
	#	if fetch_months==1:
	#		add_zero="0"+str(fetch_months)
	#		date_list.append(add_zero)
	#	else:
	#		date_list.append(fetch_months)
	#	if months_list[prev_month_name]==31:
	#		start_date_months=str(date_list[0])+"-"+str(date_list[1])+"-"+"01"
	#		last_date_months=str(date_list[0])+"-"+str(date_list[1])+"-"+"31"
	
		#start_date=str(get_first_day(td))
	#	filters['from_date']=start_date_months
	#	filters['to_date']=last_date_months

	elif filters.filter_based_on=="Yesterday":
		ld=add_days(td,-1)
		filters['from_date']=ld
		filters['to_date']=ld

	elif filters.filter_based_on=="Last week":
		ld=add_days(td,-10)
		filters['from_date']=from_day_week_last
		filters['to_date']=to_day_week_last

	elif filters.filter_based_on=="This week":
		filters['from_date']=current_from_day_week
		filters['to_date']=td

	frappe.logger().debug(f"hhhhhhhh.....{filters}")
	data = get_data(filters)
	#data=[]
	return columns, data

