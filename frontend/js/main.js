class ByzantineGeneralsUI {
  constructor() {
    this.api = new APIClient();
    this.visualizer = new Visualizer(document.getElementById("vizCanvas"));
    this.simulationId = null;
    this.isRunning = false;
    this.speed = 1000;
    this.currentStep = 0;
    this.messagesLog = [];
    this.latestEvents = [];
    this.historyContainer = document.getElementById("historyList");
    this.loadingOverlay = document.getElementById("loadingOverlay");
    this.selectedAlgorithm = "OM";

    UIControls.setupControlListeners({
      onInitialize: () => this.initializeSimulation(),
      onRunStep: () => this.runNextStep(),
      onRunAll: () => this.runAll(),
      onReset: () => this.reset(),
    });

    document.getElementById("speedRange").addEventListener("input", (event) => {
      this.speed = parseInt(event.target.value, 10);
    });

    document.getElementById("exportLogBtn").addEventListener("click", () => this.exportLogs());
    document.getElementById("darkModeToggle").addEventListener("click", () => this.toggleTheme());

    this.#bindKeyboardShortcuts();
    this.#applySavedTheme();
    window.Utils.renderHistory(this.historyContainer);
  }

  async initializeSimulation() {
    const config = this.#collectConfiguration();
    this.selectedAlgorithm = config.algorithm;
    try {
      this.#setControlsDisabled(true);
      this.#setLoading(true);
      const response = await this.api.initialize(config);
      this.simulationId = response.simulation_id;
      this.currentStep = 0;
      this.messagesLog = [];
      this.visualizer.setGenerals(response.initial_state.generals);
      this.visualizer.setMessages([]);
      this.updateUI(response.initial_state, [], []);
      UIControls.showNotification("Simulation initialized", "success");
    } catch (error) {
      UIControls.showNotification(error.message, "danger");
    } finally {
      this.#setLoading(false);
      this.#setControlsDisabled(false);
    }
  }

  async runNextStep() {
    if (!this.simulationId) {
      UIControls.showNotification("Initialize a simulation first", "warning");
      return;
    }
    if (this.isRunning) {
      return;
    }
    this.isRunning = true;
    this.#setControlsDisabled(true);
    try {
      this.#setLoading(true);
      const payload = await this.api.runStep(this.simulationId);
      this.#setLoading(false);
      this.currentStep = payload.step_number;
      const state = payload.state;
      const stepPayload = payload.step_payload || {};
      const messages = stepPayload.messages || [];
      this.messagesLog.push(...messages);
      await this.#animateMessages(messages);
      this.updateUI(state, stepPayload.events || [], messages);
      if (this.currentStep >= state.max_steps) {
        this.#persistHistory(state);
      }
    } catch (error) {
      UIControls.showNotification(error.message, "danger");
    } finally {
      this.isRunning = false;
      this.#setControlsDisabled(false);
      this.#setLoading(false);
    }
  }

  async runAll() {
    if (!this.simulationId) {
      UIControls.showNotification("Initialize a simulation first", "warning");
      return;
    }
    if (this.isRunning) {
      return;
    }
    this.isRunning = true;
    this.#setControlsDisabled(true);
    try {
      this.#setLoading(true);
      const payload = await this.api.runAll(this.simulationId);
      this.messagesLog = payload.messages_log;
      const completionEvents = [
        {
          level: "success",
          message: "Simulation completed",
          timestamp: new Date().toISOString(),
        },
      ];
      this.updateUI(payload.state, completionEvents, []);
      this.#persistHistory(payload.state);
    } catch (error) {
      UIControls.showNotification(error.message, "danger");
    } finally {
      this.isRunning = false;
      this.#setControlsDisabled(false);
      this.#setLoading(false);
    }
  }

  async reset() {
    if (!this.simulationId) {
      UIControls.showNotification("Nothing to reset", "info");
      return;
    }
    try {
      this.#setControlsDisabled(true);
      this.#setLoading(true);
      const payload = await this.api.reset(this.simulationId);
      this.currentStep = 0;
      this.messagesLog = [];
      this.visualizer.setGenerals(payload.state.generals);
      this.visualizer.setMessages([]);
      this.updateUI(payload.state, [], []);
      UIControls.showNotification("Simulation reset", "info");
    } catch (error) {
      UIControls.showNotification(error.message, "danger");
    } finally {
      this.#setLoading(false);
      this.#setControlsDisabled(false);
    }
  }

  async exportLogs() {
    if (!this.simulationId) {
      UIControls.showNotification("Run a simulation to export logs", "warning");
      return;
    }
    try {
      const payload = await this.api.exportLog(this.simulationId);
      window.Utils.downloadJSON(payload, "byzantine-simulation-log.json");
    } catch (error) {
      UIControls.showNotification(error.message, "danger");
    }
  }

  updateUI(state, events = [], messages = []) {
    if (!state) return;
    this.visualizer.setGenerals(state.generals || []);
    this.visualizer.setMessages(messages || []);
    UIControls.displayStatistics(state);
    UIControls.displayResults({
      generals: state.generals,
      decisions: state.decisions,
      consensus: state.consensus,
    });
    UIControls.displayEventLog(events);
  }

  toggleTheme() {
    document.body.classList.toggle("dark-mode");
    localStorage.setItem("bgp-theme", document.body.classList.contains("dark-mode") ? "dark" : "light");
  }

  #applySavedTheme() {
    const theme = localStorage.getItem("bgp-theme");
    if (theme === "dark") {
      document.body.classList.add("dark-mode");
    }
  }

  #collectConfiguration() {
    const algorithm = document.querySelector('input[name="algorithmRadios"]:checked').value;
    return {
      num_generals: parseInt(document.getElementById("generalsRange").value, 10),
      num_traitors: parseInt(document.getElementById("traitorsRange").value, 10),
      algorithm,
      commander_id: parseInt(document.getElementById("commanderId").value, 10),
      command_value: document.getElementById("commandValue").value,
    };
  }

  async #animateMessages(messages) {
    for (const message of messages) {
      await this.visualizer.animateMessage(message.from, message.to, message, this.speed);
    }
  }

  #setLoading(isLoading) {
    if (this.loadingOverlay) {
      this.loadingOverlay.classList.toggle("d-none", !isLoading);
    }
  }

  #setControlsDisabled(disabled) {
    ["initializeBtn", "runStepBtn", "runAllBtn", "resetBtn"].forEach((id) => {
      const button = document.getElementById(id);
      if (button) button.disabled = disabled;
    });
  }

  #bindKeyboardShortcuts() {
    document.addEventListener("keydown", (event) => {
      const targetTag = event.target.tagName.toLowerCase();
      if (["input", "select", "textarea"].includes(targetTag)) return;
      if (event.code === "Space") {
        event.preventDefault();
        this.runNextStep();
      }
      if (event.key.toLowerCase() === "r") {
        event.preventDefault();
        this.reset();
      }
    });
  }

  #persistHistory(state) {
    if (!state) return;
    window.Utils.saveHistory({
      algorithm: this.selectedAlgorithm,
      size: `${state.generals.length} generals`,
      consensus: state.consensus,
    });
    window.Utils.renderHistory(this.historyContainer);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.app = new ByzantineGeneralsUI();
});
