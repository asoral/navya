# Copyright (c) 2021, Indictrans and contributors
# For license information, please see license.txt

import frappe
from frappe.utils.nestedset import NestedSet
from frappe.model.naming import make_autoname

class Pattern(NestedSet):
	def autoname(self):
		if self.parent_pattern:
			self.name = self.parent_pattern+"-S"+str(self.sheet_no)
		else:
			self.name = make_autoname(self.silhoutte+".-."+self.pattern_name+".-.####" )

	def validate(self):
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