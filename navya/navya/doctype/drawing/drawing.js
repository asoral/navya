// Copyright (c) 2021, Indictrans and contributors
// For license information, please see license.txt
// Copyright (c) 2021, Uttam Energy and contributors
// For license information, please see license.txt

// function hasExtensions(filename, exts){
//     return (new RegExp("(" + exts.join("|").replace(/\./g, '\\.') + ')$')).test(filename)
// }
//cur_frm.add_fetch("task","item_code","item_code")
//cur_frm.add_fetch("task","unit","unit")
//cur_frm.add_fetch("task","qty","qty")
frappe.ui.form.on('Drawing', {
	onload: function(frm) {
		// should never check public
		frm.fields_dict["drawing_image"].df.is_private = 1;

		frm.set_query("task", function() {
			return {
				"filters": {
					"project": frm.doc.project
				}
			}
		})
	
		// clear attachment field during amend and duplicate
		if(frm.doc.__islocal && frm.doc.drawing_image){
			frm.set_value("drawing_image","")
		}
		if(frm.doc.__islocal && frm.doc.file){
			frm.set_value("file","")
		}				
	},
	refresh: function(frm){
		$('[data-doctype="Transmittal"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.doctype.drawing.drawing.set_drawings_on_transmittal",
				frm: cur_frm
			})
        });
        // $('[data-doctype="Timesheet"]').find(".btn-new").on("click", function(){
        	// alert("sdddff")
	  //       frappe.model.open_mapped_doc({
			// 	method: "navya.navya.doctype.drawing.drawing.set_project_on_timesheet",
			// 	frm: cur_frm
			// })
        // });
		// frm.set_df_property("file", "reqd", frm.doc.__islocal ? 0 : 1)
		if(frm.doc.__islocal!=1){
			frm.add_custom_button(__("Add Sheet"), function() {
				let fn = function(newdoc){
					newdoc.is_group = 0
					newdoc.parent_drawing = frm.doc.parent_drawing ? frm.doc.parent_drawing: frm.doc.name
					newdoc.sheet_no = frm.doc.sheet_no+1
					// cur_frm.refresh_fields("drawings"); 
					// $.each(frm.doc.drawings, function(i,d){
					// 	i.drawing_name = ""
					// 	i.drawing_attachment = ""
					// 	i.created_by = ""
					// 	i.created_on = ""
					// 	i.is_approved = ""
					// 	i.comment = ""
					// });
				}
				frm.copy_doc(fn,1)
				frappe.utils.play_sound("click")
			})
		}
		
		$.each(frm.doc.drawings, function(i,d){
			d.drawing_name = frm.doc.drawing_name + '-DWG-'+ d.idx
			frm.set_df_property( "read_only", 1)
		});
        frm.refresh_field("drawings")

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
