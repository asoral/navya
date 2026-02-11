// Copyright (c) 2025, Indictrans and contributors
// For license information, please see license.txt

frappe.ui.form.on("Bulk Work Order", {
    refresh(frm) {
        frm.set_query("work_orders", "work_order", function(doc, cdt, cdn) {
            return {
                filters: [
                    ["docstatus", "=", 1], 
                    ["status", "=", "Not Started"]
                  ]
            };
        });

        frm.add_custom_button("Consolidated Stock Entry", function(){
            frappe.call({
                method:"create_consolidated_stock_entry",
                doc:frm.doc,
                
                callback: function (r) {
                    if (r.message) {
                        frappe.set_route("Form", "Stock Entry", r.message);
                    }
                }
            })
        });


        
        frm.add_custom_button("Start Work Order", function(){
            frappe.call({
                method:"make_stock_entry_for_MTFM",
                doc:frm.doc,
                
                callback: function (r) {
                    if (r.message) {
                        frappe.set_route("Form", "Stock Entry", r.message);
                    }
                }
            })
        },__("Custom"));
        // frm.add_custom_button("MT Stock Entry", function(){
        //     frappe.call({
        //         method:"create_stock_entry",
        //         doc:frm.doc,
               
        //         callback: function (r) {
        //             if (r.message) {
        //                 frappe.set_route("Form", "Stock Entry", r.message);
        //             }
        //         }
        //     })
        // },__("Custom"));
        frm.add_custom_button("Finish Work Order", function(){
            frappe.call({
                method:"make_stock_entry_for_MF",
                doc:frm.doc,
               
                callback: function (r) {
                    if (r.message) {
                        frappe.set_route("Form", "Stock Entry", r.message);
                    }
                }
            })
        },__("Custom"));

        frm.add_custom_button("Create Pick List", function(){
            frappe.call({
                method:"custom_create_pick_list",
                doc:frm.doc,
               
                callback:function(r){
                    if (r.message){
                        frappe.set_route("form", "Pick List" , r.message.name)
                    }
                }
            })
        },__("Pick List"))

        frm.add_custom_button("Create Pick List Stock Entry", function(){
            frappe.call({
                method:"create_stock_entry_from_pick_list",
                doc:frm.doc,
               
                callback:function(r){
                    if (r.message){
                        // frappe.set_route("form", "Pick List" , r.message.name)
                    }
                }
            })
        },__("Pick List"))


        frm.add_custom_button("Submit Job Card", function(){
            frappe.call({
                method:"submit_job_card",
                doc:frm.doc,
               
                callback:function(r){
                    if (r.message){
                        // frappe.set_route("form", "Pick List" , r.message.name)
                    }
                }
            })
        },__("Job Card"))



	},
    get_items(frm) {
        frm.clear_table('required_items'); 

        frappe.call({
            method:"collect_required_items",
            doc:frm.doc,
            args:{
                doc_name:frm.doc.name
            },
            callback(r){
                frm.refresh_field('required_items');
            }
        })
    },
    production_plan:function(frm){
        frappe.call({
            method:"get_work_order",
            doc:frm.doc,
            callback:function(response){
                frm.refresh_field('work_order');
            }
        })
    }

});
