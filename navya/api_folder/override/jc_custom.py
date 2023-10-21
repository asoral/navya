from __future__ import unicode_literals
import frappe
import datetime
import json
from frappe import utils
from frappe import _, bold
from frappe.utils import date_diff
from frappe.model.mapper import get_mapped_doc
from frappe.model.document import Document
from frappe.utils import (flt, cint, time_diff_in_hours, get_datetime, getdate,
	get_time, add_to_date, time_diff, add_days, get_datetime_str, get_link_to_form, time_diff_in_seconds)

from erpnext.manufacturing.doctype.manufacturing_settings.manufacturing_settings import get_mins_between_operations

from erpnext.manufacturing.doctype.job_card.job_card import  JobCard
from erpnext.manufacturing.doctype.job_card.job_card import  *
from navya.api_folder.py.logs import create_timesheets_log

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
				if get_datetime(d.from_time) > get_datetime(d.to_time) and d.idx!=1:
					frappe.throw(_("Row {0}: From time must be less than to time").format(d.idx))
					#frappe.logger().debug(f"loggerpktime {d.idx}")
				if d.idx!=1:
					data = self.get_overlap_for(d)
					if data:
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
		frappe.logger().debug(f"tkaaaaaaaaaaaaaaaaaaaaaaa {args}")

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
		if self.get('time_logs'):
			for d in self.get('time_logs'):
				if get_datetime(d.from_time) > get_datetime(d.to_time):
					frappe.throw(_("Row {0}: From time must be less than to time").format(d.idx))

				if d.idx!=1:
					data = self.get_overlap_for(d)
					if data:
						frappe.throw(_("Row {0}: From Time and To Time of {1} is overlapping with {2}")
							.format(d.idx, self.name, data.name), OverlapError)


		wo_doc=frappe.get_doc("Work Order",self.work_order)
		ops=[]
		for i in wo_doc.operations:ops.append(i.operation)
		idx_ops=ops.index(self.operation)
		if idx_ops!=0:
			get_op_wo=ops[idx_ops-1]
			get_job_card=frappe.db.sql(""" select name from `tabJob Card` where work_order="{}" and operation="{}" and status!="Completed"  """.format(self.work_order,get_op_wo),as_dict=1)
			if len(get_job_card)!=0:
				msg="Operation {0}: पहले  complete करना होगा".format(get_op_wo)
				#frappe.throw(msg)

		last_row = []
		employees = args.employees
		if isinstance(employees, str):
			employees = json.loads(employees)

		if self.time_logs and len(self.time_logs) > 0:
			last_row = self.time_logs[-1]
			#print(last_row,44)

		self.reset_timer_value(args)
		if last_row and args.get("complete_time"):
			for row in self.time_logs:
				if not row.to_time:
					row.update({
						"to_time": get_datetime(args.get("complete_time")),
						"operation": args.get("sub_operation"),
						"completed_qty": args.get("completed_qty") or 0.0
					})
					#custom
					submit_timesheet(jc=self.name)

		elif args.get("start_time"):
			#print('sss')
			new_args = frappe._dict({
				"from_time": get_datetime(args.get("start_time")),
				"operation": args.get("sub_operation"),
				"completed_qty": 0.0
			})

			if employees:
				for name in employees:
					new_args.employee = name.get('employee')
					self.add_start_time_log(new_args)
					#custom
					insert_timesheet(jc=self.name)
			else:
				self.add_start_time_log(new_args)
				#custom
				insert_timesheet(jc=self.name)

		if not self.employee and employees:
			self.set_employees(employees)

		if self.status == "On Hold":
			self.current_time = time_diff_in_seconds(last_row.to_time, last_row.from_time)

		self.save()


#-----------------

@frappe.whitelist()
def make_timesheet(from_time=None,to_time=None,employee=None,jc=None,time_in_mins=None):
	check_hours=int(time_in_mins/60.0)
	if from_time and to_time and employee:
		f=str(from_time).split(" ")
		t=str(to_time).split(" ")
		f1=f[1].split(":")
		t1=t[1].split(":")
		digit=[]
		smin=int(t1[1])
		digit.append(int(f1[0]))
		digit.append(int(t1[0]))
		dicts=[]
		if digit[0]<14 and digit[1]>13:
			d={}
			from frappe import utils
			tday=utils.today()
			d['from_time']=from_time
			d['to_time']=tday+" "+"13:30:00"
			dicts.append(d)
			f={}
			f['from_time']=tday+" "+"14:00:00"
			f['to_time']=to_time
			dicts.append(f)

		if digit[1]==13 and smin>30:
			d={}
			from frappe import utils
			tday=utils.today()
			d['from_time']=from_time
			d['to_time']=tday+" "+"13:30:00"
			dicts.append(d)


		if len(dicts)!=0:
			for p in dicts:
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
						split_time=p['to_time'].split(" ")
						add_to_time=split_time[0]+" "+"07:30:00"
						get_hours=time_diff_in_hours(add_to_time,p['from_time'])
						row.hours=get_hours
						row.to_time=add_to_time
					else:
						get_hours=time_diff_in_hours(p['to_time'],p['from_time'])
						row.hours=get_hours
						row.to_time=p['to_time']

					row.from_time=p['from_time']
					row.completed=1
					row.job_card=jc
					row.source_type="scheduled"
					make_timesheet.insert()
					make_timesheet.submit()

				except  Exception as e:
					pass

		if len(dicts)==0:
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









#---------------


@frappe.whitelist()
def make_timesheet_old(from_time=None,to_time=None,employee=None,jc=None,time_in_mins=None):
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
				td=today()
				tb.db_set("to_time",td, update_modified=False)
				if tb.employee:
					make_timesheet_cron(tb.from_time ,today(),tb.employee,jc['parent'])
					tb.db_set("timesheet",1, update_modified=False)

			jc_times.save()




@frappe.whitelist()
def make_timesheet_cron(from_time=None,to_time=None,employee=None,jc=None,time_in_mins=None):
	hr=time_diff_in_hours(to_time,from_time)
	check_hours=int(hr)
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
def make_time_log_custom():
	from frappe.utils import  now
	from frappe.utils import  today
	jc_cron=frappe.db.sql("""select from_time,parent,idx from `tabJob Card Time Log` where cast(from_time as date)="{}" and to_time is null   """.format(today()),as_dict=1)
	dict_list=[]
	for  jc in jc_cron:
		jc_dict={}
		jc_dict['job_card_id']=jc['parent']
		jc_dict['complete_time']=now()
		jc_dict['status']="On Hold"
		dict_list.append(jc_dict)

	print(dict_list,566)
	for args  in dict_list:
		if isinstance(args, str):
			args = json.loads(args)
			print(args,542)

		args = frappe._dict(args)
		doc = frappe.get_doc("Job Card", args.job_card_id)
		doc.validate_sequence_id()
		doc.add_time_log(args)

	frappe.db.commit()



#timesheet calls
@frappe.whitelist()
def insert_timesheet(jc=None):
	if not jc:
		return
	
	emps=[]
	jcdoc=frappe.get_doc("Job Card",jc)
	for i in jcdoc.employee:
		if i.employee not in emps:
			user=frappe.session.user
			from_time=utils.now()
			split_time=str(from_time).split(" ")
			get_time=split_time[1].split(":")
			hour=int(get_time[0])
			minute=int(get_time[1])
			if hour==13:
				if 39>minute:
					continue
			make_timesheet = frappe.get_doc({
				"doctype":"Timesheet",
				"job_card":jc,
				"without_source":1,
				"employee":i.employee
			})
			
			row=make_timesheet.append('time_logs', {})
			row.from_time=from_time
			row.activity_type="Job Card"
			row.source_type="scheduled"
			row.job_card=jc
			try:
				make_timesheet.insert()
				emps.append(i.employee)
				
			except Exception as e:
				create_timesheets_log(error_result=e,method="insert",jc=jc,from_time=from_time)



@frappe.whitelist()
def submit_timesheet(jc=None):
	if not jc:
		return
	user=frappe.session.user
	to_time=utils.now()
	start_date=utils.today()
	get_ts=frappe.db.sql("""select DISTINCT name from `tabTimesheet` where docstatus=0 and job_card='{}'   """.format(jc),as_dict=1)
	if len(get_ts)!=0:
		for i in get_ts:
			thrs=[]
			ts=frappe.get_doc("Timesheet",i['name'])
			for td in ts.time_logs:
				ddiff=int(date_diff(str(to_time),str(td.from_time)))
				if ddiff>0:
					continue
				split_timet=str(td.from_time).split(" ")
				get_timet=split_timet[1].split(":")
				td_close=str(to_time).split(" ")
				td_closet=td_close[1].split(":")
				hourt=int(get_timet[0])
				minutet=int(get_timet[1])
				if hourt==13:
					if 39>minutet:
						continue
				if 13>hourt and int(td_closet[0])>13:
					continue
				hours=time_diff_in_hours(to_time,td.from_time)
				if hours<0:
					ts.delete()
					continue
				if td.from_time and hours >0:
					td.set("to_time",to_time)
					td.set("completed",1)
					td.set("source_type","scheduled")
					td.set("hours",float(hours))
					try:
						ts.submit()
						continue
					except:
						create_timesheets_log(method="submit",jc=ts.job_card,from_time=ts.time_logs[0].from_time,to_time=to_time,error_result=ts.employee)
						continue





	




