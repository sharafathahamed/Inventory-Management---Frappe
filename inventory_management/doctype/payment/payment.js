// Copyright (c) 2026, Sharaf Ahamed and contributors
// For license information, please see license.txt

frappe.ui.form.on("Payment", {
    refresh(frm) {
        if(!frm.doc.payment_entries||frm.doc.payment_entries.length===0){
            payment_rows(frm);
        }
    },
    amount(frm) {
        payment_rows(frm);
    },
    supplier(frm) {
        payment_rows(frm);
    },
    payment_type(frm) {
        payment_rows(frm);
    }
});
function payment_rows(frm) {
    if (!frm.doc.amount) return;

    frm.clear_table("payment_entries");
    if (frm.doc.payment_type == "Purchase" && frm.doc.supplier) {
        let r1 = frm.add_child("payment_entries");
        r1.account = frm.doc.bank_account;
        r1.party_type = "Supplier";
        r1.party = frm.doc.supplier;
        r1.debit = frm.doc.amount;
        r1.credit = 0;

        let r2 = frm.add_child("payment_entries");
        r2.account = frm.doc.supplier_account;
        r2.party_type = "Company";
        r2.party = frm.doc.company;
        r2.debit = 0;
        r2.credit = frm.doc.amount;
    }
    if (frm.doc.payment_type == "Sales" && frm.doc.customer) {
        let r1 = frm.add_child("payment_entries");
        r1.account = frm.doc.bank_account;
        r1.party_type = "Customer";
        r1.party = frm.doc.customer;
        r1.debit = frm.doc.amount;
        r1.credit = 0;

        let r2 = frm.add_child("payment_entries");
        r2.account = frm.doc.customer_account;
        r2.party_type = "Company";
        r2.party = frm.doc.company;
        r2.debit = 0;
        r2.credit = frm.doc.amount;
    }
    frm.refresh_field("payment_entries");
}