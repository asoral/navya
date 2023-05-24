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
        print(c)
        if not doc.item_barcode and c_final:
            doc.set("item_barcode",c_final)
            exists_b=frappe.db.sql(""" select name from  `tabItem Barcode` where parent='{}' and barcode='{}' """.format(doc.item_code,c),as_dict=1)
            if len(exists_b)==0:
                row=doc.append("barcodes",{})
                row.barcode=c




