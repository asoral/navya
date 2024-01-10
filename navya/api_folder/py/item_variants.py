import frappe
import json
import re
from frappe import _
from frappe.utils import cstr, flt
from random import randint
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
            added_attributes=[]
            dup=[]
            flag=[]
            doc.uoms=[]
            doc.attributes=[]
            doc.item_defaults=[]
            for m in variant.attributes:
                if m['attribute'] not in dup:
                    row=doc_item.append("attributes",{})
                    row.attribute=m['attribute']
                    row.attribute_value=m['attribute_value']
                    dup.append(m['attribute'])
            variant.save()
            frappe.msgprint("Item Created")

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
    dup_item_att=[]


    for d in template.attributes:
        if d.attribute not in dup_item_att:
            variant_attributes.append({"attribute": d.attribute, "attribute_value": args.get(d.attribute)})
            dup_item_att.append(d.attribute)



    variant.set("attributes", variant_attributes)
    copy_attributes_to_variant(template, variant)
    make_variant_item_code_custom(template.item_code, template.item_name, variant)
    return variant



def make_variant_item_code_custom(template_item_code, template_item_name, variant):
    if variant.item_code:
        get_digit=re.findall(r'\d+',variant.item_code)
        combine_digit=[]
        if get_digit:
            if len(get_digit)>1:
                dg=get_digit[0]+get_digit[1]
                combine_digit.append(dg)
            if len(get_digit)==1:
                dg=get_digit[0]
                combine_digit.append(dg)
        #get item name
        cutsom_name=item_remame(name=variant.item_code)
        if combine_digit and cutsom_name:
            ab="-".join(abbreviations)
            final_code=combine_digit[0]+"-"+ab
            variant.item_code =final_code
            variant.item_name =cutsom_name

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
        #get digit form code
        get_digit=re.findall(r'\d+',template_item_code)
        combine_digit=[]
        if get_digit:
            print(get_digit,'get_digit')
            if len(get_digit)>1:
                dg=get_digit[0]+"-"+get_digit[1]
                combine_digit.append(dg)
            if len(get_digit)==1:
                dg=get_digit[0]
                combine_digit.append(dg)
        #get item name
        cutsom_name=item_remame(name=template_item_name)
        if not combine_digit:
            n=3
            range_start = 10**(n-1)
            range_end = (10**n)-1
            randomd=randint(range_start, range_end)
            combine_digit.append(str(randomd))


        if combine_digit and cutsom_name:
            print(combine_digit,'combine_digit')
            ab="-".join(abbreviations)
            final_code=combine_digit[0]+"-"+ab
            print(final_code,'final')
            variant.item_code =final_code
            variant.item_name =cutsom_name




@frappe.whitelist()
def remove_duplicate_attribute_btn(item_custom=None):
    doc=frappe.get_doc("Item",item_custom)
    added_attributes=[]
    dup=[]
    flag=[]
    doc.uoms=[]
    doc.attributes=[]
    doc.item_defaults=[]
    for m in doc.attributes:
        if m['attribute'] not in dup:
            row=doc_item.append("attributes",{})
            row.attribute=m['attribute']
            row.attribute_value=m['attribute_value']
            dup.append(m['attribute'])

    doc.save()



@frappe.whitelist(allow_guest=True)
def item_remame(name=None):
    if name:
        res =" ".join(re.findall("[a-zA-Z]+", name))
        split_res=res.split(" ")
        new_str_list=[]
        for i in split_res:
            str_i=str(i)
            if len(str_i)>1 and not str_i.isupper() and str_i not in new_str_list:
                new_str_list.append(str_i)
        join_final_name=" ".join(new_str_list)
        if join_final_name:
            return join_final_name
        else:
            return " .."


