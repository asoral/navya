# Copyright (c) 2025, Indictrans and contributors
# For license information, please see license.txt

from erpnext.stock.doctype.pick_list.pick_list import stock_entry_exists, update_stock_entry_based_on_material_request, update_stock_entry_based_on_work_order, update_stock_entry_items_with_no_reference, validate_item_locations
import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.utils import flt
import json

class WorkOrderGetItems(Document):
	@frappe.whitelist()
	def get_work_order(self):
		work_order = frappe.get_all("Work Order",filters={"production_plan":self.production_plan,"status":"Not Started"},fields=["name"])
		for wo_data in work_order:
			self.append("work_order",{
				"work_order":wo_data.get("name")
			})


	@frappe.whitelist()
	def collect_required_items(self, doc_name):
		collected_items = {}

		for row in self.work_order:
			wo = frappe.get_doc("Work Order", row.work_order)
			wip_warehouse = wo.wip_warehouse

			for item in wo.required_items:
				key = item.item_code
				if key in collected_items:
					collected_items[key]["required_qty"] += item.required_qty
				else:
					collected_items[key] = {
						"item_code": item.item_code,
						"production_item_name": item.item_name,
						"source_warehouse": item.source_warehouse,
						"wip_warehouse": wip_warehouse,
						"required_qty": item.required_qty,
						"stock_uom": item.stock_uom,
						"rate": item.rate
					}

		self.set("required_items", [])

		for item in collected_items.values():
			self.append("required_items", item)

		self.save()

		return True


	@frappe.whitelist()
	def custom_create_pick_list(self,source_name, target_doc=None, for_qty=None):
		for wo in self.work_order:
			source_name = wo.work_order
			# for_qty = for_qty or json.loads(target_doc).get("for_qty")
			for_qty = frappe.db.get_value("Work Order", source_name, "qty")
			max_finished_goods_qty = frappe.db.get_value("Work Order", source_name, "qty")

			def update_item_quantity(source, target, source_parent):
				pending_to_issue = flt(source.required_qty) - flt(source.transferred_qty)
				desire_to_transfer = flt(source.required_qty) / max_finished_goods_qty * flt(for_qty)

				qty = 0
				if desire_to_transfer <= pending_to_issue:
					qty = desire_to_transfer
				elif pending_to_issue > 0:
					qty = pending_to_issue

				if qty:
					target.qty = qty
					target.stock_qty = qty
					target.uom = frappe.get_value("Item", source.item_code, "stock_uom")
					target.stock_uom = target.uom
					target.conversion_factor = 1
				else:
					target.delete()

			doc = get_mapped_doc(
				"Work Order",
				source_name,
				{
					"Work Order": {"doctype": "Pick List", "validation": {"docstatus": ["=", 1]}},
					"Work Order Item": {
						"doctype": "Pick List Item",
						"postprocess": update_item_quantity,
						"condition": lambda doc: abs(doc.transferred_qty) < abs(doc.required_qty),
					},
				},
				target_doc,
			)

			doc.for_qty = for_qty

			doc.set_item_locations()
			doc.save(ignore_permissions = True)
			doc.submit()

			self.append("custom_pick_list",{
				"pick_list":doc.name
			})
			self.save()

		# return doc.name
	
	@frappe.whitelist()
	def make_stock_entry_for_MTFM(self,qty=None, target_warehouse=None):
		purpose = "Material Transfer for Manufacture"
		for wo in self.work_order:
			work_order_id = wo.work_order
			work_order = frappe.get_doc("Work Order", work_order_id)
			if not frappe.db.get_value("Warehouse", work_order.wip_warehouse, "is_group"):
				wip_warehouse = work_order.wip_warehouse
			else:
				wip_warehouse = None

			stock_entry = frappe.new_doc("Stock Entry")
			stock_entry.purpose = purpose
			stock_entry.work_order = work_order_id
			stock_entry.company = work_order.company
			stock_entry.from_bom = 1
			stock_entry.bom_no = work_order.bom_no
			stock_entry.use_multi_level_bom = work_order.use_multi_level_bom
			# accept 0 qty as well
			stock_entry.fg_completed_qty = (
				qty if qty is not None else (flt(work_order.qty) - flt(work_order.produced_qty))
			)

			if work_order.bom_no:
				stock_entry.inspection_required = frappe.db.get_value("BOM", work_order.bom_no, "inspection_required")

			if purpose == "Material Transfer for Manufacture":
				stock_entry.to_warehouse = wip_warehouse
				stock_entry.project = work_order.project
			else:
				stock_entry.from_warehouse = wip_warehouse
				stock_entry.to_warehouse = work_order.fg_warehouse
				stock_entry.project = work_order.project

			if purpose == "Disassemble":
				stock_entry.from_warehouse = work_order.fg_warehouse
				stock_entry.to_warehouse = target_warehouse or work_order.source_warehouse

			stock_entry.set_stock_entry_type()
			stock_entry.get_items()

			if purpose != "Disassemble":
				stock_entry.set_serial_no_batch_for_finished_good()

			stock_entry.save(ignore_permissions = True)
			stock_entry.submit()

			self.append("mtfm_stock_entry",{
				"stock_entry":stock_entry.name
			})

			self.save()


	@frappe.whitelist()
	def create_stock_entry(self):
		for pl in self.custom_pick_list:
			pick_list = pl.pick_list
			pick_list = frappe.get_doc("Pick List", pick_list)
			validate_item_locations(pick_list)

			if stock_entry_exists(pick_list.get("name")):
				return frappe.msgprint(_("Stock Entry has been already created against this Pick List"))

			stock_entry = frappe.new_doc("Stock Entry")
			stock_entry.pick_list = pick_list.get("name")
			stock_entry.purpose = pick_list.get("purpose")
			stock_entry.set_stock_entry_type()

			if pick_list.get("work_order"):
				stock_entry = update_stock_entry_based_on_work_order(pick_list, stock_entry)
			elif pick_list.get("material_request"):
				stock_entry = update_stock_entry_based_on_material_request(pick_list, stock_entry)
			else:
				stock_entry = update_stock_entry_items_with_no_reference(pick_list, stock_entry)

			stock_entry.set_missing_values()

			stock_entry.save(ignore_permissions = True)
			stock_entry.submit()

			self.append("mt_stock_entry",{
				"stock_entry":stock_entry.name
			})

			self.save()


	@frappe.whitelist()
	def make_stock_entry_for_MF(self,qty=None, target_warehouse=None):
		purpose = "Manufacture"
		for wo in self.work_order:
			work_order_id = wo.work_order
			work_order = frappe.get_doc("Work Order", work_order_id)
			if not frappe.db.get_value("Warehouse", work_order.wip_warehouse, "is_group"):
				wip_warehouse = work_order.wip_warehouse
			else:
				wip_warehouse = None

			stock_entry = frappe.new_doc("Stock Entry")
			stock_entry.purpose = purpose
			stock_entry.work_order = work_order_id
			stock_entry.company = work_order.company
			stock_entry.from_bom = 1
			stock_entry.bom_no = work_order.bom_no
			stock_entry.use_multi_level_bom = work_order.use_multi_level_bom
			# accept 0 qty as well
			stock_entry.fg_completed_qty = (
				qty if qty is not None else (flt(work_order.qty) - flt(work_order.produced_qty))
			)

			if work_order.bom_no:
				stock_entry.inspection_required = frappe.db.get_value("BOM", work_order.bom_no, "inspection_required")

			if purpose == "Material Transfer for Manufacture":
				stock_entry.to_warehouse = wip_warehouse
				stock_entry.project = work_order.project
			else:
				stock_entry.from_warehouse = wip_warehouse
				stock_entry.to_warehouse = work_order.fg_warehouse
				stock_entry.project = work_order.project

			if purpose == "Disassemble":
				stock_entry.from_warehouse = work_order.fg_warehouse
				stock_entry.to_warehouse = target_warehouse or work_order.source_warehouse

			stock_entry.set_stock_entry_type()
			stock_entry.get_items()

			if purpose != "Disassemble":
				stock_entry.set_serial_no_batch_for_finished_good()

			stock_entry.save(ignore_permissions = True)
			stock_entry.submit()

			self.append("mf_stock_entry",{
				"stock_entry":stock_entry.name
			})

			self.save()




















	# @frappe.whitelist(allow_guest=True)
	# def make_stock_entry(self):
	# 	wo_list = []
	# 	for wo in self.work_order:
	# 		wo_list.append(wo.get("work_order"))

	# 	try:
	# 		if not self.work_order:
	# 			frappe.throw("No work orders provided.")
			

	# 		stock_entry = frappe.new_doc("Stock Entry")
	# 		for wo in self.work_order:
	# 			stock_entry.append("custom_work_order_link",{
	# 				"work_order":wo.get("work_order")
	# 			})
	# 		stock_entry.stock_entry_type = "Material Transfer for Manufacture"
	# 		stock_entry.custom_permitted = True
			

	# 		item_dict = {} 
	# 		work_order_ref = None 

	# 		for work_ord in self.work_order:
	# 			wo_doc = frappe.get_doc("Work Order", work_ord.work_order)

	# 			if wo_doc.status == "Not Started":
	# 				wo_doc.update_status(status="In Progress")

	# 			if not work_order_ref:
	# 				work_order_ref = wo_doc.name
	# 				stock_entry.naming_series = "MAT-MTFM-.YYYY.-.####"
	# 				# stock_entry.work_order = wo_doc.name
	# 				stock_entry.to_warehouse = wo_doc.wip_warehouse
	# 				stock_entry.db_set("from_bom", 1)
	# 				stock_entry.db_set("bom_no", wo_doc.bom_no)
	# 				stock_entry.custom_consolidated_transfer = 1
	# 				stock_entry.use_multi_level_bom = wo_doc.use_multi_level_bom
	# 				stock_entry.fg_completed_qty = flt(wo_doc.qty) - flt(wo_doc.produced_qty)

	# 			for item in wo_doc.required_items:
	# 				item_code = item.item_code
	# 				qty = item.required_qty
	# 				from_warehouse = item.source_warehouse

	# 				warehouse = frappe.db.get_value("Warehouse", from_warehouse)
	# 				if not warehouse:
	# 					frappe.throw(f"Warehouse {from_warehouse} does not exist for item {item_code}")

	# 				if item_code in item_dict:
	# 					item_dict[item_code]["qty"] += qty 
	# 				else:
	# 					item_dict[item_code] = {
	# 						"item_code": item_code,
	# 						"qty": qty,
	# 						"from_warehouse": from_warehouse
	# 					}

	# 		for item in item_dict.values():
	# 			stock_entry_item = stock_entry.append("items", {})
	# 			stock_entry_item.item_code = item["item_code"]
	# 			stock_entry_item.qty = item["qty"]
	# 			stock_entry_item.s_warehouse = item["from_warehouse"]

	# 		stock_entry.save()
			
			
	# 		return stock_entry.name

	# 	except Exception as e:
	# 		frappe.log_error(f"Error in make_stock_entry: {str(e)}", "make_stock_entry")
	# 		frappe.throw(f"Error processing work orders: {str(e)}")

