
import frappe
from erpnext.accounts.utils import get_fiscal_year
from frappe.model.naming import make_autoname
import  json
from frappe.model.mapper import get_mapped_doc
from frappe.utils import time_diff_in_hours,cint
import frappe.desk.form.meta
import frappe.desk.form.load
from erpnext.controllers.item_variant import create_multiple_variants,generate_keyed_value_combinations,get_variant,create_variant


@frappe.whitelist()
def make_template_item_on_save(doc_name=None,doc_flag=None,sil=None,att=None,tb_att=None):
	frappe.logger("my").debug(f"checkt {type(tb_att)}")
	#frappe.logger("my").debug(f"checkt {tb_att}")
	#frappe.logger("my").debug(f"checkt {tb_att}")
	#frappe.logger("my").debug(f"yuhs788s {type(doc_flag)}")
	if doc_name and doc_flag=="1":
		table_data=json.loads(tb_att)
		multiple_dicts={}
		if len(table_data)!=0:
			for tb in table_data:
				if "attribute_values" in tb.keys():
					frappe.logger("my").debug(f"checkt {tb['attribute_values']}")
					if tb['attribute_values']!=None:
						tb_row_values=tb['attribute_values'].split(",")
						#av_one=[]
						#for t in tb_row_values:
						#	av= frappe.db.sql(""" select parent from `tabItem Variant Attribute` where attribute_value="{}" and project="{}"   """.format(t,doc_name),as_dict=1)
						#	if len(av)==0:
						#		av_one.append(t)
						#if len(av_one)!=0:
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
							'item_code':project_name_doc+"-"+pslvit,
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

						item.insert()
						#template_dict.append({"item_code":item.name,"qty":1,"uom":"Nos","rate":1})
						#comment here
						#multiple_variant={}
						#for i in doc.project_item_attribute:
						#	if i.attribute in silvit_att:
						#		multiple_variant[i.attribute]=i.attribute_values.split(',')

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

			frappe.logger("my").debug(f"att_to_add.... {att_to_add}")
			frappe.logger("my").debug(f"silvit_atss.... {silvit_att}")
			frappe.logger("my").debug(f"duplicate55555 {remove_duplicate_att}")
			frappe.logger("my").debug(f"valued duplicate.... {remove_duplicate_values}")
			frappe.logger("my").debug(f"ulile values88.... {multiple_dicts}")
			#for m in multiple_dicts:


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



			#for q in multiple_dicts:
			#	val=multiple_dicts[q]
			#	for  n in  val:
			#		if n in remove_duplicate_values:
			#			val.remove(n)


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
										row.project_name=doc.name
							#row=item.append('attributes', {})
							#frappe.logger().debug(f"hyyyyyyyyyy {item_attribute.attribute}")
							#row.attribute=i.attribute
							#row.project=doc.name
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




#make kit form  project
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
						dics['item_code']=i.item_code+"-"+kits[i]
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
						dics['item_code']=i.item_code+"-"+kits[i]
						dics['project']=name
						dics['variant_of']=item_doc.variant_of
						dics['attributes']=[atts[i]]
						item=frappe.get_doc(dics)
						item.insert()
		return 1
