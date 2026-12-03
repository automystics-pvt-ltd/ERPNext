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
			}
		},
	});
})();
