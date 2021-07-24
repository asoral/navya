# Copyright (c) 2021, Indictrans and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.naming import make_autoname

class Silhoutte(Document):
	pass
	# def autoname(doc, method=None):
	#     doc.name = make_autoname("SL-."+doc.silhoutte_name+".-.####" )
