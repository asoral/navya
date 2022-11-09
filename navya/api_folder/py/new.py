import frappe
from erpnext.controllers.item_variant import *
from erpnext.controllers.item_variant import create_multiple_variants
import json

@frappe.whitelist()
def create_item(start,end):
	d=frappe.db.sql("""select item_code from `tabItem` where variant_of is not null  and has_variants=0 """,as_dict=1)
	ed=[]
	for j in d:ed.append(j['item_code'])
	print(len(ed))
	h=ed[int(start):int(end)]
	m=0
	for i in  h:
		print(i)
		m=m+1
		print(m,222222222222)
		if i not in ["-02-001-BLA","-02-CL"]:
			k={'Custom':['Custom small','Custom medium','Custom large','Custom x small'],"Customise":"2"}
			jk=frappe.get_doc("Item",i)
			for m in  jk.attributes:
				l={}
				l[m.attribute]=m.attribute_value
				k.update(l)
			#create_variant(jk.variant_of,k)
			print(k)
			create_multiple_variants(jk.variant_of,k)
			frappe.db.commit()



@frappe.whitelist()
def create_itemee():
	e=frappe.db.sql("""select item_code from `tabItem` where has_variants=1 """,as_dict=1)
	for i in e:
		if i['item_code'] not in ["0587SS18DBPP02.1-TUR-M-CHA\\","-02","-125SS17.13-BGE-XL-LINN"]:
			print(i['item_code'],222)
			if frappe.db.exists("Item",i['item_code']):
				ed=frappe.get_doc("Item",i['item_code'])
				sd=[]
				for mk in ed.attributes:
					sd.append(mk.attribute)

				ik=list(set(sd))
				ik.append('Customise')
				ed.attributes=[]
				for g in ik:
					row=ed.append("attributes", {})
					row.attribute=g

				ed.save()
				frappe.db.commit()



@frappe.whitelist()
def delete_multi(start,end):
	r=frappe.db.sql("""select item_code from `tabItem` where kit_item=0 and has_variants=0 and variant_of not in ('-125SS17.13',"-128SS17.17-M-PEB-SLK-HHE")  """,as_dict=1)
	ws=[]
	for mn in r:ws.append(mn['item_code'])
	qa=ws[int(start):int(end)]

	for t in qa:
		if t not in ["-128SS17.17-M-PEB-SLK-HHE","-243 P-366 SS18DBPP02.1","-125SS17.13-TL-XL-LINN","-125SS17.13","-02-001-BLA","-125SS17.13-BGE-XL-LINN","-125SS17.13-BLU-S-LINN"]:
			if  frappe.db.exists("Item",t):
				print(t,4455)
				doc=frappe.get_doc("Item",t)
				sd=[]
				for m in doc.attributes:
					sd.append(m.attribute)

				sdf=list(set(sd))
				doc.attributes=[]
				if len(doc.item_defaults)!=1:
					doc.item_defaults=[]

				if len(doc.uoms)!=1:
					doc.uoms=[]
				for ik in sdf:
					row=doc.append("attributes", {})
					row.attribute=ik
				doc.save()
				frappe.db.commit()





@frappe.whitelist()
def create_workspace(k=None):
	dcits={'doctype':'Workspace','label':"My Daily Work",'title':"My Daily","public":1}
	ws=frappe.get_doc(dcits)
	old=frappe.get_doc('Workspace','My Work-amita@navya.biz')
	for w in old.shortcuts:
		row=ws.append('shortcuts',{})
		row.color=w.color
		row.link_to=w.link_to
		row.type=w.type
		row.label=w.label
	ws.insert()

	frappe.db.commit()



@frappe.whitelist()
def create_workspace():
	w=frappe.db.sql("""select item_code,project from `tabItem` where project is not null and item_group not in ('Template','Sample')  """,as_dict=1)
	

