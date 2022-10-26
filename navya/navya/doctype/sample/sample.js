// Copyright (c) 2021, Indictrans and contributors
// For license information, please see license.txt
// function hasExtensions(filename, exts){
//     return (new RegExp("(" + exts.join("|").replace(/\./g, '\\.') + ')$')).test(filename)
// }
frappe.ui.form.on('Sample', {
	onload: function(frm) {

		// should never check public
		frm.fields_dict["sample_image"].df.is_private = 1;

		frm.set_query("task", function() {
			return {
				"filters": {
					"project": frm.doc.project
				}
			}
		})
	
		// clear attachment field during amend and duplicate
		if(frm.doc.__islocal && frm.doc.sample_image){
			frm.set_value("sample_image","")
		}
		if(frm.doc.__islocal && frm.doc.file){
			frm.set_value("file","")
		}				
	},

	refresh: function(frm){
		if(cur_frm.doc.__islocal==1){
			cur_frm.doc.samples[0].idx=1

		}
		// frm.set_df_property("file", "reqd", frm.doc.__islocal ? 0 : 1)
		if (frm.doc.rate && frm.doc.qty){
			frm.set_value("total_amount", frm.doc.rate * frm.doc.qty)
		}
        if (frm.doc.samples.length > 0){
			$.each(frm.doc.samples, function(i,d){
				d.sample_name = frm.doc.sample_name + '-S-'+ d.idx
			});
	        frm.refresh_field("samples")
		}
		if(frm.doc.__islocal!=1){
			frm.add_custom_button(__("Add Sheet"), function() {
				let fn = function(newdoc){
					newdoc.is_group = 0
					newdoc.parent_sample = frm.doc.parent_sample ? frm.doc.parent_sample: frm.doc.name
					newdoc.sheet_no = frm.doc.sheet_no+1
					newdoc.samples = ""
				}
				frm.copy_doc(fn,1)
				frappe.utils.play_sound("click")
			})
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

