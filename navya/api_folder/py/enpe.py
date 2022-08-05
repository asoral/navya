import frappe
from dateutil.relativedelta import relativedelta
from frappe import _
from frappe.desk.reportview import get_filters_cond, get_match_cond
from frappe.model.document import Document
from frappe.utils import (
	DATE_FORMAT,
	add_days,
	add_to_date,
	cint,
	comma_and,
	date_diff,
	flt,
	get_link_to_form,
	getdate,
)

import erpnext
from erpnext.accounts.doctype.accounting_dimension.accounting_dimension import (
	get_accounting_dimensions,
)
from erpnext.accounts.utils import get_fiscal_year
from erpnext.hr.doctype.employee.employee import get_holiday_list_for_employee
from erpnext.payroll.doctype.payroll_entry.payroll_entry import *


@frappe.whitelist()
def fill_employee_details(self):
	self.set("employees", [])
	frappe.throw("hey")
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
		self.append("employees", d)

	self.number_of_employees = len(self.employees)
	if self.validate_attendance:
		return self.validate_employee_attendance()



@frappe.whitelist()
def remove_emp_108hours(doc,method):
	days_not=[]
	#emp=doc.employees
	emp_not=[]
	from frappe import utils
	from frappe.utils import add_days, getdate, formatdate,get_first_day
	end_date=utils.today()
	start_date=str(get_first_day(end_date))
	if doc.employees:
		for i in doc.employees:
			#frappe.logger("my").debug(f"silvit_atssiiiii.... {doc.employees[0].employee}")
			#del doc.employees[0].employee
			hours=frappe.db.sql("""select sum(total_hours) as hrs,employee from `tabTimesheet` where employee="{}" and start_date between "{}" and "{}" and docstatus=1 """.format(i.employee,start_date,end_date),as_dict=1)
			if len(hours)!=0:
				if hours[0]['hrs']!=None:
					if int(hours[0]['hrs'])<109:
						frappe.logger("my").debug(f"silvit_atssiiiii.... {int(hours[0]['hrs'])}")
						frappe.logger("my").debug(f"silvit_atssiiiii.... {i.employee}")
						emp_not.append(i.employee)
						days_not.append(i)
				else:
					days_not.append(i)
					emp_not.append(i.employee)

	[doc.employees.remove(d) for d in days_not]
	empstr=",".join(emp_not)
	frappe.logger("my").debug(f"silvit_atssiiiii.... {emp_not}")
	msg="These Employees have not completed 108 hours of this month-> {}".format(empstr)
	if emp_not:
		frappe.msgprint(msg)






@frappe.whitelist()
def remove_emp_108hours_oneemp(doc,method):
	days_not=[]
	emp_not=[]
	from frappe import utils
	from frappe.utils import add_days, getdate, formatdate,get_first_day
	end_date=utils.today()
	emps=[]
	emps.append(doc.employee)
	start_date=str(get_first_day(end_date))
	if doc.employee:
		for i in emps:
			hours=frappe.db.sql("""select sum(total_hours) as hrs,employee from `tabTimesheet` where employee="{}" and start_date between "{}" and "{}" and docstatus=1 """.format(i,start_date,end_date),as_dict=1)
			if len(hours)!=0:
				if hours[0]['hrs']!=None:
					if int(hours[0]['hrs'])<109:
						frappe.throw('108 hours not complete of this month')
				else:
					frappe.throw("108 hours not complete of this month")
