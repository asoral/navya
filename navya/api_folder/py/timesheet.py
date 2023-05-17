import frappe
import json
from frappe.model.mapper import get_mapped_doc
from frappe import utils
from datetime import datetime
from frappe.utils import time_diff,now,today,time_diff_in_hours,add_to_date
from navya.utils.test import get_last_month_date,get_all_sunday_of_yr
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_to_date, flt, get_datetime, getdate, time_diff_in_hours



@frappe.whitelist()
def check_from_time_ts(doc,method):
	pass
	#if doc.time_logs:
	#	if doc.time_logs[0].from_time=!=None:
	#		check=frappe.db.sql(""" select parent from `tabTimesheet Detail` where  from_time="{}" between   """)





@frappe.whitelist()
def check_urgent_task(doc,method):
	logged_user=frappe.get_roles(frappe.session.user)
	admin_roles=['Administrator','Managing Director','Amintegral item manager']
	logged_user_dict,admin_roles_dict=set(logged_user),set(admin_roles)
	super_role=list(admin_roles_dict.intersection(logged_user_dict))
	return
	if doc.job_card==None and doc.task and doc.without_source==0:
		tk=frappe.db.sql("""select name,to_continue,is_urgent from `tabTask` where name="{}"    """.format(doc.task),as_dict=1)
		if len(tk)!=0:
			if tk[0]['is_urgent']==0:
				if tk[0]['to_continue']==0:
					frappe.throw("ये जरुरी Task  नहीं है ")





@frappe.whitelist()
def check_source_type(doc,method):
	logged_user=frappe.get_roles(frappe.session.user)
	#admin_roles=['Administrator','Managing Director','Amintegral item manager']
	admin_roles=["task"]
	logged_user_dict,admin_roles_dict=set(logged_user),set(admin_roles)
	super_role=list(admin_roles_dict.intersection(logged_user_dict))
	if doc.developer_forum==None and doc.sample==None and doc.drawing==None and doc.without_source==0 and doc.maintenance_visit==None and  doc.task==None and doc.event_name==None and  doc.event==None and doc.job_card==None and  doc.sales_order==None and doc.pattern==None and doc.photos_shoot==None:
		frappe.throw("कोई भी Source Type  नहीं है ")



@frappe.whitelist()
def item_required_ts(doc,method):
	if doc.task:
		tk=frappe.db.sql("""select name from `tabTask` where name="{}" and is_template=1 """.format(doc.task),as_dict=1)
		if len(tk)!=0:
			return

	tk_item=frappe.db.sql("""select name from `tabTask` where name="{}" and without_item=1 or item is null  """.format(doc.task),as_dict=1)
	if not doc.item and doc.without_source==0 and len(tk_item)==0:
		frappe.throw("आइटम नहीं है आपके Timesheet में।")



@frappe.whitelist()
def submit_timesheet_friday():
	import datetime
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	if t_day=="Friday":
		ts=frappe.db.sql("""select name,employee from `tabTimesheet` where docstatus=0 """,as_dict=1)
		if len(ts)!=0:
			for  i in  ts:
				emp=frappe.db.sql("""select  name from `tabEmployee` where off_weekday="namazi" and name="{}"  """.format(i['employee']),as_dict=1)
				if len(emp)!=0:
					tdoc=frappe.get_doc("Timesheet",i['name'])
					tdoc.submit()







@frappe.whitelist()
def make_ts_events(source_name, target_doc=None):

	target_doc = get_mapped_doc("Events", source_name,
                {"Events": {
                        "doctype": "Timesheet",
                                "field_map": {
                                "event_name": "event_name"

                         }


	}}, target_doc)
	return target_doc







@frappe.whitelist()
def missing_time_slot(doc,method):
	duty_time=[9,10,11,12,13,14,15,16,17,18,19,20,21,22]
	from_time=doc.time_logs[0].from_time
	to_time=doc.time_logs[0].to_time
	f_two=from_time.split(" ")
	t_to=to_time.split(" ")
	f_date=f_two[0]
	t_date=t_to[0]
	f_time=f_two[1].split(":")
	t_time=t_to[1].split(":")
	f_min=int(f_time[1])
	t_min=int(t_time[1])
	f_hr=int(f_time[0])
	t_hr=int(t_time[0])
	f_idx=duty_time.index(f_hr)
	t_idx=duty_time.index(t_hr)
	miss_from=duty_time[:f_idx]
	miss_to=duty_time[:t_idx]
	if len(miss_from)>1:
		f_min_sub=f_min-2
		from_time_add=f_date+" "+str(f_min_sub)+":"+"01"+":"+"00"




@frappe.whitelist()
def  validate_overtime(doc,method):
	to_time_now=now()
	split=to_time_now.split(" ")
	get_time_split=split[1].split(":")
	hour=int(get_time_split[0])
	minute=int(get_time_split[1])
	import datetime
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	if t_day=="Sunday":
		checkovertime(doc.employee,doc.start_date)

	else:
		if hour==19 and  minute>28:
			checkovertime(doc.employee,doc.start_date)
		if  hour >19 :
			checkovertime(doc.employee,doc.start_date)






@frappe.whitelist()
def checkovertime(employee=None,start_date=None):
	today_date=utils.today()
	if employee and start_date==today_date:
		schduled_date=frappe.db.sql("""select name from `tabScheduled Planner` where "{}" between from_date and to_date limit 1 """.format(start_date),as_dict=1)
		if len(schduled_date)!=0:
			get_sp=frappe.get_doc("Scheduled Planner",schduled_date[0]['name'])
			emp=[]
			for e in  get_sp.employee:
				emp.append(e.employee)

			frappe.logger().debug(f"jkkkkkkk-------- {emp}")
			if  employee not in emp:
				frappe.throw("Overtime आपको  आज लगाने की अनुमति नहीं है ")

		else:
			frappe.throw("Overtime आपको  आज लगाने की अनुमति नहीं है ")





@frappe.whitelist()
def only_make_template_ts(doc,method):
	#user=frappe.db.get_value("User",{"name":frappe.session.user},"email")
	if doc.employee=="HR-EMP-00017":
		if not doc.item:
			frappe.throw("Item required for Timesheet")
		if doc.item:
			tm=frappe.db.sql("""select name from `tabItem` where name="{}"  and has_variants=1 and variant_of is null  """.format(doc.item),as_dict=1)
			if len(tm)==0:
				frappe.throw("Choose only template Item")





@frappe.whitelist()
def get_item_sorces(doc,method):
	if doc.maintenance_visit:
		get_item=frappe.db.sql("""select item_code from `tabMaintenance Visit Purpose` where parent="{}" limit 1 """.format(doc.maintenance_visit),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])

	if doc.pattern:
		get_item=frappe.db.sql("""select item_code from `tabPattern` where name="{}" limit 1 """.format(doc.pattern),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])

	if doc.sample:
		get_item=frappe.db.sql("""select item_code from `tabSample` where name="{}" limit 1 """.format(doc.sample),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])

	if doc.drawing:
		get_item=frappe.db.sql("""select item_code from `tabDrawing` where name="{}" limit 1 """.format(doc.drawing),as_dict=1)
		if len(get_item)!=0:
			doc.set("item",get_item[0]['item_code'])




@frappe.whitelist()
def today_day(doc,method):
	import datetime
	n = datetime.datetime.now()
	t_day=n.strftime("%A")
	doc.set("today_day",t_day)





@frappe.whitelist()
def set_from_time_slot(doc,method):
	from frappe import utils
	nows=str(utils.now())
	n_split=nows.split(" ")
	n_time=n_split[1]
	n_split_time=n_time.split(":")
	n_hr=int(n_split_time[0])
	last_ts=frappe.db.sql("""select name from `tabTimesheet` where employee="{}" and docstatus=1 and start_date="{}"   ORDER BY creation DESC limit 1""".format(doc.employee,utils.today()),as_dict=1)
	#print(last_ts,29)
	if len(last_ts)!=0:
		dc=frappe.get_doc("Timesheet",last_ts[0]['name'])
		times=str(dc.time_logs[0].to_time)
		print(dc.name,"yims")
		s_times=times.split(" ")
		tsplit=s_times[1].split(":")
		hours=int(tsplit[0])
		min=int(tsplit[1])+2
		if min>56:
			return
		dt=s_times[0]
		print(times,36)
		if hours!=13:
			if n_hr>13 and hours<13:
				print()
			else:
				custom_ft=dt+" "+str(hours)+":"+str(min)+":"+"00"
				print(custom_ft,"38")
				for i in doc.time_logs:
					i.db_set("from_time",custom_ft, update_modified=False)




@frappe.whitelist()
def lunch_time_not_add(doc,method):
	from frappe import utils
	times=utils.now()
	s_times=times.split(" ")
	tsplit=s_times[1].split(":")
	hours=int(tsplit[0])
	min=int(tsplit[1])+1
	if hours==13 and min>35:
		frappe.throw("Lunch Time not include in Timesheet")


@frappe.whitelist()
def set_to_time_none_before_insert(doc,method):
	if doc.time_logs and doc.without_source==0:
		tnow=utils.now()
		for i in doc.time_logs:
			i.db_set("to_time",None, update_modified=False)
			i.db_set("from_time",tnow, update_modified=False)
			i.db_set("completed",0, update_modified=False)
			i.db_set("hours",0, update_modified=False)
			
		doc.db_set("total_hours",0, update_modified=False)


@frappe.whitelist()
def set_to_time_none_before_submit(doc,method):
	if doc.time_logs and doc.without_source==0:
		tnow=utils.now()
		for i in doc.time_logs:
			hours=float(time_diff_in_hours(tnow,i.from_time))
			# if hours<0:
			# 	doc.delete()
			# 	return
			# if hours<10:
			# 	doc.delete()
			# 	return
				
			i.db_set("to_time",tnow, update_modified=False)
			i.db_set("hours",hours, update_modified=False)


#find missing time of employee
@frappe.whitelist()
def find_missing_time_of_emp(dates=None,emp=None,miss=0,lsday=None,report=None):
	if miss==0:
		all_dates=get_last_month_date()
		#all_dates=["2023-03-17"]
		all_emps=frappe.db.get_list('Employee', pluck='name')
		#all_emps=['HR-EMP-00016']
	else:
		user=frappe.session.user
		today_date=utils.today()
		all_dates=[]
		if lsday:
			before_1_days = add_to_date(datetime.now(), days=-1, as_string=True)
			all_dates.append(before_1_days)
		else:
			all_dates.append(today_date)
		all_emps=[]
		user_full_name=frappe.session.user_fullname
		get_emp=frappe.db.sql(""" select name  from `tabEmployee` where user_id='{}'  """.format(user),as_dict=1)
		all_emps.append(get_emp[0]['name'])


    

	miss_time_final=[]
	for i in all_dates:
		for e in all_emps:
			before_lunch_slot=["9-10","10-11","11-12","12-13"]
			after_lunch_slot=["14-15","15-16","16-17","17-18","18-19"]
			before_lunch_digit=[9,10,11,12,13]
			after_lunch_digit=[14,15,16,17,18,19]
			get_before_minute=[]
			get_after_minute=[]
			to_digit_out=[]
			for_digit_out=[]
			from_dict=[]
			to_dict=[]
			out_digit_before_sort=[9,10,11,12,13]
			out_digit_after_sort=[14,15,16,17,18,19]

			ts=frappe.db.sql(""" select name from `tabTimesheet` where start_date='{}' and docstatus=1 and employee='{}'  """.format(i,e),as_dict=1)
			if len(ts)!=0:
				for j in ts:
					tsd=frappe.db.sql("""select from_time ,to_time from `tabTimesheet Detail` where docstatus=1 and parent='{}'   """.format(j['name']),as_dict=1)
					from_time_tsd=str(tsd[0]['from_time']).split(" ")
					to_time_tsd=str(tsd[0]['to_time']).split(" ")
					from_time_split=from_time_tsd[1].split(":")
					to_time_spit=to_time_tsd[1].split(":")
					print(from_time_split,'from_time_split')
					print(to_time_spit,'to_time_spit')
					t_dic={}
					f_dic={}
					if int(to_time_spit[1])==0:
						t_dic[to_time_spit[0]]="00"
					
					print()
					if int(to_time_spit[1])==1:
						t_dic[to_time_spit[0]]="00"
						
					if 10>int(to_time_spit[1])>1:
						tg=int(to_time_spit[1])+2
						if int(tg)>9:
							t_dic[to_time_spit[0]]="{}".format(int(to_time_spit[1])+2)
						else:
							t_dic[to_time_spit[0]]="0{}".format(int(to_time_spit[1])+2)
						
					if int(to_time_spit[1])>9:
						t_dic[to_time_spit[0]]="{}".format(int(to_time_spit[1])+2)
						
					if int(from_time_split[1]) in [0,1]:
						f_dic[from_time_split[0]]="00"
						
					if 10>int(from_time_split[1])>1:
						print(from_time_split[1],'352')
						f_dic[from_time_split[0]]="0{}".format(int(from_time_split[1])-2)
						
					if int(from_time_split[1])>9:
						print(from_time_split[1],'355')
						f_dic[from_time_split[0]]="{}".format(int(from_time_split[1])-2)
					


					from_dict.append(f_dic)
					to_dict.append(t_dic)
					from_hours=int(from_time_split[0])
					to_times_hours=int(to_time_spit[0])
					if from_hours<14 and to_times_hours<14:
						print(from_hours,'from_hours366')
						print(to_times_hours,'to_times_hours366')
						if to_times_hours not in for_digit_out and to_times_hours<20 :
							for_digit_out.append(to_times_hours)
						if from_hours not in to_digit_out and from_hours<20:
							to_digit_out.append(from_hours)
							

						if from_hours in before_lunch_digit and to_times_hours in before_lunch_digit:
							idx_1=before_lunch_digit.index(from_hours)
							idx_2=before_lunch_digit.index(to_times_hours)
							print(idx_1,idx_2,'371')
							print(before_lunch_digit[idx_1:idx_2],'before_lunch_digit[idx_1:idx_2]')
							if idx_1==idx_2:
								if from_hours in before_lunch_digit:
									before_lunch_digit.remove(from_hours)
								if to_times_hours in before_lunch_digit:
									before_lunch_digit.remove(to_times_hours)
							else:
								del before_lunch_digit[idx_1:idx_2]
								before_lunch_digit.remove(to_times_hours)
						else:
							bf=[9,10,11,12,13]
							idx1=[]
							idx2=[]
							if from_hours in to_digit_out:
								print(e,'ebhia')
								print(i,'bhai')
								print(from_hours)
								if from_hours in bf:
									w1=bf.index(from_hours)
									idx1.append(w1)
							if to_times_hours in for_digit_out:
								print(to_times_hours,'401')
								if to_times_hours in bf:
									w2=bf.index(to_times_hours)
									idx2.append(w2)
							if idx1 and idx2:
								val=bf[int(idx1[0]):int(idx2[0])]
								for n in val:
									qw=int(n)
									if qw in before_lunch_digit:
										before_lunch_digit.remove(qw)
							if to_times_hours in before_lunch_digit:
								before_lunch_digit.remove(to_times_hours)
								
							
							
					if from_hours>13 and to_times_hours>13:
						if to_times_hours not in for_digit_out and to_times_hours<20:
							for_digit_out.append(to_times_hours)
						if from_hours not in to_digit_out and from_hours<20:
							to_digit_out.append(from_hours)
						
							
							
						if from_hours in after_lunch_digit and to_times_hours in after_lunch_digit:
							idx_11=after_lunch_digit.index(from_hours)
							idx_22=after_lunch_digit.index(to_times_hours)
							print(after_lunch_digit[idx_11:idx_22],'after_lunch_digit[idx_11:idx_22]')
							if idx_11==idx_22:
								if from_hours in after_lunch_digit:
									after_lunch_digit.remove(from_hours)
								if to_times_hours in after_lunch_digit:
									after_lunch_digit.remove(to_times_hours)
							else:
								del after_lunch_digit[idx_11:idx_22]
								after_lunch_digit.remove(to_times_hours)
							#after_lunch_digit.remove(from_hours)
						else:
							df=[14,15,16,17,18,19]
							idx1=[]
							idx2=[]
							if from_hours in to_digit_out:
								if from_hours in df:
									w1=df.index(from_hours)
									idx1.append(w1)
							if to_times_hours in for_digit_out:
								if to_times_hours in df:
									w2=df.index(to_times_hours)
									idx2.append(w2)
							if idx1 and idx2:
								val=df[int(idx1[0]):int(idx2[0])]
								for n in val:
									qw=int(n)
									if qw in after_lunch_digit:
										after_lunch_digit.remove(qw)
							if to_times_hours in before_lunch_digit:
								after_lunch_digit.remove(to_times_hours)
							

						
			
			from_become_2_dict=from_dict
			to_become_4_dict=to_dict
			all_digit_less_before=[]
			all_digit_less_after=[]
			combine=to_digit_out+for_digit_out
			combile_sort=sorted(combine)
			for w in combile_sort:
				if int(w)<14:
					all_digit_less_before.append("aa")
				if int(w)>13:
					all_digit_less_after.append("aa")
			
			if not all_digit_less_after and all_digit_less_before:
				df={}
				df['from_time']=i+" "+"14:00"
				df['to_time']=i+" "+"19:30"
				df['employee']=e
				miss_time_final.append(df)
			
			if all_digit_less_after and not all_digit_less_before:
				df={}
				df['from_time']=i+" "+"09:30"
				df['to_time']=i+" "+"13:30"
				df['employee']=e
				miss_time_final.append(df)
		
		
			if not all_digit_less_after and not all_digit_less_before:
				df={}
				df_1={}
				df['from_time']=i+" "+"09:30"
				df['to_time']=i+" "+"13:30"
				df_1['from_time']=i+" "+"14:00"
				df_1['to_time']=i+" "+"19:30"
				df['employee']=e
				miss_time_final.append(df_1)
				miss_time_final.append(df)
			

			
			

			print(to_digit_out,'to_digit_out')
			print(for_digit_out,'for_digit_out')
			print(before_lunch_digit,'before_lunch_digit')
			print(after_lunch_digit,'after_lunch_digit')
			for g in to_digit_out:
				print(g,'564ss')
				if g<14:
					df={}
					dint=[]
					if int(g)<10:
						dint.append("0{}".format(g))
					else:
						dint.append(str(g))
					less_value=[]
					for l in before_lunch_digit:
						if l<g:
							if int(l)<10:
								l_str="0{}".format(l)
								less_value.append(l_str)
							else:
								less_value.append(str(l))

					
					if less_value:
						less_value_sort=sorted(less_value)
						get_minutes=[]
						for mn in from_become_2_dict:
							if mn.get(str(dint[0])):
								get_minutes.append(mn.get(str(dint[0])))
						
						print(less_value_sort,'less_value_sort')
						print(g,'aaadgg')
						if int(get_minutes[0])>56:
							g_int=int(g)-1
							intgf=[]
							if int(g_int)<10:
								intgf.append("0{}".format(g_int))
							else:
								intgf.append(g_int)
							
							if int(less_value_sort[0]) in out_digit_before_sort and int(intgf[0]) in out_digit_before_sort:
								df['from_time']=i+" "+str(less_value_sort[0])+":00"
								df['to_time']=i+" "+str(intgf[0])+":"+"57"
								df['employee']=e
								miss_time_final.append(df)
								if int(less_value_sort[0]) in out_digit_before_sort and int(intgf[0]) in out_digit_before_sort:
									idx_18=out_digit_before_sort.index(int(less_value_sort[0]))
									idx_19=out_digit_before_sort.index(int(intgf[0]))
									del out_digit_before_sort[idx_18:idx_19+1]
								
						else:
							if int(less_value_sort[0]) in out_digit_before_sort and int(dint[0]) in out_digit_before_sort:
								df['from_time']=i+" "+str(less_value_sort[0])+":00"
								df['employee']=e
								df['to_time']=i+" "+str(dint[0])+":"+get_minutes[0] or "00"
								miss_time_final.append(df)
								if int(less_value_sort[0]) in out_digit_before_sort and int(dint[0]) in out_digit_before_sort:
									idx_18=out_digit_before_sort.index(int(less_value_sort[0]))
									idx_19=out_digit_before_sort.index(int(dint[0]))
									del out_digit_before_sort[idx_18:idx_19+1]
								
					
				if g>13:
					df={}
					less_value_1=[]
					for l_1 in after_lunch_digit:
						if l_1<g:
							if int(l_1)<10:
								l_str1="0{}".format(l_1)
								less_value_1.append(l_str1)
							else:
								less_value_1.append(str(l_1))
					print(less_value_1,'less_value_1')
					if less_value_1:	
						less_value_sort_1=sorted(less_value_1)
						get_minutes_1=[]
						for mn_1 in from_become_2_dict:
							if mn_1.get(str(g)):
								get_minutes_1.append(mn_1.get(str(g)))
						if int(get_minutes_1[0])>56:
							g_int_1=int(g)-1
							df['from_time']=i+" "+str(less_value_sort_1[0])+":00"
							df['to_time']=i+" "+str(g_int_1)+":"+"57"
							df['employee']=e
							miss_time_final.append(df)
						else:
							df['from_time']=i+" "+str(less_value_sort_1[0])+":00"
							df['to_time']=i+" "+str(g)+":"+get_minutes_1[0] or "00"
							df['employee']=e
							miss_time_final.append(df)
						print(df,"426")
				

			for p in for_digit_out:
				chck=[]
				for tk in for_digit_out:
					if tk>p:
						chck.append("aa")
						 
				if not chck:
					if p<14:
						p_digit=[]
						if int(p)<10:
							str_p="0{}".format(p)
							p_digit.append(str_p)
						else:
							p_digit.append(str(p))
						df={}
						less_value_2=[]
						for l_2 in before_lunch_digit:
							if l_2>p:
								if int(l_2)<10:
									l_2_str="0{}".format(l_2)
									less_value_2.append(l_2_str)

								else:
									less_value_2.append(str(l_2))

						if less_value_2:
							print(less_value_2,'less_value_2')		
							less_value_sort_2=sorted(less_value_2)
							get_minutes_2=[]
							print(p,'p519')
							print(to_become_4_dict,'to_become_4_dict520')
							for mn_2 in to_become_4_dict:
								if mn_2.get(str(p_digit[0])):
									get_minutes_2.append(str(mn_2.get(str(p_digit[0]))))
								
							if int(less_value_sort_2[-1])==13:
								#get_minutes_2.append("03")
								print(get_minutes_2,'get_minutes_2pehle')
								print(p_digit[0],'p_digit[0]20')
								print(e,'61999999999')
								print(i,'62000000000')
								#get_minutes_2.append("00")
								df['from_time']=i+" "+str(p_digit[0])+":"+get_minutes_2[0] or "00"
								df['to_time']=i+" "+"13:30"
								df['employee']=e
								miss_time_final.append(df)
							else:
								if int(get_minutes_2[0])>56:
									int_p=int(p)+1
									int_str=[]
									if int_p<10:
										int_pe="0{}".format(int_p)
										int_str.append(int_pe)
									else:
										int_str.append(int_p)

										
									df['from_time']=i+" "+str(int_str[0])+":"+"01"
									df['employee']=e
									df['to_time']=i+" "+str(less_value_sort_2[-1])+":00"
									miss_time_final.append(df)
								else:
									df['employee']=e
									df['from_time']=i+" "+str(p_digit[0])+":"+get_minutes_2[0] or "00"
									df['to_time']=i+" "+str(less_value_sort_2[-1])+":00"
									miss_time_final.append(df)
									
							print(df,"451")
						
					if p>13:
						df={}
						less_value_3=[]
						print(after_lunch_digit,'after_lunch_digit')
						for l_3 in after_lunch_digit:
							if l_3>p:
								less_value_3.append(str(l_3))
						
						if less_value_3:
							less_value_sort_3=sorted(less_value_3)
							get_minutes_3=[]
							for mn_3 in to_become_4_dict:
								if mn_3.get(str(p)):
									get_minutes_3.append(mn_3.get(str(p)))
								
							print(get_minutes_3,'get_minutes471')
							print(less_value_sort_3,'get_minutes471')
							print(p,'pokl')
							print(to_become_4_dict ,'to_become_4_dict2233')
							get_minutes_3=sorted(get_minutes_3)
							if int(get_minutes_3[0])>56:
								int_p_3=int(p)+1
								df['from_time']=i+" "+str(int_p_3)+":"+"01"
								df['employee']=e
								df['to_time']=i+" "+str(less_value_sort_3[-1])+":00"
								miss_time_final.append(df)
							else:
								if int(get_minutes_3[-1])!=19:
									df['employee']=e
									df['from_time']=i+" "+str(p)+":"+get_minutes_3[-1] or "00"
									df['to_time']=i+" "+str(less_value_sort_3[-1])+":30"
									miss_time_final.append(df)
								else:
									df['employee']=e
									df['from_time']=i+" "+str(p)+":"+get_minutes_3[-1] or "00"
									df['to_time']=i+" "+str(less_value_sort_3[-1])+":00"
									miss_time_final.append(df)

								print("edr45")
							
						print(df,'474')

			print(miss_time_final,'miss_time_final88')
	
	
	
	if report:
		return miss_time_final


	if miss_time_final and miss!=0:
		final_str=[]
		for pr in miss_time_final:
			d="from_time:->{}   to_time:->{} ".format(pr['from_time'],pr['to_time'])
			final_str.append(d)
			
		join_ts="\n".join(final_str)
		print(join_ts,'6666666666')
		return  join_ts



#Timesheet missing :-posting date =one day gap
@frappe.whitelist()
def missing_time_time(doc,method):
	from frappe.utils import date_diff
	time_split=doc.from_time.split(" ")
	from_time=time_split[0]
	day_diff_date=abs(int(date_diff(doc.to_time,doc.from_time)))
	if day_diff_date>0:
		msg_1="अगर आपके missing time Days 1  से जायदा है||  तो आपको Time  एक एक कर के ही add करना होगा || सभी  Days एक ही  missing Time मैं  add नहीं  कर सकते ||"
		frappe.throw("msg_1")
	day_diff=abs(int(date_diff(doc.posting,from_time)))
	msg="Sorry आप  add  नहीं कर सकते || आपका missing time 1  दिन से जायदा हो गया है || आप एक दिन के अंदर  मैं ही  add कर सकते हो ||"
	if day_diff>1:
		frappe.throw(msg)
		

@frappe.whitelist()
def get_overlap_for_miss_add(doc,method):
		timesheet = frappe.qb.DocType("Timesheet")
		timelog = frappe.qb.DocType("Timesheet Detail")
		
		from_time = get_datetime(doc.from_time)
		to_time = get_datetime(doc.to_time)
		
		existing = (
			frappe.qb.from_(timesheet)
			.join(timelog)
			.on(timelog.parent == timesheet.name)
			.select(
				timesheet.name.as_("name"), timelog.from_time.as_("from_time"),
				  timelog.to_time.as_("to_time")
			)
			.where(
				(timesheet.docstatus < 2)
				& (
					((from_time > timelog.from_time) & (from_time < timelog.to_time))
					| ((to_time > timelog.from_time) & (to_time < timelog.to_time))
					| ((from_time <= timelog.from_time) & (to_time >= timelog.to_time))
				)
			)
		).run(as_dict=True)

		if existing:
			ts=existing[0]
			msg="Sorry आपका  Missing From/To Time  सही नहीं है || Please इसे   सही से  add  करे ||"
			frappe.throw(msg)





					
					




				














