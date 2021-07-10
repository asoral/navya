// var flag = 0;
// frappe.ui.form.on("Item", {
// 	onload: function (frm) {
// 		if(frm.doc.item_group=='Sample' &&  frm.doc.item_group=='Ready Stock')){
// 			if(flag == 0){
// 	    		var numb = (frm.doc.item_code).replace( /[^\d].*/, '' );
// 	    		frappe.model.set_value(frm.doc.doctype, frm.doc.name, 'weightage', numb)
//     		 	frm.save()
//     		 	flag = 1
//     		}
// 		}
// 	}
// });
