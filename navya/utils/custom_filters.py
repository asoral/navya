import frappe
import frappe, json
from six.moves import range
import frappe.permissions
from frappe.model.db_query import DatabaseQuery
from frappe.model import default_fields, optional_fields
from frappe import _
from six import string_types, StringIO
from frappe.core.doctype.access_log.access_log import make_access_log
from frappe.utils import cstr, format_duration
from frappe.model.base_document import get_controller
from frappe.desk.reportview import *


@frappe.whitelist(allow_guest=True)
@frappe.read_only()
def get():
	args = get_form_params()
	#custom code
	logged_user=frappe.get_roles(frappe.session.user)
	admin_roles=['Administrator','Managing Director','Amintegral item manager','Projects Manager','Project Assistant',"Custom Account"]
	admin_roles_sales=['Sales Partner']
	logged_user_dict,admin_roles_dict=set(logged_user),set(admin_roles)
	super_role=list(admin_roles_dict.intersection(logged_user_dict))
	if not super_role  and "Sales Partner" not in logged_user:
		if args['doctype']=="Task":
			employee=frappe.db.sql("""select  name from `tabEmployee` where user_id="{}"   """.format(frappe.session.user),as_dict=1)
			#print(employee)
			if len(employee)!=0:
				filters_default=["Task","employee","="]
				filters_default.append(employee[0]['name'])
				#print(filters_default)
				args['filters'].append(filters_default)
				check_duplicate=args['filters']
				filters_list=[]
				for i in check_duplicate:
					filters_list.append(i[1])
				#print(filters_list,999999)
				if filters_list.count('employee') >1:
					args['filters'].pop()
			#print(args['filters'],33333)
			frappe.logger().debug(f"filtersss {args['filters']}")

		elif args['doctype']=="Job Card":
			employee=frappe.db.sql("""select  name from `tabEmployee` where user_id="{}"   """.format(frappe.session.user),as_dict=1)
			#print(employee)
			if len(employee)!=0:
				filters_default=["Job Card","employeee","="]
				filters_default.append(employee[0]['name'])
				#print(filters_default)
				args['filters'].append(filters_default)
				check_duplicate=args['filters']
				filters_list=[]
				for i in check_duplicate:
					filters_list.append(i[1])
					#print(filters_list,999999)
				if filters_list.count('employeee') >1:
					args['filters'].pop()
				print(args['filters'],33333)


	#code for sales patner
	if  list(set(admin_roles_sales).intersection(logged_user)) and frappe.session.user!="Administrator":
		if args['doctype']=="Item":
			sales_patner_user=frappe.db.sql("""select  name,user from `tabSales Partner` where user="{}"   """.format(frappe.session.user),as_dict=1)
			if len(sales_patner_user)!=0:
				filters_default=["Item","sales_partner","="]
				filters_default.append(sales_patner_user[0]['name'])
				#print(filters_default)
				args['filters'].append(filters_default)
				check_duplicate=args['filters']
				filters_list=[]
				for i in check_duplicate:
					filters_list.append(i[1])
				#print(filters_list,999999)
				if filters_list.count('sales_partner') >1:
					args['filters'].pop()

		if args['doctype']=="Stock Entry":
			sales_patner_user=frappe.db.sql("""select  name,user from `tabSales Partner` where user="{}"   """.format(frappe.session.user),as_dict=1)
			if len(sales_patner_user)!=0:
				filters_default=["Item","sales_partner","="]
				filters_default.append(sales_patner_user[0]['name'])
                                #print(filters_default)
				args['filters'].append(filters_default)
				check_duplicate=args['filters']
				filters_list=[]
				for i in check_duplicate:
					filters_list.append(i[1])
                                #print(filters_list,999999)
				if filters_list.count('sales_partner') >1:
					args['filters'].pop()




	# If virtual doctype get data from controller het_list method
	if frappe.db.get_value("DocType", filters={"name": args.doctype}, fieldname="is_virtual"):
		controller = get_controller(args.doctype)
		data = compress(controller(args.doctype).get_list(args))
	else:
		data = compress(execute(**args), args=args)
	return data



