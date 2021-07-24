frappe.ui.form.on('BOM', {
	refresh: function(frm) {
		frm.set_query("default_pattern", function(doc) {
			return {
				filters:  { 'docstatus':1 }
			};
		});
		frm.set_query("drawing", function(doc) {
			return {
				filters:  { 'docstatus':1 }
			};
		});
		frm.set_query("default_sample", function(doc) {
			return {
				filters:  { 'docstatus':1 }
			};
		});
	}
});     