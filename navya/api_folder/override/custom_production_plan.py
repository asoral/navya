import copy
import json
import frappe
from frappe import _, msgprint
from frappe.model.document import Document
from pypika.terms import ExistsCriterion
from erpnext.manufacturing.doctype.work_order.work_order import get_item_details
from erpnext.manufacturing.doctype.production_plan.production_plan import ProductionPlan

from frappe.utils import (
	add_days,
	ceil,
	cint,
	comma_and,
	flt,
	get_link_to_form,
	getdate,
	now_datetime,
	nowdate,
)
from frappe.utils.csvutils import build_csv_response
from pypika.terms import ExistsCriterion

from erpnext.manufacturing.doctype.bom.bom import get_children as get_bom_children
from erpnext.manufacturing.doctype.bom.bom import validate_bom_no
from erpnext.manufacturing.doctype.work_order.work_order import get_item_details
from erpnext.manufacturing.doctype.production_plan.production_plan import get_sales_orders
from erpnext.setup.doctype.item_group.item_group import get_item_group_defaults
from erpnext.stock.get_item_details import get_conversion_factor
from erpnext.utilities.transaction_base import validate_uom_is_integer



class CustomProductionPlan(ProductionPlan):
	
	@frappe.whitelist()
	def get_open_sales_orders(self):
		"""Pull sales orders  which are pending to deliver based on criteria selected"""
		open_so = get_sales_orders(self)
		new_so_list=[]
		for i in open_so:
			no_bom=[]
			get_items=frappe.db.sql("""select item_code from `tabSales Order Item` where parent='{}' """.format(i.get('name')),as_dict=1)
			if get_items:
				print()
				for j in get_items:
					bom=frappe.db.sql("""select name from `tabBOM` where is_active=1 and is_default=1 and docstatus=1 and item='{}' """.format(j.get('item_code')),as_dict=1)
					if len(bom)!=0:
						no_bom.append('00')
					else:
						print(i.get('name'),'99999999999999999iii')
						print(i,'iiiiiiwwwwwwwwwwww')
						
			sodoc=frappe.get_doc("Sales Order",i.get('name'))
			print(sodoc.order_type,'order type')
			if no_bom and sodoc.order_type!="Maintenance":
				new_so_list.append(i)



		if open_so:
			self.add_so_in_table(new_so_list)
			
		else:
			frappe.msgprint(_("Sales orders are not available for production"))


	def add_items(self, items):
		refs = {}
		for data in items:
			print(data.item_code,'22222222')
			if not data.pending_qty:
				continue
			
			
			get_boms=frappe.db.sql("""select name from `tabBOM` where item='{}' and docstatus=1 and is_active=1  and is_default=1  """.format(data.item_code),as_dict=1)
			if len(get_boms)!=0:
				item_details = get_item_details(data.item_code)
				if self.combine_items:
					if item_details.bom_no in refs:
						refs[item_details.bom_no]["so_details"].append(
							{"sales_order": data.parent, "sales_order_item": data.name, "qty": data.pending_qty}
						)
						refs[item_details.bom_no]["qty"] += data.pending_qty
						continue

					else:
						refs[item_details.bom_no] = {
							"qty": data.pending_qty,
							"po_item_ref": data.name,
							"so_details": [],
						}
						refs[item_details.bom_no]["so_details"].append(
							{"sales_order": data.parent, "sales_order_item": data.name, "qty": data.pending_qty}
						)

				pi = self.append(
					"po_items",
					{
						"warehouse": data.warehouse,
						"item_code": data.item_code,
						"description": data.description or item_details.description,
						"stock_uom": item_details and item_details.stock_uom or "",
						"bom_no": item_details and item_details.bom_no or "",
						"planned_qty": data.pending_qty,
						"pending_qty": data.pending_qty,
						"planned_start_date": now_datetime(),
						"product_bundle_item": data.parent_item,
					},
				)
				pi._set_defaults()

				if self.get_items_from == "Sales Order":
					pi.sales_order = data.parent
					pi.sales_order_item = data.name
					pi.description = data.description

				elif self.get_items_from == "Material Request":
					pi.material_request = data.parent
					pi.material_request_item = data.name
					pi.description = data.description

			if refs:
				for po_item in self.po_items:
					po_item.planned_qty = refs[po_item.bom_no]["qty"]
					po_item.pending_qty = refs[po_item.bom_no]["qty"]
					po_item.sales_order = ""
				self.add_pp_ref(refs)

