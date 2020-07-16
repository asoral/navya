from __future__ import unicode_literals
import frappe
from frappe.model.mapper import get_mapped_doc, map_child_doc
from frappe.utils import flt, nowdate, getdate
from frappe import _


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
