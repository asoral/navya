# Copyright (c) 2021, Indictrans and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Sample(Document):
	def autoname(self):
		if self.parent_sample:
			self.name = self.parent_sample+"-S"+str(self.sheet_no)

	def validate(self):
		if self.parent_sample:
			parent_is_grp = frappe.get_value("Sample", self.parent_sample, "is_group")
			if parent_is_grp != 1:
				frappe.db.set_value("Sample", self.parent_sample, "is_group", 1)
		for d in self.samples:
			if d.is_approved == 1:
				self.sample_image = d.sample_attachment 
				self.file = self.sample_image
			else:
				d.is_approved = 0

	def on_cancel(self):
		self.flags.ignore_links = True