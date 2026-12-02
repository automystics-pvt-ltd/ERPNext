(() => {
	const root = document.querySelector("#ess-app");
	if (!root) return;

	const csrf = root.dataset.csrf;
	const toastEl = document.querySelector("#ess-toast");
	let state = null;

	function toast(message) {
		toastEl.hidden = false;
		toastEl.textContent = message;
		clearTimeout(toastEl._t);
		toastEl._t = setTimeout(() => {
			toastEl.hidden = true;
		}, 2800);
	}

	async function call(method, args = {}) {
		const body = new URLSearchParams({ ...args, cmd: method });
		const res = await fetch("/api/method/" + method, {
			method: "POST",
			credentials: "same-origin",
			headers: {
				"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
				"X-Frappe-CSRF-Token": csrf,
			},
			body,
		});
		const data = await res.json();
		if (data.exc || data._server_messages) {
			let msg = data.exception || data.exc || "Request failed";
			try {
				const sm = JSON.parse(data._server_messages || "[]");
				if (sm[0]) msg = JSON.parse(sm[0]).message || msg;
			} catch (_) {}
			throw new Error(String(msg).replace(/<[^>]+>/g, ""));
		}
		return data.message;
	}

	function getPosition() {
		return new Promise((resolve) => {
			if (!navigator.geolocation) {
				resolve({ latitude: null, longitude: null });
				return;
			}
			navigator.geolocation.getCurrentPosition(
				(pos) =>
					resolve({
						latitude: pos.coords.latitude,
						longitude: pos.coords.longitude,
					}),
				() => resolve({ latitude: null, longitude: null }),
				{ enableHighAccuracy: true, timeout: 12000, maximumAge: 0 }
			);
		});
	}

	function money(n) {
		return new Intl.NumberFormat("en-IN", {
			style: "currency",
			currency: "INR",
			maximumFractionDigits: 0,
		}).format(Number(n || 0));
	}

	function renderStatus() {
		const s = state.status || {};
		const el = document.querySelector("#ess-status");
		const checked = s.checked_in;
		el.innerHTML = `
			<div>
				<span class="ess-pill ${checked ? "ok" : "warn"}">${checked ? "Checked in" : "Checked out"}</span>
				<p class="ess-meta">${s.last_checkin ? `Last ${s.last_checkin.log_type} · ${s.last_checkin.time}` : "No check-ins yet"}</p>
				<p class="ess-meta">Attendance today: ${s.attendance_today?.status || "Not marked"}</p>
			</div>
			<div class="ess-actions" style="grid-template-columns:1fr;min-width:9rem">
				<button type="button" class="ess-btn primary" id="btn-quick-toggle">${checked ? "Check out" : "Check in"}</button>
			</div>
		`;
		document.querySelector("#btn-quick-toggle")?.addEventListener("click", () =>
			doCheck(checked ? "OUT" : "IN")
		);
	}

	function renderHome() {
		const e = state.employee || {};
		document.querySelector("#ess-name").textContent = e.employee_name || "Employee";
		const bal = (state.leave_balances || [])
			.map((b) => `<li><span>${b.leave_type}</span><strong>${Number(b.balance).toFixed(1)}</strong></li>`)
			.join("") || "<li><span>No leave balance</span><strong>—</strong></li>";
		document.querySelector("#tab-home").innerHTML = `
			<section class="ess-card">
				<h2>Profile</h2>
				<p class="ess-meta">${e.designation || ""} · ${e.department || ""}</p>
				<p class="ess-meta">${e.company || ""} · ${e.name || ""}</p>
				<p class="ess-meta">Location consent: ${state.status?.location_consent ? "Granted" : "Required for GPS check-in"}</p>
				<div class="ess-actions" style="margin-top:0.75rem">
					<a class="ess-btn secondary" style="text-align:center;text-decoration:none;display:flex;align-items:center;justify-content:center" href="/app/employee/${e.name || ""}">Open profile</a>
					<button type="button" class="ess-btn ghost" id="btn-share-login-gps">Share login location</button>
					${
						state.status?.location_consent
							? ""
							: `<button type="button" class="ess-btn primary" id="btn-grant-consent">Grant location consent</button>`
					}
					<a class="ess-btn ghost" style="text-align:center;text-decoration:none;display:flex;align-items:center;justify-content:center" href="/hr-help">Onboarding help</a>
				</div>
			</section>
			<section class="ess-card">
				<h2>Leave balances</h2>
				<ul class="ess-list">${bal}</ul>
			</section>
		`;
		document.querySelector("#btn-share-login-gps")?.addEventListener("click", async () => {
			try {
				const pos = await getPosition();
				if (pos.latitude == null) {
					toast("Location permission denied or unavailable");
					return;
				}
				await call("automystics_hrms.api.ess.record_login_location", pos);
				toast("Login location saved (permission-based)");
			} catch (err) {
				toast(err.message);
			}
		});
		document.querySelector("#btn-grant-consent")?.addEventListener("click", async () => {
			try {
				const r = await call("automystics_hrms.api.ess.grant_location_consent", {
					valid_days: 365,
				});
				toast(r.already ? "Consent already active" : `Consent granted until ${r.valid_upto}`);
				await boot();
			} catch (err) {
				toast(err.message);
			}
		});
	}

	function renderAttendance() {
		document.querySelector("#tab-attendance").innerHTML = `
			<section class="ess-card">
				<h2>Check-in / Check-out</h2>
				<p class="ess-meta">Server time is authoritative. GPS is optional and requires browser permission. Login never marks attendance.</p>
				<div class="ess-actions">
					<button type="button" class="ess-btn primary" id="btn-in">Check in</button>
					<button type="button" class="ess-btn secondary" id="btn-out">Check out</button>
				</div>
			</section>
			<section class="ess-card">
				<h2>Recent attendance</h2>
				<ul class="ess-list" id="att-list"><li>Loading…</li></ul>
			</section>
			<section class="ess-card">
				<h2>Correction request</h2>
				<form class="ess-form" id="corr-form">
					<label>Log type
						<select name="log_type"><option>IN</option><option>OUT</option></select>
					</label>
					<label>Date & time
						<input name="check_time" type="datetime-local" required />
					</label>
					<label>Reason
						<textarea name="reason" rows="3" required></textarea>
					</label>
					<button class="ess-btn primary" type="submit">Submit for approval</button>
				</form>
			</section>
		`;
		document.querySelector("#btn-in")?.addEventListener("click", () => doCheck("IN"));
		document.querySelector("#btn-out")?.addEventListener("click", () => doCheck("OUT"));
		document.querySelector("#corr-form")?.addEventListener("submit", async (ev) => {
			ev.preventDefault();
			const fd = new FormData(ev.target);
			try {
				const pos = await getPosition();
				const r = await call("automystics_hrms.api.ess.submit_attendance_correction", {
					log_type: fd.get("log_type"),
					check_time: String(fd.get("check_time")).replace("T", " "),
					reason: fd.get("reason"),
					latitude: pos.latitude ?? "",
					longitude: pos.longitude ?? "",
				});
				toast(`Correction ${r.name} submitted`);
				ev.target.reset();
			} catch (err) {
				toast(err.message);
			}
		});
		call("automystics_hrms.api.ess.list_attendance", { limit: 20 })
			.then((rows) => {
				const ul = document.querySelector("#att-list");
				ul.innerHTML =
					(rows || [])
						.map(
							(r) =>
								`<li><span>${r.attendance_date} · ${r.status}</span><strong>${r.working_hours ?? "—"}h</strong></li>`
						)
						.join("") || "<li>No attendance rows</li>";
			})
			.catch((err) => toast(err.message));
	}

	function renderLeave() {
		const options = (state.leave_balances || [])
			.map((b) => `<option value="${b.leave_type}">${b.leave_type} (${Number(b.balance).toFixed(1)})</option>`)
			.join("");
		document.querySelector("#tab-leave").innerHTML = `
			<section class="ess-card">
				<h2>Apply leave</h2>
				<form class="ess-form" id="leave-form">
					<label>Leave type
						<select name="leave_type" required>${options || "<option value=''>No balance — ask HR</option>"}</select>
					</label>
					<label>From <input type="date" name="from_date" required /></label>
					<label>To <input type="date" name="to_date" required /></label>
					<label>Reason <textarea name="description" rows="3"></textarea></label>
					<button class="ess-btn primary" type="submit">Submit</button>
				</form>
			</section>
		`;
		document.querySelector("#leave-form")?.addEventListener("submit", async (ev) => {
			ev.preventDefault();
			const fd = new FormData(ev.target);
			try {
				const r = await call("automystics_hrms.api.ess.apply_leave", {
					leave_type: fd.get("leave_type"),
					from_date: fd.get("from_date"),
					to_date: fd.get("to_date"),
					description: fd.get("description") || "",
				});
				toast(`Leave ${r.name} created (${r.status})`);
			} catch (err) {
				toast(err.message);
			}
		});
	}

	function renderPayslips() {
		const rows = state.payslips || [];
		document.querySelector("#tab-payslips").innerHTML = `
			<section class="ess-card">
				<h2>Payslips</h2>
				<ul class="ess-list">
					${
						rows
							.map(
								(p) =>
									`<li><span>${p.start_date} → ${p.end_date}<br><a href="/api/method/frappe.utils.print_format.download_pdf?doctype=Salary%20Slip&name=${encodeURIComponent(p.name)}&format=Standard">Download ${p.name}</a></span><strong>${money(p.net_pay)}</strong></li>`
							)
							.join("") || "<li>No submitted payslips</li>"
					}
				</ul>
			</section>
		`;
	}

	function renderAccess() {
		document.querySelector("#tab-access").innerHTML = `
			<section class="ess-card">
				<h2>Login / logout history</h2>
				<p class="ess-meta">Application access only — separate from attendance check-in.</p>
				<ul class="ess-list" id="login-list"><li>Loading…</li></ul>
			</section>
		`;
		call("automystics_hrms.api.ess.list_login_history", { limit: 25 })
			.then((rows) => {
				document.querySelector("#login-list").innerHTML =
					(rows || [])
						.map(
							(r) =>
								`<li><span>${r.event} · ${r.timestamp}<br>${r.device_type || ""} ${r.browser || ""} ${r.ip_address || ""}</span><strong>${r.session_duration_minutes != null ? r.session_duration_minutes + "m" : "—"}</strong></li>`
						)
						.join("") || "<li>No history</li>";
			})
			.catch((err) => toast(err.message));
	}

	function renderHelp() {
		const hasEmployee = Boolean(state?.employee);
		const consent = state?.status?.location_consent;
		document.querySelector("#tab-help").innerHTML = `
			${!hasEmployee
				? `<section class="ess-card">
				<h2>Admin / HR note</h2>
				<p class="ess-meta">This login has no Employee link, so check-in tabs stay empty. Use Desk workspace Automystics HR to onboard staff, or open the guide below. Employees with a linked User see full ESS tabs.</p>
				<p class="ess-meta"><a href="/app/automystics-hr">Open Automystics HR</a> · <a href="/hr-help">Onboarding help</a></p>
			</section>`
				: ""}
			<section class="ess-card">
				<h2>Location consent</h2>
				<p class="ess-meta">${
					!hasEmployee
						? "Consent is granted per employee (ESS Help after login as that user, or Desk → Employee Location Consent)."
						: consent
							? "GPS check-in is allowed (consent granted)."
							: "Grant consent before geofenced check-in works."
				}</p>
				${
					hasEmployee && !consent
						? `<button type="button" class="ess-btn primary" id="btn-help-consent">Grant location consent</button>`
						: ""
				}
			</section>
			<section class="ess-card">
				<h2>How to check in</h2>
				<ol class="ess-meta" style="padding-left:1.1rem;line-height:1.5">
					<li>Open Attendance tab (employee login)</li>
					<li>Allow browser location</li>
					<li>Stand inside your office geofence</li>
					<li>Tap Check in / Check out</li>
				</ol>
				<p class="ess-meta">Login is not attendance. Access history is under the Access tab.</p>
			</section>
			<section class="ess-card">
				<h2>Quick links</h2>
				<ul class="ess-list" id="help-links"><li>Loading…</li></ul>
			</section>
		`;
		document.querySelector("#btn-help-consent")?.addEventListener("click", async () => {
			try {
				const r = await call("automystics_hrms.api.ess.grant_location_consent", {
					valid_days: 365,
				});
				toast(r.already ? "Consent already active" : `Consent granted until ${r.valid_upto}`);
				await boot();
				document.querySelector('.ess-tabs button[data-tab="help"]')?.click();
			} catch (err) {
				toast(err.message);
			}
		});
		call("automystics_hrms.api.ess.get_help_links")
			.then((data) => {
				document.querySelector("#help-links").innerHTML =
					(data.links || [])
						.map(
							(l) =>
								`<li><a href="${l.href}">${l.label}</a><strong>→</strong></li>`
						)
						.join("") || "<li>No links</li>";
			})
			.catch((err) => toast(err.message));
	}

	function renderGuestHome() {
		document.querySelector("#tab-home").innerHTML = `
			<section class="ess-card">
				<h2>No employee linked</h2>
				<p class="ess-meta">${state.message || "Link a User to an Employee for check-in, leave, and payslips."}</p>
				<div class="ess-actions" style="margin-top:0.75rem">
					<a class="ess-btn primary" style="text-align:center;text-decoration:none;display:flex;align-items:center;justify-content:center" href="/app/automystics-hr">Automystics HR (Desk)</a>
					<a class="ess-btn secondary" style="text-align:center;text-decoration:none;display:flex;align-items:center;justify-content:center" href="/hr-help">Onboarding help</a>
				</div>
			</section>
		`;
	}

	async function doCheck(log_type) {
		try {
			toast("Requesting location permission…");
			const pos = await getPosition();
			const r = await call("automystics_hrms.api.ess.check_in_out", {
				log_type,
				latitude: pos.latitude ?? "",
				longitude: pos.longitude ?? "",
				attendance_source: "ESS Portal",
			});
			toast(
				`${r.log_type} recorded at ${r.time}` +
					(r.working_hours != null ? ` · ${r.working_hours}h` : "")
			);
			await boot();
		} catch (err) {
			toast(err.message);
			// Refresh status after "Already checked in" / geofence errors so header is not stale
			try {
				await boot();
			} catch (_) {}
		}
	}

	function bindTabs() {
		document.querySelectorAll(".ess-tabs button").forEach((btn) => {
			btn.onclick = () => {
				document.querySelectorAll(".ess-tabs button").forEach((b) => b.classList.remove("active"));
				btn.classList.add("active");
				const tab = btn.dataset.tab;
				document.querySelectorAll(".ess-panel").forEach((p) => {
					p.hidden = p.id !== `tab-${tab}`;
					if (p.id === `tab-${tab}`) p.classList.add("active");
					else p.classList.remove("active");
				});
				if (tab === "home") {
					if (state?.employee) renderHome();
					else renderGuestHome();
				}
				if (tab === "attendance") {
					if (!state?.employee) {
						document.querySelector("#tab-attendance").innerHTML =
							`<section class="ess-card"><p class="ess-meta">Link an Employee to this User to check in.</p></section>`;
					} else renderAttendance();
				}
				if (tab === "leave") {
					if (!state?.employee) {
						document.querySelector("#tab-leave").innerHTML =
							`<section class="ess-card"><p class="ess-meta">Link an Employee to apply leave.</p></section>`;
					} else renderLeave();
				}
				if (tab === "payslips") {
					if (!state?.employee) {
						document.querySelector("#tab-payslips").innerHTML =
							`<section class="ess-card"><p class="ess-meta">Link an Employee to view payslips.</p></section>`;
					} else renderPayslips();
				}
				if (tab === "access") {
					if (!state?.employee) {
						document.querySelector("#tab-access").innerHTML =
							`<section class="ess-card"><p class="ess-meta">Access history is available for employee users. Admins: open Employee Login History in Desk.</p><p class="ess-meta"><a href="/app/employee-login-history">Open Login History</a></p></section>`;
					} else renderAccess();
				}
				if (tab === "help") renderHelp();
				history.replaceState({}, "", `#${tab}`);
			};
		});
		const hash = (location.hash || "#home").slice(1);
		const target =
			document.querySelector(`.ess-tabs button[data-tab="${hash}"]`) ||
			document.querySelector(`.ess-tabs button[data-tab="home"]`);
		if (target) target.onclick();
	}

	async function boot() {
		state = await call("automystics_hrms.api.ess.get_context");
		if (!state.employee) {
			document.querySelector("#ess-name").textContent = "No employee linked";
			document.querySelector("#ess-status").innerHTML =
				`<p class="ess-meta">${state.message || "Link a User to an Employee for ESS."} Open the <strong>Help</strong> tab for setup links.</p>`;
			renderGuestHome();
			bindTabs();
			return;
		}
		renderStatus();
		renderHome();
		bindTabs();
	}

	boot().catch((err) => toast(err.message));
})();
