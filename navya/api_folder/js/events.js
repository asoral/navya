frappe.ui.form.on('Events', {
	//  refresh: function(frm) {

	// }
	refresh: function(frm) {
		if (frm.doc.docstatus == 0) {
			frm.add_custom_button(__('Opportunity'), function() {
				frm.trigger("get_from_items");
			}, __("Get items from"));

			frm.trigger('remove_button');
		}


		

		
	},
	remove_row_if_empty: function(frm) {
		// remove if first row is empty
		if (frm.doc.event_item.length > 0 && !frm.doc.event_item[0].item_code) {
			frm.doc.event_item = [];
		}
		if (frm.doc.event_items.length > 0 && !frm.doc.event_items[0].item_code) {
			frm.doc.event_items = [];
		}
	},

	remove_button: function(frm) {
		// remove custom button of order type that is not imported

		let label = ["Opportunity"];

		// if (frm.doc.references.length > 0) {
		// 	label = label.reduce(x => {
		// 		x!= frm.doc.payment_order_type;
		// 		return x;
		// 	});
			frm.remove_custom_button(label, "Get from");
		//}
	},

	get_from_items: function(frm) {
		frm.trigger("remove_row_if_empty");
		erpnext.utils.map_current_doc({
			method: "navya.api_folder.py.api.fetch_item_in_sales_partner",
			source_doctype: "Payment Order",
			target: frm,
			setters: {
				party: frm.doc.supplier || ""
			},
			get_query_filters: {
				docstatus: 1
			}
		});
	}
})
	


