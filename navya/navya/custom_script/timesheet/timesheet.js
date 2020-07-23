frappe.ui.form.on("Timesheet", {
	refresh: function (frm) {
		if(frm.doc.total_hours){
			var result = convert_hour_in_time_format(frm.doc.total_hours)
			frm.set_value("total_working_hour", result);
		}

		$.each(frm.doc.time_logs, function(idx, row){
			var result = convert_hour_in_time_format(row.hours)
	        row.hrs = result
		})
	}
});

frappe.ui.form.on("Timesheet Detail", {
	hours:function(frm, cdt, cdn){
		var child = locals[cdt][cdn];
		var result = convert_hour_in_time_format(child.hours)
		frappe.model.set_value(cdt, cdn, "hrs", result);
		frm.refresh_field('hours')
	}
});

var convert_hour_in_time_format= function(hour) {
	var hours = Math.floor(hour);
    var minutes = Math.round((hour % 1)*100)/100;
    var result = moment(hours + ':' + minutes * 60 + '0',"LT");  
    result = result.toString().slice(15, 21)
    return result
};