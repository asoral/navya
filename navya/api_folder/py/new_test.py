import frappe
import json
from navya.api_folder.py.item_variants import create_multiple_variants_custom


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





@frappe.whitelist()
def create_varinat_of_sizes(sizes=None,item=None):
    if not sizes and not item:
        return
    

    items_list=[]

    sizes_make=['Small','Large','Medium']
    made_sizes=[]
    doc=frappe.get_doc("Item",item)
    doc_parent=frappe.get_doc("Item",doc.variant_of)
    print(doc.variant_of,doc.name)
    attbi=frappe.db.sql("""select attribute_value from `tabItem Variant Attribute` where attribute="Size" and variant_of='{}'   """.format(doc.variant_of),as_dict=1)
    if len(attbi)!=0:
        if attbi[0]['attribute_value'] in sizes_make:
            sizes_make.remove(attbi[0]['attribute_value'])
    

    if sizes_make:
        print("yes",sizes_make)
        d={}
        for j in doc.attributes:
            if j.attribute!="Size":
                d[j.attribute]=[j.attribute_value]
            
        for i in sizes_make:
            d['Size']=[i]
            print(d,'dddddict')
            print()
            print(doc.name,'item_name')
            create_multiple_variants_custom(doc.variant_of,d)
            frappe.msgprint("Created")
            frappe.db.commit()





