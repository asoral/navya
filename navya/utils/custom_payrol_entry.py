import frappe
from frappe import _
from frappe import utils
from frappe.utils import add_days, getdate, formatdate,get_first_day
from hrms.payroll.doctype.payroll_entry.payroll_entry import PayrollEntry
from frappe import _
from frappe.utils import flt, time_diff_in_hours
from frappe.utils import (flt, getdate, get_first_day, add_months, add_days, formatdate, cstr, cint)
from frappe.utils import today
from datetime import date
import datetime
from datetime import date, timedelta
from hrms.payroll.doctype.payroll_entry.payroll_entry import get_existing_salary_slips


class CustomPayrollEntry(PayrollEntry):
	@frappe.whitelist()
	def fill_employee_details(self):
		self.set("employees", [])
		end_date=utils.today()
		start_date=str(get_first_day(end_date))
		print(start_date,'99999')
		employees = self.get_emp_list()
		if not employees:
			error_msg = _(
				"No employees found for the mentioned criteria:<br>Company: {0}<br> Currency: {1}<br>Payroll Payable Account: {2}"
			).format(
				frappe.bold(self.company),
				frappe.bold(self.currency),
				frappe.bold(self.payroll_payable_account),
			)
			if self.branch:
				error_msg += "<br>" + _("Branch: {0}").format(frappe.bold(self.branch))
			if self.department:
				error_msg += "<br>" + _("Department: {0}").format(frappe.bold(self.department))
			if self.designation:
				error_msg += "<br>" + _("Designation: {0}").format(frappe.bold(self.designation))
			if self.start_date:
				error_msg += "<br>" + _("Start date: {0}").format(frappe.bold(self.start_date))
			if self.end_date:
				error_msg += "<br>" + _("End date: {0}").format(frappe.bold(self.end_date))
			frappe.throw(error_msg, title=_("No employees found"))
			
		for d in employees:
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
			filters['employee']=d['employee']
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
			
			print(sum(total_hour_current),d['employee'])
			if sum(total_hour_current)>99:
				self.append("employees", d)
					
					
		self.number_of_employees = len(self.employees)
		if self.validate_attendance:
			return self.validate_employee_attendance()





@frappe.whitelist()
def add_deductions_emp_changes_pe(emp=None,start_date=None,end_date=None):
	return
	data=[]
	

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






