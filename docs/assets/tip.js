// One tooltip for every chart. The same text is in the table under the chart.
const tip = document.createElement("div");
tip.id = "tip";
tip.hidden = true;
document.body.append(tip);
function show(mark, x, y) {
  tip.textContent = mark.dataset.tip;
  tip.hidden = false;
  tip.style.left = Math.max(8, Math.min(x + 14, innerWidth - tip.offsetWidth - 8)) + "px";
  tip.style.top = Math.max(8, y - tip.offsetHeight - 12) + "px";
}
for (const mark of document.querySelectorAll("[data-tip]")) {
  mark.addEventListener("pointermove", (e) => show(mark, e.clientX, e.clientY));
  mark.addEventListener("pointerleave", () => (tip.hidden = true));
  mark.addEventListener("focus", () => { const b = mark.getBoundingClientRect(); show(mark, b.x + b.width / 2, b.y + 20); });
  mark.addEventListener("blur", () => (tip.hidden = true));
}
