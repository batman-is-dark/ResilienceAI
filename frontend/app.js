// --- 1. State Management & Selectors ---
const selectors = {
  initialCash: document.getElementById("initialCash"),
  revMean: document.getElementById("revMean"),
  revStd: document.getElementById("revStd"),
  expMean: document.getElementById("expMean"),
  expStd: document.getElementById("expStd"),
  simulateBtn: document.getElementById("simulateBtn"),

  scoreValue: document.getElementById("scoreValue"),
  scoreStatus: document.getElementById("scoreStatus"),
  survivalValue: document.getElementById("survivalValue"),
  survivalBar: document.getElementById("survivalBar"),
  primaryRisk: document.getElementById("primaryRisk"),
  insightsList: document.getElementById("insightsList"),
};

let chartInstance = null;

// --- 2. UI Helper Functions ---
const updateValueDisplays = () => {
  document.getElementById("initialCashVal").innerText = `$${Number(
    selectors.initialCash.value
  ).toLocaleString()}`;
  document.getElementById("revMeanVal").innerText = `$${Number(
    selectors.revMean.value
  ).toLocaleString()}`;
  document.getElementById("revStdVal").innerText = `$${Number(
    selectors.revStd.value
  ).toLocaleString()}`;
  document.getElementById("expMeanVal").innerText = `$${Number(
    selectors.expMean.value
  ).toLocaleString()}`;
  document.getElementById("expStdVal").innerText = `$${Number(
    selectors.expStd.value
  ).toLocaleString()}`;
};

const createChart = (data) => {
  const ctx = document.getElementById("resilienceChart").getContext("2d");

  if (chartInstance) {
    chartInstance.destroy();
  }

  const timeLabels = data.time.map((t) => (t === 0 ? "Start" : `Month ${t}`));

  chartInstance = new Chart(ctx, {
    type: "line",
    data: {
      labels: timeLabels,
      datasets: [
        {
          label: "P90 (Upside)",
          data: data.p90,
          borderColor: "#10b981",
          backgroundColor: "rgba(16, 185, 129, 0.05)",
          borderWidth: 1,
          fill: false,
          pointRadius: 0,
          borderDash: [5, 5],
        },
        {
          label: "Median Path",
          data: data.median,
          borderColor: "#4f46e5",
          backgroundColor: "rgba(79, 70, 229, 0.2)",
          borderWidth: 3,
          fill: true,
          pointRadius: 4,
          pointHoverRadius: 6,
          tension: 0.3,
        },
        {
          label: "P10 (Downside)",
          data: data.p10,
          borderColor: "#ef4444",
          backgroundColor: "rgba(239, 68, 68, 0.05)",
          borderWidth: 1,
          fill: false,
          pointRadius: 0,
          borderDash: [5, 5],
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          grid: { color: "rgba(255, 255, 255, 0.05)" },
          ticks: {
            color: "#94a3b8",
            callback: (value) => "$" + value.toLocaleString(),
          },
        },
        x: {
          grid: { display: false },
          ticks: { color: "#94a3b8" },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "#1e293b",
          titleColor: "#f8fafc",
          bodyColor: "#cbd5e1",
          borderColor: "#4f46e5",
          borderWidth: 1,
        },
      },
    },
  });
};

// --- 3. Main Logic (API Communication) ---
const simulate = async () => {
  selectors.simulateBtn.innerText = "Simulating...";
  selectors.simulateBtn.disabled = true;

  const payload = {
    initial_cash: parseFloat(selectors.initialCash.value),
    rev_mean: parseFloat(selectors.revMean.value),
    rev_std: parseFloat(selectors.revStd.value),
    exp_mean: parseFloat(selectors.expMean.value),
    exp_std: parseFloat(selectors.expStd.value),
  };

  try {
    const response = await fetch("https://resilienceai.onrender.com/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) throw new Error("Simulation failed");

    const data = await response.json();
    renderResults(data);
  } catch (err) {
    console.error(err);
    alert(
      "Connectivity error. Please try again later."
    );
  } finally {
    selectors.simulateBtn.innerText = "Compute Projections";
    selectors.simulateBtn.disabled = false;
  }
};

const renderResults = (data) => {
  // 1. Update Metrics
  selectors.scoreValue.innerText = data.scoring.resilience_score;
  selectors.scoreStatus.innerText = data.scoring.status;

  const survivalPercent = (data.simulation.survival_probability * 100).toFixed(
    0
  );
  selectors.survivalValue.innerText = `${survivalPercent}%`;
  selectors.survivalBar.style.width = `${survivalPercent}%`;

  selectors.primaryRisk.innerText =
    data.stress_tests.fragility_summary.split(": ")[1];

  // 2. Update Chart
  createChart(data.simulation.trajectories);

  // 3. Populate Insights
  selectors.insightsList.innerHTML = "";
  data.insights.recommendations.forEach((rec) => {
    const div = document.createElement("div");
    div.className = "insight-card-elite animated";
    div.innerHTML = `
            <h4>${rec.action}</h4>
            <p>${rec.rationale}</p>
        <div style="margin-top:0.75rem; font-weight:700; color:var(--text-gray);">Impact: <span class="insight-impact">${rec.impact}</span></div>
        `;
    selectors.insightsList.appendChild(div);
  });
};

// --- 4. Initialization ---
[
  selectors.initialCash,
  selectors.revMean,
  selectors.revStd,
  selectors.expMean,
  selectors.expStd,
].forEach((el) => {
  el.addEventListener("input", updateValueDisplays);
});

selectors.simulateBtn.addEventListener("click", simulate);

// Initial Load
updateValueDisplays();
simulate();
