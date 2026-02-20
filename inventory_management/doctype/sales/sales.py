# Copyright (c) 2026, Sharaf Ahamed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Sales(Document):
	def mail_sales(self):
		customer_mail=frappe.db.get_value("Customer",self.customer,"customer_email")
		if customer_mail:
			frappe.sendmail(
				recipients=customer_mail,
				subject=f"Sales confirmed - {self.name}",
				message=f"""
				Dear Team,<br><br>
				Sales <b>{self.name}</b> has been confirmed.<br><br>
				Please find attached invoice.<br><br>
				Regards
				""",
				attachments=[
					frappe.attach_print(
						self.doctype,
						self.name,
						print_format="Sales Print Format",
					)
				]
			)
	def validate(self):
		for row in self.items:
			if not row.qty or row.qty<=0:
				frappe.throw("Quantity should be greater than 0")
			
		if not self.outstanding_balance and self.is_new():
			self.outstanding_balance = self.total_amount
		total = self.total_amount
		outstanding = self.outstanding_balance
		if outstanding > total:
			frappe.throw("Out balance can't be greater than total amount")
		if outstanding == total:
			self.paid_status="Not Paid"
		elif outstanding>0:
			self.paid_status="Partially Paid"
		else:
			self.paid_status="Paid"
		for row in self.items:
			current_stock = frappe.db.get_value(
				"Stock Ledger",
				{
					"item": row.item,
					"warehouse": self.warehouse
				},
				"current_stock",
				order_by="creation desc"
			)
			if current_stock < row.qty:
				frappe.throw(f"{row.item} has only {current_stock} in stock")

	def before_submit(self):
		if self.outstanding_balance > self.total_amount:
			frappe.throw("Can't exceed total amount")
		elif self.outstanding_balance > 0:
			frappe.throw("Payment should made before purchase")

	def on_submit(self):
		self.mail_sales()
		for row in self.items:
			last_stock = frappe.db.sql(
				"""
				SELECT current_stock FROM `tabStock Ledger`
				WHERE warehouse=%s and item = %s
				ORDER BY creation DESC
				LIMIT 1
				""", (self.warehouse, row.item))
			if last_stock:
				current_stock = last_stock[0][0]
			else:
				current_stock = 0
			new_stock = current_stock - row.qty
			frappe.get_doc({
				"doctype": "Stock Ledger",
				"item": row.item,
				"warehouse": self.warehouse,
				"company": self.company,
				"qty": -row.qty,
				"voucher_type": "Sales",
				"voucher_no": self.name,
				"current_stock": new_stock
			}).insert()
        # company_bank_name=frappe.db.get_value("Company",self.company,"bank_account")
        # company_bank=frappe.get_doc("Bank Account",company_bank_name)
        # company_bank.balance+=self.total_amount
        # company_bank.save()
        
        # customer_bank_name=frappe.db.get_value("Customer",self.customer,"bank_account")
        # customer_bank=frappe.get_doc("Bank Account",customer_bank_name)
        # customer_bank.balance-=self.total_amount
        # customer_bank.save()

	def on_cancel(self):
		for row in self.items:
			last_stock = frappe.db.sql(
				"""
				SELECT current_stock FROM `tabStock Ledger`
				WHERE warehouse=%s and item = %s
				ORDER BY creation DESC
				LIMIT 1
				""", (self.warehouse, row.item))
			if last_stock:
				current_stock = last_stock[0][0]
			else:
				current_stock = 0
			new_stock = current_stock + row.qty
			frappe.get_doc({
				"doctype": "Stock Ledger",
				"item": row.item,
				"warehouse": self.warehouse,
				"company": self.company,
				"qty": row.qty,
				"voucher_type": "Sales",
				"voucher_no": self.name,
				"current_stock": new_stock
			}).insert()
