import frappe
import json
import re
from frappe import _
from frappe.utils import cstr, flt
from erpnext.controllers.item_variant import (
 create_multiple_variants,generate_keyed_value_combinations,get_variant,
 create_variant,copy_attributes_to_variant,make_variant_item_code)



@frappe.whitelist()
def create_multiple_variants_custom(item, args):
    count = 0
    if isinstance(args, str):
        args = json.loads(args)
        
        
    args_set = generate_keyed_value_combinations(args)
    for attribute_values in args_set:
        if not get_variant(item, args=attribute_values):
            variant = create_variant_custom(item, attribute_values)
            variant.save()
            
            count += 1
            
    return count



@frappe.whitelist()
def create_variant_custom(item, args):
    
    if isinstance(args, str):
        args = json.loads(args)
        
    
    template = frappe.get_doc("Item", item)
    variant = frappe.new_doc("Item")
    variant.variant_based_on = "Item Attribute"
    variant_attributes = []
    
    
    for d in template.attributes:
        variant_attributes.append({"attribute": d.attribute, "attribute_value": args.get(d.attribute)})
        
        
        
    variant.set("attributes", variant_attributes)
    copy_attributes_to_variant(template, variant)
    make_variant_item_code_custom(template.item_code, template.item_name, variant)
    return variant
    
    
    
def make_variant_item_code_custom(template_item_code, template_item_name, variant):
    if variant.item_code:
        codes=variant.item_code
        codes_split=codes.split("-")
        code_split_no=codes_split[0].split(" ")
        item_code_set=[]
        item_name_set=[]
        for i in codes_split:
            if i.isupper():
                item_code_set.append(i)
            else:
                item_name_set.append(i)
                
                
        item_code_join=str(code_split_no[0])+"-"+"-".join(item_code_set)
        item_name_join="-".join(item_name_set)
        item_name_last=''.join([i for i in item_name_join if not i.isdigit()])
        item_name_final=item_name_last.replace("-", "")
        variant.item_code=item_code_join
        variant.item_name=item_name_final
        return
        
        
    abbreviations = []
    for attr in variant.attributes:
        item_attribute = frappe.db.sql(
			"""select i.numeric_values, v.abbr
			from `tabItem Attribute` i left join `tabItem Attribute Value` v
				on (i.name=v.parent)
			where i.name=%(attribute)s and (v.attribute_value=%(attribute_value)s or i.numeric_values = 1)""",
			{"attribute": attr.attribute, "attribute_value": attr.attribute_value},
			as_dict=True,
		)
        
        if not item_attribute:
            continue
        
        
        abbr_or_value = (
        cstr(attr.attribute_value) if item_attribute[0].numeric_values else item_attribute[0].abbr
		)
        
        abbreviations.append(abbr_or_value)
        
        
    if abbreviations:
        digit_temp=template_item_code.split("-")
        temp_no=digit_temp[0]+"-"+digit_temp[1]
        item_name_custom=''.join([i for i in template_item_name if not i.isdigit()])
        item_name_replace=item_name_custom.replace("-", "")
        item_name_strip=item_name_replace.strip()
        item_list=[]
        for m in digit_temp:
            if not m.isdigit():
                item_list.append(m)
                
        item_name_joins="-".join(item_list)
        item_name_default=item_name_joins.strip()


        variant.item_code = "{0}-{1}".format(temp_no, "-".join(abbreviations))
        variant.item_name =item_name_default
        # codes=variant.item_code
        # codes_split=codes.split("-")
        # code_split_no=codes_split[0].split(" ")
        # item_code_set=[]
        # item_name_set=[]
        # for i in codes_split:
        #     if i.isupper():
        #         item_code_set.append(i)
        #     else:
        #         item_name_set.append(i)
                
        # item_code_join=str(code_split_no[0])+"-"+"-".join(item_code_set)
        # item_name_join="-".join(item_name_set)
        # item_name_last=''.join([i for i in item_name_join if not i.isdigit()])
        # item_name_final=item_name_last.replace("-", "")
        # variant.item_code=item_code_join
        # variant.item_name=item_name_final
