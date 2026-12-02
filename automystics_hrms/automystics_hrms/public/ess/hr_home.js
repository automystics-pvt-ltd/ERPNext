(() => {
	const root = document.querySelector("#hr-home");
	if (!root) return;
	const csrf = root.dataset.csrf;
	const toastEl = document.querySelector("#ess-toast");

	function toast(message) {
		toastEl.hidden = false;
		toastEl.textContent = message;
		clearTimeout(toastEl._t);
		toastEl._t = setTimeout(() => {
			toastEl.hidden = true;
		}, 2500);
	}

	async function call(method) {
		const res = await fetch("/api/method/" + method, {
			method: "POST",
			credentials: "same-origin",
			headers: {
				"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
				"X-Frappe-CSRF-Token": csrf,
			},
			body: new URLSearchParams({ cmd: method }),
		});
		const data = await res.json();
		if (data.exc || data._server_messages) {
			let msg = data.exception || "Failed";
			try {
				const sm = JSON.parse(data._server_messages || "[]");
				if (sm[0]) msg = JSON.parse(sm[0]).message || msg;
			} catch (_) {}
			throw new Error(String(msg).replace(/<[^>]+>/g, ""));
		}
		return data.message;
	}

	call("automystics_hrms.api.persona.get_dashboard")
		.then((d) => {
			document.querySelector("#hh-persona").textContent = `${d.persona} · ${d.full_name || d.user}`;
			document.querySelector("#hh-title").textContent = `${d.persona} dashboard`;
			document.querySelector("#hh-kpis").innerHTML = (d.kpis || [])
				.map(
					(k) =>
						`<article class="hh-kpi ${k.tone || ""}"><span>${k.label}</span><strong>${k.value}</strong></article>`
				)
				.join("");
			document.querySelector("#hh-pending").innerHTML =
				(d.pending || [])
					.map((p) => `<li><a href="${p.route}">${p.title}</a></li>`)
					.join("") || "<li>Nothing pending</li>";
			document.querySelector("#hh-actions").innerHTML = (d.quick_actions || [])
				.map((a) => `<a href="${a.route}">${a.label}</a>`)
				.join("");
			document.querySelector("#hh-nav").innerHTML = (d.nav || [])
				.map((a) => `<a href="${a.route}">${a.label}</a>`)
				.join("");
		})
		.catch((err) => toast(err.message));
})();
