class APIClient {
  constructor(baseURL = "/api") {
    this.baseURL = baseURL;
  }

  async initialize(params) {
    return this._post("/initialize", params);
  }

  async runStep(simulationId) {
    return this._post("/run-step", { simulation_id: simulationId });
  }

  async runAll(simulationId) {
    return this._post("/run-all", { simulation_id: simulationId });
  }

  async reset(simulationId) {
    return this._post("/reset", { simulation_id: simulationId });
  }

  async getState(simulationId) {
    const response = await fetch(`${this.baseURL}/state?id=${simulationId}`);
    if (!response.ok) throw new Error("Unable to fetch state");
    return response.json();
  }

  async exportLog(simulationId) {
    const response = await fetch(`${this.baseURL}/logs/${simulationId}`);
    if (!response.ok) throw new Error("Unable to export log");
    return response.json();
  }

  async _post(path, body) {
    const response = await fetch(`${this.baseURL}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!response.ok) {
      const errorPayload = await response.json().catch(() => ({}));
      throw new Error(errorPayload.error || "Request failed");
    }
    return response.json();
  }
}

window.APIClient = APIClient;
