// Copyright (c) 2026, Sharaf Ahamed and contributors
// For license information, please see license.txt

frappe.ui.form.on("Sales Item", {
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
frappe.ui.form.on("Sales", {
    setup: function(frm) {
        frm.set_query("item", "items", function(doc, cdt, cdn) {    
            return {
                filters: {
                    company: doc.company,
                    supplier: doc.supplier
                }
            };
        });
    },
    company(frm){
        frm.set_query("bank_account", function() {
            return{
                filters: {
                    company_name:frm.doc.company
                }
            }
        });
        frm.set_query("warehouse",function(){
            return{
                filters:{
                    company:frm.doc.company
                }
            }
        });
    },
    customer(frm){
        frm.set_query("customer_account", function() {
            return{
                filters: {
                    company_name:frm.doc.customer
                }
            }
        });
    },
    refresh(frm){
    if(frm.doc.docstatus==0 && !frm.is_new()){
        frm.add_custom_button("Payment",()=>{
            frappe.new_doc("Payment",{
                company: frm.doc.company,
                customer: frm.doc.customer,
                bill_id: frm.doc.name,
                bank_account: frm.doc.bank_account,
                customer_account: frm.doc.customer_account,
                payment_type: "Sales",
                amount: frm.doc.outstanding_balance
        });
        });
    }
}
})
