import frappe
from frappe.model.mapper import get_mapped_doc
import json
from frappe import _, throw
from erpnext.controllers.item_variant import  create_multiple_variants
from erpnext.accounts.utils import get_balance_on
from frappe import utils
from  erpnext.selling.doctype.sales_order.sales_order import  make_work_orders
from frappe.utils import getdate, add_days, add_years, cstr,add_to_date
import re


@frappe.whitelist()
def make_events(names=None):
	names=json.loads(names)
	sample_item=[]
	ready_stock=[]
	for i in names:
		get_opp=frappe.get_doc("Opportunity",i)
		for i in get_opp.items:
			if i.item_group=="Sample":
				m_dict={}
				m_dict['item_code']=i.item_code
				m_dict['item_name']=i.item_name
				m_dict['qty']=i.qty
				m_dict['uom']=i.uom
				m_dict['rate']=i.price
				sample_item.append(m_dict)
			elif i.item_group=="Ready Stock":
				m_dict={}
				m_dict['item_code']=i.item_code
				m_dict['qty']=i.qty      
				m_dict['uom']=i.uom
				m_dict['rate']=i.price
				m_dict['item_name']=i.item_name

				ready_stock.append(m_dict)
	return sample_item,ready_stock

@frappe.whitelist()
def timesheet_overlap_from_js(from_time=None):
	if from_time!=None:
		ts=frappe.db.sql("""select  parent from `tabTimesheet Detail` where "{}" between from_time and to_time """.format(from_time),as_dict=1)
		if len(ts)!=0:
			#msg="From Time Overlap with timesheet- {}".format(ts[0]['parent'])
			#frappe.throw(msg)
			return 1,ts[0]['parent']
		else:
			jslg=frappe.db.sql("""select parent from `tabJob Card Time Log` where "{}" between from_time and to_time """.format(from_time),as_dict=1)
			if len(jslg)!=0:
				#msg="From Time Overlap with job_card- {}".format(jslg[0]['parent'])
				#frappe.throw(msg)
				return 2,jslg[0]['parent']




@frappe.whitelist()
def timesheet_overlap_from(doc,method):
	from frappe import utils
	today_date=utils.today()
	if len(doc.employee)==0:
		frappe.throw("Please Select Any employee")

	if doc.get("__islocal") or len(doc.time_logs)==1:
		return
	if len(doc.time_logs)!=0 and len(doc.employee)!=0:
		emp=doc.employee[0].employee
		for_time=doc.time_logs[len(doc.time_logs)-1].from_time
		ts=frappe.db.sql("""select  parent from `tabTimesheet Detail` where job_card!="{}" and "{}" between from_time and to_time and parent in (select name from `tabTimesheet` where employee="{}" and start_date="{}" ) """.format(doc.name,for_time,emp,today_date),as_dict=1)
		if len(ts)!=0:
			ts_name=frappe.get_doc("Timesheet",ts[0]['parent'])
			if ts_name.employee==emp:
				#msg="From Time वरलैप  है Timesheet के साथ - {}".format(ts[0]['parent'])
				frappe.throw("Timesheet Overlap : {}".format(ts[0]['parent']))
		else:
			jslg=frappe.db.sql("""select parent from `tabJob Card Time Log`  where parent!="{}" and "{}" between from_time and to_time  and employee IS NOT NULL and employee="{}"   """.format(doc.name,for_time,emp),as_dict=1)
			if len(jslg)!=0:
				#msg="From Time  ओवरलैप  है Job Card के साथ  - {}".format(jslg[0]['parent'])
				frappe.throw("Job Card Time Overlap : {}".format(jslg[0]['parent']))
@frappe.whitelist()
def set_item_type(doc,method):
	if doc.item_code:
		item=frappe.db.sql("""select name from `tabItem` where variant_of IS NOT NULL and name="{}"  """.format(doc.item_code),as_dict=1)
		if len(item)!=0:
			doc.set("item_type","Variant")
		else:
			doc.set("item_type","Template")











@frappe.whitelist()
def enqueue_multiple_variant_creation(args,project=None):
	if project:
		get_doc=frappe.get_doc("Project",project)
		items=[]
		for i in get_doc.project_item:
			items.append(i.item_code)

		if len(items)!=0:
			for item in items:
				if isinstance(args, string_types):
					variants = json.loads(args)
				total_variants = 1
				for key in variants:
					total_variants *= len(variants[key])
				if total_variants >= 600:
					frappe.throw(_("Please do not create more than 500 items at a time"))
					return
				if total_variants < 10:
					return create_multiple_variants(item, args)
				else:
					frappe.enqueue("erpnext.controllers.item_variant.create_multiple_variants",
						item=item, args=args, now=frappe.flags.in_test);
					return 'queued'


@frappe.whitelist()
def get_all_items_project(name):
	if name:
		return frappe.db.sql("""select name,variant_of,stock_uom from `tabItem` where project="{}"  """.format(name),as_dict=1)





@frappe.whitelist(allow_guest=True)
def filters_events_sales_order(doctype, txt, searchfield, page_len, start, filters):
	items=[]
	if filters.get('event_name'):
		tb_one=frappe.db.sql(""" select item_code from `tabEvents Product` where parent="{}"  """.format(filters.get('event_name')))
		for tb in  tb_one:items.append(tb)
		tb_two=frappe.db.sql(""" select item_code from `tabEvent Child 2` where parent="{}"  """.format(filters.get('event_name')))
		for tb in  tb_two:items.append(tb)
	item=tuple(items)
	return item


@frappe.whitelist()
def make_work_orders(items, sales_order, company, project=None):
	'''Make Work Orders against the given Sales Order for the given `items`'''
	items = json.loads(items).get('items')
	out = []
	item_list=[]
	#calculate advance
	so=frappe.get_doc("Sales Order",sales_order)
	get_so_party=so.customer
	skip_wo_validate=[]
	get_party_Balance=get_balance_on(party_type="Customer",party=get_so_party)
	if get_party_Balance<0 and so.per_billed <38:
		bparty=abs(get_party_Balance)
		grand_total_party=[0]
		so_list=frappe.db.sql(""" select name  from `tabSales Order` where docstatus=1  and customer='{}' and per_billed<40  """.format(get_so_party),as_dict=1)
		if len(so_list)!=0:
			for so1 in so_list:
				getso=frappe.get_doc("Sales Order",so1['name'])
				gt_so=int(getso.grand_total)*40
				per_so=int(gt_so/100)
				grand_total_party.append(per_so)
				
		if bparty >=sum(grand_total_party):
			skip_wo_validate.append("23")


	
	advance=int(so.advance_paid)
	gt=int(so.grand_total)*40
	gt_percent=int(gt/100)
	if not skip_wo_validate:
		if advance<gt_percent and so.per_billed <40:
			frappe.throw("Advance is less then 40%")

	doc_dict={'doctype':"Custom Logs"}
	doc_dict['user']=frappe.session.user
	doc_dict['codes']=json.dumps(items)
	clogs=frappe.get_doc(doc_dict)
	clogs.insert()
	for i in items:
		if i['item_code'] not in item_list:
			if not i.get("bom"):
				frappe.throw(_("Please select BOM against item {0}").format(i.get("item_code")))
			if not i.get("pending_qty"):
				frappe.throw(_("Please select Qty against item {0}").format(i.get("item_code")))

			work_order = frappe.get_doc(dict(
				doctype='Work Order',
				production_item=i['item_code'],
				bom_no=i.get('bom'),
				qty=i['pending_qty'],
				company=company,
				sales_order=sales_order,
				sales_order_item=i['sales_order_item'],
				project=project,
				fg_warehouse=i['warehouse'],
				description=i['description']
			)).insert()
			work_order.set_work_order_operations()
			work_order.save()
			out.append(work_order)
			item_list.append(i['item_code'])

	return [p.name for p in out]






@frappe.whitelist()
def date_sub_work_order(doc,method):
	if doc.material_request and not doc.sales_order:
		mr=frappe.get_doc("Material Request",doc.material_request)
		for i in mr.items:
			if i.sales_order and i.item_code==doc.production_item:
				so=frappe.get_doc("Sales Order",i.sales_order)
				for s in so.items:
					if s.item_code==doc.production_item:
						ndate = add_to_date(str(s.delivery_date), days=-3, as_string=True)
						doc.set("expected_delivery_date",ndate)
	else:
		if doc.sales_order:
			so=frappe.get_doc("Sales Order",doc.sales_order)
			for s in so.items:
				if s.item_code==doc.production_item:
					ndate = add_to_date(str(s.delivery_date), days=-3, as_string=True)
					doc.set("expected_delivery_date",ndate)










@frappe.whitelist()
def  photo_shop_create(doc,method):
	if doc.project:
		ps = frappe.get_doc(dict(doctype='Photos Shoot',
			item_code=doc.name,
			photo_shoot_name=doc.item_name
		)).insert()


@frappe.whitelist()
def  check_pattern_stage(doc,method):
	if doc.default_pattern:
		pt=frappe.get_doc("Pattern",doc.default_pattern)
		if pt.workflow_state!="Approved" and doc.pattern_not_required==0:
			frappe.throw("Please Approved Pattern First")









@frappe.whitelist()
def  wo_sequence_check_jc(doc,method):
	if doc.get("__islocal"):
		return
	op=[]
	if doc.operation and doc.work_order:
		wc=frappe.get_doc("Work Order",doc.work_order)
		for i in wc.operations:
			op.append(i.operation)
	if op.index(doc.operation)==0:
		return
	else:
		idx=op.index(doc.operation)-1
		op_name=op[idx]
		flag=frappe.db.sql(""" select parent from `tabWork Order Operation` where operation="{}" and completed_qty=0 and parent="{}"  """.format(op_name,doc.work_order),as_dict=1)
		if len(flag)!=0:
			#mgs="{},पहले ये complete होगा ".format(op_name)
			frappe.throw("पहले  {}  complete   होगा  ".format(op_name))




#update delivery date on work order
@frappe.whitelist()
def  update_delivery_date_work_order(date=None,so=None):
	#frappe.throw("88")
	wk=frappe.db.sql("""select name from `tabWork Order` where sales_order="{}" """.format(so),as_dict=1)
	if len(wk)!=0:
		frappe.throw("4444")
		wo=frappe.get_doc("Work Order",wk[0]['name'])
		if wo.docstatus!=5 and date:
			frappe.throw("aaa")
			wo.db_set("new_delivery_date",date, update_modified=False)






#get events
@frappe.whitelist()
def get_events(start, end, filters=None):
	"""Return events for Gantt / Calendar view rendering.

        :param start: Start date-time.
        :param end: End date-time.
        :param filters: Filters (JSON).
        """
	from frappe.desk.calendar import get_event_conditions
	conditions = get_event_conditions("Work Order", filters)

	login_user=frappe.session.user

	if login_user not in ['pawasthy11@gmail.com','neha@navyacustom.com','ksvwon@navyacustom.com','sosowon@navyacustom.com']:
		data = frappe.db.sql("""select SUBSTRING(item_name, 1, 15) ,planned_start_date,planned_end_date,status,produced_qty,qty,name,item_name,customer_name,
			CONCAT_WS('\n',customer_name,item_name,expected_delivery_date) as title
			from `tabWork Order`  
			where docstatus < 2
                        	{conditions} 
			""".format(conditions=conditions),as_dict=True, update={"allDay": 0})

		return data

	else:

		custom_condition="  and EXISTS(select name from `tabSales Order` where docstatus=1 and name=`tabWork Order`.sales_order ) "
		conditions=conditions+custom_condition
		data = frappe.db.sql("""select SUBSTRING(item_name, 1, 15) ,planned_start_date,planned_end_date,status,produced_qty,qty,name,item_name,customer_name,
			CONCAT_WS('\n',customer_name,item_name,expected_delivery_date) as title
			from `tabWork Order`  
			where docstatus < 2 and sales_order is not null  
                        	{conditions} 
			""".format(conditions=conditions),as_dict=True, update={"allDay": 0})

		return data





#timesheet
@frappe.whitelist()
def update_extra_time(doc,method):
	if doc.extra_time:
		ts=frappe.db.sql("""select name from `tabTimesheet` where job_card="{}"  """.format(doc.name),as_dict=1)
		if len(ts)!=0:
			ts_doc=frappe.get_doc("Timesheet",ts[0]['name'])
			ts_doc.db_set("extra_time",doc.extra_time, update_modified=False)





@frappe.whitelist()
def submit_timesheet_doc():
	ts=frappe.db.sql("""select name from `tabTimesheet` where docstatus=0   """,as_dict=1)
	if len(ts)!=0:
		for i in  ts:
			doc=frappe.get_doc("Timesheet",i['name'])
			hrs=0
			for t in doc.time_logs:
				ft=str(t.from_time)
				fts=ft.split(" ")
				to_time=fts[0]+" "+"20:00:00"
				from frappe.utils import time_diff
				hr=str(time_diff(to_time,ft))
				ht_split=hr.split(":")
				hrs +=int(ht_split[0])
				if 15>(hrs)>0:
					t.db_set("to_time",to_time,update_modified=False)
					t.db_set("hours",int(ht_split[0]),update_modified=False)

			doc.db_set("total_hours",hrs,update_modified=False)
			doc.submit()

		frappe.db.commit()







#get events
@frappe.whitelist()
def get_events_jc(start, end, filters=None):
	"""Return events for Gantt / Calendar view rendering.

        :param start: Start date-time.
        :param end: End date-time.
        :param filters: Filters (JSON).
        """
	from frappe.desk.calendar import get_event_conditions
	conditions = get_event_conditions("Job Card", filters)

	data = frappe.db.sql("""select SUBSTR(item_name, 5, 3) AS ExtractString ,name,customer_name,
			CONCAT_WS('\n',customer_name,item_name) as title
			from `tabJob Card`  
			where docstatus < 2
                        	{conditions} 
			""".format(conditions=conditions),as_dict=True, update={"allDay": 0})
        
	return data




@frappe.whitelist()
def timesheet_validate_project(doc,method):
	if doc.time_logs:
		for i in doc.time_logs:
			if i.project:
				pro=frappe.db.sql("""select name from `tabProject` where name="{}" and workflow_state="Authorized" """.format(i.project),as_dict=1)
				if len(pro)!=0:
					frappe.throw("Project is Completed")






@frappe.whitelist()
def set_item_group(doc,method):
	if doc.variant_of:
		return
		tem=frappe.get_doc("Item",doc.variant_of)
		if tem:
			if tem.automate==1:
				if frappe.db.exists("Item",doc.variant_of):
					doc.set("item_group","Sample")
				else:
					frappe.throw("Item Group is not Sample")









#emp name set in job card
@frappe.whitelist()
def emp_name_set(doc,method):
	if doc.employees:
		emp=frappe.db.sql("""select employee_name from `tabEmployee` where name="{}"  """.format(doc.employees),as_dict=1)
		if len(emp)!=0:
			doc.set("employee_name",emp[0]['employee_name'])




@frappe.whitelist()
def set_pattern_so(doc,method):
	item_in_so=frappe.db.sql("""select item_code,parent from `tabSales Order Item` where item_code="{}" and docstatus=1  """.format(doc.item_code),as_dict=1)
	if len(item_in_so)!=0:
		doc.set("customer_order_number",item_in_so[0]['parent'])




@frappe.whitelist()
def convert_into_extra_hrs(doc,method):
	if doc.extra_time:
		hours=abs(float(doc.extra_time))/60
		doc.set("extra_hours",round(hours,2))





@frappe.whitelist()
def sheet_no_approved_manual(item_code=None,sheet=None,data=None):
		sheet=int(sheet)
		if int(data)==4 and sheet!=1:
			sheet_flag=frappe.db.sql(""" select name,workflow_state from `tabPattern` where sheet_no={} and item_code="{}" and workflow_state!="Cancelled"   """.format(sheet-1,item_code),as_dict=1)
			if len(sheet_flag)!=0:
				if sheet_flag[0]['workflow_state']!="Approved":
					return 1
				else:
					return 2
			else:
				return 3
		else:
			return 4



@frappe.whitelist()
def make_timesheet_photos(source_name, target_doc=None):
	target_doc = get_mapped_doc("Photos Shoot", source_name,
		{"Photos Shoot": {
			"doctype": "Timesheet",
					"field_map": {
					"name":"photos_shoot"
   			},

		#}

	 }}, target_doc)
	target_doc.append(
			"time_logs",
		{
			"activity_type":"Execution",
			},
		)

	return target_doc






@frappe.whitelist()
def make_po(source_name, target_doc=None):
	target_doc = get_mapped_doc("Job Card", source_name,
		{"Job Card": {
			"doctype": "Purchase Order",
					"field_map": {
					"name":"job_card"
   			},

		#}

	 }}, target_doc)
	target_doc.append(
			"items",
		{
			"idx":0,
			},
		)

	return target_doc



@frappe.whitelist()
def ptrn_sheet3_approved(doc,method):
	if doc.sheet_no==3:
		sample=frappe.db.sql("""select workflow_state from `tabSample` where item_code="{}"  """.format(doc.item_code),as_dict=1)
		if len(sample)!=0:
			if sample[0]['workflow_state']!="Approved":
				frappe.throw("Sample not approved for sheet no 3")

		else:
			frappe.throw("Sample not created for sheet no 3")





@frappe.whitelist()
def project_to_mr(source_name, target_doc=None,names_items=None):
	mr=frappe.get_doc("Project",source_name)
	target_doc = get_mapped_doc("Project", source_name,
                {"Project": {
                        "doctype":"Material Request",
                                "field_map": {
                                        "name":"project",
                                        "New added rack  - NAVYA":"set_warehouse",
   					}

                     #    },

	}}, target_doc)

	if not frappe.db.exists("Warehouse","New added rack  - NAVYA"):
		frappe.throw("(New added rack  - NAVYA)Warehouse is not exists")

	for i in mr.project_attribute:
		if names_items:
			if i.name in names_items:

				item_doc=frappe.get_doc("Item",i.item_code)
				TAG_RE = re.compile(r'<[^>]+>')
				des=TAG_RE.sub('',item_doc.description)
				uom_list=[]
				if item_doc.uoms:
					uom_list.append(uoms[0].uom)
				else:
					uom_list.append('Nos')


				target_doc.append(
					"items",

				{
					"item_code":i.item_code,
					"item_name":i.item_name,
					"description":des,
					"uom":uom_list[0],
					"stock_uom":uom_list[0],
					"qty":1,
					"warehouse":"New added rack  - NAVYA",

				},

				)
		else:
				item_doc=frappe.get_doc("Item",i.item_code)
				TAG_RE = re.compile(r'<[^>]+>')
				des=TAG_RE.sub('',item_doc.description)
				uom_list=[]
				if item_doc.uoms:
					uom_list.append(item_doc.uoms[0].uom)
				else:
					uom_list.append('Nos')


				target_doc.append(
					"items",

				{
					"item_code":i.item_code,
					"item_name":i.item_name,
					"description":des,
					"uom":uom_list[0],
					"stock_uom":uom_list[0],
					"qty":1,
					"warehouse":"New added rack  - NAVYA",

				},

				)
		
	return target_doc



