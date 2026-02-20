import frappe
from frappe.model.document import Document


class Purchase(Document):
	def validate(self):
		for row in self.items:
			if not row.qty or row.qty<=0:
				frappe.throw("Quantity should be greater than 0")
			warehouse_comp=frappe.db.get_value(
				"Warehouse",
				self.warehouse,
				"company"
			)
			if warehouse_comp!=self.company:
				frappe.throw("Selected warehouse doesn't belong to the company you're trying for.")
		if not self.outstanding_balance and self.is_new():
			self.outstanding_balance=self.total_amount
		total=self.total_amount
		outstanding=self.outstanding_balance
		if outstanding>total:
			frappe.throw("Out balance can't be greater than total amount")
		if outstanding==total:
			self.paid_status="Not Paid"
		elif outstanding>0:
			self.paid_status="Partially Paid"
		else:
			self.paid_status="Paid"
			
	def before_submit(self):
		if self.outstanding_balance>self.total_amount:
			frappe.throw("Can't exceed total amount")
		elif self.outstanding_balance>0:
			frappe.throw("Payment should made before purchase")

	def on_submit(self):
		company_mail=frappe.db.get_value("Company",self.company,"email")
		if company_mail:
			frappe.sendmail(
				recipients=company_mail,
				subject=f"Purchase confirmed - {self.name}",
				message=f"""
				Dear Team,<br><br>
				Purchase <b>{self.name}</b> has been confirmed.<br><br>
				Please find attached invoice.<br><br>
				Regards
				""",
				attachments=[
					frappe.attach_print(
						self.doctype,
						self.name,
						print_format="Purchase Invoice Print",
					)
				]
			)
		# company_bank_name = frappe.db.get_value(
		# 	"Company",
		# 	self.company,
		# 	"bank_account"
		# )

		# company_bank = frappe.get_doc("Bank Account", company_bank_name)

		# company_bank.balance -= self.total_amount
		# company_bank.save()

		# supplier_bank_name = frappe.db.get_value(
		# 	"Supplier",
		# 	self.supplier,
		# 	"bank_account"
		for row in self.items:
			last_stock=frappe.db.sql(
				"""
				SELECT current_stock FROM `tabStock Ledger`
				WHERE warehouse=%s and item = %s
				ORDER BY creation DESC
				LIMIT 1
				""",(self.warehouse,row.item))
			if last_stock:
				current_stock=last_stock[0][0]
			else:
				current_stock=0
			new_stock=current_stock+row.qty
			frappe.get_doc({
				"doctype":"Stock Ledger",
				"item":row.item,
				"warehouse":self.warehouse,
				"company":self.company,
				"qty":row.qty,
				"voucher_type":"Purchase",
				"voucher_no":self.name,
				"current_stock":new_stock
			}).insert()


	def on_cancel(self):
		for row in self.items:
			frappe.get_doc({
				"doctype":"Stock Ledger",
				"item":row.item,
				"warehouse":self.warehouse,
				"company":self.company,
				"qty":-row.qty,
				"voucher_type":"Purchase",
				"voucher_no":self.name
			}).insert()
		company_bank_name=frappe.db.get_value("Company",self.company,"bank_account")
		balance=frappe.db.get_value("Bank Account",company_bank_name,"balance")
		frappe.db.set_value("Bank Account",company_bank_name,"balance",balance+self.total_amount)