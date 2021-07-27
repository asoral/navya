frappe.ui.form.on("Timesheet", {
	refresh: function (frm) {
		if(frm.doc.drawing){
			console.log("ddddddddd")
            frm.add_fetch("drawing","project","project")
  //           console.log("////////frm.doc.drawing", frm.doc.drawing)
  //           // var project = frappe.db.get_value('Drawing', frm.doc.drawing, 'project')
  //           frappe.call({
		// 		method: "frappe.client.get_value",
		// 		args: {
		// 			doctype: "Drawing",
		// 			filters: {"name": frm.doc.drawing},
		// 			fieldname: "project"
		// 		},
		// 		callback: function(r){
		// 			if(r.message){
		// 				console.log("########r.message",r.message)
		// 				// frm.set_value("project", r.message.project);
		// 				frappe.model.set_value(frm.doc.doctype, frm.doc.name, "project", r.message.project);
		// 			}
		// 		}
		// 	});
            // console.log("!!!!!!!!!11project ", project)
   //          frappe.db.get_value('Drawing', frm.doc.drawing, 'project', (values) => {
   // 				frm.set_value("project", values.project);
			// });
		}
		if(frm.doc.total_hours){
			var result = convert_hour_in_time_format(frm.doc.total_hours)
			frm.set_value("total_working_hour", result);
		}
		console.log("////////////frm.doc.time_logs", frm.doc.time_logs.length)
        if(frm.doc.time_logs.length > 0){
        	$.each(frm.doc.time_logs, function(idx, row){
				var result = convert_hour_in_time_format(row.hours)
		        row.hrs=result;
		        frm.refresh_field('hrs')
			})
        }
		
		
		// if(frm.doc.sample){
  //           frm.add_fetch("sample","project","project")
		// }
		// if(frm.doc.pattern){
  //           frm.add_fetch("pattern","project","project")
		// }
		// if(frm.doc.print_and_embroidery){
  //           frm.add_fetch("print_and_embroidery","project","project")
		// }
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