frappe.ui.form.on("Sales Order", {
	refresh: function(frm) {
		//alert("hellotes565")
        $('[data-doctype="Project"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.sales_order.sales_order.add_items_on_project",
				frm: cur_frm
			})
        });
    }
});

//---------------
frappe.ui.form.on("Sales Order", "transaction_date", function(frm){
  var delivery_date = frappe.datetime.add_days(frm.doc.transaction_date, 21); 
  frm.set_value("delivery_date", delivery_date);
 });
 
frappe.ui.form.on("Sales Order",{
	silhouette: function(frm,cdt,cdn) {
	    cur_frm.clear_table("measurements")
	    let child_doc = locals[cdt][cdn];
		//if (cur_frm.doc.__islocal!=undefined){
		frappe.call({
			method: "frappe.client.get_list",
			args: {
				doctype: "Measurements",
				filters: {"silhouette":cur_frm.doc.silhouette},
				fields: ['name']
			},
			callback: function(r) {
			    console.log(r.message,'dd')
			    var i=-1;
			 //   for (var i=0, l=r.message.length; i<=l-1; i++){
			 //            var childTable = cur_frm.add_child("items");
			 //            childTable.item_code=r.message[i].name
			 //            cur_frm.refresh_fields("items");
			    
			        
			 //   }
			 
			 $.each(r.message, function(i,row) {  
			            frm.refresh_field("measurements")
        		        var child_add = cur_frm.add_child("measurements");
				        child_add.parameter= row.name;
				        console.log(row)
			        	//frappe.model.set_value(child_doc.doctype, child_doc.name, "item_code", row.);
	        	              
			});
                        frm.refresh_fields("measurements");
			
			 }
			
		
			})
		//	}
			var tbl = frm.doc.measurements || [];
            var k = tbl.length;
            while (k--)
                {
                     if(tbl[k].parameter ===undefined)
                 {
                     cur_frm.get_field("measurements").grid.grid_rows[k].remove();
              }
            }

	}
})


frappe.ui.form.on("Sales Order", "validate", function(frm,cdt,cdn) {

		let row = frappe.get_doc(cdt, cdn);
		//let vl=row['item_code']
		if(cur_frm.doc.status=='Draft' ){
		frappe.call({
			"method": "navya.utils.utils.update_measurements",
			args: {
				'items':cur_frm.doc.measurements,
				"customer":cur_frm.doc.customer,
				"doctype":cur_frm.doc.doctype,
				"silhouette":cur_frm.doc.silhouette,
				},
		callback:function(r){
				console.log(r.message,'pk')
				//frappe.model.set_value(cdt,cdn,'qty',r.message);

	
			}
	});

}
});


// frappe.ui.form.on('Sales Order', {
//  	onload(frm) {
// 		$("[data-doctype='Delivery Note']").hide();
 		
//  	}
// })




// frappe.ui.form.on('Sales Order', {
// 	validate(frm) {
// 	    if(cur_frm.doc.__islocal==undefined && cur_frm.doc.docstatus==1){
// 				frappe.call({
// 				"method": "navya.utils.utils.project_save_item",
// 				args: {
// 					'project':cur_frm.doc.project,
// 					"items":cur_frm.doc.items,
// 					"so":cur_frm.doc.name,
// 						},
// 							callback:function(r){
								
  
			
// 					}
// 				});
		
	
	    
		
// 	}
// 	}



// frappe.ui.form.on("Sales Order", "delivery_type", function(frm,cdt,cdn) {
//         if (cur_frm.doc.delivery_type=="Will come for trial") {
//             console.log('aaa')
//             frappe.model.set_value(cdt, cdn, "delivery_warehouse","New added rack");
        
// 		    	$.each(frm.doc.items || [], function(i, d) {
// 		            	if(!d.warehouse) d.warehouse = frm.doc.delivery_warehouse;
// 		});
		    
//         }else if(cur_frm.doc.delivery_type=="Courier"){
// 					frappe.model.set_value(cdt, cdn, "delivery_warehouse","Courier Station");
// 					$.each(frm.doc.items || [], function(i, d) {
// 		            	if(!d.warehouse) d.warehouse = frm.doc.delivery_warehouse;
// 		});
		
		
// 		}
//     });
// // })



// frappe.ui.form.on("Sales Order Item", {
// 	item_code: function(frm,cdt,cdn) {
// 		var row = locals[cdt][cdn];
// 		if (frm.doc.delivery_warehouse) {
// 			row.warehouse = frm.doc.delivery_warehouse;
// 			refresh_field("warehouse", cdn, "items");
// 		} else {
// 			frm.script_manager.copy_from_first_row("items", row, ["warehouse"]);
// 		}
// 	},
// 	delivery_date: function(frm, cdt, cdn) {
// 		if(!frm.doc.delivery_warehouse) {
// 			erpnext.utils.copy_value_in_all_rows(frm.doc, cdt, cdn, "items", "delivery_warehouse");
// 		}
// 	}
// });


frappe.ui.form.on('Sales Order', {
	refresh(frm,cdt,cdn) {
		cur_frm.fields_dict['silhouette_template'].get_query = function(doc) {
		return {
			filters: {
				"has_variants":1
		}
	}
}
			
	
}
})


// frappe.ui.form.on("Sales Order",{
// 	customer: function(frm,cdt,cdn) {
	   
// 	    let child_doc = locals[cdt][cdn];
// 	if (cur_frm.doc.__islocal!=undefined ){
// 	    cur_frm.clear_table("measurements");
// 		frappe.call({
// 			method: "frappe.client.get",
// 			args: {
// 				doctype: "Customer",
// 				filters: {"name":cur_frm.doc.customer},
// 				fields: ['*']
// 			},
// 			callback: function(r) {
// 			    console.log(r.message,'dd')
// 				frappe.model.set_value(cdt, cdn, "silhouette", r.message.silhouette);
// 			    var i=-1;
// 			 //   for (var i=0, l=r.message.length; i<=l-1; i++){
// 			 //            var childTable = cur_frm.add_child("items");
// 			 //            childTable.item_code=r.message[i].name
// 			 //            cur_frm.refresh_fields("items");
			    
			        
// 			 //   }
			 
// 			 $.each(r.message.measurement, function(i,row) {  
			           
//         		        var child_add = cur_frm.add_child("measurements");
// 				        child_add.parameter= row.parameter;
// 				        child_add.round=row.round;
// 				        child_add.label=row.label;
				       
				        
// 				        console.log(row)
// 			        	//frappe.model.set_value(child_doc.doctype, child_doc.name, "item_code", row.);
	        	              
// 			});
//                         frm.refresh_fields("measurements");
			
// 			 }
			
		
// 			})
// 			}
// 			var tbl = frm.doc.measurements || [];
//             var k = tbl.length;
//             while (k--)
//                 {
//                      if(tbl[k].parameter ===undefined)
//                  {
//                      cur_frm.get_field("measurements").grid.grid_rows[k].remove();
//               }
//             }

// 	}
// })




// frappe.ui.form.on("Sales Order",{
// 	refresh: function(frm,cdt,cdn) {
	   
// 	    let child_doc = locals[cdt][cdn];
// 	if (cur_frm.doc.__islocal!=undefined && cur_frm.doc.quotation){
// 	    //console.log("eeeeeeeeeeeeeeee")
// 	    cur_frm.clear_table("measurements");
// 		frappe.call({
// 			method: "frappe.client.get",
// 			args: {
// 				doctype: "Quotation",
// 				filters: {"party_name":cur_frm.doc.customer},
// 				fields: ['*']
// 			},
// 			callback: function(r) {
// 			    console.log(r.message,'245 quotation')
// 				frappe.model.set_value(cdt, cdn, "silhouette", r.message.silhouette);
// 			    var i=-1;
// 			 //   for (var i=0, l=r.message.length; i<=l-1; i++){
// 			 //            var childTable = cur_frm.add_child("items");
// 			 //            childTable.item_code=r.message[i].name
// 			 //            cur_frm.refresh_fields("items");
			    
			        
// 			 //   }
			 
// 			 $.each(r.message.measurement, function(i,row) {  
			           
//         		        var child_add = cur_frm.add_child("measurements");
// 				        child_add.parameter= row.parameter;
// 				        child_add.round=row.round;
// 				        child_add.label=row.label;
				       
				        
// 				        console.log(row)
// 			        	//frappe.model.set_value(child_doc.doctype, child_doc.name, "item_code", row.);
	        	              
// 			});
//                         frm.refresh_fields("measurements");
			
// 			 }
			
		
// 			})
// 			}
// 			var tbl = frm.doc.measurements || [];
//             var k = tbl.length;
//             while (k--)
//                 {
//                      if(tbl[k].parameter ===undefined)
//                  {
//                      cur_frm.get_field("measurements").grid.grid_rows[k].remove();
//               }
          
// 			}

// 	}
// })




frappe.ui.form.on("Sales Order",{
	customer: function(frm,cdt,cdn) {
	
		//	if (cur_frm.doc.__islocal!=undefined){
				 cur_frm.clear_table("measurements");
		frappe.call({
			method: "frappe.client.get",
			args: {
				doctype: "Customer",
				filters: {"name":cur_frm.doc.customer},
				fields: ['*']
			},
			callback: function(r) {
			    console.log(r.message,'dd')
			    console.log(r.message.measurement,'dd')
				frappe.model.set_value(cdt, cdn, "silhouette", r.message.silhouette);
			    var i=-1;
			 //   for (var i=0, l=r.message.length; i<=l-1; i++){
			 //            var childTable = cur_frm.add_child("items");
			 //            childTable.item_code=r.message[i].name
			 //            cur_frm.refresh_fields("items");
			    
			        
			 //   }
			 
			 $.each(r.message.measurement, function(i,row) {  
			           
        		        var child_add = cur_frm.add_child("measurements");
				        child_add.parameter= row.parameter;
				        child_add.round=row.round;
				        child_add.label=row.label;
				       
				        
				        console.log(row)
			        	//frappe.model.set_value(child_doc.doctype, child_doc.name, "item_code", row.);
	        	              
			});
                        frm.refresh_fields("measurements");
			
			 }
			
		
			})
						
						
					
			
		//	}
	
	
	 
			var tbl = frm.doc.measurements || [];
            var k = tbl.length;
            while (k--)
                {
                     if(tbl[k].parameter ===undefined)
                 {
                     cur_frm.get_field("measurements").grid.grid_rows[k].remove();
              }
          
			}

	}
})

frappe.ui.form.on("Sales Order", "validate", function(frm) {

            if(cur_frm.doc.__islocal==1){
                var message="Have you chosen naming series correctly?.   "+cur_frm.doc.naming_series
                return new Promise(function(resolve, reject) {
                        frappe.confirm(
                                message,
                                
                        function() {
                                //var negative = 'frappe.validated = false';
                                resolve();
                    },
                        function() {
                                reject();
                }
            )
        })
            }
    
})





frappe.ui.form.on("Sales Order", "validate", function(frm){
			if (cur_frm.doc.status=="Draft"){
					frappe.call({
      					 method: "navya.utils.api.allow_approved_bom",
      					 args: {
          					  "sales_order":cur_frm.doc.name,
        				},
      			  callback(r) {
           
      	 }
    });
					
	}
   
 });




frappe.ui.form.on("Sales Order", "refresh", function(frm,cdt,cdn) {
  if(frappe.user.has_role("Sales Partner")==true){
      frappe.call({
			method: "frappe.client.get",
			args: {
				doctype: "Sales Partner",
				filters: {"user":frappe.session.user},
				fields: ['name']
			},
			callback: function(r) {
			    console.log(r.message.name,'dd')
			    frappe.model.set_value(cdt, cdn, "sales_partner",r.message.name);
				}
				
			
		
	})
      //cur_frm.add_fetch(frappe.session.user, 'sales_parter', 'sales_parter');
      //frappe.model.set_value(cdt, cdn, "sales_patner","");
      //alert('aaaaaaaaaaa')
    
    frm.fields_dict['items'].grid.get_field('item_code').get_query = function(frm, cdt, cdn) {
			var child = locals[cdt][cdn];
			return{
				filters: {
					//'project': child.project,
					'sales_partner': ["=",cur_frm.doc.sales_partner],
					'item_group': ["not in",['Sample']],
					"variant_of":["!=","undefined"],
				}
			};
		};
  }else{
  
  		 frm.fields_dict['items'].grid.get_field('item_code').get_query = function(frm, cdt, cdn) {
			var child = locals[cdt][cdn];
			return{
				filters: {
					//'project': child.project,
					'item_group': ["not in",['Sample']],
					"variant_of":["!=","undefined"],
				}
			};
		};
  		
  
  
  }
});




frappe.ui.form.on('Sales Order', {
	refresh(frm,cdt,cdn) {
		// your code here
		if(cur_frm.doc.__islocal==undefined){
		//if (frappe.model.can_read("Task")) {
             frm.add_custom_button(__("ItemView"), function () {
                                       
                                            
                                          // frappe.route_options = {
                                                //"project": frm.doc.name
                                        //};
                                        frappe.set_route("List", "Item", "image");
                                        //cur_frm.reload_doc()
                                      

                                        
                                });
	//}
	}
	}
})


//----------------
frappe.ui.form.on('Sales Order', {
  	setup(frm) {
  	        hide_dash_doctype(frm)
  	   
 		
  	}
 })
 
//  frappe.ui.form.on('Sales Order', {
//   	refresh(frm) {
//   	        hide_dash_doctype(frm)
  	   
 		
//   	}
//  })
 
 
 function hide_dash_doctype(frm){
        let advance=parseInt(cur_frm.doc.advance_paid)
        let grand=cur_frm.doc.grand_total
        let multpy=parseInt(grand*40)
        let divide=parseInt(multpy/100)
        console.log(divide,'divide')
        
        if(advance<divide){
 		        $("[data-doctype='Work Order']").hide();
 		        //$("[data-doctype='Quotation']").hide();
 		       // $("[data-doctype='Sales Invoice']").hide();
 		        //$("[data-doctype='Delivery Note']").hide();
 		        //$("[data-doctype='Project']").hide();
        }
        
     
 }
 
 //---------------------
 
 
 frappe.ui.form.on('Sales Order', {
    	event_name(frm) {
    	   // alert('aaa')
        	frm.set_query('item_code', 'items', function(frm, cdt, cdn) {
                return {
                    query: "navya.api_folder.py.api.filters_events_sales_order",
					"filters": {
                    	"event_name":cur_frm.doc.event_name
                    }
                };
            });
    	}
    })
    
    
    
    
    
// frappe.ui.form.on('Sales Order', {
// 	delivery_date(frm) {
// 	        //console.log('aa')
// 			frappe.call({
// 				"method": "navya.api_folder.py.api.update_delivery_date_work_order",
// 				args: {
// 					'date':cur_frm.doc.delivery_date,
// 					'so':cur_frm.doc.name,
// 						},
// 							callback:function(r){
// 								}
// 				});
// 	  }
// 	  });









// //order type set
// frappe.ui.form.on('Sales Order', {
// 	refresh(frm) {
// 			order_type_option(frm)
	
	
// 	}
		
// })

// frappe.ui.form.on('Sales Order', {
// 	setup(frm) {
// 			order_type_option(frm)
	
// 	}
		
// })

// function order_type_option(frm){
// 		if(cur_frm.doc.__islocal==1){
// 		    cur_frm.set_df_property("order_type","options",[" ","Sales","Maintenance","Shopping Cart","Alteration"]);
		    
// 		}
		


// }

//-----------------------------



frappe.ui.form.on('Sales Order', {
	      before_submit(frm) {
	      
	      		var tbl = frm.doc.measurements || [];
		   var k = tbl.length;
		     while (k--)
		         {
		              if(tbl[k].label ==0 && tbl[k].round==0)
		          {
		              cur_frm.get_field("measurements").grid.grid_rows[k].remove();
		       }

		              }
	      
	      	
	      
	      }
      
      })
