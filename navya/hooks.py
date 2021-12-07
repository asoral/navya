# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from . import __version__ as app_version

app_name = "navya"
app_title = "Navya"
app_publisher = "Indictrans"
app_description = "Navya Custom app"
app_icon = "octicon octicon-file-directory"
app_color = "grey"
app_email = "a@gmail.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/navya/css/navya.css"
# app_include_js = "/assets/navya/js/navya.js"

# include js, css files in header of web template
# web_include_css = "/assets/navya/css/navya.css"
# web_include_js = "/assets/navya/js/navya.js"
fixtures = [ 'Custom Field', 'Property Setter', 'Workflow', 'Workflow State', 'Workflow Action']



# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
    "BOM" : "navya/custom_script/bom/bom.js",
	"Item" : "navya/custom_script/item/item.js",
	"Job Card" : "navya/custom_script/job_card/job_card.js",
	"Material Request" : "navya/custom_script/material_request/material_request.js",
	"Project" : "navya/custom_script/project/project.js",
	"Sales Order" : "navya/custom_script/sales_order/sales_order.js",
	"Task": "navya/custom_script/task/task.js",
	"Timesheet" : "navya/custom_script/timesheet/timesheet.js",
        "Events":"custom_scripts/events_custom.js",
        #"Item" :"public/js/image_view.js",
}
doctype_list_js = {
          # "Item" :"public/js/image_view.js",

        }
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Website user home page (by function)
# get_website_user_home_page = "navya.utils.get_home_page"

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Installation
# ------------

# before_install = "navya.install.before_install"
# after_install = "navya.install.after_install"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "navya.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
#	}
    "Timesheet": {
		"validate": "navya.navya.custom_script.timesheet.timesheet.validate"
	},
	"Sales Invoice": {
		"autoname": "navya.utils.utils.auto_name_si"
	},
	"Project": {
		#"autoname": "navya.utils.utils.auto_name_project"
                "before_insert":"navya.utils.utils.make_template_item",
	},
        "Drawing":{
                    #"validate":"navya.utils.utils.drawing_custom_attribute"
        },
        "Sales Order":{
                #"validate": "navya.utils.utils.update_measurements"
        },
        "Job Card":{

            "before_insert":["navya.utils.utils.update_employee_jobcard","navya.utils.utils.fetch_job_card"]

            },
        "Employee":{
                "before_insert": "navya.utils.utils.set_emp_id"
    
            },
        "Work Order":{
                "before_insert": "navya.utils.utils.fetch_custom_attributes"

            },

        "Developer Forum":{

                "on_update": "navya.utils.utils.time_update",
                #"developer_date": "navya.utils.utils.time_update",

            },
            "BOM":{
                "before_insert": "navya.utils.utils.bom_save_on_project",

            },
            "Photo Shoot":{

                "autoname":"navya.utils.utils.auto_name_photo",
                "validate":"navya.utils.utils.imageupload_photo",
                "on_update":"navya.utils.utils.update_notes"

                },
                "Image View":{
                    #    "before_insert": "navya.utils.utils.auto_name_image_view",

                },



}
# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"navya.tasks.all"
# 	],
# 	"daily": [
# 		"navya.tasks.daily"
# 	],
# 	"hourly": [
# 		"navya.tasks.hourly"
# 	],
# 	"weekly": [
# 		"navya.tasks.weekly"
# 	]
# 	"monthly": [
# 		"navya.tasks.monthly"
# 	]
# }
#fixtures = ["Custom Field", "Property Setter", "Workflow", "Role"]
# Testing
# -------

# before_tests = "navya.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "navya.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "navya.task.get_dashboard_data"
# }

