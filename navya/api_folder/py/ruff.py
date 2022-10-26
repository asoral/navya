import frappe
import re


#icloud
@frappe.whitelist()
def create_cc(s=None):
	for i in s:
		dc={"doctype":"Contact"}
		dc['first_name']=i['Name']
		no_1=i['No 1']
		n1=re.findall(r'\d+', no_1)
		n1_j="".join(n1)
		no_2=i['No 2']
		n2=re.findall(r'\d+', no_2)
		n2_j="".join(n2)
		no_3=i['No 3']
		n3=re.findall(r'\d+', no_3)
		n3_j="".join(n3)
		nos=[]
		if len(n1_j)>4:
			nos.append(n1_j)
		if len(n2_j)>4:
			nos.append(n2_j)
		if len(n3_j)>4:
			nos.append(n3_j)
		doc=frappe.get_doc(dc)
		print(nos)
		print(dc)
		if len(nos)!=0:
			row = doc.append("phone_nos", {})
			for m in  nos:
				row.phone=m
		doc.insert()


@frappe.whitelist()
def  update_child_kit():
	items=frappe.db.sql("""select item_code from `tabItem` where has_variants=1    """,as_dict=1)
	itemw=[]
	for k in items:
		m=frappe.db.sql("""select parent from `tabItem Variant Attribute` where attribute not in ("Custom") and  parenttype="Item" and parent="{}"   """.format(k['item_code']),as_dict=1)
		if len(m)!=0:
			if m[0]['parent']  not in ["-243 P-366 SS18DBPP02.1","0895","1519 -36 Gathered Mock Halter -Cross Body Pouch","CITM01","1519 -1 Gathered Mock Halter -Dress"]:
				itemw.append(m[0]['parent'])
	itemq=list(set(itemw))
	for m in  itemq:
		print(m)
		sd=frappe.db.sql(""" select parent from `tabItem Variant Attribute` where attribute="Custom" and parent="{}" """.format(m),as_dict=1)
		if len(sd)==0:
			dc=frappe.get_doc("Item",m)
			row = dc.append("attributes",{})
			row.attribute="Custom"
			dc.save()
			frappe.db.commit()




@frappe.whitelist()
def  set_measurment():
	k=["Shoulder","Upper Bust","Cross Back","Cross front","Bust","Under Bust","Waist","Abdomen","Armhole","Bicep","Sleeve Length","Jacket Length","Bottom Waist","Hip","Crouch","Upper Thigh","Lower Thigh","knee","Ankle Mori","Bottom Length","Full Outfit Length","Top Length","Kurta Length"]
	cs=frappe.db.get_list('Customer', pluck='name')
	for i in cs:
		print(i)
		dc=frappe.get_doc("Customer",i)
		if len(dc.measurement)==0 and i not in ['Aayushi Gupta']:
			for m in k:
				row = dc.append("measurement", {})
				row.parameter=m
				row.label=0.0
				row.round=0.0
		dc.save()
		frappe.db.commit()
