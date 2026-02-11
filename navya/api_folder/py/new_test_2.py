import frappe


@frappe.whitelist()
def check_paid_amount(doc,method):
	for i in doc.items:
		if i.against_sales_invoice and i.against_sales_order:
			so=frappe.get_doc("Sales Order",i.against_sales_order)
			si=frappe.get_doc("Sales Invoice",i.against_sales_invoice)
			if si.status not in ["Paid","Partly Paid"]:
				frappe.throw("Sales Order is not fully Paid")


@frappe.whitelist()
def sample_items_not_delivery(doc,method):
     if doc.skip==0:
          for i in doc.items:
            item_doc=frappe.get_doc("Item",i.item_code)
            if item_doc.item_group=="Sample":
                if not item_doc.custom_allow_sale_of_sample:
                    frappe.throw("Sample Item cannot be delivered")



@frappe.whitelist()
def reset_serial(si=None):
    if not si:
        return
    
    doc=frappe.get_doc("Sales Invoice",si)
    for i in doc.items:
        print(i.item_code)
        item=frappe.get_doc("Item",i.item_code)
        item.db_set("has_serial_no",0, update_modified=False)
        item.db_set("name_set",item.serial_no_series, update_modified=False)
        item.barcodes=[]
        item.save()
        frappe.db.commit()




@frappe.whitelist()
def set_serial_again(si=None):
    if not si:
        return
    
    
    doc=frappe.get_doc("Sales Invoice",si)
    for i in doc.items:
        print(i.item_code)
        item=frappe.get_doc("Item",i.item_code)
        item.db_set("has_serial_no",1, update_modified=False)
        if not item.serial_no_series:
            item.db_set("serial_no_series",item.name_set, update_modified=False)
        sr=frappe.db.sql("""select name from `tabSerial No` where item_code='{}' and status="Active" """.format(i.item_code),as_dict=1)
        if len(sr)!=0:
            print(sr)
            item.barcodes=[]
            for j in sr:
                row = item.append("barcodes", {})
                row.barcode=j['name']
        item.save()
        frappe.db.commit()



@frappe.whitelist()
def unlink_pattern_and_item_so(name=None):
    if not name:
        return
    
    frappe.db.sql("""update `tabPattern` set customer_order_number=null where customer_order_number='{}'  """.format(name))
    frappe.db.sql("""update `tabItem` set sales_order=null where sales_order='{}'  """.format(name))
    frappe.db.commit()
    frappe.msgprint("Delick Pattern and Item")

