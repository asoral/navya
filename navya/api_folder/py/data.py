import frappe
import json


@frappe.whitelist()
def bulk_table_merge(tb_name=None,event=None,name=None):
    if not tb_name and not event and not name:
        return

    tables_name=json.loads(tb_name)
    event=json.loads(event)
    current_event=frappe.get_doc("Events",name)

    for i in event:
        doc=frappe.get_doc("Events",i)
        for j in tables_name:
            if j=='Table No.1':
                tab_1=doc.event_item
                for m in tab_1:
                    row = current_event.append("event_item", {})
                    row.item_code =m.item_code

            if j=="Table No.2":
                tab_2=doc.event_items
                for kl in tab_2:
                    row = current_event.append("event_items", {})
                    row.item_code =kl.item_code

            if j=="Table No.3":
                pass
    current_event.save(ignore_permissions=True)