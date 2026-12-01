import {
  PRESET_MOLECULES,
  extractDescriptorsFromRdkit,
  scoreDescriptors,
  scoreVector,
} from "./qepest.js";

const STORAGE_KEY = "qepest_history";
const THEME_KEY = "webqepest_theme";
const RDKIT_CDN_BASE = "https://unpkg.com/@rdkit/rdkit@2026.9.3/dist/";

let rdkitModule = null;
let rdkitPromise = null;
let currentSmilesResult = null;
let currentManualResult = null;
let currentBatchRows = [];

// ---------- Utilities ----------
function showToast(message, type = "info") {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.className = `toast show ${type}`;
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => {
    el.className = "toast";
  }, 3000);
}

function escapeHtml(text) {
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function downloadFile(filename, content, mimeType) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function formatResultForCopy(record) {
  const r = record.result || {};
  const label = record.smiles ? `${record.name} (${record.smiles})` : record.name;
  return (
    `Name\tQEH\tQEF\tQEI\n` +
    `${label}\t${Number(r.qe_herb ?? 0).toFixed(4)}\t${Number(r.qe_fung ?? 0).toFixed(4)}\t${Number(r.qe_insect ?? 0).toFixed(4)}`
  );
}

async function copyTextToClipboard(text) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.position = "fixed";
  ta.style.opacity = "0";
  document.body.appendChild(ta);
  ta.focus();
  ta.select();
  const ok = document.execCommand("copy");
  document.body.removeChild(ta);
  if (!ok) throw new Error("Clipboard copy failed");
}

function makeTimestamp() {
  return new Date().toISOString().slice(0, 19);
}

function makeRecordId() {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

// ---------- History (localStorage) ----------
function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
  } catch {
    return [];
  }
}

function saveRecord(record) {
  const history = loadHistory();
  const entry = {
    id: makeRecordId(),
    timestamp: makeTimestamp(),
    ...record,
  };
  history.unshift(entry);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(history.slice(0, 100)));
}

function deleteHistoryEntry(id, timestamp) {
  const history = loadHistory().filter((item) => {
    if (id && item.id) return item.id !== id;
    return item.timestamp !== timestamp;
  });
  localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
  renderHistory();
}

function clearHistory() {
  localStorage.removeItem(STORAGE_KEY);
  renderHistory();
  showToast("History cleared", "info");
}

// ---------- RDKit.js Loader ----------
async function ensureRdkit() {
  if (rdkitModule) return rdkitModule;
  if (!rdkitPromise) {
    const statusEl = document.getElementById("rdkit-status");
    rdkitPromise = (async () => {
      let attempts = 0;
      while (typeof window.initRDKitModule !== "function" && attempts < 40) {
        await new Promise((r) => setTimeout(r, 100));
        attempts++;
      }
      if (typeof window.initRDKitModule !== "function") {
        throw new Error("RDKit.js failed to load from CDN (check internet connection).");
      }
      const mod = await window.initRDKitModule({
        locateFile: (file) => `${RDKIT_CDN_BASE}${file}`,
      });
      rdkitModule = mod;
      statusEl.textContent = `RDKit.js ${mod.version ? mod.version() : "ready"}`;
      statusEl.className = "status-pill ready";
      return mod;
    })().catch((err) => {
      statusEl.textContent = "RDKit.js unavailable";
      statusEl.className = "status-pill error";
      rdkitPromise = null;
      throw err;
    });
  }
  return rdkitPromise;
}

async function scoreSmiles(smiles) {
  const RDKit = await ensureRdkit();
  const mol = RDKit.get_mol(smiles);
  if (!mol || (typeof mol.is_valid === "function" && !mol.is_valid())) {
    if (mol) mol.delete();
    throw new Error(`Invalid SMILES: ${smiles}`);
  }
  try {
    const desc = extractDescriptorsFromRdkit(mol.get_descriptors());
    const scores = scoreDescriptors(desc);
    const svg = typeof mol.get_svg === "function" ? mol.get_svg(210, 145) : "";
    return { descriptors: desc, scores, svg };
  } finally {
    mol.delete();
  }
}

// ---------- Shared Rendering ----------
function renderScoreCards(container, scores) {
  const items = [
    { cls: "herb", label: "Herbicide (QEH)", val: scores.qe_herb ?? 0 },
    { cls: "fung", label: "Fungicide (QEF)", val: scores.qe_fung ?? 0 },
    { cls: "insect", label: "Insecticide (QEI)", val: scores.qe_insect ?? 0 },
  ];
  container.innerHTML = items
    .map(
      (it) => `
      <div class="score-card ${it.cls}">
        <div class="score-label">${it.label}</div>
        <div class="score-val">${Number(it.val).toFixed(4)}</div>
      </div>`
    )
    .join("");
}

function renderDescriptorChips(container, d) {
  const rows = [
    ["MW", d.mol_weight.toFixed(3)],
    ["LogP", d.log_p.toFixed(3)],
    ["HBA", d.hbond_acceptors],
    ["HBD", d.hbond_donors],
    ["RB", d.rotatable_bonds],
    ["arR", d.aromatic_rings],
  ];
  container.innerHTML = rows
    .map(([k, v]) => `<div class="desc-chip"><span>${k}</span><strong>${v}</strong></div>`)
    .join("");
}

// ---------- Tabs & Theme ----------
function initTabs() {
  const buttons = document.querySelectorAll(".tab-btn");
  const panels = document.querySelectorAll(".tab-panel");
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      buttons.forEach((b) => {
        const active = b.dataset.tab === target;
        b.classList.toggle("active", active);
        b.setAttribute("aria-selected", String(active));
      });
      panels.forEach((p) => {
        p.classList.toggle("active", p.id === `panel-${target}`);
      });
      if (target === "history") renderHistory();
    });
  });
}

function initTheme() {
  const toggle = document.getElementById("theme-toggle");
  const apply = (theme) => {
    document.documentElement.setAttribute("data-theme", theme);
    toggle.textContent = theme === "dark" ? "Light mode" : "Dark mode";
    localStorage.setItem(THEME_KEY, theme);
  };
  const saved = localStorage.getItem(THEME_KEY) || "light";
  apply(saved);
  toggle.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    apply(next);
  });
}

// ---------- SMILES Tab ----------
function initSmilesTab() {
  const input = document.getElementById("smiles-input");
  const presetsWrap = document.getElementById("smiles-presets");
  const resultsCard = document.getElementById("smiles-results");
  const svgBox = document.getElementById("smiles-svg");
  const descBox = document.getElementById("smiles-descriptors");
  const scoresBox = document.getElementById("smiles-scores");

  presetsWrap.innerHTML = PRESET_MOLECULES.map(
    (p) => `<button class="btn btn-chip" type="button" data-smiles="${escapeHtml(p.value)}" data-name="${escapeHtml(p.text)}">${escapeHtml(p.text)}</button>`
  ).join("");

  let selectedPresetName = "";
  presetsWrap.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-smiles]");
    if (!btn) return;
    input.value = btn.dataset.smiles;
    selectedPresetName = btn.dataset.name;
  });
  input.addEventListener("input", () => {
    selectedPresetName = "";
  });

  const calculate = async () => {
    const smiles = input.value.trim();
    if (!smiles) {
      showToast("Please enter a SMILES string", "warning");
      return;
    }
    try {
      const { descriptors, scores, svg } = await scoreSmiles(smiles);
      currentSmilesResult = {
        type: "smiles",
        name: selectedPresetName || "SMILES calculation",
        smiles,
        descriptors,
        result: scores,
      };
      svgBox.innerHTML = svg || "<span style='color:var(--text-muted)'>No preview</span>";
      renderDescriptorChips(descBox, descriptors);
      renderScoreCards(scoresBox, scores);
      resultsCard.classList.remove("hidden");
    } catch (err) {
      showToast(err.message || String(err), "negative");
    }
  };

  document.getElementById("smiles-calc-btn").addEventListener("click", calculate);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") calculate();
  });

  document.getElementById("smiles-copy-btn").addEventListener("click", async () => {
    if (!currentSmilesResult) {
      showToast("No results to copy", "warning");
      return;
    }
    try {
      await copyTextToClipboard(formatResultForCopy(currentSmilesResult));
      showToast("Result copied to clipboard", "positive");
    } catch (err) {
      showToast(err.message || "Could not copy result", "negative");
    }
  });

  document.getElementById("smiles-save-btn").addEventListener("click", () => {
    if (!currentSmilesResult) {
      showToast("No results to save", "warning");
      return;
    }
    saveRecord(currentSmilesResult);
    showToast("Saved to browser history", "positive");
  });

  document.getElementById("smiles-clear-btn").addEventListener("click", () => {
    currentSmilesResult = null;
    resultsCard.classList.add("hidden");
  });
}

// ---------- Manual Tab ----------
function initManualTab() {
  const resultsCard = document.getElementById("manual-results");
  const scoresBox = document.getElementById("manual-scores");

  document.getElementById("manual-example-btn").addEventListener("click", () => {
    document.getElementById("manual-name").value = "mol1";
    document.getElementById("m-mw").value = "240.2127";
    document.getElementById("m-logp").value = "3.2392";
    document.getElementById("m-hba").value = "5";
    document.getElementById("m-hbd").value = "1";
    document.getElementById("m-rb").value = "4";
    document.getElementById("m-arr").value = "1";
  });

  document.getElementById("manual-calc-btn").addEventListener("click", () => {
    try {
      const descriptors = {
        mol_weight: Number(document.getElementById("m-mw").value || 0),
        log_p: Number(document.getElementById("m-logp").value || 0),
        hbond_acceptors: Number(document.getElementById("m-hba").value || 0),
        hbond_donors: Number(document.getElementById("m-hbd").value || 0),
        rotatable_bonds: Number(document.getElementById("m-rb").value || 0),
        aromatic_rings: Number(document.getElementById("m-arr").value || 0),
      };
      const scores = scoreDescriptors(descriptors);
      const name = document.getElementById("manual-name").value.trim() || "Manual calculation";
      currentManualResult = {
        type: "manual",
        name,
        descriptors,
        result: scores,
      };
      renderScoreCards(scoresBox, scores);
      resultsCard.classList.remove("hidden");
    } catch (err) {
      showToast(err.message || String(err), "negative");
    }
  });

  document.getElementById("manual-copy-btn").addEventListener("click", async () => {
    if (!currentManualResult) {
      showToast("No results to copy", "warning");
      return;
    }
    try {
      await copyTextToClipboard(formatResultForCopy(currentManualResult));
      showToast("Result copied to clipboard", "positive");
    } catch (err) {
      showToast(err.message || "Could not copy result", "negative");
    }
  });

  document.getElementById("manual-save-btn").addEventListener("click", () => {
    if (!currentManualResult) {
      showToast("No results to save", "warning");
      return;
    }
    saveRecord(currentManualResult);
    showToast("Saved to browser history", "positive");
  });

  document.getElementById("manual-clear-btn").addEventListener("click", () => {
    currentManualResult = null;
    resultsCard.classList.add("hidden");
  });
}

// ---------- Batch Tab ----------
function parseBatchInput(rawText) {
  const trimmed = rawText.trim();
  if (!trimmed) return [];

  if (trimmed.startsWith("[")) {
    const arr = JSON.parse(trimmed);
    if (!Array.isArray(arr)) throw new Error("JSON input must be an array.");
    return arr
      .filter((item) => item && item.smiles)
      .map((item, i) => ({
        mode: "smiles",
        name: item.name || `mol_${i}`,
        smiles: String(item.smiles).trim(),
      }));
  }

  const lines = trimmed.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  const items = [];
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line.startsWith("#")) continue;
    const parts = line.includes("\t")
      ? line.split("\t").map((s) => s.trim())
      : line.includes(",") && line.split(",").length === 7
        ? line.split(",").map((s) => s.trim())
        : [line];

    if (parts.length === 7) {
      if (Number.isNaN(Number(parts[1]))) continue; // skip header row
      items.push({
        mode: "descriptors",
        name: parts[0],
        vector: parts.slice(1).map(Number),
      });
    } else {
      items.push({
        mode: "smiles",
        name: `mol_${items.length}`,
        smiles: parts[0],
      });
    }
  }
  return items;
}

function initBatchTab() {
  const textarea = document.getElementById("batch-input");
  const fileInput = document.getElementById("batch-file");
  const resultsCard = document.getElementById("batch-results");
  const titleEl = document.getElementById("batch-title");
  const tbody = document.getElementById("batch-tbody");

  document.getElementById("batch-example-btn").addEventListener("click", () => {
    textarea.value = JSON.stringify(
      [
        { smiles: "CC(=O)Oc1ccccc1C(=O)O", name: "Aspirin" },
        { smiles: "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", name: "Caffeine" },
        { smiles: "C1=CC(=NC(=C1Cl)C(=O)O)Cl", name: "Clopyralid" },
      ],
      null,
      2
    );
  });

  fileInput.addEventListener("change", async () => {
    const file = fileInput.files?.[0];
    if (!file) return;
    textarea.value = await file.text();
    showToast(`Loaded ${file.name}`, "info");
    fileInput.value = "";
  });

  document.getElementById("batch-calc-btn").addEventListener("click", async () => {
    try {
      const items = parseBatchInput(textarea.value);
      if (!items.length) {
        showToast("Please enter JSON, SMILES, or TSV/CSV data", "warning");
        return;
      }

      const rows = [];
      let errors = 0;

      for (const item of items) {
        try {
          let scores;
          let inputLabel;
          if (item.mode === "smiles") {
            const res = await scoreSmiles(item.smiles);
            scores = res.scores;
            inputLabel = item.smiles;
          } else {
            scores = scoreVector(item.vector);
            inputLabel = `MW=${item.vector[0]}, LogP=${item.vector[1]}`;
          }

          const displayName =
            item.name ||
            (inputLabel.length > 30 ? `${inputLabel.slice(0, 30)}...` : inputLabel);

          rows.push({
            name: displayName,
            input: inputLabel,
            qe_herb: scores.qe_herb,
            qe_fung: scores.qe_fung,
            qe_insect: scores.qe_insect,
          });

          saveRecord({
            type: "batch",
            name: displayName,
            smiles: item.mode === "smiles" ? item.smiles : "",
            result: scores,
          });
        } catch (err) {
          errors++;
          rows.push({
            name: item.name,
            input: item.smiles || "descriptors",
            error: err.message || String(err),
          });
        }
      }

      currentBatchRows = rows;
      titleEl.textContent = `Batch Results (${rows.length} items${errors ? `, ${errors} errors` : ""})`;
      tbody.innerHTML = rows
        .map((r) =>
          r.error
            ? `<tr>
                <td>${escapeHtml(r.name)}</td>
                <td class="mono">${escapeHtml(r.input)}</td>
                <td colspan="3" style="color:var(--danger)">${escapeHtml(r.error)}</td>
              </tr>`
            : `<tr>
                <td>${escapeHtml(r.name)}</td>
                <td class="mono">${escapeHtml(r.input)}</td>
                <td class="num">${r.qe_herb.toFixed(4)}</td>
                <td class="num">${r.qe_fung.toFixed(4)}</td>
                <td class="num">${r.qe_insect.toFixed(4)}</td>
              </tr>`
        )
        .join("");
      resultsCard.classList.remove("hidden");
      showToast(
        errors ? `Completed with ${errors} error(s)` : `Scored ${rows.length} molecule(s)`,
        errors ? "warning" : "positive"
      );
    } catch (err) {
      showToast(err.message || String(err), "negative");
    }
  });

  document.getElementById("batch-export-csv").addEventListener("click", () => {
    if (!currentBatchRows.length) return;
    const header = "Name,Input,QEH,QEF,QEI";
    const lines = currentBatchRows
      .filter((r) => !r.error)
      .map(
        (r) =>
          `"${String(r.name).replace(/"/g, '""')}","${String(r.input).replace(/"/g, '""')}",${r.qe_herb},${r.qe_fung},${r.qe_insect}`
      );
    downloadFile("qepest_batch_results.csv", [header, ...lines].join("\n") + "\n", "text/csv");
  });

  document.getElementById("batch-export-json").addEventListener("click", () => {
    if (!currentBatchRows.length) return;
    downloadFile(
      "qepest_batch_results.json",
      JSON.stringify(currentBatchRows, null, 2),
      "application/json"
    );
  });
}

// ---------- History Tab ----------
function renderHistory() {
  const list = document.getElementById("history-list");
  const items = loadHistory();
  if (!items.length) {
    list.innerHTML = `<div class="card"><span style="color:var(--text-muted)">History is empty.</span></div>`;
    return;
  }

  list.innerHTML = items
    .map((item) => {
      const r = item.result || {};
      const label = item.name || (item.type ? `${item.type} calculation` : "Calculation");
      return `
        <div class="card">
          <div class="history-item-head">
            <div>
              <strong>${escapeHtml(label)}</strong>
              ${item.smiles ? `<div class="history-meta mono">${escapeHtml(item.smiles)}</div>` : ""}
              ${item.timestamp ? `<div class="history-meta">${escapeHtml(item.timestamp)}</div>` : ""}
            </div>
            <button class="btn btn-danger-ghost" type="button"
              data-del-id="${escapeHtml(item.id || "")}"
              data-del-ts="${escapeHtml(item.timestamp || "")}">Delete</button>
          </div>
          <div class="scores-grid" style="margin:0;">
            <div class="score-card herb"><div class="score-label">Herbicide</div><div class="score-val">${Number(r.qe_herb || 0).toFixed(4)}</div></div>
            <div class="score-card fung"><div class="score-label">Fungicide</div><div class="score-val">${Number(r.qe_fung || 0).toFixed(4)}</div></div>
            <div class="score-card insect"><div class="score-label">Insecticide</div><div class="score-val">${Number(r.qe_insect || 0).toFixed(4)}</div></div>
          </div>
        </div>`;
    })
    .join("");
}

function initHistoryTab() {
  document.getElementById("history-refresh").addEventListener("click", renderHistory);
  document.getElementById("history-clear").addEventListener("click", clearHistory);
  document.getElementById("history-export").addEventListener("click", () => {
    downloadFile(
      "qepest_history.json",
      JSON.stringify(loadHistory(), null, 2),
      "application/json"
    );
  });
  document.getElementById("history-list").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-del-ts]");
    if (!btn) return;
    deleteHistoryEntry(btn.dataset.delId, btn.dataset.delTs);
  });
  renderHistory();
}

// ---------- Boot ----------
window.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initTabs();
  initSmilesTab();
  initManualTab();
  initBatchTab();
  initHistoryTab();
  ensureRdkit().catch(() => {});
});
