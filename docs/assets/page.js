// Draws the calculator. The numbers come from calc.js, the words from the page.
const { facts, words, lang } = JSON.parse(document.getElementById("data").textContent);
const $ = (id) => document.getElementById(id);
const locale = lang === "de" ? "de-DE" : "en-IE";
const euro = (cents) => (cents / 100).toLocaleString(locale, { style: "currency", currency: "EUR" });
const whole = (input) => Math.min(Number(input.max), Math.max(Number(input.min), Math.round(Number(input.value) || 0)));

function draw() {
  const price = Math.round(Math.min(50, Math.max(1, Number($("price").value) || 1)) * 100);
  const lever = $("subsidy");
  lever.max = Math.min(price, 1500);
  const subsidy = Number(lever.value);
  const year = document.querySelector("[name=year]:checked").value;
  const r = calculate(facts, year, whole($("people")), whole($("lunches")), price, subsidy);

  const free = (r.tax_free_up_to / lever.max) * 100;
  const top = Math.min(100, (r.limit / lever.max) * 100);
  $("track").style.background =
    `linear-gradient(90deg, var(--aqua) ${free}%, var(--orange) ${free}% ${top}%, var(--red) ${top}%)`;
  $("shown").textContent = euro(subsidy);
  lever.setAttribute("aria-valuetext", euro(subsidy));
  $("verdict").textContent = words[r.status].replace("{limit}", euro(r.limit)).replace("{free}", euro(r.tax_free_up_to));

  const over = r.status === "over_limit";
  const rows = [
    [words.employee, euro(r.employee_pays)],
    [words.meals, r.meals.toLocaleString(locale)],
    [words.subsidy, euro(r.subsidy)],
    [words.tax, over ? words.salary : euro(r.flat_tax)],
    [words.soli, over ? words.salary : euro(r.soli)],
    [words.total, over ? words.payroll : euro(r.total)],
  ];
  $("rows").replaceChildren(...rows.map(([name, value], i) => {
    const row = document.createElement("div");
    if (i === rows.length - 1) row.className = "sum";
    const dt = document.createElement("dt"), dd = document.createElement("dd");
    dt.textContent = name;
    dd.textContent = value;
    row.append(dt, dd);
    return row;
  }));
  $("records").textContent = r.absence_records ? words.records : words.no_records;
}
$("form").addEventListener("input", draw);
$("form").addEventListener("submit", (event) => event.preventDefault());
draw();
