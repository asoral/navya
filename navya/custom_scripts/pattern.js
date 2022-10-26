
 
frappe.ui.form.on("Pattern",{
		refresh: function(frm,cdt,cdn) {
		    if(cur_frm.doc.docstatus!=1){
		    
		   frm.add_custom_button(__('Timesheet'), function() {
				frappe.route_options = {
					pattern: frm.doc.name,
					parent_project:frm.doc.project
				}
				frappe.set_route('Form',"Timesheet","new-timesheet");
				frappe.utils.play_sound("click")
			});
			
		    }
		}
		
		
		
})

frappe.ui.form.on("Pattern", {
onlaod:function(frm) {
		alert("hello")
 		//$('.form-attachments').hide(); 
 	}
 });


// frappe.ui.form.on('Pattern', {
//         	refresh(frm) {
// 	             if(cur_frm.doc.__islocal===undefined){
// 		            cur_frm.add_custom_button(__('Transmittal'),
// 		        function() {
// 		            	frappe.model.open_mapped_doc({
// 				            method:"navya.utils.utils.transmittal_from_pattern",
// 			                frm:cur_frm
// 			            })
// 			        }, __("Make"));
			
// 	}
// 	}
	
	
// 	})


