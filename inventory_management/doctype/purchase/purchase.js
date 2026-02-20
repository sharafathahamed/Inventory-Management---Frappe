// Copyright (c) 2026, Sharaf Ahamed and contributors
// For license information, please see license.txt

frappe.ui.form.on("Purchase item", {
	qty(frm,cdt,cdn){
        calculate_total(frm,cdt,cdn);
    },
    rate(frm,cdt,cdn){
        calculate_total(frm,cdt,cdn);
    }
});
function calculate_total(frm,cdt,cdn){
    let row=frappe.get_doc(cdt,cdn);
    frappe.model.set_value(cdt,cdn,"amount",row.rate*row.qty)
    let total=0
    frm.doc.items.forEach(function(d){
            total+=d.amount;
    })
    frm.set_value("total_amount",total)
}
frappe.ui.form.on("Purchase", {
    refresh(frm) {
        frm.toggle_display('payment',
            frm.doc.docstatus==0 && !frm.is_new()
        );
    },
    payment(frm){
        frappe.new_doc("Payment",{
            company: frm.doc.company,
            supplier: frm.doc.supplier,
            bill_id: frm.doc.name,
            payment_type: "Purchase",
            amount: frm.doc.total_amount,
            bank_account: frm.doc.bank_account
        })
    }
})
   
