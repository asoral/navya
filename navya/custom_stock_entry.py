import json
import frappe


@frappe.whitelist()
def start_transit(start_transit, items):
    start_item_code = start_transit
    
    items = json.loads(items)
    sc_total = 0
    for item in items:
        
        if start_item_code == item.get("item_code"):
            sc_total += 1

            doc = frappe.get_doc("Stock Entry", item.get("parent"))
            
            for child_item in doc.items:
                if child_item.item_code == item.get("item_code"): 
                    
                    sc_total += child_item.custom_start_transit
                    child_item.custom_start_transit = sc_total
                    child_item.db_set("custom_start_transit", sc_total)
            
            frappe.msgprint("Start transit item updated.")



@frappe.whitelist()
def end_transit(start_transit, items):
    start_item_code = start_transit
    
    items = json.loads(items)
    sc_total = 0
    for item in items:
        
        if start_item_code == item.get("item_code"):
            sc_total += 1

            doc = frappe.get_doc("Stock Entry", item.get("parent"))
            
            for child_item in doc.items:
                if child_item.item_code == item.get("item_code"): 
                    
                    sc_total += child_item.custom_end_transit
                    child_item.custom_start_transit = sc_total
                    child_item.db_set("custom_end_transit", sc_total)
            
            frappe.msgprint("End transit item updated.")


@frappe.whitelist()
def add_naming_series(stock_entry_type):
    series = frappe.get_value("Stock Entry Type", {"purpose":stock_entry_type}, "custom_naming_series")
    return series
