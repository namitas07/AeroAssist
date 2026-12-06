/* MASTER-CHOICES: tappable answers for pilot questions + per-step Done / Can't do buttons */
(function () {
  const sid = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : String(Date.now());
  let lang = "English";
  const st = document.createElement("style");
  st.textContent =
    ".choices{margin-top:14px;padding:12px;border:1px solid rgba(120,170,220,.35);border-radius:12px;background:rgba(20,50,76,.35)}" +
    ".choices .cq{font-weight:700;margin-bottom:10px}" +
    ".choices button,.stepbtns button{cursor:pointer;font:inherit;font-weight:700;border-radius:999px;padding:8px 16px;margin:0 8px 8px 0;" +
    "border:1px solid rgba(120,170,220,.5);background:rgba(41,217,240,.12);color:inherit}" +
    ".choices button:hover,.stepbtns button:hover{background:rgba(41,217,240,.28)}" +
    ".choices button:disabled,.stepbtns button:disabled{opacity:.45;cursor:default}" +
    ".stepbtns{margin-top:6px}.stepbtns button{padding:3px 11px;font-size:12.5px;margin:0 6px 0 0}" +
    ".stepbtns .no{border-color:rgba(255,107,129,.6);background:rgba(255,107,129,.12)}" +
    "li.unable>span{text-decoration:line-through;opacity:.7}" +
    "li.unable::after{content:'UNABLE - noted';display:inline-block;margin-left:8px;font-size:12px;font-weight:700;color:#ffb3bd}";
  document.head.appendChild(st);

  function wrap(t) {
    return (lang && !/^(English|Hinglish)$/.test(lang)) ? t + " (Reply in " + lang + ".)" : t;
  }

  async function converse(text) {
    const q = document.getElementById("q");
    if (q) q.value = text;
    try {
      const res = await fetch("/api/converse", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: wrap(text), aircraft: document.getElementById("aircraft").value,
                               lang: document.getElementById("lang").value, sid })
      });
      window.show(text, await res.json());
    } catch (e) { window.show(text, { status: "abstain", language: "", reply: "Network error: " + e, sources: [] }); }
  }

  function send(text) {                                   // voice session open -> same path as speaking
    if (typeof ws !== "undefined" && ws && ws.readyState === 1 && typeof ready !== "undefined" && ready) {
      ws.send(JSON.stringify({ type: "text", text: wrap(text) }));
    } else { converse(text); }
  }

  window.ask = async function (textArg) {                 // typed input now uses the same conversation flow
    const el = document.getElementById("q");
    const text = (typeof textArg === "string" ? textArg : el.value).trim();
    if (!text) return;
    el.value = text;
    const b = document.getElementById("send");
    b.disabled = true; b.textContent = "…";
    await converse(text);
    b.disabled = false; b.textContent = "Ask";
  };

  function lock(box) { box.querySelectorAll("button").forEach(b => b.disabled = true); }

  function decorate(r) {
    lang = r.language || lang;
    const reply = document.getElementById("reply");
    document.querySelectorAll(".choices").forEach(e => e.remove());
    if (r.status === "clarification") {
      const c = document.querySelector("#chips .chip");
      if (c) c.textContent = "Question · tap an answer";
    }
    reply.querySelectorAll("ol.steps > li").forEach((li, i) => {
      const txt = li.textContent.trim();
      if (/\bUNABLE\b/i.test(txt)) { li.classList.add("unable"); return; }
      const row = document.createElement("div"); row.className = "stepbtns";
      const done = document.createElement("button"); done.textContent = "✔ Done";
      const no = document.createElement("button"); no.className = "no"; no.textContent = "✖ Can't do";
      done.onclick = () => { lock(row); send('Done: "' + txt + '". What is next?'); };
      no.onclick = () => { lock(row); send('I cannot do this step: "' + txt + '"'); };
      row.append(done, no); li.append(row);
    });
    if (r.options && r.options.length && r.question) {
      const box = document.createElement("div"); box.className = "choices";
      const qd = document.createElement("div"); qd.className = "cq"; qd.textContent = r.question;
      box.append(qd);
      r.options.forEach(o => {
        const b = document.createElement("button"); b.textContent = o;
        b.onclick = () => { lock(box); send('Answer to "' + r.question + '": ' + o); };
        box.append(b);
      });
      reply.append(box);
    }
  }

  window.AeroSend = send;
  const origShow = window.show;
  window.show = function (text, r, ms) {
    origShow(text, r, ms);
    try { decorate(r || {}); } catch (e) { console.error("choices", e); }
  };
})();
