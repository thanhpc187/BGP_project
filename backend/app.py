from __future__ import annotations

import os
from uuid import uuid4

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from backend.models.simulation import ByzantineSimulation

load_dotenv()

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

simulations: dict[str, ByzantineSimulation] = {}


def _get_simulation(simulation_id: str) -> ByzantineSimulation:
    simulation = simulations.get(simulation_id)
    if simulation is None:
        raise KeyError("Simulation not found")
    return simulation


@app.route("/")
def index() -> any:
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/initialize", methods=["POST"])
def initialize() -> any:
    payload = request.get_json(force=True)
    num_generals = int(payload.get("num_generals", 4))
    num_traitors = int(payload.get("num_traitors", 1))
    algorithm = str(payload.get("algorithm", "OM")).upper()
    commander_id = int(payload.get("commander_id", 0))
    command_value = str(payload.get("command_value", "ATTACK")).upper()

    if algorithm == "OM" and num_generals < 4:
        return jsonify({"error": "Oral Messages requires at least 4 generals."}), 400
    if num_traitors >= num_generals / 3:
        return jsonify({"error": "Traitors must be less than one third of generals."}), 400
    if commander_id >= num_generals:
        return jsonify({"error": "Commander ID must be within range."}), 400

    simulation = ByzantineSimulation(num_generals, num_traitors, algorithm, commander_id, command_value)
    simulation_id = payload.get("simulation_id") or str(uuid4())
    simulations[simulation_id] = simulation
    return jsonify({
        "simulation_id": simulation_id,
        "initial_state": simulation.get_current_state(),
        "step_preview": simulation.step_history[0] if simulation.step_history else {},
    })


@app.route("/api/run-step", methods=["POST"])
def run_step() -> any:
    payload = request.get_json(force=True)
    simulation_id = payload.get("simulation_id")
    if not simulation_id:
        return jsonify({"error": "simulation_id is required"}), 400
    try:
        simulation = _get_simulation(simulation_id)
    except KeyError:
        return jsonify({"error": "Simulation not found"}), 404
    return jsonify(simulation.run_step())


@app.route("/api/run-all", methods=["POST"])
def run_all() -> any:
    payload = request.get_json(force=True)
    simulation_id = payload.get("simulation_id")
    if not simulation_id:
        return jsonify({"error": "simulation_id is required"}), 400
    try:
        simulation = _get_simulation(simulation_id)
    except KeyError:
        return jsonify({"error": "Simulation not found"}), 404
    return jsonify(simulation.run_all())


@app.route("/api/reset", methods=["POST"])
def reset() -> any:
    payload = request.get_json(force=True)
    simulation_id = payload.get("simulation_id")
    if not simulation_id:
        return jsonify({"error": "simulation_id is required"}), 400
    try:
        simulation = _get_simulation(simulation_id)
    except KeyError:
        return jsonify({"error": "Simulation not found"}), 404
    simulation.reset()
    return jsonify({
        "status": "reset",
        "state": simulation.get_current_state(),
    })


@app.route("/api/state", methods=["GET"])
def get_state() -> any:
    simulation_id = request.args.get("id")
    if not simulation_id:
        return jsonify({"error": "simulation_id is required"}), 400
    try:
        simulation = _get_simulation(simulation_id)
    except KeyError:
        return jsonify({"error": "Simulation not found"}), 404
    return jsonify(simulation.get_current_state())


@app.route("/api/logs/<simulation_id>", methods=["GET"])
def export_logs(simulation_id: str) -> any:
    try:
        simulation = _get_simulation(simulation_id)
    except KeyError:
        return jsonify({"error": "Simulation not found"}), 404
    return jsonify({"messages_log": simulation.messages_log})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
