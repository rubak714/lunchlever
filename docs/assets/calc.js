// The same calculation as src/lunchlever/tax.py, in whole cents. A test compares both.
function calculate(facts, year, people, lunches, price, subsidy) {
  const value = facts.meal_value_cents[year];
  const limit = value + facts.top_up_cents;
  const employee = price - subsidy;
  const meals = people * lunches;
  const taxable = Math.min(subsidy, Math.max(0, value - employee));
  const result = {
    limit,
    tax_free_up_to: Math.min(limit, Math.max(0, price - value)),
    employee_pays: employee,
    meals,
    subsidy: meals * subsidy,
    absence_records: lunches > facts.no_absence_records_up_to,
  };
  if (subsidy > limit) return { ...result, status: "over_limit" };
  const flat_tax = Math.floor((meals * taxable * facts.flat_tax_percent + 50) / 100);
  const soli = Math.floor((flat_tax * facts.soli_per_mille_of_tax) / 1000);
  return {
    ...result,
    status: taxable ? "flat_tax" : "no_tax",
    taxable_per_lunch: taxable,
    flat_tax,
    soli,
    total: meals * subsidy + flat_tax + soli,
  };
}

if (typeof module !== "undefined") module.exports = { calculate };
