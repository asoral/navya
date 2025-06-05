import frappe
def get_warehouse_contact(name,warehouse):
    print("name and warehouse",name ,"*****", warehouse)
    contacts = frappe.db.sql(f"""
        SELECT c.first_name
        FROM `tabContact` c
        JOIN `tabDynamic Link` dl ON dl.parent = c.name
        JOIN `tabStock Entry` se ON se.name = '{name}'
        WHERE dl.link_doctype = 'Warehouse' and dl.link_name = '{warehouse}'
    """, as_dict=True)
    for cont in contacts:
        return cont.first_name


def get_source_warehouse(name):
    doc = frappe.get_doc("Stock Entry",name)
    source_warehouse = None
    for item in doc.items:
        source_warehouse = item.s_warehouse
        return source_warehouse

def get_target_warehouse(name):
    doc = frappe.get_doc("Stock Entry",name)
    target_warehouse = None
    for item in doc.items:
        target_warehouse = item.t_warehouse
        return target_warehouse
    

def get_transit_warehouse(name):
    doc = frappe.get_doc("Stock Entry",name)
    target_warehouse = doc.custom_transit
    return target_warehouse

def get_item_tag_record(name):
    item = frappe.get_value('Pattern',{"item_code":name},"name")
    return item

def get_item_price_list_record(name):
    rate=frappe.db.sql("""select price_list from `tabItem Price` where workflow_state="Approved" and item_code='{}' ORDER BY modified DESC   """.format(name),as_dict=1)
    price_list = None
    for rt in rate:
        price_list = rt.price_list
        return price_list
        