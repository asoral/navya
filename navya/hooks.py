# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from . import __version__ as app_version
from frappe.auth import LoginManager
#from navya.utils.login import SetLoginManager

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
#app_include_js = "/assets/js/navay.min.js"

# include js, css files in header of web template
# web_include_css = "/assets/navya/css/navya.css"
# web_include_js = "/assets/navya/js/navya.js"
#fixtures = [ 'Custom Field', 'Property Setter', 'Workflow', 'Workflow State', 'Workflow Action','Print Format']

app_include_js = [
	"navya.bundle.js",
]


# include js in page
page_js = {
        #"page" : "public/js/file.js"
        #"pos":"pos/pos_controller.js",
        #"point-of-sale":"pos/point_of_sale.js",


        }

# include js in doctype views
doctype_js = {
    "BOM" : "navya/custom_script/bom/bom.js",
	"Item" : "navya/custom_script/item/'item'.js",
	"Job Card" : "navya/custom_script/job_card/job_card.js",
	"Material Request" : "navya/custom_script/material_request/material_request.js",
	"Project" : "navya/custom_script/project/project.js",
	"Sales Order" : "navya/custom_script/sales_order/sales_order.js",
	"Task": "navya/custom_script/task/task.js",
    "Sales Invoice":"public/js/sales_invoice.js",
	#"Timesheet" : "navya/custom_script/timesheet/timesheet.js",
    "Production Plan" :"custom_scripts/custom_pattern.js",
        "Events":"custom_scripts/events_custom.js",
        #"Pattern" :"navya/custom_scripts/pattern.js",
}
doctype_list_js = {
          # "Item" :"public/js/image_view.js",
          "Image View":"navya/custom_scripts/image_list.js",
          "Task":"navya/listview/task_list.js"

        }
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
doctype_calendar_js = {

               "Work Order" :"api_folder/js/work_order_calendar.js",
               "Job Card" :"api_folder/js/job_card_calendar.js"

            }

# Home Pages
# ----------
jinja = {
    "methods":[
        "navya.api_folder.py.jinja.get_warehouse_contact",
        "navya.api_folder.py.jinja.get_source_warehouse",
        "navya.api_folder.py.jinja.get_target_warehouse",
        "navya.api_folder.py.jinja.get_transit_warehouse",
        "navya.api_folder.py.jinja.get_item_tag_record",
        "navya.api_folder.py.jinja.get_item_price_list_record",
    ],
}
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
	        "before_submit":["navya.api_folder.py.timesheet.only_make_template_ts","navya.api_folder.py.timesheet.today_day","navya.utils.timesheet.fetch_item_all_source","navya.api_folder.py.timesheet.check_source_type","navya.utils.api.set_source_timesheet"],
            "after_insert":["navya.utils.api.set_shift_type","navya.utils.api.set_shift_type"],
            "before_insert":["navya.api_folder.py.timesheet.validate_overtime","navya.utils.api.set_source_timesheet","navya.utils.custom.check_pro_task","navya.utils.timesheet.check_completed_task_project","navya.api_folder.py.task.delete_draft_ts","navya.api_folder.py.timesheet.only_make_template_ts","navya.api_folder.py.timesheet.check_source_type","navya.api_folder.py.timesheet.get_item_sorces"],
            #"validate":["navya.utils.api.set_shift_type"],
	},
        #"validate":["navya.utils.api.set_shift_type"],
        "Scheduled Timer":{

                "validate":["navya.utils.timesheet.make_timesheet_scheduled_timer"],

            },
	    "Sales Invoice": {
                "after_insert":["navya.api_folder.py.new_test_2.sample_items_not_delivery"],
        
	},
	"Project": {
		    "autoname":["navya.utils.api.so_project_name"],
            #"before_insert":"navya.utils.utils.make_template_item",
            "on_update":["navya.utils.api.fetch_images_so"],
            "validate":["navya.api_folder.py.project.add_attributes_temp","navya.api_folder.py.task.create_copy_task_template","navya.api_folder.py.project.copy_attribute_child","navya.api_folder.py.project.create_variant_add_silvit"],
            "after_insert":["navya.utils.custom.add_project_item","navya.utils.utils.make_template_item","navya.api_folder.py.project.changed_pro"],

	},
        "Drawing":{
                    #"validate":"navya.utils.utils.drawing_custom_attribute"
        },
        "Sales Order":{
            "after_insert":["navya.api_folder.py.sales.warehouse_set_delivery_type_so","navya.api_folder.py.item.finding_warehouse_si_before_insert_so","navya.utils.api.make_task_alteration"],
            "on_submit":["navya.api_folder.py.stock.history_sizes","navya.utils.custom.bom_approval_so"],
            "before_submit":["navya.api_folder.py.sales.advance_calculate"],
            "on_update_after_submit":["navya.api_folder.py.sales.price_not_changed","navya.utils.custom.bom_approval_so"],
            "before_save":["navya.api_folder.py.sales.update_customer_attribute","navya.api_folder.py.sales.price_not_changed"],
        },
        "Job Card":{

           
       # "on_update":["navya.utils.timesheet.make_timesheet_job_card"],
        #"on_update":["navya.api_folder.py.job_card.craete_timesheet_jc"],
         "after_insert":["navya.utils.api.sheet_wise_pt_in_jc",'navya.api_folder.py.job_card.set_sequence_color'],
          #"before_submit":["navya.utils.timesheet.completed_qty_jc"],
         "before_submit":["navya.api_folder.py.job_card.set_sequence_color","navya.api_folder.py.api.update_extra_time"],
        #"on_submit":["navya.api_folder.py.job_card.set_sequence_color"],
        "before_save":["navya.api_folder.py.api.convert_into_extra_hrs"],


            },
        "Employee":{
                "before_insert": "navya.utils.utils.set_emp_id"

            },
        "Work Order":{
                #"autoname":['navya.api_folder.py.work_order.auto_name_wo'],
                "before_save":["navya.api_folder.py.api.date_sub_work_order"],
                "before_insert":"navya.utils.utils.fetch_custom_attributes",
		"after_insert":["navya.api_folder.py.work_order.wrong_bom","navya.api_folder.py.api.date_sub_work_order"],
                #"before_submit":["navya.api_folder.py.work_order.fetch_warehouse_wo"],
            },

        "Developer Forum":{

                "on_update": "navya.utils.utils.time_update",
                #"developer_date": "navya.utils.utils.time_update",

            },
            "BOM":{
                "before_insert":["navya.utils.utils.bom_save_on_project","navya.utils.custom.bom_from_bom_approval"],
                "before_submit":["navya.utils.api.make_item_price","navya.api_folder.py.api.check_pattern_stage","navya.navya.custom_script.bom.bom.sheet_approved","navya.api_folder.py.bom.fabric_qty","navya.api_folder.py.bom.pattern_required_bom"],
                "on_update":["navya.api_folder.py.item.pattern_not_required","navya.api_folder.py.item.pattern_not_required","navya.utils.api.delete_price_bom"],
                "validate":["navya.api_folder.py.work_order.bom_submit","navya.api_folder.py.item.check_item_disabled"],
                "after_insert":['navya.api_folder.py.project.make_scrap_item_bom'],
		"before_save":["navya.utils.custom.bom_from_bom_approval","navya.api_folder.py.bom.pattern_required_stage"],

            },
            "Photos Shoot":{

                "autoname":"navya.utils.utils.auto_name_photo",
                "validate":"navya.utils.utils.imageupload_photo",
                "on_update":"navya.utils.utils.update_notes"

                },
                "Image View":{
                    "autoname": "navya.utils.utils.auto_name_image_view",

                },
            "Pattern":{
                    "before_insert":["navya.utils.api.sheet_no_validate","navya.api_folder.py.api.set_item_type","navya.api_folder.py.api.set_pattern_so"],
                    "on_update":["navya.utils.custom.sheet_no_approved"],
                    "before_cancel":["navya.api_folder.py.sales.link_bom_checked"],
                    #"validate":["navya.api_folder.py.pattern.sheet_not_duplicate"],
                    "before_submit":["navya.api_folder.py.pattern.pattern_not_Approved_sheets","navya.api_folder.py.pattern.add_size_from_ppt"],

                },
            "Item":{
                "after_insert":["navya.api_folder.py.item.make_price_doc","navya.api_folder.py.item.remove_duplicate","navya.utils.api.make_pattren_from_variant","navya.utils.api.project_fetch_item","navya.utils.custom.bom_copy"],
                "before_save":["navya.utils.api.fetch_project_ptt",'navya.api_folder.py.barcode.barcode_generator_set','navya.api_folder.py.item.custom_title_fields','navya.api_folder.py.item.make_price_doc_save'],
                 "on_update":["navya.api_folder.py.barcode.create_barcode_pylib_hook"],

                },
            "Purchase Order":{
                    "on_update":["navya.utils.api.update_po_amount"],
                    "before_submit":["navya.api_folder.py.job_card.set_record_po"],
                },
            "Task":{
                    "on_update":["navya.api_folder.py.test_1.set_employee_on_task"],
                    #"before_insert":["navya.utils.custom.check_pro_task"],

                },
            "Scheduled Planner":{
                   # "validate":["navya.utils.api.create_planner_work"],

                    },
            "Attendance":{
                    "before_insert":["navya.utils.custom.attendence_status_update_ts_from_att"],
                },
               "Customer":{
		            "before_insert":["navya.api_folder.py.customer.set_silvit_cus"],
		            "on_update":"navya.utils.custom.automate_customer_contact",
                },
               "Training Program":{
                       "after_insert":"navya.utils.custom.create_warehouse_events",

                    },

               "Silhouette":{
                    "before_insert":["navya.utils.custom.set_silvit_no"],
                    },

               "Salary Slip":{
                        "after_insert":["navya.api_folder.py.per_level.new_from_not_create"],
                        "on_update":["navya.api_folder.py.salary_slip.sunday_compensation","navya.api_folder.py.per_level.not_allow_to_edit"],
                        #"before_save":["navya.api_folder.py.salary_slip.sunday_compensation"],
                    },
               "Payroll Entry":{
                        #"validate":["navya.api_folder.py.enpe.remove_emp_108hours"],

                       },

		"Timesheet Missing":{
           # "before_insert":["navya.api_folder.py.timesheet.missing_time_time"],

		},
            "Events":{
                    "validate":["navya.api_folder.py.events.images_fetch_events"],
                    "before_save":["navya.api_folder.py.events.update_all_things_events","navya.api_folder.py.events.calculate_qty_se"],
                    "before_update_after_submit":["navya.api_folder.py.events.calculate_qty_se"],
                    "before_submit":["navya.api_folder.py.events.set_date_of_submit"],

                },
                "Payment Entry":{
                        "before_submit":["navya.api_folder.py.est.fetch_advance_in_esitmate"],
                    },
                "Image View":{
                   "after_delete":["navya.api_folder.py.events.delete_from_events"],

                    },
                "Item Price":{
                            "on_update":["navya.api_folder.py.item.make_price_for_child","navya.api_folder.py.item.price_update_variant"],
                            "after_insert":["navya.api_folder.py.item.day_subtract_price"],

                        },
                "Purchase Receipt":{
                        "after_insert":["navya.api_folder.py.job_card.fetch_jc_so"],

                        },

                "Purchase Invoice":{
                        "after_insert":["navya.api_folder.py.job_card.fetch_jc_so"],
                        },
                "Bin":{
                   # "after_insert":["navya.api_folder.py.item.stock_value_update"],
                },
                "Stock Ledger Entry":{
                    "on_submit":["navya.api_folder.py.item.set_barcode_and_serial"],
                },
                "Estimate Sheet":{
                    "before_save":["navya.api_folder.py.item.total_save_estimate"],
                },
                "Stock Entry":{
                       # "on_submit":["navya.api_folder.py.stock.wait_wsubmit"],
                       "after_insert":["navya.api_folder.py.project.set_subconract_po"],
                       "before_save":["navya.api_folder.py.stock.se_transer_check"],

                },
                "Delivery Note":{
                 # "after_insert":["navya.api_folder.py.new_test_2.check_paid_amount"],
                  "validate":["navya.api_folder.py.stock.set_delivery_type"],
		},
        "Item Tag":{
                #"validate":["navya.api_folder.py.barcode.create_barcode_tag"],
        }




}
# Scheduled Tasks
# ---------------

scheduler_events = {
# 	"all": [
# 		"navya.tasks.all"
# 	],
 	"daily": [
 		"navya.api_folder.py.stock.update_item_group",
 	],
# 	"hourly": [
# 		"navya.tasks.hourly"
# 	],
# 	"weekly": [
# 		"navya.tasks.weekly"
# 	]
# 	"monthly": [
# 		"navya.tasks.monthly"
# 	]

        "cron":{

		"30 19 * * *": [
		       "navya.utils.api.submit_timesheet_bulk",
                       "navya.api_folder.override.jc_custom.make_time_log_custom",
		],
		"30 22 * * *": [
                        "navya.utils.api.submit_timesheet_bulk"
                ],
                "5 0 * * *":[
                        "navya.utils.custom.send_email_pi"
                    ],
                "5 01 * * *":[
                        "navya.api_folder.py.api.submit_timesheet_doc"

                ],
                # "35 21 * * *":[
                #         "navya.api_folder.py.miss.automate_timesheet"

                #     ],



	}
}
#fixtures = ["Custom Field", "Property Setter", "Workflow", "Role"]
# Testing
# -------

# before_tests = "navya.install.before_tests"

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
 	"frappe.desk.form.utils.utils.remove_attach": "navya.utils.utils.remove_attach",
    "erpnext.projects.doctype.task.task.make_timesheet":"navya.utils.timesheet.make_timesheet",
    #"frappe.desk.reportview.get":"navya.utils.custom_filters.get",
    #"hrms.payroll.doctype.payroll_entry.payroll_entry.fill_employee_details":"navya.utils.custom_payrol_entry.fill_employee_details",
    "erpnext.controllers.item_variant.create_variant":"navya.api_folder.py.item_variants.create_variant_custom",
     #"erpnext.controllers.item_variant.create_variant":"navya.api_folder.py.item.create_variant",
    "erpnext.selling.doctype.sales_order.sales_order.make_work_orders":"navya.api_folder.py.api.make_work_orders",
    # "erpnext.payroll.doctype.payroll_entry.payroll_entry.fill_employee_details":"navya.api_folder.py.enpe.fill_employee_details",
    #"erpnext.manufacturing.doctype.production_plan.production_plan.get_open_sales_orders":"navya.api_folder.py.api.get_open_sales_orders",
    #"erpnext.stock.utils.scan_barcode":"navya.api_folder.py.barcode.scan_barcode",
    "erpnext.manufacturing.doctype.work_order.work_order.make_stock_entry": "navya.api_folder.py.work_order.make_stock_entry",
    "erpnext.stock.doctype.material_request.material_request.make_stock_entry":"navya.navya.custom_script.material_request.material_request.make_stock_entry",
    "erpnext.buying.doctype.purchase_order.purchase_order.make_subcontracting_order": "navya.api_folder.py.purchase_order.make_subcontracting_order",
    "erpnext.subcontracting.doctype.subcontracting_order.subcontracting_order.make_subcontracting_receipt" : "navya.api_folder.py.subcontracting_order.make_subcontracting_receipt",
    "erpnext.stock.doctype.material_request.material_request.make_purchase_order" : "navya.api_folder.py.material_request.make_purchase_order",
    "erpnext.controllers.subcontracting_controller.make_rm_stock_entry" : "navya.api_folder.py.subcontracting_controller.make_rm_stock_entry",
    # "erpnext.stock.doctype.material_request.material_request.make_purchase_order":"navya.api_folder.py.material_request.make_purchase_order",
    "erpnext.buying.doctype.purchase_order.purchase_order.make_purchase_receipt" : "navya.api_folder.py.purchase_order.make_purchase_receipt",
    "erpnext.manufacturing.doctype.work_order.work_order.create_pick_list": "navya.api_folder.py.work_order.create_pick_list",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
override_doctype_dashboards = {
       "Job Card":"navya.api_folder.py.job_card_dashboard.get_data",
}



override_doctype_class = {
        #"Salary Slip": "navya.utils.custom_salary_slip.CustomSalarySlip",
       # "Job Card":"navya.api_folder.override.jc_custom.CustomJobCard",
       # "Payroll Entry":"navya.utils.custom_payrol_entry.CustomPayrollEntry",
        #"Production Plan":"navya.api_folder.override.custom_production_plan.CustomProductionPlan",
        "Salary Slip":"navya.api_folder.override.custom_salary_slip.CustomSalarySlip",
       # "Asset Movement": "navyacustom.custom_asset_movement.CustomAssetMovement"
}


#LoginManager.set_user_info=SetLoginManager.set_user_info

website_context = {
    "favicon": "/files/Navya logo 400.jpg",
    #"splash_image": "/assets/erpnext/images/yourlogo",

}
