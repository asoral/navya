import frappe


@frappe.whitelist()
def check_paid_amount(doc,method):
    for i in doc.items:
        pe_amount=[0]
        if i.against_sales_invoice and i.against_sales_order and frappe.db.exists("Sales Order",i.against_sales_order):
            so=frappe.get_doc("Sales Order",i.against_sales_order)
            grand=so.grand_total
            get_iv=frappe.db.sql("""select parent from `tabSales Invoice Item` where docstatus=1 and sales_order='{}'  """.format(i.against_sales_order),as_dict=1)
            pe_so=frappe.db.sql(""" select sum(allocated_amount) as amt  from `tabPayment Entry Reference` where docstatus=1 and reference_doctype="Sales Order" and reference_name='{}'   """.format(i.against_sales_order),as_dict=1)
            if len(get_iv)!=0:
                for j in get_iv:
                    pe_iv=frappe.db.sql(""" select allocated_amount as amt from `tabPayment Entry Reference` where docstatus=1 and reference_doctype="Sales Invoice" and reference_name='{}'   """.format(j['parent']),as_dict=1)

                    if len(pe_iv)!=0:
                        for k in pe_iv:
                            if k['amt']!=None:
                                pe_amount.append(k['amt'])
                                
                                
            if len(pe_so)!=0:
                if pe_so[0]['amt']!=None:
                    pe_amount.append(pe_so[0]['amt'])

            print(sum(pe_amount),99999999)
            print(grand,8888888)

            #frappe.msgprint("heeloo {}".format(sum(pe_amount)))

            if sum(pe_amount)!=grand:
                if sum(pe_amount)<grand:
                    frappe.throw("Sales Order is not fully Paid")




        if not i.against_sales_invoice and i.against_sales_order:
            so=frappe.get_doc("Sales Order",i.against_sales_order)
            grand=so.grand_total
            pe_aso=frappe.db.sql(""" select sum(allocated_amount) as amt  from `tabPayment Entry Reference` where docstatus=1 and reference_doctype="Sales Order" and reference_name='{}'   """.format(i.against_sales_order),as_dict=1)
            if len(pe_aso)!=0:
                if pe_aso[0]['amt']!=None:
                    pe_amount.append(pe_aso[0]['amt'])


            if sum(pe_amount)!=grand:
                if sum(pe_amount)<grand:
                    frappe.throw("Sales Order is not fully Paid")


        if  not i.against_sales_invoice and not  i.against_sales_order:
            frappe.throw("Please Add Any Reference")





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

