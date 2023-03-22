import frappe


@frappe.whitelist()
def delete_items_not_extists(doctype=None):
    #print('aaaaaaaaaaaa')
    if not doctype:
        return
        
    if doctype in ['Sales Order','Item','Work Order','BOM']:
        return
        
    print(doctype,'doctype')
    
    get_items=frappe.db.sql("""select item_code,name from `tab{}`  """.format(doctype),as_dict=1)
    if len(get_items)!=0:
        for i in get_items:
            if not frappe.db.exists("Item",i['item_code']):
                print(i['item_code'])
                frappe.db.sql(""" delete from `tab{}` where name='{}'  """.format(doctype,i['name']))
                frappe.db.commit()





