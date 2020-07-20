frappe.ui.form.on("Task", {
	refresh: function(frm){
		 $('.btn-new').hide()
	},
	
	onload: function (frm) {
		frm.add_custom_button(__("Timesheet"), function() {
			frm.trigger("open_timesheet");
	    }, __("Make"));
	},

	open_timesheet: function(frm){
		if (frappe.model.can_create("Timesheet")) {
			frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.task.task.open_timesheet",
				frm: cur_frm
			})
		}
		else{
			frappe.msgprint("You do not have sufficient permission")
		}
	}
});

