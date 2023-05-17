import frappe
from hrms.payroll.doctype.salary_slip.salary_slip import SalarySlip
from frappe.model.naming import make_autoname

class CustomSalarySlip(SalarySlip):
	def autoname(self):
		self.series = "Work Slip/{0}/.#####".format(self.employee)
		self.name = make_autoname(self.series)

