
//qty fetch in table
frappe.ui.form.on("Event Item", "item_code", function(frm,cdt,cdn) {
	console.log('toplsss') 
            let row = frappe.get_doc(cdt, cdn);
          	let vl=row['item_code']
			frappe.call({
				"method": "navya.utils.utils.fetch_qty",
				args: {
					'item_code':vl
						},
							callback:function(r){
								console.log(r.message,'pk')
								 frappe.model.set_value(cdt,cdn,'qty',r.message);
  
			
					}
				});
            
          });

//--------------------

frappe.ui.form.on('Events', {
        	refresh(frm) {
	            		console.log('aaaaaaaaaaaaaaaa') 
		            cur_frm.add_custom_button(__('Opportunity'),
				    //$(".awesomplete").hide();
		        function() {
				//$(".awesomplete").hide()
		            	let d=new frappe.ui.form.MultiSelectDialog({
						doctype: "Opportunity",
						target:cur_frm,
						setters: {
				                    opportunity_from:"Customer",
						    party_name:null,
							
						},
						//date_field: "party_name",
						add_filters_group: 1,
						//columns: ["name","status"],
						get_query() {
							return {
								filters: { docstatus: ['=', 0] }
							}
						},
						action(selections) {
							console.log(selections);
							//d.hide();
									frappe.call({
                            	        "method": "navya.api_folder.py.api.make_events",
                                	        args: {
                                    	    "names":selections

        	                        },
	                	                    callback:function(r){
				                	                console.log('aaa',r.message)
				                	                cur_frm.doc.event_item=[]
				                	                cur_frm.doc.event_items=[]
				                	                $.each(r.message[0], function(i,row) {  

				                    		        var child_add = cur_frm.add_child("event_item");
				                    		        
				            				        child_add.item_code= row.item_code;
										child_add.item_name=row.item_name
										child_add.rate=row.rate
										child_add.qty=row.qty
										
										
				                                        });
				                                  	frm.refresh_fields("event_item");
				                                  	//--------
				                                  	$.each(r.message[1], function(i,row) {  

				                    		        var child_adds = cur_frm.add_child("event_items");
				                    		        
				            				        child_adds.item_code= row.item_code;
										child_adds.item_name=row.item_name
                                                                                child_adds.rate=row.rate 
                                                                                child_adds.qty=row.qty
										
				                                        });
				                                  	frm.refresh_fields("event_items");

				                                  //---------
                                				 }
                        					});

										$(".modal").modal("hide");
						}
						
					//$(".awesomplete").hide()
					});
					
				//d.hide();
			        }, __("Get Item from"));
			
		//	$(".awesomplete").hide()
	}
	
	
	})

//---------------

frappe.ui.form.on('Events', {
        	refresh(frm) {
	             
		            cur_frm.add_custom_button(__('Fetch By Group'),
				    //$(".awesomplete").hide();
		        function() {
				//$(".awesomplete").hide()
		            	let d=new frappe.ui.form.MultiSelectDialog({
						doctype: "Item",
						target:cur_frm,
						setters: {
								item_group:null
				                    },
						add_filters_group: 1,
				        	columns: ["item_code","item_group"],

						action(selections,args) {
							//$(".awesomplete").hide()
							console.log(selections,args.item_group);
							frappe.call({
								"method": "navya.api_folder.py.events.fetch_qty_price",
                                args: {
                                    "names":selections

        	                        },
	                	                    callback:function(r){


	                	      if(args.item_group=="Sample"){
								$.each(r.message, function(i,row) {  
									console.log(row)
									var child_add = cur_frm.add_child("event_item");
				                   	child_add.item_code= row.item_code
				                   	child_add.qty=row.qty
				                   	child_add.rate=row.rate
							child_add.item_name=row.item_name
				                   });
								frm.refresh_fields("event_item");
													

								
						}

						//---
						if(args.item_group=="Ready Stock"){
								$.each(selections, function(i,row) {  
									console.log(row)
									var child_add = cur_frm.add_child("event_items");
				                   	child_add.item_code= row.item_code
				                   	child_add.qty=row.qty
				                   	child_add.rate=row.rate
							child_add.item_name=row.item_name
				                   
				                   });
								frm.refresh_fields("event_items");
													

								
						}


	                	                    }
	                	             })
							
						$(".modal").modal("hide");
						}
						
					});
					
				//d.hide();
			        }, __("Get Item from"));
			
		//	$(".awesomplete").hide()
	}
	
	
	})
