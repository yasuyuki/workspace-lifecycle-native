export const title = "WSL offload directory used by two finishes";
const phase = { waiting: "は展開前", validating: "が検証中", validated: "は検証済み" };
export const state = (v) => {
  if (v.first === "validating" && v.files === "second") return `先が検証中のまま、展開先は後の commit（後${phase[v.second]}）`;
  if (v.mixed) return `先は後の commit の file で検証済み（後${phase[v.second]}）`;
  return `先${phase[v.first]}、後${phase[v.second]}`;
};
export const step = (a) => ({
  FirstExports: "先の finish が自分の commit を展開する",
  SecondExports: "後の finish が展開先を自分の commit で置き換える",
  FirstStepsEnd: "先の finish の検証が終わる",
  SecondStepsEnd: "後の finish の検証が終わる",
  Done: null,
}[a] ?? a);
export const group = (v) =>
  v.mixed || (v.first === "validating" && v.files === "second") ? "attention"
  : v.first === "validated" && v.second === "validated" ? "done" : "work";
export const colors = { work: "blue", attention: "orange", done: "teal" };
