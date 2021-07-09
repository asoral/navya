// frappe.ui.form.on('Project', {
// 	onload: function(frm) {
// 		console.log("!!!!!!!!!! onload")
// 		if (frm.doc.__islocal && frm.doc.material_request){

// 			console.log("///////////// frm.doc.material_request", frm.doc.material_request)
// 			frappe.model.open_mapped_doc({
// 				method: "navya.navya.custom_script.project.project.get_items_from_mr",
// 				frm: cur_frm
// 			})
// 		}
// 	}
// });