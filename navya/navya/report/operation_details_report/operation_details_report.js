// Copyright (c) 2023, Indictrans and contributors
// For license information, please see license.txt
/* eslint-disable */
frappe.query_reports["Operation Details Report"] = {
    "filters": [{
            fieldname: "op",
            label: __("Operation"),
            fieldtype: "Link",
            options: "Operation"
            // reqd: 1
        },

    ]
};
