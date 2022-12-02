import frappe
import json
from erpnext.controllers.item_variant import (create_multiple_variants,generate_keyed_value_combinations,get_variant,create_variant,
			copy_attributes_to_variant,make_variant_item_code)





@frappe.whitelist()
def create_variant(item, args):
	frappe.throw("testing")
	if isinstance(args, string_types):
		args = json.loads(args)

	template = frappe.get_doc("Item", item)
	variant = frappe.new_doc("Item")
	variant.variant_based_on = "Item Attribute"
	if template.automate==1:
		if frappe.db.exists("Item Group","Sample"):
			variant.item_group="Sample"
		else:
			frappe.throw("Item Group Sample not exists")
	variant_attributes = []

	for d in template.attributes:
		variant_attributes.append({"attribute": d.attribute, "attribute_value": args.get(d.attribute)})

	variant.set("attributes", variant_attributes)
	copy_attributes_to_variant(template, variant)
	make_variant_item_code(template.item_code, template.item_name, variant)
	

	return variant



@frappe.whitelist()
def set_project_att(doc,method):
	if doc.project and doc.variant_of:
		for i in  doc.attributes:
			i.db_set("project",doc.project, update_modified=False)



@frappe.whitelist(allow_guest=True)
def set_price_tag(item_code=None):
	if item_code!=None:
		rate=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and item_code="{}" ORDER BY creation DESC limit 1""".format(item_code),as_dict=1)
		if len(rate)!=0:
			return  rate[0]['price_list_rate']
		else:
			return 0

@frappe.whitelist(allow_guest=True)
def create_item_price(doc,method):
	if doc.variant_of:
		price=frappe.db.sql("""select name,price_list_rate,price_list from `tabItem Price` where item_code='{}' and workflow_state="Approved"  ORDER BY creation DESC limit 1""".format(doc.variant_of),as_dict=1)
		if len(price)!=0:
			d={"doctype":"Item Price", "item_code":doc.item_code,"price_list_rate":price[0]['price_list_rate'],"price_list":price[0]['price_list']}
			ip=frappe.get_doc(d)
			ip.insert()
			ip.db_set("workflow_state","Approved",update_modified=False)
			#frappe.db.commit()




@frappe.whitelist(allow_guest=True)
def change_group(doc,method):
	if doc.variant_of:
		doc.set('item_group',"Sample")
		doc.update()
