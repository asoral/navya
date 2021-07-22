frappe.ui.form.on('Project', {
	refresh: function(frm) {
        $('[data-doctype="Sales Order"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.project.project.set_items_on_sales_order",
				frm: cur_frm
			})
        });
        $('[data-doctype="Material Request"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.project.project.set_items_on_material_request",
				frm: cur_frm
			})
        });
		frm.set_query("suggested_fabric", "project_silhoutte", function(doc, cdt, cdn) {
			return {
				filters:  { 'item_group': 'Fabric'}
			};
		});
		frm.set_query("buttons_and_trims", "project_silhoutte", function(doc, cdt, cdn) {
			return {
				filters:  { 'item_group': ['in',['Buckle', 'Button', 'Trim', 'Lace']]}
			};
		});

		if(frm.doc.sales_order){
			frm.set_value('project_name', frm.doc.customer+"-"+frm.doc.sales_order)
		}

	}
});     