# Copyright (c) 2026, Sharaf Ahamed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Warehouse(Document):
	def validate(self):
		if not self.company:
			frappe.throw("Warehouse must belong to a company")