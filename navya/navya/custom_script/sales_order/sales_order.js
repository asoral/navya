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



frappe.ui.form.on("Sales Order Item", {
	item_code: function(frm,cdt,cdn) {
		var row = locals[cdt][cdn];
		if (frm.doc.delivery_warehouse) {
			row.warehouse = frm.doc.delivery_warehouse;
			refresh_field("warehouse", cdn, "items");
		} else {
			frm.script_manager.copy_from_first_row("items", row, ["warehouse"]);
		}
	},
	delivery_date: function(frm, cdt, cdn) {
		if(!frm.doc.delivery_warehouse) {
			erpnext.utils.copy_value_in_all_rows(frm.doc, cdt, cdn, "items", "delivery_warehouse");
		}
	}
});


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




frappe.ui.form.on("Sales Order",{
	customer: function(frm,cdt,cdn) {
	
		if (cur_frm.doc.customer){
				 cur_frm.clear_table("measurements");
		frappe.call({
			method: "frappe.client.get",
			args: {
				doctype: "Customer",
				filters: {"name":cur_frm.doc.customer},
				fields: ['*']
			},
			callback: function(r) {
				//console.log(r.message,'customer mesuaremnt')
			    	console.log(r.message.measurement,'sales oder')
				if (r.message.measurement.length!=0){
					console.log(r.message.silhouette,"123")
				frappe.model.set_value(cdt, cdn, "silhouette", r.message.silhouette);
			    var i=-1;
			 $.each(r.message.measurement, function(i,row) {  
			           
        		        var child_add = cur_frm.add_child("measurements");
				        child_add.parameter= row.parameter;
				        child_add.round=row.round;
				        child_add.label=row.label;
				       
				
	        	              
			});
			}
                        frm.refresh_fields("measurements");
			
			 }
			
		
			})
						
						
					
			
			}
	
	
	 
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





// frappe.ui.form.on("Sales Order", "validate", function(frm){
// 			if (cur_frm.doc.status=="Draft"){
// 					frappe.call({
//       					 method: "navya.utils.api.allow_approved_bom",
//       					 args: {
//           					  "sales_order":cur_frm.doc.name,
//         				},
//       			  callback(r) {
           
//       	 }
//     });
					
// 	}
   
//  });




// frappe.ui.form.on('Sales Order', {
// 	refresh(frm,cdt,cdn) {
// 		// your code here
// 		if(cur_frm.doc.__islocal==undefined){
// 		//if (frappe.model.can_read("Task")) {
//              frm.add_custom_button(__("ItemView"), function () {
                                       
                                            
// 		     		frappe.route_options = {
//                                                "sales_order":frm.doc.name
//                                        };
//                                         frappe.set_route("List", "Item", "image");
//                                         //cur_frm.reload_doc()
                                      

                                        
//                                 });
// 	//}
// 	}
// 	}
// })


//----------------
 
 
 // function hide_dash_doctype(frm){
 //        let advance=parseInt(cur_frm.doc.advance_paid)
 //        let grand=cur_frm.doc.grand_total
 //        let multpy=parseInt(grand*40)
 //        let divide=parseInt(multpy/100)
 //        console.log(divide,'divide')
        
 //        if(advance<divide){
 // 		        $("[data-doctype='Work Order']").hide();
 // 		        //$("[data-doctype='Quotation']").hide();
 // 		       // $("[data-doctype='Sales Invoice']").hide();
 // 		        //$("[data-doctype='Delivery Note']").hide();
 // 		        //$("[data-doctype='Project']").hide();
 //        }
        
     
 // }
 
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
 //-----------------------   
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



// ---------------
// frappe.ui.form.on("Sales Order", "refresh", function(frm) {
// 	console.log("999")
//     if (cur_frm.doc.__islocal) {
// 		console.log("9929")
//         var items = []
//         let table = frm.doc.items;
//         for (var i = 0; i < table.length; i++) {
//             items.push(table[i].item_code)

//         }
//         var c = items.includes('Customise');
// 		console.log(c,'s')
//         if (cur_frm.doc.customise_d && c==false) {
//             var child_add = cur_frm.add_child("items");
//             child_add.item_code = "Customise"
// 			cur_frm.refresh_field("items")
//         }
//         var m = items.includes('Made to Measures');
//         if (cur_frm.doc.made_to_measure && m==false) {
//             var child_add = cur_frm.add_child("items");
//             child_add.item_code = "Made to Measures"
// 			cur_frm.refresh_field("items")
//         }cur_frm.refresh_field("items")
//     }

// });  