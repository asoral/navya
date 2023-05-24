import frappe

s=[
 {
  "Lead with two 0": 180006,
  "Lead with one 0": 584001,
  "Numbers": 8740002,
  "Numbers": 6620001,
  "Numbers": 15020005,
  "Numbers": 5580013,
  "Numbers": 15040001,
  "Lead with three 0": 60004
 },
 {
  "Lead with two 0": 180001,
  "Lead with one 0": 5840010,
  "Numbers": 14720002,
  "Numbers": 15760017,
  "Numbers": 15020001,
  "Numbers": 7600003,
  "Numbers": 4780001,
  "Lead with three 0": 60006
 },
 {
  "Lead with two 0": 18007,
  "Lead with one 0": 1670002,
  "Numbers": 4470005,
  "Numbers": 7790008,
  "Numbers": 15760001,
  "Numbers": 8820004,
  "Numbers": 4850013,
  "Lead with three 0": 60005
 },
 {
  "Lead with two 0": 320003,
  "Lead with one 0": 1670005,
  "Numbers": 430012,
  "Numbers": 14510004,
  "Numbers": 15760008,
  "Numbers": 8410005,
  "Numbers": 6320009
 },
 {
  "Lead with two 0": 320006,
  "Lead with one 0": 1200003,
  "Numbers": 430015,
  "Numbers": 6620012,
  "Numbers": 15760004,
  "Numbers": 8410004,
  "Numbers": 15740004
 },
 {
  "Lead with two 0": 170023,
  "Lead with one 0": 1200006,
  "Numbers": 430013,
  "Numbers": 7780012,
  "Numbers": 15760007,
  "Numbers": 4290012,
  "Numbers": 6690002
 },
 {
  "Lead with two 0": 170031,
  "Lead with one 0": 1200007,
  "Numbers": 430014,
  "Numbers": 7780014,
  "Numbers": 15760002,
  "Numbers": 9220007,
  "Numbers": 6690003
 },
 {
  "Lead with two 0": 170032,
  "Lead with one 0": 1200005,
  "Numbers": 5020014,
  "Numbers": 7780013,
  "Numbers": 11120002,
  "Numbers": 2390002,
  "Numbers": 7520003
 },
 {
  "Lead with two 0": 170016,
  "Lead with one 0": 1200009,
  "Numbers": 7600026,
  "Numbers": 7780012,
  "Numbers": 15300004,
  "Numbers": 4510001,
  "Numbers": 15810002
 },
 {
  "Lead with two 0": 170004,
  "Lead with one 0": 2540007,
  "Numbers": 7600010,
  "Numbers": 7780001,
  "Numbers": 15200002,
  "Numbers": 430011,
  "Numbers": 15210007
 },
 {
  "Lead with two 0": 320008,
  "Lead with one 0": 2540001,
  "Numbers": 7600022,
  "Numbers": 7790010,
  "Numbers": 15300003,
  "Numbers": 9420003,
  "Numbers": 15210004
 },
 {
  "Lead with two 0": 420006,
  "Lead with one 0": 2570001,
  "Numbers": 7600011,
  "Numbers": 7790003,
  "Numbers": 15330002,
  "Numbers": 180005,
  "Numbers": 8410007
 },
 {
  "Lead with two 0": 410006,
  "Lead with one 0": 5840001,
  "Numbers": 7600025,
  "Numbers": 7790004,
  "Numbers": 11110003,
  "Numbers": 6620002,
  "Numbers": 5190004
 },
 {
  "Lead with two 0": 410007,
  "Lead with one 0": 5840012,
  "Numbers": 7600016,
  "Numbers": 10080004,
  "Numbers": 11150001,
  "Numbers": 2300001,
  "Numbers": 7090001
 },
 {
  "Lead with two 0": 11000,
  "Lead with one 0": 5840004,
  "Numbers": 7600024,
  "Numbers": 10170002,
  "Numbers": 11510002,
  "Numbers": 9310001,
  "Numbers": 7100001
 },
 {
  "Lead with two 0": 18002,
  "Lead with one 0": 5840003,
  "Numbers": 7600027,
  "Numbers": 7790009,
  "Numbers": 15310002,
  "Numbers": 12140002,
  "Numbers": 9010005
 },
 {
  "Lead with two 0": 510002,
  "Lead with one 0": 5840005,
  "Numbers": 7600023,
  "Numbers": 5240019,
  "Numbers": 13100015,
  "Numbers": 12140001,
  "Numbers": 7020001
 },
 {
  "Lead with two 0": 140009,
  "Lead with one 0": 5840002,
  "Numbers": 7600028,
  "Numbers": 5240016,
  "Numbers": 13100017,
  "Numbers": 12990001,
  "Numbers": 6480027
 },
 {
  "Lead with two 0": 4780001,
  "Lead with one 0": 1140008,
  "Numbers": 6620018,
  "Numbers": 5240018,
  "Numbers": 13100007,
  "Numbers": 12450001,
  "Numbers": 6480002
 },
 {
  "Lead with two 0": 320004,
  "Lead with one 0": 1160024,
  "Numbers": 6620012,
  "Numbers": 5240020,
  "Numbers": 13100010,
  "Numbers": 12450002,
  "Numbers": 6480001
 },
 {
  "Lead with two 0": 510003,
  "Lead with one 0": 1560002,
  "Numbers": 6620012,
  "Numbers": 4990012,
  "Numbers": 13100018,
  "Numbers": 874001,
  "Numbers": 15210009
 },
 {
  "Lead with one 0": 1200017,
  "Numbers": 6620020,
  "Numbers": 5240021,
  "Numbers": 13100019,
  "Numbers": 14720007,
  "Numbers": 6480026
 },
 {
  "Lead with one 0": 2400004,
  "Numbers": 6620017,
  "Numbers": 5240026,
  "Numbers": 13100014,
  "Numbers": 15740003,
  "Numbers": 6480024
 },
 {
  "Lead with one 0": 1140007,
  "Numbers": 6620017,
  "Numbers": 4990017,
  "Numbers": 13100004,
  "Numbers": 1420001,
  "Numbers": 6480004
 },
 {
  "Lead with one 0": 1160026,
  "Numbers": 6620019,
  "Numbers": 4990016,
  "Numbers": 13100013,
  "Numbers": 15640007,
  "Numbers": 6480017
 },
 {
  "Lead with one 0": 9040001,
  "Numbers": 9050004,
  "Numbers": 4990013,
  "Numbers": 13100003,
  "Numbers": 15300002,
  "Numbers": 6480022
 },
 {
  "Lead with one 0": 2540002,
  "Numbers": 9050008,
  "Numbers": 5240024,
  "Numbers": 13100008,
  "Numbers": 10020001,
  "Numbers": 6480003
 },
 {
  "Lead with one 0": 5840006,
  "Numbers": 9050005,
  "Numbers": 5240027,
  "Numbers": 13100041,
  "Numbers": 11980001,
  "Numbers": 6480012
 },
 {
  "Lead with one 0": 2400001,
  "Numbers": 9050007,
  "Numbers": 5240028,
  "Numbers": 13100006,
  "Numbers": 5950003,
  "Numbers": 6480021
 },
 {
  "Lead with one 0": 4780004,
  "Numbers": 9050001,
  "Numbers": 5240025,
  "Numbers": 11610001,
  "Numbers": 5950001,
  "Numbers": 6730005
 },
 {
  "Lead with one 0": 4780025,
  "Numbers": 9050003,
  "Numbers": 7830001,
  "Numbers": 116300001,
  "Numbers": 15170001,
  "Numbers": 5580009
 },
 {
  "Lead with one 0": 6990001,
  "Numbers": 9050009,
  "Numbers": 9010007,
  "Numbers": 5880002,
  "Numbers": 48500017,
  "Numbers": 6730004
 },
 {
  "Lead with one 0": 4780025,
  "Numbers": 7020006,
  "Numbers": 8650008,
  "Numbers": 7020002,
  "Numbers": 15210004,
  "Numbers": 3940002
 },
 {
  "Lead with one 0": 4780004,
  "Numbers": 9220009,
  "Numbers": 15810003,
  "Numbers": 6730001,
  "Numbers": 5020013,
  "Numbers": 6220001
 },
 {
  "Lead with one 0": 9960001,
  "Numbers": 15740010,
  "Numbers": 15000001,
  "Numbers": 7990005,
  "Numbers": 5240009
 },
 {
  "Lead with one 0": 1160025,
  "Numbers": 4290014,
  "Numbers": 15330001,
  "Numbers": 6480011,
  "Numbers": 4990018
 },
 {
  "Lead with one 0": 1560004,
  "Numbers": 15770001,
  "Numbers": 15020004,
  "Numbers": 6690007,
  "Numbers": 9840001
 },
 {
  "Lead with one 0": 1670003
 },
 {
  "Lead with one 0": 9960003
 }
]


@frappe.whitelist()
def add_barcodes(b=s):
    items=[]
    for i in b:
        keysList = list(i.keys())
        if "Lead with one 0" in keysList:
            print("0 leads")
            sn="0{}".format(i['Lead with one 0'])
            print(sn)
            get_items=frappe.db.sql(""" select item_code from `tabSerial No` where name='{}' """.format(sn),as_dict=1)
            if len(get_items)!=0:
                items.append(get_items[0]['item_code'])

        if "Lead with two 0" in keysList:
            sn="00{}".format(i['Lead with one 0'])
            print(sn)
            get_itemss=frappe.db.sql(""" select item_code from `tabSerial No` where name='{}' """.format(sn),as_dict=1)
            if len(get_itemss)!=0:
                items.append(get_itemss[0]['item_code'])


        if "Lead with three 0" in keysList:
            sn="000{}".format(i['Lead with one 0'])
            print(sn)
            get_items1=frappe.db.sql(""" select item_code from `tabSerial No` where name='{}' """.format(sn),as_dict=1)
            if len(get_items1)!=0:
                items.append(get_items1[0]['item_code'])


        if "Numbers" in keysList:
            sn=i['Numbers']
            print(sn)
            get_items2=frappe.db.sql(""" select item_code from `tabSerial No` where name='{}' """.format(sn),as_dict=1)
            if len(get_items2)!=0:
                items.append(get_items2[0]['item_code'])

    item=list(set(items))
    print(len(item))
    for j in item:
        if frappe.db.exists("Item",j):
            doc=frappe.get_doc("Item",j)
            get_items2=frappe.db.sql(""" select name from `tabSerial No` where item_code='{}' """.format(j),as_dict=1)
            no=[]
            if len(get_items2)!=0:
                al=frappe.db.sql("""select parent from `tabItem Barcode` where barcode='{}' """.format(get_items2[0]['name']),as_dict=1)
                if len(al)==0:
                    no.append('no')
                    row = doc.append("barcodes", {})
                    row.barcode=get_items2[0]['name']
            if no:
                doc.save()
                frappe.db.commit()

            
