# Copyright (c) 2026, Sharaf Ahamed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class BankAccount(Document):
	def validate(self):
		accountNum=self.account_number
		if not accountNum:
			frappe.throw("Enter Account Number")
		if len(accountNum)!=10:
			frappe.throw("Length should be atleast 10")
		if not accountNum.isdigit():
			frappe.throw("Only should contain numbers ")
	def after_insert(self):
		existing=frappe.db.get_value("Company",self.company_name,"bank_account")
		if not existing:
			frappe.db.set_value("Company",self.company_name,"bank_account",self.name)
		existings=frappe.db.get_value("Supplier",self.company_name,"bank_account",self.name)
		if not existings:
			frappe.db.set_value("Supplier",self.company_name,"bank_account",self.name)