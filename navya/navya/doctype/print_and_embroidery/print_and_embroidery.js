// Copyright (c) 2021, Indictrans and contributors
// For license information, please see license.txt

frappe.ui.form.on('Print and Embroidery', {
	onload: function(frm) {
		// should never check public
		frm.fields_dict["print_embroidery_image"].df.is_private = 1;

		frm.set_query("task", function() {
			return {
				"filters": {
					"project": frm.doc.project
				}
			}
		})
	
		// clear attachment field during amend and duplicate
		if(frm.doc.__islocal && frm.doc.print_embroidery_image){
			frm.set_value("print_embroidery_image","")
		}
		if(frm.doc.__islocal && frm.doc.file){
			frm.set_value("file","")
		}				
	},
	refresh: function(frm){
		// $('[data-doctype="Transmittal"]').find(".btn-new").on("click", function(){
	 //        frappe.model.open_mapped_doc({
		// 		method: "navya.navya.doctype.drawing.drawing.set_drawings_on_transmittal",
		// 		frm: cur_frm
		// 	})
  //       });
		// frm.set_df_property("file", "reqd", frm.doc.__islocal ? 0 : 1)
		if(frm.doc.__islocal!=1){
			frm.add_custom_button(__("Add Sheet"), function() {
				let fn = function(newdoc){
					newdoc.is_group = 0
					newdoc.parent_print_and_embroidery = frm.doc.parent_print_and_embroidery ? frm.doc.parent_print_and_embroidery: frm.doc.name
					newdoc.sheet_no = frm.doc.sheet_no+1
				}
				frm.copy_doc(fn,1)
				frappe.utils.play_sound("click")
			})
		}
		
		$.each(frm.doc.prints_and_embroideries, function(i,d){
			d.print_embroidery_name = frm.doc.print_embroidery_name + '-PE-'+ d.idx
		});
        frm.refresh_field("prints_and_embroideries")

	},
	is_customer_provided: function(frm){
		if (frm.doc.is_customer_provided == 1){
			frm.set_value("type", "External")
		}
		else{
			frm.set_value("type", "Internal")
		}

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

