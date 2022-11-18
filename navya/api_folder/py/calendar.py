import frappe
from frappe.model.mapper import get_mapped_doc
import json
from frappe import _, throw
from frappe.utils import today



@frappe.whitelist()
def get_job_details(start, end, filters=None):
	events = []

	event_color = {
		"Completed": "#cdf5a6",
		"Material Transferred": "#ffdd9e",
		"Work In Progress": "#D3D3D3",
	}

	from frappe.desk.reportview import get_filters_cond

	conditions = get_filters_cond("Job Card", filters, [])

	job_cards = frappe.db.sql(
		""" SELECT `tabJob Card`.name,`tabJob Card`.customer_name,`tabJob Card`.item_name, `tabJob Card`.work_order,`tabJob Card`.color,
                        CONCAT_WS('\n',`tabJob Card`.customer_name,`tabJob Card`.item_name,`tabJob Card`.operation,`tabJob Card`.delivery_date) as subject,
			`tabJob Card`.status, ifnull(`tabJob Card`.remarks, ''),
			min(`tabJob Card Time Log`.from_time) as from_time,
			max(`tabJob Card Time Log`.to_time) as to_time
		FROM `tabJob Card` , `tabJob Card Time Log`
		WHERE
			`tabJob Card`.name = `tabJob Card Time Log`.parent {0}
			group by `tabJob Card`.name""".format(
			conditions
		),
		as_dict=1,
	)

	for d in job_cards:
		subject_data = []
		for field in ["name", "work_order", "remarks"]:
			if not d.get(field):
				continue

			subject_data.append(d.get(field))

		color = event_color.get(d.status)
		if d.color:
			job_card_data = {
				"from_time":today(),
				"to_time":today(),
				"name": d.name,
				"subject":d.subject,
			}
		else:
			job_card_data = {
				"from_time": d.from_time,
				"to_time": d.to_time,
				"name": d.name,
				"subject":d.subject,
		}
		if not d.color:
			job_card_data['color']=color if color else "#89bcde"

		if d.status not in ['Work In Progress','Completed'] and d.color:
			job_card_data['color']=d.color

		events.append(job_card_data)

	return events
