import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data = get_data(filters)
	return columns, data







def get_data(filters):
	data=[]
	record_filters = [
		["docstatus", "=", 1],
	]

	if "project" in filters:
		record_filters.append(["project", "=", filters.project])

	bom = frappe.get_all("BOM", filters=record_filters, fields=["name"])

	if bom:
		for b in bom:
			doc=frappe.get_doc("BOM",b.name)
			for l in doc.items:
				d={}
				if not l.bom_no:
					d['bom']=doc.name
					d['item']=doc.item
					d['b_item']=doc.item_name
					d['line_item']=l.item_code
					d['l_uom']=l.uom
					d['item_name_line']=l.item_name
					d['description']=l.description
					d['qty']=l.qty
					d['l_rate']=l.rate
					d['l_amount']=l.amount
					#d['l_weight']=l.rough_weight
					#if frappe.db.exists("Task",doc.task):
					#	task_doc=frappe.get_doc("Task",doc.task)
					#	d['task']=doc.task
					#	d['task_name']=task_doc.subject
					#if frappe.db.exists("Drawing",doc.drawing):
					#	d['drawing']=doc.drawing
					#	dr=frappe.get_doc("Drawing",doc.drawing)
					#	d['drname']=dr.drawing_name
					if d:
						data.append(d)

	return data








def get_columns():
	return [

		{
			"label": _("Line Item code"),
			"fieldtype": "Link",
			"fieldname": "line_item",
			"options": "Item",
			"width": 300,
		},
		{
			"label": _("Line Item Name"),
			"fieldtype": "data",
			"fieldname": "item_name_line",
			"width": 200,
		},

		{
			"label": _("line Description"),
			"fieldtype": "data",
			"fieldname": "description",
			"width": 200,
		},
		{
			"label": _("Line Item Qty"),
			"fieldtype": "data",
			"fieldname": "qty",
			"width": 200,
		},
		{
			"label": _("Line Item Amount"),
			"fieldtype": "data",
			"fieldname": "l_amount",
			"width": 200,
            "hidden":1,
		},
		{
			"label": _("Line Item Rate"),
			"fieldtype": "data",
			"fieldname": "l_rate",
			"width": 200,
            "hidden":1,
		},
		{
                        "label": _("Line Item UOM"),
                        "fieldtype": "data",
                        "fieldname": "l_uom",
                        "width": 200,
                },


		 {
                        "label": _("Line Item Weight"),
                        "fieldtype": "data",
                        "fieldname": "l_weight",
                        "width": 200,
			"hidden":1
                },

		{
			"label": _("BOM"),
			"fieldtype": "Link",
			"fieldname": "bom",
			"options": "BOM",
			"width": 300,
		},
		{
			"label": _("BOM Item"),
			"fieldtype": "Link",
			"fieldname": "item",
			"options": "Item",
			"width": 300,
            "hidden":1,
		},
		{
			"label": _("BOM Item Name"),
			"fieldtype": "data",
			"fieldname": "b_item",
			"width": 200,
            "hidden":1,
		},

		{
			"label": _("Deliverable"),
			"fieldtype": "Link",
			"fieldname": "task",
			"options": "Task",
			"width": 300,
			"hidden":1
		},

        {
            "label": _("Deliverable Name"),
            "fieldtype": "data",
            "fieldname": "task_name",
            "width": 200,
		"hidden":1
        },

		{
                        "label": _("Drawing"),
                        "fieldtype": "Link",
                        "fieldname": "drawing",
                        "options": "Drawing",
                        "width": 300,
			"hidden":1
                },
		{
                        "label": _("Drawing Name"),
                        "fieldtype": "data",
                        "fieldname": "drname",
                        "width": 200,
			"hidden":1,
               }
	]
