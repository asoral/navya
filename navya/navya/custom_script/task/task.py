from __future__ import unicode_literals
import frappe
from frappe.model.mapper import get_mapped_doc, map_child_doc
from frappe.utils import flt, nowdate, getdate
from frappe import _

@frappe.whitelist()
def check_for_previous_task_status(login_user, doc_name):
    emp_id = frappe.db.get_value("Employee", {'user_id':login_user}, 'name')
    task_list =[i['name'] for i in frappe.db.get_list("Task","name", filters={'status':["in", ['Open', 'Working', 'Pending Review']], 'employee': emp_id , 'name':["!=",doc_name]})]
    if len(task_list) > 0:
        task_list = str(task_list)[1:-1]
        frappe.throw("The status of task(s) <b>'{0}'</b> should be complete first".format(task_list))
        return True
    else:
        return False
    
@frappe.whitelist()
def open_timesheet(source_name, target_doc=None):
    target_doc = get_mapped_doc("Task", source_name, {
        "Task": {
            "doctype": "Timesheet"
            }
         }, target_doc)
    source_doc = frappe.get_doc("Task", source_name)
    
    if source_doc:
        table_map = {
                "doctype": "Timesheet Detail",
            }
        map_child_doc(source_doc, target_doc, table_map, source_doc)
    return target_doc
