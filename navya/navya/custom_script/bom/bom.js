frappe.ui.form.on('BOM', {
	refresh: function(frm) {
		frm.set_query("default_pattern", function(doc) {
			return {
				filters:  { 'docstatus':1,"item_code":cur_frm.doc.item,"sheet_no":4 }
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



//------------
frappe.ui.form.on('BOM', {
	onload(frm) {
	    if(cur_frm.doc.amended_from===undefined && cur_frm.doc.item===undefined && cur_frm.doc.project!==undefined){
	        console.log('testing')
		frm.set_query("item", function() {
                        return {
                                query: "navya.utils.utils.get_item_bom_project",
                                filters: {
                                        project: frm.doc.project
                                        
                                }
                        };
                });
                
	   }
	}
})


frappe.ui.form.on("BOM",{
	item: function(frm,cdt,cdn) {
	    
	        cur_frm.fields_dict['default_pattern'].get_query = function(frm) {
			    	    return {
				    	    	filters: {
					    	    		"item_code":cur_frm.doc.item,
								"docstatus":1,
			        }
		        }
	        }
	    
    
	    let child_doc = locals[cdt][cdn];
	//	if (cur_frm.doc.item==undefined){
		   // alert('aaa')
		   frm.refresh_field("default_pattern");
		frappe.call({
			method: "frappe.client.get_list",
			args: {
				doctype: "Pattern",
				filters: {"item_code":cur_frm.doc.item,
				        "sheet_no":4,
					"docstatus":1,
				},
				fields: ['name']
			},
			callback: function(r) {
			    console.log(r.message,33333333333)
			        frm.set_value("default_pattern", '')
					if(r.message){
							frappe.model.set_value(cdt, cdn, "default_pattern",r.message[0].name)
					
					} frm.refresh_field("default_pattern");
			    
			 
			
			
			 }
			
		
			})
		//	}
		}
})
	
	
	
	frappe.ui.form.on("BOM Item", "item_code", function(frm,cdt,cdn) {

            let row = frappe.get_doc(cdt, cdn);
          	 frappe.call({
					method:"navya.utils.api.fetch_qty_pattern",
				args: {
						ptt:cur_frm.doc.default_pattern,
						item:row['item_code']
			
				}, 
					callback: function(r) { 
							console.log(r.message,22,row['item_code'])
							
							if(r.message){
							    
							    row['qty']=r.message
							}
						

			}
	});
    });





//---------sheet no 4
	frappe.ui.form.on("BOM", "item", function(frm,cdt,cdn) {
				pattern_sheet_no_4(frm)

    });
	
	
function pattern_sheet_no_4(frm){
		cur_frm.fields_dict['default_pattern'].get_query = function(doc) {
		return {
			filters: {
				"sheet_no":4,
				"docstatus":1,
				"item_code":cur_frm.doc.item
			}
		}
	}
			
	
	}
	



frappe.ui.form.on("BOM", "onlaod", function(frm,cdt,cdn) {
				if(cur_frm.doc.item){
					pattern_sheet_no_4(frm)
				}

    });
