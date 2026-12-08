frappe.pages["alazab-variables"].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({parent: wrapper, title: __("ALAZAB Variables"), single_column: true});
    const root = document.createElement("div");
    root.className = "p-3";
    page.main[0].appendChild(root);
    const add = (tag, text, parent = root) => {
        const el = document.createElement(tag);
        if (text) el.textContent = text;
        parent.appendChild(el);
        return el;
    };
    const controls = add("div");
    controls.className = "d-flex flex-wrap gap-2 mb-3";
    const source = add("select", "", controls);
    const select = add("select", "", controls);
    const search = add("input", "", controls);
    for (const el of [source, select, search]) {
        el.className = "form-control";
        el.style.maxWidth = "280px";
    }
    for (const name of ["Daftra", "Frappe"]) {
        const option = add("option", name, source);
        option.value = name;
    }
    search.placeholder = __("Search variables");
    const status = add("p");
    status.setAttribute("role", "status");
    const table = add("table");
    table.className = "table table-bordered";
    const head = add("thead", "", table);
    const tr = add("tr", "", head);
    for (const heading of ["Section", "Label", "Code", "Type", "Copy"]) add("th", __(heading), tr);
    const body = add("tbody", "", table);
    let daftra = [], rows = [], doctypes = [], generation = 0, ready = false;
    const call = async (name, args = {}) => (await frappe.call({
        method: "nexus_theme.variables.api." + name, args
    })).message;
    const visible = () => {
        const q = search.value.trim().toLowerCase();
        return rows.filter(row => [row.section, row.label, row.code, row.fieldtype || ""]
            .some(value => value.toLowerCase().includes(q)));
    };
    const render = () => {
        body.replaceChildren();
        const filtered = visible();
        status.textContent = filtered.length + " " + __("variables");
        for (const row of filtered) {
            const tr = add("tr", "", body);
            for (const value of [row.section, row.label, row.code, row.fieldtype || ""]) add("td", value, tr);
            const btn = add("button", __("Copy"), add("td", "", tr));
            btn.className = "btn btn-sm btn-default";
            btn.onclick = async () => {
                try { await navigator.clipboard.writeText(row.code); frappe.show_alert(__("Copied")); }
                catch { frappe.msgprint(__("Clipboard unavailable. Select the code manually.")); }
            };
        }
    };
    const refresh = async () => {
        const ticket = ++generation;
        rows = [];
        render();
        status.textContent = __("Loading");
        try {
            const result = source.value === "Daftra"
                ? daftra.filter(row => !select.value || row.section === select.value)
                : select.value ? await call("get_fields", {doctype: select.value}) : [];
            if (ticket !== generation) return;
            rows = result;
            render();
        } catch {
            if (ticket === generation) status.textContent = __("Unable to load variables");
        }
    };
    const options = async () => {
        if (!ready) return;
        const ticket = ++generation;
        select.replaceChildren();
        rows = [];
        render();
        const mode = source.value;
        try {
            if (mode === "Frappe" && !doctypes.length) doctypes = await call("list_doctypes");
            if (ticket !== generation) return;
            const names = mode === "Daftra" ? [...new Set(daftra.map(r => r.section))] : doctypes.map(d => d.name);
            const blank = add("option", mode === "Daftra" ? __("All sections") : __("Select DocType"), select);
            blank.value = "";
            for (const name of names) add("option", name, select).value = name;
            await refresh();
        } catch { if (ticket === generation) status.textContent = __("Unable to load catalog"); }
    };
    source.onchange = options;
    select.onchange = refresh;
    search.oninput = render;
    page.set_primary_action(__("Export JSON"), () => {
        const url = URL.createObjectURL(new Blob([JSON.stringify(visible(), null, 2)], {type: "application/json"}));
        const link = document.createElement("a");
        link.href = url;
        link.download = "alazab-variables.json";
        link.click();
        URL.revokeObjectURL(url);
    });
    call("get_catalog").then(data => {
        daftra = data.rows;
        ready = true;
        options();
    }).catch(() => { status.textContent = __("Unable to load catalog"); });
};
