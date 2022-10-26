# -*- coding: utf-8 -*-
# Copyright (c) 2021, Uttam Energy and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
from frappe import _
import frappe
from frappe.utils import flt
from frappe.model.document import Document

class Transmittal(Document):
	def validate(self):
		# customer name should not be different than what is selected in project
		if self.issued_to_source == "Customer":
			project_customer = frappe.get_value("Project", self.project,"customer")
			if project_customer:
				if self.issued_to != project_customer:
					frappe.throw(_("Customer has to be {0}, since same is selected in the Project".format(project_customer)))

		"""
			Generate download links for all the drawings in the list
		"""
		for drawing in self.drawings:
			download_link = ""
			if drawing.drawing_file:
				print("/////////drawing.drawing_file", drawing.drawing_file)
				file = frappe.get_all("File", filters={"file_url": drawing.drawing_file},fields=["name"])
				print("/////////file", file)
				for f in file:
					if f.get("name"):
						doc = frappe.get_doc("File",f.name)
						download_link = "https://"+frappe.local.site+drawing.drawing_file+"?key="+doc.get_signature()
						print("//////download_link", download_link)
						drawing.download_link = download_link
			else:		
				frappe.throw(_("File attachment missing for drawing {0}".format(drawing.drawing_id)))
	
	def validate_no_of_copies_against_so(self):
		so_drawings = {} 
		for d in self.get('drawings'):
			if d.drawings:
				so_drawings[d.transmittal][d.drawing_id] += flt(d.no_of_copies)

	def on_submit(self):
		# check for drawing restrictions
		error = []
		for d in self.drawings:
			doc = frappe.get_doc("Drawing", d.drawing_id)
			if doc.restrict_external_transmittal and self.is_external == "External":
				error.append(d.drawing_id)
		
		for e in error:
			frappe.msgprint(_("Drawing {0}, is restricted for external transmittal".format(e)))
		
		if error:
			frappe.throw(_("Please make the changes and try again"))



@frappe.whitelist()	
def send_email(doc_name):
	doc = frappe.get_doc('Transmittal', doc_name)
	content = "Please click below link:<br><b>"
	for d in doc.drawings:
		if d.download_link:
			content += doc.drawing+"</b>-"+d.download_link
	frappe.sendmail(recipients=[doc.email_id],
		content= content,
		subject=_('Drawing Confirmation'))