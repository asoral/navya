//cur_frm.dashboard.frm.fields[0].df.hidden=1
frappe.ui.form.on("Task", {
	refresh: function (frm) {
        // $('[data-doctype="Timesheet"]').find(".btn-new").hide()
	
		//check whether the user have closed status of task before open timesheet for current task
		var login_user = frappe.session.user;
		frappe.call({
			method: "navya.navya.custom_script.task.task.check_for_previous_task_status",
			args: {
				login_user : login_user,
				doc_name : frm.doc.name
			},
			callback: function(r) {
				console.log(r.message)
				if(r.message) {
					// console.log("/////////r.message", r.message.length)
				}
				else{
					$('[data-doctype="Timesheet"]').find(".btn-new").on("click", function(){
						if (frappe.model.can_create("Timesheet")) {
							frappe.model.open_mapped_doc({
								method: "navya.navya.custom_script.task.task.open_timesheet",
								frm: cur_frm
							})
						}
						else{
							frappe.msgprint("You do not have sufficient permission")
						}
				    });
				}
			}
		});
	},
});

