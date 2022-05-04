frappe.provide("frappe.views");
frappe.views.ImageView.prototype.item_html = function(item){



	item._name = encodeURI(item.name);
		const encoded_name = item._name;
		const title = strip_html(item[this.meta.title_field || "name"]);
		const escaped_title = frappe.utils.escape_html(title);
		const _class = !item._image_url ? "no-image" : "";
		const _html = item._image_url
			? `<img data-name="${encoded_name}" src="${item._image_url}" alt="${title}">`
			: `<span class="placeholder-text">
				${frappe.get_abbr(title)}
			</span>`;

		let details = this.item_details_html(item);

		const expand_button_html = item._image_url
			? `<div class="zoom-view" data-name="${encoded_name}">
				${frappe.utils.icon("expand", "xs")}
			</div>`
			: "";

		return `
			<div class="list-image-header">
				<div class="list-image-header-item">
					<div>
						<input class="level-item list-row-checkbox hidden-xs"
							type="checkbox" data-name="${escape(item.name)}">
						${this.get_like_html(item)}
					</div>
				</span>
				</div>
				<div class="image-view-body ${_class}">
					<a data-name="${encoded_name}"
						title="${encoded_name}"
						href="${this.get_form_link(item)}"
					>
						<div class="image-field"
							data-name="${encoded_name}"
						>
							${_html}
						</div>
					</a>
					${expand_button_html}
				</div>
				<div class="image-view-footer">
					<div class="image-title">
						<span class="ellipsis" title="${escaped_title}">
							<a class="ellipsis" href="${this.get_form_link(item)}"
								title="${escaped_title}" data-doctype="${this.doctype}" data-name="${item.name}">
								${title}
							</a>
						</span>
					</div>
					${details}
				</div>
			</div>
		`;


}



frappe.views.ImageView.prototype.item_details_html = function(item){


//	  Image view field in DocType
		if(this.doctype=="Work Order"){
			let info_fields=['expected_delivery_date']
			//let info_fields =
                        //this.get_fields_in_list_view().map(el => el.fieldname) || [];

               const title_field = this.meta.title_field || "name";
               info_fields = info_fields.filter(field => field !== title_field);
                let info_html = `<div><ul class="list-unstyled image-view-info">`;
                let set = false;
                info_fields.forEach((field, index) => {
                        if (item[field] && !set) {
                                if (index == 0) info_html += `<li>${item[field]}</li>`;
                                else info_html += `<li class="text-muted">${item[field]}</li>`;
                                set = true;
                        }
                });
                info_html += `</ul></div>`;
                return info_html;

		}else{
		let info_fields =
			this.get_fields_in_list_view().map(el => el.fieldname) || [];
		
		//const title_field = this.meta.title_field || "name";
		info_fields = info_fields.filter(field => field !== title_field);
		let info_html = `<div><ul class="list-unstyled image-view-info">`;
		let set = false;
		info_fields.forEach((field, index) => {
			if (item[field] && !set) {
				if (index == 0) info_html += `<li>${item[field]}</li>`;
				else info_html += `<li class="text-muted">${item[field]}</li>`;
				set = true;
			}
		});
		info_html += `</ul></div>`;
		return info_html;
		}
}
