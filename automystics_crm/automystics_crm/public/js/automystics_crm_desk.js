/*! Automystics CRM desk — Project milestones/blockers panel + helpers. */
(() => {
	const refreshProjectPanel = (frm) => {
		if (!frm?.doc?.name || frm.is_new()) {
			return;
		}
		frappe.call({
			method: "automystics_crm.api.project.get_milestones_and_blockers",
			args: { project: frm.doc.name },
			callback: (r) => {
				const data = r.message;
				if (!data) {
					return;
				}
				const counts = data.counts || {};
				const html = `
					<div class="automystics-project-panel" style="padding:8px 0;">
						<p style="margin:0 0 8px;color:var(--text-muted);">
							Milestones: <b>${counts.milestones || 0}</b>
							&nbsp;·&nbsp; Blockers: <b>${counts.blockers || 0}</b>
							&nbsp;·&nbsp; Overdue: <b>${counts.overdue || 0}</b>
							&nbsp;·&nbsp; Open tasks: <b>${counts.open_tasks || 0}</b>
						</p>
						${renderList("Milestones", data.milestones, (t) => t.is_milestone !== 0)}
						${renderList("Blockers", data.blockers)}
						${renderList("Overdue", data.overdue)}
					</div>`;
				frm.dashboard.clear_headline();
				frm.dashboard.set_headline(html);
			},
		});
	};

	const renderList = (title, rows) => {
		if (!rows || !rows.length) {
			return "";
		}
		const items = rows
			.slice(0, 5)
			.map((t) => {
				const label = frappe.utils.escape_html(t.subject || t.name);
				return `<li><a href="/app/task/${encodeURIComponent(t.name)}">${label}</a>
					<span style="color:var(--text-muted);"> — ${frappe.utils.escape_html(t.status || "")}</span></li>`;
			})
			.join("");
		return `<div style="margin-top:6px;"><strong>${title}</strong><ul style="margin:4px 0 0 16px;">${items}</ul></div>`;
	};

	frappe.ui.form.on("Project", {
		refresh(frm) {
			refreshProjectPanel(frm);
			if (!frm.is_new() && frm.doc.sales_order) {
				frm.add_custom_button(__("Open Sales Order"), () => {
					frappe.set_route("Form", "Sales Order", frm.doc.sales_order);
				});
			}
		},
	});

	frappe.ui.form.on("Sales Order", {
		refresh(frm) {
			if (frm.doc.docstatus === 1) {
				frm.add_custom_button(__("Ensure Project"), () => {
					frappe.call({
						method: "automystics_crm.api.project.create_from_sales_order",
						args: {
							sales_order: frm.doc.name,
							project_template: frm.doc.custom_project_template,
						},
						freeze: true,
						callback: (r) => {
							if (r.message?.project) {
								frappe.set_route("Form", "Project", r.message.project);
							}
						},
					});
				}, __("Automystics"));
				frm.add_custom_button(__("Create Proforma Invoice"), () => {
					frappe.call({
						method: "automystics_crm.api.accounts.create_proforma_from_sales_order",
						args: { sales_order: frm.doc.name },
						freeze: true,
						freeze_message: __("Creating Proforma (no GL)…"),
						callback: (r) => {
							if (r.message?.proforma_invoice) {
								frappe.set_route("Form", "Proforma Invoice", r.message.proforma_invoice);
							}
						},
					});
				}, __("Automystics"));
			}
		},
	});

	frappe.ui.form.on("Quotation", {
		refresh(frm) {
			if (frm.doc.docstatus === 1) {
				frm.add_custom_button(__("Create Proforma Invoice"), () => {
					frappe.confirm(
						__(
							"This creates a Sales Order (if needed) then a Proforma Invoice. Proforma does not post to Accounts Receivable."
						),
						() => {
							frappe.call({
								method: "automystics_crm.api.accounts.create_proforma_from_quotation",
								args: { quotation: frm.doc.name },
								freeze: true,
								callback: (r) => {
									if (r.message?.proforma_invoice) {
										frappe.set_route(
											"Form",
											"Proforma Invoice",
											r.message.proforma_invoice
										);
									}
								},
							});
						}
					);
				}, __("Automystics"));
			}
		},
	});

	frappe.ui.form.on("Sales Invoice", {
		refresh(frm) {
			if (frm.is_new() || !frm.doc.name) {
				return;
			}
			frappe.call({
				method: "automystics_crm.api.accounts.get_sales_invoice_payment_summary",
				args: { sales_invoice: frm.doc.name },
				callback: (r) => {
					const d = r.message;
					if (!d) {
						return;
					}
					const html = `
						<div style="padding:6px 0;">
							<strong>${__("Payment Summary")}</strong>
							<div style="color:var(--text-muted);margin-top:4px;">
								${__("Invoice")}: <b>${format_currency(d.invoice_amount, frm.doc.currency)}</b>
								&nbsp;·&nbsp; ${__("Received")}: <b>${format_currency(d.amount_received, frm.doc.currency)}</b>
								&nbsp;·&nbsp; ${__("Outstanding")}: <b>${format_currency(d.outstanding_amount, frm.doc.currency)}</b>
								&nbsp;·&nbsp; ${__("Paid")}: <b>${(d.payment_percentage || 0).toFixed(1)}%</b>
								&nbsp;·&nbsp; ${__("Status")}: <b>${frappe.utils.escape_html(d.status || "")}</b>
							</div>
						</div>`;
					frm.dashboard.set_headline(html);
				},
			});
			if (frm.doc.docstatus === 1 && flt(frm.doc.outstanding_amount) > 0) {
				frm.add_custom_button(__("Record Payment"), () => {
					frappe.new_doc("Payment Entry", {
						payment_type: "Receive",
						party_type: "Customer",
						party: frm.doc.customer,
						company: frm.doc.company,
					});
				}, __("Automystics"));
			}
			frm.add_custom_button(__("Customer Statement"), () => {
				frappe.set_route("query-report", "Customer Account Statement", {
					customer: frm.doc.customer,
					company: frm.doc.company,
				});
			}, __("Automystics"));
		},
	});

	frappe.ui.form.on("Payment Entry", {
		refresh(frm) {
			if (frm.doc.party_type === "Customer" && frm.doc.party) {
				frm.add_custom_button(__("Customer Statement"), () => {
					frappe.set_route("query-report", "Customer Account Statement", {
						customer: frm.doc.party,
						company: frm.doc.company,
					});
				}, __("Automystics"));
			}
		},
	});

	frappe.ui.form.on("Customer", {
		refresh(frm) {
			if (frm.is_new()) {
				return;
			}
			frm.add_custom_button(__("Account Statement"), () => {
				frappe.set_route("query-report", "Customer Account Statement", {
					customer: frm.doc.name,
				});
			}, __("Accounts"));
			frm.add_custom_button(__("Account Summary"), () => {
				frappe.call({
					method: "automystics_crm.api.accounts.get_customer_account_summary",
					args: { customer: frm.doc.name },
					callback: (r) => {
						const d = r.message || {};
						frappe.msgprint({
							title: __("Customer Account Summary"),
							indicator: "blue",
							message: `
								<p><b>${frappe.utils.escape_html(d.customer_name || d.customer || "")}</b></p>
								<ul>
									<li>${__("Quotations")}: ${d.total_quotations || 0}</li>
									<li>${__("Proforma Invoices")}: ${d.total_proforma_invoices || 0}</li>
									<li>${__("Sales Invoices")}: ${d.total_sales_invoices || 0}</li>
									<li>${__("Invoiced")}: ${format_currency(d.total_invoiced_amount)}</li>
									<li>${__("Received")}: ${format_currency(d.total_received_amount)}</li>
									<li>${__("Outstanding")}: ${format_currency(d.outstanding_amount)}</li>
									<li>${__("Overdue")}: ${format_currency(d.overdue_amount)}</li>
									<li>${__("Unallocated advances")}: ${format_currency(d.advance_payments)}</li>
								</ul>`,
						});
					},
				});
			}, __("Accounts"));
		},
	});
})();
