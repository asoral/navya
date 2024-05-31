import frappe
import re

@frappe.whitelist(allow_guest=True)
def link_so_pttern(doc,method):
	for i in doc.items:
		frappe.db.sql("""update `tabPattern` set customer_order_number="{}" where item_code="{}" and workflow_state!="Cancelled"  """.format(doc.name,i.item_code))
		frappe.db.commit()



@frappe.whitelist(allow_guest=True)
def link_bom_checked(doc,method):
	return
	bom_list=[]
	bom=frappe.db.sql("""select name from `tabBOM` where default_pattern="{}" and docstatus < 2  """.format(doc.name),as_dict=1)
	if len(bom)!=0:
		for i in  bom:
			bom_list.append(i['name'])

	if len(bom_list)!=0:
		b=",".join(bom_list)
		msg='pattern is linked with BOM :- <a href="https://erp.navyacustom.com/app/bom/{}" target="blank">Click here</a> '.format(b)
		frappe.throw(msg)




@frappe.whitelist(allow_guest=True)
def sheet_no_approved_before(doc,method):
	sheet_not_approved=[]
	old_item=[]
	variant=[]
	if doc.item_code:
		vof=frappe.db.sql(""" select variant_of  from `tabItem` where item_code="{}"   """.format(doc.item_code),as_dict=1)
		if len(vof)!=0:
			variant.append(vof[0]['variant_of'])
	if len(variant)!=0:
		old_item.append(variant[0])
		items=frappe.db.sql(""" select item_code  from `tabItem` where variant_of="{}"   """.format(variant[0]),as_dict=1)
		if len(items)!=0:
			for  i  in items:old_item.append(i['item_code'])

	if len(old_item)!=0:
		for i in  old_item:
			if i!=doc.item_code:
				sheet_flag=frappe.db.sql(""" select name  from `tabPattern` where name!="{}"  and  item_code="{}" and workflow_state not in ('Cancelled','Approved')  """.format(doc.name,i),as_dict=1)
				if len(sheet_flag)!=0:
					frappe.logger("my").debug(f"99999999-------- {sheet_flag}")
					sheet_not_approved.append(sheet_flag[0]['name'])

	if len(sheet_not_approved)!=0:
		ptt=",".join(sheet_not_approved)
		msg="Pattern is not approved for Item :- {}".format(ptt)
		frappe.throw(msg)




@frappe.whitelist(allow_guest=True)
def set_so_link_item(doc,method):
	if not doc.get("__islocal"):
		if doc.items:
			for item in  doc.items:
				item_doc=frappe.get_doc("Item",item.item_code)
				item_doc.db_set("sales_order",doc.name, update_modified=False)





@frappe.whitelist(allow_guest=True)
def advance_calculate(doc,method):
	amount = doc.grand_total
	percent = 40
	result = amount * (percent / 100)
	doc.set("advance_required",result)


@frappe.whitelist(allow_guest=True)
def price_not_changed(doc,method):
	user=frappe.session.user
	#old_docs=doc.get_doc_before_save()
	items_list=[]
	if not user in ['amita@navya.biz','Administrator']:
		if doc.items:
			for i in doc.items:
				ip=frappe.db.sql("""select name from `tabItem Price` where item_code='{}' and workflow_state='Approved'  """.format(i.item_code),as_dict=1)
				if len(ip)==0:
					items_list.append(i.item_code)
					
	if items_list:
		split_msg=",".join(items_list)
		msg="Sorry Item Price are not matched for Item {}".format(split_msg)
		#frappe.throw(msg)


@frappe.whitelist(allow_guest=True)
def update_customer_attribute(doc,method):
	exits_changes=[]
	TAG_RE = re.compile(r'<[^>]+>')
	if doc.customer and doc.docstatus!=2:
		customer_doc=frappe.get_doc("Customer",doc.customer)
		for i in doc.items:
			exists_so=frappe.db.sql("""select name,item ,sales_order from `tabCustomer History` where item='{}' and sales_order='{}'  """.format(i.item_code,i.parent),as_dict=1)
			if len(exists_so)==0:
				row = customer_doc.append("customer_history", {})
				row.item=i.item_code
				row.sales_order=i.parent
				if i.custom_attributes:
					d=TAG_RE.sub(' ',i.custom_attributes)
					row.custom_attributes=d
					exits_changes.append('aa')

			else:
				if i.custom_attributes:
					d=TAG_RE.sub(' ',i.custom_attributes)
					exits_changes.append('aa')
					for j in customer_doc.customer_history:
						if exists_so[0]['name']==j.name and j.sales_order==exists_so[0]['sales_order']:
							j.db_set("custom_attributes",d, update_modified=False)
						

		if exits_changes:
			customer_doc.save(ignore_permissions=True)
		




@frappe.whitelist(allow_guest=True)
def dn_warehouse_validate(doc,method):
	so=[]
	if doc.items and doc.skip_validate==0:
		for i in doc.items:
			if i.against_sales_order:
				sodoc=frappe.get_doc("Sales Order",i.against_sales_order)
				if sodoc.delivery_type=="Courier":
					if i.warehouse not in ["Courier Station - NAVYA"]:
						frappe.throw("Warehouse should be Courier Station - NAVYA")
						
						
				if sodoc.delivery_type=="Will come for trial":
					if sodoc.delivery_location in ['Sainik Farm','From Sainik Farm']:
						if i.warehouse not in ["Navya Finish Product RACK-4 - NAVYA"]:
							frappe.throw("Warehouse should be Navya Finish Product RACK-4 - NAVYA")
							
					if sodoc.delivery_location in ['Santushti','From Santushti']:
						if i.warehouse not in ["Srack4 - NAVYA","Srack 4 Shelf - NAVYA"]:
							frappe.throw("Warehouse should be  Srack4 - NAVYA")
				


@frappe.whitelist()
def warehouse_set_delivery_type_so(doc,method):
	for i in doc.items:
		if doc.delivery_type=="Courier":
			i.db_set("warehouse","Courier Station - NAVYA", update_modified=False)
			
			
		if doc.delivery_type=="Will come for trial":
			if doc.delivery_location in ['Sainik Farm','From Sainik Farm']:
				i.db_set("warehouse","Navya Finish Product RACK-4 - NAVYA", update_modified=False)
				
			if doc.delivery_location in ['Santushti','From Santushti']:
				i.db_set("warehouse","Srack4 - NAVYA", update_modified=False)
			
							

@frappe.whitelist(allow_guest=True)
def work_order_warehouse_set(doc,method):
	if doc.sales_order:
		sodoc=frappe.get_doc("Sales Order",doc.sales_order)
		if sodoc.delivery_type=="Courier":
			doc.set("fg_warehouse","Courier Station - NAVYA")
			doc.set("scrap_warehouse","Courier Station - NAVYA")
			
		if sodoc.delivery_type=="Will come for trial":
			if sodoc.delivery_location in ['Sainik Farm','From Sainik Farm']:
				doc.set("fg_warehouse","Navya Finish Product RACK-4 - NAVYA")
				doc.set("scrap_warehouse","Navya Finish Product RACK-4 - NAVYA")
				
			if sodoc.delivery_location in ['Santushti','From Santushti']:
				doc.set("fg_warehouse","Navya Store Office - NAVYA")
				doc.set("scrap_warehouse","Navya Store Office - NAVYA")
				
				
