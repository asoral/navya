from __future__ import unicode_literals
import frappe
from frappe import _

def validate(doc, method=None):
	for td in doc.time_logs:
		if td.idx == 1:
			task = td.task
			project = td.project
		if td.idx>1:
			td.task = task
			td.project = project
		if td.from_time and td.to_time and not td.hrs:
			td.hrs = str(td.hours).replace('.',':')

