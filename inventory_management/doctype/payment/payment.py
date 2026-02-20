# Copyright (c) 2026, Sharaf Ahamed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Payment(Document):
	def validate(self):
		total_creadit=0
		total_debit=0
		for row in self.payment_entries:
			total_creadit+=row.credit
			total_debit+=row.debit
		self.total_credit=total_creadit
		self.total_debit=total_debit
		if self.total_credit!=self.total_debit:
			frappe.throw("Total cred and deb should be equal")

	def on_submit(self):
		if self.bill_id and self.payment_type=="Purchase":
			purchase_doc=frappe.get_doc("Purchase",self.bill_id)
			purchase_amount=self.total_debit
			purchase_doc.outstanding_balance=purchase_doc.outstanding_balance-purchase_amount
			purchase_doc.save()
		if self.bill_id and self.payment_type=="Sales":
			sales_doc=frappe.get_doc("Sales",self.bill_id)
			sales_amount=self.total_credit
			sales_doc.outstanding_balance=sales_doc.outstanding_balance-sales_amount
			sales_doc.save()

		# if self.bill_id:
			# frappe.db.set_value("Purchase",self.bill_id,"paid",1)
			# frappe.db.set_value("Sales",self.bill_id,"paid",1)
		if self.payment_type=="Purchase":
			company_bank_name=frappe.db.get_value("Company",self.company,"bank_account")
			balance_bank=frappe.db.get_value("Bank Account",company_bank_name,"balance")
			frappe.db.set_value("Bank Account",
					   company_bank_name,
					   "balance",
					   balance_bank-self.total_debit)
			
		elif self.payment_type=="Sales":
			company_bank_name=frappe.db.get_value("Company",self.company,"bank_account")
			balance_bank=frappe.db.get_value("Bank Account",company_bank_name,"balance")
			frappe.db.set_value("Bank Account",company_bank_name,"balance",balance_bank+self.total_credit)

			customer_bank_name=frappe.db.get_value("Customer",self.customer,"bank_account")
			customer_balance=frappe.db.get_value("Bank Account",customer_bank_name,"balance")
			frappe.db.set_value("Bank Account",customer_bank_name,"balance",customer_balance-self.total_credit)

	def on_cancel(self):
		if self.bill_id and self.payment_type=="Purchase":
			frappe.db.set_value(
				"Purchase",
				self.bill_id,
				"outstanding_balance",
				frappe.db.get_value("Purchase", self.bill_id, "outstanding_balance") + self.total_debit
			)
			
		if self.bill_id and self.payment_type=="Sales":
			frappe.db.set_value(
				"Sales",
				self.bill_id,
				"outstanding_balance",
				frappe.db.get_value("Sales", self.bill_id, "outstanding_balance") + self.total_credit
			)

		if self.payment_type=="Purchase":
			company_bank_name=frappe.db.get_value("Company",self.company,"bank_account")
			if company_bank_name:
				balance_bank=frappe.db.get_value("Bank Account",company_bank_name,"balance")
				frappe.db.set_value("Bank Account",
						   company_bank_name,
						   "balance",
						   balance_bank+self.total_debit)
				
		elif self.payment_type=="Sales":
			company_bank_name=frappe.db.get_value("Company",self.company,"bank_account")
			if company_bank_name:
				balance_bank=frappe.db.get_value("Bank Account",company_bank_name,"balance")
				frappe.db.set_value("Bank Account",company_bank_name,"balance",balance_bank-self.total_credit)

			customer_bank_name=frappe.db.get_value("Customer",self.customer,"bank_account")
			if customer_bank_name:
				customer_balance=frappe.db.get_value("Bank Account",customer_bank_name,"balance")
				frappe.db.set_value("Bank Account",customer_bank_name,"balance",customer_balance+self.total_credit)