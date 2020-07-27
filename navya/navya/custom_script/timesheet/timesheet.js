frappe.ui.form.on("Timesheet", {
	refresh: function (frm) {
		if(frm.doc.total_hours){
			var result = convert_hour_in_time_format(frm.doc.total_hours)
			frm.set_value("total_working_hour", result);
		}

		$.each(frm.doc.time_logs, function(idx, row){
			var result = convert_hour_in_time_format(row.hours)
	        row.hrs=result;
	        frm.refresh_field('hrs')
		})
	}
});

frappe.ui.form.on("Timesheet Detail", {
	hours:function(frm, cdt, cdn){
		var child = locals[cdt][cdn];
		var result = convert_hour_in_time_format(child.hours)
		frappe.model.set_value(cdt, cdn, "hrs", result);
		frm.refresh_field('hrs')
		var from_t_hour = moment(child.from_time).format("HH")
		var to_t_hour = moment(child.to_time).format("HH")
		var from_t_min = moment(child.from_time).format("mm")
		var to_t_min = moment(child.to_time).format("mm")
		if ((from_t_min)-(to_t_min) == 0){
			var diff_in_hour = (from_t_hour)-(to_t_hour)
			var result = diff_in_hour.toString().replace('-','')+":00"
			frappe.model.set_value(cdt, cdn, "hrs", result);
			frm.refresh_field('hrs')
		}
		var diff_in_hour = (from_t_hour)-(to_t_hour)
		var diff_in_min = (from_t_min)-(to_t_min)
		if (from_t_hour > to_t_hour){
			if (from_t_min > to_t_min){
				var result = "-"+diff_in_hour+":"+diff_in_min
				frappe.model.set_value(cdt, cdn, "hrs", result);
				frm.refresh_field('hrs')
			}
			else{
				var result = "-"+diff_in_hour+":00"
				frappe.model.set_value(cdt, cdn, "hrs", result);
				frm.refresh_field('hrs')
			}
		}
		else if((from_t_hour == to_t_hour) && (from_t_min > to_t_min)){
			var result = "-00:"+diff_in_min
				frappe.model.set_value(cdt, cdn, "hrs", result);
				frm.refresh_field('hrs')
		 }
		if (!child.hrs){
			var result = (child.hours).toString().replace('.',':')
			frappe.model.set_value(cdt, cdn, "hrs", result);
		}		
	}
});

var convert_hour_in_time_format= function(hour) {
	var hours = Math.floor(hour);
    var minutes = Math.round((hour % 1)*100)/100;
    var result = moment(hours + ':' + minutes * 60 + '0',"LT");  
    result = result.toString().slice(15, 21)
    return result
};