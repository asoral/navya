frappe.ui.form.on("Sales Order", {
	onload: function (frm) {
		frm.add_custom_button(__('Hold Items'), function () {
			console.log("////////////>>>>>>frm", frm.doc)
			var item_code_list = [];
			var item_name_list = [];
			$.each(frm.doc.items,  function(index, row){
				item_code_list.push(row.item_code)
				item_name_list.push(row.item_name)
                console.log("/////////////// item_code_list", item_code_list)
			});
            var table_fields = [
				{
					fieldname: "item_code", fieldtype: "Link",
					in_list_view: 1, label: "Item Code",
					options: "Item",
					change: function() { 
						
					}
				},
				{
					fieldname: "item_name", fieldtype: "Data",
					in_list_view: 1, label: "Item Name"
					
				}
				// {
				// 	fieldname: "opening_amount", fieldtype: "Currency",
				// 	in_list_view: 1, label: "Opening Amount",
				// 	options: "company:company_currency",
				// 	change: function () {
				// 		var this$1 = this;

				// 		dialog.fields_dict.balance_details.df.data.some(function (d) {
				// 			if (d.idx == this$1.doc.idx) {
				// 				d.opening_amount = this$1.value;
				// 				dialog.fields_dict.balance_details.grid.refresh();
				// 				return true;
				// 			}
				// 		});
				// 	}
				// }
			];
			
				var d = new frappe.ui.Dialog({
				title: __('Please select items to hold items for next time'),
				fields: [
					{
						fieldname: "hold_so_items",
						fieldtype: "Table",
						label: "Sales Order Items",
						cannot_add_rows: false,
						in_place_edit: true,
						reqd: 1,
						data: [],
						
						fields: table_fields
					}
				],
				primary_action: function() {
					var data = d.get_values();
                    console.log("///////////////data", data)
					
				},
				primary_action_label: __('Save')
			});
			d.show();
		});
	}
});