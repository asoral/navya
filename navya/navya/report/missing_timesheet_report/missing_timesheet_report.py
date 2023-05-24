# Copyright (c) 2022, s and contributors
# For license information, please see license.txt
import frappe
from frappe import _
from frappe.utils import flt
from frappe import utils 
from frappe.utils import time_diff_in_hours,flt
from navya.api_folder.py.timesheet import find_missing_time_of_emp ,get_last_month_date
from frappe.utils import add_days, getdate, formatdate, get_first_day, date_diff,time_diff


def execute(filters=None):
		columns, data = [], []
		data = get_data(filters)
		columns = get_columns(filters)
		data=[dict(t) for t in {tuple(d.items()) for d in data}]
		return columns, data



def get_data(filters):
	all_dates=get_last_month_date()
	all_emps=frappe.db.get_list('Employee', pluck='name')
	data=[]
	if filters.get('employee'):
		data=find_missing_time_of_emp(emp=filters.get('employee'))
		return data
		
	else:
		data=find_missing_time_of_emp()
		return data

	return []



@frappe.whitelist()
def find_missing_time_of_emp(dates=None,emp=None,miss=0,lsday=None,report=None):
	all_dates=get_last_month_date()
	all_emps=frappe.db.get_list('Employee', pluck='name')
	if emp:
		all_emps=[]
		all_emps.append(emp)

    

	miss_time_final=[]
	for i in all_dates:
		for e in all_emps:
			ename=frappe.db.sql("""select employee_name from `tabEmployee` where name='{}' """.format(e),as_dict=1)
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
				df['employee_name']=ename[0]['employee_name']
				df['hours']=time_diff_in_hours(i+" "+"19:30",i+" "+"14:00")
				miss_time_final.append(df)
			
			if all_digit_less_after and not all_digit_less_before:
				df={}
				df['from_time']=i+" "+"09:30"
				df['to_time']=i+" "+"13:30"
				df['employee']=e 
				df['employee_name']=ename[0]['employee_name']
				df['hours']=time_diff_in_hours(i+" "+"13:30",i+" "+"09:30")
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
								df['employee_name']=ename[0]['employee_name']
								df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
								miss_time_final.append(df)
								if int(less_value_sort[0]) in out_digit_before_sort and int(intgf[0]) in out_digit_before_sort:
									idx_18=out_digit_before_sort.index(int(less_value_sort[0]))
									idx_19=out_digit_before_sort.index(int(intgf[0]))
									del out_digit_before_sort[idx_18:idx_19+1]
								
						else:
							if int(less_value_sort[0]) in out_digit_before_sort and int(dint[0]) in out_digit_before_sort:
								df['from_time']=i+" "+str(less_value_sort[0])+":00"
								df['employee']=e
								df['employee_name']=ename[0]['employee_name']
								df['to_time']=i+" "+str(dint[0])+":"+get_minutes[0] or "00"
								df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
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
							df['employee_name']=ename[0]['employee_name']
							df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
							miss_time_final.append(df)
						else:
							df['from_time']=i+" "+str(less_value_sort_1[0])+":00"
							df['to_time']=i+" "+str(g)+":"+get_minutes_1[0] or "00"
							df['employee']=e
							df['employee_name']=ename[0]['employee_name']
							df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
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
								m_60=int(get_minutes_2[0])
								if m_60!=60:
									#get_minutes_2.append("00")
									df['from_time']=i+" "+str(p_digit[0])+":"+get_minutes_2[0] or "00"
									df['to_time']=i+" "+"13:30"
									df['employee']=e
									df['employee_name']=ename[0]['employee_name']
									print(df.get("to_time"),"9999")
									print(df.get("from_time"),"9999")
									df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
									miss_time_final.append(df)

								else:
									plus_hour=int(p_digit[0])+1
									df['from_time']=i+" "+str(plus_hour)+":"+"00"
									df['to_time']=i+" "+"13:30"
									df['employee']=e
									df['employee_name']=ename[0]['employee_name']
									print(df.get("to_time"),"9999")
									print(df.get("from_time"),"9999")
									df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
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
									df['employee_name']=ename[0]['employee_name']
									df['to_time']=i+" "+str(less_value_sort_2[-1])+":00"
									df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
									miss_time_final.append(df)
								else:
									df['employee']=e
									df['employee_name']=ename[0]['employee_name']
									df['from_time']=i+" "+str(p_digit[0])+":"+get_minutes_2[0] or "00"
									df['to_time']=i+" "+str(less_value_sort_2[-1])+":00"
									df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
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
								df['employee_name']=ename[0]['employee_name']
								df['to_time']=i+" "+str(less_value_sort_3[-1])+":00"
								df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
								miss_time_final.append(df)
							else:
								if int(get_minutes_3[-1])!=19:
									df['employee']=e
									df['employee_name']=ename[0]['employee_name']
									df['from_time']=i+" "+str(p)+":"+get_minutes_3[-1] or "00"
									df['to_time']=i+" "+str(less_value_sort_3[-1])+":30"
									df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
									miss_time_final.append(df)
								else:
									df['employee']=e
									df['employee_name']=ename[0]['employee_name']
									df['from_time']=i+" "+str(p)+":"+get_minutes_3[-1] or "00"
									df['to_time']=i+" "+str(less_value_sort_3[-1])+":00"
									df['hours']=time_diff_in_hours(df.get('to_time'),df.get('from_time'))
									miss_time_final.append(df)

								print("edr45")
							
						print(df,'474')

			print(miss_time_final,'miss_time_final88')
	
	
	
	return miss_time_final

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
					"fieldname": "employee_name",
					"fieldtype": "Data",
					"width":120,
				},
				{
					"label": _("From Time"),
					"fieldname": "from_time",
					"fieldtype": "Data",
					"width":200,
				},
				{
					"label": _("To Time"),
					"fieldname": "to_time",
					"fieldtype": "Data",
					"width":180,
				},
				{
					"label": _("Hours"),
					"fieldname": "hours",
					"fieldtype": "Data",
					"width":180,
				},
				# {
				# 	"label": _("availability"),
				# 	"fieldname": "aval",
				# 	"fieldtype": "Data",
				# 	"width":120,
				# },

]
