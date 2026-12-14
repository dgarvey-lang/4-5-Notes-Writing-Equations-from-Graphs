
// ---------- slide scaling ----------
const stage = document.getElementById("stage"), vp = document.getElementById("viewport");
function fit() { const s = Math.min(vp.clientWidth / 1280, vp.clientHeight / 720) * 0.98; stage.style.transform = `scale(${s})`; }
addEventListener("resize", fit); fit();

// ---------- slides + reveal ----------
const slides = [...document.querySelectorAll(".slide")];
let cur = 0, step = 0;
const items = s => [...s.querySelectorAll("[data-o]")];
const maxStep = s => Math.max(0, ...items(s).map(e => +e.dataset.o));
function render() {
  slides.forEach((s, i) => s.classList.toggle("on", i === cur));
  items(slides[cur]).forEach(e => e.classList.toggle("hid", +e.dataset.o > step));
  document.getElementById("count").textContent = `${cur + 1} / ${slides.length}`;
  document.getElementById("prev").disabled = cur === 0 && step === 0;
  const last = cur === slides.length - 1 && step >= maxStep(slides[cur]);
  document.getElementById("next").disabled = last;
  document.getElementById("next").textContent = step < maxStep(slides[cur]) ? "Reveal →" : "Next →";
  wbDraw();
}
function next() {
  if (step < maxStep(slides[cur])) step++;
  else if (cur < slides.length - 1) { cur++; step = 0; }
  render();
}
function prev() {
  if (step > 0) step--;
  else if (cur > 0) { cur--; step = maxStep(slides[cur]); }
  render();
}
function showAll() { step = maxStep(slides[cur]); render(); }
document.getElementById("next").onclick = next;
document.getElementById("prev").onclick = prev;
document.getElementById("showall").onclick = showAll;
stage.addEventListener("click", e => { if (!wbOn && !e.target.closest("button")) next(); });
document.getElementById("fs").onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => {});
addEventListener("keydown", e => {
  if (e.target.closest("input")) return;
  if (e.key === "ArrowRight" || e.key === " " || e.key === "PageDown") { e.preventDefault(); next(); }
  else if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); prev(); }
  else if (e.key === "a" || e.key === "A") showAll();
  else if (e.key === "w" || e.key === "W") toggleWB();
  else if (e.key === "c" || e.key === "C") toggleCalc(calcPanel.hidden);
  else if (e.key === "f" || e.key === "F") document.getElementById("fs").click();
  else if ((e.ctrlKey || e.metaKey) && e.key === "z") { e.preventDefault(); wbUndo(); }
  else if (e.key === "Escape") { if (wbOn) toggleWB(); toggleCalc(false); }
});

// ---------- whiteboard ----------
const cv = document.getElementById("wb"), g = cv.getContext("2d"), blank = document.getElementById("blankpage");
cv.width = 2560; cv.height = 1440;
const ink = {}; // key -> strokes ; key = slide index or "b"+index for the blank board
let wbOn = false, color = "#1d2a33", tool = "pen", blankOn = false, live = null;
const key = () => (blankOn ? "b" : "") + cur;
function wbDraw() {
  blank.classList.toggle("on", blankOn);
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(2, 0, 0, 2, 0, 0);
  for (const s of (ink[key()] || []).concat(live ? [live] : [])) {
    g.save(); g.lineCap = g.lineJoin = "round";
    if (s.t === "er") { g.globalCompositeOperation = "destination-out"; g.lineWidth = 36; g.strokeStyle = "#000"; }
    else if (s.t === "hl") { g.globalAlpha = .35; g.lineWidth = 26; g.strokeStyle = "#ffd400"; }
    else { g.lineWidth = 4; g.strokeStyle = s.c; }
    g.beginPath(); s.p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y));
    if (s.p.length === 1) g.lineTo(s.p[0][0] + .1, s.p[0][1]);
    g.stroke(); g.restore();
  }
}
const pos = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * 1280, (e.clientY - r.top) / r.height * 720]; };
cv.addEventListener("pointerdown", e => { if (!wbOn) return; cv.setPointerCapture(e.pointerId); live = { t: tool, c: color, p: [pos(e)] }; wbDraw(); });
cv.addEventListener("pointermove", e => { if (!live) return; live.p.push(pos(e)); wbDraw(); });
const end = () => { if (!live) return; (ink[key()] ||= []).push(live); live = null; wbDraw(); };
cv.addEventListener("pointerup", end); cv.addEventListener("pointercancel", end);
function wbUndo() { (ink[key()] || []).pop(); wbDraw(); }
const tools = document.getElementById("wbtools"), wbBtn = document.getElementById("wbbtn");
function toggleWB() {
  wbOn = !wbOn; tools.hidden = !wbOn; cv.classList.toggle("live", wbOn); wbBtn.classList.toggle("on", wbOn);
  if (!wbOn && blankOn) { blankOn = false; document.getElementById("wbblank").classList.remove("on"); }
  wbDraw();
}
wbBtn.onclick = toggleWB;
tools.querySelectorAll(".col").forEach(b => b.onclick = () => {
  color = b.dataset.c; tool = "pen";
  tools.querySelectorAll(".col,.tool").forEach(x => x.classList.remove("on")); b.classList.add("on");
});
tools.querySelectorAll(".tool").forEach(b => b.onclick = () => {
  tool = b.dataset.t; tools.querySelectorAll(".col,.tool").forEach(x => x.classList.remove("on")); b.classList.add("on");
});
document.getElementById("wbundo").onclick = wbUndo;
document.getElementById("wbclear").onclick = () => { ink[key()] = []; wbDraw(); };
document.getElementById("wbblank").onclick = e => { blankOn = !blankOn; e.currentTarget.classList.toggle("on", blankOn); wbDraw(); };

// ---------- built-in scientific calculator (same as 4-3) ----------
function calcEval(src) {
  const s = String(src).replace(/\s+/g, "").replace(/−/g, "-").replace(/×/g, "*").replace(/÷/g, "/").replace(/π/g, "p").replace(/√/g, "r").replace(/²/g, "^2");
  let i = 0;
  const peek = () => s[i], eat = c => { if (s[i] === c) { i++; return true; } return false; };
  const fail = () => { throw new Error("bad"); };
  function expr() { let v = term(); for (;;) { if (eat("+")) v += term(); else if (eat("-")) v -= term(); else return v; } }
  function term() { let v = unary(); for (;;) { if (eat("*")) v *= unary(); else if (eat("/")) v /= unary(); else if (peek() === "(" || peek() === "p" || peek() === "r") v *= unary(); else return v; } }
  function unary() { if (eat("-")) return -unary(); if (eat("+")) return unary(); return power(); }
  function power() { const b = primary(); if (eat("^")) return Math.pow(b, unary()); return b; }
  function primary() {
    const c = peek();
    if (c === "(") { i++; const v = expr(); if (!eat(")")) fail(); return v; }
    if (c === "p") { i++; return Math.PI; }
    if (c === "r") { i++; if (eat("(")) { const v = expr(); if (!eat(")")) fail(); return Math.sqrt(v); } return Math.sqrt(primary()); }
    const m = /^[0-9]*\.?[0-9]+|^[0-9]+\.?/.exec(s.slice(i)); if (!m) fail();
    i += m[0].length; return parseFloat(m[0]);
  }
  const v = expr(); if (i !== s.length) fail(); if (!isFinite(v)) throw new Error("undefined"); return v;
}
function calcFormat(v) {
  const r = Math.round(v * 1e10) / 1e10; let out = String(r).replace("-", "−");
  if (r % 1 !== 0) for (let den = 2; den <= 12; den++) { const num = Math.round(r * den); if (Math.abs(num / den - r) < 1e-10) { out += `  =  ${num < 0 ? "−" : ""}${Math.abs(num)}/${den}`; break; } }
  return out;
}
const calcPanel = document.createElement("div");
calcPanel.className = "calcpanel"; calcPanel.hidden = true; calcPanel.setAttribute("role", "dialog"); calcPanel.setAttribute("aria-label", "Scientific calculator");
const keys = [["C", "clr"], ["⌫", "del"], ["(", "("], [")", ")"], ["x²", "²"], ["xʸ", "^"], ["√", "√("], ["π", "π"],
  ["7", "7"], ["8", "8"], ["9", "9"], ["÷", "÷"], ["4", "4"], ["5", "5"], ["6", "6"], ["×", "×"],
  ["1", "1"], ["2", "2"], ["3", "3"], ["−", "−"], ["0", "0"], [".", "."], ["(−)", "−"], ["+", "+"]];
calcPanel.innerHTML = `<div class="calchead"><b>Calculator</b><button type="button" class="calcx" aria-label="close calculator">✕</button></div>
  <input class="calcin" aria-label="calculator input" autocomplete="off" spellcheck="false" placeholder="Type or tap, like (−3)²">
  <div class="calcout" aria-live="polite">&nbsp;</div>
  <div class="calckeys">${keys.map(([l, k]) => `<button type="button" class="ck2${/^[0-9.]$/.test(k) ? " num" : ""}${k === "clr" ? " clr" : ""}" data-k="${k}">${l}</button>`).join("")}
  <button type="button" class="ck2 eq" data-k="=">=</button></div>
  <a class="calclink" href="https://www.desmos.com/scientific" target="_blank" rel="noopener">Open the Desmos scientific calculator ↗</a>`;
document.body.appendChild(calcPanel);
const cin = calcPanel.querySelector(".calcin"), cout = calcPanel.querySelector(".calcout");
let caret = 0, justDone = false;
const track = () => { caret = cin.selectionStart ?? cin.value.length; };
cin.addEventListener("input", () => { track(); justDone = false; });
cin.addEventListener("click", track); cin.addEventListener("keyup", track);
const calc = () => {
  if (!cin.value.trim()) { cout.innerHTML = "&nbsp;"; return; }
  try { cout.textContent = "= " + calcFormat(calcEval(cin.value)); cout.classList.remove("err"); justDone = true; }
  catch (e) { cout.textContent = "Check your parentheses"; cout.classList.add("err"); }
};
cin.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); calc(); } if (e.key === "Escape") toggleCalc(false); });
calcPanel.querySelectorAll(".ck2").forEach(b => b.addEventListener("click", () => {
  const k = b.dataset.k, v = cin.value, at = Math.min(caret, v.length);
  if (k === "=") return calc();
  if (k === "clr") { cin.value = ""; caret = 0; cout.innerHTML = "&nbsp;"; return; }
  if (k === "del") { if (at > 0) { cin.value = v.slice(0, at - 1) + v.slice(at); caret = at - 1; } return; }
  if (justDone && /^[0-9.(√π]/.test(k)) { cin.value = ""; caret = 0; }
  justDone = false;
  const c2 = cin.value, a2 = Math.min(caret, c2.length);
  cin.value = c2.slice(0, a2) + k + c2.slice(a2); caret = a2 + k.length;
}));
const calcBtn = document.getElementById("calcbtn");
function toggleCalc(open) { calcPanel.hidden = !open; calcBtn.classList.toggle("on", open); if (open) caret = cin.value.length; }
calcBtn.onclick = () => toggleCalc(calcPanel.hidden);
calcPanel.querySelector(".calcx").onclick = () => toggleCalc(false);
// drag the calculator by its header so it never covers the work
(() => {
  const h = calcPanel.querySelector(".calchead"); let d = null;
  h.addEventListener("pointerdown", e => { if (e.target.closest("button")) return; const r = calcPanel.getBoundingClientRect(); d = [e.clientX - r.left, e.clientY - r.top]; h.setPointerCapture(e.pointerId); });
  h.addEventListener("pointermove", e => { if (!d) return; calcPanel.style.left = (e.clientX - d[0]) + "px"; calcPanel.style.top = (e.clientY - d[1]) + "px"; calcPanel.style.right = "auto"; calcPanel.style.bottom = "auto"; });
  h.addEventListener("pointerup", () => d = null);
})();

render();
