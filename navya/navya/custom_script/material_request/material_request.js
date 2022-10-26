frappe.ui.form.on('Material Request', {
	refresh: function(frm) {
	        $('[data-doctype="Project"]').find(".btn-new").on("click", function(){
		        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.material_request.material_request.set_items_on_project",
				frm: cur_frm
			})
	        });
	}
});