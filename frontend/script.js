const API_BASE = "http://127.0.0.1:8000";
const riskLevels = ["Muito baixo", "Baixo", "Alto", "Muito alto"];
const screens = {
  welcome: document.querySelector("#welcome-screen"),
  quiz: document.querySelector("#quiz-screen"),
  loading: document.querySelector("#loading-screen"),
  error: document.querySelector("#error-screen"),
  results: document.querySelector("#results-screen"),
};

let scenarios = [];
let answers = [];
let currentIndex = 0;

function showScreen(name) {
  Object.entries(screens).forEach(([key, screen]) => {
    screen.hidden = key !== name;
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

async function loadScenarios() {
  const response = await fetch(`${API_BASE}/scenarios`);
  if (!response.ok) throw new Error("Não foi possível carregar os cenários da API.");
  const data = await response.json();
  scenarios = data.scenarios;
  if (!Array.isArray(scenarios) || scenarios.length !== 5) {
    throw new Error("A API não retornou os cinco cenários esperados.");
  }
}

function renderScenario() {
  const scenario = scenarios[currentIndex];
  const number = String(currentIndex + 1).padStart(2, "0");
  document.querySelector("#scenario-index-label").textContent = number;
  document.querySelector("#scenario-number").textContent = number;
  document.querySelector("#progress-label").innerHTML = `${number} <span>/</span> 05`;
  document.querySelector("#progress-bar").style.width = `${((currentIndex + 1) / scenarios.length) * 100}%`;
  document.querySelector("#scenario-title").textContent = `CENÁRIO ${number}`;
  document.querySelector("#scenario-heading").textContent = scenario.title;
  document.querySelector("#scenario-description").textContent = scenario.description;
  document.querySelector("#next-button").innerHTML =
    currentIndex === scenarios.length - 1
      ? 'Enviar respostas <span aria-hidden="true">→</span>'
      : 'Próximo cenário <span aria-hidden="true">→</span>';

  const previous = answers.find((answer) => answer.scenario_id === scenario.id);
  document.querySelector("#risk-options").innerHTML = riskLevels.map((level, index) => {
    const id = `risk-${index}`;
    return `<div class="risk-option">
      <input type="radio" id="${id}" name="risk_level" value="${level}" ${previous?.risk_level === level ? "checked" : ""} required>
      <label for="${id}">${level}</label>
    </div>`;
  }).join("");
  document.querySelector("#justification").value = previous?.justification || "";
  document.querySelector("#form-error").textContent = "";
}

function displayError(message) {
  document.querySelector("#error-message").textContent = message;
  showScreen("error");
}

function renderResults(result) {
  const analysisById = new Map(result.scenario_analyses.map((item) => [item.scenario_id, item]));
  document.querySelector("#overall-analysis").textContent = result.overall_analysis;
  document.querySelector("#scenario-results").innerHTML = scenarios.map((scenario) => {
    const analysis = analysisById.get(scenario.id);
    const answer = answers.find((item) => item.scenario_id === scenario.id);
    const list = (items) => items.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
    return `<article class="result-card">
      <h3>${escapeHtml(scenario.title)}</h3>
      <div class="result-meta">Seu nível de risco: ${escapeHtml(answer.risk_level)}</div>
      <p><strong>Sua justificativa:</strong> ${escapeHtml(answer.justification)}</p>
      <p><strong>Riscos identificados:</strong> ${list(analysis.identified_risks)}</p>
      <p><strong>Possíveis consequências ignoradas:</strong> ${list(analysis.overlooked_consequences)}</p>
      <p><strong>Medidas preventivas:</strong> ${list(analysis.preventive_measures)}</p>
      <p><strong>Explicação educativa:</strong> ${escapeHtml(analysis.explanation)}</p>
    </article>`;
  }).join("");
  showScreen("results");
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]);
}

async function submitAnswers() {
  showScreen("loading");
  try {
    const response = await fetch(`${API_BASE}/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answers }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "O servidor não conseguiu analisar as respostas.");
    renderResults(data);
  } catch (error) {
    displayError(error.message || "Não foi possível conectar à API. Verifique se o backend está em execução.");
  }
}

document.querySelector("#start-button").addEventListener("click", async () => {
  try {
    await loadScenarios();
    answers = [];
    currentIndex = 0;
    renderScenario();
    showScreen("quiz");
  } catch (error) {
    displayError(error.message || "Não foi possível conectar à API. Verifique se o backend está em execução.");
  }
});

document.querySelector("#answer-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const selected = document.querySelector('input[name="risk_level"]:checked');
  const justification = document.querySelector("#justification").value.trim();
  if (!selected || !justification) {
    document.querySelector("#form-error").textContent = "Selecione um nível de risco e escreva sua justificativa.";
    return;
  }
  const answer = {
    scenario_id: scenarios[currentIndex].id,
    risk_level: selected.value,
    justification,
  };
  const existingIndex = answers.findIndex((item) => item.scenario_id === answer.scenario_id);
  if (existingIndex >= 0) answers[existingIndex] = answer;
  else answers.push(answer);

  if (currentIndex < scenarios.length - 1) {
    currentIndex += 1;
    renderScenario();
    window.scrollTo({ top: 0, behavior: "smooth" });
  } else {
    await submitAnswers();
  }
});

document.querySelector("#retry-button").addEventListener("click", submitAnswers);
document.querySelector("#back-button").addEventListener("click", () => {
  currentIndex = scenarios.length - 1;
  renderScenario();
  showScreen("quiz");
});
document.querySelector("#restart-button").addEventListener("click", () => {
  answers = [];
  currentIndex = 0;
  showScreen("welcome");
});
