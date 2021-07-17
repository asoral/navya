frappe.ui.form.on('Project', {
	refresh: function(frm) {
        $('[data-doctype="Sales Order"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.project.project.set_items_on_sales_order",
				frm: cur_frm
			})
        });
	}
});