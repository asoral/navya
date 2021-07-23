frappe.ui.form.on("Sales Order", {
	refresh: function(frm) {
        $('[data-doctype="Project"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.sales_order.sales_order.add_items_on_project",
				frm: cur_frm
			})
        });
    }
});
