import frappe
from frappe import _

@frappe.whitelist()
def get_material_request_items(request_names):
    if not isinstance(request_names, list):
        request_names = frappe.parse_json(request_names)

    items = frappe.get_all(
        'Material Request Item',
        fields=['item_code', 'description', 'uom', 'warehouse', 'qty'],
        filters=[['parent', 'in', request_names]]
    )
    return items