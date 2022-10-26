from __future__ import unicode_literals
import frappe
import datetime
import json
from frappe import _, bold
from frappe.model.mapper import get_mapped_doc
from frappe.model.document import Document
from frappe.utils import (flt, cint, time_diff_in_hours, get_datetime, getdate,
	get_time, add_to_date, time_diff, add_days, get_datetime_str, get_link_to_form, time_diff_in_seconds)

from erpnext.manufacturing.doctype.manufacturing_settings.manufacturing_settings import get_mins_between_operations

from erpnext.manufacturing.doctype.job_card.job_card import  JobCard
from erpnext.manufacturing.doctype.job_card.job_card import  *

class OverlapError(frappe.ValidationError): pass

class OperationMismatchError(frappe.ValidationError): pass
class OperationSequenceError(frappe.ValidationError): pass
class JobCardCancelError(frappe.ValidationError): pass


class CustomJobCard(JobCard):
	def validate_time_logs(self):
		self.total_time_in_mins = 0.0
		self.total_completed_qty = 0.0

		if self.get('time_logs'):
			for d in self.get('time_logs'):
				if get_datetime(d.from_time) > get_datetime(d.to_time):
					frappe.throw(_("Row {0}: From time must be less than to time").format(d.idx))

				data = self.get_overlap_for(d)
				if data and d.idx!=1:
					frappe.throw(_("Row {0}: From Time and To Time of {1} is overlapping with {2}")
						.format(d.idx, self.name, data.name), OverlapError)

				if d.from_time and d.to_time and d.employee!=None:
					d.time_in_mins = time_diff_in_hours(d.to_time, d.from_time) * 60
					self.total_time_in_mins += d.time_in_mins



				if d.completed_qty and not self.sub_operations:
					self.total_completed_qty += d.completed_qty

			self.total_completed_qty = flt(self.total_completed_qty, self.precision("total_completed_qty"))

		for row in self.sub_operations:
			self.total_completed_qty += row.completed_qty

		if  self.total_time_in_mins!=None and self.expected_time!=None:
			extra_times=float(self.total_time_in_mins - self.expected_time)
			self.extra_time=round(extra_times,3)

	def get_overlap_for(self, args, check_next_available_slot=False):
		production_capacity = 1
		emp=args.get("employee")
		frappe.logger().debug(f"emppppppppppppppppppppppppp {emp}")

		if self.workstation:
			production_capacity = frappe.get_cached_value("Workstation",
				self.workstation, 'production_capacity') or 1
			validate_overlap_for = " and jctl.employee is not null and jc.workstation = %(workstation)s "

		if args.get("employee"):
			# override capacity for employee
			production_capacity = 1
			validate_overlap_for = " and jctl.employee = %(employee)s "

		extra_cond = ''
		if check_next_available_slot:
			extra_cond = " or (%(from_time)s <= jctl.from_time and %(to_time)s <= jctl.to_time)"

		existing = frappe.db.sql("""select jc.name as name, jctl.to_time from
			`tabJob Card Time Log` jctl, `tabJob Card` jc where jctl.parent = jc.name and
			(
				(%(from_time)s > jctl.from_time and %(from_time)s < jctl.to_time) or
				(%(to_time)s > jctl.from_time and %(to_time)s < jctl.to_time) or
				(%(from_time)s <= jctl.from_time and %(to_time)s >= jctl.to_time) {0}
			)
			and jctl.name != %(name)s and jc.name != %(parent)s and jc.docstatus < 2 {1}
			order by jctl.to_time desc limit 1""".format(extra_cond, validate_overlap_for),
			{
				"from_time": args.from_time,
				"to_time": args.to_time,
				"name": args.name or "No Name",
				"parent": args.parent or "No Name",
				"employee": args.get("employee"),
				"workstation": self.workstation
			}, as_dict=True)

		if existing and production_capacity > len(existing):
			return

		return existing[0] if existing else None
	

	def add_time_log(self, args):
		#check sequence of oprations custom code
		wo_doc=frappe.get_doc("Work Order",self.work_order)
		ops=[]
		for i in wo_doc.operations:ops.append(i.operation)
		idx_ops=ops.index(self.operation)
		#if idx_ops!=0:
			#get_op_wo=ops[idx_ops-1]
			#get_job_card=frappe.db.sql(""" select name from `tabob Card` where work_order="{}" and operation="{}" and status!="Completed"  """.format(self.work_order,get_op_wo),as_dict=1)
			#if len(get_job_card)!=0:
				#msg="Operation {0}: पहले  complete करना होगा".format(get_op_wo)
				#frappe.throw(msg)

		last_row = []
		employees = args.employees
		if isinstance(employees, str):
			employees = json.loads(employees)

		if self.time_logs and len(self.time_logs) > 0:
			last_row = self.time_logs[-1]

		self.reset_timer_value(args)
		if last_row and args.get("complete_time"):
			for row in self.time_logs:
				if not row.to_time:
					row.update({
						"to_time": get_datetime(args.get("complete_time")),
						"operation": args.get("sub_operation"),
						"completed_qty": args.get("completed_qty") or 0.0
					})
		elif args.get("start_time"):
			new_args = frappe._dict({
				"from_time": get_datetime(args.get("start_time")),
				"operation": args.get("sub_operation"),
				"completed_qty": 0.0
			})

			if employees:
				for name in employees:
					new_args.employee = name.get('employee')
					self.add_start_time_log(new_args)
			else:
				self.add_start_time_log(new_args)

		if not self.employee and employees:
			self.set_employees(employees)

		if self.status == "On Hold":
			self.current_time = time_diff_in_seconds(last_row.to_time, last_row.from_time)


		if self.get('time_logs'):
			for d in self.get('time_logs'):
				if d.to_time and d.from_time and d.idx!=1:
					hours_flag=time_diff_in_hours(d.to_time,d.from_time)
					if int(hours_flag) >9:
						frappe.throw(_("Row {0}: मैं आपका समय  9 घंटे  से जायदा हो रहा है | इस मैं बदलाव करो ").format(d.idx))
				if d.timesheet==0 and d.employee and d.to_time and d.from_time and d.idx!=1:
					print()
					#make_timesheet(d.from_time,d.to_time,d.employee,self.name,d.time_in_mins)
					#d.db_set("timesheet",1, update_modified=False)
				if get_datetime(d.from_time) > get_datetime(d.to_time):
					frappe.throw(_("Row {0}: From time must be less than to time").format(d.idx))

				data = self.get_overlap_for(d)
				if data:
					frappe.throw(_("Row {0}: From Time and To Time of {1} is overlapping with {2}")
						.format(d.idx, self.name, data.name), OverlapError)

		self.save()





@frappe.whitelist()
def make_timesheet(from_time=None,to_time=None,employee=None,jc=None,time_in_mins=None):
	check_hours=int(time_in_mins/60.0)
	if from_time and to_time and employee:
		try:
			make_timesheet = frappe.get_doc({
				"doctype":"Timesheet",
				"job_card":jc,
				"employee":employee,
			})
			row=make_timesheet.append('time_logs', {})
			row.activity_type="Job Card"
			#frappe.logger().debug(f"0000000000=================")
			if int(check_hours)>9:
				split_time=to_time.split(" ")
				add_to_time=split_time[0]+" "+"07:30:00"
				get_hours=time_diff_in_hours(add_to_time,from_time)
				row.hours=get_hours
				row.to_time=add_to_time
			else:
				get_hours=time_diff_in_hours(to_time,from_time)
				row.hours=get_hours
				row.to_time=to_time

			row.from_time=from_time
			row.completed=1
			row.job_card=jc
			row.source_type="scheduled"
			make_timesheet.insert()
			make_timesheet.submit()

		except  Exception as e:
			pass






@frappe.whitelist()
def make_timesheet_cron_jc():
	from frappe.utils import today
	jc_cron=frappe.db.sql("""select from_time,parent,idx from `tabJob Card Time Log` where cast(from_time as date)="{}" and to_time is null   """.format(today()),as_dict=1)
	if len(jc_cron)!=0:
		for  jc in jc_cron:
			jc_times=frappe.get_doc("Job Card",jc['parent'])
			for tb in  jc_times.time_logs:
				tb.db_set("to_time",today(), update_modified=False)
				if tb.employee:
					make_timesheet_cron(tb.from_time ,today(),tb.employee,jc['parent'])
				else:
					if len(jc_times.employee)!=0:
						emp=jc_times[0].employee
						make_timesheet_cron(tb.from_time ,today(),emp,jc['parent'])
				tb.db_set("timesheet",1, update_modified=False)




@frappe.whitelist()
def make_timesheet_cron(from_time=None,to_time=None,employee=None,jc=None,time_in_mins=None):
	check_hours=int(time_in_mins/60.0)
	if from_time and to_time and employee:
		try:
			make_timesheet = frappe.get_doc({
				"doctype":"Timesheet",
				"job_card":jc,
				"employee":employee,
			})
			row=make_timesheet.append('time_logs', {})
			row.activity_type="Job Card"
			#frappe.logger().debug(f"0000000000=================")
			if int(check_hours)>9:
				split_time=to_time.split(" ")
				add_to_time=split_time[0]+" "+"07:30:00"
				get_hours=time_diff_in_hours(add_to_time,from_time)
				row.hours=get_hours
				row.to_time=add_to_time

			else:
				get_hours=time_diff_in_hours(to_time,from_time)
				row.hours=get_hours
				row.to_time=to_time

			row.from_time=from_time
			row.completed=1
			row.job_card=jc
			row.source_type="scheduled"
			make_timesheet.insert()
			make_timesheet.submit()

		except  Exception as e:
			pass

