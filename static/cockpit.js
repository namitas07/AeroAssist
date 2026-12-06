/* Night mode toggle and offline helpers. */
(function () {
  const KEY = "aeroassist.ui";
  let s = { night: false };
  try { s = Object.assign(s, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} };

  const css = document.createElement("style");
  css.textContent = `
  html.aa-night{filter:invert(1) hue-rotate(180deg) brightness(.72) contrast(.92)}
  html.aa-night img,html.aa-night video,html.aa-night canvas{filter:invert(1) hue-rotate(180deg)}
  #aa-bar{position:fixed;right:12px;bottom:12px;z-index:99999;display:flex;gap:8px;font:600 16px system-ui,sans-serif}
  #aa-bar button{min-width:52px;min-height:52px;border-radius:14px;border:2px solid #4a5568;background:#fff;color:#111;cursor:pointer;font:inherit;padding:0 12px}
  #aa-off{position:fixed;left:0;right:0;top:0;z-index:99998;background:#fbbf24;color:#111;text-align:center;padding:10px;font:700 18px system-ui,sans-serif;display:none}
  button.sm.go{min-height:68px;font-size:26px}`;
  document.head.appendChild(css);

  function apply() { document.documentElement.classList.toggle("aa-night", !!s.night); }

  function build() {
    const bar = document.createElement("div"); bar.id = "aa-bar";
    const b = document.createElement("button");
    b.type = "button"; b.textContent = "Night"; b.title = "Toggle night mode"; b.setAttribute("aria-label", "Toggle night mode");
    b.onclick = () => { s.night = !s.night; save(); apply(); };
    bar.append(b);
    const off = document.createElement("div"); off.id = "aa-off";
    const a = document.createElement("a"); a.href = "/offline"; a.textContent = "Open offline checklists";
    off.append("Network down. ", a);
    const sync = () => { off.style.display = navigator.onLine ? "none" : "block"; };
    window.addEventListener("online", sync); window.addEventListener("offline", sync); sync();
    document.body.append(bar, off);
    apply();
  }

  function offlinePrep() {                       // keep a browser copy of the verification sheets
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
    fetch("/api/sheets").then(r => r.ok ? r.text() : Promise.reject()).then(t => {
      try { localStorage.setItem("aeroassist.sheets", t); } catch (e) {}
    }).catch(() => {});
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => { build(); offlinePrep(); });
  else { build(); offlinePrep(); }
})();
