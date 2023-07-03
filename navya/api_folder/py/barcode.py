import frappe
import uuid
import re
import random
import json
from typing import Dict, Optional
import string
from frappe import _
from frappe.query_builder.functions import CombineDatetime
from frappe.utils import cstr, flt, get_link_to_form, nowdate, nowtime
from navya.api_folder.py.project import make_custom_variants_so
import erpnext
from erpnext.stock.valuation import FIFOValuation, LIFOValuation

BarcodeScanResult = Dict[str, Optional[str]]



#---------barcode ------create_barcode_pylib
import base64
import barcode
from barcode import EAN13
from barcode.writer import ImageWriter
#--------------end barcode lib






@frappe.whitelist()
def barcode_generator_item(doc,method):
    if doc.item_code:
        item_digit_list=re.findall(r'\d+', doc.item_code)
        if item_digit_list:
            digits_len=item_digit_list[0]
            if len(digits_len)>2:
                if len(digits_len)==3:
                    ran=str(random.randint(100,900))
                    final_digit=digits_len+"00"+ran
                    row = doc.append("barcodes", {})
                    row.barcode=final_digit

            else:
                unique_id=str(uuid.uuid4().int)[:8]
                row = doc.append("barcodes", {})
                row.barcode=unique_id



@frappe.whitelist()
def scan_barcode(search_value: str) -> BarcodeScanResult:

	def set_cache(data: BarcodeScanResult):
		frappe.cache().set_value(f"erpnext:barcode_scan:{search_value}", data, expires_in_sec=120)


	def get_cache() -> Optional[BarcodeScanResult]:
		if data := frappe.cache().get_value(f"erpnext:barcode_scan:{search_value}"):
			return data


	if scan_data := get_cache():
		return scan_data

	# search barcode no

	barcode_data = frappe.db.get_value(
	    "Item Barcode",
		{"barcode": search_value},
		["barcode", "parent as item_code", "uom"],
		as_dict=True,
	)


	if barcode_data:
		items=[barcode_data['item_code']]
		items=json.dumps(items)
		item_custom=make_custom_variants_so(items)
		_update_item_info(barcode_data)
		set_cache(barcode_data)
		barcode_data['item_code']=item_custom
		return barcode_data

	# search serial no
	serial_no_data = frappe.db.get_value(
		"Serial No",
		search_value,
		["name as serial_no", "item_code", "batch_no"],
		as_dict=True,
	)
	if serial_no_data:
		_update_item_info(serial_no_data)
		set_cache(serial_no_data)
		return serial_no_data

	# search batch no
	batch_no_data = frappe.db.get_value(
		"Batch",
		search_value,
		["name as batch_no", "item as item_code"],
		as_dict=True,
	)
	if batch_no_data:
		_update_item_info(batch_no_data)
		set_cache(batch_no_data)
		return batch_no_data

	return {}


def _update_item_info(scan_result: Dict[str, Optional[str]]) -> Dict[str, Optional[str]]:
	if item_code := scan_result.get("item_code"):
		if item_info := frappe.get_cached_value(
			"Item",
			item_code,
			["has_batch_no", "has_serial_no"],
			as_dict=True,
		):
			scan_result.update(item_info)
	return scan_result

@frappe.whitelist()
def barcode_generator_set(doc,method):

    if doc.item_code:
        split_code=doc.item_code.split("-")
        split_spce=doc.item_code.split(" ")
        dlist=[]
        clist=[]
        for i in split_code:
            i_space=i.strip()
            if i_space.isupper():
                clist.append(i_space[:2])

            if i_space.isdigit():
                dlist.append(i_space)


        d3="".join(dlist) or ""
        d5="".join(clist)
        c=d3+d5
        c_final=c.strip()
        print(dlist)
        print(clist)
        print(c_final,'c_final')
        if doc.item_bcode_no:
            exists_b=frappe.db.sql(""" select name from  `tabItem Barcode` where barcode='{}'  """.format(doc.item_bcode_no),as_dict=1)
            if len(exists_b)==0 and len(doc.item_bcode_no)>3:
                row=doc.append("barcodes",{})
                row.barcode=c_final
                return
            
            
        if not doc.item_bcode_no and len(c_final)>4:
            doc.set("item_bcode_no",c_final)
            exists_b=frappe.db.sql(""" select name from  `tabItem Barcode` where barcode='{}'  """.format(c_final),as_dict=1)
            if len(exists_b)==0:
                row=doc.append("barcodes",{})
                row.barcode=c_final
                return
                
        
        
            




frappe.whitelist()
def barcode_generator_set_1():
    get_all_items=frappe.db.sql("""select name from `tabItem` where item_group='Sample' and disabled=0 and ignore_project=0 and is_customer_provided_item=0 """,as_dict=1)
    for j in get_all_items:
        item_code=j['name']
        doc=frappe.get_doc("Item",j['name'])
        if frappe.db.exists("Item",doc.variant_of)  and item_code not in ['123 -1 test -Dress-M-INK BL','1111 P-146 NAVF20-L-OFW-CHA-BP','0032','0032 -103 DS18DBPF02.1-MLT C-S-MDAL'] and frappe.db.exists("Item",item_code):
            doc=frappe.get_doc("Item",j['name'])
            print(item_code)
            split_code=item_code.split("-")
            split_spce=item_code.split(" ")
            dlist=[]
            clist=[]
            for i in split_code:
                i_space=i.strip()
                if i_space.isupper():
                    clist.append(i_space[:2])

                if i_space.isdigit():
                    dlist.append(i_space)


            d3="".join(dlist) or ""
            d5="".join(clist)
            c=d3+d5
            c_final=c.strip()
            print(dlist)
            print(clist)
            print(c)
            if c_final:
                exists_b=frappe.db.sql(""" select name from  `tabItem Barcode` where barcode='{}' """.format(c_final),as_dict=1)
                if len(exists_b)==0:
                    row=doc.append("barcodes",{})
                    row.barcode=c_final
                    doc.set("item_bcode_no",c_final)
                    doc.set("ignore_project",1)
                    doc.save()
                    frappe.db.commit()
                    # doc.reload()
                    # doc.db_update()
                    # frappe.clear_cache()
                    # doc.save()
                    # frappe.db.commit()



frappe.whitelist()
def create_barcode_pylib(item=None):
    b_code_list=[]
    if not item:
         return
    
    doc=frappe.get_doc("Item",item)
    if doc.ignore_project==1:
         print('ignore')
         return
    print(doc.name)
    if doc.item_bcode_no:
         print("216barcode section")
         b_code_list.append(doc.item_bcode_no.strip())
    else:
         print("219section")
         get_code=code_barcode_make(item_name=item)
         b_code_list.append(get_code.strip())
         
    if not b_code_list:
        print("No code Found")
        return
        
    
    print(b_code_list,'227')

    if b_code_list:
        print(b_code_list,232,'ssssssssssssssss')
        if not b_code_list[0].strip():
             return
        
        barcode_format = barcode.get_barcode_class('CODE128')
        my_barcode = barcode_format(b_code_list[0], writer=ImageWriter())
        #print(my_barcode,'my_barcode')
        save_img=my_barcode.save("navyacode")
        with open(save_img, "rb") as img_file:
            my_string = base64.b64encode(img_file.read())
            d={'doctype':"File","file_name":"bcode.png","content":my_string,"decode":True}
            d['attached_to_doctype']="Item"
            d['attached_to_name']=item
            file_saveb=frappe.get_doc(d)
            file_saveb.save()
            frappe.db.commit()
            file_url =file_saveb.file_url
            itemdoc=frappe.get_doc("Item",item)
            itemdoc.set("imageb",file_url)
            itemdoc.set("ignore_project",1)
            itemdoc.set("item_bcode_no",b_code_list[0])
            itemdoc.save()
            frappe.db.commit()

        #see code core/file.utils.py#extract_images_from_html
        # file_url =file_saveb.file_url
        # frappe.flags.has_dataurl = True
        # return f'<img src="{file_url}"'
        #frappe.db.commit()

frappe.whitelist()
def create_barcode_pylib_hook(doc,method):
    if doc.get("__islocal"):
         return

    b_code_list=[]
    if not doc.name:
         return
    if doc.imageb:
         return
         
    if doc.item_bcode_no:
         b_code_list.append(doc.item_bcode_no.strip())
         
    else:
        get_code=code_barcode_make(item_name=doc.name)
        b_code_list.append(get_code.strip())
        
        
    if not b_code_list:
         return
    
    
    if b_code_list:
        if not b_code_list[0].strip():
             return
        
        
        barcode_format = barcode.get_barcode_class('CODE128')
        my_barcode = barcode_format(b_code_list[0], writer=ImageWriter())
        save_img=my_barcode.save("pybarcodes")
        with open(save_img, "rb") as img_file:
            my_string = base64.b64encode(img_file.read())
            d={'doctype':"File","file_name":"bcode.png","content":my_string,"decode":True}
            d['attached_to_doctype']="Item"
            d['attached_to_name']=doc.name
            file_saveb=frappe.get_doc(d)
            file_saveb.save(ignore_permissions=True)
            file_url =file_saveb.file_url
            doc.set("imageb",file_url)
            doc.set("item_bcode_no",b_code_list[0])

frappe.whitelist()
def create_barcode_tag(doc,method):
     if not doc.name:
          return
     if doc.items:
          for i in doc.items:
            if not i.imageb:
                doc_item_tag=frappe.get_doc("Item",i.item_code)
                if doc_item_tag.ignore_project==1:
                     doc_item_tag.set('ignore_project',0)
                     
                else:
                     doc_item_tag.set('ignore_project',1)
                     
                doc_item_tag.save(ignore_permissions=True)
                i.set("imageb",doc_item_tag.imageb)
                   
                   
    


frappe.whitelist()
def code_barcode_make(item_name=None):
    
    item_code=item_name
    split_code=item_code.split("-")
    split_spce=item_code.split(" ")
    dlist=[]
    clist=[]
    for i in split_code:
        i_space=i.strip()
        if i_space.isupper():
             print(i_space,'i_space')
             clist.append(i_space[:2])
             
        if i_space.isdigit():
             dlist.append(i_space)
             
             
    d3="".join(dlist) or ""
    d5="".join(clist)
    c=d3+d5
    c_final=c.strip()
    return c_final



