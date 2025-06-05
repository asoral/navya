from datetime import date
import json
import frappe
from frappe import _

from collections import defaultdict

@frappe.whitelist()
def fetch_po_items(production_plan_name):
	po_item = []
	production_plan = frappe.get_doc("Production Plan", production_plan_name)
	po_items = [{"item_code": item.item_code} for item in production_plan.po_items]
	for po in po_items:
		pattern = frappe.get_all("Pattern",{"asset_name":po.get("name")})
		if pattern:
			pass
		else:
			po_item.append(po)
	return po_item

# @frappe.whitelist()
# def create_asset_movement(data):
# 	data = frappe.parse_json(data)

# 	items = data.get("items")
# 	for item in items:
# 		asset = frappe.new_doc("Asset")
# 		item_code = item.get("item_code")
# 		target_location = item.get("target_location", "")

# 		asset.item_code = "Pattern Asset"
# 		asset.asset_name = item_code
# 		asset.location = "New Rack"
# 		asset.custom_target_location = target_location
# 		asset.custodian = "HR-WRK-00022"
# 		asset.is_existing_asset = 1
# 		asset.available_for_use_date = date.today()
# 		asset.gross_purchase_amount = 1000
# 		if not target_location:
# 			asset.insert(ignore_permissions = True)
# 			asset.save(ignore_permissions=True)
# 		else:
# 			# asset.insert(ignore_permissions = True)
# 			# asset.save(ignore_permissions=True)
# 			asset.submit()
# 		frappe.db.set_value("Asset", asset.name, "location", "New Rack")
# 		frappe.msgprint(f"Asset '{asset.name}' created successfully.")



@frappe.whitelist()
def create_asset_movement(data):
	data = frappe.parse_json(data)
	items = data.get("items", [])

	for item in items:
		item_code = item.get("item_code")
		target_location = item.get("target_location", "")

		# Define new asset
		asset = frappe.new_doc("Asset")
		asset.item_code = "Pattern Asset"
		asset.asset_name = item_code
		asset.location = "New Rack"
		asset.custom_target_location = target_location
		asset.custodian = "HR-WRK-00022"
		asset.is_existing_asset = 1
		asset.available_for_use_date = date.today()
		asset.gross_purchase_amount = 1000

		as_1 = asset.asset_name[:9]
		print("Item code:", asset.asset_name)
		print("Extracted Code Prefix:", as_1)

		existing_asset = frappe.get_list(
			"Asset",
			filters={"asset_name": ["like", f"{as_1}%"]},
			fields=["asset_name"],
			limit_page_length=1
		)

		if existing_asset:
			frappe.msgprint(_(f"Asset with prefix '{as_1}' already exists."))
			continue

		asset.insert(ignore_permissions=True)
		
		if target_location:
			asset.submit() 
		else:
			asset.save(ignore_permissions=True)
		frappe.db.set_value("Asset", asset.name, "location", "New Rack")
		frappe.msgprint(_(f"Asset '{asset.name}' created successfully."))






# @frappe.whitelist()
# def consolidate_material_requests_from_list(selected_plans):
# 	selected_plans = json.loads(selected_plans)
	
# 	if not selected_plans:
# 		frappe.throw(frappe._("Please select Production Plans to consolidate."))
	
# 	material_transfer_items = {}
# 	purchase_items = {}
	
# 	for plan in selected_plans:
# 		material_transfer = frappe.db.sql("""
# 			SELECT
# 				mri.item_code, mri.warehouse, SUM(mri.qty) as qty
# 			FROM
# 				`tabMaterial Request` mr
# 			JOIN
# 				`tabMaterial Request Item` mri ON mr.name = mri.parent
# 			WHERE
# 				mri.production_plan = %(plan)s AND mr.material_request_type = 'Material Transfer'
# 			GROUP BY
# 				mri.item_code, mri.warehouse
# 		""", {"plan": plan}, as_dict=True)
		
# 		for item in material_transfer:
# 			key = (item['item_code'], item['warehouse'])
# 			if key not in material_transfer_items:
# 				material_transfer_items[key] = {
# 					"item_code": item['item_code'],
# 					"warehouse": item['warehouse'],
# 					"qty": 0
# 				}
# 			material_transfer_items[key]["qty"] += item["qty"]

# 		purchase = frappe.db.sql("""
# 			SELECT
# 				mri.item_code, mri.warehouse, SUM(mri.qty) as qty
# 			FROM
# 				`tabMaterial Request` mr
# 			JOIN
# 				`tabMaterial Request Item` mri ON mr.name = mri.parent
# 			WHERE
# 				mri.production_plan = %(plan)s AND mr.material_request_type = 'Purchase'
# 			GROUP BY
# 				mri.item_code, mri.warehouse
# 		""", {"plan": plan}, as_dict=True)
		
# 		for item in purchase:
# 			key = (item['item_code'], item['warehouse'])
# 			if key not in purchase_items:
# 				purchase_items[key] = {
# 					"item_code": item['item_code'],
# 					"warehouse": item['warehouse'],
# 					"qty": 0
# 				}
# 			purchase_items[key]["qty"] += item["qty"]
	
# 	material_transfer_request = create_material_request("Material Transfer", material_transfer_items.values(),selected_plans)
	
# 	purchase_request = create_material_request("Purchase", purchase_items.values(),selected_plans)
	
# 	return {
# 		"material_transfer_request": material_transfer_request.name if material_transfer_request else None,
# 		"purchase_request": purchase_request.name if purchase_request else None
# 	}


def create_material_request(request_type, items,selected_plans):
	if not items:
		return None

	material_request = frappe.new_doc("Material Request")
	material_request.material_request_type = request_type
	material_request.custom_is_consolidate = 1

	if request_type == "Material Transfer":
		material_request.naming_series = "MAT-CONS-MT-.YYYY.-"
	elif request_type == "Purchase":
		material_request.naming_series = "MAT-CONS-PUR-.YYYY.-"

	for item in items:
		material_request.append("items", {
			"item_code": item["item_code"],
			"warehouse": item["warehouse"],
			"qty": item["qty"]
		})

	material_request.save()
	frappe.db.commit()

	for plan in selected_plans:
		print("plan names---------------------------",plan)
		pro_plan = frappe.get_doc("Production Plan", plan)
		pro_plan.append("custom_consolidated_material_request",{
			"material_request":material_request.name
		})
		
		pro_plan.save(ignore_permissions=True)
	return material_request







def get_grouped_items(item_data):
	consolidated_items = defaultdict(lambda: {"quantity": 0, "item_name": "", "item_code": "", "item_group": ""})

	for item in item_data:
		item_code = item.item_code
		item_name = item.item_name
		quantity = item.quantity

		item_group = frappe.db.get_value("Item", item_code, "item_group")

		if item_code in consolidated_items:
			consolidated_items[item_code]["quantity"] += quantity
		else:
			consolidated_items[item_code] = {
				"item_code": item_code,
				"item_name": item_name,
				"item_group": item_group,
				"quantity": quantity
			}

	consolidated_list = [
		{
			"item_group": item["item_group"],
			"item_code": item["item_code"],
			"item_name": item["item_name"],
			"quantity": round(item["quantity"], 2)
		}
		for item in consolidated_items.values()
	]

	sorted_result = sorted(consolidated_list, key=lambda x: x["item_group"])


	return sorted_result




@frappe.whitelist()
def create_material_transfer_request(production_plan_name):
	production_plan = frappe.get_doc("Production Plan", production_plan_name)

	sorted_items=get_grouped_items(production_plan.mr_items)

	for subassembly in production_plan.sub_assembly_items:
		material_request = frappe.new_doc("Material Request")
		material_request.material_request_type = "Material Transfer"
		material_request.custom_production_plan_number = production_plan_name
	
		bom = frappe.get_doc("BOM", subassembly.bom_no)

		for item in bom.items:
			for si in sorted_items:
				if si.get("item_code") == item.item_code:

					material_request.append("items", {
						"item_code": item.item_code,
						"qty": si.get("quantity"),
						"schedule_date":date.today(),
						"production_plan":production_plan_name
					})

		if material_request.items:
			try:
				material_request.name = f"MAT-MR-{frappe.generate_hash(length=8)}"
				material_request.insert(ignore_permissions=True)
				frappe.msgprint(f"Material Transfer Request {material_request.name} created successfully.")
			except frappe.exceptions.DuplicateEntryError:
				material_request.name = f"MAT-MR-{frappe.generate_hash(length=8)}"
				material_request.insert(ignore_permissions=True)
				frappe.msgprint(f"Material Transfer Request created with a new name: {material_request.name}.")
		else:
			frappe.msgprint("No items to add to Material Request.")
			




@frappe.whitelist()
def bulk_delete_with_linked_docs(production_plans):
	if isinstance(production_plans, str):
		production_plans = frappe.parse_json(production_plans)

	for production_plan in production_plans:
		mr_linked_docs = frappe.get_all("Material Request", filters={"name": ["in", [item["parent"] for item in frappe.get_all("Material Request Item", filters={"production_plan": production_plan}, fields=["parent"])]]})
		wo_link_doc = frappe.get_all("Work Order", filters={"production_plan": production_plan})
		po_linked_doc = frappe.get_all("Purchase Order", filters={"name": ["in", [item["parent"] for item in frappe.get_all("Purchase Order Item", filters={"production_plan": production_plan}, fields=["parent"])]]})
		sr_link_doc = frappe.get_all("Subcontracting Receipt", filters={"name": ["in", [item["parent"] for item in frappe.get_all("Subcontracting Receipt Item", filters={"custom_production_plan": production_plan}, fields=["parent"])]]})
		so_link_doc = frappe.get_all("Subcontracting Order", filters={"name": ["in", [item["parent"] for item in frappe.get_all("Subcontracting Order Item", filters={"custom_production_plan": production_plan}, fields=["parent"])]]})
		pr_link_doc = frappe.get_all("Purchase Receipt", filters={"name": ["in", [item["parent"] for item in frappe.get_all("Purchase Receipt Item", filters={"custom_production_plan": production_plan}, fields=["parent"])]]})
		se_link_doc = frappe.get_all("Stock Entry", filters={"custom_linked_production_plan": production_plan})
		am_link_doc = frappe.get_all("Asset Movement", filters={"custom_production_plan": production_plan})

		if se_link_doc:
			for se in se_link_doc:
				se_doc = frappe.get_doc("Stock Entry", se.name)
				if se_doc.docstatus == 1: 
					se_doc.cancel()
				frappe.delete_doc("Stock Entry", se.name, force=True)


		if mr_linked_docs:
			for mr in mr_linked_docs:
				mr_doc = frappe.get_doc("Material Request", mr.name)
				if mr_doc.docstatus == 1: 
					mr_doc.cancel()
				frappe.delete_doc("Material Request", mr.name, force=True)

		

		if po_linked_doc:
			for po in po_linked_doc:
				po_doc = frappe.get_doc("Purchase Order", po.name)

				subo_linked_docs = frappe.get_all("Subcontracting Order", filters={"purchase_order": po.name})
				
				if subo_linked_docs:
					for subo in subo_linked_docs:
						subo_doc = frappe.get_doc("Subcontracting Order", subo.name)
						# ste_doc = frappe.get_doc("Stock Entry", subo_doc)
						
						# if ste_doc:
						# 	ste_doc.cancel()
						# frappe.delete_doc("Stock Entry",ste_doc.name)
						if subo_doc.docstatus == 1: 
							subo_doc.cancel()
						frappe.delete_doc("Subcontracting Order", subo_doc.name, force=True)
				if po_doc.docstatus == 1:
					po_doc.cancel()
				frappe.delete_doc("Purchase Order", po.name, force=True)

		
		if wo_link_doc:
			for wo in wo_link_doc:
				wo_doc = frappe.get_doc("Work Order", wo.name)
				
				jc_linked_docs = frappe.get_all("Job Card", filters={"work_order": wo.name})
				
				for jc in jc_linked_docs:
					jc_doc = frappe.get_doc("Job Card", jc.name)
					
					timesh_linked_docs = frappe.get_all("Timesheet", filters={"job_card": jc.name})
					for ts in timesh_linked_docs:
						ts_doc = frappe.get_doc("Timesheet", ts.name)
						
						if ts_doc.docstatus == 1: 
							ts_doc.cancel()
						frappe.delete_doc("Timesheet", ts.name, force=True)

					if jc_doc.docstatus == 1:  # Submitted
						jc_doc.cancel()

					try:
						jc_doc = frappe.get_doc("Job Card", jc.name)
						frappe.delete_doc("Job Card", jc.name, force=True)
					except frappe.exceptions.DocumentModifiedError:
						frappe.msgprint(f"Document {jc.name} has been modified. Please refresh the document.")
						continue  

				try:
					wo_doc = frappe.get_doc("Work Order", wo.name)
					if wo_doc.docstatus == 1: 
						wo_doc.cancel()
					frappe.delete_doc("Work Order", wo.name, force=True)
				except frappe.exceptions.DocumentModifiedError:
					frappe.msgprint(f"Document {wo.name} has been modified. Please refresh the document.")
					continue 
		
		if sr_link_doc:
			for sr in sr_link_doc:
				sr_doc = frappe.get_doc("Subcntracting Receipt", sr.name)
				if sr_doc.docstatus == 1: 
					sr_doc.cancel()
				frappe.delete_doc("Subcntracting Receipt", sr.name, force=True)

		

		if pr_link_doc:
			for pr in pr_link_doc:
				pr_doc = frappe.get_doc("Purchase Receipt", pr.name)
				if pr_doc.docstatus == 1:  
					pr_doc.cancel()
				frappe.delete_doc("Purchase Receipt", pr.name, force=True)

		

		if am_link_doc:
			for am in am_link_doc:
				am_doc = frappe.get_doc("Asset Movement", am.name)
				if am_doc.docstatus == 1:  # Submitted
					am_doc.cancel()
				frappe.delete_doc("Asset Movement", am.name, force=True)
		

		pp_doc = frappe.get_doc("Production Plan", production_plan)
		if pp_doc.docstatus ==1:
			pp_doc.cancel()

		frappe.delete_doc("Production Plan", production_plan, force=True)

	frappe.msgprint(f"{len(production_plans)} Production Plans and linked documents deleted successfully.")


@frappe.whitelist()
def create_purchase_estimate(selected_plans):
	selected_plans = json.loads(selected_plans)
	print("selected plans------------------------",selected_plans)
	for plan in selected_plans:
		pur_est = frappe.get_doc("Production Plan",{"name":plan})
		
		mat_req = frappe.db.sql(f"""
			SELECT 
				mri.item_code, 
				mri.qty, 
				mri.schedule_date
			FROM `tabMaterial Request` mr
			JOIN `tabMaterial Request Item` mri ON mri.parent = mr.name
			WHERE mri.production_plan = '{plan}'
			AND mr.material_request_type = 'Purchase'
		""", as_dict=True)


		new_doc = frappe.new_doc("Purchase Estimate")
		new_doc.append("production_plan",{
			"production_plan":plan
		})
		for item in mat_req:
			new_doc.append("estimate_sheet_item_price",{
				"item_code": item["item_code"],
				"qty": item["qty"],
				"required_date": item["schedule_date"]
			})
		new_doc.save(ignore_permissions = True)
		pur_est.db_set("custom_is_purchase_estimate" , 1 )
		pur_est.save()

