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
