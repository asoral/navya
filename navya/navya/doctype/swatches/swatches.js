// Copyright (c) 2021, Indictrans and contributors
// For license information, please see license.txt

frappe.ui.form.on('Swatches', {
	supplier: function(frm) {
        if (frm.doc.supplier){
			frappe.call({
				method: "frappe.client.get_value",
				args: {
					doctype: "Purchase Order",
					fieldname: "address_display",
					filters: { 'supplier': ['=', frm.doc.supplier]}
				},
				callback: function (r) {
					if (r) {
						var address_display = (r.message.address_display).replace('<br>', '\n')
						frm.doc.supplier_address = address_display
						refresh_field('supplier_address');
					}
				}
			});
		}
	},
	onload: function(frm) {
		// should never check public
		frm.fields_dict["swatches_image"].df.is_private = 1;
	
		// clear attachment field during amend and duplicate
		if(frm.doc.__islocal && frm.doc.swatches_image){
			frm.set_value("swatches_image","")
		}
	},
	refresh: function(frm){
		if (frm.doc.item_code){
			frappe.call({
				method: "frappe.client.get_value",
				args: {
					doctype: "Item",
					fieldname: "name",
					filters: { 'item_group': ['=', "Swatches"], 'has_variants': ['=', 1]}
				},
				callback: function (r) {
					if (r) {
						frappe.call({
							method: "navya.navya.doctype.swatches.swatches.get_variants",
							args: {
								'variant_of': frm.doc.item_code
							},
							callback: function (data) {
								if (data) {
									cur_frm.clear_table("swatches");
									data.message.forEach(function(element) {
								      	var childTable = cur_frm.add_child("swatches");
								      	childTable.swatches_code=element.item_code
				                        childTable.swatches_name=element.item_name
				                        childTable.swatches_attachment=element.image
				                        childTable.created_on=element.creation
									});
									refresh_field('swatches');
								}
							}
						});
					}
				}
			});
		}
		if (frm.doc.rate && frm.doc.qty){
			frm.set_value("total_amount", frm.doc.rate * frm.doc.qty)
		}

		if(frm.doc.__islocal!=1){
			frm.add_custom_button(__("Add Sheet"), function() {
				let fn = function(newdoc){
					newdoc.is_group = 0
					newdoc.parent_swatches = frm.doc.parent_swatches ? frm.doc.parent_swatches: frm.doc.name
					newdoc.sheet_no = frm.doc.sheet_no+1
					newdoc.swatches = ""
				}
				frm.copy_doc(fn,1)
				frappe.utils.play_sound("click")
			})
		}
		// $.each(frm.doc.swatches, function(i,d){
		// 	d.swatches_name = frm.doc.swatches_name + '-S-'+ d.idx
		// });
  //       frm.refresh_field("swatches")
        

	},
	customer: function(frm){
		frappe.call({
			method: "frappe.client.get_list",
			args: {
				doctype: "Sales Order",
				order_by: "name",
				fields: ["name"],
				filters: [["Sales Order", "customer", "=", frm.doc.customer]]
			},
			callback: function (data) {
				if (data) {
					let customer_list = (data.message || []).map(function(d){ return d.name; });
					frm.set_query('customer_order_number', function() {
						return {
							filters: { 'name': ['in', customer_list]}
						};
					});
				}
			}
		});
	}
});
