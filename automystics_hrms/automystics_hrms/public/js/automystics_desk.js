// Automystics Desk support bootstrap (kept intentionally small).
frappe.provide("automystics_hrms");

automystics_hrms.brand = {
	logo: "/assets/automystics_hrms/images/automystics-logo.svg",
	favicon: "/assets/automystics_hrms/images/automystics-favicon.svg",
};

frappe.ready(() => {
	if (!frappe.boot || frappe.boot.developer_mode == null) return;
	// Quick links into mobile ESS / persona home from Desk awesomebar shortcuts.
	frappe.provide("frappe.ui.keys");
});

$(document).on("app_ready", () => {
	if (frappe.user.has_role("Employee") || frappe.user.has_role("HR Admin")) {
		frappe.ui.keys?.add_shortcut?.({
			shortcut: "shift+e",
			action: () => {
				window.open("/ess", "_blank");
			},
			description: __("Open Automystics ESS"),
		});
	}
});

