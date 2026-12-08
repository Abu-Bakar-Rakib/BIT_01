// BIT 01 front-end: websocket, voice in/out, audio-reactive demon, HUD cards.
const $ = s => document.querySelector(s);
const log = $("#log"), cards = $("#cards"), statusEl = $("#status"), txt = $("#txt");
let ws, typingEl = null, appState = "idle";

/* ------------------------------ state ------------------------------ */
function setState(s) {
  appState = s; statusEl.className = "pill " + s; statusEl.textContent = s.toUpperCase();
  Demon.setState(s);
  if (s === "thinking") showTyping(); else hideTyping();
}
setInterval(() => ($("#clock").textContent = new Date().toLocaleTimeString()), 1000);

/* ------------------------------ socket ------------------------------ */
function connect() {
  ws = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`);
  ws.onopen = () => setState("idle");
  ws.onclose = () => { statusEl.textContent = "OFFLINE"; statusEl.className = "pill idle"; setTimeout(connect, 1500); };
  ws.onmessage = e => handle(JSON.parse(e.data));
}
connect();
const send = o => ws?.readyState === 1 && ws.send(JSON.stringify(o));

const caption = (t, dim) => { const c = $("#caption"); c.textContent = t || ""; c.classList.toggle("dim", !!dim); };
function ask(text) {
  text = text.trim(); if (!text) return;
  stopAudio(); addMsg("user", text); caption("“" + text + "”", true);
  inflight++; dropCount = 0;
  send({ type: "user", text, speak: $("#speak").checked });
  txt.value = "";
}

function handle(m) {
  switch (m.type) {
    case "hello": $("#model").textContent = m.model;
      if (!log.children.length) addMsg("bot", `I am **${m.name}**. Speak, ${m.user}, and I will answer.`); break;
    case "state": if (m.value === "thinking" && dropCount) break;
      if (!(m.value === "idle" && (appState === "speaking" || appState === "listening"))) setState(m.value); break;
    case "reply": inflight = Math.max(0, inflight - 1); muteAudio = dropCount > 0; if (dropCount) dropCount--;
      addMsg("bot", m.text); if (!muteAudio) caption(""); break;
    case "audio": if (!muteAudio) playB64(m.data); break;
    case "tool": toolActivity(m); break;
    case "ui": if (m.kind === "play" && muteAudio) break; renderCard(m.kind, m.payload); break;
    case "email_result": emailResult(m); break;
    case "error": addMsg("bot", "⚠️ " + m.text); break;
  }
}

/* ------------------------------ transcript ------------------------------ */
function md(s) {
  const html = window.marked ? marked.parse(s) : s.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  return window.DOMPurify ? DOMPurify.sanitize(html) : html;
}
function katexIn(el) {
  window.renderMathInElement && renderMathInElement(el, { delimiters: [
    { left: "$$", right: "$$", display: true }, { left: "\\[", right: "\\]", display: true },
    { left: "$", right: "$", display: false }, { left: "\\(", right: "\\)", display: false }], throwOnError: false });
}
function addMsg(who, text) {
  hideTyping();
  const d = document.createElement("div"); d.className = "msg " + who;
  d.innerHTML = (who === "bot" ? '<div class="who">BIT 01</div>' : "") + md(text);
  log.appendChild(d); katexIn(d); log.scrollTop = log.scrollHeight;
}
function showTyping() { if (typingEl) return; typingEl = document.createElement("div"); typingEl.className = "typing"; typingEl.innerHTML = "<i></i><i></i><i></i>"; log.appendChild(typingEl); log.scrollTop = log.scrollHeight; }
function hideTyping() { typingEl?.remove(); typingEl = null; }

const ICON = { paper_stats: "📚", novelty_scan: "🧪", create_research_notebook: "📓", quran: "📖", bible: "📜", solve_math: "∑",
  web_search: "🌐", fetch_url: "🔗", market_research: "📈", nasa_apod: "🌌", draft_email: "✉️", check_inbox: "📥", show_chart: "📊", show_decision: "⚖️" };
const acts = {};
function toolActivity(m) {
  const a = $("#activity");
  if (m.status === "start") { const s = document.createElement("span"); s.className = "act"; s.textContent = `${ICON[m.name] || "⚙"} ${m.name}`; a.appendChild(s); (acts[m.name] ||= []).push(s); }
  else { const s = acts[m.name]?.shift(); if (s) { s.classList.add(m.status); setTimeout(() => s.remove(), 4000); } }
}

/* ------------------------------ cards ------------------------------ */
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
function card(cls, title, html) {
  const c = document.createElement("div"); c.className = "card " + cls;
  c.innerHTML = `<h4>${esc(title)}</h4>${html}`; cards.prepend(c); return c;
}
const PAL = ["#ff3b1f", "#ff8a2a", "#ffc35a", "#c2185b", "#8e24aa", "#ff6f61", "#ffd180", "#d84315"];
function renderCard(kind, p) {
  if (kind === "chart") {
    const c = card("chart", p.title, `<canvas></canvas>${p.subtitle ? `<small>${esc(p.subtitle)}</small>` : ""}`);
    const multi = ["pie", "doughnut", "polarArea"].includes(p.type);
    new Chart(c.querySelector("canvas"), {
      type: p.type || "bar",
      data: { labels: p.labels, datasets: p.datasets.map((d, i) => ({ ...d,
        backgroundColor: multi ? PAL : PAL[i % PAL.length] + "cc", borderColor: multi ? "#000" : PAL[i % PAL.length],
        borderWidth: multi ? 1 : 2, tension: .35, fill: p.type === "radar", pointRadius: 2, borderRadius: 4 })) },
      options: { animation: { duration: 900 }, plugins: { legend: { display: multi || p.datasets.length > 1, labels: { color: "#e8cfc8" } } },
        scales: multi ? {} : p.type === "radar" ? { r: { grid: { color: "#ff3b1f22" }, angleLines: { color: "#ff3b1f22" }, pointLabels: { color: "#cbb" }, ticks: { display: false } } }
          : { x: { ticks: { color: "#b9a09a" }, grid: { color: "#ff3b1f12" } }, y: { ticks: { color: "#b9a09a" }, grid: { color: "#ff3b1f12" } } } },
    });
  } else if (kind === "papers") {
    card("papers", p.title, p.papers.map(x => `<div class="paper"><b>${esc(x.title)}</b><br><span>${x.year ?? ""} · ${esc(x.venue || "")} · ${x.citations ?? 0} cites ${x.doi ? `· <a href="${esc(x.doi)}" target="_blank">doi</a>` : ""}</span></div>`).join(""));
  } else if (kind === "decision") {
    const li = a => a.map(x => `<li>${esc(x)}</li>`).join("");
    card("dec", "Decision · " + p.question, `<div class="rec">${esc(p.recommendation)}</div>
      <small>confidence ${p.confidence}%</small><div class="meter"><i style="width:${p.confidence}%"></i></div>
      <div class="cols"><div class="pro"><b>FOR</b><ul>${li(p.pros)}</ul></div><div class="con"><b>AGAINST</b><ul>${li(p.cons)}</ul></div></div>
      ${p.risks.length ? `<small><b>Risks:</b> ${p.risks.map(esc).join(" · ")}</small>` : ""}
      ${p.alternatives.length ? `<br><small><b>Alternatives:</b> ${p.alternatives.map(esc).join(" · ")}</small>` : ""}
      <br><small style="opacity:.7">The final call is yours.</small>`);
  } else if (kind === "email_draft") {
    const c = card("email", "Email draft — review", `<div class="f">To: <b>${esc(p.to)}</b>${p.cc ? ` · Cc: <b>${esc(p.cc)}</b>` : ""}</div>
      <div class="f">Subject: <b>${esc(p.subject)}</b></div><textarea>${esc(p.body)}</textarea>
      <button class="btn">SEND</button><button class="btn ghost">DISCARD</button><small class="res"></small>`);
    c.id = "draft-" + p.id;
    const [sendB, discB] = c.querySelectorAll("button");
    sendB.onclick = () => { send({ type: "confirm_email", id: p.id }); sendB.disabled = true; c.querySelector(".res").textContent = " sending…"; };
    discB.onclick = () => send({ type: "cancel_email", id: p.id });
  } else if (kind === "inbox") {
    card("papers", "Inbox", p.map(m => `<div class="paper"><b>${esc(m.subject)}</b><br><span>${esc(m.from)}</span><br><small>${esc(m.preview.slice(0, 160))}</small></div>`).join(""));
  } else if (kind === "quran") {
    const c = card("quran", `${p.english} · ${p.meaning} · ${p.name}`, p.ayahs.map(a =>
      `<div class="ay" data-i="${a.n}"><div class="ar">${esc(a.arabic)} ﴿${a.n}﴾</div><div class="en">${a.n}. ${esc(a.en)}</div><div class="bn">${esc(a.bn)}</div></div>`).join(""));
    quranCard = c;
  } else if (kind === "play") {
    playList(p.urls, p.label);
  } else if (kind === "math") {
    const c = card("math", "Solved · " + p.op, `<div>$$${p.input}$$</div><div style="text-align:center;color:var(--ember)">⟹</div><div>$$${p.output}$$</div>`);
    katexIn(c);
  } else if (kind === "file") {
    card("file", p.label, `<a class="btn" href="${esc(p.url)}" download>⬇ ${esc(p.name)}</a>`);
  } else if (kind === "links") {
    card("links", p.title, p.links.map(l => `<a href="${esc(l.url)}" target="_blank">↗ ${esc(l.title)}</a>`).join(""));
  } else if (kind === "image") {
    card("img", p.title, p.media_type === "video" ? `<a href="${esc(p.url)}" target="_blank">▶ watch</a>` : `<img src="${esc(p.url)}"><small>${esc(p.caption)}</small>`);
  } else if (kind === "phone") {
    card("phone", "📱 " + p.title, (p.battery != null ? `<div class="meter"><i style="width:${p.battery}%"></i></div>` : "") +
      (p.lines || []).map(l => `<div class="paper">${esc(l)}</div>`).join(""));
  } else if (kind === "scripture") {
    card("scripture", p.title, `<div style="font-size:14px">${esc(p.text)}</div><small>${esc(p.source)}</small>`);
  }
}
function emailResult(m) {
  const c = document.getElementById("draft-" + m.id);
  if (c) { c.querySelector(".res").textContent = " " + m.message; if (m.ok) c.querySelectorAll("button").forEach(b => b.remove()); }
  else addMsg("bot", m.message);
}

/* ------------------------------ audio out ------------------------------ */
let actx, analyser, srcNode, mediaEl, mediaSrc, quranCard = null, playlist = [], plIndex = 0;
function initAudio() {
  if (actx) return;
  actx = new AudioContext(); analyser = actx.createAnalyser(); analyser.fftSize = 1024;
  analyser.connect(actx.destination);
  mediaEl = new Audio(); mediaEl.crossOrigin = "anonymous";
  mediaSrc = actx.createMediaElementSource(mediaEl); mediaSrc.connect(analyser);
  mediaEl.onended = () => { plIndex++; plIndex < playlist.length ? playIdx() : endSpeech(); };
  const buf = new Uint8Array(analyser.fftSize);
  (function meter() {
    analyser.getByteTimeDomainData(buf);
    let s = 0; for (const v of buf) s += ((v - 128) / 128) ** 2;
    Demon.setLevel(Math.sqrt(s / buf.length));
    requestAnimationFrame(meter);
  })();
}
// Replies arrive as several mp3 chunks: play them back-to-back.
let audioQ = [], qBusy = false;
function playB64(b64) { initAudio(); audioQ.push(b64); if (!qBusy) nextChunk(); }
async function nextChunk() {
  const b64 = audioQ.shift();
  if (!b64) { qBusy = false; srcNode = null; if (!playlist.length) endSpeech(); return; }
  qBusy = true;
  try {
    const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    const buf = await actx.decodeAudioData(bytes.buffer);
    srcNode = actx.createBufferSource(); srcNode.buffer = buf; srcNode.connect(analyser);
    srcNode.onended = () => { if (qBusy) nextChunk(); };
    if (appState !== "speaking") startSpeech();
    srcNode.start();
  } catch { nextChunk(); }
}
function playList(urls, label) {
  initAudio(); playlist = urls; plIndex = 0;
  const go = () => { if (qBusy || audioQ.length) return setTimeout(go, 300); startSpeech(); playIdx(); };  // recite after the spoken intro
  setTimeout(go, 400);
}
function playIdx() {
  mediaEl.src = playlist[plIndex]; mediaEl.play();
  quranCard?.querySelectorAll(".ay").forEach((el, i) => { el.classList.toggle("now", i === plIndex); if (i === plIndex) el.scrollIntoView({ block: "nearest", behavior: "smooth" }); });
}
function stopAudio() {
  audioQ = []; qBusy = false;
  try { srcNode?.stop(); } catch {} srcNode = null;
  if (mediaEl) { mediaEl.pause(); } playlist = [];
  quranCard?.querySelectorAll(".ay.now").forEach(e => e.classList.remove("now"));
  if (appState === "speaking") endSpeech();
}
function startSpeech() { setState("speaking"); pauseRecog(); }
function endSpeech() { playlist = []; echoUntil = Date.now() + 700; setState("idle"); }

/* ------------------------------ voice in ------------------------------ */
// Modes: ptt (hold Space / mic), wake ("BIT 01, …"), live (continuous conversation; say "stop" any time)
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let rec, listening = false, mode = "ptt", hf = null, buf = "", commitT = null, echoUntil = 0, inflight = 0, dropCount = 0, muteAudio = false, armed = false;
const WAKE = /^(?:hey |ok |okay )?(bit\s*(?:01|one|1)|demon|damon|diamond|ডিমন|ডেমন)[,.!\s]*/i;
const STOP = /^(?:\s*(?:ok|okay|bit\s*(?:01|one|1)|demon|please|hey)[,\s]*)*(stop|stop it|stop talking|wait|enough|quiet|silence|shut up|cancel|hold on|that's enough|থামো|থাম|থামাও|চুপ|চুপ করো|বন্ধ করো|থাক|স্টপ)[\s.!।]*$/i;
const isStop = t => STOP.test(t.trim());
const busyNow = () => appState === "speaking" || appState === "thinking" || Date.now() < echoUntil;

function makeRec(continuous) {
  const r = new SR(); r.lang = $("#lang").value; r.interimResults = true; r.continuous = continuous; return r;
}
function halt() {
  stopAudio();
  if (inflight) dropCount = inflight;               // a reply still on its way will stay silent
  setState("idle"); caption("Stopped.", true); setTimeout(() => $("#caption").textContent === "Stopped." && caption(""), 1500);
}
function startPTT() {
  if (!SR) return addMsg("bot", "Speech recognition needs **Chrome** or **Edge**. Type instead.");
  initAudio(); stopAudio(); if (listening) return;
  hfStop();
  rec = makeRec(false); listening = true; $("#mic").classList.add("on"); setState("listening");
  let final = "";
  rec.onresult = e => { let s = ""; for (const r of e.results) { s += r[0].transcript; if (r.isFinal) final = s; } txt.value = s; caption(s, true); };
  rec.onend = () => { listening = false; $("#mic").classList.remove("on"); if (appState === "listening") setState("idle");
    if (final || txt.value) ask(final || txt.value); hfStart(); };
  rec.onerror = () => {};
  rec.start();
}
function stopPTT() { if (listening) rec.stop(); }

function hfStart() {
  if (!SR || mode === "ptt" || hf || listening) return;
  hf = makeRec(true);
  hf.onresult = e => {
    for (let k = e.resultIndex; k < e.results.length; k++) {
      const r = e.results[k], said = r[0].transcript.trim();
      if (!said) continue;
      if (!r.isFinal) {                               // instant reaction to "stop" while I talk
        if ((appState === "speaking" || appState === "thinking") && isStop(said)) halt();
        else if (!busyNow() && (mode === "live" || armed)) caption((buf + " " + said).trim(), true);
        continue;
      }
      buf = (buf + " " + said).trim();
      clearTimeout(commitT); commitT = setTimeout(commit, mode === "live" ? 1100 : 400);
    }
  };
  hf.onend = () => { hf = null; if (mode !== "ptt") setTimeout(hfStart, 250); };
  hf.onerror = e => { if (e.error === "not-allowed") { setMode("ptt"); addMsg("bot", "Microphone blocked. Allow it in the browser, then pick LIVE again."); } };
  try { hf.start(); } catch { hf = null; }
}
function hfStop() { if (hf) { hf.onend = null; try { hf.abort(); } catch {} hf = null; } }

function commit() {
  const t = buf.trim(); buf = "";
  if (!t) return;
  if (isStop(t)) { halt(); return; }
  if (busyNow()) {                                    // while I speak, anything but "BIT 01, …" is my own echo
    if (WAKE.test(t)) { halt(); const c = t.replace(WAKE, "").trim(); if (c) ask(c); }
    return;
  }
  if (mode === "live") { ask(t.replace(WAKE, "")); return; }
  if (armed) { armed = false; ask(t.replace(WAKE, "")); return; }
  if (WAKE.test(t)) { const c = t.replace(WAKE, "").trim(); if (c) ask(c); else { armed = true; caption("Yes?", true); setState("listening"); setTimeout(() => { if (armed) { armed = false; if (appState === "listening") setState("idle"); caption(""); } }, 7000); } }
}
const HINTS = { ptt: "Hold Space or click the mic", wake: "Say “BIT 01, …” then your question · “stop” silences me",
  live: "LIVE · just talk · say “stop” to silence me · “BIT 01, …” to cut in" };
function setMode(m) {
  mode = m; $("#mode").value = m; $("#hint").textContent = HINTS[m];
  document.body.classList.toggle("live", m === "live");
  try { localStorage.setItem("bit_01-mode", m); } catch {}
  hfStop(); if (m !== "ptt") { initAudio(); hfStart(); }
}
function pauseRecog() {}
function resumeRecog() {}

/* ------------------------------ controls ------------------------------ */
$("#mic").onclick = () => (listening ? stopPTT() : startPTT());
$("#send").onclick = () => ask(txt.value);
txt.onkeydown = e => { if (e.key === "Enter") ask(txt.value); };
$("#mode").onchange = e => setMode(e.target.value);
$("#reset").onclick = () => { send({ type: "reset" }); log.innerHTML = ""; cards.innerHTML = ""; };
let spaceDown = false;
addEventListener("keydown", e => {
  if (e.key === "Escape") stopAudio();
  if (e.code === "Space" && document.activeElement !== txt && !spaceDown) { spaceDown = true; e.preventDefault(); startPTT(); }
});
addEventListener("keyup", e => { if (e.code === "Space" && spaceDown) { spaceDown = false; stopPTT(); } });
const setTextMode = on => { document.body.classList.toggle("voice-only", !on); try { localStorage.setItem("bit_01-text", on ? "1" : "0"); } catch {} };
$("#textmode").onchange = e => setTextMode(e.target.checked);
try { $("#textmode").checked = localStorage.getItem("bit_01-text") === "1"; } catch {}
setTextMode($("#textmode").checked);
$("#boot").onclick = () => { initAudio(); actx.resume(); $("#boot").remove();
  let m = "ptt"; try { m = localStorage.getItem("bit_01-mode") || "ptt"; } catch {} setMode(m); };
