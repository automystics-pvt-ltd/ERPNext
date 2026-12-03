// Default payroll month dates on new Salary Slips so employee selection
// can resolve Salary Structure Assignment without a confusing empty-date error.
frappe.ui.form.on("Salary Slip", {
	onload(frm) {
		if (!frm.is_new()) return;
		if (!frm.doc.payroll_frequency) {
			frm.set_value("payroll_frequency", "Monthly");
		}
		if (!frm.doc.start_date || !frm.doc.end_date) {
			const today = frappe.datetime.str_to_obj(frappe.datetime.get_today());
			const start = frappe.datetime.obj_to_str(
				new Date(today.getFullYear(), today.getMonth(), 1)
			);
			const end = frappe.datetime.month_end(frappe.datetime.get_today());
			if (!frm.doc.start_date) frm.set_value("start_date", start);
			if (!frm.doc.end_date) frm.set_value("end_date", end);
		}
	},
});
