# Copyright (c) 2021, Indictrans and contributors
# For license information, please see license.txt

import frappe
from frappe.utils.nestedset import NestedSet

class PrintandEmbroidery(NestedSet):
	def autoname(self):
		if self.parent_print_and_embroidery:
			self.name = self.parent_print_and_embroidery+"-S"+str(self.sheet_no)

	def validate(self):
		if self.parent_print_and_embroidery:
			parent_is_grp = frappe.get_value("Print and Embroidery", self.parent_print_and_embroidery, "is_group")
			if parent_is_grp != 1:
				frappe.db.set_value("Print and Embroidery", self.parent_print_and_embroidery, "is_group", 1)
		for d in self.prints_and_embroideries:
			if d.is_approved == 1:
				self.print_embroidery_image = d.print_embroidery_attachment 
				self.file = self.print_embroidery_image
			else:
				d.is_approved = 0

	def on_cancel(self):
		self.flags.ignore_links = True
