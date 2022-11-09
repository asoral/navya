import frappe
from frappe import _
from frappe.utils import flt
from frappe import utils
from frappe.utils import add_days, getdate, formatdate, get_first_day, date_diff,time_diff



def execute(filters=None):
	columns, data = [], []
	data = get_data(filters)
	columns = get_columns(filters)
	return columns, data





def get_data(filters):
	data=[]
	from datetime import date, timedelta
	frm=filters.from_date.split("-")
	to=filters.to_date.split("-")
	d1 = date(int(frm[0]),int(frm[1]),int(frm[2]))
	d2 = date(int(to[0]),int(to[1]),int(to[2]))
	delta = d2 - d1
	dates=[]
	for i in range(delta.days + 1):
		dates.append(str(d1 + timedelta(days=i)))

	dd=sorted(list(set(dates)))
	print(dd)
	#frappe.logger("my").debug(f"pppppppppwwwpppppphpours {dd}")
	for i in dd:
		emp=[]
		if filters.get("employee"):
			emp.append(filters.get("employee"))
		else:
			emps=frappe.db.get_list('Employee', pluck='name')
			for k in emps:emp.append(k)
		frappe.logger("my").debug(f"pppppppppwwwpppppphpours {emp}")
		#emp.remove("pardeep")
		for e in emp:
			ts=frappe.db.sql("""select sum(total_hours) as hrs,employee,employee_name from `tabTimesheet` where start_date='{}' and employee="{}" and docstatus=1 """.format(i,e),as_dict=1)
			frappe.logger("my").debug(f"pppppppppwwwpppppphpours {e}")
			frappe.logger("my").debug(f"pppppppppwwwpppppphpours {i}")
			if len(ts)!=0:
				if ts[0]['hrs']!=None:
					data.append({"employee":e,"ename":ts[0]['employee_name'],"hrs":round(float(ts[0]['hrs']),2),"dates":i})

	return data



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
					"fieldname": "ename",
					"fieldtype": "Data",
					"width":120,
				},
				{
					"label": _("Total Hours"),
					"fieldname": "hrs",
					"fieldtype": "Data",
					"width":100,
				},
								{
					"label": _("Date"),
					"fieldname": "dates",
					"fieldtype": "Data",
					"width":180,
				},
		]
