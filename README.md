# 🚩 Byzantine Generals Simulator

**Interactive simulation platform for the Byzantine Generals Problem – visualize, experiment, and understand consensus protocols (OM & SM) in action.**

---

## 🧩 Features

- **Step-by-step execution** of OM(m) and SM algorithms, including real event logging and animated transitions.
- **Rich Canvas visualization**: each general is a node, messages fly as arrows with commander/traitor color schemes.
- **Modern, responsive UI**: Bootstrap 5, dark mode toggle, tooltips, live progress bar, and handy keyboard shortcuts (Space = next step, R = reset).
- **Simulation history & export**: LocalStorage stores last 10 runs, fast export of all event/message logs as JSON.
- **Digital signature support**: SM using Ed25519 & Python's `cryptography`.
- **RESTful API** via Flask – interact or extend easily.
- **Quick-start configuration** with `config.sample.env`.
- **Tested core algorithms** using `pytest` – high confidence correctness.

---

## 📂 Project Structure

backend/
app.py
algorithms/
oral_messages.py
signed_messages.py
models/
general.py
message.py
simulation.py
utils/
crypto.py
logger.py
tests/
test_algorithms.py
requirements.txt
frontend/
index.html
css/
style.css
dark-mode.css
js/
main.js
api.js
visualization.js
ui-controls.js
utils.js

text

---

## 🚀 Getting Started

1. **Install dependencies and initialize environment**

cd backend
python -m venv .venv

On Windows
.venv\Scripts\activate

On Mac/Linux
source .venv/bin/activate

pip install -r requirements.txt
cp config.sample.env .env

text

2. **Run the Flask backend**

flask run --port 5000 --app backend.app --debug

text

3. **Open the frontend**

Open your browser at: [`http://localhost:5000`](http://localhost:5000)

---

## 💻 API Endpoints

| Endpoint            | Method | Description                                                                           |
|---------------------|--------|---------------------------------------------------------------------------------------|
| `/api/initialize`   | POST   | Create new simulation `{num_generals, num_traitors, algorithm, commander_id, command_value}` |
| `/api/run-step`     | POST   | Advance simulation by one step `{simulation_id}`                                      |
| `/api/run-all`      | POST   | Run simulation to completion `{simulation_id}`                                        |
| `/api/reset`        | POST   | Reset current simulation `{simulation_id}`                                            |
| `/api/state`        | GET    | Fetch current full state `?id=SIMULATION_ID`                                          |
| `/api/logs/<id>`    | GET    | Retrieve full message/event log as JSON                                               |

All endpoints return well-documented JSON responses.

---

## 🛠️ Testing

Ensure algorithm correctness by running provided unit tests:

cd backend
pytest

text

---

## 💡 Usage Tips

- **Speed slider:** Control how fast messages are animated (100 ms – 3 s).
- **Progress bar/overlay:** Feedback for simulation progress.
- **Local history:** The last 10 simulation runs are stored for quick review.
- **Export log:** Download full execution history as JSON.
- **Dark mode:** Toggle theme; preference saved automatically.
- **Tooltips:** Hover over any setting for contextual help.
- **Keyboard shortcuts:** Space (run step), R (reset).
- **Mobile/responsive:** Layout adapts for every device.

---

## 📚 Scenarios to Try

| Scenario Description             | Algorithm | What should happen?                 |
|----------------------------------|-----------|-------------------------------------|
| 4 generals, 1 traitor            | OM        | Consensus: `ATTACK`                 |
| Commander is traitor             | OM        | Loyal lieutenants: `RETREAT`        |
| 7 generals, 2 traitors           | SM        | Signature mismatch detected, consensus achieved |
| 3 generals, 0 traitors           | SM        | Perfect agreement                   |

---

## 🙋 Author & Credits

- **Author:** Phan Công Thành – [thanhpc187](https://github.com/thanhpc187)
- **Course:** Blockchain và Ứng dụng (BCAP433280)
- **Instructor:** Th.S Lê Quang Thái, HCMUTE
- **GitHub:** [https://github.com/thanhpc187/BGP_project](https://github.com/thanhpc187/BGP_project.git)

Contributions and feedback welcome!

---

## 📜 License

MIT License – use, share, and contribute freely!

---
