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
	def create_salary_slips(self):
		self.check_permission("write")
		employees = [emp.employee for emp in self.employees]
		if employees:
			args = frappe._dict(
				{
					"salary_slip_based_on_timesheet": self.salary_slip_based_on_timesheet,
					"payroll_frequency": self.payroll_frequency,
					"start_date": self.start_date,
					"end_date": self.end_date,
					"company": self.company,
					"posting_date": self.posting_date,
					"deduct_tax_for_unclaimed_employee_benefits": self.deduct_tax_for_unclaimed_employee_benefits,
					"deduct_tax_for_unsubmitted_tax_exemption_proof": self.deduct_tax_for_unsubmitted_tax_exemption_proof,
					"payroll_entry": self.name,
					"exchange_rate": self.exchange_rate,
					"currency": self.currency,
				}
			)

		if len(employees) > 30:
			frappe.enqueue(create_salary_slips_for_employees, timeout=600, employees=employees, args=args)

		else:
			create_salary_slips_for_employees(employees, args, publish_progress=False)
			# since this method is called via frm.call this doc needs to be updated manually
			self.reload()
	
	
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
def create_salary_slips_for_employees(employees, args, publish_progress=True):

	salary_slips_exists_for = get_existing_salary_slips(employees, args)
	count = 0
	salary_slips_not_created = []
	for emp in employees:
		if emp not in salary_slips_exists_for:
			args.update({"doctype": "Salary Slip", "employee":emp,})
			ss = frappe.get_doc(args)
			ss.insert()
			#new code here
			se_amt=[]
			tb=add_deductions_emp_changes_pe(emp,args['start_date'],args['end_date'])
			for j in tb:
				row=ss.append("deductions",{})
				row.salary_component=j['salary_component']
				row.amount=j['amount']
				if j['salary_component']=="Security Deduction":
					se_amt.append(j['less_hours'])

			if se_amt:
				ss.set("security_hours",se_amt[0])

			ss.save()

			count += 1
			if publish_progress:
				frappe.publish_progress(count * 100 / len(set(employees) - set(salary_slips_exists_for)),
				title=_("Creating Salary Slips..."),
				)

		else:
			salary_slips_not_created.append(emp)


	payroll_entry = frappe.get_doc("Payroll Entry", args.payroll_entry)
	payroll_entry.db_set("salary_slips_created", 1)
	payroll_entry.notify_update()

	if salary_slips_not_created:
		frappe.msgprint(
           		 _(
                		"Salary Slips already exists for employees {}, and will not be processed by this payroll."
           		 ).format(frappe.bold(", ".join([emp for emp in salary_slips_not_created]))),
           			 title=_("Message"),
           		 indicator="orange",
        )





@frappe.whitelist()
def add_deductions_emp_changes_pe(emp=None,start_date=None,end_date=None):
	data=[]
	if emp==None:
		return


	salary_struct=frappe.db.sql("""select salary_structure from `tabSalary Structure Assignment` where employee="{}" """.format(emp),as_dict=1)
	if len(salary_struct)==0:
		return

	get_rate=frappe.db.sql("""select hour_rate from `tabSalary Structure` where name="{}" """.format(salary_struct[0]['salary_structure']),as_dict=1)
	if len(get_rate)==0:
		return

	hrr=frappe.db.sql("""select DISTINCT start_date from `tabTimesheet` where employee="{}" and start_date between "{}"  and "{}"  """.format(emp,start_date,end_date),as_dict=1)
	if len(hrr)!=0:
		hrss=len(hrr)
	else:
		hrss=0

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
		
	# if emp:
	# 	ts=frappe.db.sql(""" select DISTINCT COUNT(start_date) as nod from `tabTimesheet` where employee='{}' and docstatus=1 and today_day='Sunday' """.format(doc.employee),as_dict=1)
	# 	if len(ts)!=0:
	# 		final_addition=2* ts[0]['nod']
	# 		final_lock=hour_rate * final_addition
	# 		row=doc.append("earnings",{})
	# 		row.salary_component="Sunday Compensation"
	# 		row.amount=final_lock


	return  data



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






