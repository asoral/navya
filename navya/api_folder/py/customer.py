import frappe



@frappe.whitelist()
def set_silvit_cus(doc,method):
	if doc.get("__islocal"):
		mes=["Shoulder","Upper Bust","Cross Back","Cross front","Bust","Under Bust","Waist","Abdomen","Armhole","Bicep","Sleeve Length","Jacket Length","Bottom Waist","Hip","Crouch","Upper Thigh","Lower Thigh","knee","Ankle Mori","Bottom Length","Full Outfit Length","Top Length","Kurta Length"]
		for m  in mes:
			if frappe.db.exists("Measurements",m):
				#frappe.logger("my").debug(f"pppppppppwwwpppppphpours {m['silhouette']}")
				row = doc.append("measurement", {})
				row.parameter = m
				row.round=0.0
				row.label=0.0
