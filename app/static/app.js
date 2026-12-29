const drugInput = document.getElementById("drug-input");
const suggestionsEl = document.getElementById("suggestions");
const addBtn = document.getElementById("add-btn");
const clearBtn = document.getElementById("clear-btn");
const checkBtn = document.getElementById("check-btn");
const selectedList = document.getElementById("selected-list");
const selectedCount = document.getElementById("selected-count");
const statusMsg = document.getElementById("status-msg");
const resultsSection = document.getElementById("results-section");
const pairsSummary = document.getElementById("pairs-summary");
const overallBadge = document.getElementById("overall-badge");
const unknownWarning = document.getElementById("unknown-warning");
const findingsList = document.getElementById("findings-list");

let catalog = [];
let selectedDrugs = [];

function normalize(value) {
  return value.trim().toLowerCase();
}

async function loadCatalog() {
  try {
    const res = await fetch("/api/drugs");
    if (!res.ok) throw new Error("Failed to load drug catalog");
    catalog = await res.json();
  } catch (err) {
    statusMsg.textContent = "Could not load drug catalog from API.";
    console.error(err);
  }
}

function renderSelected() {
  selectedCount.textContent = String(selectedDrugs.length);
  checkBtn.disabled = selectedDrugs.length < 2;

  if (selectedDrugs.length === 0) {
    selectedList.innerHTML = '<span class="empty-hint">No medications selected yet.</span>';
    return;
  }

  selectedList.innerHTML = "";
  selectedDrugs.forEach((drug) => {
    const chip = document.createElement("span");
    chip.className = "drug-chip";

    const label = document.createElement("span");
    label.textContent = drug;

    const removeBtn = document.createElement("button");
    removeBtn.type = "button";
    removeBtn.setAttribute("aria-label", `Remove ${drug}`);
    removeBtn.textContent = "×";
    removeBtn.addEventListener("click", () => {
      selectedDrugs = selectedDrugs.filter((d) => normalize(d) !== normalize(drug));
      renderSelected();
    });

    chip.appendChild(label);
    chip.appendChild(removeBtn);
    selectedList.appendChild(chip);
  });
}

function addDrug(name) {
  const cleaned = name.trim();
  if (!cleaned) return;
  if (selectedDrugs.some((d) => normalize(d) === normalize(cleaned))) {
    statusMsg.textContent = `"${cleaned}" is already selected.`;
    return;
  }
  statusMsg.textContent = "";
  selectedDrugs.push(cleaned);
  drugInput.value = "";
  suggestionsEl.classList.add("hidden");
  renderSelected();
}

function showSuggestions(query) {
  const q = normalize(query);
  if (!q) {
    suggestionsEl.classList.add("hidden");
    return;
  }

  const matches = catalog.filter(
    (drug) =>
      normalize(drug.name).includes(q) ||
      normalize(drug.id).includes(q) ||
      normalize(drug.drug_class).includes(q)
  );

  if (matches.length === 0) {
    suggestionsEl.classList.add("hidden");
    return;
  }

  suggestionsEl.innerHTML = "";
  matches.slice(0, 8).forEach((drug) => {
    const li = document.createElement("li");
    const nameSpan = document.createElement("span");
    nameSpan.textContent = drug.name;

    const classSpan = document.createElement("span");
    classSpan.className = "sug-class";
    classSpan.textContent = drug.drug_class;

    li.appendChild(nameSpan);
    li.appendChild(classSpan);
    li.addEventListener("mousedown", (e) => {
      e.preventDefault();
      addDrug(drug.name);
    });
    suggestionsEl.appendChild(li);
  });

  suggestionsEl.classList.remove("hidden");
}

function renderResults(data) {
  resultsSection.classList.remove("hidden");
  pairsSummary.textContent = `Checked ${data.total_pairs_checked} pair(s) across ${data.checked_drugs.length} recognized medication(s).`;

  const riskLabel =
    data.overall_risk === "none" ? "No Known Interactions" : `${data.overall_risk} Risk`;
  overallBadge.textContent = riskLabel;
  overallBadge.className = `risk-pill risk-${data.overall_risk}`;

  document.getElementById("count-major").textContent = String(data.summary.major || 0);
  document.getElementById("count-moderate").textContent = String(data.summary.moderate || 0);
  document.getElementById("count-minor").textContent = String(data.summary.minor || 0);

  if (data.unknown_drugs && data.unknown_drugs.length > 0) {
    unknownWarning.textContent =
      `Not found in the GP1 sample catalog: ${data.unknown_drugs.join(", ")}.`;
    unknownWarning.classList.remove("hidden");
  } else {
    unknownWarning.classList.add("hidden");
  }

  findingsList.innerHTML = "";
  if (!data.interactions || data.interactions.length === 0) {
    const ok = document.createElement("div");
    ok.className = "no-findings";
    ok.textContent =
      "No interactions found between the selected medications in the GP1 sample dataset.";
    findingsList.appendChild(ok);
    return;
  }

  data.interactions.forEach((item) => {
    const card = document.createElement("article");
    card.className = `finding finding-${item.severity}`;

    const top = document.createElement("div");
    top.className = "finding-top";

    const pair = document.createElement("span");
    pair.className = "finding-pair";
    pair.textContent = `${item.drug_a} + ${item.drug_b}`;

    const badge = document.createElement("span");
    badge.className = `risk-pill risk-${item.severity}`;
    badge.textContent = item.severity;

    top.appendChild(pair);
    top.appendChild(badge);

    const title = document.createElement("p");
    title.className = "finding-title";
    title.textContent = item.title;

    const mech = document.createElement("p");
    mech.innerHTML = "<strong>Mechanism:</strong> ";
    mech.appendChild(document.createTextNode(item.mechanism));

    const rec = document.createElement("p");
    rec.innerHTML = "<strong>Recommendation:</strong> ";
    rec.appendChild(document.createTextNode(item.recommendation));

    card.appendChild(top);
    card.appendChild(title);
    card.appendChild(mech);
    card.appendChild(rec);
    findingsList.appendChild(card);
  });
}

async function runCheck() {
  if (selectedDrugs.length < 2) return;
  statusMsg.textContent = "";
  checkBtn.disabled = true;
  checkBtn.textContent = "Checking...";

  try {
    const res = await fetch("/api/interactions/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ drugs: selectedDrugs }),
    });
    const data = await res.json();
    if (!res.ok) {
      statusMsg.textContent = data.detail || "Unable to check interactions.";
      return;
    }
    renderResults(data);
  } catch (err) {
    statusMsg.textContent = "Network error while contacting Pharmexa API.";
    console.error(err);
  } finally {
    checkBtn.disabled = selectedDrugs.length < 2;
    checkBtn.textContent = "Check Interactions";
  }
}

drugInput.addEventListener("input", () => showSuggestions(drugInput.value));
drugInput.addEventListener("blur", () => {
  setTimeout(() => suggestionsEl.classList.add("hidden"), 120);
});
drugInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    addDrug(drugInput.value);
  }
});

addBtn.addEventListener("click", () => addDrug(drugInput.value));
clearBtn.addEventListener("click", () => {
  selectedDrugs = [];
  resultsSection.classList.add("hidden");
  statusMsg.textContent = "";
  renderSelected();
});
checkBtn.addEventListener("click", runCheck);

document.querySelectorAll(".chip-preset").forEach((btn) => {
  btn.addEventListener("click", () => {
    const items = (btn.dataset.drugs || "").split(",").map((s) => s.trim()).filter(Boolean);
    selectedDrugs = items;
    renderSelected();
    runCheck();
  });
});

loadCatalog();
renderSelected();
