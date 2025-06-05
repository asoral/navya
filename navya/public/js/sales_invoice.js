frappe.ui.form.on("Sales Invoice", { 

    custom_get_items:function(frm){
        frappe.call({
            method:"navya.navya.custom_script.sales_invoice.sales_invoice.fetch_items",
            args:{
                doc:frm.doc
            },
            callback: function (r) {
                if (r.message) {
                    r.message.forEach(items => {
                        var row = frm.add_child("items")
                        frappe.model.set_value(row.doctype, row.name, "barcode", items.barcode)
                        
                    });
                    frm.refresh_field("items")
                }
            }
        })


        frappe.call({
            method:"navya.navya.custom_script.sales_invoice.sales_invoice.set_invoices",
            args:{
                doc:frm.doc
            },
            callback: function (r) {
                if (r.message) {
                    let current_value = frm.doc.custom_invoice_line_details || "";
                    if (current_value) {
                        current_value += ", " + r.message; 
                    } else {
                        current_value = r.message; 
                    }
        
                    frm.set_value("custom_invoice_line_details", current_value);
                    frm.refresh_field("custom_invoice_line_details");
                }
            }
        })
    }
})
