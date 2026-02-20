# Copyright (c) 2026, Sharaf Ahamed and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	columns = [
        {"label": "Item", "fieldname": "item", "fieldtype": "Link", "options":"Item", "width": 200},
        {"label": "Purchase Date", "fieldname": "purchase_date", "fieldtype": "Date", "width": 120},
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options":"Supplier", "width": 150},
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options":"Company", "width": 150},
        {"label": "Rate", "fieldname": "rate", "fieldtype": "Currency", "width": 120},
        {"label": "Purchase ID", "fieldname": "purchase_id", "fieldtype": "Link", "options":"Purchase", "width": 150},
    ]
	conditions=""
	if filters.get("item"):
		conditions+=" AND pi.item=%(item)s"
	if filters.get("supplier"):
		conditions+=" AND p.supplier=%(supplier)s"
	if filters.get("company"):
		conditions+=" AND p.company=%(company)s"

	data = frappe.db.sql(
		f"""
		SELECT
			pi.item,
			p.purchase_date,
			p.supplier,
			p.company,
			pi.rate,
			p.name as purchase_id
		FROM
			`tabPurchase` p
		JOIN `tabPurchase item` pi ON p.name = pi.parent
		WHERE p.docstatus = 1
        {conditions}
		ORDER BY p.purchase_date ASC
		""", filters, as_dict=True
	)

	return columns, data