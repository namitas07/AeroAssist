/* FLIGHT badge: flight name and ID are fetched automatically (crew roster / active flight). Compact, never blocks clicks. */
(function () {
  if (window.__aaFlight) return; window.__aaFlight = true;
  var st = document.createElement("style");
  st.textContent =
    "#aa-flight{position:fixed;left:10px;bottom:10px;z-index:60;display:flex;gap:10px;align-items:center;" +
    "padding:5px 11px;border-radius:12px;border:1px solid rgba(61,220,240,.6);background:rgba(8,22,36,.92);color:#edf6ff;" +
    "font:600 12px/1.2 Inter,system-ui,'Segoe UI',sans-serif;box-shadow:0 4px 14px rgba(0,0,0,.4);pointer-events:none}" +
    "#aa-flight .lab{font-size:9px;letter-spacing:1.5px;color:#a4bbcd;display:block;font-weight:700}" +
    "#aa-flight b{display:block;font-size:14px;font-weight:800;letter-spacing:.5px;color:#fff;white-space:nowrap}" +
    "#aa-flight .icon{font-size:15px;color:#3ddcf0}";
  document.head.appendChild(st);

  var box = document.createElement("div"); box.id = "aa-flight";
  box.setAttribute("role", "status"); box.setAttribute("aria-label", "Current flight");
  function cell(label) {
    var d = document.createElement("div"), l = document.createElement("span"), v = document.createElement("b");
    l.className = "lab"; l.textContent = label; v.textContent = "-"; d.append(l, v); return { d: d, v: v };
  }
  var icon = document.createElement("span"); icon.className = "icon"; icon.textContent = "\u2708";
  var name = cell("FLIGHT"), id = cell("FLIGHT ID");
  box.append(icon, name.d, id.d); document.body.append(box);

  async function load() {
    try {
      var f = await (await fetch("/api/flight", { cache: "no-store" })).json();
      name.v.textContent = f.name || "-"; id.v.textContent = f.id || "-";
    } catch (e) { /* keep the last values; try again on the next poll */ }
  }
  load(); setInterval(load, 30000);
})();
