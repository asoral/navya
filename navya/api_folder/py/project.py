
import frappe
import re
from erpnext.accounts.utils import get_fiscal_year
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint
import frappe.desk.form.meta
import frappe.desk.form.load
#from fashion_navya.utils.doc_event.custom import make_rtw_item_pro
from erpnext.stock.dashboard.item_dashboard import get_data
from navya.api_folder.py.item_variants import create_multiple_variants_custom,create_variant_custom
from erpnext.controllers.item_variant import create_multiple_variants,generate_keyed_value_combinations,get_variant,create_variant


@frappe.whitelist()
def make_template_item_on_save(doc_name=None,doc_flag=None,sil=None,att=None,tb_att=None):
	#if doc.get("__islocal"):
	#	return
	frappe.logger("my").debug(f"checkt {type(tb_att)}")
	if doc_name and doc_flag=="1":
		table_data=json.loads(tb_att)
		multiple_dicts={}
		if len(table_data)!=0:
			for tb in table_data:
				if "attribute_values" in tb.keys():
					frappe.logger("my").debug(f"checkt {tb['attribute_values']}")
					if tb['attribute_values']!=None:
						tb_row_values=tb['attribute_values'].split(",")
						multiple_dicts[tb['attribute']]=tb_row_values

		frappe.logger("my").debug(f"yuhs788 {sil}")
		doc=frappe.get_doc("Project",doc_name)
		frappe.logger("my").debug(f"multiple_dicts.. {multiple_dicts}")

		if sil!=None and att!=None:
			frappe.logger("my").debug(f"silverit and attribuet changes")
			#silvit_list_fresh=[]
			#for i in  doc.project_silhoutte:
			#	silvit_list_fresh.append(i.silhoutte)
			silvit_str=list(set(sil.split(",")))
			created_sil=frappe.db.sql("""select item_code from `tabItem` where project="{}" and variant_of is null  """.format(doc_name),as_dict=1)
			for  i in  created_sil:
				item_code=i['item_code'].split("-")
				if item_code[-1] in silvit_str:
					silvit_str.remove(item_code[-1])
			silvit_att=list(set(att.split(",")))
			#x_1=set(attri_list)
			#y_2=set(silvit_att)
			#att_diff=list(y_2.difference(x_1))
			#frappe.log_error(silvit_diff)
			frappe.logger("my").debug(f"pppminea {silvit_att}")
			frappe.logger("my").debug(f"pppminea {silvit_str}")
			if not doc.get("__islocal") and len(silvit_att)!=0 and len(silvit_str)!=0:
				template_dict=[]
				variant_dict=[]
				for  pslvit in silvit_str:
					p_name=doc.project_name.split(" ")
					get_no=frappe.db.sql(""" select silhouette_no from `tabSilhouette`  where name="{}" """.format(pslvit),as_dict=1)
					if doc.project_name and len(get_no)!=0:
						p_name.insert(1,"-"+get_no[0]['silhouette_no'])
						project_name_doc=" ".join(p_name)
						item = frappe.get_doc({
							'doctype': 'Item',
							'item_item':project_name_doc+"-"+pslvit,
							'item_group':"Template",
							"has_variants":1,
							"project":doc.name,
							"automate":1,
							"is_sub_contracted_item":1,
						})

						#for  item_attribute in doc.project_item_attribute :
						#	if item_attribute.attribute_choose==1 and item_attribute.attribute_values!=None:
						#for i in  doc.project_item_attribute:
						if len(table_data)!=0:
							for tb in table_data:
								if "attribute_values" in tb.keys():
									if tb['attribute_values']!=None:
										row=item.append('attributes', {})
							#frappe.logger().debug(f"hyyyyyyyyyy {item_attribute.attribute}")
										row.attribute=tb['attribute']
										row.project=doc.name
						print(item,81)
						return
						item.insert()
						parent=item.name
						m_str=json.dumps(multiple_dicts)
						if parent:
							create_multiple_variants(parent,m_str)


		if sil==None and att!=None:
			frappe.logger("my").debug(f"only attributed changes")
			silvit_att=list(set(att.split(",")))
			att_to_add=[]
			get_item=frappe.db.sql("""select * from `tabItem` where project="{}"  """.format(doc_name),as_dict=1)
			get_temp_att=[]
			get_v_values=[]
			if get_item:
				for i  in get_item:
					if not doc.get("variant_of"):
						at=frappe.db.sql("""select attribute from `tabItem Variant Attribute` where parent="{}"  """.format(i['name']),as_dict=1)
						if len(at)!=0:
							get_temp_att.append(at[0]['attribute'])

						elif doc.get("variant_of"):
							at=frappe.db.sql("""select attribute_value from `tabItem Variant Attribute` where parent="{}"   """.format(doc_name),as_dict=1)
							if len(at)!=0:
								get_v_values.append(at[0]['attribute'])


			remove_duplicate_att=list(set(get_temp_att))
			remove_duplicate_values=list(set(get_v_values))
			for i in silvit_att:
				if i not in remove_duplicate_att:
					att_to_add.append(i)



			if len(att_to_add)!=0:
				for j in doc.project_item:
					get_item=frappe.get_doc("Item",j.item_code)
					check_b=frappe.db.sql("""select parent from `tabItem Variant Attribute` """)
					for k in att_to_add:
						check_b=frappe.db.sql("""select parent from `tabItem Variant Attribute` where parent="{}" and attribute="{}"  """.format(j.item_code,k),as_dict=1)
						if len(check_b)==0:
							row=get_item.append('attributes', {})
							row.attribute=k
							row.project_name=doc.name

					get_item.save(ignore_permissions=True)



			print(133,'wwwwwwwwww')
			frappe.logger("my").debug(f"ulile values88.... {multiple_dicts}")
			if multiple_dicts:
				for f in doc.project_item:
					m_str=json.dumps(multiple_dicts)
					create_multiple_variants(f.item_code,m_str)

		if sil!=None and att==None:
			frappe.logger("my").debug(f"only silvit")
			silvit_str=list(set(sil.split(",")))
			created_sil=frappe.db.sql("""select item_code from `tabItem` where project="{}" and variant_of is null  """.format(doc_name),as_dict=1)
			for  i in  created_sil:
				item_code=i['item_code'].split("-")
				if item_code[-1] in silvit_str:
					silvit_str.remove(item_code[-1])
			#frappe.logger("my").debug(f"pppminea {silvit_att}")
			frappe.logger("my").debug(f"pppminea {silvit_str}")
			if not doc.get("__islocal") and  len(silvit_str)!=0:
				template_dict=[]
				variant_dict=[]
				for  pslvit in silvit_str:
					p_name=doc.project_name.split(" ")
					get_no=frappe.db.sql(""" select silhouette_no from `tabSilhouette`  where name="{}" """.format(pslvit),as_dict=1)
					if doc.project_name and len(get_no)!=0:
						p_name.insert(1,"-"+get_no[0]['silhouette_no'])
						project_name_doc=" ".join(p_name)
						item = frappe.get_doc({
							'doctype': 'Item',
							'item_code':project_name_doc+"-"+pslvit,
							'item_group':"Template",
							"has_variants":1,
		                    "project":doc.name,
                            "automate":1
						})

						#for  item_attribute in doc.project_item_attribute :
						#	if item_attribute.attribute_choose==1 and item_attribute.attribute_values!=None:
						#for i in  doc.project_item_attribute:
						if len(table_data)!=0:
							for tb in table_data:
								if "attribute_values" in tb.keys():
									if tb['attribute_values']!=None:
										row=item.append('attributes', {})
							#frappe.logger().debug(f"hyyyyyyyyyy {item_attribute.attribute}")
										row.attribute=tb['attribute']
										row.project_name=doc.name
							#row=item.append('attributes', {})
							#frappe.logger().debug(f"hyyyyyyyyyy {item_attribute.attribute}")
							#row.attribute=i.attribute
							#row.project=doc.name
						print(item,183)
						return
						item.insert()
						#template_dict.append({"item_code":item.name,"qty":1,"uom":"Nos","rate":1})
						multiple_variant={}
						for i in doc.project_item_attribute:
							if i.attribute_values!=None:
								multiple_variant[i.attribute]=i.attribute_values.split(',')

						parent=item.name
						m_str=json.dumps(multiple_dicts)
						if parent:
							create_multiple_variants(parent,m_str)




#make kit form  projects
@frappe.whitelist()
def make_kit(name=None):
	import random
	if name:
		doc=frappe.get_doc("Project",name)
		if len(doc.project_attribute)!=0:
			for i in  doc.project_attribute:
				item_name=i.item_code
				item_doc=frappe.get_doc("Item",i.item_code)
				item_list=item_name.split("-")
				dics={}
				dics['item_group']="Kit"
				dics['doctype']="Item"
				if "BP" in item_list and "MEMB" in item_list and "HE" in item_list:
					atts=[{"attribute":"kit","attribute_value":"Fabrik with block print"},
						{"attribute":"kit","attribute_value":"Fabrik with print and machine embroidery"},
						{"attribute":"kit","attribute_value":"Fabrik with Print and Mchine Emb and Hand work"}]
					kits=["K1","K2","K3"]
					for i in len(kits):
						dics['item_name']=i.item_code+"-"+kits[i]
						dics['project']=name
						dics['variant_of']=item_doc.variant_of
						dics['attributes']=[atts[i]]
						item=frappe.get_doc(dics)
						item.insert()

				if  "BP" in  item_list and  "MEMB" in item_list and "HE" not in item_list:
					atts=[{"attribute":"kit","attribute_value":"Fabrik with print and machine embroidery"},
						{"attribute":"kit","attribute_value":"Fabrik with block print"}]
					kits=["K2","K1"]
					for i in len(kits):
						dics['item_name']=i.item_code+"-"+kits[i]
						dics['project']=name
						dics['variant_of']=item_doc.variant_of
						dics['attributes']=[atts[i]]
						item=frappe.get_doc(dics)
						item.insert()
		return 1






@frappe.whitelist()
def create_coll_pro(s_doc=None):
	if s_doc==None:
		return
	old_doc=frappe.get_doc("Project",s_doc)
	all_item=[]
	itms=frappe.db.sql("""select item_code from `tabItem` where project="{}"  """.format(old_doc.name),as_dict=1)


	if len(itms)!=0:
		for i in itms:
			all_item.append(i['item_code'])

	frappe.logger("my").debug(f"att_to_add.sss... {all_item}")
	doc_dict={"doctype":"Project","naming_series":"PROJ-COLL-.####","project_template":old_doc.project_template,"project_name":old_doc.project_name+"-Coll","old_project":old_doc.name}
	#doc_dict={"doctype":"Project","naming_series":"Test-COLL-.####","project_template":old_doc.project_template,"project_name":old_doc.project_name+"-Coll","old_project":old_doc.name}
	coll=frappe.get_doc(doc_dict)
	for i in  old_doc.project_item_attribute:
		row=coll.append('project_item_attribute', {})
		row.attribute=i.attribute
		row.attribute_values=i.attribute_values


	for i in old_doc.project_silhoutte:
		row=coll.append('project_silhoutte', {})
		row.silhoutte=i.silhoutte
		row.suggested_fabric=i.suggested_fabric
		#row.buttons_and_trims=i.buttons_and_trims


	if old_doc.image:
		coll.set("image",old_doc.image)
	coll.set("stop_automate",1)
	coll.insert()
	frappe.logger("my").debug(f"attsss.... {coll}")

	if all_item:
		for i in  all_item:
			frappe.logger("my").debug(f"att_to_aaaaadd.... {coll.name}")
			itm=frappe.get_doc("Item",i)
			#itm.set("project",coll.name)
			#itm.save()
			itm.db_set("project",coll.name, update_modified=False)
		#frappe.db.sql(""" update `tabItem`   set project="{}"  where item_code="{}"  """.format(coll.name,i))
		#frappe.logger("my").debug(f"att_to_addwwwwww... {query}")
		#frappe.db.sql(query)
	#frappe.db.commit()
	frappe.reload_doctype("Project")




@frappe.whitelist()
def changed_pro(doc,method):
	all_item=[]
#	if doc.old_project:
#		for i in  doc.project_item:
#			all_item.append(str(i.item_code))
#
		#for  i in  doc.project_attribute:all_item.append(str(i.item_code))

		#for i in all_item:
		#	frappe.logger("my").debug(f"atqqqqqqq.... {}")
		#	frappe.db.sql(""" update `tabItem`   set project="{}"  where project="{}"  """.format(doc.name,doc.old_project))

		#frappe.db.commit()


@frappe.whitelist()
def fetch_all_item_project(s_doc=None,old_pro=None):
	frappe.db.sql("""update  `tabItem` set item_group="Sample"    where item_group="Template" and variant_of is not null   """)
	frappe.db.sql("""Update `tabItem` set item_group='Ready Stock'   where name like '%-RTW%' and variant_of is not null  """)
	frappe.db.sql("""Update `tabItem` set item_group='Sample'   where name like '%-SMPL%' and variant_of is not null  """)
	frappe.db.sql("""Update `tabItem` set item_group='Prototype'   where name like '%-PRSMPL%' and variant_of is not null  """)
	frappe.db.sql("""Update `tabItem` set item_group='PP Sample'   where name like '%-PPSMPL%' and variant_of is not null  """)

	frappe.db.commit()
	
	if s_doc:
		pro=frappe.get_doc("Project",s_doc)
		sum_items=frappe.db.sql("""select count(name) as name from `tabItem` where project='{}'  """.format(s_doc),as_dict=1)
		if len(sum_items)!=0:
			if sum_items[0]['name']>300:
				frappe.msgprint("Please  wait for 5 minute,Updating")
				frappe.enqueue('navya.api_folder.py.project.fetch_all_item_project_enq',queue='long',s_doc=pro.name,timeout=3000,is_async=True)
				return




		pro.custom_rtw_pending=[]
		pro.custom_sample_pending=[]
		pro.custom_mkit=[]
		pro.custom_customize=[]
		if len(pro.re_order)!=0:
			exists_re=[]
			nots=[]
			for h in pro.re_order:
				if frappe.db.exists("item",h.item_code):
					exists_re.append(h.item_code)
				else:
					nots.append('aa')
			if nots:
				pro.re_order=[]
				for qai in exists_re:
					row = pro.append("re_order", {})
					row.item_code=qai

		all_item=[]
		items=frappe.db.sql("""select *   from `tabItem` where project='{}'  """.format(s_doc),as_dict=1)

		if len(items)!=0:
			
			frappe.logger("my").debug(f"pppminea {items}")
			pro.set('project_attribute',[])
			pro.set('project_item',[])
			pro.set('project_enabled',[])
			pro.set('item_ready',[])
			pro.set('item_customises',[])
			pro.set('custom_sample_pending',[])
			pro.set('custom_rtw_pending',[])
			pro.set('custom_mkit',[])
			pro.set('custom_customize',[])
			pro.set('custom_bpk',[])
			pro.set('custom_prototype_sample',[])
			pro.set('custom_bpk_pending',[])
			pro.set('custom_dpk',[])
			pro.set('custom_dpk_pending',[])
			pro.set('custom_hek',[])
			pro.set('custom_hek_pending',[])
			pro.set('custom_pp_sample',[])

			for i in  items:
				item_split=i['name'].split("-")
				itemdoc_n=frappe.get_doc("Item",i['name'])
				#pro.custom_rtw_pending=[]
				#pro.custom_sample_pending=[]

				wmrqty=frappe.db.sql("""select sum(qty-produced_qty) as total from `tabWork Order` where docstatus=1 and production_item='{}'  """.format(itemdoc_n.name),as_dict=1)
				wmrqty_w=frappe.db.sql("""select sum(qty) as total from `tabWork Order` where docstatus=1 and production_item='{}'  """.format(itemdoc_n.name),as_dict=1)
				wmrqty_mn=frappe.db.sql("""select sum(produced_qty) as total from `tabWork Order` where docstatus=1 and production_item='{}'  """.format(itemdoc_n.name),as_dict=1)
				if wmrqty:
					if wmrqty[0]['total']!=None:
						if wmrqty[0]['total']>0:
							if itemdoc_n.item_group=="Sample":
								row = pro.append("custom_sample_pending", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
							if itemdoc_n.item_group=="Ready Stock":
								row = pro.append("custom_rtw_pending", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
								
								
							if itemdoc_n.item_group in ["M kit","DPK","HEK","BPK"]:
								row = pro.append("custom_mkit", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
								
							if itemdoc_n.item_group=="Customise":
								row = pro.append("custom_customize", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
							
							


				if "RTW" in item_split:
					item_docs=frappe.get_doc("Item",i['name'])
					if item_docs.item_group!="Ready Stock" and item_docs.variant_of:
						item_docs.db_set("item_group","Ready Stock", update_modified=False)
						frappe.db.commit()
						
				if "SMPL" in item_split:
					item_docs=frappe.get_doc("Item",i['name'])
					if item_docs.item_group!="Sample" and item_docs.variant_of:
						item_docs.db_set("item_group","Sample", update_modified=False)
						frappe.db.commit()

				
				if "CTM" in item_split:
					item_docs=frappe.get_doc("Item",i['name'])
					if item_docs.item_group!="Customise":
						item_docs.db_set("item_group","Customise", update_modified=False)
						frappe.db.commit()




				wo_list=[]
				ip_list=[]
				bom_list=[]
				wqty=frappe.db.sql("""select sum(qty) as wqty from `tabWork Order` where production_item='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where item_code='{}'  """.format(i['item_code']),as_dict=1)
				poi=frappe.db.sql("""select sum(qty) as qty from `tabPurchase Order Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				pri=frappe.db.sql("""select sum(qty) as qty from `tabPurchase Receipt Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)

				bm=frappe.db.sql("""select name from `tabBOM` where item='{}' and docstatus=1  """.format(i['item_code']),as_dict=1)
				wo=frappe.db.sql("""select name from `tabWork Order` where production_item='{}' and docstatus!=2  """.format(i['item_code']),as_dict=1)
				mqty=frappe.db.sql(""" select sum(qty) as qty  from `tabStock Entry Detail` where  docstatus=1 and item_code='{}' and parent in (select name from `tabStock Entry`  where docstatus=1 and stock_entry_type='Manufacture'  )  """.format(i['item_code']),as_dict=1)
				nstock=get_data(item_code=i['item_code'])
				psub=frappe.db.sql("""select DISTINCT parent  from `tabPurchase Order Item` where fg_parent='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				prsub=frappe.db.sql("""select DISTINCT parent  from `tabPurchase Receipt Item` where fg_parent='{}' and docstatus=1  """.format(i['item_code']),as_dict=1)
				ntstock=[0]
				prtqty=[0]
				potqty=[0]
				#subcontacting orders
				get_sr=frappe.db.sql("""select sum(qty) as qty from `tabSubcontracting Receipt Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				get_sub_orders=frappe.db.sql("""select sum(qty) as qty from `tabSubcontracting Order Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				if psub:
					for op  in  psub:
						podoc12=frappe.get_doc("Purchase Order",op['parent'])
						for pm1 in podoc12.items:
							if i['item_code']==pm1.fg_parent:
								potqty.append(pm1.qty)

				if prsub:
					for opr  in  prsub:
						prdoc12=frappe.get_doc("Purchase Receipt",opr['parent'])
						for pm in prdoc12.items:
							if i['item_code']==pm.fg_parent:
								prtqty.append(pm.qty)



				if nstock:
					for ns in nstock:
						if ns['actual_qty']>0:
							ntstock.append(int(ns['actual_qty']))
				if ip:
					if ip[0]['price_list_rate']!=None:
						ip_list.append(ip[0]['price_list_rate'])


				if bm:
					if bm[0]['name']!=None:
						bom_list.append('10')
				
						
				if wo:
					wo_list.append("yes")
				if i['has_variants']==1:
					frappe.logger("my").debug(f"pppminea 22")
					row = pro.append('project_item', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					if ip_list:
						row.item_price=ip_list[0]
					else:
						row.item_price=0.0
						
						
					if wo_list:
						row.work_order=1
						
					if bom_list:
						row.bom=1
					
					

				elif  i['has_variants']==0 and i['variant_of']!=None:
					if i['item_group']=="Sample":
						
						row = pro.append('project_attribute', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
						else:
							row.work_order=0
						
						if wqty:
							row.wqty=wqty[0]['wqty']
						else:
							row.wqty=0

						if mqty:
							row.custom_mnqty=mqty[0]['qty']
						else:
							row.mnqty=0
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						
							
						
							
						if prtqty:
							row.prqty=0
							row.prqty=sum(prtqty)
						else:
							row.prqty=0
						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.poqty=0
							
							
						if bom_list:
							row.bom=1
						else:
							row.bom=0
							
						if i['custom_title']:
							split_title=i['custom_title'].split(":")
							split_1=split_title[-1]
							row.size=split_1

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']



				elif  i['has_variants']==0 and i['variant_of']==None:
					frappe.logger("my").debug(f"pppminea11 ")
					split_kit=i['name'].split("-")
					if "k" in split_kit:
						row = pro.append('project_enabled', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']
					
					if "DPK" in split_kit:
						row = pro.append('custom_dpk', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']
					

					if "BPK" in split_kit:
						row = pro.append('custom_bpk', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']
					

					if "HEK" in split_kit:
						row = pro.append('custom_hek', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']




					
					
				if  i['has_variants']==0 and i['item_group']=="Ready Stock":
					frappe.logger("my").debug(f"pppminea11 ")
					row = pro.append('item_ready', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
					if wqty:
						row.wqty=wqty[0]['wqty']
					else:
						row.wqty=0

					if mqty:
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
					if potqty:
						row.po_qty=0
						row.po_qty=sum(potqty)
					else:
						row.po_qty=0						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0

					if prtqty:
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
						
					if i['custom_title']:
						split_title=i['custom_title'].split(":")
						split_1=split_title[-1]
						row.size=split_1
						
						
					if get_sub_orders:
						row.subqty=get_sub_orders[0]['qty']
						
						
					if get_sr:
						row.srqty=get_sr[0]['qty']


					
					
				if  i['has_variants']==0 and i['item_group']=="Customise":
					frappe.logger("my").debug(f"pppminea11 ")
					row = pro.append('item_customises', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
						
					if wo_list:
						row.work_o=1
					else:
						row.work_o=0
						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0
						
						
					
					if mqty:
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
						
							
					if potqty:
						row.po_qty=0
						row.po_qty=sum(potqty)
					else:
						row.poqty=0
					if prtqty:
						row.prqty=0
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
						
					if i['custom_title']:
						split_title=i['custom_title'].split(":")
						split_1=split_title[-1]
						row.size=split_1
					
					if wqty:
						row.wqtys=wqty[0]['wqty']
					

				

				if  i['has_variants']==0 and i['item_group']=="Sample Exhibition":
					frappe.logger("my").debug(f"pppminea11 ")
					row = pro.append('exhibition_sample', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
						
					if bom_list:
						row.bom=1
						
					if poi:
						row.po_qty=poi[0]['qty']
						
					if pri:
						row.prqty=pri[0]['qty']
					
						
						
					if i['custom_title']:
						split_title=i['custom_title'].split(":")
						split_1=split_title[-1]
						row.size=split_1
						
				if  i['has_variants']==0 and i['item_group']=="Prototype":
					row = pro.append('custom_prototype_sample', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
					if wqty:
						row.woqty=0
						row.woqty=wqty[0]['wqty']
					else:
						row.woqty=0

					if mqty:
						row.mnqty=0
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
					if potqty:
						row.poqty=0
						row.poqty=sum(potqty)
					else:
						row.poqty=0						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0

					if prtqty:
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
				
				if  i['has_variants']==0 and i['item_group']=="PP Sample":
					row = pro.append('custom_pp_sample', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
					if wqty:
						row.woqty=0
						row.woqty=wqty[0]['wqty']
					else:
						row.woqty=0

					if mqty:
						row.mnqty=0
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
					if potqty:
						row.poqty=0
						row.poqty=sum(potqty)
					else:
						row.poqty=0						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0

					if prtqty:
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
				
						
					





		#for i in  pro.project_item_attribute:
		#	i.db_set("attribute_values",None, update_modified=False)

		#new code for pending qty

		pro.save()
		frappe.reload_doctype("Project")
		frappe.msgprint("Updated Items")




@frappe.whitelist()
def fetch_all_item_project_enq(s_doc=None,commit=0):
	frappe.db.sql("""update  `tabItem` set item_group="Sample"    where item_group="Template" and variant_of is not null   """)
	frappe.db.sql("""Update `tabItem` set item_group='Ready Stock'   where name like '%-RTW%' and variant_of is not null  """)
	frappe.db.sql("""Update `tabItem` set item_group='Sample'   where name like '%-SMPL%' and variant_of is not null  """)
	frappe.db.sql("""Update `tabItem` set item_group='Prototype'   where name like '%-PRSMPL%' and variant_of is not null  """)
	frappe.db.sql("""Update `tabItem` set item_group='PP Sample'   where name like '%-PPSMPL%' and variant_of is not null  """)

	frappe.db.commit()
	
	if s_doc:
		pro=frappe.get_doc("Project",s_doc)
		pro.custom_rtw_pending=[]
		pro.custom_sample_pending=[]
		pro.custom_mkit=[]
		pro.custom_customize=[]
		if len(pro.re_order)!=0:
			exists_re=[]
			nots=[]
			for h in pro.re_order:
				if frappe.db.exists("item",h.item_code):
					exists_re.append(h.item_code)
				else:
					nots.append('aa')
			if nots:
				pro.re_order=[]
				for qai in exists_re:
					row = pro.append("re_order", {})
					row.item_code=qai

		all_item=[]
		items=frappe.db.sql("""select *   from `tabItem` where project='{}'  """.format(s_doc),as_dict=1)

		if len(items)!=0:
			
			frappe.logger("my").debug(f"pppminea {items}")
			pro.set('project_attribute',[])
			pro.set('project_item',[])
			pro.set('project_enabled',[])
			pro.set('item_ready',[])
			pro.set('item_customises',[])
			pro.set('custom_sample_pending',[])
			pro.set('custom_rtw_pending',[])
			pro.set('custom_mkit',[])
			pro.set('custom_customize',[])
			pro.set('custom_bpk',[])
			pro.set('custom_prototype_sample',[])
			pro.set('custom_bpk_pending',[])
			pro.set('custom_dpk',[])
			pro.set('custom_dpk_pending',[])
			pro.set('custom_hek',[])
			pro.set('custom_hek_pending',[])
			pro.set('custom_pp_sample',[])

			for i in  items:
				item_split=i['name'].split("-")
				itemdoc_n=frappe.get_doc("Item",i['name'])
				#pro.custom_rtw_pending=[]
				#pro.custom_sample_pending=[]

				wmrqty=frappe.db.sql("""select sum(qty-produced_qty) as total from `tabWork Order` where docstatus=1 and production_item='{}'  """.format(itemdoc_n.name),as_dict=1)
				wmrqty_w=frappe.db.sql("""select sum(qty) as total from `tabWork Order` where docstatus=1 and production_item='{}'  """.format(itemdoc_n.name),as_dict=1)
				wmrqty_mn=frappe.db.sql("""select sum(produced_qty) as total from `tabWork Order` where docstatus=1 and production_item='{}'  """.format(itemdoc_n.name),as_dict=1)
				if wmrqty:
					if wmrqty[0]['total']!=None:
						if wmrqty[0]['total']>0:
							if itemdoc_n.item_group=="Sample":
								row = pro.append("custom_sample_pending", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
							if itemdoc_n.item_group=="Ready Stock":
								row = pro.append("custom_rtw_pending", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
								
								
							if itemdoc_n.item_group in  ["M kit","DPK","HEK","BPK"]:
								row = pro.append("custom_mkit", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
								
							if itemdoc_n.item_group=="Customise":
								row = pro.append("custom_customize", {})
								row.item=i['name']
								row.mnqty=wmrqty[0]['total']
								row.wqty=wmrqty_w[0]['total']
								row.mn_qtyw=wmrqty_mn[0]['total']
							
							


				if "RTW" in item_split:
					item_docs=frappe.get_doc("Item",i['name'])
					if item_docs.item_group!="Ready Stock" and item_docs.variant_of:
						item_docs.db_set("item_group","Ready Stock", update_modified=False)
						frappe.db.commit()
						
				if "SMPL" in item_split:
					item_docs=frappe.get_doc("Item",i['name'])
					if item_docs.item_group!="Sample" and item_docs.variant_of:
						item_docs.db_set("item_group","Sample", update_modified=False)
						frappe.db.commit()

				
				if "CTM" in item_split:
					item_docs=frappe.get_doc("Item",i['name'])
					if item_docs.item_group!="Customise":
						item_docs.db_set("item_group","Customise", update_modified=False)
						frappe.db.commit()




				wo_list=[]
				ip_list=[]
				bom_list=[]
				wqty=frappe.db.sql("""select sum(qty) as wqty from `tabWork Order` where production_item='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where item_code='{}'  """.format(i['item_code']),as_dict=1)
				poi=frappe.db.sql("""select sum(qty) as qty from `tabPurchase Order Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				pri=frappe.db.sql("""select sum(qty) as qty from `tabPurchase Receipt Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)

				bm=frappe.db.sql("""select name from `tabBOM` where item='{}' and docstatus=1  """.format(i['item_code']),as_dict=1)
				wo=frappe.db.sql("""select name from `tabWork Order` where production_item='{}' and docstatus!=2  """.format(i['item_code']),as_dict=1)
				mqty=frappe.db.sql(""" select sum(qty) as qty  from `tabStock Entry Detail` where  docstatus=1 and item_code='{}' and parent in (select name from `tabStock Entry`  where docstatus=1 and stock_entry_type='Manufacture'  )  """.format(i['item_code']),as_dict=1)
				nstock=get_data(item_code=i['item_code'])
				psub=frappe.db.sql("""select DISTINCT parent  from `tabPurchase Order Item` where fg_parent='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				prsub=frappe.db.sql("""select DISTINCT parent  from `tabPurchase Receipt Item` where fg_parent='{}' and docstatus=1  """.format(i['item_code']),as_dict=1)
				ntstock=[0]
				prtqty=[0]
				potqty=[0]
				#subcontacting orders
				get_sr=frappe.db.sql("""select sum(qty) as qty from `tabSubcontracting Receipt Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				get_sub_orders=frappe.db.sql("""select sum(qty) as qty from `tabSubcontracting Order Item` where item_code='{}' and docstatus=1 """.format(i['item_code']),as_dict=1)
				if psub:
					for op  in  psub:
						podoc12=frappe.get_doc("Purchase Order",op['parent'])
						for pm1 in podoc12.items:
							if i['item_code']==pm1.fg_parent:
								potqty.append(pm1.qty)

				if prsub:
					for opr  in  prsub:
						prdoc12=frappe.get_doc("Purchase Receipt",opr['parent'])
						for pm in prdoc12.items:
							if i['item_code']==pm.fg_parent:
								prtqty.append(pm.qty)



				if nstock:
					for ns in nstock:
						if ns['actual_qty']>0:
							ntstock.append(int(ns['actual_qty']))
				if ip:
					if ip[0]['price_list_rate']!=None:
						ip_list.append(ip[0]['price_list_rate'])


				if bm:
					if bm[0]['name']!=None:
						bom_list.append('10')
				
						
				if wo:
					wo_list.append("yes")
				if i['has_variants']==1 and i['variant_of']==None:
					frappe.logger("my").debug(f"pppminea 22")
					row = pro.append('project_item', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					if ip_list:
						row.item_price=ip_list[0]
					else:
						row.item_price=0.0
						
						
					if wo_list:
						row.work_order=1
						
					if bom_list:
						row.bom=1
					
					

				elif  i['has_variants']==0 and i['variant_of']!=None:
					if i['item_group']=="Sample":
						
						row = pro.append('project_attribute', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
						else:
							row.work_order=0
						
						if wqty:
							row.wqty=wqty[0]['wqty']
						else:
							row.wqty=0

						if mqty:
							row.custom_mnqty=mqty[0]['qty']
						else:
							row.mnqty=0
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						
							
						
							
						if prtqty:
							row.prqty=0
							row.prqty=sum(prtqty)
						else:
							row.prqty=0
						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.poqty=0
							
							
						if bom_list:
							row.bom=1
						else:
							row.bom=0
							
						if i['custom_title']:
							split_title=i['custom_title'].split(":")
							split_1=split_title[-1]
							row.size=split_1

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']



				elif  i['has_variants']==0 and i['variant_of']==None:
					frappe.logger("my").debug(f"pppminea11 ")
					split_kit=i['name'].split("-")
					if "k" in split_kit:
						row = pro.append('project_enabled', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']
					
					if "DPK" in split_kit:
						row = pro.append('custom_dpk', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']
					

					if "BPK" in split_kit:
						row = pro.append('custom_bpk', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']
					

					if "HEK" in split_kit:
						row = pro.append('custom_hek', {})
						row.item_code=i['name']
						row.qty=1
						row.uom=i['stock_uom']
						row.rate=1
						row.net_stock_value=i['net_stock_value']
						if ip_list:
							row.item_price=ip_list[0]
						else:
							row.item_price=0.0
							
						if wo_list:
							row.work_order=1
							
						if bom_list:
							row.bom=1
							
							
						if wqty:
							row.wqty=wqty[0]['wqty']
						if mqty:
							row.mnqty=mqty[0]['qty']
						if ntstock:
							row.net_stock_value=sum(ntstock)
						else:
							row.net_stock_value=0
						if prtqty:
							row.prqty=sum(prtqty)
						else:
							row.prqty=0

						if potqty:
							row.po_qty=0
							row.po_qty=sum(potqty)
						else:
							row.po_qty=0
						

						if get_sub_orders:
							row.custom_subqty=get_sub_orders[0]['qty']
							
						if get_sr:
							row.custom_srqty=get_sr[0]['qty']

							
						if mqty:
							row.custom_mnqty=mqty[0]['qty']




					
					
				if  i['has_variants']==0 and i['item_group']=="Ready Stock":
					frappe.logger("my").debug(f"pppminea11 ")
					row = pro.append('item_ready', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
					if wqty:
						row.wqty=wqty[0]['wqty']
					else:
						row.wqty=0

					if mqty:
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
					if potqty:
						row.po_qty=0
						row.po_qty=sum(potqty)
					else:
						row.po_qty=0						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0

					if prtqty:
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
						
					if i['custom_title']:
						split_title=i['custom_title'].split(":")
						split_1=split_title[-1]
						row.size=split_1
						
						
					if get_sub_orders:
						row.subqty=get_sub_orders[0]['qty']
						
						
					if get_sr:
						row.srqty=get_sr[0]['qty']


					
					
				if  i['has_variants']==0 and i['item_group']=="Customise":
					frappe.logger("my").debug(f"pppminea11 ")
					row = pro.append('item_customises', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
						
					if wo_list:
						row.work_o=1
					else:
						row.work_o=0
						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0
						
						
					
					if mqty:
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
						
							
					if potqty:
						row.po_qty=0
						row.po_qty=sum(potqty)
					else:
						row.poqty=0
					if prtqty:
						row.prqty=0
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
						
					if i['custom_title']:
						split_title=i['custom_title'].split(":")
						split_1=split_title[-1]
						row.size=split_1
					
					if wqty:
						row.wqtys=wqty[0]['wqty']
					

				

				if  i['has_variants']==0 and i['item_group']=="Sample Exhibition":
					frappe.logger("my").debug(f"pppminea11 ")
					row = pro.append('exhibition_sample', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
						
					if bom_list:
						row.bom=1
						
					if poi:
						row.po_qty=poi[0]['qty']
						
					if pri:
						row.prqty=pri[0]['qty']
					
						
						
					if i['custom_title']:
						split_title=i['custom_title'].split(":")
						split_1=split_title[-1]
						row.size=split_1
						
				if  i['has_variants']==0 and i['item_group']=="Prototype":
					row = pro.append('custom_prototype_sample', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
					if wqty:
						row.woqty=0
						row.woqty=wqty[0]['wqty']
					else:
						row.woqty=0

					if mqty:
						row.mnqty=0
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
					if potqty:
						row.poqty=0
						row.poqty=sum(potqty)
					else:
						row.poqty=0						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0

					if prtqty:
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
				
				if  i['has_variants']==0 and i['item_group']=="PP Sample":
					row = pro.append('custom_pp_sample', {})
					row.item_code=i['name']
					row.qty=1
					row.uom=i['stock_uom']
					row.rate=1
					row.net_stock_value=i['net_stock_value']
					if ip_list:
						row.item_price=ip_list[0]
						
					else:
						row.item_price=0.0
						
					if wo_list:
						row.work_order=1
						
					if wqty:
						row.woqty=0
						row.woqty=wqty[0]['wqty']
					else:
						row.woqty=0

					if mqty:
						row.mnqty=0
						row.mnqty=mqty[0]['qty']
					else:
						row.mnqty=0
					if ntstock:
						row.net_stock_value=sum(ntstock)
					else:
						row.net_stock_value=0
					if potqty:
						row.poqty=0
						row.poqty=sum(potqty)
					else:
						row.poqty=0						
						
						
					if bom_list:
						row.bom=1
					else:
						row.bom=0

					if prtqty:
						row.prqty=sum(prtqty)
					else:
						row.prqty=0
				
						
					





		#for i in  pro.project_item_attribute:
		#	i.db_set("attribute_values",None, update_modified=False)

		#new code for pending qty

		pro.save()
		frappe.db.commit()
		print(pro.name)
		if commit==0:
			frappe.reload_doctype("Project")
			frappe.msgprint("Updated Items")




		



@frappe.whitelist()
def fetch_attribute(att=None):
	data=[]
	if att:
		atts=frappe.db.sql("""select attribute_value from `tabItem Attribute Value` where parent="{}"  """.format(att),as_dict=1)
		if len(atts)!=0:
			for i in atts:
				data.append(i['attribute_value'])

	return data





#dialog silvit project
@frappe.whitelist()
def create_variant_add_silvit(doc,method):
	#frappe.throw('aaa')

	if doc.get("__islocal"):
		return

	old_docs=doc.get_doc_before_save()
	old=[]
	new=[]
	a=1
	if a==1:
		for i in  old_docs.project_silhoutte:
			old.append(i.silhoutte)
		for i in doc.project_silhoutte:
			new.append(i.silhoutte)


		old=set(old)
		new=set(new)
		new_list=list(new-old)
		print(new_list,22222222)
		if new_list:
			doc=frappe.get_doc('Project',doc.name)
			template_dict=[]
			variant_dict=[]
			for i in new_list:
				p_name=doc.project_name.split(" ")
				get_no=frappe.db.sql(""" select silhouette_no from `tabSilhouette`  where name="{}" """.format(i),as_dict=1)
				p_name.insert(1,"-"+get_no[0]['silhouette_no'])
				project_name_doc=" ".join(p_name)
				item = frappe.get_doc({
					'doctype': 'Item',
					'item_code':project_name_doc+"-"+i,
					'item_group':"Template",
					"has_variants":1,
                    "project":doc.name,
                    "is_sub_contracted_item":1,
					"automate":1,
			})
				b=[]
				for  e in  doc.project_item_attribute:
					if e.attribute not in b:
						if e.attribute:
							b.append(e.attribute)

				print(item.as_json(),422)
				print(b,423)
				if b and "Item Group" in b:
					if b[-1]!="Item Group":
						b.remove("Item Group")
						b.append("Item Group")

				for qw in b:
					row=item.append('attributes', {})
					row.attribute=qw
				item.insert()
				item.attributes=[]
				# for qw in b:
				# 	row=item.append('attributes', {})
				# 	row.attribute=qw
				#item.save()


				if item:
					#template_dict.append({"item_code":item.name,"qty":1,"uom":"Meter","rate":1})
					multiple_variant={}


					for i in doc.project_item_attribute:
						if i.attribute_values!=None:
							multiple_variant[i.attribute]=i.attribute_values.split(',')

					m_str=json.dumps(multiple_variant)
					print(m_str,437)
					#create_multiple_variants_custom(item.name,m_str)






@frappe.whitelist()
def copy_attribute_child(doc,method):
	if doc.project_item_attribute:
		for i in doc.project_item_attribute:
			if i.attribute_values!=None:
				if i.created_attribute!=None:
					old_att=i.created_attribute
					old_b_1=old_att.split(",")
					old_b_2=list(set(old_b_1))
					old_b_3=i.attribute_values
					old_b_4=old_b_3.split(",")
					old_b_5=list(set(old_b_4))
					old_b_6=old_b_2+old_b_5
					old_b_7=list(set(old_b_6))
					old_b_8=",".join(old_b_7)
					frappe.logger("my").debug(f"old_b_8... {old_b_8}")
					frappe.logger("my").debug(f"old_b_7... {old_b_7}")
					frappe.logger("my").debug(f"old_b_3... {old_b_3}")
					frappe.logger("my").debug(f"old_b_1... {old_b_1}")
					#frappe.logger("my").debug(f"aaaausqqjhhhhs... {old_atts}")
					i.db_set("created_attribute",old_b_8, update_modified=False)
					#i.db_set("attribute_values",None, update_modified=False)
				elif i.created_attribute==None:
					i.db_set("created_attribute",i.attribute_values, update_modified=False)
					#i.db_set("attribute_values",None, update_modified=False)







@frappe.whitelist(allow_guest=True)
def enabled_items(doc,method):
	if doc.item_code and doc.has_variants:
		kits=doc.item_code
		parent_doc=frappe.get_doc("Item",doc.variant_of)
		d={'doctype':"Item","kit_item":1,"is_sub_contracted_item":1,"item_group":"M kit","stock_uom":"Nos","item_code":doc.item_code+"-k","image":doc.image}
		if parent_doc.project:
			d['project']=parent_doc.project
		
		d['item_code']=doc.item_name
		n=frappe.get_doc(d)
		old=kits+"-k"
		e=frappe.db.sql("""select name from `tabItem` where  parent_item="{}"   """.format(kits),as_dict=1)
		if len(e)==0 and not frappe.db.exists("Item",old) :
			n.save(ignore_permissions=True)
			if frappe.db.exists("Item",kits):
				doc_item=frappe.get_doc("Item",kits)
				n.db_set("parent_item",doc_item.item_code, update_modified=False)
				if doc_item.project:
					n.db_set("project",doc_item.project, update_modified=False)
			

@frappe.whitelist(allow_guest=True)
def add_attributes_temp(doc,method):
	old_doc=doc.get_doc_before_save()
	if old_doc!=None and doc.project_item_attribute!=None:
		print(503)
		if old_doc.project_item_attribute!=None:
			print(505)
			if len(old_doc.project_item_attribute)!=len(doc.project_item_attribute):
				print(507)
				for  item_attribute in  doc.project_item_attribute:

					for item in doc.project_item:
						get_data=frappe.db.sql("""select parent from `tabItem Variant Attribute` where attribute="{}" and parenttype="Item" and parent="{}"  """.format(item_attribute.attribute,item.item_code),as_dict=1)
						if len(get_data)==0:
							print(2111)

							item_doc=frappe.get_doc("Item",item.item_code)
							row=item_doc.append('attributes', {})
							frappe.logger().debug(f"hyyyyyyyyyy {item_attribute.attribute}")
							row.attribute=item_attribute.attribute
							item_doc.save(ignore_permissions=True)




def create_multiple_variants_custom(item, args):
	count = 0
	if isinstance(args, str):
		args = json.loads(args)


	args_set = generate_keyed_value_combinations(args)

	for attribute_values in args_set:
		if not get_variant(item, args=attribute_values):
			variant = create_variant(item, attribute_values)
			u=variant.uoms
			if variant.uoms:
				variant.uoms=[u[0]]
			dup=[]
			atts=[]
			for m in variant.attributes:
				if m.attribute not in dup:
					atts.append(m)
					dup.append(m.attribute)
			variant.attributes=atts
			if variant.item_defaults:
				vt=variant.item_defaults
				variant.item_defaults=[vt[0]]

			remove_duplicate(variant.item_code)
			variant.save(ignore_permissions=True)
			count += 1

	return count



@frappe.whitelist()
def remove_duplicate(item=None):
	if item==None:
		return

	if not frappe.db.exists("Item",item):
		return

	doc=frappe.get_doc("Item",item)
	if doc.variant_of:
		c=[]
		u=[]
		a=[]
		uoms_doc=doc.uoms
		doc.uoms=[]

		item_defaults_doc=doc.item_defaults
		doc.item_defaults=[]
		attributes_doc=doc.attributes
		doc.attributes=[]
		for i in uoms_doc:
			if i.uom not in u:
				row=doc.append("uoms",{})
				row.uom=i.uom
				row.conversion_factor=i.conversion_factor
				u.append(i.uom)
		for i in item_defaults_doc:
			if i.company not in c:
				row=doc.append("item_defaults",{})
				row.company=i.company
				row.default_warehouse=i.default_warehouse
				c.append(i.company)
		if doc.variant_of:
			for i in attributes_doc:
				if i.attribute not in a:
					row=doc.append("attributes",{})
					row.attribute=i.attribute
					row.attribute_value=i.attribute_value
					a.append(i.attribute)



@frappe.whitelist(allow_guest=True)
def enabled_items_kit(doc,method):
	if not doc.get("__islocal"):
		if doc.item_code and doc.has_variants:
			kit_items=doc.item_code
			split_item=doc.item_code.split("-")
			d={'doctype':"Item","kit_item":1,"is_sub_contracted_item":1,"item_group":"M kit","stock_uom":"Nos","item_code":doc.item_code+"-k","image":doc.image}
			d['item_name']=doc.item_name
			
			if "DPK" in split_item:
				d['item_group']="DPK"
			
			if "HEK" in split_item:
				d['item_group']="HEK"
			
			if "BPK" in split_item:
				d['item_group']="BPK"

			
			n=frappe.get_doc(d)
			old=kit_items+"-k"
			e=frappe.db.sql("""select name from `tabItem` where  kit_for='{}'   """.format(kit_items),as_dict=1)
			if len(e)==0 and not frappe.db.exists("Item",old):
				n.save(ignore_permissions=True)
				if frappe.db.exists("Item",kit_items):
					doc_item=frappe.get_doc("Item",kit_items)
					n.db_set("parent_item",doc_item.item_code, update_modified=False)
					if doc_item.project:
						n.db_set("project",doc_item.project, update_modified=False)





@frappe.whitelist(allow_guest=True)
def make_kit_for_item(name=None):
	if not name:
		return
	
	doc=frappe.get_doc("Item",name)
	if doc.item_code and doc.variant_of:
		kits=doc.item_code
		parent_doc=frappe.get_doc("Item",doc.variant_of)
		split_name=doc.item_code.split("-")
		d={'doctype':"Item","kit_item":1,"is_sub_contracted_item":1,"item_group":"M kit","stock_uom":"Nos","item_code":doc.item_code+"-k","image":doc.image}
		d['item_name']=doc.item_name
		if "DPK" in split_name:
			d['item_group']="DPK"
			
		if "HEK" in split_name:
			d['item_group']="HEK"
		
		if "BPK" in split_name:
			d['item_group']="BPK"

		if parent_doc.project:
			d['project']=parent_doc.project
		n=frappe.get_doc(d)
		old=kits+"-k"
		e=frappe.db.sql("""select name from `tabItem` where  kit_for="{}"   """.format(kits),as_dict=1)
		if len(e)==0 and not frappe.db.exists("Item",old) :
			n.insert(ignore_permissions=True)
			if frappe.db.exists("Item",kits):
				doc_item=frappe.get_doc("Item",kits)
				n.db_set("kit_for",doc_item.item_code, update_modified=False)
				if doc_item.project:
					n.db_set("project",doc_item.project, update_modified=False)
					
					
			frappe.msgprint("Kit created successfully")
		else:
			frappe.msgprint("Already exists")




#create custom variant for variants
@frappe.whitelist(allow_guest=True)
def make_custom_variants(items=None,custom=None):
	if not  items and not custom:
		return
	items=json.loads(items)
	custom=json.loads(custom)
	for i in items:
		doc_items=frappe.get_doc("Item",i)
		parent=doc_items.variant_of
		d={}
		for m in doc_items.attributes:
			d[m.attribute]=m.attribute_value

		ran=1
		for s in custom:
			ran=ran+1
			d['Custom']=s
			#d['Random']=ran
			print(d,777777777777777)
			#variants=create_variant(parent,d)
			variants=create_variant_custom(parent,d)
			if doc_items.project:
				variants.set("project",doc_items.project)
			variants.set("item_group","Customise")
			variants.save(ignore_permissions=True)
			frappe.msgprint("Item created successfully")




@frappe.whitelist(allow_guest=True)
def make_custom_variants_so(items=None,customer=None,order=None):
	customer_default=customer
	if order=="RTW":
		rtw=make_rtw_item_pro(items=items)
		print(rtw,9999)
		if rtw:
			if frappe.db.exists("Item",rtw):
				rtwdoc=frappe.get_doc("Item",rtw)
				item_dict={}
				item_dict['item_code']=rtwdoc.name
				item_dict['item_name']=rtwdoc.item_name
				item_dict['description']=rtwdoc.name
				item_dict['stock_uom']=rtwdoc.stock_uom
				fetch_prices=frappe.db.sql("""select name,price_list_rate from `tabItem Price` where item_code='{}'  """.format(rtwdoc.name),as_dict=1)
				if len(fetch_prices)==0:
					frappe.msgprint("Item Price is missing for this Item")
				if len(fetch_prices)!=0:
					item_dict['rate']=fetch_prices[0]['price_list_rate']
				else:
					item_dict['rate']=1
				return item_dict
		else:
			frappe.msgprint("Item Not Exists  ")

	if items and customer and order in ['Customize','Made To Measure']:
		if not frappe.db.exists("Item",items):
			return
		doc=frappe.get_doc("Item",items)
		if doc.item_group!="Sample" or not doc.variant_of:
			return
		new_code=doc.item_code
		new_name=doc.item_name
		customer_list=[]
		customer=customer.split(" ")
		if len(customer)==1:
			cus=customer[0][:1]
			customer_list.append(cus)
			
		if len(customer)>1:
			cus=customer[0][:1]+customer[1][:1]
			customer_list.append(cus)
			
		if not customer_list:
			frappe.msgprint("Not Found customer")
			return
			
			
		codes=doc.item_code
		codes_split=codes.split("-")
		code_split_no=codes_split[0].split(" ")
		get_digit=re.findall(r'\d+',codes)
		cutsom_name=re.findall("[a-zA-Z]+",codes)
		

		item_code_set=[]
		item_name_set=[]
		for i in cutsom_name:
			if i.isupper():
				item_code_set.append(i)
			else:
				item_name_set.append(i)
				
		combine_digit=[]
		if get_digit:
			if len(get_digit)>1:
				dg=get_digit[0]+get_digit[1]
				combine_digit.append(dg)
			if len(get_digit)==1:
				dg=get_digit[0]
				combine_digit.append(dg)
				
		item_code_join=str(combine_digit[0])+"-"+"-".join(item_code_set)
		join_name="".join(item_name_set).strip()
		first_name=re.sub(r"^\W+", "",join_name)
		first_name_item=re.sub(r"^\W+", "",first_name).strip()
		item_name_join=first_name_item
		d={"image":doc.image,'doctype':"Item","item_group":"Customise","project":doc.project ,"stock_uom":doc.stock_uom,"item_code":new_code+"-"+customer_list[0],"image":doc.image}
		d['item_name']=new_name+"-"+customer_default
		d['parent_item']=doc.item_code
		d['customise']=1
		if doc.variant_of:
			parent_doc=frappe.get_doc("Item",doc.variant_of)
			if parent_doc.project:
				d['project']=parent_doc.project
		# if item_name_join:
		# 	d['item_name']=item_name_join+"-"+customer_default
		# else:
		# 	d['item_name']=customer_default

		#d={'doctype':"Item","item_group":"Customise","project":doc.project ,"stock_uom":doc.stock_uom,"item_code":doc.item_code+"-"+customer_list[0],"image":doc.image}
		n=frappe.get_doc(d)
		row =n.append("customer_list", {})
		row.customer=customer_default
		n.save(ignore_permissions=True)
		make_pattren_from_variant_so(items,n.name)
		bom_copy_so_enabled_item(items,n.name)
		TAG_RE = re.compile(r'<[^>]+>')
		des=TAG_RE.sub('', doc.description)
		fetch_prices=frappe.db.sql("""select name,price_list_rate from `tabItem Price` where item_code='{}' and workflow_state='Approved'  """.format(doc.item_code),as_dict=1)
		if len(fetch_prices)==0:
			frappe.msgprint("Item Price is missing for this Item")
			
			
		item_dict={}
		item_dict['item_code']=n.name
		item_dict['item_name']=n.item_name
		item_dict['description']=des
		item_dict['stock_uom']=n.stock_uom
		if len(fetch_prices)!=0:
			make_price_doc(new=n.name,old=fetch_prices[0]['name'])
			item_dict['rate']=fetch_prices[0]['price_list_rate']
			
		else:
			item_dict['rate']=1
		
		return item_dict




@frappe.whitelist()
def bom_copy_so_enabled_item(variant=None,item=None):
	if not variant and not item:
		return

	doc=frappe.get_doc("Item",variant)
	if  doc.variant_of:
		get_bom_name=frappe.db.sql("""select * from `tabBOM` where item="{}"  and is_default=1 limit 1  """.format(doc.name),as_dict=1)
		if len(get_bom_name)!=0:
			frappe.logger().debug(f"pkijk----------oooooowwwooooo-------- {get_bom_name[0]['project']}")
			bom=frappe.get_doc({
				'doctype': 'BOM',
				'item':item,
				'pattern_not_required':1,
				"default_pattern":get_bom_name[0]['default_pattern'],
				#"project":get_bom_name[0]['project']
			})
			if get_bom_name[0]['project']!=None:
				bom.set("project",get_bom_name[0]['project'])

			bom_tb=frappe.get_doc("BOM",get_bom_name[0]['name'])
			raw_table=[]
			for j in bom_tb.items:
				j_split=j.item_code.split("-")
				j_dict=j.as_dict()
				if j_split[-1]=="k":
					main_item=item+"-k"
					if frappe.db.exists("Item",main_item):
						j_dict['item_code']=main_item
					else:
						frappe.msgprint("Kit Item is missing for Parent Item")
						#return
				raw_table.append(j_dict)
			
			
			for item in raw_table:
				row=bom.append('items', {})
				row.item_code=item.item_code
				row.qty=item.qty
				row.uom=item.uom

			if len(bom_tb.scrap_items)!=0:
				for sc in bom_tb.scrap_items:
					row=bom.append('scrap_items', {})
					row.item_code=sc.item_code
					row.stock_qty=sc.stock_qty

			if len(bom_tb.exploded_items)!=0:
				for ei in bom_tb.exploded_items:
					row=bom.append('exploded_items', {})
					row.item_code=ei.item_code
					row.stock_qty=ei.stock_qty

			if bom_tb.operations:
				bom.routing=bom_tb.routing
				bom.set('operations',bom_tb.operations)
				bom.with_operations = 1

			bom.set('plc_conversion_rate',bom_tb.plc_conversion_rate)
			bom.conversion_rate=bom_tb.conversion_rate
			#bom.set("docstatus",1)
			bom.insert(ignore_permissions=True)
			bom.submit()
			bom.db_set("workflow_state","Approved", update_modified=False)
			bom.db_set("docstatus",1, update_modified=False)


#draft bom
@frappe.whitelist()
def bom_copy_so_draft(variant=None,item=None):
	if not variant and not item:
		return

	doc=frappe.get_doc("Item",variant)
	if  doc.variant_of:
		get_bom_name=frappe.db.sql("""select * from `tabBOM` where item="{}"  and is_default=1 limit 1  """.format(doc.name),as_dict=1)
		if len(get_bom_name)!=0:
			frappe.logger().debug(f"pkijk----------oooooowwwooooo-------- {get_bom_name[0]['project']}")
			bom=frappe.get_doc({
				'doctype': 'BOM',
				'item':item,
				'pattern_not_required':1,
				"default_pattern":get_bom_name[0]['default_pattern'],
				#"project":get_bom_name[0]['project']
			})
			if get_bom_name[0]['project']!=None:
				bom.set("project",get_bom_name[0]['project'])

			bom_tb=frappe.get_doc("BOM",get_bom_name[0]['name'])
			raw_table=[]
			for j in bom_tb.items:
				j_split=j.item_code.split("-")
				j_dict=j.as_dict()
				if j_split[-1]=="k":
					main_item=item+"-k"
					if frappe.db.exists("Item",main_item):
						j_dict['item_code']=main_item
					else:
						frappe.msgprint("Kit Item is missing for Parent Item")
						#return
				raw_table.append(j_dict)
			
			
			for item in raw_table:
				row=bom.append('items', {})
				row.item_code=item.item_code
				row.qty=item.qty
				row.uom=item.uom

			if len(bom_tb.scrap_items)!=0:
				for sc in bom_tb.scrap_items:
					row=bom.append('scrap_items', {})
					row.item_code=sc.item_code
					row.stock_qty=sc.stock_qty

			if len(bom_tb.exploded_items)!=0:
				for ei in bom_tb.exploded_items:
					row=bom.append('exploded_items', {})
					row.item_code=ei.item_code
					row.stock_qty=ei.stock_qty

			if bom_tb.operations:
				bom.routing=bom_tb.routing
				bom.set('operations',bom_tb.operations)
				bom.with_operations = 1

			bom.set('plc_conversion_rate',bom_tb.plc_conversion_rate)
			bom.conversion_rate=bom_tb.conversion_rate
			#bom.set("docstatus",1)
			bom.insert(ignore_permissions=True)
			frappe.db.commit()



#submited
@frappe.whitelist()
def bom_copy_so_enabled_submit(variant=None,item=None):
	if not variant and not item:
		return

	doc=frappe.get_doc("Item",variant)
	if  doc.variant_of:
		get_bom_name=frappe.db.sql("""select * from `tabBOM` where item="{}"  and is_default=1 limit 1  """.format(doc.name),as_dict=1)
		if len(get_bom_name)!=0:
			frappe.logger().debug(f"pkijk----------oooooowwwooooo-------- {get_bom_name[0]['project']}")
			bom=frappe.get_doc({
				'doctype': 'BOM',
				'item':item,
				'pattern_not_required':1,
				"default_pattern":get_bom_name[0]['default_pattern'],
				#"project":get_bom_name[0]['project']
			})
			if get_bom_name[0]['project']!=None:
				bom.set("project",get_bom_name[0]['project'])

			bom_tb=frappe.get_doc("BOM",get_bom_name[0]['name'])
			raw_table=[]
			for j in bom_tb.items:
				j_split=j.item_code.split("-")
				j_dict=j.as_dict()
				if j_split[-1]=="k":
					main_item=item+"-k"
					if frappe.db.exists("Item",main_item):
						j_dict['item_code']=main_item
					else:
						frappe.msgprint("Kit Item is missing for Parent Item")
						#return
				raw_table.append(j_dict)
			
			
			for item in raw_table:
				row=bom.append('items', {})
				row.item_code=item.item_code
				row.qty=item.qty
				row.uom=item.uom

			if len(bom_tb.scrap_items)!=0:
				for sc in bom_tb.scrap_items:
					row=bom.append('scrap_items', {})
					row.item_code=sc.item_code
					row.stock_qty=sc.stock_qty

			if len(bom_tb.exploded_items)!=0:
				for ei in bom_tb.exploded_items:
					row=bom.append('exploded_items', {})
					row.item_code=ei.item_code
					row.stock_qty=ei.stock_qty

			if bom_tb.operations:
				bom.routing=bom_tb.routing
				bom.set('operations',bom_tb.operations)
				bom.with_operations = 1

			bom.set('plc_conversion_rate',bom_tb.plc_conversion_rate)
			bom.conversion_rate=bom_tb.conversion_rate
			#bom.set("docstatus",1)
			bom.insert(ignore_permissions=True)
			bom.submit()
			bom.db_set("workflow_state","Approved", update_modified=False)
			bom.db_set("docstatus",1, update_modified=False)



@frappe.whitelist()
def make_pattren_from_variant_so(variant=None,item=None):
	if not variant and not item:
		return
		
	doc=frappe.get_doc("Item",variant)
	if not doc.variant_of:
		return

	

	check_pattern_template=frappe.get_all('Pattern', filters ={'item_code':doc.name,"workflow_state":"Approved"},fields = ['name','sheet_no'])
	variant_exits_sheet=[]
	#frappe.logger().debug(f"variant_exits_sheet--------------- {variant_exits_sheet}")
	if check_pattern_template:
		sheet_no_temp=[num for num in range(1,len(check_pattern_template)+1)]
		for sheet_num in sheet_no_temp:
			sheet_exits_variant=frappe.get_all('Pattern', filters ={'item_code':item,'sheet_no':sheet_num,"workflow_state":"Approved"},fields = ['project','sheet_no'])
			if not sheet_exits_variant:
				frappe.logger().debug(f"jjjjjjjjjjjjjjjjjjjj---------- {sheet_num}")
				variant_exits_sheet.append(sheet_num)
		frappe.logger().debug(f"qqqqqqqqqqq---------- {variant_exits_sheet}")
		if variant_exits_sheet:
			frappe.logger().debug(f"ttttttttttttt--------------- {variant_exits_sheet}")
			for sheet_no in variant_exits_sheet:
				frappe.logger().debug(f"ssssssssss---------- {sheet_no}")
				make_pattern= frappe.get_doc({
					'doctype': 'Pattern',
					'item_code':item,
					"sheet_no":sheet_no,
                    "created_on":"automated",
					#"naming_series":check_pattern_template[0]['name']+"-"
				})
				temp_prt=frappe.get_all('Pattern', filters ={'item_code':doc.variant_of,'sheet_no':sheet_no,"workflow_state":"Approved"},fields = ['name','pattern_image'])
				if len(temp_prt)!=0:
					if temp_prt[0]['pattern_image']!=None:
						make_pattern.set('pattern_image',temp_prt[0]['pattern_image'])
						get_doc=frappe.get_doc("Pattern",temp_prt[0]['name'])
						siz=get_doc.sizes
						ptr=get_doc.patterns
						if len(ptr)!=0:
							for p in ptr:
								rows=make_pattern.append("patterns",{})
								rows.size=p.size
								rows.pattern_attachment=p.pattern_attachment
								rows.fabric_1=p.fabric_1
								rows.fabric_2=p.fabric_2
						if len(siz)!=0:
							for s in  siz:
								row=make_pattern.append("sizes",{})
								row.size=s.size
								row.image_ptrn=s.image_ptrn

				#make_pattern.set("docstatus",1)
				make_pattern.save(ignore_permissions=True)
				make_pattern.db_set("workflow_state","Approved", update_modified=False)
				make_pattern.db_set("docstatus",1, update_modified=False)


@frappe.whitelist()
def make_price_doc(new=None,old=None):
	if not new and not old:
		return 
	old=frappe.get_doc("Item Price",old)
	from datetime import datetime
	from frappe.utils import add_to_date
	today = datetime.now().strftime('%Y-%m-%d')
	before_2_days = add_to_date(datetime.now(), days=-2, as_string=True)
	child_doc= frappe.get_doc({
					'doctype': 'Item Price',
					'item_code':new,
					"price_list":old.price_list,
					"price_list_rate":old.price_list_rate,
					"valid_from":before_2_days,
					
					})
	child_doc.save(ignore_permissions=True)
	child_doc.db_set("workflow_state","Approved", update_modified=False)
	child_doc.db_set("valid_from",before_2_days, update_modified=False)
	frappe.db.commit()





@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def filters_item_of_customer(doctype, txt, searchfield, start, page_len, filters):
    if filters.get("customer"):
	    print(filters.get("customer"),'filters.get("customer")')
	    return frappe.db.sql("""select parent from `tabCustomer Item` where customer='{}' and parenttype="Item" """.format(filters.get("customer")))
		
		
@frappe.whitelist(allow_guest=True)
def make_scrap_item_pro(name=None):
	if not name:
		return
		
	doc=frappe.get_doc("Project",name)
	if doc.scrap__material:
		for i in doc.scrap__material:
			if i.scrap_name.strip():
				item_code=doc.project_name+"-"+i.scrap_name
				e=frappe.db.sql("""select name from `tabItem` where  name='{}'   """.format(item_code),as_dict=1)
				if len(e)==0:
					d={'doctype':"Item","item_group":"Sample","item_code":item_code}
					d['project']=name
					n=frappe.get_doc(d)
					n.insert()
					frappe.msgprint("created successfully")
					
				else:
					frappe.msgprint("Already exists")


@frappe.whitelist(allow_guest=True)
def make_scrap_item_bom(doc,method):
	doc_reload=[]
	if doc.scrap__material:
		for i in doc.scrap__material:
			if i.scrap_name.strip():
				item_code=doc.item+"-"+i.scrap_name.upper()
				e=frappe.db.sql("""select name from `tabItem` where  name='{}'   """.format(item_code),as_dict=1)
				if len(e)==0:
					d={'doctype':"Item","item_group":"Sample","item_code":item_code}
					d['parent_item']=doc.item
					d['bom']=doc.name
					n=frappe.get_doc(d)
					n.save(ignore_permissions=True)
					doc_reload.append("yes")
					#frappe.msgprint("created successfully")
					row = doc.append("scrap_items", {})
					row.item_code=n.name
					row.qty=1
	if doc_reload:
		doc.reload()
		



@frappe.whitelist()
def set_subconract_po(doc,method):
	if doc.subcontracting_order:
		sub=frappe.get_doc("Subcontracting Order",doc.subcontracting_order)
		doc.set("purchase_order",sub.purchase_order)
