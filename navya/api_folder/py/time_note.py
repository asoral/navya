import frappe
from frappe import utils
import json
from navya.api_folder.py.timesheet import find_missing_time_of_emp
from frappe.utils import time_diff,now,today,time_diff_in_hours,add_to_date
from navya.utils.test import get_last_month_date,get_all_sunday_of_yr
from navya.api_folder.py.timesheet import find_missing_time_of_emp
from datetime import datetime






@frappe.whitelist()
def remain_hours__last(start_date=None,emp=None):
    user=frappe.session.user
    user_full_name=frappe.session.user_fullname
    today_date=utils.today()
    before_1_days = add_to_date(datetime.now(), days=-1, as_string=True)
    get_emp=frappe.db.sql(""" select name  from `tabEmployee` where user_id='{}'  """.format(user),as_dict=1)
    if get_emp:
        hrs_t=frappe.db.sql("""select sum(total_hours) as hrs from `tabTimesheet` where employee='{}'  and docstatus=1 and start_date='{}' """.format(get_emp[0]['name'],before_1_days),as_dict=1)
        if len(hrs_t)!=0:
            if hrs_t[0]['hrs']!=None:
                hrss=9-int(hrs_t[0]['hrs'])
                return hrss
            else:
                return 9
        else:
            return 9



@frappe.whitelist()
def remain_hours_today(start_date=None,emp=None):
    user=frappe.session.user
    user_full_name=frappe.session.user_fullname
    today_date=utils.today()
    get_emp=frappe.db.sql(""" select name  from `tabEmployee` where user_id='{}'  """.format(user),as_dict=1)
    if get_emp:
        hrs_t=frappe.db.sql("""select sum(total_hours) as hrs from `tabTimesheet` where employee='{}'  and docstatus=1 and start_date='{}' """.format(get_emp[0]['name'],today_date),as_dict=1)
        if len(hrs_t)!=0:
            if hrs_t[0]['hrs']!=None:
                hrss=9-int(hrs_t[0]['hrs'])
                return hrss
            else:
                return 9
        else:
            return 9




@frappe.whitelist()
def today_ts_done():
    user=frappe.session.user
    user_full_name=frappe.session.user_fullname
    today_date=utils.today()
    ts_time=[]
    get_emp=frappe.db.sql(""" select name  from `tabEmployee` where user_id='{}'  """.format(user),as_dict=1)
    if get_emp:
        ts=frappe.db.sql("""select name from `tabTimesheet` where employee='{}'  and docstatus=1 and start_date='{}' """.format(get_emp[0]['name'],today_date),as_dict=1)
        if len(ts)!=0:
            for j in ts:
                tsd=frappe.db.sql("""select from_time,to_time from `tabTimesheet Detail` where parent='{}'  and docstatus=1  """.format(j['name']),as_dict=1)
                d="from_time:->{}   to_time:->{} ".format(tsd[0]['from_time'],tsd[0]['to_time'])
                ts_time.append(d)


    print(ts_time)
    if ts_time:
        join_ts="\n".join(ts_time)
        print(join_ts,'6666666666')
        return  join_ts

        




@frappe.whitelist()
def make_timesheet_miss_td(val=None):
    timechk=datetime.today().strftime("%H:%M %p").split(" ")
    user=frappe.session.user
    user_full_name=frappe.session.user_fullname
    today_date=utils.today()
    get_emp=frappe.db.sql(""" select name  from `tabEmployee` where user_id='{}'  """.format(user),as_dict=1)
    if not val:
        return
        
    values=json.loads(val)
    #from_times_split=values.get("ft_time").split(" ")[0]
    d={"doctype":"Timesheet","employee":get_emp[0]['name']}
    hours=time_diff_in_hours(values.get("to_time"),values.get("ft_time"))
    d['without_source']=1
    d['missing']=1
    d['verified']="in review"
    d["why"]=values.get("why")

    doc=frappe.get_doc(d)
    row=doc.append("time_logs",{})
    row.activity_type="Execution"
    row.from_time=values.get("ft_time")
    row.to_time=values.get("to_time")
    row.completed=1
    row.source_type="scheduled"
    row.hours=float(hours)
    doc.insert(ignore_permissions=True)
    doc.submit()
    frappe.msgprint("Created successfully")




@frappe.whitelist()
def make_timesheet_miss_manul(why=None,emp=None,from_time=None,to_time=None,name=None):
    split_time=from_time.split(" ")
    get_date_split=split_time[0]
    check_ts=frappe.db.sql(""" select name from `tabTimesheet` where start_date='{}' and docstatus=1 """.format(get_date_split),as_dict=1)
    if len(check_ts)==0:
        frappe.msgprint("Sorry You are absent that day")
        return

    d={"doctype":"Timesheet","employee":emp}
    hours=time_diff_in_hours(to_time,from_time)
    d['without_source']=1
    d['missing']=1
    d['verified']="in review"
    d["why"]=why
    
    doc=frappe.get_doc(d)
    row=doc.append("time_logs",{})
    row.activity_type="Execution"
    row.from_time=from_time
    row.to_time=to_time
    row.completed=1
    row.source_type="scheduled"
    row.hours=float(hours)
    doc.insert(ignore_permissions=True)
    doc.submit()
    miss_doc=frappe.get_doc("Timesheet Missing",name)
    miss_doc.db_set("added",1, update_modified=False)
    frappe.msgprint("Created successfully")