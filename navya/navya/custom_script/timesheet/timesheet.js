frappe.ui.form.on("Timesheet", {
	refresh: function (frm) {
		if(frm.doc.total_hours){
			var hours = Math.floor(frm.doc.total_hours);
		    var minutes = Math.round((frm.doc.total_hours % 1)*100)/100;
		    var result = moment(hours + ':' + minutes * 60 + '0',"LT");  
	        result = result.toString().slice(15, 21)
			frm.set_value("total_working_hour", result);
		}
	}
});

frappe.ui.form.on("Timesheet Detail", {
	hours:function(frm, cdt, cdn){
		var child = locals[cdt][cdn];
        var hours = Math.floor(child.hours);
	    var minutes = Math.round((child.hours % 1)*100)/100;
	    var result = moment(hours + ':' + minutes * 60 + '0',"LT");  
        result = result.toString().slice(15, 21)
		frappe.model.set_value(cdt, cdn, "hrs", result);
		frm.refresh_field('hours')

	}
});
