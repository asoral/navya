import frappe
import uuid
import re
import random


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



