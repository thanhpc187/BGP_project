window.UIControls = (() => {
  const setupControlListeners = ({ onInitialize, onRunStep, onRunAll, onReset }) => {
    const generalsRange = document.getElementById("generalsRange");
    const traitorsRange = document.getElementById("traitorsRange");
    const speedRange = document.getElementById("speedRange");
    const speedValue = document.getElementById("speedValue");
    const generalsValue = document.getElementById("generalsValue");
    const traitorsValue = document.getElementById("traitorsValue");

    const commanderInput = document.getElementById("commanderId");

    const updateTooltipValues = () => {
      generalsValue.textContent = generalsRange.value;
      traitorsValue.textContent = traitorsRange.value;
      commanderInput.max = Math.max(parseInt(generalsRange.value, 10) - 1, 0);
      commanderInput.value = Math.min(parseInt(commanderInput.value, 10), commanderInput.max);
    };

    generalsRange.addEventListener("input", updateTooltipValues);
    traitorsRange.addEventListener("input", updateTooltipValues);
    speedRange.addEventListener("input", () => (speedValue.textContent = (speedRange.value / 1000).toFixed(1)));

    document.getElementById("initializeBtn").addEventListener("click", onInitialize);
    document.getElementById("runStepBtn").addEventListener("click", onRunStep);
    document.getElementById("runAllBtn").addEventListener("click", onRunAll);
    document.getElementById("resetBtn").addEventListener("click", onReset);

    const logSearch = document.getElementById("logSearch");
    logSearch.addEventListener(
      "input",
      window.Utils.debounce((event) => filterLogs(event.target.value), 200)
    );

    activateTooltips();
    updateTooltipValues();
  };

  const activateTooltips = () => {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.forEach((tooltipTriggerEl) => new bootstrap.Tooltip(tooltipTriggerEl));
  };

  const displayEventLog = (events = []) => {
    const eventContainer = document.getElementById("eventLog");
    eventContainer.innerHTML = events
      .map(
        (event) => `
        <div class="event-entry ${event.level}">
          <div class="fw-semibold">${event.message}</div>
          <small class="text-muted">${window.Utils.formatTimestamp(event.timestamp)}</small>
        </div>`
      )
      .join("") || '<p class="text-muted mb-0">No events yet.</p>';
  };

  const displayStatistics = ({ messages_sent = 0, current_step = 0, max_steps = 0, consensus = false } = {}) => {
    document.getElementById("totalMessages").textContent = messages_sent;
    document.getElementById("stepCounter").textContent = `${current_step} / ${max_steps}`;
    document.getElementById("consensusStatus").textContent = consensus ? "Achieved" : "Pending";
    const progress = window.Utils.progressPercentage(current_step, max_steps);
    document.getElementById("simulationProgress").style.width = `${progress}%`;
  };

  const displayResults = ({ generals = [], decisions = {}, consensus = false } = {}) => {
    const tbody = document.querySelector("#resultsTable tbody");
    tbody.innerHTML = generals
      .map((general) => {
        const received = general.messages.map((message) => message.value).join(", ");
        const decision = decisions[general.id] || "—";
        let status = general.is_traitor ? "Traitor" : "Loyal";
        if (general.is_commander) {
          status += " Commander";
        }
        return `
          <tr>
            <td>G${general.id}</td>
            <td>${received || "∅"}</td>
            <td>${decision}</td>
            <td>${status}</td>
          </tr>`;
      })
      .join("");
    const badge = document.getElementById("consensusBadge");
    badge.textContent = consensus ? "✅ Consensus" : "❌ Pending";
    badge.className = consensus ? "badge text-bg-success" : "badge text-bg-warning";
  };

  const showNotification = (message, type = "primary") => {
    const toastEl = document.getElementById("notificationToast");
    toastEl.className = `toast align-items-center text-bg-${type}`;
    document.getElementById("toastBody").textContent = message;
    const toast = bootstrap.Toast.getOrCreateInstance(toastEl);
    toast.show();
  };

  const filterLogs = (query) => {
    const container = document.getElementById("eventLog");
    const entries = container.querySelectorAll(".event-entry");
    entries.forEach((entry) => {
      entry.style.display = entry.textContent.toLowerCase().includes(query.toLowerCase()) ? "block" : "none";
    });
  };

  return {
    setupControlListeners,
    displayEventLog,
    displayStatistics,
    displayResults,
    showNotification,
  };
})();
