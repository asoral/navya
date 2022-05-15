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
def make_template_item_on_save(doc_name=None,doc_flag=None):
	if doc_name!=None and doc_flag==1:
		doc=frappe.get_doc("Project",doc_name)
	 
		if doc.get("__unsaved") and doc.silhoutte_text!=None and doc.attribute_text!=None:
			#silvit_list_fresh=[]
			#for i in  doc.project_silhoutte:
			#	silvit_list_fresh.append(i.silhoutte)
			silvit_str=doc.silhoutte_text.split(",")
			#x=set(silvit_list_fresh)
			#y=set(silvit_str)
			#silvit_diff=list(y.difference(y))
			#frappe.log_error(silvit_diff)
			#attri_list=[]
			#for i in  doc.project_item_attribute:
			#	attri_list.append(i.attribute)

			silvit_att=doc.attribute_text.split(",")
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
							'item_group':"Sample",
							"has_variants":1,
		                        		"project":doc.name,
		                        		"is_sub_contracted_item":1,
						})

						#for  item_attribute in doc.project_item_attribute :
						#	if item_attribute.attribute_choose==1 and item_attribute.attribute_values!=None:
						for i in  silvit_att:
							row=item.append('attributes', {})
							#frappe.logger().debug(f"hyyyyyyyyyy {item_attribute.attribute}")
							row.attribute=i

						item.insert()
						#template_dict.append({"item_code":item.name,"qty":1,"uom":"Nos","rate":1})
						multiple_variant={}
						for i in doc.project_item_attribute:
							if i.attribute_choose==1 and i.attribute_values!=None and i.attribute in silvit_att:
								multiple_variant[i.attribute]=i.attribute_values.split(',')

						parent=item.name
						m_str=json.dumps(multiple_variant)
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
				kits=["MEMB","MHW","BDHW","BP"]
				dics={}
				dics['item_group']="Kit"
				dics['doctype']="Item"
				for k in kits:
					if k in item_list:
						if k=="BP":
							att=item_doc.attributes+[{"attribute":"kit","attribute_value":"Fabrik with block print"}]
							dics['item_code']=i.item_code+"-"+"k1"
							dics['project']=name
							dics['variant_of']=item_doc.variant_of
							dics['attributes']=att
							item=frappe.get_doc(dics)
							item.insert()
							#doc.set("temps",random.randint(0,22))
						if k=="MEMB":
							att=item_doc.attributes+[{"attribute":"kit","attribute_value":"Fabrik with print and machine embroidery"}]
							dics['item_code']=i.item_code+"-"+"k2"
							dics['project']=name
							dics['variant_of']=item_doc.variant_of
							dics['attributes']=att
							item=frappe.get_doc(dics)
							item.insert()
							#doc.set("temps",random.randint(0,22))
						if k=="MHW" or k=="BDHW":
							att=item_doc.attributes+[{"attribute":"kit","attribute_value":"Fabrik with Print and Mchine Emb and Hand work"}]
							dics['item_code']=i.item_code+"-"+"k3"
							dics['project']=name
							dics['variant_of']=item_doc.variant_of
							dics['attributes']=att
							item=frappe.get_doc(dics)
							item.insert()
							#doc.set("temps",random.randint(0,22))
			return  1
