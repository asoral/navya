from __future__ import unicode_literals
import frappe, erpnext
from frappe.model.document import Document
from dateutil.relativedelta import relativedelta
from frappe.utils import cint, flt, add_days, getdate, add_to_date, DATE_FORMAT, date_diff, comma_and
from frappe import _
from erpnext.accounts.utils import get_fiscal_year
from erpnext.hr.doctype.employee.employee import get_holiday_list_for_employee
from frappe.desk.reportview import get_match_cond, get_filters_cond
from erpnext.accounts.doctype.accounting_dimension.accounting_dimension import get_accounting_dimensions
from erpnext.payroll.doctype.payroll_entry.payroll_entry import PayrollEntry
from erpnext.payroll.doctype.payroll_entry.payroll_entry import *


class CustomPayrollEntry(PayrollEntry):
	@frappe.whitelist()
	def create_salary_slips(self):
		"""
			Creates salary slip for selected employees if already not created
		"""
		self.check_permission('write')
		employees = [emp.employee for emp in self.employees]
		from frappe import utils
		today_date=utils.today()
		emp_flag=[]
		split_date=today_date.split("-")
		end_date=split_date[0]+"-"+split_date[1]+"-"+"12"
		start_date=split_date[0]+"-"+split_date[1]+"-"+"01"
		#frappe.logger().debug(f"llllllllllll---{employees} {start_date}  {end_date}")
		frappe.logger().debug(f"pkaaaaaaaaaaaaaaaaaaaaaa   {employees}")
		#frappe.throw("aaaaa")
		
		#for  emp in employees:
		#	data=frappe.db.sql("""select DISTINCT start_date from `tabTimesheet` where employee="{}" and start_date between "{}" and "{}" """.format(emp, start_date,end_date),as_dict=1 )
		#	data_date=[]
		#	if len(data)!=0:
				#for  dt in data:
				#	data_date.append(str(dt['start_date']))
		#		frappe.logger().debug(f"pkaaaaaaaaaaaa   {data_date}")
		#		data_set=list(set(data_date))
				#frappe.logger().debug(f"pkaaaaaaaaaalenghth   {}")
		#		if len(data) <13:
		#			frappe.logger().debug(f"llllllllllll{len(data_set)}  {emp}")
					#emps=str(emp)
		#			emp_flag.append(emp)
		#			employees.remove(emp)
		#	else:
		#		emps=str(emp)
		#		employees.remove(emp)
	


		if emp_flag:
			msg="Some Employees {}  have not completed 12 days of this months".format(",".join(emp_flag))
			frappe.msgprint(msg)

		#frappe.throw("a")
		if employees:
			args = frappe._dict({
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
				"currency": self.currency
			})
			if len(employees) > 30:
				frappe.enqueue(create_salary_slips_for_employees, timeout=600, employees=employees, args=args)
			else:
				create_salary_slips_for_employees(employees, args, publish_progress=False)
				# since this method is called via frm.call this doc needs to be updated manually
				self.reload()





