# Copyright (c) 2021, Indictrans and contributors
# For license information, please see license.txt

from datetime import date
import json
import frappe
from frappe.model.document import Document
from frappe.model.naming import make_autoname
import random

class Pattern(Document):
	def autoname(self):
		if self.parent_pattern:
			num=random.randint(0,100)
			#self.name = "S"+str(self.sheet_no)+'-'+self.parent_pattern+'-'+str(num)

	def validate(self):
		self.get_pattern_child()
		if self.parent_pattern:
			parent_is_grp = frappe.get_value("Pattern", self.parent_pattern, "is_group")
			if parent_is_grp != 1:
				frappe.db.set_value("Pattern", self.parent_pattern, "is_group", 1)
		for d in self.patterns:
			if d.is_approved == 1:
				self.pattern_image = d.pattern_attachment 
				self.file = self.pattern_image
			else:
				d.is_approved = 0

	def on_cancel(self):
		self.flags.ignore_links = True

	def on_submit(self):
		if self.sheet_no == 2:
			if self.item_group == "Sample" or self.item_group == "Prototype":
				asset = frappe.new_doc("Asset")
				asset.item_code = "Pattern Asset"
				asset.asset_name = self.item_code + "-PTRN"
				asset.location = "Faeem Master Table Drawer"
				asset.custom_target_location = "Pattern Room"
				asset.custodian = self.custodian
				asset.is_existing_asset = 1
				asset.custom_no_of_component = self.custom_no_of_component
				asset.custom_project = self.project
				asset.image = self.pattern_image
				asset.available_for_use_date = date.today()
				asset.gross_purchase_amount = 1000
				asset.asset_category = "Pattern"
				asset.asset_quantity = self.qty
				asset.custom_pattern = self.name
				asset.custom_silhouette_name = self.svitname
				asset.custom_silhouette_code = self.custom_silhouette_code
				
				exist_doc = frappe.db.exists("Asset",{"asset_name":asset.asset_name,"docstatus": ["!=", 2]})
				if exist_doc:
					frappe.throw("Asset Already Created for this Pattern.")
				else:
					asset.save(ignore_permissions=True)
					asset.submit()
					frappe.msgprint("Asset created Successfully. ",asset.name)
					frappe.db.set_value("Asset",asset.name,"location","Faeem Master Table Drawer")

		if self.sheet_no == 4:
			if self.item_group == "Sample" or self.item_group == "Prototype":
				asset = frappe.new_doc("Asset")
				asset.item_code = "TRCE-AST"
				asset.asset_name = self.item_code + "-TRC"
				asset.location = "Sainik Farm"
				asset.custom_target_location = "Pattern Room"
				asset.custodian = self.custodian
				asset.is_existing_asset = 1
				asset.custom_project = self.project
				asset.image = self.pattern_image
				asset.available_for_use_date = date.today()
				asset.gross_purchase_amount = 1000
				asset.asset_category = "Trace"
				asset.asset_quantity = self.qty
				asset.custom_pattern = self.name
				asset.custom_silhouette_name = self.svitname
				asset.custom_silhouette_code = self.custom_silhouette_code
				
				exist_doc = frappe.db.exists("Asset",{"asset_name":asset.asset_name,"docstatus": ["!=", 2]})
				if exist_doc:
					frappe.throw("Asset Already Created for this Pattern.")
				else:
					asset.save(ignore_permissions=True)
					asset.submit()
					frappe.msgprint("Asset created Successfully. ",asset.name)
					frappe.db.set_value("Asset",asset.name,"location","Sainik Farm")

	@frappe.whitelist()
	def get_pattern_child(self):
		if self.custom_old_pattern:
			pat_doc = frappe.get_doc("Pattern",self.custom_old_pattern)
			for pattern in pat_doc.patterns:
				self.append("patterns",{
					"size":pattern.size,
					"pattern_attachment":pattern.pattern_attachment,
					"created_on":pattern.created_on
				})


@frappe.whitelist()
def create_asset(name):
	name = json.loads(name)
	for pattern_name in name:
		pattern_doc = frappe.get_doc("Pattern",pattern_name)
		if pattern_doc.sheet_no == 2:
			if pattern_doc.item_group == "Sample" or pattern_doc.item_group == "Prototype":
				asset = frappe.new_doc("Asset")
				asset.item_code = "Pattern Asset"
				asset.asset_name = pattern_doc.item_code + "-PTRN"
				asset.location = "Faeem Master Table Drawer"
				asset.custom_target_location = "Pattern Room"
				asset.custodian = pattern_doc.custodian
				asset.is_existing_asset = 1
				asset.custom_no_of_component = pattern_doc.custom_no_of_component
				asset.image = pattern_doc.pattern_image
				asset.available_for_use_date = date.today()
				asset.gross_purchase_amount = 1000
				asset.asset_category = "Pattern"
				asset.asset_quantity = pattern_doc.qty
				asset.custom_project = pattern_doc.project
				asset.custom_pattern = pattern_doc.name
				asset.custom_silhouette_name = pattern_doc.svitname
				asset.custom_silhouette_code = pattern_doc.custom_silhouette_code
				
				exist_doc = frappe.db.exists("Asset",{"asset_name":asset.asset_name,"docstatus": ["!=", 2]})
				if exist_doc:
					frappe.throw("Asset Already Created for this Pattern.")
				else:
					asset.save(ignore_permissions=True)
					asset.submit()
					frappe.msgprint("Asset created Successfully. ",asset.name)
					frappe.db.set_value("Asset",asset.name,"location","Faeem Master Table Drawer")

		if pattern_doc.sheet_no == 4:
			if pattern_doc.item_group == "Sample" or pattern_doc.item_group == "Prototype":
				asset = frappe.new_doc("Asset")
				asset.item_code = "TRCE-AST"
				asset.asset_name = pattern_doc.item_code + "-TRC"
				asset.location = "Sainik Farm"
				asset.custom_target_location = "Pattern Room"
				asset.custodian = pattern_doc.custodian
				asset.is_existing_asset = 1
				asset.image = pattern_doc.pattern_image
				asset.available_for_use_date = date.today()
				asset.gross_purchase_amount = 1000
				asset.asset_category = "Trace"
				asset.asset_quantity = pattern_doc.qty
				asset.custom_project = pattern_doc.project
				asset.custom_pattern = pattern_doc.name
				asset.custom_silhouette_name = pattern_doc.svitname
				asset.custom_silhouette_code = pattern_doc.custom_silhouette_code
				
				exist_doc = frappe.db.exists("Asset",{"asset_name":asset.asset_name,"docstatus": ["!=", 2]})
				if exist_doc:
					frappe.throw("Asset Already Created for this Pattern.")
				else:
					asset.save(ignore_permissions=True)
					asset.submit()
					frappe.msgprint("Asset created Successfully. ",asset.name)
					frappe.db.set_value("Asset",asset.name,"location","Sainik Farm")

@frappe.whitelist()
def create_asset_from_pattern(name):
	pattern_doc = frappe.get_doc("Pattern",name)
	if pattern_doc.sheet_no == 2:
		if pattern_doc.item_group == "Sample" or pattern_doc.item_group == "Prototype":
			asset = frappe.new_doc("Asset")
			asset.item_code = "Pattern Asset"
			asset.asset_name = pattern_doc.item_code + "-PTRN"			
			asset.db_set("location" , "Sainik Farm")
			asset.custom_target_location = "Pattern Room"
			asset.custodian = pattern_doc.custodian
			asset.is_existing_asset = 1
			asset.custom_no_of_component = pattern_doc.custom_no_of_component
			asset.image = pattern_doc.pattern_image
			asset.available_for_use_date = date.today()
			asset.gross_purchase_amount = 1000
			asset.asset_category = "Pattern"
			asset.asset_quantity = pattern_doc.qty
			asset.custom_project = pattern_doc.project
			asset.custom_pattern = pattern_doc.name
			asset.custom_silhouette_name = pattern_doc.svitname
			asset.custom_silhouette_code = pattern_doc.custom_silhouette_code
			exist_doc = frappe.db.exists("Asset",{"asset_name":asset.asset_name,"docstatus": ["!=", 2]})
			if exist_doc:
				frappe.throw("Pattern Already Created.")
			else:
				asset.save(ignore_permissions=True)
				asset.submit()
				frappe.msgprint("Asset created Successfully. ",asset.name)
				frappe.db.set_value("Asset",asset.name,"location","Sainik Farm")

	if pattern_doc.sheet_no == 4:
		if pattern_doc.item_group == "Sample" or pattern_doc.item_group == "Prototype":
			asset = frappe.new_doc("Asset")
			asset.item_code = "TRCE-AST"
			asset.asset_name = pattern_doc.item_code + "-KHAKA"
			asset.location = "Sainik Farm"
			asset.custom_target_location = "Pattern Room"
			asset.custodian = pattern_doc.custodian
			asset.is_existing_asset = 1
			asset.image = pattern_doc.pattern_image
			asset.available_for_use_date = date.today()
			asset.gross_purchase_amount = 1000
			asset.asset_category = "Trace"
			asset.asset_quantity = pattern_doc.qty
			asset.custom_project = pattern_doc.project
			asset.custom_pattern = pattern_doc.name
			asset.custom_silhouette_name = pattern_doc.svitname
			asset.custom_silhouette_code = pattern_doc.custom_silhouette_code
			
			exist_doc = frappe.db.exists("Asset",{"asset_name":asset.asset_name,"docstatus": ["!=", 2]})
			if exist_doc:
				frappe.throw("Asset Already Created for this Pattern.")
			else:
				asset.save(ignore_permissions=True)
				asset.submit()
				frappe.msgprint("Asset created Successfully. ",asset.name)