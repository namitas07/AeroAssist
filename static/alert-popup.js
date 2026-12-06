/* New-alert popup. Watches the alert list; when a new alert appears it shows a summary popup.
   "Go to alert" opens the alert report in a new window. */
(function () {
  if (window.AeroAlertPopup) return;

  var baseline = null, queue = [], showing = false, busy = false;

  var css = document.createElement("style");
  css.textContent =
    "#aa-overlay{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;" +
    "padding:16px;background:rgba(2,10,18,.78);backdrop-filter:blur(3px);font-family:Inter,system-ui,'Segoe UI',sans-serif}" +
    "#aa-card{width:100%;max-width:760px;max-height:94vh;overflow:auto;background:#0c2232;color:#edf6ff;border:2px solid #ff7189;border-radius:22px;" +
    "box-shadow:0 0 0 8px rgba(255,113,137,.16),0 28px 80px rgba(0,0,0,.65);padding:34px;animation:aa-in .18s ease-out}" +
    "@keyframes aa-in{from{transform:translateY(12px) scale(.97);opacity:0}to{transform:none;opacity:1}}" +
    "@keyframes aa-pulse{0%{box-shadow:0 0 0 0 rgba(255,113,137,.7)}100%{box-shadow:0 0 0 14px rgba(255,113,137,0)}}" +
    "#aa-eyebrow{display:flex;align-items:center;gap:12px;font-size:17px;font-weight:800;letter-spacing:3px;color:#ff879c}" +
    "#aa-dot{width:14px;height:14px;border-radius:50%;background:#ff3b5c;animation:aa-pulse 1.2s infinite}" +
    "#aa-title{margin:14px 0 8px;font-size:36px;font-weight:800;line-height:1.2}" +
    "#aa-sum{margin:0 0 22px;color:#b8cddd;font-size:20px;line-height:1.5}" +
    "#aa-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:26px}" +
    "#aa-grid div{background:#102b3e;border:1px solid #315168;border-radius:14px;padding:12px 16px;font-size:16px;color:#a4bbcd}" +
    "#aa-grid b{display:block;margin-top:4px;font-size:22px;color:#edf6ff;font-weight:700;word-break:break-word}" +
    "#aa-grid .aa-crit b{color:#ff879c}" +
    "#aa-btns{display:flex;gap:14px}" +
    "#aa-btns button{flex:1;font:inherit;font-size:20px;font-weight:700;border-radius:14px;padding:18px 18px;cursor:pointer;border:1px solid #315168;" +
    "background:#102b3e;color:#edf6ff}" +
    "#aa-btns button#aa-go{background:#ff5a78;border-color:#ff5a78;color:#1d0509}" +
    "#aa-btns button:focus-visible{outline:3px solid #5de1f1;outline-offset:2px}" +
    "#aa-more{margin-top:14px;text-align:center;font-size:16px;color:#a4bbcd}" +
    "@media(max-width:560px){#aa-card{padding:22px}#aa-title{font-size:28px}#aa-sum{font-size:18px}#aa-grid{grid-template-columns:1fr}#aa-grid b{font-size:20px}}";
  css.textContent += 
    "/* aa-bigger */#aa-card{max-width:920px;padding:42px}" +
    "#aa-eyebrow{font-size:21px}#aa-dot{width:18px;height:18px}" +
    "#aa-title{font-size:46px}#aa-sum{font-size:25px}" +
    "#aa-grid{gap:16px}#aa-grid div{font-size:20px;padding:16px 20px}#aa-grid b{font-size:28px}" +
    "#aa-btns button{font-size:25px;padding:22px 20px}#aa-more{font-size:20px}" +
    "@media(max-width:560px){#aa-card{padding:24px}#aa-title{font-size:32px}#aa-sum{font-size:20px}#aa-grid b{font-size:22px}}";
  css.textContent +=
    "/* aa-smaller */#aa-card{max-width:560px;padding:24px;max-height:88vh;border-radius:18px}" +
    "#aa-eyebrow{font-size:13px;letter-spacing:2px}#aa-dot{width:11px;height:11px}" +
    "#aa-title{font-size:26px;margin:10px 0 6px}#aa-sum{font-size:15px;margin:0 0 16px;line-height:1.45}" +
    "#aa-grid{gap:10px;margin-bottom:18px}#aa-grid div{font-size:13px;padding:10px 14px;border-radius:12px}" +
    "#aa-grid b{font-size:17px;margin-top:2px}" +
    "#aa-btns{gap:10px}#aa-btns button{font-size:17px;padding:13px 14px;border-radius:12px}#aa-more{font-size:14px;margin-top:10px}" +
    "@media(max-width:560px){#aa-card{padding:18px}#aa-title{font-size:22px}#aa-grid{grid-template-columns:1fr 1fr}}";
  document.head.appendChild(css);

  function el(tag, props, text) {
    var e = document.createElement(tag);
    if (props) Object.keys(props).forEach(function (k) { e[k] = props[k]; });
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function fmtTime(ts) {
    if (!ts) return "-";
    var d = new Date(String(ts).replace(" ", "T") + "Z");
    return isNaN(d) ? ts : d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function cell(label, value, cls) {
    var d = el("div", cls ? { className: cls } : null, label);
    d.appendChild(el("b", null, value));
    return d;
  }

  function close() {
    var o = document.getElementById("aa-overlay");
    if (o) o.remove();
    document.removeEventListener("keydown", onKey, true);
    showing = false;
    next();
  }

  function onKey(e) { if (e.key === "Escape") { e.stopPropagation(); close(); } }

  function openReport(id) {
    var url = "/report?id=" + encodeURIComponent(id);
    var w = window.open(url, "aeroassist-alert-" + id, "popup=yes,width=1040,height=1020,left=40,top=20");
    if (!w) w = window.open(url, "_blank");          // popup features blocked: open as a normal new tab
    if (w && w.focus) w.focus();
  }

  function render(rep) {
    var overlay = el("div", { id: "aa-overlay" });
    overlay.setAttribute("role", "alertdialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.setAttribute("aria-labelledby", "aa-title");
    var card = el("div", { id: "aa-card" });

    var eyebrow = el("div", { id: "aa-eyebrow" });
    eyebrow.append(el("span", { id: "aa-dot" }), document.createTextNode("NEW ALERT DETECTED"));

    var grid = el("div", { id: "aa-grid" });
    grid.append(
      cell("Alert ID", "#" + rep.id),
      cell("Priority", rep.priority, rep.priority === "CRITICAL" ? "aa-crit" : ""),
      cell("Raised by", rep.crew_name + " (" + rep.crew_id + ")"),
      cell("Flight name", rep.flight_name || "-"),
      cell("Flight ID", rep.flight_id || "-"),
      cell("Time", fmtTime(rep.raised_at)),
      cell("Notify", rep.team),
      cell("Status", rep.status === "SENT" ? "Waiting for ground" : rep.status)
    );

    var btns = el("div", { id: "aa-btns" });
    var dismiss = el("button", { id: "aa-dismiss", type: "button" }, "Dismiss");
    var go = el("button", { id: "aa-go", type: "button" }, "Go to alert");
    dismiss.onclick = close;
    go.onclick = function () { openReport(rep.id); close(); };
    btns.append(dismiss, go);

    card.append(eyebrow, el("h2", { id: "aa-title" }, rep.label), el("p", { id: "aa-sum" }, rep.summary), grid, btns);
    if (queue.length) card.append(el("div", { id: "aa-more" }, queue.length + " more new alert" + (queue.length > 1 ? "s" : "") + " waiting"));
    overlay.append(card);
    document.body.append(overlay);
    document.addEventListener("keydown", onKey, true);
    go.focus();
  }

  async function next() {
    if (showing || !queue.length) return;
    var id = queue.shift();
    showing = true;
    try {
      var r = await fetch("/api/alert/" + id + "/report", { cache: "no-store" });
      if (!r.ok) throw new Error("report " + r.status);
      render(await r.json());
    } catch (e) {
      showing = false;
      next();
    }
  }

  var seenKeys = {};

  async function check() {
    if (busy) return;
    busy = true;
    try {
      var r = await fetch("/api/ground/alerts", { cache: "no-store" });
      if (!r.ok) return;
      var rows = await r.json();
      if (!Array.isArray(rows)) return;
      // an alert is new if its number+time was not seen before (numbers restart after "Clear acknowledged")
      var fresh = rows.filter(function (a) { return !seenKeys[a.id + "|" + a.timestamp]; });
      rows.forEach(function (a) { seenKeys[a.id + "|" + a.timestamp] = 1; });
      if (baseline === null) { baseline = 1; return; }          // alerts that existed before this page opened never pop up
      fresh.sort(function (a, b) { return a.id - b.id; })
           .forEach(function (a) { queue.push(a.id); });
      next();
    } catch (e) { /* try again on the next poll */ }
    finally { busy = false; }
  }

  window.AeroAlertPopup = { check: check, open: openReport };
  check();
  setInterval(check, 1500);
})();
