import frappe
from frappe import _
from erpnext.payroll.doctype.payroll_entry.payroll_entry import PayrollEntry
from erpnext.payroll.doctype.payroll_entry.payroll_entry import get_existing_salary_slips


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
def create_salary_slips_for_employees(employees, args, publish_progress=True):

	salary_slips_exists_for = get_existing_salary_slips(employees, args)
	count = 0
	salary_slips_not_created = []
	for emp in employees:
		if emp not in salary_slips_exists_for:
			args.update({"doctype": "Salary Slip", "employee": emp,})
			ss = frappe.get_doc(args)
			ss.insert()
			#new code here
			tb=add_deductions_emp_changes_pe(emp,args['start_date'])
			for j in tb:
				row=ss.append("deductions",{})
				row.salary_component=j['salary_component']
				row.amount=j['amount']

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
def add_deductions_emp_changes_pe(emp=None,start_date=None):
	data=[]
	if emp==None:
		return


	salary_struct=frappe.db.sql("""select salary_structure from `tabSalary Structure Assignment` where employee="{}" """.format(emp),as_dict=1)
	if len(salary_struct)==0:
		return

	get_rate=frappe.db.sql("""select hour_rate from `tabSalary Structure` where name="{}" """.format(salary_struct[0]['salary_structure']),as_dict=1)
	if len(get_rate)==0:
		return

	hour_rate=get_rate[0]['hour_rate']
	hours=(hour_rate/2)*25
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

	return  data
