import frappe
from erpnext.controllers.item_variant import create_variant
import frappe
from erpnext.accounts.utils import get_fiscal_year
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint
import frappe.desk.form.meta
import frappe.desk.form.load
from frappe import utils
from erpnext.controllers.item_variant import *



@frappe.whitelist()
def test_photo():
	doc=frappe.db.sql("""select *   from `tabPhoto Shoot` """,as_dict=1)
	for i in  doc:
		dicts={}
		dicts['attach_photo_shoot']=i['attach_photo_shoot']
		dicts['doctype']="Photos Shoot"
		dicts['category']=i['category']
		dicts['docstatus']=i['docstatus']
		dicts['is_customer_provided']=i['is_customer_provided']
		dicts['restrict_external_transmittal']=i['restrict_external_transmittal']
		dicts['sheet_no']=i['sheet_no']
		dicts['silhouette']=i['silhouette']
		#dicts['workflow_state']=i['workflow_state']
		dicts['item_code']=i['item_code']
		dicts['owner']=i['owner']
		dicts['photo_shoot_image']=i['photo_shoot_image']
		dicts['photo_shoot_name']=i['photo_shoot_name']
		todo = frappe.get_doc(dicts)
		s=frappe.get_doc("Photo Shoot",i['name'])
		dicts['patterns']=s.patterns
		#row = self.append('deductions', {})
	#row.salary_component = “Attendance Violation”
	#row.amount = Math.round(deduction_amount)
		todo.insert()



@frappe.whitelist()
def make_varintss():
	t=frappe.db.sql(""" select name,variant_of from `tabItem`  where item_group="Kit" and variant_of is not null  limit 10""",as_dict=1)
	for i in t:
		tm=i['variant_of']
		dc=frappe.get_doc("Item",i['name'])
		dcv=frappe.get_doc("Item",i['variant_of'])
		row =dcv.append('attributes', {})
		row.attribute="Layer"
		k={}
		if len(dc.attributes) >2:
			for j in dc.attributes:
				if j.attribute!="Kit":
					if j.attribute!=None and j.attribute_value!=None:
						ws=frappe.db.sql("""select parent from `tabItem Attribute Value` where attribute_value="{}"  """.format(j.attribute_value),as_dict=1)
						if len(ws)!=0:
							if j.attribute_value!="Beige":
								k[j.attribute]=[j.attribute_value]

				else:
					k["Kit"]="CG"
		if k:
			for it in k:
				kj=k[it]
				for h in kj:
					if h==None:
						k[it].remove(None)
			print(k,333333333)
			k['Kit']="CG"
			print(k,1111)
			mm=json.dumps(k)
			print(tm,11119999999)
			#create_variant(tm,mm)




@frappe.whitelist()
def make_multi():
	item=frappe.db.sql("""select item_code from `tabEvent Item`  where parent="Chandnihaat EXI"  """,as_dict=1)
	item_at=[]
	for i in item:
		vc=frappe.db.sql(""" select item_code,variant_of from `tabItem` where item_code="{}"  """.format(i['item_code']),as_dict=1)
		if len(vc)!=0:
			if vc[0]['variant_of']!=None:
				#k={}
				item_at.append(vc[0]['variant_of'])
				for j in  vc:
					dc=frappe.get_doc("Item",j['item_code'])
					dcv=frappe.get_doc("Item",j['variant_of'])
					k={}
					att=dc.attributes
					if len(att)!=0:
						for m  in att:
							if m.attribute!=None and m.attribute_value!=None:
								k[m.attribute]=[m.attribute_value]

					k['Size']=['Custom X Large', 'Custom Small', 'Custom Medium','Custom Large']
					import json
					m=json.dumps(k)
					from erpnext.controllers.item_variant import create_multiple_variants
					create_multiple_variants(j['variant_of'],m)






@frappe.whitelist()
def create_template_ptt(doc,method):
	vt=frappe.db.sql("""select name,item_code from `tabItem` where variant_of is null and has_variants=1 and item_code="{}"  """.format(doc.item_code),as_dict=1)
	if len(vt)!=0:
		cv=frappe.db.sql(""" select item_code  from `tabItem` where variant_of="{}"  """.format(vt[0]['item_code']),as_dict=1)
		if cv:
			for i in cv:
				pt_t=frappe.db.sql("""select name from `tabPattern` where  item_code="{}" and sheet_no="{}"  """.format(i['item_code'],doc.sheet_no),as_dict=1)
				if len(pt_t)==0:
					pty={'doctype':'Pattern',"naming_series":doc.naming_series,"item_code":i['item_code'],"sheet_no":doc.sheet_no}
					if  doc.pattern_image!=None:
						pty['pattern_image']=doc.pattern_image
					if doc.file!=None:
						pty['file']=doc.file
					dpt= frappe.get_doc(pty).insert()




@frappe.whitelist()
def ready_stock_kit():
	fg=[]
	s=frappe.db.sql("""select data,docname from `tabVersion` where ref_doctype="Item"   """,as_dict=1)
	for i in s:
		d=i['data']
		k=json.loads(d)
		m=k.get('changed')
		if m!=None:
			for o in m:
				if o[0]=="item_group" and o[1]=="Ready Stock" and o[2]=="Kit":
					g=str(i['docname'].strip())
					fg.append(g)
					frappe.db.sql("""update `tabItem` set item_group="Ready Stock"  where name="${}"  """.format(g))

	print(fg)
	frappe.db.commit()




@frappe.whitelist()
def make_template_item(name=None):
	doc=frappe.get_doc("Project",name)
	if doc.project_silhoutte:
		template_dict=[]
		variant_dict=[]
		#print(doc.project_silhoutte,22)
		for  pslvit in doc.project_silhoutte:
			p_name=doc.project_name.split(" ")
			get_no=frappe.db.sql(""" select silhouette_no from `tabSilhouette`  where name="{}" """.format(pslvit.silhoutte),as_dict=1)
			p_name.insert(1,"-"+get_no[0]['silhouette_no'])
			project_name_doc=" ".join(p_name)
			if doc.project_name:
				item = frappe.get_doc({
					'doctype': 'Item',
					'item_code':project_name_doc+"-"+pslvit.silhoutte,
					'item_group':"Template",
					"has_variants":1,
                        		"project":doc.name,
                        		"is_sub_contracted_item":1,
					"automate":1,
				})
				
				for  item_attribute in  doc.project_item_attribute:
					if item_attribute.attribute_values!=None:
						row=item.append('attributes', {})
						frappe.logger().debug(f"hyyyyyyyyyy {item_attribute.attribute}")
						row.attribute=item_attribute.attribute
						row.project_name=doc.name
				item.insert()
				#template_dict.append({"item_code":item.name,"qty":1,"uom":"Meter","rate":1})
				multiple_variant={}
				for i in doc.project_item_attribute:
					if i.attribute_values!=None:
						multiple_variant[i.attribute]=i.attribute_values.split(',')
						#multiple_variant['Custom']=['Custom x small','Custom small','Custom medium','Custom large','Custom x large','Custom xx large']
				parent=item.name
				m_str=json.dumps(multiple_variant)
				if parent:
					create_multiple_variants(parent,m_str)






@frappe.whitelist()
def missing_date_slot():
	all_slot=["09-10","10-11","11-12","12-13","13-14","14-15","15-16","16-17","17-18","18-19"]
	today=utils.today().split("-")
	t_year=int(today[0])
	t_month=int(today[1])-1
	from datetime import date, timedelta
	d1 = date(t_year,t_month, 1)
	d2 = date(t_year, t_month, 30)
	delta = d2 - d1
	dates=[]
	for i in range(delta.days + 1):
		dates.append(str(d1 + timedelta(days=i)))

	#print(dates,12233)
	dd=list(set(dates))
	for  i in dd:
		emp=frappe.db.get_list('Employee', pluck='name')
		emp=list(set(emp))
		
		for e in emp:
			hrss=[]
			miss_slot=[]
			get=frappe.db.sql("""select name,total_hours,employee  from `tabTimesheet` where employee="{}" and start_date="{}" and docstatus=1 """.format(e,i),as_dict=1 )
			if len(get)!=0:
				for  k in  get:
					hrss.append(int(k['total_hours']))

			hrs=sum(hrss)
			#print(hrs,111)
			if hrs<9:
				for  m in get:
					#print(m['name'])
					d=frappe.db.sql("""select  from_time,to_time from `tabTimesheet Detail` where parent="{}"  """.format(m['name']),as_dict=1)
					f_1=str(d[0]['from_time']).split(" ")
					f_2d=f_1[0]
					f_3t=f_1[1].split(":")
					f_4h=f_3t[0]
					f_5m=f_3t[1]
					t_1=str(d[0]['to_time']).split(" ")
					t_2d=t_1[0]
					t_3t=t_1[1].split(":")
					t_4h=t_3t[0]
					t_5m=t_3t[1]
					sl=str(f_4h)+"-"+str(t_4h)
					rsl=[]
					rsr=[]
					if i=="2022-06-01" and e=="HR-EMP-00017":
						print(m['name'],"timesheet")
						print(f_1,"f_1")
						#print(f_4h,"f_4h")
						print(t_1,"t_1")
						#print(t_4h,"t_4h")
						print(i)
					if sl in all_slot:
						#print(sl,"loopsl")
						miss_slot.append(sl)
					else:
						fb=sl.split("-")
						fl=fb[0]
						fr=fb[1]
						#print(fl,"fl")
						#print(fr,"fr")
						for j in  all_slot:
							u=j.split("-")
						#	print(u,"u...")
							if u[0]==fl:
								#if i=="2022-06-01":
								#	print()
								rsl.append(j)
							if  u[1]==fr:
								#if i=="2022-06-01":
								#	print()
								rsr.append(j)
					if i=="2022-06-01" and e=="HR-EMP-00017":
						print(rsl,"rsl")
						print(rsr,"rsr")
					if rsl and rsr:
						lidx=all_slot.index(rsl[0])
						ridx=all_slot.index(rsr[0])
						for kk in  all_slot[lidx:ridx+1]:miss_slot.append(kk)
						#print(miss_slot,333


				if len(miss_slot)!=0:
					a_set=set(all_slot)
					b_set=set(miss_slot)
					c_all=list(set(a_set-b_set))
					#if i=="2022-06-01" and e=="HR-EMP-00017":
					print(a_set,"a_set")
					print(b_set,"b_set")
					print(c_all,1111)
					print(e)
					d_dict={"doctype":"Missing Timesheet", "date":i,"employee":e,"date":i}
					docs=frappe.get_doc(d_dict)
					for ws in  c_all:
						row=docs.append("miss_table",{})
						row.time_slot=ws
						row.employee=e
						row.dates=i
					dext=frappe.db.sql("""select name from `tabMissing Timesheet` where employee="{}"and date='{}' """.format(e,i),as_dict=1)
					if len(dext)==0:
						docs.insert()
					frappe.db.commit()




@frappe.whitelist()
def create_var():
	#from erpnext.controllers.item_variant import *
	item=frappe.db.sql("""select item_code from `tabItem` where variant_of is not  null and variant_of!="1310 P197"   """,as_dict=1)
	for i in item:
		print(i,"22")
		#dfg=frappe.db.sql("""select name from `tabItem` where item_code='{}'  """.format(i['item_code']),as_dict=1)
		if i['item_code'] not in ['1083 P-176 AW19DS67.1-BLU-C-LINN-0-DR-12','-247SS18DBPP09.1-MLT C-M-CHA-HHE-BP-K3','0032','1310 P197-C-CCREP-PCHPNK-BP-K1P-0','-275SH103W/O380-WHI-C-DFIT -MD','-275SH103W/O380-WHI-C-DFIT -MD-8','1025 A.W19DS47-WHI-C-NEO-8','1111 P-146 NAVF20-WHI-C-CHA-BP-DR','822 NAF19DBPDHE08.2B-TRNLON-TUR-M-BP']:
			doc=frappe.get_doc("Item",i['item_code'])
			v={}
			kits=[]
			for j in doc.attributes:
				#if j.attribute_value=="Complete garment":
				if j.attribute not in ["kit"]:
					v[j.attribute]=j.attribute_value
				else:
					kits.append("aaa")
					v["kit"]="Complete garment"
					#v['Custom']='Custom Size'

				if  j.attribute=="Custom length":
					v['Custom length']=0.26
					#v['Approx Custom Size']=7.0

				if  j.attribute=="Serial":
					v['Serial']=1.0
				if j.attribute=="Approx Custom Size":
					v['Approx Custom Size']=7.0



			if len(kits)!=0:
				print(v)
				tm=frappe.db.sql("""select item_code from `tabItem` where item_code="{}" """.format(doc.variant_of),as_dict=1)
				if len(v)!=0 and len(tm)!=0 and doc.variant_of!="-247SS18DBPP09.1":
					import json
					d=json.dumps(v)
					print(doc.item_code,"aa")
					create_variant(tm[0]['item_code'],d)
					frappe.db.commit()




@frappe.whitelist()
def old_create_item_variant(a=None,b=None):
	item=frappe.db.sql("""select item_code from `tabItem` where has_variants=1   ORDER BY creation DESC """,as_dict=1)
	items=item[int(a):int(b)]
	d={'Custom':['Custom small','Custom medium','Custom large','Custom x small']}
	count=0
	for i in items:
		print(i)
		count+=1
		print(count)
		if i['item_code'] not in ["1355 -40 P430 cross pleat pant ? -Speciality Pants","hello","1519 -36 Gathered Mock Halter -Cross Body Pouch"]:
			create_multiple_variants(i['item_code'],d)
			frappe.db.commit()
	print(count)


@frappe.whitelist()
def bulk_delete_doc(items=None,doc=None,project=None):
	if items and doc:
		items=json.loads(items)
		if not items:
			return
		if doc=="Project":
			for project in items:
				project_items=frappe.db.sql("""select item_code from `tabItem` where project='{}' """.format(project),as_dict=1)
				if project_items:
					for j in project_items:
						item=j['item_code']
						timesheet=frappe.db.sql("""select name from `tabTimesheet` where item='{}' """.format(item),as_dict=1)
						if timesheet:
							msg=" (Timesheet had made for this Item:-{} ,Project:-{},Timesheet:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,timesheet[0]['name'])
							frappe.throw(msg)
						so=frappe.db.sql("""select parent from `tabSales Order Item` where item_code='{}' """.format(item),as_dict=1)
						if so:
							msg=" (Sales Order had made for this Item:-{} ,Project:-{},Sales order:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,so[0]['parent'])
							frappe.throw(msg)
						
						po=frappe.db.sql("""select parent from `tabPurchase Order Item` where item_code='{}' """.format(item),as_dict=1)
						if po:
							msg=" (Purchase Order had made for this Item:-{} ,Project:-{},Purchase order:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,po[0]['parent'])
							frappe.throw(msg)
						wo=frappe.db.sql("""select name from `tabWork Order` where production_item='{}' """.format(item),as_dict=1)
						if wo:
							msg=" (Work Order had made for this Item:-{} ,Project:-{},work order:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,wo[0]['name'])
							frappe.throw(msg)
						
						
						frappe.db.sql(""" delete from `tabBOM` where item='{}' """.format(item))
						frappe.db.sql(""" delete from `tabItem Price` where item_code='{}' """.format(item))
						frappe.db.sql(""" delete from `tabPattern` where item_code='{}' """.format(item))
						frappe.db.sql(""" delete from `tabItem` where item_code='{}' """.format(item))
						frappe.db.sql(""" delete from `tabPhotos Shoot` where item_code='{}' """.format(item))
						frappe.db.sql(""" delete from `tabProject` where name='{}' """.format(project))
						frappe.db.commit()
						frappe.msgprint("Deleted All Records successfully")
		if doc=="Item":
			project_items=items
			for j in project_items:
				item=j
				timesheet=frappe.db.sql("""select name from `tabTimesheet` where item='{}' """.format(item),as_dict=1)
				if timesheet:
					msg=" (Timesheet had made for this Item:-{} ,Project:-{},Timesheet:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,timesheet[0]['name'])
					frappe.throw(msg)
				so=frappe.db.sql("""select parent from `tabSales Order Item` where item_code='{}' """.format(item),as_dict=1)
				if so:
					msg=" (Sales Order had made for this Item:-{} ,Project:-{},Sales order:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,so[0]['parent'])
					frappe.throw(msg)
				po=frappe.db.sql("""select parent from `tabPurchase Order Item` where item_code='{}' """.format(item),as_dict=1)
				if po:
					msg=" (Purchase Order had made for this Item:-{} ,Project:-{},Purchase order:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,po[0]['parent'])
					frappe.throw(msg)
				wo=frappe.db.sql("""select name from `tabWork Order` where production_item='{}' """.format(item),as_dict=1)
				if wo:
					msg=" (Work Order had made for this Item:-{} ,Project:-{},work order:-{} ),So First uncheck This Project,Delete manually,then select again ".format(item,project,wo[0]['name'])
					frappe.throw(msg)
					
				frappe.db.sql(""" delete from `tabBOM` where item='{}' """.format(item))
				frappe.db.sql(""" delete from `tabItem Price` where item_code='{}' """.format(item))
				frappe.db.sql(""" delete from `tabPattern` where item_code='{}' """.format(item))
				frappe.db.sql(""" delete from `tabPhotos Shoot` where item_code='{}' """.format(item))
				#pro=frappe.db.sql("""select project from `tabItem` where item_code='{}' """.format(item),as_dict=1)
				#if project:
					#frappe.db.sql(""" delete from `tabProject` where name='{}' """.format(project))
				frappe.db.sql(""" delete from `tabItem` where item_code='{}' """.format(item))
				frappe.db.sql(""" delete from `tabItem` where kit_for='{}' """.format(item))
				
				frappe.db.commit()
				frappe.msgprint("Deleted All Records successfully")





@frappe.whitelist()
def stock_value_update():
	stock=frappe.db.sql("""select DISTINCT item_code from `tabBin`  """,as_dict=1)
	for i in stock:
		print(i['item_code'])
		if i['item_code'] not in []:
			if frappe.db.exists("Item",i['item_code']):
				bin=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code='{}' """.format(i['item_code']),as_dict=1)
				if len(bin)!=0:
					print(bin)
					frappe.db.sql("""update `tabItem` set net_stock_value='{}' where item_code='{}' """.format(bin[0]['qty'],i['item_code']))
					frappe.db.commit()




@frappe.whitelist()
def work_order_bulk(items=None,doc=None,wqty=None):
	items=json.loads(items)
	
	if items:
		for i in items:
			print(i,999999999999999999999)
			d={'doctype':"Work Order","production_item":i}
			bom=frappe.db.sql("""select name from `tabBOM` where item='{}' and docstatus=1  """.format(i),as_dict=1)
			if bom:
				if bom[0]['name']!=None:
					d['bom_no']=bom[0]['name']
				
					if frappe.db.exists("Warehouse","Sampling Unit - NAVYA"):
						d['wip_warehouse']="Sampling Unit - NAVYA"
					else:
						frappe.throw("warehouse(Sampling Unit - NAVYA) not exists")
					
					
					if frappe.db.exists("Warehouse","New added rack  - NAVYA"):
						d['fg_warehouse']="New added rack  - NAVYA"
					else:
						frappe.throw("warehouse(New added rack  - NAVYA) not exists")
					
					if frappe.db.exists("Warehouse","Scrap Sampling Unit  - NAVYA"):
						d['scrap_warehouse']="Scrap Sampling Unit  - NAVYA"
					else:
						frappe.throw("warehouse(Scrap Sampling Unit  - NAVYA) not exists")
						
					#exists=frappe.db.sql("""select name from `tabWork Order` where docstatus!=2 and  production_item='{}'  """.format(i),as_dict=1)
					#if len(exists)==0:
					if doc:
						d['project']=doc
					d['qty']=int(wqty)
					wo=frappe.get_doc(d)
					wo.save()
					#frappe.db.commit()
					frappe.msgprint("Work Order Created successfully")

			
			
			
@frappe.whitelist()
def uom_changes():
	item=frappe.db.sql("""select item_code from `tabItem` where item_group="Fabric" and stock_uom="Nos"   """,as_dict=1)

	items=[]
	mm=['NAV22 05092-2#-13-Cream white']
	for i in item:
		items.append(i['item_code'])

	for m in mm:
		j=frappe.get_doc("Item",str(m))
		wq=j.as_dict()

		wd=wq['item_code']
		wq['item_code']=wd+"-New"
		wq['stock_uom']="Meter"
		wq['disabled']=0
		del wq['name']
		del wq['item_name']
		new=frappe.get_doc(wq)
		new.save()
		name=new.item_code
		bin=frappe.db.sql("""select actual_qty,item_code,warehouse from `tabBin` where item_code='{}' and actual_qty>0 """.format(m),as_dict=1)
		if bin:
			for r in bin:
				ware=r['warehouse']
				actual=r['actual_qty']
				k={'is_stock_item':1,'doctype':"Stock Entry",'to_warehouse':ware,"stock_entry_type":"Material Receipt"}
				se=frappe.get_doc(k)
				row =se.append("items", {})
				row.item_code=name
				row.t_warehouse=ware
				se.insert()
		frappe.db.sql("""update `tabItem` set disabled=1 where item_code='{}' """.format(m))
		frappe.db.commit()


		

@frappe.whitelist()
def contact_set():
	w=frappe.db.sql("""select name,whatsapp_no from `tabContact` where whatsapp_no is null """,as_dict=1)
	for i in w:
		c=frappe.get_doc("Contact",i['name'])
		if len(c.phone_nos)!=0:
			no=c.phone_nos[0].phone
			print(no)
			frappe.db.sql("""update `tabContact` set whatsapp_no='{}' where name='{}' """.format(no,c.name))
			frappe.db.commit()



#---------feb 3 2023 by pardeep
@frappe.whitelist()
def create_item_tag(doc,method):
	if doc.item_code:
		find_tag=frappe.get_doc("""select name from `tabItem Tag` where project='{}' """.format(doc.project),as_dict=1)
		if not find_tag:
			doc_item=frappe.get_doc("Item",doc.item_code)
			d={'doctype':"Item Tag"}
			if doc_item.project:
				d['project']=doc_item.project
			tag=frappe.get_doc(d)
			row = tag.append("items", {})
			row.item_code=doc.item_code
			row.item_name=doc_item.item_name
			row.qty=1
			row.rate=doc.price_list_rate
			row.uom=doc_item.stock_uom
			row.item_group=doc_item.item_group
			tag.insert(ignore_permissions=True)
		if find_tag:
			tags=find_tag[0]['name']
			if frappe.db.exists('Item Tag',tags):
				tagdoc=frappe.get_doc('Item Tag',tags)
				row = tagdoc.append("items", {})
				row.item_code=doc.item_code
				row.item_name=doc_item.item_name
				row.qty=1
				row.rate=doc.price_list_rate
				row.uom=doc_item.stock_uom
				row.item_group=doc_item.item_group
				tagdoc.save(ignore_permissions=True)

@frappe.whitelist()
def create_item_tag_bulk(items=None,doc=None):
	if not items:
		return
		
	itemsk=json.loads(items)
	items=list(set(itemsk))

	for i in items:
		get_item_list=frappe.db.sql("""select name,item_code from `tabItem` where project='{}' and variant_of is not null  """.format(i),as_dict=1)
		get_items=[]
		if len(get_item_list)!=0:
			for s in get_item_list:
				check_price=frappe.db.sql("""select name from `tabItem Price` where item_code='{}'  """.format(s['name']),as_dict=1)
				if len(check_price)!=0:
					get_items.append(s['name'])
		
		find_tag=frappe.db.sql("""select name from `tabItem Tag` where project='{}' """.format(i),as_dict=1)
		if find_tag:
			if len(get_items)!=0:
				tags=find_tag[0]['name']
				if frappe.db.exists('Item Tag',tags):
					tagdoc=frappe.get_doc('Item Tag',tags)
					box=[]
					for m in get_items:
						idoc=frappe.get_doc("Item",m)
						get_price=frappe.db.sql("""select name,price_list_rate from `tabItem Price` where item_code='{}'  """.format(m) ,as_dict=1)
						tags=find_tag[0]['name']
						old_items=[]
						for u in tagdoc.items:
							old_items.append(u.item_code)
						
						if idoc.item_code not in old_items:
							box.append('ww')
							row = tagdoc.append("items", {})
							row.item_code=idoc.item_code
							row.item_name=idoc.item_name
							row.qty=1
							row.uom=idoc.stock_uom
							row.item_group=idoc.item_group
							if get_price:
								row.rate=get_price[0]['price_list_rate']

					if box:
						tagdoc.save(ignore_permissions=True)
						frappe.msgprint("Tags Created successfully")

		if not find_tag:
			if get_items:
				price=[]
				d={'doctype':"Item Tag","project":i}
				new_tag=frappe.get_doc(d)
				for k in get_items:
					get_price=frappe.db.sql("""select name,price_list_rate from `tabItem Price` where item_code='{}'  """.format(k) ,as_dict=1)
					doc_item=frappe.get_doc("Item",k)
					row = new_tag.append("items", {})
					row.item_code=doc_item.item_code
					row.item_name=doc_item.item_name
					row.qty=1
					row.uom=doc_item.stock_uom
					row.item_group=doc_item.item_group
					if len(get_price)!=0:
						price.append('aa')
						row.rate=get_price[0]['price_list_rate']
				
				
				if price:
					new_tag.insert(ignore_permissions=True)
					frappe.msgprint("Tag Created successfully")



@frappe.whitelist()
def sync_bom_for_tenplate(name=None):
	if not name:
		return

	print('aaaaaaaaaaaaaaaaaa')
	self=frappe.get_doc("Item",name)
	items=frappe.db.sql("""select name from `tabItem` where variant_of='{}'  """.format(name),as_dict=1)
	if items:
		print(664444444444444444)
		bom_list=[]
		for i in items:
			get_bom=frappe.db.sql(""" select name from `tabBOM` where docstatus=1 and item='{}'  and is_default=1 and is_active=1  """.format(i["name"]),as_dict=1)
			if get_bom:
				bom_list.append(get_bom[0]['name'])

		if bom_list:
			print(bom_list,'2343333')
			bom_lists=list(set(bom_list))
			for k in bom_lists:
				new=frappe.get_doc("BOM",k)
				bom=frappe.get_doc({
					'doctype': 'BOM',
					'item':name,
					"pattern_not_required":1,
					"with_operations":1,
					"routing":new.routing,
			})
				for item in  new.items:
					row=bom.append('items', {})
					row.item_code=item.item_code
					row.qty=item.qty
					row.uom=item.uom
					
				if len(new.scrap_items)!=0:
					for sc in new.scrap_items:
						row=bom.append('scrap_items', {})
						row.item_code=sc.item_code
						row.stock_qty=sc.stock_qty
						
				if  len(new.exploded_items)!=0:
					for ei in new.exploded_items:
						row=bom.append('exploded_items', {})
						row.item_code=ei.item_code
						row.stock_qty=ei.stock_qty
					
				
				bom.set('plc_conversion_rate',new.plc_conversion_rate)
				bom.conversion_rate=new.conversion_rate
				if self.project:
					bom.project=self.project
				
				#print(k,'455')
				#print(bom.as_dict(),'33333333333')
				bom.insert()
				frappe.msgprint("BOM Created successfully")
		else:
			frappe.msgprint("BOM not found of its variants")
		


@frappe.whitelist()
def stock_value_update_1():
	item=frappe.db.sql("""select name from `tabItem` where ignore_project=0 and is_customer_provided_item=0""",as_dict=1)
	for i in item:
		sp=i['name'].split('"')
		ww=" ".join(sp)
		if frappe.db.exists("Item",ww) and i['name'] not in ['CITM01-DR','1.25" Elastic','1.25" Trim']:
			kk='{}'.format(i["name"])
			doc=frappe.get_doc("Item",kk)
			bin=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code='{}' """.format(doc.item_code),as_dict=1)
			if len(bin)!=0:
				if bin[0]['qty']!=None and doc.kit_item==0:
					print(723,i['name'])
					v=doc.variant_of
					if v:
						if frappe.db.exists('Item',v):
							if doc.ignore_project==0:
								doc.db_set("net_stock_value",bin[0]['qty'], update_modified=False)
								doc.db_set("ignore_project",1, update_modified=False)
								size=frappe.db.sql("""select attribute_value from `tabItem Variant Attribute` where attribute="Size" and parent='{}'  """.format(doc.name),as_dict=1)
								if not size:
									data="Stock:{},Size:{}".format(doc.net_stock_value or 0,'None')
									doc.set('custom_title',data)
								
								if size:
									size=size[0]['attribute_value']
									data="Stock:{},Size:{}".format(doc.net_stock_value or 0,size)
									doc.set('custom_title',data)
									
								doc.save()
								frappe.db.commit()
