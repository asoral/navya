# -*- coding: utf-8 -*-
# Copyright (c) 2021, Uttam Energy and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _
from frappe.utils import cint
from frappe.model.mapper import get_mapped_doc
from frappe.model.document import Document

class Drawing(Document):
	def autoname(self):
		if self.parent_drawing:
			self.name = self.parent_drawing+"-S"+str(self.sheet_no)

	def validate(self):
		if self.parent_drawing:
			parent_is_grp = frappe.get_value("Drawing", self.parent_drawing, "is_group")
			if parent_is_grp != 1:
				frappe.db.set_value("Drawing", self.parent_drawing, "is_group", 1)

	def on_submit(self):
		if not self.file:
			frappe.throw(_("PDF Attachment is mandatory"))

	def on_cancel(self):
		self.flags.ignore_links = True

