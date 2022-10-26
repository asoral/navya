import  frappe
import math
import json


@frappe.whitelist()
def  images_fetch_events(doc,method):
	if not doc.get("__islocal"):
		all_item=[]
		all_item.append(doc.name)
		#events=frappe.get_doc("Events",name)
		if doc.event_item:
			for tb1 in   doc.event_item:
				all_item.append(tb1.item_code)
		if doc.event_items:
			for tb2 in doc.event_items:
				all_item.append(tb2.item_code)
		#if doc.events_product:
		#	for tb3 in doc.events_product:
		#		all_item.append(tb3.item_code)
		all_items=list(set(all_item))
		for im in all_items:
			imgs=[]
			img_file=frappe.db.sql("""select file_url from `tabFile` where attached_to_name="{}"  ORDER BY creation  limit 1 """.format(im),as_dict=1)
			if len(img_file)!=0:
				for m in  img_file:
					imgs.append(m['file_url'])


			if imgs:
				for img in imgs:
					exits_img=frappe.db.sql("""select name from `tabImage View` where item="{}" and event="{}" and image="{}" """.format(im,doc.name,img),as_dict=1)
					if len(exits_img)==0:
						title=[]
						dc={"doctype":"Image View","event":doc.name,"image":img,"item":im}
						tab1=frappe.db.sql("""select parent from `tabEvent Item` where parent="{}" and item_code="{}"  """.format(doc.name,im),as_dict=1)
						if len(tab1)!=0:
							dc['events']="Table No.1"

						tab2=frappe.db.sql("""select parent from `tabEvent Child 2` where parent="{}" and item_code="{}"  """.format(doc.name,im),as_dict=1)
						if len(tab2)!=0:
							dc['events']="Table No.2"
						ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code="{}" ORDER BY modified DESC """.format(im),as_dict=1)

						if len(ip)!=0:
							dc['item_price']=math.ceil(ip[0]['price_list_rate'])
							title.append(str(math.ceil(ip[0]['price_list_rate'])))
						if title:
							#title.append(im)
							title.append(str(u'\u20B9'))
							tit=''.join(map(str, title))
							#dc['item_name']=tit
							qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(im),as_dict=1)
							if len(qty)!=0:
								if qty[0]['qty']!=None:
									dc['item_name']=tit+"-"+"("+"Stock:"+str(int(qty[0]['qty']))+")"
								else:
									dc['item_name']=tit+"Stock:0"
							else:
								dc['item_name']=tit+"-"+"("+"Stock:"+str(1)+")"


						idc=frappe.get_doc(dc)
						idc.insert()
		ev=frappe.db.sql("""select item from `tabImage View` where event="{}" """.format(doc.name),as_dict=1)
		eitem=[]
		for g in ev:eitem.append(g['item'])
		for s in  eitem:
			if s  not in all_items:
				frappe.db.sql(""" DELETE FROM `tabImage View` WHERE item="{}"  """.format(s))
				frappe.db.commit()

@frappe.whitelist()
def  images_fetch_events_cs(name=None):
	if name!=None:
		all_item=[]
		all_item.append(name)
		events=frappe.get_doc("Events",name)
		if events.event_item:
			for tb1 in   events.event_item:
				all_item.append(tb1.item_code)
		if events.event_items:
			for tb2 in events.event_items:
				all_item.append(tb2.item_code)
		#if events.events_product:
		#	for tb3 in events.events_product:
		#		all_item.append(tb3.item_code)

		all_items=list(set(all_item))
		for im in all_items:
			imgs=[]
			img_file=frappe.db.sql("""select file_url from `tabFile` where attached_to_name="{}"  ORDER BY creation  limit 1 """.format(im),as_dict=1)
			if len(img_file)!=0:
				for m in  img_file:
					imgs.append(m['file_url'])

			if imgs:
				for img in imgs:
					exits_img=frappe.db.sql("""select name from `tabImage View` where item="{}" and event="{}" and image="{}" """.format(im,name,img),as_dict=1)
					if len(exits_img)==0:
						title=[]
						dc={"doctype":"Image View","event":name,"image":img,"item":im}
						tab1=frappe.db.sql("""select parent from `tabEvent Item` where parent="{}" and item_code="{}"  """.format(name,im),as_dict=1)
						if len(tab1)!=0:
							dc['events']="Table No.1"

						tab2=frappe.db.sql("""select parent from `tabEvent Child 2` where parent="{}" and item_code="{}"  """.format(name,im),as_dict=1)
						if len(tab2)!=0:
							dc['events']="Table No.2"

						ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code="{}" ORDER BY modified DESC """.format(im),as_dict=1)
						if len(ip)!=0:
							dc['item_price']=math.ceil(ip[0]['price_list_rate'])
							title.append(math.ceil(ip[0]['price_list_rate']))
						if title:
							title.append(str(u'\u20B9'))
							tit=''.join(map(str, title))
							#dc['item_name']=tit
							qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(im),as_dict=1)
							if len(qty)!=0:
								if qty[0]['qty']!=None:
									dc['item_name']=tit+"-"+"("+"Stock:"+str(int(qty[0]['qty']))+")"
								else:
									dc['item_name']=tit+"Stock:0"
							else:
                                                            dc['item_name']=tit+"-"+"("+"Stock:"+str(1)+")"

						idc=frappe.get_doc(dc)
						idc.insert()



		ev=frappe.db.sql("""select item from `tabImage View` where event="{}" """.format(name),as_dict=1)
		eitem=[]
		for g in ev:eitem.append(g['item'])
		for s in  eitem:
			if s  not in all_items:
				frappe.db.sql(""" DELETE FROM `tabImage View` WHERE item="{}"  """.format(s))
				frappe.db.commit()






@frappe.whitelist()
def fetch_qty_price(names=None):
	if names:
		names=json.loads(names)
		data=[]
		for i in names:
			d={}
			d['item_code']=i
			doc=frappe.get_doc("Item",i)
			qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(i),as_dict=1)
			ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code="{}" ORDER BY modified DESC """.format(i),as_dict=1)
			if len(qty)!=0:
				d['qty']=qty[0]['qty']
			else:
				d['qty']=1
			if len(ip)!=0:
				d['rate']=ip[0]['price_list_rate']

			d['item_name']=doc.item_name
			data.append(d)
		return data


@frappe.whitelist()
def ssset_values_tb(items=None,values=None):
	if items and values:
		items=json.loads(items)
		values=json.loads(values)
		event=frappe.get_doc("Learns",values.get('learns'))
		if values.get('table')=="Sample":
			for i in items:
				row = event.append("event_item", {})
				row.item_code=i['name']
				qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(i),as_dict=1)
				ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code="{}" ORDER BY modified DESC """.format(i),as_dict=1)
				if len(qty)!=0:
					row.qty=qty[0]['qty']
				else:
					d['qty']=1
				if len(ip)!=0:
					row.rate=ip[0]['price_list_rate']
				doc_item=frappe.get_doc("Item",i)
				row.item_name=doc_item.item_name

				event.save()
		if values.get('table')=="Ready Stock":
			for i in items:
				row = event.append("event_items", {})
				row.item_code=i['name']
				qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(i),as_dict=1)
				ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code="{}" ORDER BY modified DESC """.format(i),as_dict=1)
				if len(qty)!=0:
					row.qty=qty[0]['qty']
				else:
					d['qty']=1


@frappe.whitelist()
def set_values_tb(items=None,values=None):

	if items and values:
		items=json.loads(items)
		values=json.loads(values)
		event=frappe.get_doc("Events",values.get('event_name'))
		if values.get('table_name')=="Sample":
			for i in items:
				tb_exits=frappe.db.sql("""select parent from `tabEvent Item` where item_code="{}" """.format(i))
				if  len(tb_exits)==0:
					row = event.append("event_item", {})
					row.item_code=i['name']
					qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(i['name']),as_dict=1)
					ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code="{}" ORDER BY modified DESC """.format(i['name']),as_dict=1)
					if len(qty)!=0:
						row.qty=qty[0]['qty']
					else:
						d['qty']=1
					if len(ip)!=0:
						row.rate=ip[0]['price_list_rate']
					else:
						row.rate=0
					doc_item=frappe.get_doc("Item",i['name'])
					row.item_name=doc_item.item_name
					event.save()

		if values.get('table_name')=="Ready Stock":
			for i in items:
				tb_exits=frappe.db.sql("""select parent from `tabEvent Child 2` where item_code="{}" """.format(i))
				if  len(tb_exits)==0:
					row = event.append("event_items", {})
					row.item_code=i['name']
					qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code="{}" """.format(i['name']),as_dict=1)
					ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code="{}" ORDER BY modified DESC """.format(i['name']),as_dict=1)
					if len(qty)!=0:
						row.qty=qty[0]['qty']
					else:
						d['qty']=1
					if len(ip)!=0:
						row.rate=ip[0]['price_list_rate']
					else:
						row.rate=0
					doc_item=frappe.get_doc("Item",i['name'])
					row.item_name=doc_item.item_name
					event.save()





@frappe.whitelist()
def delete_from_events(doc,method):
	frappe.db.sql("""DELETE from `tabEvent Item` where item_code="{}" and parenttype="Events" """.format(doc.item))
	frappe.db.sql("""DELETE from `tabEvent Child 2` where item_code="{}" and parenttype="Events" """.format(doc.item))
	frappe.db.commit()
