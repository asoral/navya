// Copyright (c) 2021, Indictrans and contributors
// For license information, please see license.txt

frappe.ui.form.on('Pattern', {
	onload: function(frm) {
		// should never check public
		frm.fields_dict["pattern_image"].df.is_private = 1;

		frm.set_query("task", function() {
			return {
				"filters": {
					"project": frm.doc.project
				}
			}
		})
	
		// clear attachment field during amend and duplicate
		if(frm.doc.__islocal && frm.doc.pattern_image){
			frm.set_value("pattern_image","")
		}
		if(frm.doc.__islocal && frm.doc.file){
			frm.set_value("file","")
		}				
	},
	refresh: function(frm){
		var pt_check=[]
		var count=0;
		//--------------------------
			frappe.call({
					"method": "navya.api_folder.py.pattern.pattern_not_Approved_old",
					args: {
						'item':cur_frm.doc.item_code
						},
							callback:function(r){
							console.log(r.message,"shet add")
							if(r.message==1){
								count+=1
								console.log('aedsss')
								pt_check.push("hey")
				}
					}
				});


		//-----------------------
		console.log(count,"check")
		if(frm.doc.__islocal!=1 && pt_check.length==0){
			frm.add_custom_button(__("Add Sheet"), function() {
				//frappe.db.get_value("Pattern",{"item_code":frm.doc.item_code},['sheet_no','workflow_state','name'], resp=> {
 	        //console.log(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>",resp.name)
					//frappe.throw("block")
 	   // })
			//frm.add_custom_button(__("Add Sheet"), function() {	
				let fn = function(newdoc){
					newdoc.is_group = 0
					newdoc.parent_pattern = frm.doc.parent_pattern ? frm.doc.parent_pattern: frm.doc.name
					newdoc.sheet_no = frm.doc.sheet_no+1
                   			newdoc.patterns = ""
					}
						frm.copy_doc(fn,1)
						frappe.utils.play_sound("click")
			//})
			})
		}
		
		$.each(frm.doc.patterns, function(i,d){
			d.pattern_name = frm.doc.pattern_name + '-P-'+ d.idx
		});
        frm.refresh_field("patterns")

	},
	is_customer_provided: function(frm){
		if (frm.doc.is_customer_provided == 1){
			frm.set_value("type", "External")
		}
		else{
			frm.set_value("type", "Internal")
		}

	},
	customer: function(frm){
		frappe.call({
			method: "frappe.client.get_list",
			args: {
				doctype: "Sales Order",
				order_by: "name",
				fields: ["name"],
				filters: [["Sales Order", "customer", "=", frm.doc.customer]]
			},
			callback: function (data) {
				if (data) {
					let customer_list = (data.message || []).map(function(d){ return d.name; });
					frm.set_query('customer_order_number', function() {
						return {
							filters: { 'name': ['in', customer_list]}
						};
					});
				}
			}
		});
	}
});




//-------------



frappe.ui.form.on("Pattern",{
		refresh: function(frm,cdt,cdn) {
		    if(cur_frm.doc.docstatus!=1 && cur_frm.doc.__islocal==undefined && cur_frm.doc.customer_order_number){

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

//------------------
frappe.ui.form.on("Pattern", "before_save", function(frm) {
			var demo=[]
			if(cur_frm.doc.__islocal){
				//console.log("aaaaaaaaa")
			frappe.call({
				"method": "navya.api_folder.py.api.sheet_no_approved_manual",
				args: {
					'item_code':cur_frm.doc.item_code,
					"sheet":cur_frm.doc.sheet_no,
					"data":4

						},
							callback:function(r){
								console.log(r.message,'manauww')
								if(r.message==1){
									demo.push("hello")	
								//throw("Cannot link cancelled document")


								}
								 
  
			
					}
				});
				if (demo.length!=0){
					var sheet=cur_frm.doc.sheet_no-1
					var msg="Sheet  is not approved.:-" + sheet
				//	frappe.msgprint(msg)
					frappe.throw(msg) 

				}
            	}
          });

