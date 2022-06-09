

frappe.ui.form.on('Project', {
	refresh: function(frm) {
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






