# Copyright (c) 2024, Indictrans and contributors
# For license information, please see license.txt


import frappe
from frappe import _
from frappe.utils import flt

def execute(filters=None):
    columns, data = [], []
    data = get_data(filters)
    columns = get_columns()

    return columns, data

def get_data(filters):
    data = []
    conditions=[]

    # --------------------------------------------------------------------------

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    if filters.get("project"):
        project = filters.get("project")
        conditions.append(f"pp.project = '{project}'")

    if filters.get("status"):
        status_list = filters.get("status")  # Get the list of selected statuses
        formatted_status = ", ".join(f"'{s}'" for s in status_list)  # Format for SQL
        conditions.append(f"pp.status IN ({formatted_status})")

    if filters.get("sales_order"):
        if filters.get("sales_order") == "Without Sales Order":
            conditions.append(f"ppmr.custom_so = '0'")
        elif filters.get("sales_order") == "With Sales Order":
            conditions.append(f"ppmr.custom_so = '1'")
    
    if filters.get("started") == 1:
        conditions.append(f"pp.status in ('Submitted','In Process','Material Requested')")

    conditions_str = " AND ".join(conditions) if conditions else "1=1"

    production_plans =frappe.db.sql(f"""
        SELECT distinct (pp.name),
        pp.posting_date
        FROM `tabProduction Plan` pp
        JOIN `tabProduction Plan Material Request` ppmr ON ppmr.parent = pp.name
        WHERE pp.posting_date BETWEEN '{from_date}' AND '{to_date}'
        AND {conditions_str}
        ORDER BY pp.posting_date DESC
    """,as_dict=True)

    # ------------------------------------------------------------------------------------------

    # from_date = None
    # to_date = None
  
    # if filters.get("from_date"):
    #     from_date = filters.get("from_date")
    
    # if filters.get("to_date"):
    #     to_date = filters.get("to_date")

    # project = filters.get("project")
    # production_plan_filters = {
    #     "posting_date": ("between", [from_date, to_date]),"status": ['NOT IN', "Closed, Cancelled"]
    # }
    # if project:
    #     production_plan_filters["project"] = project

    
    # production_plans = frappe.get_all("Production Plan",filters= production_plan_filters,fields=["name","posting_date"])

       

    for plan in production_plans:
        if not plan.name:
            continue
        order_qty_total = 0
        produced_qty_total = 0
        pending_qty_total = 0

        production_plan_doc = frappe.get_cached_doc("Production Plan", plan.name)
              
        material_transfer = frappe.get_all(
                "Stock Entry",
                filters={"custom_linked_production_plan": plan.name, "stock_entry_type":"Material Transfer","docstatus":1},
                fields=["name"]
            )
        purchase = frappe.get_all(
                "Stock Entry",
                filters={"custom_linked_production_plan": plan.name, "stock_entry_type":"Material Transfer for Manufacture","docstatus":1},
                fields=["name"]
            )
        mf_stock = frappe.get_all(
                "Stock Entry",
                filters={"custom_linked_production_plan": plan.name, "stock_entry_type":"Manufacture","docstatus":1},
                fields=["name"]
            )
        is_sub_purchase_order = frappe.db.get_all(
            "Purchase Order",
            filters={"name": ["in", frappe.db.get_all("Purchase Order Item", filters={"production_plan": plan.name,"docstatus":1}, pluck="parent")],"is_subcontracted":1},
            fields=["name"]
        )

        purchase_order = frappe.db.get_all(
            "Purchase Order",
            filters={"name": ["in", frappe.db.get_all("Purchase Order Item", filters={"production_plan": plan.name,"docstatus":1}, pluck="parent")],"is_subcontracted":0},
            fields=["name"]
        )


        is_sub_purchase_receipt = frappe.db.get_all(
            "Purchase Receipt",
            filters={"name": ["in", frappe.db.get_all("Purchase Receipt Item", filters={"custom_production_plan": plan.name,"docstatus":1}, pluck="parent")],"is_subcontracted":1},
            fields=["name"]
        )


        purchase_receipt = frappe.db.get_all(
            "Purchase Receipt",
            filters={"name": ["in", frappe.db.get_all("Purchase Receipt Item", filters={"custom_production_plan": plan.name,"docstatus":1}, pluck="parent")],"is_subcontracted":0},
            fields=["name"]
        )

        subcont_receipt = frappe.db.sql(f"""
                    SELECT distinct sr.name
                    FROM `tabSubcontracting Receipt` sr
                    JOIN `tabSubcontracting Receipt Item` sri ON sri.parent = sr.name
                    WHERE sri.custom_production_plan = '{plan.name}'
                """,as_dict=True)



        send_to_sub_ord = frappe.db.sql(f"""
                select distinct se.name 
                from `tabStock Entry` se
                JOIN `tabSubcontracting Order` so ON se.subcontracting_order = so.name
                JOIN `tabPurchase Order` po ON po.name = so.purchase_order
                JOIN `tabPurchase Order Item` poi ON poi.parent = po.name
                JOIN `tabProduction Plan` pl ON pl.name = poi.production_plan
                WHERE se.stock_entry_type = 'Send to Subcontractor' AND pl.name = '{plan.name}'              
                    """,as_dict=True)
        



        mf_stock_entry_names = create_stock_entry_links(mf_stock)
        pur_stock_entry_names = create_stock_entry_links(purchase)
        mt_stock_entry_names = create_stock_entry_links(material_transfer)
        se_to_sub_stock_entry_names = create_stock_entry_links(send_to_sub_ord)

        is_sub_purchase_order_names = create_purchase_order_links(is_sub_purchase_order)
        purchase_order = create_purchase_order_links(purchase_order)
        is_sub_purchase_receipt_names = create_purchase_receipt_links(is_sub_purchase_receipt)
        subcont_receipt_names = create_subcontracting_receipt_links(subcont_receipt)
        purchase_receipt_names = create_purchase_receipt_links(purchase_receipt)



        for row in production_plan_doc.po_items:
            produced_qty = get_produced_qty(row)
            pending_qty = flt(row.planned_qty) - produced_qty

            order_qty_total += flt(row.planned_qty)
            produced_qty_total += produced_qty
            pending_qty_total += pending_qty
        

        data.append({
            "posting_date":plan.posting_date,
            "production_plan": plan.name,
            "order_qty": order_qty_total,
            "produced_qty": produced_qty_total,
            "pending_qty": pending_qty_total,
            "material_transfer_stock":mt_stock_entry_names,
            "purchase_stock":pur_stock_entry_names,
            "manufacture_stock":mf_stock_entry_names,
            "is_subcontracted_purchase_order":is_sub_purchase_order_names,
            "purchase_order":purchase_order,
            "is_subcontracted_purchase_receipt":is_sub_purchase_receipt_names,
            "purchase_receipt":purchase_receipt_names,
            "send_to_subcontractor_stock_entry": se_to_sub_stock_entry_names,
            "subcontracting_receipt": subcont_receipt_names,
        })

    return data


def create_stock_entry_links(entries):
    return ", ".join(
        [f'<a href="/app/stock-entry/{entry["name"]}" target="_blank">{entry["name"]}</a>' for entry in entries]
    ) if entries else "No Stock Entries"

def create_purchase_order_links(entries):
    return ", ".join(
        [f'<a href="/app/purchase-order/{entry["name"]}" target="_blank">{entry["name"]}</a>' for entry in entries]
    ) if entries else "No Purchase Order"

def create_purchase_receipt_links(entries):
    return ", ".join(
        [f'<a href="/app/purchase-receipt/{entry["name"]}" target="_blank">{entry["name"]}</a>' for entry in entries]
    ) if entries else "No Purchase Receipt"

def create_subcontracting_receipt_links(entries):
    return ", ".join(
        [f'<a href="/app/subcontracting-receipt/{entry["name"]}" target="_blank">{entry["name"]}</a>' for entry in entries]
    ) if entries else "No Subcontracting Receipt"

def get_produced_qty(row):
    """Fetch produced/received quantity for an item."""
    produced_qty = frappe.get_value(
        "Work Order",
        {"production_plan_item": row.name, "bom_no": row.bom_no, "production_item": row.item_code},
        "produced_qty",
    ) or 0

    return flt(produced_qty)

def get_columns():
    return [
        {
            "label": _("Posting Date"),
            "fieldtype": "Date",
            "fieldname": "posting_date",
            "width": 130,
        },
        {
            "label": _("Production Plan"),
            "fieldtype": "Link",
            "fieldname": "production_plan",
            "options": "Production Plan",
            "width": 240,
        },
        {
            "label": _("Order Qty"),
            "fieldtype": "Float",
            "fieldname": "order_qty",
            "width": 100,
        },
        {
            "label": _("Produced / Received Qty"),
            "fieldtype": "Float",
            "fieldname": "produced_qty",
            "width": 100,
        },
        {
            "label": _("Pending Qty"),
            "fieldtype": "Float",
            "fieldname": "pending_qty",
            "width": 100,
        },
        {
            "label": _("Material Transfer"),
            "fieldtype": "Data",
            "fieldname": "material_transfer_stock",
            "width": 230,
        },
        {
            "label": _("Material Transfer for Manufacture"),
            "fieldtype": "Data",
            "fieldname": "purchase_stock",
            "width": 230,
        },
        {
            "label": _("Manufacture Stock"),
            "fieldtype": "Data",
            "fieldname": "manufacture_stock",
            "width": 230,
        },
        {
            "label": _("Send to Subcontractor Stock Entry"),
            "fieldtype": "Data",
            "fieldname": "send_to_subcontractor_stock_entry",
            "width": 230,
        },
        {
            "label": _("Subcontracting Receipt"),
            "fieldtype": "Data",
            "fieldname": "subcontracting_receipt",
            "width": 230,
        },
        
        {
            "label": _("IS Subcontracted Purchase Order"),
            "fieldtype": "Data",
            "fieldname": "is_subcontracted_purchase_order",
            "width": 250,
        },
        {
            "label": _("Purchase Order"),
            "fieldtype": "Data",
            "fieldname": "purchase_order",
            "width": 230,
        },
        {
            "label": _("IS Subcontracted Purchase Receipt"),
            "fieldtype": "Data",
            "fieldname": "is_subcontracted_purchase_receipt",
            "width": 250,
        },
        {
            "label": _("Purchase Receipt"),
            "fieldtype": "Data",
            "fieldname": "purchase_receipt",
            "width": 230,
        },
        
        
        

    ]
