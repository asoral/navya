

frappe.ui.form.on('Project', {
	refresh: function(frm) {
	//	alert('asa')
        $('[data-doctype="Sales Order"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.project.project.set_items_on_sales_order",
				frm: cur_frm
			})
        });
        $('[data-doctype="Material Request"]').find(".btn-new").on("click", function(){
	        frappe.model.open_mapped_doc({
				method: "navya.navya.custom_script.project.project.set_items_on_material_request",
				frm: cur_frm
			})
        });
		frm.set_query("suggested_fabric", "project_silhoutte", function(doc, cdt, cdn) {
			return {
				filters:  { 'item_group': 'Fabric'}
			};
		});
		frm.set_query("buttons_and_trims", "project_silhoutte", function(doc, cdt, cdn) {
			return {
				filters:  { 'item_group': ['in',['Buckle', 'Button', 'Trim', 'Lace']]}
			};
		});

		if(frm.doc.sales_order){
			frm.set_value('project_name', frm.doc.customer+"-"+frm.doc.sales_order)
		}

	}
});

frappe.ui.form.on("Project Item Attribute", "attribute_choose", function(frm,cdt,cdn) {
		let row = frappe.get_doc(cdt, cdn);
		let vl=row['attribute']
		var values_list=[]
		frappe.call({
			"method": "navya.utils.custom.attribute_list",
 			 args: {
 				  'values':vl
				},
				callback:function(r){
						for (let i = 0; i < r.message.length; i++) {
                                                    	values_list.push(r.message[i])
                                                }
							   
					}
			})
                // your code here
			let d = new frappe.ui.Dialog({
   			 	title: 'Enter details',
    				fields: [
        			{
                                	fieldtype: 'MultiSelectPills',
                                	fieldname: 'add_to',
                                	label: __("Add To"),
                                	get_data: function(txt) {
                                    
                                        return  values_list
                                }
                        }
		],
		primary_action_label: 'Add',
    			primary_action(values) {
    		        	var all_val=values.add_to.toString()
				//-------------------
				let silvit=[]
				let attribute_add=[]
				if(cur_frm.doc.__islocal==undefined){
        			let tb=cur_frm.doc.project_item_attribute
        			//for(var i in tb){
           				 silvit.push(row['attribute'])
					//attribute_add.push(row['attribute_values'])
				//}
				console.log(silvit,397)
				//console.log(attribute_add,398)
     				 let silvit_str=silvit.toLocaleString()
        			//cur_frm.set_value('attribute_text',undefined)
				if (cur_frm.doc.attribute_text==undefined){
					var attr=row['attribute']
				}else{
					var attr=cur_frm.doc.attribute_text+","+row['attribute']
				}
        			 cur_frm.set_value('attribute_text',attr)
					}
				//---------------
				if (row['attribute_values']!=undefined){
				var att_splits=row['attribute_values']+","+all_val
				var all_attribute=att_splits.split(",")
				var check_duplicate=[...new Set(all_attribute)]
				var final_attribute=check_duplicate.toString() 
    		        	row['attribute_values']=final_attribute
				}else{
				//toString()
                                	row['attribute_values']=all_val

				}
        				console.log(all_val);
        			d.hide();
    }
});

d.show();
});

//--------------------------------------------------------------


//--------------start multivariant pop up code
/*

frappe.provide("erpnext.item");



frappe.ui.form.on("Project",{
	refresh: function(frm) {
			if(cur_frm.doc.__islocal==undefined){
			frm.add_custom_button(__("Multiple Variants"), function() {
					Promise.all(promises).then(() => {
						let fields = make_fields_from_attribute_values(attr_val_fields);
						make_and_show_dialog(fields);
					})
						
					}, __('Create'));



	}
	}
    
});


let promises = [];
let attr_val_fields = {};
let me=cur_frm

function make_fields_from_attribute_values(attr_dict) {
			
			let fields = [];
			console.log(attr_dict,888)
			Object.keys(attr_dict).forEach((name, i) => {
					console.log(name,i,9999999)
				if(i % 3 === 0){
					fields.push({fieldtype: 'Section Break'});
				}
				fields.push({fieldtype: 'Column Break', label: name});
				console.log(name,i,9999999)
				console.log(fields,11)
				attr_dict[name].forEach(value => {
					console.log(value,777)
					fields.push({
						fieldtype: 'Check',
						label: value,
						fieldname: value,
						default: 0,
						onchange: function() {
							let selected_attributes =get_selected_attributes();
							let lengths = [];
							Object.keys(selected_attributes).map(key => {
								lengths.push(selected_attributes[key].length);
							});
							if(lengths.includes(0)) {
								me.multiple_variant_dialog.get_primary_btn().html(__('Create Variants'));
								me.multiple_variant_dialog.disable_primary_action();
							} else {

								let no_of_combinations = lengths.reduce((a, b) => a * b, 1);
								let msg;
								if (no_of_combinations === 1) {
									msg = __("Make {0} Variant", [no_of_combinations]);
								} else {
									msg = __("Make {0} Variants", [no_of_combinations]);
								}
								me.multiple_variant_dialog.get_primary_btn().html(msg);
								me.multiple_variant_dialog.enable_primary_action();
							}
						}
					});
				});
			});
			return fields;
		}


function make_and_show_dialog(fields) {
			console.log(fields,133)
			me.multiple_variant_dialog = new frappe.ui.Dialog({
				title: __("Select Attribute Values"),
				fields: [
					{
						fieldtype: "HTML",
						fieldname: "help",
						options: `<label class="control-label">
							${__("Select at least one value from each of the attributes.")}
						</label>`,
					}
				].concat(fields)
			});

			me.multiple_variant_dialog.set_primary_action(__('Create Variants'), () => {
				let selected_attributes = get_selected_attributes();
				console.log(selected_attributes,9999999990000000)

				me.multiple_variant_dialog.hide();
				frappe.call({
					method: "navya.api_folder.py.api.enqueue_multiple_variant_creation",
					args: {
						"args": selected_attributes,
						"project":cur_frm.doc.name
					},
					callback: function(r) {
						if (r.message==='queued') {
							frappe.show_alert({
								message: __("Variant creation has been queued."),
								indicator: 'orange'
							});
						} else {
							frappe.show_alert({
								message: __("{0} variants created.", [r.message]),
								indicator: 'green'
							});
						}
					}
				});
			});

			$($(me.multiple_variant_dialog.$wrapper.find('.form-column'))
				.find('.frappe-control')).css('margin-bottom', '0px');

			me.multiple_variant_dialog.disable_primary_action();
			me.multiple_variant_dialog.clear();
			me.multiple_variant_dialog.show();
		}


cur_frm.doc.project_item_attribute.forEach(function(d) {
			let p = new Promise(resolve => {
				if(!d.numeric_values) {
					frappe.call({
						method: "frappe.client.get_list",
						args: {
							doctype: "Item Attribute Value",
							filters: [
								["parent","=", d.attribute]
							],
							fields: ["attribute_value"],
							limit_start: 0,
							limit_page_length: 500,
							parent: "Item Attribute",
							order_by: "idx"
						}
					}).then((r) => {
						if(r.message) {
							attr_val_fields[d.attribute] = r.message.map(function(d) { return d.attribute_value; });
							resolve();
						}
					});
				} else {
					frappe.call({
						method: "frappe.client.get",
						args: {
							doctype: "Item Attribute",
							name: d.attribute
						}
					}).then((r) => {
						if(r.message) {
							const from = r.message.from_range;
							const to = r.message.to_range;
							const increment = r.message.increment;

							let values = [];
							for(var i = from; i <= to; i += increment) {
								values.push(i);
							}
							attr_val_fields[d.attribute] = values;
							resolve();
						}
					});
				}
			});

			promises.push(p);

		}, this.cur_frm);


function get_selected_attributes() {
			let selected_attributes = {};
			me.multiple_variant_dialog.$wrapper.find('.form-column').each((i, col) => {
				if(i===0) return;
				let attribute_name = $(col).find('label').html();
				selected_attributes[attribute_name] = [];
				let checked_opts = $(col).find('.checkbox input');
				checked_opts.each((i, opt) => {
					if($(opt).is(':checked')) {
						selected_attributes[attribute_name].push($(opt).attr('data-fieldname'));
					}
				});
			});

			return selected_attributes;
		}



//----------end  multivarint code------------------------------------------

*/





frappe.ui.form.on("Project", {
  setup: function(frm) {
	  console.log('iiiiiiiiiii')
    filters_ptrn(frm)

  }
});



frappe.ui.form.on("Project", {
  refresh: function(frm) {
	  filters_ptrn(frm)
    
  }
});




function filters_ptrn(frm){
	console.log('aaaaaaaa')
	if(!cur_frm.doc.__islocal){
		console.log('333333')
		cur_frm.fields_dict['pattern'].get_query = function(frm) {
		return {
			filters: {
				"sheet_no":4,
				"project":cur_frm.doc.name
			}
		}
	}

	}
}


//-------custom script-----





frappe.ui.form.on('Project', {
	refresh(frm,cdt,cdn) {
		// your code here
		if(cur_frm.doc.__islocal==undefined){
		if(cur_frm.doc.__islocal==undefined){
		if (frappe.model.can_read("Task")) {
             frm.add_custom_button(__("Pattern"), function () {
                                        create_image(frm)

                                            frappe.route_options = {
                                                "project": frm.doc.name,
												pattern: ["is", "set"]
                                        };
                                        frappe.set_route("List", "Image View", "image");
                                        //cur_frm.reload_doc()
                                      //setTimeout(location.reload(), 7000);


                                },__("Images"));


			frm.add_custom_button(__("All Images"), function () {
				create_image_item(frm)
				frappe.set_route("List", "Image View", "image");
				
		},__("Images"));
		frm.add_custom_button(__("Drawings"), function () {
					create_image(frm)

						frappe.route_options = {
							"project": frm.doc.name,
							drawing: ["is", "set"]
					};
					frappe.set_route("List", "Image View", "image");
			},__("Images"));

			frm.add_custom_button(__("Sample"), function () {
				create_image(frm)

					frappe.route_options = {
						"project": frm.doc.name,
						sample: ["is", "set"]
				};
				frappe.set_route("List", "Image View", "image");
		},__("Images"));


	}
	}
	}
	}
})


frappe.ui.form.on('Project', {
	refresh(frm,cdt,cdn) {
		// your code here
		if(!cur_frm.doc.__islocal){
		//if(cur_frm.doc.__islocal==undefined){
		//if (frappe.model.can_read("Task")) {
             frm.add_custom_button(__("Item"), function () {
                                        create_image_item(frm)

                                            frappe.route_options = {
                                                "project": frm.doc.name,
												"project_item":1,
                                        };
                                        frappe.set_route("List", "Image View", "image");
                                        //cur_frm.reload_doc()
                                      //setTimeout(location.reload(), 7000);


                                },__("Images"));
	//}
	//}
	}
	}
})




function create_image(frm){
    frappe.call({
        method: "navya.utils.utils.image_view_project",
        args: {
            "project":cur_frm.doc.name,
            "doctype":cur_frm.doc.doctype,
        },
        callback(r) {

        }
    });


}


function create_image_item(frm){
	//alert("in progrss")
    frappe.call({
        method: "navya.utils.utils.image_view_project_item",
        args: {
            "project":cur_frm.doc.name,
        },
        callback(r) {

        }
    });


}





//-------------------
frappe.ui.form.on('Project', {
	validate(frm) {
	    if(cur_frm.doc.__islocal==undefined){

			frappe.call({
				"method": "navya.utils.utils.image_view_project",
				args: {
					'project':cur_frm.doc.name,
					"doctype":cur_frm.doc.doctype,
						},
							callback:function(r){
								}
				});
	  }
	  //cur_frm.reload_doc();
	}
	  });








frappe.ui.form.on('Project', {
	validate(frm) {
	    if(cur_frm.doc.__islocal==undefined){
		var tb=cur_frm.doc.project_item

		if(tb!=undefined){
		for (var i=0;i<tb.length;i++){
		console.log(tb[i].item_code)
		       // frappe.model.set_value("Item", tb[i].item_code, , value);
			//	frappe.db.set_value("Item",tb[i].item_code,"project",cur_frm.doc.name)
	}
		}
		var tbs=cur_frm.doc.project_attribute

	    }
	}
})


frappe.ui.form.on("Project", "validate", function(frm) {

            if(cur_frm.doc.__islocal==1){
                var message="Have you chosen naming series correctly?,   "+cur_frm.doc.naming_series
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










    frappe.ui.form.on("Project",{
	refresh: function(frm,cdt,cdn) {

			if (cur_frm.doc.__islocal==1){
				 cur_frm.clear_table("project_item_attribute");
		frappe.call({
			method: "frappe.client.get_list",
			args: {
				doctype: "Item Attribute",
				filters: {"docstatus":0},
				fields: ['name']
			},
			callback: function(r) {
			    console.log(r.message,'dd')
				//frappe.model.set_value(cdt, cdn, "silhouette", r.message.silhouette);
			    var i=-1;
			 //   for (var i=0, l=r.message.length; i<=l-1; i++){
			 //            var childTable = cur_frm.add_child("project_item_attribute");
			 //            childTable.attribute=r.message[i].name
			 //            cur_frm.refresh_fields("project_item_attribute");


			 //   }



        		        var list_abbr=['Size','Colour','Fabric','Print','Handwork','Item Group']
				        for (let i = 0; i < list_abbr.length; i++){
				               // if(list_abbr[i] in r.message){
				                     var child_add = cur_frm.add_child("project_item_attribute");
  			 	                     child_add.attribute=list_abbr[i];
				               // }
				        }


                        frm.refresh_fields("project_item_attribute");
                        frm.refresh_fields("attribute");


			 }


			})




			}




	}
})


//----------------item add

frappe.ui.form.on("Project",{
	after_save:function(frm,cdt,cdn) {
	    location.reload();

	   // cur_frm.set_value('attribute_text',undefined)
	    //cur_frm.set_value('silhoutte_text',undefined)

	  // create_second_time_item(frm)

		//setTimeout(add_item_tb(frm),1000);


	    //remove_duplicate(frm)


       // cur_frm.save()
       //setTimeout( something(),2000);
      // cur_frm.reload_doc()
      //setTimeout(cur_frm.save(),2000);


	}
	//cur_frm.save()
})

var something = (function() {
    var executed = false;
    return function() {
        if (!executed) {

            executed = true;
             cur_frm.save()

            // do something
        }
    };
    cur_frm.reload_doc()
})();

//----------------------


function remove_duplicate(frm){
    console.log('duplicate')
		var tbl = frm.doc.project_item || [];
			var tbl_1 = frm.doc.project_attribute || [];
            var k = tbl.length;
			var p = tbl_1.length;
            while (k--)
                {
                     if(tbl[k].item_code ===undefined)
                 {
                     cur_frm.get_field("project_item").grid.grid_rows[k].remove();
              }
            }
			while (p--)
                {
                     if(tbl_1[p].item_code ===undefined)
                 {
                     cur_frm.get_field("project_attribute").grid.grid_rows[p].remove();
              }
            }


}




function add_item_tb(frm,cdt,cdn){
    console.log('add_item_tb')
	// let child_doc = locals[cdt][cdn];
	 cur_frm.clear_table("project_attribute")
	 cur_frm.clear_table("project_item")
	frappe.call({
    		method: "navya.api_folder.py.api.get_all_items_project",
    			args: {
    				"name":cur_frm.doc.name,
    			},
			callback: function(r) {
			    console.log(r.message,'hey')
			    var i=-1;
			   // return

			 $.each(r.message, function(i,row) {
			 			frm.refresh_field("project_attribute")
			 			frm.refresh_field("project_item")
			       		if(row.variant_of){
						        console.log(row.name,3333333)
								var project_attribute = cur_frm.add_child("project_attribute");
								project_attribute.item_code=row.name
								project_attribute.qty=1
								project_attribute.uom=row.stock_uom
								project_attribute.rate=1




						}else{
								var project_item = cur_frm.add_child("project_item");
								project_item.item_code=row.name
								project_item.qty=1
								project_item.uom=row.stock_uom
								project_item.rate=1

						}

				        console.log(row)


			});
                      frm.refresh_fields("project_attribute");
					frm.refresh_fields("project_item");

			 }


			})



}


//----------------------end










frappe.ui.form.on("Project Silhoutte", "silhoutte", function(frm,cdt,cdn) {
        if(cur_frm.doc.__islocal==undefined){
        let row = frappe.get_doc(cdt, cdn);
        let silvit=[]
        let tb=cur_frm.doc.project_silhoutte
        for(var i in tb){
            silvit.push(tb[i].silhoutte)

        }
       console.log(silvit,396)
      let silvit_str=silvit.toLocaleString()
        // cur_frm.set_value('silhoutte_text',undefined)
        //  cur_frm.set_value('silhoutte_text',silvit_str)
        if (cur_frm.doc.silhoutte_text==undefined){
                 		var attr=row['silhoutte']
       }else{
                       var attr=cur_frm.doc.silhoutte_text+","+row['silhoutte']
                     }
        cur_frm.set_value('silhoutte_text',attr)



        }

})


frappe.ui.form.on("Project", "setup", function(frm,cdt,cdn) {
        console.log('setup')
		if(cur_frm.doc.__unsaved){
       		 cur_frm.set_value('attribute_text',undefined)
       		 cur_frm.set_value('silhoutte_text',undefined)
      		//cur_frm.save()
		}
})




function create_second_time_item(frm)	{
    if(cur_frm.doc.__islocal==undefined){
	           console.log('secondtime')
			frappe.call({
					method: "navya.api_folder.py.project.make_template_item_on_save",
					args: {
						"doc_name":cur_frm.doc.name,
						"doc_flag":1,
						"att":cur_frm.doc.attribute_text,
						"sil":cur_frm.doc.silhoutte_text,
						"tb_att":cur_frm.doc.project_item_attribute,



					},
					callback(r) {

					}
				});
	        }
}





//-----------------------------------------------------
//      frappe.ui.form.on('Project', {
//         	refresh(frm) {
// 	             if(cur_frm.doc.__islocal===undefined){
// 		            cur_frm.add_custom_button(__('Make Kit'),
// 		         	function() {
// 							if(cur_frm.doc.__islocal==undefined){

// 										frappe.call({
// 											"method": "navya.api_folder.py.project.make_kit",
// 											args: {
// 												'name':cur_frm.doc.name,

// 											},
// 												callback:function(r){
// 												        cur_frm.set_value("department","All Departments - NAVYA")
// 												      //  frappe.msgprint(__('Please Save Document'));
// 													}
// 											});
// 	  }
// 			        }, __("Make"));

// 	}
// 	}


// 	})


//--------------------------------------------





//---------------------------

frappe.ui.form.on('Project', {
	refresh(frm,cdt,cdn) {

            if(cur_frm.doc.__islocal==undefined){


			cur_frm.add_custom_button(__('One Variant'),
							function() {
				//-------------------
				var tb_item=[]
				var q=cur_frm.get_selected()
				var pt=q["project_item"]
				console.log(q,"rowwwww")
				var tem=[]
				
				if (jQuery.isEmptyObject(q)==true){
				    frappe.throw("Please select any template 1")
				}


				if(q.project_item==undefined){
				    frappe.throw("Please select any template 2")
				}
                

                for(var i=0;i<frm.doc.project_item.length;i++){
            			var row = frm.doc.project_item[i];
						console.log(row.idx,"hello")
            			if(pt.includes(row.name)){
            					tb_item.push(row.item_code)
            			}

			    }
				//-----------
						if(tb_item.length==0){
						    frappe.throw("Please select any template")
						}



		var fields = []
		console.log(tb_item,'pardeep99999999')

		for(var i=0;i< frm.doc.project_item_attribute.length;i++){

			var fieldtype, desc;
			var row = frm.doc.project_item_attribute[i];

			var tk=row.attribute_values
			if(tk){
			    var tks=tk.split(",")
			}else{
			    var tks=[]
			}
			if (row.numeric_values){
				fieldtype = "Float";
				desc = "Min Value: "+ row.from_range +" , Max Value: "+ row.to_range +", in Increments of: "+ row.increment
			}
			else {
				fieldtype = "Data";
				desc = ""
			}
// 			fields = fields.concat({
// 				"label": row.attribute,
// 				"fieldname": row.attribute,
// 				"fieldtype": fieldtype,
// 				"reqd": 0,
// 				"description": desc
// 			})
            //fields.push({'fieldname':'checked', 'fieldtype': 'Check',label:'Choose',})

			fields = fields.concat({
				"label": row.attribute,
				"fieldname": row.attribute,
				"fieldtype":"Select",
				"reqd": 0,
				"options":tks,
			})
		}


		var d = new frappe.ui.Dialog({
			title: __('Create Variant'),
			fields:fields
		});

		d.set_primary_action(__('Create'), function() {
			var args = d.get_values();
			console.log(tb_item,'22222222eeeeeeeeeee')
			if(!args) return;
			// frappe.call({
			// 	method: "erpnext.controllers.item_variant.get_variant",
			// 	btn: d.get_primary_btn(),
			// 	args: {
			// 		"template":tb_item[0],
			// 		"args": d.get_values()
			// 	},
			// 	callback: function(r) {
			// 		// returns variant item
			// 		if (r.message) {
			// 			var variant = r.message;
			// 			frappe.msgprint_dialog = frappe.msgprint(__("Item Variant {0} already exists with same attributes",
			// 				[repl('<a href="/app/item/%(item_encoded)s" class="strong variant-click">%(item)s</a>', {
			// 					item_encoded: encodeURIComponent(variant),
			// 					item: variant
			// 				})]
			// 			));
			// 			frappe.msgprint_dialog.hide_on_page_refresh = true;
			// 			frappe.msgprint_dialog.$wrapper.find(".variant-click").on("click", function() {
			// 				d.hide();
			// 			});
			// 		} else {
					d.hide();
						console.log(d.get_values(),tb_item,'9999')
						frappe.call({
							method: "navya.api_folder.py.item.create_variant_project",
							args: {
								"item":tb_item,
								"args": d.get_values()
							},
							callback: function(r) {
								//var doclist = frappe.model.sync(r.message);
								//frappe.set_route("Form", doclist[0].doctype, doclist[0].name);
							}
						});
					//}
				//}
			//});
		});

		d.show();

		$.each(d.fields_dict, function(i, field) {

			if(field.df.fieldtype !== "Data") {
				return;
			}

			$(field.input_area).addClass("ui-front");

			var input = field.$input.get(0);
			input.awesomplete = new Awesomplete(input, {
				minChars: 0,
				maxItems: 99,
				autoFirst: true,
				list: [],
			});
			input.field = field;

			field.$input
				.on('input', function(e) {
					var term = e.target.value;
					frappe.call({
						method: "erpnext.stock.doctype.item.item.get_item_attribute",
						args: {
							parent: i,
							attribute_value: term
						},
						callback: function(r) {
							if (r.message) {
								e.target.awesomplete.list = r.message.map(function(d) { return d.attribute_value; });
							}
						}
					});
				})
				.on('focus', function(e) {
					$(e.target).val('').trigger('input');
				})
				.on("awesomplete-open", () => {
					let modal = field.$input.parents('.modal-dialog')[0];
					if (modal) {
						$(modal).removeClass("modal-dialog-scrollable");
					}
				})
				.on("awesomplete-close", () => {
					let modal = field.$input.parents('.modal-dialog')[0];
					if (modal) {
						$(modal).addClass("modal-dialog-scrollable");
					}
				});
		});




				 }, __("Make"));



	}
	}
	})
	//------------------------




frappe.ui.form.on('Project', {
	refresh(frm,cdt,cdn) {
	    if(cur_frm.doc.__islocal==undefined){

						if (frappe.model.can_read("Task")) {
							 frm.add_custom_button(__("Collection"), function () {
							        //----------------------------------

							            return new Promise(function(resolve, reject) {
                                                frappe.confirm(
                                                    'Are you sure you want to proceed?',
                                                    function() {
                                                        create_project(frm)
                                                        frappe.set_route('List', 'Project', 'List')

                                                        var negative = 'frappe.validated = false';
                                                        resolve(negative);
                                                    },
                                                    function() {
                                                        reject();
                                                    }
                                                )
                                            })

							        //------------
														//create_project(frm)




												},__("Make"));
					}//frappe.set_route('List', 'Project', 'List')

					}
				//	show_alert('Hi, Wait for 2 minute', 5);

				//	frappe.set_route('List', 'Project', 'List')
	}
})

function create_project(frm){
			frappe.call({
				method: "navya.api_folder.py.project.create_coll_pro",
				args: {
					"s_doc":cur_frm.doc.name

				},
				callback(r) {

				}
			});


}

//--fetch item all
frappe.ui.form.on('Project', {
	refresh(frm,cdt,cdn) {
	    if(cur_frm.doc.__islocal==undefined){

						if (frappe.model.can_read("Task")) {
							 frm.add_custom_button(__("Fetch Items"), function () {
							        //----------------------------------


														 fetch_items(frm)
													//	frm.reload_doc();




												},__("Custom"));
					}

					}
	}
})

function  fetch_items(frm){
			frappe.call({
				method: "navya.api_folder.py.project.fetch_all_item_project",
				args: {
					"s_doc":cur_frm.doc.name,
					"old_pro":cur_frm.doc.old_project

				},
				callback(r) {
                        cur_frm.reload_doc()
				}
			});
}



// //--------------fetch attribute
// frappe.ui.form.on('Project', {
// 	refresh(frm,cdt,cdn) {

//         //if(cur_frm.doc.__islocal==undefined){

// 		    cur_frm.add_custom_button(__('Add Attribute'),
// 		        function() {
// 		            	var d = new frappe.ui.Dialog({
//                                 'fields': [
//                                     {'fieldname':'attribute', 'fieldtype': 'Link','options':'Item Attribute',label:'Attribute',
// 									onchange() {

// 											cur_dialog['add_fields']={
// 											fieldtype: 'Link',
// 											label: __('Variant Item'),
// 											fieldname: 'item',
// 											options: "Item",
// 											reqd: 1
// 										}
// 												frappe.call({
// 																			method: "navya.api_folder.py.project.fetch_attribute",
// 																			args: {
// 																					att: d.get_value('attribute')
// 																			},
// 																			callback: function (r) {
// 																					console.log('aa',r.message)
// 																					d.fields_dict['attribute_values'].set_data(r.message);

// 																}
//                  });
// 								 //	d.add_fields({'fieldname': 'attribute_valuess', 'fieldtype': 'MultiSelect', label:'Attribute values'})

// 									}


// 									},
//                                     {'fieldname': 'attribute_values', 'fieldtype': 'MultiSelect', label:'Attribute values'},
//                                 ],
//                                 primary_action_label:'Add',
//                                 primary_action: function(){
// 																			console.log('aa111111111111')
// 	                                    console.log(d.get_values(),33);
// 																			var k=d.get_values()
// 																			var tk=k.attribute_values
// 																			var tks=tk.split(",")
// 																			var att_arr=[]
// 																			for(var i in tks){
// 																						  if(tks[i]!=" "){
// 																						    	att_arr.push(tks[i])
// 																						  }
// 																						}
// 																				var make_str=att_arr.toString();
// 																				console.log(make_str,att_arr,53)
// 																				d.hide()
// 																					//alert('aaaaaaaaaa')
// 																					//cur_frm.set_value('item_att',"Size")
// 	                                 			//var val=d.fields_dict.item_code.attribute_values;
// 																					//	console.log(val,333333333333)
// 	                                    var val_att=d.fields_dict.attribute_values.value;
// 																			var sv=[]
// 																			console.log(val_att)

// 																			var chtb=frm.add_child("project_item_attribute");
// 																			var dty = locals[cdt][cdn];
// 																			var flags=[]
// 																			for (var j = 0; j < frm.doc.project_item_attribute.length; j++) {
// 																				if(frm.doc.project_item_attribute[j].attribute==d.fields_dict.attribute.value ){
// 																					var v=frm.doc.project_item_attribute[j].attribute_values+k.attribute_values;
// 																					//frappe.model.set_value(dty.doctype,dty.name, "attribute_values",v);
// 																					var s_arr=String(frm.doc.project_item_attribute[j].attribute_values)
// 																					console.log(s_arr,93333333333);
// 																					var s_sp=s_arr.split(",")
// 																					flags.push(s_sp)
// 																					cur_frm.get_field("project_item_attribute").grid.grid_rows[j].remove()
// 																				}
// 																			}
// 																			var f_arr=[].concat.apply([],flags);
// 																			if(f_arr[0]=="undefined"){
// 																			    var f_arr=[]
// 																			}
// 																			let f_add=f_arr.concat(att_arr);
// 																			let uniqueChars = [...new Set(f_add)];
// 																			let arry=uniqueChars.toString();
// 																			console.log(f_arr,77);
// 																			console.log(flags,78)
// 																			if (flags.length==0){
// 																					chtb.attribute=d.fields_dict.attribute.value
// 																					chtb.attribute_values=make_str;
// 																				}else{
// 																					chtb.attribute=d.fields_dict.attribute.value
// 																					chtb.attribute_values=arry;

// 																				}
// 																			frm.refresh_fields("project_item_attribute");


//                                 }
//                             });
//                             d.show();

// 			        }, __("Make"));

// 	}
// 	//}
// })
//-----------------------------------------

//--------------fetch  Silhouette
// frappe.ui.form.on('Project', {
// 	refresh(frm,cdt,cdn) {
// 	                    if(cur_frm.doc.__islocal==undefined){
// 								cur_frm.add_custom_button(__('Add  Silhouette'),
// 												function() {
// 														var d = new frappe.ui.Dialog({
// 																'fields': [
// 																	{'fieldname':'silhouette', 'fieldtype': 'Link','options':'Silhouette',label:'Silhouette',
// 																	}


// 																],
// 																			primary_action_label:'Add',
// 																			primary_action: function(){
// 																			    //alert('aaaaaaaaaa')
// 																			    var k=d.get_values()
// 																			    var tk=k.silhouette
// 																			    var chtb=frm.add_child("project_silhoutte");
// 																			    chtb.silhoutte=tk
// 																			    d.hide();
// 																			    frappe.call({
// 																						method: "navya.api_folder.py.project.create_variant_add_silvit",
// 																						args: {
// 																								sil:tk,
// 																								docname:cur_frm.doc.name
// 																						},
// 																						callback: function (r) { }
// 																			    })

//                                                                             refresh_field("project_silhoutte");
// 																		}
// 															});
// 															d.show();

// 													}, __("Make"));

// 									}
// 	}
// })
//-----------------------------------------



frappe.ui.form.on('Project Silhoutte',  'silhoutte',  function(frm,cdt,cdn) {
            let u = frappe.get_doc(cdt, cdn)
            console.log(u['idx'],99999999)
// 			if(cur_frm.doc.__islocal==undefined){
// 				msgprint('Please use ``make`` button to add silhoutte once doctype is saved. ');
// 				cur_frm.get_field("project_silhoutte").grid.grid_rows[u['idx']-1].remove()

// 			}

});
//-------------------------------custom script



frappe.ui.form.on('Project',  'refresh',  function(frm) {
	frm.add_custom_button(__('Bulk Work Order'), function(){
		var items=[]
		var q=cur_frm.get_selected()
		var tb1=q["project_attribute"]
		var tb2=q["item_ready"]
		var tb3=q["item_customises"]
		var tb4=q["project_enabled"]
		console.log(q,"hey")
		if (tb1){
			for(var i=0;i<frm.doc.project_attribute.length;i++){
				var row = frm.doc.project_attribute[i];
				console.log(row.idx,"hello")
				if(tb1.includes(row.name)){
						items.push(row.item_code)
				}

	}}
	if(tb2){
		for(var i=0;i<frm.doc.item_ready.length;i++){
			var row = frm.doc.item_ready[i];
			console.log(row.idx,"hello")
			if(tb2.includes(row.name)){
					items.push(row.item_code)
			}

}}
if(tb3){
	for(var i=0;i<frm.doc.item_customises.length;i++){
		var row = frm.doc.item_customises[i];
		console.log(row.idx,"hello")
		if(tb3.includes(row.name)){
				items.push(row.item_code)
		}

}}
	//-------------
	if(tb4){
		for(var i=0;i<frm.doc.project_enabled.length;i++){
			var row = frm.doc.project_enabled[i];
			console.log(row.idx,"hello")
			if(tb4.includes(row.name)){
					items.push(row.item_code)
			}
	
	}}


	let d = new frappe.ui.Dialog({
		title: 'Enter work order qty',
		fields: [
	  
			{
				label: 'Work Qty',
				fieldname: 'wqty',
				fieldtype: 'Int',
				reqd:1
			}
		],
		primary_action_label: 'Submit',
		primary_action(values) {
			console.log(values.wqty);
			frappe.call({
				method: "fashion_navya.utils.doc_event.api_3.make_work_order_project",
						args: {
							"items":items,
							"doc":cur_frm.doc.name,
							"wqty":values.wqty,
						},
						callback(r) {
							console.log(r.message,999)
		
						}
			});
		
			d.hide();
		}
	});
	
	d.show()

	

	//---------------
	console.log(items,"items")

	
}, __('Make'));


});



//---------custom variants

frappe.ui.form.on('Project',  'refresh',  function(frm) {
	frm.add_custom_button(__('Variants Custom for Size'), function(){
			var values_list=['Custom x large','Custom large','Custom small','Custom x small','Custom small','Custom xx large']
			let d = new frappe.ui.Dialog({
				title: 'Select Custom Size',
				fields: [
					{
						label: 'Attributes',
						fieldname: 'list_customs',
						fieldtype: 'MultiSelectPills',
						get_data: function(txt) {

                                        return  values_list
                                }
					}

				],
				primary_action_label:'Done',
				primary_action(values) {
					console.log(values.list_customs,'values677777777777777');
					var items=[]
				var q=cur_frm.get_selected()
				var tb1=q["project_attribute"]
				var tb2=q["item_ready"]
				console.log(q,"hey")
				if (tb1){
					for(var i=0;i<frm.doc.project_attribute.length;i++){
						var row = frm.doc.project_attribute[i];
						console.log(row.idx,"hello")
						if(tb1.includes(row.name)){
								items.push(row.item_code)
						}

			}}
			if(tb2){
				for(var i=0;i<frm.doc.item_ready.length;i++){
					var row = frm.doc.item_ready[i];
					console.log(row.idx,"hello")
					if(tb2.includes(row.name)){
							items.push(row.item_code)
					}

		}}

			frappe.call({
				method: "navya.api_folder.py.project.make_custom_variants",
						args: {
							"items":items,
							"custom":values.list_customs,
						},
						callback(r) {
							console.log(r.message,999)

						}
			});


			//---------------
			console.log(items,"items")
			d.hide();
				}
			});

			d.show();



}, __('Make'));


});



//-----------
//frappe.ui.form.on('Sales Order',  'scan_barcode',  function(frm) {
  //  alter(cur_frm.doc.scan_barcode)
//});


//--------------------
frappe.ui.form.on('Project', 'refresh', function(frm) {
	frm.add_custom_button(__('Multi variant For Template'), function() {
		  var fields = [];
		  var tem_list=[];
		  for (var i = 0; i < cur_frm.doc.project_item.length; i++) {
					  var row = cur_frm.doc.project_item[i];
					  tem_list.push(row.item_code)
			  }
			  var f = {
		   label:"Template",
		   fieldname:"template",
		   fieldtype:'MultiSelectPills',
		   reqd:1,
		   options:tem_list,
		};
			  fields.push(f);
			  console.log(tem_list,'aaaaaaaaaaaaaaaaa')
  for (var i = 0; i < cur_frm.doc.project_item_attribute.length; i++) {
	 var row = cur_frm.doc.project_item_attribute[i];
	   console.log(row.created_attribute,'created_attributesss')
	 if (row.created_attribute!=undefined) {
		let attributes = row.attribute
		var fieldnames = attributes.toLowerCase();
		var atts_name = row.created_attribute;
		var att_list = atts_name.split(",");
			  console.log(att_list,'att_list')
			  console.log(attributes)
		var m = {
		   label: row.attribute,
		   fieldname:row.attribute,
		   fieldtype: 'MultiSelectPills',
		   options:att_list,
		};
			  console.log(m,'m')
		fields.push(m)
	 }
  
  
  
  }
  console.log(fields,'fileds')
	  let d = new frappe.ui.Dialog({
		title: 'Multiple Variant',
		fields:fields,
		primary_action_label: 'Submit',
		primary_action(values) {
  
		  frappe.call({
			method: "navya.api_folder.py.item.make_muli_variants_pro",
			args: {
			  "values": values
			},
			callback(r) {
			  console.log(r.message, 999)
  
			}
		  });
  
  
  
		  d.hide();
		}
	  });
  
	  d.show();
  
  
  
	}, __('Make'));
  
  
  });
//-------------------------  


// frappe.ui.form.on('Project',  'refresh',  function(frm) {
//     if(cur_frm.doc.name) {
// 	frm.add_custom_button(__('Make Scrap Item'), function(){
		
// 	frappe.call({
// 		method: "navya.api_folder.py.project.make_scrap_item_pro",
// 				args: {
// 					"name":cur_frm.doc.name,
// 				},
// 				callback(r) {
// 					console.log(r.message,999)

// 				}
// 	});


	

	
// }, __('Make'));
// }


// });
