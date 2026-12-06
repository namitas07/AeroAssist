/* CHECKLIST-ENGINE UI: step card with verify buttons, alternates, score, level, Safe-State Picture, alert banner */
(function () {
  const st = document.createElement("style");
  st.textContent = `
  .cl{display:flex;flex-direction:column;gap:12px}
  .cl-top h3{margin:0;font-size:19px}.cl-sub{opacity:.75;font-size:13px;margin-top:3px}
  .cl-pills{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
  .cl-pill{font-size:12.5px;font-weight:700;padding:4px 12px;border-radius:999px;border:1px solid rgba(120,170,220,.45);background:rgba(20,50,76,.5)}
  .cl-pill.SAFE{background:rgba(45,212,167,.2);border-color:rgba(45,212,167,.6)}
  .cl-pill.CAUTION{background:rgba(251,191,36,.2);border-color:rgba(251,191,36,.6)}
  .cl-pill.URGENT{background:rgba(255,145,60,.25);border-color:rgba(255,145,60,.7)}
  .cl-pill.CRITICAL{background:rgba(255,80,100,.28);border-color:rgba(255,80,100,.8)}
  .cl-alert{padding:10px 12px;border-radius:10px;border:1px solid rgba(255,80,100,.8);background:rgba(255,80,100,.18);font-weight:700}
  .cl-steps{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
  .cl-steps li{border:1px solid rgba(120,170,220,.3);border-radius:12px;padding:10px 12px;background:rgba(20,50,76,.3)}
  .cl-steps li.cur{border-color:rgba(41,217,240,.9);background:rgba(41,217,240,.12)}
  .cl-steps li.V,.cl-steps li.ALT-V{border-color:rgba(45,212,167,.55)}
  .cl-steps li.FAILED{border-color:rgba(255,80,100,.8);background:rgba(255,80,100,.12)}
  .cl-steps li.ALT,.cl-steps li.CXL{border-color:rgba(251,191,36,.8);background:rgba(251,191,36,.12)}
  .cl-row{display:flex;gap:10px;align-items:baseline}.cl-badge{font-size:12px;font-weight:700;white-space:nowrap}
  .cl-act{font-weight:700}.cl-cue,.cl-alt{font-size:13.5px;margin-top:4px;opacity:.9}
  .cl button{cursor:pointer;font:inherit;font-weight:700;border-radius:999px;padding:7px 14px;margin:8px 8px 0 0;
    border:1px solid rgba(120,170,220,.55);background:rgba(41,217,240,.14);color:inherit}
  .cl button:hover{background:rgba(41,217,240,.3)}.cl button:disabled{opacity:.45;cursor:default}
  .cl button.no{border-color:rgba(255,80,100,.7);background:rgba(255,80,100,.14)}
  .cl button.cx{border-color:rgba(251,191,36,.8);background:rgba(251,191,36,.14)}
  .cl-box{border:1px solid rgba(120,170,220,.35);border-radius:12px;padding:12px;background:rgba(20,50,76,.3)}
  .cl-box h4{margin:0 0 6px;font-size:14px;letter-spacing:.5px}
  .cl-box ul{margin:0;padding-left:20px}.cl-box li{margin:3px 0}
  .cl-lvl{padding:12px;border-radius:12px;font-weight:700;border:1px solid}
  .cl-lvl.SAFE{border-color:rgba(45,212,167,.7);background:rgba(45,212,167,.16)}
  .cl-lvl.CAUTION{border-color:rgba(251,191,36,.7);background:rgba(251,191,36,.16)}
  .cl-lvl.URGENT{border-color:rgba(255,145,60,.8);background:rgba(255,145,60,.2)}
  .cl-lvl.CRITICAL{border-color:rgba(255,80,100,.9);background:rgba(255,80,100,.24)}
  .cl-ssp label{display:flex;gap:8px;align-items:flex-start;margin:6px 0;cursor:pointer}
  .cl-cite{font-size:13.5px;border-left:3px solid rgba(41,217,240,.8);padding:6px 10px;background:rgba(41,217,240,.08)}
  .cl-mono{font-family:ui-monospace,monospace;font-size:13px;white-space:pre-wrap}`;
  document.head.appendChild(st);

  const send = t => (window.AeroSend ? window.AeroSend(t) : console.warn("AeroSend missing"));
  function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function lock(root) { root.querySelectorAll("button,input").forEach(b => b.disabled = true); }
  function btn(label, cls, text, root) { const b = el("button", cls, label); b.onclick = () => { lock(root); send(text); }; return b; }

  /* FULL-TRANSLATE: every label comes from r.labels (server-translated); the texts sent back stay English */
  function draw(r) {
    const c = r.checklist; if (!c) return;
    const Lb = r.labels || {}; const L = (k, d) => Lb[k] || d;
    const BADGE = { V: "✔ " + L("v", "Verified"), "ALT-V": "✔ " + L("altv", "Verified (alternate)"), FAILED: "✖ " + L("failed_b", "FAILED"),
                    ALT: "⚠ " + L("alt_b", "Not verified · alternate"), CXL: "⚠ " + L("cxl_b", "Cancelled · alternate"), pending: "○" };
    const box = document.getElementById("reply"); box.replaceChildren();
    const root = el("div", "cl"); box.append(root);

    const top = el("div", "cl-top");
    top.append(el("h3", "", c.topic),
      el("div", "cl-sub", L("sec", "Section") + " " + c.section + " · " + L("pg", "page") + " " + c.page + " · " + L("sheet", "verification sheet") + " " + c.sheet + " " + L("pg", "page") + " " + c.sheet_page));
    const pills = el("div", "cl-pills");
    pills.append(el("span", "cl-pill", L("v", "Verified") + " " + c.verified + "/" + c.total), el("span", "cl-pill", L("failed", "Failed") + " " + c.failed));
    if (c.level) pills.append(el("span", "cl-pill " + c.level, L("level", "Level") + " " + c.level));
    top.append(pills); root.append(top);

    if (c.alert) {
      const f = c.alert.flight_name || c.alert.flight_id ? L("flight", "Flight") + " " + (c.alert.flight_name || L("not_set", "NOT SET")) + " · ID " + (c.alert.flight_id || L("not_set", "NOT SET"))
                                                          : L("flight_unset", "Flight name and ID NOT SET (use the Flight panel)");
      root.append(el("div", "cl-alert", "🚨 " + L("alerted", "Ground team alerted automatically") + " · " + L("alert", "Alert") + " #" + c.alert.id + " · " + f));
    }

    const ol = el("ol", "cl-steps");
    c.steps.forEach(s => {
      const li = el("li", (s.current ? "cur " : "") + s.status);
      const row = el("div", "cl-row");
      row.append(el("span", "cl-badge", s.current && s.status === "pending" ? "▶ " + L("now", "NOW") : (BADGE[s.status] || "○")),
                 el("span", "cl-act", L("step", "Step") + " " + s.n + ": " + s.action));
      li.append(row);
      if (s.current || s.status === "FAILED") li.append(el("div", "cl-cue", L("confirm", "Confirm") + ": " + s.cue));
      if (s.status === "ALT" || s.status === "CXL" || s.status === "FAILED")
        li.append(el("div", "cl-alt", L("alternate", "Alternate") + " A" + s.n + ": " + s.alt));
      if (s.current) {
        const alt = s.status === "ALT" || s.status === "CXL";
        li.append(btn("✔ " + (alt ? L("btn_av", "Alternate verified") : L("v", "Verified")), "", "Verified", li),
                  btn("✖ " + (alt ? L("btn_af", "Alternate failed") : L("btn_no", "Not seen")), "no", "Not verified", li));
        if (!alt) li.append(btn(L("btn_cx", "Cancel step"), "cx", "Cancel this step", li));
      }
      ol.append(li);
    });
    root.append(ol);

    if (c.phase === "stop") {
      const b = el("div", "cl-box"); b.append(el("h4", "", L("stop_chk", "STOP-RULE CHECK")), el("div", "", c.stop_question + "?"));
      b.append(btn(L("yes", "Yes"), "no", "Yes", b), btn(L("no", "No"), "", "No", b)); root.append(b);
    }
    if (c.phase === "ssp") {
      const b = el("div", "cl-box cl-ssp"); b.append(el("h4", "", L("ssp_tick", "SAFE-STATE PICTURE · tick what the display shows")));
      const boxes = c.ssp.map((t, i) => { const l = el("label"); const k = document.createElement("input"); k.type = "checkbox";
        l.append(k, el("span", "", t)); b.append(l); return k; });
      const go = el("button", "", L("conf_pic", "Confirm picture"));
      go.onclick = () => { const on = [], off = []; boxes.forEach((k, i) => (k.checked ? on : off).push(i + 1));
        lock(b); send("SSP shown: " + on.join(",") + "; not shown: " + off.join(",")); };
      b.append(go); root.append(b);
    }
    if (c.level) {
      const l = el("div", "cl-lvl " + c.level); l.append(el("div", "", L("score", "Score") + " " + c.verified + "/" + c.total + " · " + c.level), el("div", "", c.level_text));
      root.append(l);
      root.append(el("div", "cl-box", L("escal", "Entry escalation") + ": " + c.escalation));
      (c.stop_notes || []).forEach(n => root.append(el("div", "cl-box", L("stop_app", "STOP-RULE applied") + ": " + n)));
      if (c.open_items && c.open_items.length) {
        const b = el("div", "cl-box"); b.append(el("h4", "", L("open_h", "OPEN ITEMS AND SOLUTIONS"))); const u = el("ul");
        c.open_items.forEach(o => u.append(el("li", "", L("step", "Step") + " " + o.n + " (" + o.action + ") " + L("failed_w", "FAILED") + ". " + L("alternate", "Alternate") + ": " + o.alt)));
        b.append(u); root.append(b);
      }
      const s = el("div", "cl-box"); s.append(el("h4", "", L("ssp_h", "SAFE-STATE PICTURE")));
      s.append(el("div", "", c.ssp_missing && c.ssp_missing.length ? L("not_shown", "NOT shown") + ": " + c.ssp_missing.join("; ") + ". " + L("ret", "Return to the matching step.") : L("confirmed", "Confirmed") + ": " + c.ssp.join("; ")));
      root.append(s);
      if (c.fallback && c.fallback.length) {
        const b = el("div", "cl-box"); b.append(el("h4", "", L("fb_h", "UNIVERSAL FALLBACK (manual 12.5)"))); const u = el("ul");
        c.fallback.forEach(f => u.append(el("li", "", f.n + " " + f.action + " · " + L("confirm", "Confirm") + ": " + f.cue + " · " + L("if_not", "If not") + ": " + f.alt)));
        b.append(u); root.append(b);
      }
      if (c.mayday) { const b = el("div", "cl-box"); b.append(el("h4", "", L("mayday_h", "MAYDAY TEMPLATE · the pilot transmits")), el("div", "cl-mono", c.mayday)); root.append(b); }
    }
    root.append(el("div", "cl-cite", c.citation));
  }

  const prev = window.show;
  window.show = function (text, r, ms) {
    prev(text, r, ms);
    try { if (r && r.checklist) draw(r); } catch (e) { console.error("checklist ui", e); }
  };
})();
