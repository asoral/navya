# Copyright (c) 2022, s and contributors
# For license information, please see license.txt
import frappe
from frappe import _
from frappe.utils import flt
from frappe import utils


def execute(filters=None):
	columns, data = [], []
	data = get_data(filters)
	columns = get_columns(filters)
	return columns, data


def get_data(filters):
	data=[]
	if filters.from_date > filters.to_date:
		frappe.msgprint(_("From Date can not be greater than To Date"))
		return data
	query_filters = {}
	query_filters["start_date"] = (">=", filters.get("from_date"))
	query_filters["start_date"] = ("<=", filters.get("to_date"))
	query_filters["docstatus"]=1
	query_filters["total_hours"]=("<",9.0)
	print(query_filters)
	all_slot=["09-10","10-11","11-12","12-13","13-14","14-15","15-16","16-17","17-18","18-19"]
	today=utils.today().split("-")
	t_year=int(today[0])
	t_month=int(today[1])-1
	from datetime import date, timedelta
	frm=filters.from_date.split("-")
	to=filters.to_date.split("-")
	d1 = date(int(frm[0]),int(frm[1]),int(frm[2]))
	d2 = date(int(to[0]),int(to[1]),int(to[2]))
	delta = d2 - d1
	dates=[]
	for i in range(delta.days + 1):
		dates.append(str(d1 + timedelta(days=i)))


	#return data []
	#dd=list(set(dates))
	print(dates)
	dd=list(set(dates))
	emp=[]
	if filters.get("employee"):
			emp.append(filters.get("employee"))
	else:
			emp=frappe.db.get_list('Employee', pluck='name')
			emp=list(set(emp))
	#if not emp_filter:
	for i in dd:
		for e in emp:
			miss_slot=[]
			from_miss_end=[]
			to_miss_start=[]
			end_digit=[]
			start_digit=[]
			all_slot=["09-10","10-11","11-12","12-13","13-14","14-15","15-16","16-17","17-18","18-19"]
			final_list=[]
			digit_all=[9,10,11,12,13,14,15,16,17,18,19]
			start_miss_digit=[]
			end_miss_digit=[]
			missing_digit=[]
			missing_last_start=[]
			get=frappe.db.sql("""select name,total_hours,employee,employee_name  from `tabTimesheet` where employee="{}" and start_date="{}" and docstatus=1 and  total_hours<9.0   """.format(e,i),as_dict=1 )
			print(get,"get")
			if len(get)!=0:
				for  m in get:
					d=frappe.db.sql("""select  from_time,to_time from `tabTimesheet Detail` where parent="{}"  """.format(m['name']),as_dict=1)
					f_1=str(d[0]['from_time']).split(" ")
					f_2d=f_1[0]
					f_3t=f_1[1].split(":")
					f_4h=f_3t[0]
					f_5m=f_3t[1]
					if int(f_5m)==0:
						from_miss_end.append(str(f_4h)+":"+"00")
					else:
						f_minute=int(f_5m)
						from_miss_end.append(str(f_4h)+":"+str(f_minute))
					end_miss_digit.append(int(f_4h))
					end_digit.append(str(f_4h))
					t_1=str(d[0]['to_time']).split(" ")
					t_2d=t_1[0]
					t_3t=t_1[1].split(":")
					t_4h=t_3t[0]
					t_5m=t_3t[1]
					if  int(t_5m)>55:
						t_min=int(t_5m)
					else:
						t_min=int(t_5m)+2
					to_miss_start.append(str(t_4h)+":"+str(t_min))
					start_miss_digit.append(int(t_4h))
					start_digit.append(str(t_4h))
					sl=str(f_4h)+"-"+str(t_4h)
					rsl=[]
					rsr=[]
					print(m['name'],"timesheet")
					print(f_1,"f_1")
					#print(f_4h,"f_4h")
					print(t_1,"t_1")
					#print(t_4h,"t_4h")
					print(i)
					if sl in all_slot:
							miss_slot.append(sl)
					else:
						fb=sl.split("-")
						fl=fb[0]
						fr=fb[1]
						for j in  all_slot:
							u=j.split("-")
							if u[0]==fl:
								rsl.append(j)
							if  u[1]==fr:
								rsr.append(j)

						if rsl and rsr:
							lidx=all_slot.index(rsl[0])
							ridx=all_slot.index(rsr[0])
							for kk in  all_slot[lidx:ridx+1]:miss_slot.append(kk)
						print(miss_slot,"miss_slot11111")
						if len(miss_slot)==0 and f_4h:
							end=str(f_4h)+":"+str(f_5m)+":00"
							if int(f_4h)<14:
								from_tims=i+"9:30:00"
								to_timess=i+"13:35:00"
								data.append({"employee":e,"from_time":i+" "+"09:30:00","to_time":i+" "+str(end),"employee_name":m['employee_name'],"hours":hours_diff(i+" "+"09:30:00",i+" "+str(end))})
								data.append({"employee":e,"from_time":i+"14:00:00","to_time":i+" "+"19:30:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"14:00:00",i+" "+"19:30:00")})
							else:
								data.append({"employee":e,"from_time":i+" "+"09:30:00","to_time":i+" "+"13:35:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"09:30:00",i+" "+"13:35:00")})
								data.append({"employee":e,"from_time":i+" "+"14:00:00","to_time":i+" "+end,"employee_name":m['employee_name'],"hours":hours_diff(i+" "+"14:00:00",i+" "+end)})



						if len(miss_slot)!=0:
							a_set=set(all_slot)
							b_set=set(miss_slot)
							c_all=list(set(a_set-b_set))
							c_all_sort=c_all.sort()
							for mi in c_all:
								mis=mi.split("-")
								missing_digit.append(mis[0])
								missing_last_start.append(mis[1])


							if len(to_miss_start)==0 and len(from_miss_end)==0:
								data.append({"employee":e,"from_time":i+" "+"09:30:00","to_time":i+" "+"13:30:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"09:30:00",i+" "+"13:30:00")})
								data.append({"employee":e,"from_time":i+" "+"14:00:00","to_time":i+" "+"19:30:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"14:00:00",i+" "+"19:30:00")})



							#length 1
							if len(to_miss_start)==1 and len(from_miss_end)==1:
								#print(end_digit,1)
								if int(end_digit[0]) in [10,11,12,13]:
									from_time_add=i+" "+"09:30:00"
									to_time_addd=i+" "+str(from_miss_end[0])+":00"
									data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_addd,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_addd)})
								if int(end_digit[0]) in [14]:
									from_time_add=i+" "+"09:30:00"
									to_time_addd=i+" "+"13:35:00"
									data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_addd,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_addd)})
								if int(start_digit[0]) in [10,11,12,13]:
									from_time_add=i+" "+str(to_miss_start[0])+":00"
									to_time_addd=i+" "+"13:35:00"
									data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_addd,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_addd)})
									data.append({"employee":e,"from_time":i+" "+"14:00:00","to_time":i+" "+"19:35:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"14:00:00",i+" "+"19:35:00")})



								if int(start_digit[0]) in [14,15,16,17,18]:
									from_time_add=i+" "+str(to_miss_start[0])
									to_time_addd=i+" "+"19:35:00"
									data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_addd,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_addd)})

								if int(end_digit[0]) in [14,15,16,17,18,19]:
									from_time_add=i+" "+"14:00:00"
									to_time_addd=i+" "+str(from_miss_end[0])+":00"
									data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_addd,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_addd)})
									data.append({"employee":e,"from_time":i+" "+"09:30:00","to_time":i+"13:35:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"09:30:00",i+" "+"13:35:00")})








												#length 2
							if len(to_miss_start)==2 and len(from_miss_end)==2:
								print("wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww00000000000wwwwww")
								miss_start_sort_from=sorted(list(set(sorted(to_miss_start))))
								#miss_start_sort_from=sorted(miss_start_sort_from)
								end_to_time_sort_to=sorted(list(set(sorted(from_miss_end))))
								#end_to_time_sort_to=sorted(end_to_time_sort_to)
								sort_start_digit_from=sorted(list(set(sorted(start_miss_digit))))
								sort_end_digit_to=sorted(list(set(sorted(end_miss_digit))))
								#minute_from_sort_1=miss_start_sort_from[0][3:]
								#minute_from_sort_2=miss_start_sort_from[1][3:]
								#minute_to_sort_1=end_to_time_sort_to[0][3:]
								#minute_to_sort_2=end_to_time_sort_to[1][3:]
								print(sorted(sort_start_digit_from),"miss_start_sort_from222")
								print(sort_end_digit_to,"sort_end_digit_to")
								print(end_to_time_sort_to,"sort_end_digit_to")
								print(miss_start_sort_from,"miss_start_sort_from")
								if len(sort_start_digit_from)==1:
									continue
								if int(sort_start_digit_from[0])>13 and int(sort_start_digit_from[1]) >13:
									print("ww2210000000000000")
									if len(sort_start_digit_from)==2 and len(sort_end_digit_to)==1:
										from_time_add=i+" "+"14:00:00"
										to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
										data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										from_time_add=i+" "+str(sort_start_digit_from[1])+":00"
										to_time_add=i+" "+"19:35:00"
										data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										data.append({"employee":e,"from_time":i+" "+"09:30:00","to_time":i+" "+"13:30:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"09:30:00",i+" "+"13:30:00")})
									if len(sort_start_digit_from)==1 and len(sort_end_digit_to)==2:
										from_time_add=i+" "+str(sort_start_digit_from[0])+":00"
										to_time_add=i+" "+"19:35:00"
										data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										data.append({"employee":e,"from_time":i+" "+"09:30:00","to_time":i+" "+"13:30:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"09:30:00",i+" "+"13:30:00")})

									if len(sort_start_digit_from)==2 and len(sort_end_digit_to)==2:
										if int(sort_end_digit_to[0])==15:
											from_time_add=i+" "+"14:00:00"
											to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
											data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										if int(sort_end_digit_to[0])==16:
											if 15 not in sort_start_digit_from:
												from_time_add=i+" "+"14:00:00"
												to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_addd,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_addd)})
											else:
												from_time_add=i+" "+str(miss_start_sort_from[0])+":00"
												to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										if int(sort_end_digit_to[0])==17:
											if 16 in sort_start_digit_from:
												from_time_add=i+" "+str(miss_start_sort_from[0])+":00"
												to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
											else:
												from_time_add=i+" "+"14:00:00"
												to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										if int(sort_end_digit_to[0])==18:
											if 17 in sort_start_digit_from:
												from_time_add=i+" "+str(miss_start_sort_from[0])+":00"
												to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})

										if int(sort_end_digit_to[1])==16:
											if 15 in sort_start_digit_from:
												from_time_add=i+" "+str(miss_start_sort_from[0])
												to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
											if 15 not in sort_start_digit_from:
												from_time_add=i+" "+"14:00:00"
												to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										if int(sort_end_digit_to[1])==17:
											if 16 in sort_start_digit_from:
												from_time_add=i+" "+str(miss_start_sort_from[1])+":00"
												to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})

											else:
												from_time_add=i+" "+"14:00:00"
												to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})


										if int(sort_end_digit_to[1])==18:
											if 17 in sort_start_digit_from:
												from_time_add=i+" "+str(miss_start_sort_from[1])+":00"
												to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})

										if int(sort_start_digit_from[0])==15:
											if sort_start_digit_from[1]==16:
												from_time_add=i+" "+str(miss_start_sort_from[0])
												to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										if int(sort_start_digit_from[0])==16:
											if sort_start_digit_from[1]==17:
												from_time_add=i+" "+str(miss_start_sort_from[0])
												to_time_add=i+" "+str(end_to_time_sort_to[1])+":00"
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})

										if int(sort_start_digit_from[0])==17:
											if sort_start_digit_from[1]==18:
												from_time_add=i+" "+str(miss_start_sort_from[0])
												to_time_add=i+" "+str(end_to_time_sort_to[1])+":00"
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})

										if int(sort_start_digit_from[1])==16:
											from_time_add=i+" "+str(miss_start_sort_from[1])
											to_time_add=to_time_add=i+" "+"19:35:00"
											data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										if int(sort_start_digit_from[1])==17:
											from_time_add=i+" "+str(miss_start_sort_from[1])
											to_time_add=to_time_add=i+" "+"19:35:00"
											data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										if int(sort_start_digit_from[1])==19:
											from_time_add=i+" "+str(miss_start_sort_from[1])
											to_time_add=to_time_add=i+" "+"19:35:00"
											data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
										from_time_adds=i+" "+"09:00:00"
										to_time_adds=i+" "+"13:35:00"
										data.append({"employee":e,"from_time":from_time_adds,"to_time":to_time_adds,"employee_name":m['employee_name']})



										if int(sort_start_digit_from[0])<14 and int(sort_start_digit_from[1]) <14:
											print("14section")
											if len(sort_start_digit_from)==2 and len(sort_end_digit_to)==1:
												from_time_add=i+" "+"9:30:00"
												to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												from_time_add=i+" "+str(sort_start_digit_from[1])+":00"
												to_time_add=i+" "+"13:35:00"
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												data.append({"employee":e,"from_time":i+" "+"14:00:00","to_time":i+" "+"19:30:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"14:00:00",i+" "+"19:30:00")})
											if len(sort_start_digit_from)==1 and len(sort_end_digit_to)==2:
												from_time_add=i+" "+str(sort_start_digit_from[0])+":00"
												to_time_add=i+" "+"13:35:00"
												data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												data.append({"employee":e,"from_time":i+" "+"14:00:00","to_time":i+" "+"19:30:00","employee_name":m['employee_name'],"hours":hours_diff(i+" "+"14:00:00",i+" "+"19:30:00")})


											if len(sort_start_digit_from)==2 and len(sort_end_digit_to)==2:
												if int(sort_end_digit_to[0])==10:
													from_time_add=i+" "+"9:30:00"
													to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
													data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_end_digit_to[0])==11:
													if 10 not in sort_start_digit_from:
														from_time_add=i+" "+"9:30:00"
														to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_addd,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_addd)})
													else:
														from_time_add=i+" "+str(miss_start_sort_from[0])+":00"
														to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_end_digit_to[0])==12:
													if 11 in sort_start_digit_from:
														from_time_add=i+" "+str(miss_start_sort_from[0])+":00"
														to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
													if 10 not in sort_start_digit_from:
														from_time_add=i+" "+"9:30:00"
														to_time_add=i+" "+str(end_to_time_sort_to[0]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_end_digit_to[1])==11:
													if 10 in sort_start_digit_from:
														from_time_add=i+" "+str(miss_start_sort_from[0])
														to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
													if 10 not in sort_start_digit_from:
														from_time_add=i+" "+"9:30:00"
														to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_end_digit_to[1])==12:
													if 11 in sort_start_digit_from:
														from_time_add=i+" "+str(miss_start_sort_from[1])+":00"
														to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
													if 10 not in sort_start_digit_from:
														from_time_add=i+" "+"9:30:00"
														to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})

												if int(sort_end_digit_to[1])==13:
													from_time_add=i+" "+"13:00:00"
													to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
													data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_start_digit_from[0])==10:
													if sort_start_digit_from[1]==11:
														from_time_add=i+" "+str(miss_start_sort_from[0])
														to_time_add=i+" "+str(end_to_time_sort_to[1]+":00")
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_start_digit_from[0])==11:
													if sort_start_digit_from[1]==12:
														from_time_add=i+" "+str(miss_start_sort_from[0])
														to_time_add=i+" "+str(end_to_time_sort_to[1])+":00"
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
													else:
														from_time_add=i+" "+str(miss_start_sort_from[0])
														to_time_add=i+" "+"13:35:00"
														data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_start_digit_from[0])==12:
													from_time_add=i+" "+str(miss_start_sort_from[0])
													to_time_add=to_time_add=i+" "+"13:35:00"
													data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_start_digit_from[1])==12:
													from_time_add=i+" "+str(miss_start_sort_from[1])
													to_time_add=to_time_add=i+" "+"13:35:00"
													data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_start_digit_from[1])==11:
													from_time_add=i+" "+str(miss_start_sort_from[1])
													to_time_add=to_time_add=i+" "+"13:35:00"
													data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												if int(sort_start_digit_from[1])==13:
													from_time_add=i+" "+str(miss_start_sort_from[1])
													to_time_add=to_time_add=i+" "+"13:35:00"
													data.append({"employee":e,"from_time":from_time_add,"to_time":to_time_add,"employee_name":m['employee_name'],"hours":hours_diff(from_time_add,to_time_add)})
												from_time_adds=i+" "+"14:00:00"
												to_time_adds=i+" "+"19:35:00"
												data.append({"employee":e,"from_time":from_time_adds,"to_time":to_time_adds,"employee_name":m['employee_name'],"hours":hours_diff(from_time_adds,to_time_adds)})

												#sort_start_digit_from=sorted(sort_start_digit_from)
												#end_to_time_sort_to=sorted(end_to_time_sort_to)
												if int(sort_start_digit_from[0])<14 and int(sort_start_digit_from[1]) >13:
													print("426fffffffffffffff")
													end_to_time_sort_tos=sorted(end_to_time_sort_to)
													sort_start_digit_froms=sorted(sort_start_digit_from)
													count_list=[9,10,11,12,13,14,15,16,17,18,19]
													less_value_end=[]
													for les in count_list:
														if les<int(sort_end_digit_to[0]):
															less_value_end.append(les)
													less_value_end=sorted(less_value_end)
													print(less_value_end,"440")
													if less_value_end:
														if less_value_end[0] in [9,10,11,12]:
															from_time_1=i+" "+"09:30:00"
															to_time_2=i+" "+str(sort_start_digit_from[0])+":00:00"
															from_time_2=i+" "+str(sort_start_digit_from[0])+":00:00"
															to_time_2s=i+" "+"13:35:00"
															data.append({"employee":e,"from_time":from_time_1,"to_time":to_time_2,"employee_name":m['employee_name'],"hours":hours_diff(from_time_1,to_time_2)})
															data.append({"employee":e,"from_time":from_time_2,"to_time":to_time_2s,"employee_name":m['employee_name'],"hours":hours_diff(from_time_2,to_time_2s)})
													if not less_value_end:
														from_6=i+" "+str(sort_start_digit_from[0])+":00"
														to_time_2s=i+" "+"13:35:00"
														data.append({"employee":e,"from_time":from_6,"to_time":to_time_2s,"employee_name":m['employee_name'],"hours":hours_diff(from_6,to_time_2s)})

													less_val_after_13=[]
													print(less_val_after_13,455)
													for less in count_list:
														if less < int(sort_end_digit_to[1]):
															less_val_after_13.append(less)
													less_val_after_13=sorted(less_val_after_13)
													print(less_val_after_13,460)
													if less_val_after_13:
														from_time_3=i+" "+"14:00:00"
														to_time_3=i+" "+str(end_to_time_sort_tos[1])+":00"
														from_time_4=i+" "+str(end_to_time_sort_tos[1])+":00"
														to_time_5=i+" "+"19:35:00"
														data.append({"employee":e,"from_time":from_time_3,"to_time":to_time_3,"employee_name":m['employee_name'],"hours":hours_diff(from_time_3,to_time_3)})
														data.append({"employee":e,"from_time":from_time_4,"to_time":to_time_5,"employee_name":m['employee_name'],"hours":hours_diff(from_time_4,to_time_5)})




































	return data


def hours_diff(from_date=None,to_date=None):
        from datetime import datetime
        f_list=[]
        dates=[]
        t_list=[]
        if from_date and  to_date:
                fs=from_date.split(" ")
                fto=to_date.split(" ")
                if len(fs[0])>4:
                        dates.append(fs[0])

                if len(fto[0])>4:
                        dates.append(fto[0])

                if len(fs)==2:
                        fs_t=fs[1].split(":")
                        if len(fs_t)==3:
                                fh=[str(fs_t[0])]
                                fn=[str(fs_t[1])]
                                #fs=str(fs_t[2])
                                if len(fh[0])!=2:
                                        new_fh="0"+fh
                                        fh.append(new_fh)

                                if len(fn[0])!=2:
                                        nw_m="0"+fn[0]
                                        fn.append(nw_m)

                                newf=dates[-1]+" "+str(fh[-1])+":"+str(fn[-1])+":00"
                                f_list.append(newf)

                        if len(fs_t)==2:
                                fh=[str(fs_t[0])]
                                fn=[str(fs_t[1])]
                                #fs=str(fs_t[2])
                                if len(fh[0])!=2:
                                        new_fh="0"+fh
                                        fh.append(new_fh)
                                if len(fn[0])!=2:
                                        nw_m="0"+fn[0]
                                        fn.append(nw_m)
                                newf=fs[0]+" "+str(fh[-1])+":"+str(fn[-1])+":00"
                                f_list.append(newf)
                        if len(fs_t)==1:
                                newf=dates[-1]+" "+str(fh[-1])+":00:00"
                                f_list.append(newf)

                if len(fto)==2:
                        fs_t=fto[1].split(":")
                        if len(fs_t)==3:
                                fh=[str(fs_t[0])]
                                fn=[str(fs_t[1])]
                                #fs=str(fs_t[2])
                                if len(fh[0])!=2:
                                        new_fh="0"+fh
                                        fh.append(new_fh)
                                if len(fn[0])!=2:
                                        nw_m="0"+str(fn[0])
                                        fn.append(nw_m)

                                newf=dates[-1]+" "+str(fh[-1])+":"+str(fn[-1])+":00"
                                t_list.append(newf)

                        if len(fs_t)==2:
                                fh=[str(fs_t[0])]
                                fn=[str(fs_t[1])]
                                fs=str(fs_t[2])
                                if len(fh[0])!=2:
                                        new_fh="0"+fh
                                        fh.append(new_fh)

                                if len(fn[0])!=2:
                                        nw_m="0"+fn[0]
                                        fn.append(nw_m)

                                newf=dates[-1]+" "+str(fh[-1])+":"+str(fn[-1])+":00"
                                t_list.append(newf)

                        if len(fs_t)==1:
                                newf=dates[-1]+" "+str(fh[-1])+":00:00"
                                t_list.append(newf)


        if t_list and f_list:
                date_format_str = '%Y-%m-%d %H:%M:%S'
                start = datetime.strptime(f_list[0], date_format_str)
                end =   datetime.strptime(t_list[0], date_format_str)
                # Get interval between two timstamps as timedelta objec
                diff = end - start
                # Get interval between two timstamps in hours
                diff_in_hours = diff.total_seconds() / 3600
                return round(diff_in_hours,2)
        else:
                return 0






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
					"width":120,
				},
				{
					"label": _("To Time"),
					"fieldname": "to_time",
					"fieldtype": "Data",
					"width":120,
				},
				{
					"label": _("Hours"),
					"fieldname": "hours",
					"fieldtype": "Data",
					"width":120,
				},
]

