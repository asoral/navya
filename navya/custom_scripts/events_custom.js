
//qty fetch in table
frappe.ui.form.on("Event Item", "item_code", function(frm,cdt,cdn) {
           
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
