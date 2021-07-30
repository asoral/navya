// Copyright (c) 2021, Uttam Energy and contributors
// For license information, please see license.txt
function setFromUser(frm){
	if(frm.doc.from_source=="User"){
		frm.set_df_property("_from", "read_only", 1)
		frm.set_value("_from", frappe.session.user)
		frm.set_value("from_name", frappe.session.user_fullname)
	}
}
frappe.ui.form.on('Transmittal', {
	refresh: function(frm) {
		frm.add_custom_button(__("Email"), function() {
            frappe.call({
				method: "navya.navya.doctype.transmittal.transmittal.send_email",
				args: {
					doc_name : frm.doc.name
				}
			});
		})
	},
	is_external: function(frm) {
		if(frm.doc.is_external!=1){
			// clear external fields
			frm.set_value("from_source", "User")
			frm.set_value("transmittal_type","")
			frm.set_value("against_purchase_order","")
			setFromUser(frm)
		}
	},
	onload: function(frm) {

		if(frm.doc.__islocal){
			setFromUser(frm)
		}

		frm.set_query("deliverable", function() {
			return {
				"filters": {
					"project": frm.doc.project
				}
			}
		})
		frm.fields_dict.drawings.grid.get_field('drawing_id').get_query = function() {
			return {
				"filters": {
					"deliverable": frm.doc.deliverable,
					"project": frm.doc.project,
					"docstatus":1
				}
			}
		}
	},
	onload_post_render: function(frm) {
		cur_frm.get_field("drawings").grid.set_multiple_add("drawing_id", "no_of_copies");
	},

	issued_to_source: function(frm){
		if (frm.doc.issued_to_source == 'Customer'){
            frappe.db.get_value('Customer', frm.doc.issued_to, 'email_id', (values) => {
				frm.set_value("email_id", values.email_id);
			});
		}
		else if (frm.doc.issued_to_source == 'User'){
			if((frm.doc.issued_to).includes("@")){
				frm.set_value("email_id", frm.doc.issued_to);
			}
			if(!(frm.doc.issued_to).includes("@")){
				frm.set_value("issued_to","")
			}
		}
	},
	transmittal_type: function(frm){
		if(frm.doc.transmittal_type=="Inward"){
			frm.set_value("_from","")
			frm.set_value("from_name","")
			frm.add_fetch("against_purchase_order","supplier","_from")
		}else{
			frm.set_value("from_source","User")
			setFromUser(frm)
			frm.set_df_property("issued_to_source",'read_only',0)
		}
		frm.set_value("from_source", frm.doc.transmittal_type=="Inward" ? "Supplier" : "User")
		frm.set_df_property("against_purchase_order","reqd", frm.doc.transmittal_type=="Inward" ? 1:0)
		frm.set_df_property("issued_to_source","hidden", frm.doc.transmittal_type=="Inward" ? 1:0)
		frm.set_df_property("issued_to","hidden", frm.doc.transmittal_type=="Inward" ? 1:0)
		frm.set_df_property("issue_to_name","hidden", frm.doc.transmittal_type=="Inward" ? 1:0)
		frm.set_df_property("issued_to","reqd", frm.doc.transmittal_type=="Inward" ? 0:1)
	}
})

