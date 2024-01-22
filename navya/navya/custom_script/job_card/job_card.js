//cur_frm.add_fetch('employee','employee_name','employee_name');

// frappe.ui.form.on('Job Card', {
// 	refresh(frm) {
// 		cur_frm.add_fetch('operation',  'employee',  'employee');
// 	}
// })

// frappe.ui.form.on('Job Card', {
// 	workstation(frm,cdt,cdn) {
// 	    var d={};
// 	    d['employee']=cur_frm.doc.employeee
// 	   var  d_emp=[]
// 	    d_emp.push(d)
// 	    console.log(d,233)
// 	    console.log(d_emp,22222)
	    
// 	    //cur_frm.add_fetch('operation',  'employee',  'default_employee');
// 	    frappe.model.set_value(cdt,cdn, "employee",d_emp);
// 	    frm.save();

// 	}
// })




// frappe.ui.form.on("Job Card Time Log", {
//     time_logs_remove: function(frm,cdt,cdn){
//       frappe.call({
// 		method: "navya.utils.custom.idx_row_job_card",
// 		args: {
// 			cdt:cdt,
// 			cdn:cdn
// 		},
// 		always: function(r){
// 		    if(r.message==1){
// 		       	frappe.msgprint("You cannot delete this row");
// 		       	frm.reload_doc()
// 		    }
// 		}
// 	  })
//     }
// });

// frappe.ui.form.on("Job Card Time Log", {
//     employee: function(frm,cdt,cdn){
//       frappe.call({
// 		method: "navya.utils.custom.idx_row_job_card",
// 		args: {
// 			cdt:cdt,
// 			cdn:cdn
// 		},
// 		always: function(r){
// 		    if(r.message==1){
// 		       	frappe.msgprint("You cannot change this field");
// 		       	frm.reload_doc()
// 		    }
// 		}
// 	  })
//     }
// });













// frappe.ui.form.on("Job Card Time Log", {
//     from_time: function(frm,cdt,cdn){
// 		let row = frappe.get_doc(cdt, cdn);
// 		console.log(row['from_time'],22)
//       frappe.call({
// 		method: "navya.api_folder.py.api.timesheet_overlap_from_js",
// 		args: {
// 			"from_time":row['from_time']
// 		},
// 		callback: function(r){
// 		    console.log(r.message[0],33)
// 		    var name=r.message[1]
// 		    if(r.message[0]==1){
// 		        //cur_frm.doc.time_logs[-1].from_time=undefined
// 		        var msg=`from Time overlap with Timesheet-${name}`
// 		      //  cur_frm.get_field("from_time").grid.grid_rows[row['idx']].remove();
// 		        frappe.throw(msg)
// 		       // cur_frm.get_field("from_time").grid.grid_rows[row['idx']].remove();
// 		        return
// 		    }else if(r.message[0]==2){
// 		        //cur_frm.doc.time_logs[row['idx']].from_time=undefined
// 		        var msg=`from Time overlap with job card-${name}`
// 		      //  cur_frm.get_field("from_time").grid.grid_rows[row['idx']].remove();
// 		        frappe.throw(msg)
// 		        //cur_frm.get_field("from_time").grid.grid_rows[row['idx']].remove();
// 		        return
		        
		        
// 		    }
		    
// 		}
// 	  })
//     }
// });




frappe.ui.form.on("Job Card", "before_save", function(frm) {
	if(cur_frm.doc.employee.length==0){
		frappe.throw("Please Select Employee")
	
	}
	if(cur_frm.doc.employee.length!=0){
        if(cur_frm.doc.employee[0].employee=="undefined"){
    		frappe.throw("Please Select Employee")
        }
	
	}
           
});


//--------------
//  frappe.ui.form.on("Job Card",{
 //		refresh: function(frm,cdt,cdn) {
 //		    if(cur_frm.doc.docstatus!=1){
		    
 //		   frm.add_custom_button(__('Timesheet'), function() {
 //				frappe.route_options = {
 //					job_card: frm.doc.name
 //				}
 //				frappe.set_route('Form',"Timesheet","new-timesheet");
 //			});
//			 		    }
 //		}
		
 //})



frappe.ui.form.on('Job Card', {
        	refresh(frm) {
	             if(cur_frm.doc.__islocal===undefined){
		            cur_frm.add_custom_button(__('Purchase Order'),
		        function() {
		            	frappe.model.open_mapped_doc({
				            method:"navya.api_folder.py.api.make_po",
			                frm:cur_frm
			            })
	
		        }, __("Make"));

			//-----------
			cur_frm.add_custom_button(__('Issue'),
                        	function() {
                                	frappe.model.open_mapped_doc({
                                        	    method:"navya.api_folder.py.job_card.make_issue_jc",
                                        	    frm:cur_frm
                                    })
                                }, __("Make"));




		//--------

	}
	}


	})

