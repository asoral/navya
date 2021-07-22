# Copyright (c) 2021, Indictrans and contributors
# For license information, please see license.txt

import frappe
from frappe.utils.nestedset import NestedSet

class Swatches(NestedSet):
	def autoname(self):
		if self.parent_swatches:
			self.name = self.parent_swatches+"-S"+str(self.sheet_no)

	def validate(self):
		if self.parent_swatches:
			parent_is_grp = frappe.get_value("Swatches", self.parent_swatches, "is_group")
			if parent_is_grp != 1:
				frappe.db.set_value("Swatches", self.parent_swatches, "is_group", 1)
		for d in self.swatches:
			if d.is_approved == 1:
				self.swatches_image = d.swatches_attachment 
				self.file = self.swatches_image
			else:
				d.is_approved = 0

	def on_cancel(self):
		self.flags.ignore_links = True


@frappe.whitelist()
def get_variants(variant_of):
	print("////////variant_of", variant_of)
	fields = ['item_name', 'image', 'creation']
	variants_list = frappe.db.sql("""SELECT item_code,item_name, image, creation from `tabItem` 
		where variant_of='{0}';""".format(variant_of), as_dict=1)
	print("////////// variants_list", variants_list)
	return variants_list



