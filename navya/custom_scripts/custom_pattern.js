frappe.ui.form.on("Production Plan", {
    onload: function(listview) {
        
    },



    refresh: function (frm) {
        




        // frm.add_custom_button(__('Create and Make Asset Movement'), function () {
        //     frappe.call({
        //         method: "navya.api_folder.py.custom_production_plan.fetch_po_items",
        //         args: { production_plan_name: frm.doc.name },
        //         callback: function (r) {
        //             if (r.message) {
        //                 show_asset_movement_popup(r.message);
        //             }
        //         }
        //     });
        // });

        frm.add_custom_button(__('Create and Make Asset Movement'), function () {
            frappe.call({
                method: "fashion_navya.utils.overides.override_asset.create_asset_movement_from_production_plan",
                args: { production_plan_name: frm.doc.name },
                callback: function (r) {
                    if (r.message) {
                        // show_asset_movement_popup(r.message);
                        frappe.set_route("Form","Asset Movement",r.message)
                    }
                }
            });
        });


    }
});

function show_asset_movement_popup(po_items) {
    const dialog = new frappe.ui.Dialog({
        title: __("Create Asset Movement"),
        fields: [
            {
                fieldtype: "Table",
                fieldname: "items",
                label: "Items",
                fields: [
                    {
                        fieldtype: "Data",
                        fieldname: "item_code",
                        label: __("Item Code"),
                        read_only: 1,
                        in_list_view: 1
                    },
                    {
                        fieldtype: "Link",
                        fieldname: "target_location",
                        label: __("Target Location"),
                        options: "Location",
                        reqd: 1,
                        in_list_view: 1
                    }
                ],
                data: po_items,
                get_data: () => dialog.fields_dict.items.grid.get_data()
            }
        ],
        primary_action_label: __("Create"),
        primary_action: function () {
            const data = dialog.get_values();

            const items_with_target_location = dialog.fields_dict.items.grid.get_data();

            if (items_with_target_location && items_with_target_location.length > 0) {
                frappe.call({
                    method: "navya.api_folder.py.custom_production_plan.create_asset_movement",
                    args: { data: { items: items_with_target_location } },
                    callback: function (r) {
                        if (r.message) {
                            frappe.msgprint(
                                __("Asset Movement {0} created successfully.", [r.message])
                            );
                        }
                    }
                });
                dialog.hide();
            } else {
                frappe.msgprint(__("Please fill in the target location for all items."));
            }
        }
    });

    dialog.show();
}