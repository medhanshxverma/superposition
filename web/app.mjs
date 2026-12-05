import { representative as ref, path, pop } from "./engine.mjs";
import { sphere } from "./plots.mjs";
const $ = (id) => document.getElementById(id);
export const catalog = {
  physics: [
    "Physics",
    "Quantum State Lab",
    "Prepare a qubit and watch its density matrix evolve.",
  ],
  split: [
    "Physics",
    "The Split Experiment",
    "Two channels agree on every one-step transition. Follow their populations between measurements.",
  ],
  observe: [
    "Physics",
    "Observation Lab",
    "Choose a measurement strength and condition the latent state on each observed symbol.",
  ],
  map: [
    "Identifiability",
    "Degeneracy Map",
    "Explore the squared error against the original SPY transition matrix.",
  ],
  phase: [
    "Physics",
    "Phase Chamber",
    "Rotate two preparations with the same initial populations and different relative phases.",
  ],
  noise: [
    "Physics",
    "Decoherence Chamber",
    "Compare unobserved dynamics, intermittent measurement and a fully measured chain.",
  ],
  ensemble: [
    "Identifiability",
    "Probability Ensemble",
    "Sweep dephasing along an exactly equivalent family of one-step fits.",
  ],
  tomography: [
    "Physics",
    "Quantum Tomography Lab",
    "Reconstruct a prepared state from seeded finite samples in the Pauli bases.",
  ],
  circuits: [
    "Physics",
    "Circuit Foundry",
    "Compose a one-qubit circuit and sample its final computational-basis measurement.",
  ],
  optimizer: [
    "Numerical methods",
    "Optimizer Observatory",
    "Replay the bounded optimization trace and inspect matched-objective benchmarks.",
  ],
  engine: [
    "Numerical methods",
    "Numerical Engine Room",
    "Inspect independent numerical fixtures and measured runtime.",
  ],
  regime: [
    "Financial research",
    "Regime Engine",
    "Choose an observable definition and inspect its transitions on ECB reference rates.",
  ],
  timeline: [
    "Financial research",
    "Regime Timeline",
    "Inspect the fixing and trailing state available on a selected publication date.",
  ],
  forecast: [
    "Financial research",
    "Forecast Observatory",
    "Compare forecasts evaluated at identical origins and horizons.",
  ],
  uncertainty: [
    "Financial research",
    "Uncertainty Microscope",
    "Inspect paired block-resampled differences in forecast log loss.",
  ],
  three: [
    "Financial research",
    "Beyond Two States",
    "Compare three-state models on a genuine neutral band in ECB fixing changes.",
  ],
  time: [
    "Financial research",
    "Market Time Machine",
    "Compare the saved SPY rolling fits with corrected trailing ECB windows.",
  ],
  archive: [
    "Provenance",
    "Research Archive",
    "Trace the original evidence to the attached notebooks and the mathematical audit.",
  ],
  notebook: [
    "Reproducibility",
    "Research Notebook",
    "Save and replay instrument configurations on this browser.",
  ],
};
function choices() {
  const query = $("search").value.toLowerCase();
  $("choices").innerHTML =
    Object.entries(catalog)
      .filter(([k, v]) => v.join(" ").toLowerCase().includes(query))
      .map(([k, v]) => '<a href="#' + k + '">' + v[1] + "</a>")
      .join("") + '<a href="paper.html">Working paper</a>';
}
function menu() {
  choices();
  $("palette").showModal();
  $("search").focus();
}
$("menu").onclick = $("switch").onclick = menu;
$("close").onclick = () => $("palette").close();
$("search").oninput = choices;
$("choices").onclick = (e) => {
  if (e.target.closest("a")) $("palette").close();
};
document.addEventListener("keydown", (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    menu();
  }
});
function theme(light) {
  document.documentElement.classList.toggle("light", light);
  $("theme").textContent = light ? "Obsidian" : "Quartz";
  $("theme").ariaLabel = "Switch to " + $("theme").textContent + " theme";
  try {
    localStorage.setItem("sp-light", light ? "1" : "0");
  } catch {}
}
try {
  theme(localStorage.getItem("sp-light") === "1");
} catch {}
$("theme").onclick = () =>
  theme(!document.documentElement.classList.contains("light"));
let timer = null;
function stop() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "Play";
}
function hero() {
  const g = +$("hero-g").value,
    n = +$("hero-step").value,
    states = path({ ...ref, g }, n);
  $("hero-sphere").innerHTML = sphere(states);
  $("hero-pop").textContent =
    "n=" + n + " · P(Bull) " + (100 * pop(states.at(-1))).toFixed(2) + "%";
}
$("hero-step").oninput = $("hero-g").oninput = hero;
$("reset").onclick = () => {
  stop();
  $("hero-step").value = 0;
  hero();
};
$("play").onclick = () => {
  if (timer) {
    stop();
    return;
  }
  $("play").textContent = "Pause";
  timer = setInterval(() => {
    $("hero-step").value = (+$("hero-step").value + 1) % 17;
    hero();
  }, 550);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
let revision = 0;
let leaveWorkspace = () => {};
async function route() {
  leaveWorkspace();
  const rev = ++revision,
    id = location.hash.slice(1).split("?")[0],
    entry = catalog[id];
  stop();
  const home = !entry;
  $("overview").hidden = !home;
  document.querySelector(".directory").hidden = !home;
  $("workspace").hidden = home;
  if (home) {
    hero();
    return;
  }
  $("category").textContent = entry[0];
  $("labtitle").textContent = entry[1];
  $("description").textContent = entry[2];
  $("controls").replaceChildren();
  $("display").textContent = "Loading instrument…";
  try {
    const lab = await import("./labs.mjs");
    if (rev === revision) {
      leaveWorkspace = lab.closeLab;
      await lab.openLab(id, () => rev === revision);
    }
  } catch (e) {
    if (rev === revision)
      $("display").textContent = "Instrument could not load. " + e.message;
  }
}
window.addEventListener("hashchange", () => {
  route();
  scrollTo(0, 0);
});
route();
