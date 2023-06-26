import frappe
import json
import random
from navya.api_folder.py.large import large_data
import re




@frappe.whitelist()
def pattern_fetch_images():
	item=frappe.db.sql("""select item_code from `tabItem` where variant_of is null and has_variants=1 """,as_dict=1)
	for i in item:
		ptr=frappe.db.sql("""select name from `tabPattern` where item_code="{}" and docstatus!=2 and parent_pattern is null  """.format(i['item_code']),as_dict=1)
		if len(ptr)!=0:
			for j in ptr:
				docs=frappe.get_doc("Pattern",j['name'])
				ptb=docs.patterns
				if len(ptb)!=0:
					for k in  ptb:
						if k.is_approved==1:
							row =docs.append("sizes", {})
							row.image_ptrn=k.pattern_attachment

				docs.save()
				frappe.db.commit()



@frappe.whitelist()
def old_item_price_linking():
	"""item price fetch template to variant"""
	prices=frappe.db.sql("""select name,item_code,price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code in (select item_code from `tabItem` where has_variants=1) ORDER BY modified DESC """,as_dict=1)
	print(prices,22)
	for i in prices:
		d={'doctype':"Item Price"}
		d['price_list']="Selling"
		d['price_list_rate']=i['price_list_rate']
		d['custom']=1
		d['workflow_state']="Approved"
		var=frappe.db.sql("""select item_code from `tabItem` where has_variants=0 and variant_of="{}" """.format(i['item_code']),as_dict=1)
		if len(var)!=0:
			for j in var:
				p=frappe.db.sql("""select item_code from `tabItem Price` where item_code="{}"   """.format(j['item_code']),as_dict=1)
				if len(p)==0:
					d['item_code']=j['item_code']
					if frappe.db.exists("Item",j['item_code']):
						doc=frappe.get_doc(d)
						print(j['item_code'],'411111111')
						doc.insert()
						frappe.db.commit()




@frappe.whitelist()
def number_make_contact():
	alls=frappe.db.sql("""select name,customer_mobile_no from `tabCustomer` where customer_mobile_no is not null """,as_dict=1)
	for i in alls:
		n=frappe.db.sql("""select name from `tabContact Phone` where phone="{}" """.format(i['customer_mobile_no']),as_dict=1)
		if len(n)==0 and len(i['customer_mobile_no'])>8:
			d={}
			d['doctype']="Contact"
			d['first_name']=i['name']
			dc=frappe.get_doc(d)
			row = dc.append("phone_nos", {})
			row.phone=i['customer_mobile_no']
			row.is_whatsapp_number=1
			row.is_primary_mobile_no=1
			dc.insert()
			frappe.db.commit()


@frappe.whitelist()
def custom_logs(data=None):
	if data:
		data=json.dumps(data)
		user=frappe.session.user
		d={}
		d['doctype']="Custom Logs"
		d['codes']=data
		custom=frappe.get_doc(d)
		custom.insert()


#remove uoms uplicate in Items
@frappe.whitelist()
def remove_duplicate_attribute(get_items=None):

	#get_items=json.loads(get_items)
	#get_items=frappe.db.sql("""select item_code from `tabItem` where has_variants=0 and variant_of is not null  """,as_dict=1)
	#get_items=frappe.db.sql("""select item_code from `tabItem` where has_variants=1   """,as_dict=1)
	added_attributes=[]
	get_items=get_items
	for i in get_items:
		print(i['name'])
		if i['name'] not in ["0587SS18DBPP02.1-TUR-M-CHA\\"]:
			if frappe.db.exists("Item",i['name']) and i['name'] not in ["0587SS18DBPP02.1-TUR-M-CHA\\"]:
				dup=[]
				flag=[]
				doc_item=frappe.get_doc("Item",i['name'])
				doc_as_dict=doc_item.as_dict()
				doc_item.uoms=[]
				doc_item.attributes=[]
				doc_item.item_defaults=[]
				for m in doc_as_dict.attributes:
					if m['attribute'] not in dup:
						row=doc_item.append("attributes",{})
						row.attribute=m['attribute']
						row.attribute_value=m['attribute_value']
						dup.append(m['attribute'])
					else:
						flag.append('aa')
				if flag:
					doc_item.save(ignore_permissions=True)
					frappe.db.commit()

					
@frappe.whitelist()
def contact_import():
	data=large_data()
	df=0
	count=0
	for i in data:
		df +=1
		if type(i)==dict:
			keyss=list(i.keys())
			values=list(i.values())
			name=[]
			phones=[]
			last=[]
			if "Mobile Phone" in keyss:
				p=str(i["Mobile Phone"])
				p_1="".join(re.findall(r'\d+', p))
				if p_1:
					phones.append(p_1)
			if "First Name" in keyss:
				name.append(i["First Name"])
			if "Last Name" in keyss:
				last.append(i["Last Name"])
			if "Home Phone" in keyss:
				h=str(i["Home Phone"])
				h_1="".join(re.findall(r'\d+', h))
				if h_1:
					phones.append(h_1)
			if "Business Phone" in keyss:
				b=str(i["Business Phone"])
				b_1="".join(re.findall(r'\d+', b))
				print(b_1)
				if b_1:
					phones.append(b_1)
			
			
			
			
				
				
			
				
			dicts={"doctype":"Contact"}
			print(phones,"phones","167")
			print(dicts,'168')
			print(name,"firstnname")
			print(last,"lastname")
			if phones:
				if last:
					dicts['last_name']=last[0]	
					
				if name:
					res1 = "".join(re.split("[^a-zA-Z]*",str(name[0])))
					if res1.strip():
						dicts['first_name']=res1
					else:
						dicts['first_name']=str(phones[0])

				else:
					dicts['first_name']=str(phones[0])
					
					
				dicts['custom']=1
				print(dicts,1832222222)
				sl=frappe.db.sql("""select name from `tabContact` where first_name="{}" """.format(dicts['first_name']),as_dict=1)
				if not frappe.db.exists("Contact",dicts['first_name']) and len(sl)==0:
					doc=frappe.get_doc(dicts)
					cheks=[]
					count=0
					phoness=list(set(phones))
					print(phoness,'phonesss')
					per=[]
					print(doc.as_dict(),192)
					no=[]
					for k in phoness:
						count +=1
						phst=[]
						if len(k)==10:
							phst.append("91"+str(k))
						
						if len(k)==12:
							phst.append(str(k))
						if phst:
							pk=phst[0]
							d={}
							d['phone']=pk
							per.append(d)
							print(pk,"pk")
							cheks.append('99')
							if pk not in no:
								row= doc.append("phone_nos",{})
								row.phone=pk
								no.append(str(pk))
					#doc.phon_nos=[{"phone":"343546565656"}]
					sd=doc.as_dict()
					print(sd,"sd215")	
					print(dicts,'dicts')
					doc.insert()
					frappe.db.commit()
	print(df,22)
	print(count,11)



@frappe.whitelist()
def make_stock_entry(warehouse=None):
	get_serial=frappe.db.sql("""select warehouse,name ,item_code from `tabSerial No` where warehouse='{}'  and status="Active" """.format(warehouse),as_dict=1)
	if len(get_serial)!=0:
		for i in get_serial:
			print(i,'iiii')
			d={"doctype":"Stock Entry","stock_entry_type":"Material Transfer"}
			se=frappe.get_doc(d)
			row = se.append("items", {})
			row.item_code=i['item_code']
			row.s_warehouse=i['warehouse']
			row.t_warehouse="SStore - NAVYA"
			row.stock_uom="Nos"
			row.conversion_factor=1
			row.uom="Nos"
			row.serial_no=i['name']
			se.insert()
			##se.submit()
			frappe.db.commit()



@frappe.whitelist()
def set_employee_on_task(doc,method):
	if doc.project:
		project=frappe.get_doc("Project",doc.project)
		if project.project_template:
			get_emp=frappe.db.sql("""select subject,employee from `tabProject Template Task`  where subject='{}' and parent='{}'   """.format(doc.subject,project.project_template),as_dict=1)
			if len(get_emp)!=0 and not doc.employee:
				doc.db_set("employee",get_emp[0]['employee'], update_modified=False)




@frappe.whitelist()
def reverse_item_serial_no(item=None):
	pass


@frappe.whitelist(allow_guest=True)
def send_attributes_test():
	items=frappe.db.sql(""" select name from `tabItem` where variant_of is not null and disabled=0  and ignore_project=0 and is_customer_provided_item=0 """,as_dict=1)
	for i in items:
		c=[]
		s=[]
		print(i['name'],'name')
		doc=frappe.get_doc("Item",i['name'])
		if doc.ignore_project==1:
			return
		for j in doc.attributes:
			if j.attribute=="Size":
				if j.attribute_value!=None:
					s.append(j.attribute_value)
				
			if j.attribute=="Colour":
				if j.attribute_value!=None:
					c.append(j.attribute_value)
				
		if s:
			print(s[0],'product_size')
			doc.db_set("product_size",s[0].strip(), update_modified=False)
			
		if c:
			print(c[0],'product color')
			if not frappe.db.exists("Clothes Color",c[0].strip()):
				d={"doctype":"Clothes Color","color_name":c[0]}
				f=frappe.get_doc(d)
				f.insert()
			doc.db_set("product_color",c[0].strip(), update_modified=False)
		
		if s or c:
			doc.db_set("ignore_project",1, update_modified=False)
			if i['name'] not in ['123 -1 test -Dress-M-INK BL']:
				doc.save()
				frappe.db.commit()





@frappe.whitelist()
def make_stock_entry_Rever3(warehouse=None):
	get_serial=frappe.db.sql(""" select name from `tabStock Entry` where docstatus=1 and posting_date='2023-04-29'   and owner='Administrator'   """,as_dict=1)
	if len(get_serial)!=0:
		for i in get_serial:

			sdoc=frappe.get_doc("Stock Entry",i['name'])
			dchild=sdoc.items
			print(sdoc.name,310000)
			d={"doctype":"Stock Entry","stock_entry_type":"Material Transfer"}
			se=frappe.get_doc(d)
			row = se.append("items", {})
			print(dchild[0].item_code,'child314')
			row.item_code=dchild[0].item_code
			row.s_warehouse=dchild[0].t_warehouse
			row.t_warehouse=dchild[0].s_warehouse
			row.stock_uom="Nos"
			row.conversion_factor=1
			row.uom="Nos"
			se.insert()
			#se.submit()
			frappe.db.commit()



@frappe.whitelist()
def remove_bcode_less_three():
	items=frappe.db.sql(""" select name from `tabItem` where  disabled=0  """,as_dict=1)
	for i in items:
		doc=frappe.get_doc("Item",i['name'])
		bcode=doc.barcodes



#this method set barcode in child table Item
@frappe.whitelist()
def set_barcode_man():
	count=0
	items=frappe.db.sql(""" select name from `tabItem` where disabled=0 and is_stock_item=1 and is_customer_provided_item=0  and item_group in ('Ready Stock','Customise')  """,as_dict=1)
	for i in items:
		count +=1
		print(i['name'])
		if i['name'] not in ['']:
			doc=frappe.get_doc("Item",i['name'])
			if doc.ignore_project==0:
				doc.db_set("ignore_project",1, update_modified=False)
				doc.save()
				frappe.db.commit()