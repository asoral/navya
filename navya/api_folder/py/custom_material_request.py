import frappe


@frappe.whitelist()
def consolidate_material_request(material_request_type, items):

    items = frappe.parse_json(items)
    validated_items = []

    for item in items:
        # Check if the item is enabled
        is_item_enabled = frappe.db.get_value('Item', item['item_code'], 'disabled')
        if is_item_enabled:
            frappe.throw(f"Item {item['item_code']} is disabled and cannot be added.")
        validated_items.append(item)

    # Create a new Material Request with only validated items
    if not validated_items:
        frappe.throw("No valid items found to consolidate.")

    material_request = frappe.get_doc({
        "doctype": "Material Request",
        "material_request_type": material_request_type,
        "items": validated_items
    })
    material_request.insert()
    frappe.db.commit()

    return material_request.name