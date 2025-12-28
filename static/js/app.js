// app.js – front-end wiring for Apriori UI

document.addEventListener("DOMContentLoaded", () => {
  const uploadForm = document.getElementById("upload-form");
  const runForm = document.getElementById("run-form");

  const uploadStatus = document.getElementById("upload-status");
  const runStatus = document.getElementById("run-status");

  const minSupportInput = document.getElementById("min-support");
  const minConfidenceInput = document.getElementById("min-confidence");

  const emptyState = document.getElementById("empty-state");
  const itemsetsSection = document.getElementById("itemsets-section");
  const rulesSection = document.getElementById("rules-section");
  const metricsSection = document.getElementById("metrics-section");

  const itemsetsContainer = document.getElementById("itemsets-container");
  const rulesBody = document.getElementById("rules-body");
  const metricsContainer = document.getElementById("metrics-container");

  const summaryProducts = document.getElementById("summary-products");
  const summaryTransactions = document.getElementById("summary-transactions");
  const summaryMinSupport = document.getElementById("summary-min-support");
  const summaryMinConfidence = document.getElementById("summary-min-confidence");
  const summaryRuntime = document.getElementById("summary-runtime");

  // ---------- helpers ----------

  function setStatus(el, text, isError = false) {
    if (!el) return;
    el.textContent = text || "";
    el.classList.toggle("status--error", !!isError);
  }

  function showResultsSections(show) {
    emptyState.classList.toggle("is-hidden", show);
    itemsetsSection.classList.toggle("is-hidden", !show);
    rulesSection.classList.toggle("is-hidden", !show);
    metricsSection.classList.toggle("is-hidden", !show);
  }

  function percent(p) {
    if (p == null || Number.isNaN(p)) return "–";
    return (p * 100).toFixed(2) + "%";
  }

  // ---------- upload handler ----------

  uploadForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    setStatus(uploadStatus, "Uploading...");
    const formData = new FormData(uploadForm);

    try {
      const res = await fetch("/api/upload", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }

      const data = await res.json();
      const saved = data.saved || {};
      const parts = [];

      if (saved.products) parts.push(`products: ${saved.products}`);
      if (saved.transactions) parts.push(`transactions: ${saved.transactions}`);

      if (parts.length === 0) {
        setStatus(uploadStatus, "No files selected.", true);
      } else {
        setStatus(uploadStatus, "Saved " + parts.join(", "));
      }
    } catch (err) {
      console.error(err);
      setStatus(uploadStatus, "Upload failed. Check console.", true);
    }
  });

  // ---------- run handler ----------

  runForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const minSupport = parseFloat(minSupportInput.value || "0.05");
    const minConfidence = parseFloat(minConfidenceInput.value || "0.5");

    setStatus(runStatus, "Running Apriori...");
    showResultsSections(false); // hide old results while waiting

    try {
      const res = await fetch("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          min_support: minSupport,
          min_confidence: minConfidence,
        }),
      });

      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }

      const data = await res.json();
      renderAll(data, { minSupport, minConfidence });
      setStatus(runStatus, "Done.");
    } catch (err) {
      console.error(err);
      setStatus(runStatus, "Run failed. See console.", true);
    }
  });

  // ---------- render functions ----------

  function renderAll(data, params) {
    showResultsSections(true);

    renderSummary(data, params);
    renderItemsets(data);
    renderRules(data);
    renderMetrics(data);
  }

  function renderSummary(data, params) {
    const metrics = data.metrics || {};

    summaryProducts.textContent = data.products_count ?? "–";
    summaryTransactions.textContent = data.transactions_count ?? "–";
    summaryMinSupport.textContent =
      params && params.minSupport != null ? params.minSupport : "–";
    summaryMinConfidence.textContent =
      params && params.minConfidence != null ? params.minConfidence : "–";
    summaryRuntime.textContent =
      metrics.elapsed_ms != null ? metrics.elapsed_ms.toFixed(1) : "–";
  }

  function renderItemsets(data) {
    itemsetsContainer.innerHTML = "";

    const fi = data.frequent_itemsets || {};
    const txCount = data.transactions_count || 0;
    const levels = Object.keys(fi).sort((a, b) => parseInt(a) - parseInt(b));

    if (levels.length === 0) {
      itemsetsContainer.innerHTML =
        '<p class="help-text">No frequent itemsets found for these thresholds.</p>';
      return;
    }

    levels.forEach((levelKey) => {
      const level = fi[levelKey] || [];
      const section = document.createElement("div");
      section.className = "card card--level";

      const header = document.createElement("div");
      header.className = "card__header";
      header.innerHTML = `<h4>${levelKey}-itemsets</h4>
        <span class="badge">${level.length} itemset(s)</span>`;
      section.appendChild(header);

      const tableWrapper = document.createElement("div");
      tableWrapper.className = "table-wrapper";

      const table = document.createElement("table");
      table.className = "data-table";

      const thead = document.createElement("thead");
      thead.innerHTML = `
        <tr>
          <th>#</th>
          <th>Items</th>
          <th>Count</th>
          <th>Support</th>
        </tr>`;
      table.appendChild(thead);

      const tbody = document.createElement("tbody");

      level.forEach((entry, idx) => {
        const tr = document.createElement("tr");

        // Backend gives {"items": [...], "count": cnt}
        const items = entry.items || entry.itemset || [];
        const count = entry.count ?? 0;
        const supp = txCount > 0 ? count / txCount : null;

        tr.innerHTML = `
          <td>${idx + 1}</td>
          <td>${Array.isArray(items) ? items.join(", ") : String(items)}</td>
          <td>${count}</td>
          <td>${percent(supp)}</td>
        `;
        tbody.appendChild(tr);
      });

      table.appendChild(tbody);
      tableWrapper.appendChild(table);
      section.appendChild(tableWrapper);

      itemsetsContainer.appendChild(section);
    });
  }

  function renderRules(data) {
    rulesBody.innerHTML = "";

    const rules = data.rules || [];
    if (!rules.length) {
      rulesBody.innerHTML =
        '<tr><td colspan="4" class="empty-cell">No rules found.</td></tr>';
      return;
    }

    rules.forEach((rule, idx) => {
      const tr = document.createElement("tr");

      const ante = rule.antecedent || [];
      const cons = rule.consequent || [];
      const supp = rule.support;
      const conf = rule.confidence;

      tr.innerHTML = `
        <td>${idx + 1}</td>
        <td>${ante.join(", ")} &nbsp;⇒&nbsp; ${cons.join(", ")}</td>
        <td>${percent(supp)}</td>
        <td>${percent(conf)}</td>
      `;

      rulesBody.appendChild(tr);
    });
  }

  function renderMetrics(data) {
    metricsContainer.innerHTML = "";
    const metrics = data.metrics || {};

    const keys = Object.keys(metrics);
    if (!keys.length) {
      metricsContainer.innerHTML =
        '<p class="help-text">No extra metrics returned.</p>';
      return;
    }

    keys.forEach((key) => {
      const value = metrics[key];
      const row = document.createElement("div");
      row.className = "metrics-list__item";

      const label = document.createElement("div");
      label.className = "metrics-list__label";
      label.textContent = key;

      const val = document.createElement("div");
      val.className = "metrics-list__value";

      if (value != null && typeof value === "object") {
        // Pretty-print nested structures
        val.innerHTML = `<pre>${JSON.stringify(value, null, 2)}</pre>`;
      } else {
        val.textContent = String(value);
      }

      row.appendChild(label);
      row.appendChild(val);
      metricsContainer.appendChild(row);
    });
  }
});
