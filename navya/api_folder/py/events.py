import  frappe
import math
import json
import re
from frappe.utils import today 
from frappe.utils.data import get_url
from navya.utils.utils import fetch_qty
from navya.utils.utils import fetch_item_price
from navya.api_folder.py.stock import calculate_qty_of_item
from erpnext.stock.dashboard.item_dashboard import get_data
import requests


@frappe.whitelist()
def images_fetch_events(doc,method):
	frappe.enqueue(fetch_event, doc=doc,timeout=1000,queue="long")


def fetch_event(doc):
	if not doc.get("__islocal"):
		all_images=[]
		count=0
		sample_items=[]
		ready_items=[]
		sample_dup=[]
		ready_dup=[]
		
		if doc.event_item:
			for item_1 in doc.event_item:
				if item_1.item_code not in sample_dup:
					sample_items.append(item_1.item_code)
					sample_dup.append(item_1.item_code)
					
		if doc.event_items:
			for item_2 in doc.event_items:
				if item_2.item_code not in ready_dup:
					ready_dup.append(item_2.item_code)
					ready_items.append(item_2.item_code)


		if sample_items:
			for item1 in sample_items:
				insert_items(item=item1,table="Table No.1",event=doc.name)
				
		if ready_items:
			for item12 in ready_items:
				insert_items(item=item12,table="Table No.2",event=doc.name)
				
		insert_event_imes(event=doc.name)
		delete_item_from_event(event=doc.name)


@frappe.whitelist()
def  images_fetch_events_cs(name=None):
	if not name and frappe.db.exists("Events",name):
		return
	doc=frappe.get_doc("Events",name)
	if not doc.get("__islocal"):
		all_images=[]
		sample_items=[]
		ready_items=[]
		sample_dup=[]
		ready_dup=[]
		if doc.event_item:
			for item_1 in doc.event_item:
				if item_1.item_code not in sample_dup:
					sample_items.append(item_1.item_code)
					sample_dup.append(item_1.item_code)
					
		if doc.event_items:
			for item_2 in doc.event_items:
				if item_2.item_code not in ready_dup:
					ready_dup.append(item_2.item_code)
					ready_items.append(item_2.item_code)
					
		if sample_items:
			for item1 in sample_items:
				insert_items(item=item1,table="Table No.1",event=doc.name)
				
		if ready_items:
			for item12 in ready_items:
				insert_items(item=item12,table="Table No.2",event=doc.name)
		


		insert_event_imes(event=doc.name)
		delete_item_from_event(event=doc.name)

	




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
				tb_exits=frappe.db.sql("""select parent from `tabEvent Item` where item_code='{}'  """.format(i))
				if  len(tb_exits)==0:
					row = event.append("event_item", {})
					row.item_code=i["name"]
					qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code='{}' """.format(i["name"]),as_dict=1)
					ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code='{}' ORDER BY modified DESC """.format(i["name"]),as_dict=1)
					if len(qty)!=0:
						row.qty=qty[0]['qty']
					else:
						d['qty']=1
					if len(ip)!=0:
						row.rate=ip[0]['price_list_rate']
					else:
						row.rate=0
					doc_item=frappe.get_doc("Item",i["name"])
					row.item_name=doc_item.item_name
					event.save()

		if values.get('table_name')=="Ready Stock":
			for i in items:
				tb_exits=frappe.db.sql("""select parent from `tabEvent Child 2` where item_code='{}' """.format(i.get("name")))
				if  len(tb_exits)==0:
					row = event.append("event_items", {})
					row.item_code=i["name"]
					qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code='{}' """.format(i["name"]),as_dict=1)
					ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code='{}' ORDER BY modified DESC """.format(i["name"]),as_dict=1)
					if len(qty)!=0:
						row.qty=qty[0]['qty']
					else:
						d['qty']=1
					if len(ip)!=0:
						row.rate=ip[0]['price_list_rate']
					else:
						row.rate=0
					doc_item=frappe.get_doc("Item",i["name"])
					row.item_name=doc_item.item_name
					event.save()





@frappe.whitelist()
def delete_from_events(doc,method):
	if doc.image=="None":
		return
		
	if doc.event:
		if frappe.db.exists("Events",doc.event):
			ev=frappe.get_doc("Events",doc.event)
			if ev.docstatus==0 and doc.image:
				frappe.db.sql("""DELETE from `tabEvent Item` where item_code='{}' and parenttype="Events" """.format(doc.item))
				frappe.db.sql("""DELETE from `tabEvent Child 2` where item_code='{}' and parenttype="Events" """.format(doc.item))
				frappe.db.commit()
				
				



frappe.whitelist()
def insert_items(item=None,table=None,event=None):
    doc=frappe.get_doc("Item",item)

    if doc.image:
        if doc.image!="None":
            file_1=doc.image
            file_split=file_1.split("/")
            file_exits=frappe.db.sql("""select name from `tabFile` where file_name='{}'  """.format(file_split[-1]),as_dict=1)
        
            if len(file_exits)!=0:
                exits_img_none=frappe.db.sql("""select name from `tabImage View` where image is null and event="{}" and item="{}" """.format(event,item),as_dict=1)
                if len(exits_img_none)!=0:
                    imgs_doc=frappe.get_doc("Image View",exits_img_none[0]['name'])
                    imgs_doc.delete(ignore_permissions=True)
                    
                exits_img=frappe.db.sql("""select name from `tabImage View` where item='{}' and   event="{}" and image="{}" """.format(item,event,doc.image),as_dict=1)
                
                if len(exits_img)==0:
                    z=get_url()
                    response = requests.head(str(z)+str(doc.image))
                    if response==200:
                        img_dict={}
                        img_dict['doctype']="Image View"
                        img_dict['item']=item
                        img_dict['event']=event
                        img_dict['events']=table
                        img_dict['image']=doc.image
                        img_dict['item_name']=get_stock_prices(item)
                        imv=frappe.get_doc(img_dict)
                        imv.save(ignore_permissions=True)
                    else:
                       frappe.log_error(title = 'Special Event',message="Image Not Fount")
                        
            else:
                img_dict={}
                print("item",item,"246")
                img_dict['doctype']="Image View"
                img_dict['event']=event
                img_dict['events']=table
                img_dict['item']=item
                img_dict['item_name']=get_stock_prices(item)
                imv=frappe.get_doc(img_dict)
                exits_img=frappe.db.sql("""select name from `tabImage View` where event="{}" and item='{}' """.format(event,item),as_dict=1)
                if len(exits_img)==0:
                    imv.save(ignore_permissions=True)

            
                
        else:
            img_dict={}
            print("item",item,"246")
            img_dict['doctype']="Image View"
            img_dict['event']=event
            img_dict['events']=table
            img_dict['item']=item
            img_dict['item_name']=get_stock_prices(item)
            imv=frappe.get_doc(img_dict)
            exits_img=frappe.db.sql("""select name from `tabImage View` where event="{}" and item='{}' """.format(event,item),as_dict=1)
            if len(exits_img)==0:
                imv.save(ignore_permissions=True)

            

    else:
        img_dict={}
        print("item",item,"246")
        img_dict['doctype']="Image View"
        img_dict['event']=event
        img_dict['events']=table
        img_dict['item']=item
        img_dict['item_name']=get_stock_prices(item)
        imv=frappe.get_doc(img_dict)
        exits_img=frappe.db.sql("""select name from `tabImage View` where event="{}" and item='{}' """.format(event,item),as_dict=1)
        if len(exits_img)==0:
            imv.save(ignore_permissions=True)



@frappe.whitelist()
def get_stock_prices(item=None):
	if item:
		title=[]
		ip=frappe.db.sql("""select price_list_rate from `tabItem Price` where workflow_state="Approved" and  item_code='{}' ORDER BY modified DESC """.format(item),as_dict=1)
		if len(ip)!=0:
			title.append(str(math.ceil(ip[0]['price_list_rate'])))
			if title:
				title.append(str(u'\u20B9'))
				tit=''.join(map(str, title))
				qty=frappe.db.sql("""select sum(actual_qty) as qty from `tabBin` where item_code='{}' """.format(item),as_dict=1)
				if len(qty)!=0:
					if qty[0]['qty']!=None:
						return tit+"-"+"("+"Stock:"+str(int(qty[0]['qty']))+")"			
					else:
						return tit+"-"+"("+"Stock:"+"0"+")"
				else:
					return tit+"-"+"("+"Stock:"+"0"+")"
		else:
			return "0"+str(u'\u20B9')+"-"+"("+"Stock:"+"0"+")"




@frappe.whitelist()
def delete_item_from_event(event=None):
	if not event and frappe.db.exists("Events",event):
		return

	doc=frappe.get_doc("Events",event)
	all_items=[]
	if doc:
		if doc.event_item:
			for tb1 in   doc.event_item:
				all_items.append(tb1.item_code)
		if doc.event_items:
			for tb2 in doc.event_items:
				all_items.append(tb2.item_code)


	all_item=list(set(all_items))
	ev=frappe.db.sql("""select item from `tabImage View` where event="{}" """.format(event),as_dict=1)
	eitems=[]
	for g in ev:eitems.append(g['item'])

	eitem=list(set(eitems))

	for s in  eitem:
		if s  not in all_item:
			frappe.db.sql(""" DELETE FROM `tabImage View` WHERE item='{}' and event='{}'  """.format(s,event))
			frappe.db.commit()

	event_image=[]
	img_file=frappe.db.sql("""select file_url from `tabFile` where attached_to_name="{}"   """.format(event),as_dict=1)
	if len(img_file)!=0:
		for q in  img_file:event_image.append(q['file_url'])

	image_viw_img=[]
	img_file_v=frappe.db.sql("""select image from `tabImage View` where event="{}" and item is null   """.format(event),as_dict=1)
	if len(img_file_v)!=0:
		for j in  img_file_v:image_viw_img.append(j['image'])
	
	if len(image_viw_img)!=0:
		for l in image_viw_img:
			if l not in event_image:
				frappe.db.sql(""" DELETE FROM `tabImage View` WHERE image="{}"  and item is null  """.format(l))
				frappe.db.commit()



@frappe.whitelist()
def insert_event_imes(event=None):
    if not event:
        return
    img_file=frappe.db.sql("""select file_url from `tabFile` where attached_to_name="{}"   """.format(event),as_dict=1)
    if len(img_file)!=0:
        for a in  img_file:
            z=get_url()
            response = requests.head(str(z)+a['file_url'])
            if response==200:
                img_dict={}
                img_dict['doctype']="Image View"
                img_dict['event']=event
                img_dict['image']=a['file_url']
                imv=frappe.get_doc(img_dict)
                exits_img=frappe.db.sql("""select name from `tabImage View` where event="{}" and image="{}" """.format(event,a['file_url']),as_dict=1)
                if len(exits_img)==0:
                    imv.insert()
            else:
                frappe.log_error(title = 'Special Event',message="Image Not Fount")



@frappe.whitelist()
def remove_duplicate(name=None):
	if name==None and frappe.db.exists("Events",name):
		return
	doc=frappe.get_doc("Events",name)
	from navya.utils.utils import fetch_qty
	from navya.utils.utils import fetch_item_price
	old_table_1=doc.event_item
	old_table_2=doc.event_items
	old_table_3=doc.events_product
	if  doc.event_item:
		duplicate_sample=[]
		added_item=[]
		for i in doc.event_item:
			if i.item_code not in  added_item:
				added_item.append(i.item_code)
			else:
				duplicate_sample.append(i.item_code)

		if added_item:
			added_12=list(set(added_item))
			added_12.sort()
			doc.event_item=[]
			for item in  added_12:
				docitem=frappe.get_doc("Item",item)
				if docitem.item_group=="Sample":
					row = doc.append("event_item", {})
					row.item_code=item
					row.item_name=docitem.item_name
					row.image=docitem.image
					row.qty=calculate_qty_of_item(item)
					row.rate=fetch_item_price(item)
					for   x  in old_table_1:
						if x.item_code==item:
							row.qty_sent=x.qty_sent
							row.event_price=x.event_price
							row.rack_no=x.rack_no
							data_qty=get_data(item_code=item)
							whs=[]
							if len(data_qty)!=0:
								for y in data_qty:
									if y['actual_qty'] >=x.qty_sent:
										whs.append(y['warehouse'])
										continue
							if whs:
								row.source_warehouse=whs[0]


	if  doc.event_items:
		duplicate_sample=[]
		added_item=[]
		for i in doc.event_items:
			if i.item_code not in  added_item:
				added_item.append(i.item_code)
			else:
				duplicate_sample.append(i.item_code)
		if added_item:
			added_1=list(set(added_item))
			added_1.sort()

			doc.event_items=[]
			for item in  added_1:
				docitem=frappe.get_doc("Item",item)
				if docitem.item_group=="Ready Stock":
					row = doc.append("event_items", {})
					row.item_code=item
					row.item_name=docitem.item_name
					row.qty=calculate_qty_of_item(item)
					row.rate=fetch_item_price(item)
					row.image=docitem.image
					for   x  in old_table_2:
						if x.item_code==item:
							row.qty_sent=x.qty_sent
							row.event_price=x.event_price
							row.bag_no=x.bag_no
							data_qty=get_data(item_code=item)
							whs=[]
							if len(data_qty)!=0:
								for y in data_qty:
									if y['actual_qty'] >=x.qty_sent:
										whs.append(y['warehouse'])
										continue
							if whs:
								row.source_warehouse=whs[0]


	if  doc.events_product:
		duplicate_sample=[]
		added_item=[]
		for i in doc.events_product:
			if i.item_code not in  added_item:
				added_item.append(i.item_code)
			else:
				duplicate_sample.append(i.item_code)
		if duplicate_sample and added_item:
			doc.events_product=[]
			added_4=list(set(added_item))
			added_4.sort()

			for item in  added_4:
				docitem=frappe.get_doc("Item",item)
				if docitem.item_group=="Products":
					row = doc.append("events_product", {})
					row.item_code=item
					row.item_name=docitem.item_name
					row.qty=calculate_qty_of_item(item)
					row.rate=fetch_item_price(item)
					row.image=docitem.image
					for   x  in old_table_3:
						if x.item_code==item:
							row.bag_no=x.bag_no
							row.source_warehouse=x.source_warehouse

	doc.save()
	frappe.msgprint("Record successfully updated")



@frappe.whitelist()
def fetch_source_warehouse(name=None):
	if not name:
		return

	doc=frappe.get_doc("Events",name)
	if doc.event_item:
		print("8888888888888888888888")
		for i in doc.event_item:
			warehouses=frappe.db.sql("""select warehouse,actual_qty from `tabBin` where item_code='{}' and  actual_qty>0 and warehouse in (select name from `tabWarehouse` where is_group=0 )   """.format(i.item_code),as_dict=1)
			if len(warehouses)!=0:
				w=[]
				get_qty=[]
				for qty in warehouses:
					if qty['actual_qty']!=None:
						get_qty.append(qty['actual_qty'])
						w.append(qty['warehouse'])

				qty_all=max(get_qty)
				get_warehouses=frappe.db.sql("""select warehouse from `tabBin` where item_code='{}' and actual_qty='{}'  """.format(i.item_code,qty_all),as_dict=1)
				if get_warehouses:
					i.db_set("source_warehouse",get_warehouses[0]['warehouse'], update_modified=False)
				#else:
					#frappe.throw(" {} {} =={} ".format(i.item_code,warehouse,qty_max))
				else:
					msg="Source Warehouse missing  for this Item({})".format(i.item_code)
					frappe.throw(msg)

		if doc.event_items:
			for i in doc.event_items:
				warehouses=frappe.db.sql("""select warehouse,actual_qty from `tabBin` where item_code='{}' and  actual_qty>0 and warehouse in (select name from `tabWarehouse` where is_group=0 )   """.format(i.item_code),as_dict=1)
				if len(warehouses)!=0:
					w=[]
					get_qty=[]
					for qty in warehouses:
						if qty['actual_qty']!=None:
							get_qty.append(qty['actual_qty'])
							w.append(qty['warehouse'])


					qty_all=max(get_qty)
					get_warehouses=frappe.db.sql("""select warehouse from `tabBin` where item_code='{}' and actual_qty='{}'  """.format(i.item_code,qty_all),as_dict=1)
					if get_warehouses:
						i.db_set("source_warehouse",get_warehouses[0]['warehouse'], update_modified=False)
					else:
						msg="Source Warehouse missing for this  Item({})".format(i.item_code)
						frappe.throw(msg)
		doc.save(ignore_permissions=True)



@frappe.whitelist()
def make_sales_order_im(items=None,values=None,customer=None,doctype=None):
	from frappe.utils import today
	items=json.loads(items)
	values=json.loads(values)
	if doctype=="Sales Order":
		d={"silhouette":"Dress","naming_series":"TEST-ORD-.YYYY.-","doctype":"Sales Order", "customer":customer,"delivery_date":today()}
		so = frappe.get_doc(d)
		for i in items:
			imdoc=frappe.get_doc("Image View",i)
			row = so.append("items", {})
			row.item_code=imdoc.item
			row.qty=1
			
		so.insert()






@frappe.whitelist()
def calculate_qty_se(doc,method):
	if not doc.get("__islocal"):
		tb_1_sum_qty=frappe.db.sql("""select sum(qty) as qty from `tabEvent Item` where parenttype="Events"  and parent='{}'  """.format(doc.name),as_dict=1)
		tb_1_sum_qty_sent=frappe.db.sql("""select sum(qty_sent) as qty from `tabEvent Item` where parenttype="Events"  and parent='{}'  """.format(doc.name),as_dict=1)
		tb_2_sum_qty=frappe.db.sql("""select sum(qty) as qty from `tabEvent Child 2` where parenttype="Events"  and parent='{}'  """.format(doc.name),as_dict=1)
		tb_2_sum_qty_sent=frappe.db.sql("""select sum(qty_sent) as qty from `tabEvent Child 2` where parenttype="Events"  and parent='{}'  """.format(doc.name),as_dict=1)
		if len(tb_1_sum_qty)!=0:
			if tb_1_sum_qty[0]['qty']!=None:
				doc.db_set("qty_1",tb_1_sum_qty[0]['qty'], update_modified=False)
		
		else:
			doc.db_set("qty_1",0, update_modified=False)

			
		if len(tb_1_sum_qty_sent)!=0:
			if tb_1_sum_qty_sent[0]['qty']!=None:
				doc.db_set("qty_6",tb_1_sum_qty_sent[0]['qty'], update_modified=False)
		else:
			doc.db_set("qty_6",0, update_modified=False)

			
		if len(tb_2_sum_qty)!=0:
			if tb_2_sum_qty[0]['qty']!=None:
				doc.db_set("qty_3",tb_2_sum_qty[0]['qty'], update_modified=False)
			else:
				doc.db_set("qty_3",0, update_modified=False)

		else:
			doc.db_set("qty_3",0, update_modified=False)

			
		if len(tb_2_sum_qty_sent)!=0:
			if tb_2_sum_qty_sent[0]['qty']!=None:
				doc.db_set("qty_4",tb_2_sum_qty_sent[0]['qty'], update_modified=False)
			else:
				doc.db_set("qty_4",0, update_modified=False)

		else:
			doc.db_set("qty_4",0, update_modified=False)

		


@frappe.whitelist()
def calculate_warehouse(qty_sent=None,item=None):
	if not qty_sent and not item:
		return
	qty_sent=int(qty_sent)
	if qty_sent==0:
		frappe.throw("Qty Sent Should not be Zero")
	if frappe.db.exists("Item",item):
		frappe.throw("Item not Found {} ".format(item))
		
	from erpnext.stock.dashboard.item_dashboard import get_data
	warehouse_count=0
	qty_count=0
	used_qty_field=[]
	used_qty=[0]
	data_return=[]
	get_ware=get_data(item_code=item)
	if len(get_ware)!=0:
		for i in get_ware:
			if not i['actual_qty']<0:
				actual=int(i['actual_qty'])
				if qty_sent==sum(used_qty):
					break
				remain_qty=qty_sent-sum(used_qty)
				if remain_qty>0:
					check_qty=remain_qty-actual
					if check_qty<0:
						d={}
						d['warehouse']=i['warehouse']
						d['qty']=remain_qty
						data_return.append(d)
						break
					
					if check_qty>0:
						d={}
						d['warehouse']=i['warehouse']
						d['qty']=check_qty
						data_return.append(d)
						used_qty.append(check_qty)
	if not data_return:
		frappe.throw("Stock Not Found item for {}".format(item))
	
	if data_return:
		return data_return



@frappe.whitelist()
def set_date_of_submit(doc,method):
	date=today()
	doc.db_set("submit_date",date, update_modified=False)



@frappe.whitelist()
def create_events_entry(val=None,se=None):
	val=json.loads(val)
	print(val.get('sdate'),'b')
	doc=frappe.get_doc("Stock Entry",se)
	d={"doctype":"Events","contact_number":val.get("contact"),"event_name":val.get("event_name")}
	d['introduction']=val.get("introf")
	d['start_time']=str(val.get("sdate"))
	d['end_time']=str(val.get("edate"))
	event=frappe.get_doc(d)
	dup=[]
	for i in doc.items:
		TAG_RE = re.compile(r'<[^>]+>')
		sr=TAG_RE.sub(' ',i.serial_no)

		get_qty=frappe.db.sql("""select sum(qty) as qty from `tabStock Entry Detail` where parent='{}' and  item_code='{}'  """.format(doc.name,i.item_code),as_dict=1)
		itemdoc=frappe.get_doc("Item",i.item_code)
		if itemdoc.item_group=="Sample":
			row = event.append("event_item", {})
			row.item_code=itemdoc.name
			row.qty_sent=get_qty[0]['qty']
			row.qty=calculate_qty_of_item(itemdoc.name)
			row.rate=fetch_item_price(itemdoc.name)
			row.image=itemdoc.image
			row.serial_no=sr
		if itemdoc.item_group=="Ready Stock":
			row = event.append("event_items", {})
			row.item_code=itemdoc.name
			row.qty_sent=get_qty[0]['qty']
			row.qty=calculate_qty_of_item(itemdoc.name)
			row.rate=fetch_item_price(itemdoc.name)
			row.image=itemdoc.image
			row.serial_no=sr
			
	event.save(ignore_permissions=True)
	doc.db_set("event_name",doc.name, update_modified=False)
	frappe.msgprint("Created")

					


@frappe.whitelist()
def update_all_things_events(doc,method):
	if not doc.get("__islocal"):
		sample_items=[]
		ready_items=[]
		sitems=[]
		ritems=[]
		sdup=[]
		rdup=[]
		olddoc=frappe.get_doc("Events",doc.name)
		olddocs=olddoc.as_dict()
		if olddocs.event_item:
			for item_1 in olddocs.event_item:
				sitems.append(item_1.get('item_code'))
				if item_1.get('item_code') not in sdup:
					sample_items.append(item_1)
					sdup.append(item_1.get('item_code'))
					
		if olddocs.event_items:
			for item_2 in olddocs.event_items:
				ritems.append(item_2.get('item_code'))
				if item_2.get('item_code') not in rdup:
					ready_items.append(item_2)
					rdup.append(item_2.get('item_code'))
					
		sample_items_set=list(set(sitems))
		ready_items_set=list(set(ritems))
		print(sample_items_set,'sample_items_set')
		print(ready_items_set,'ready_items_set')
		print(ritems,'ritems')
		print(sitems,'sitems')

					
		
		if len(sample_items_set)!=len(sitems):
			doc.event_item=[]
			for k in sample_items:
				row = doc.append("event_item", {})
				row.item_code=k.get('item_code')
				row.item_name=k.get('item_name')
				row.image=k.get('image')
				row.qty=k.get('qty')
				row.rate=k.get('rate')
				row.qty_sent=k.get('qty_sent')
				row.event_price=k.get('event_price')
				row.rack_no=k.get('rack_no')
		if len(ready_items_set)!=len(ritems):
			print('aaaaaaaaa')
			doc.event_items=[]
			print()
			for j in ready_items:
				print(j.get("item_code"))
				row = doc.append("event_items", {})
				row.item_code=j.get('item_code')
				row.item_name=j.get('item_name')
				row.image=j.get('image')
				row.qty=j.get('qty')
				row.rate=j.get('rate')
				row.qty_sent=j.get('qty_sent')
				row.bag_no=j.get('bag_no')
				row.event_price=j.get('event_price')
				


		




@frappe.whitelist()
def create_warehouse_ev(warehouse=None,doc=None):
	if not warehouse and not doc:
		return
	
	
	doc=frappe.get_doc("Events",doc)
	d={"doctype":"Warehouse","warehouse_name":warehouse}
	if not doc.events_warehouse:
		if not frappe.db.exists("Warehouse",doc.event_name):
			dw=frappe.get_doc(d)
			dw.insert(ignore_permissions=True)
			doc.set("events_warehouse",dw.name)
			doc.save(ignore_permissions=True)
