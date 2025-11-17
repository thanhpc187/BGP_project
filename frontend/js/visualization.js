class Visualizer {
  constructor(canvasElement) {
    this.canvas = canvasElement;
    this.ctx = canvasElement.getContext("2d");
    this.generals = [];
    this.positions = new Map();
    this.messages = [];
    window.addEventListener("resize", () => this.#resizeCanvas());
    this.#resizeCanvas();
  }

  #resizeCanvas() {
    const rect = this.canvas.getBoundingClientRect();
    this.canvas.width = rect.width;
    this.canvas.height = rect.height || 480;
    this.render();
  }

  setGenerals(generals) {
    this.generals = generals;
    this.#computePositions();
    this.render();
  }

  setMessages(messages) {
    this.messages = messages;
    this.render();
  }

  async animateMessage(fromId, toId, message, duration = 1000) {
    const from = this.positions.get(fromId);
    const to = this.positions.get(toId);
    if (!from || !to) return;
    const steps = 30;
    for (let i = 0; i <= steps; i += 1) {
      const progress = i / steps;
      await new Promise((resolve) => setTimeout(resolve, duration / steps));
      this.render();
      this.#drawMovingDot(from, to, progress, message);
    }
  }

  highlightGeneral(generalId, color = "#ffd33d") {
    const position = this.positions.get(generalId);
    if (!position) return;
    this.ctx.beginPath();
    this.ctx.arc(position.x, position.y, position.radius + 8, 0, Math.PI * 2);
    this.ctx.strokeStyle = color;
    this.ctx.setLineDash([4, 4]);
    this.ctx.stroke();
    this.ctx.setLineDash([]);
  }

  clearCanvas() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
  }

  render() {
    this.clearCanvas();
    this.#drawGenerals();
    this.#drawMessages();
  }

  #drawGenerals() {
    this.generals.forEach((general) => {
      const position = this.positions.get(general.id);
      if (!position) return;
      this.ctx.beginPath();
      this.ctx.arc(position.x, position.y, position.radius, 0, Math.PI * 2);
      this.ctx.fillStyle = general.is_traitor ? "#dc3545" : "#198754";
      this.ctx.fill();
      this.ctx.lineWidth = general.is_commander ? 4 : 2;
      this.ctx.strokeStyle = general.is_commander ? "#ffc107" : "#0f172a";
      this.ctx.stroke();
      this.ctx.closePath();
      this.ctx.fillStyle = "#fff";
      this.ctx.font = "600 14px Inter";
      this.ctx.textAlign = "center";
      this.ctx.textBaseline = "middle";
      this.ctx.fillText(`G${general.id}`, position.x, position.y);
    });
  }

  #drawMessages() {
    this.messages.forEach((message) => {
      const from = this.positions.get(message.from);
      const to = this.positions.get(message.to);
      if (!from || !to) return;
      const color = message.is_corrupted ? "#dc3545" : message.relayed ? "#0d6efd" : "#198754";
      this.ctx.strokeStyle = color;
      this.ctx.lineWidth = 2;
      if (message.relayed) this.ctx.setLineDash([6, 4]);
      this.ctx.beginPath();
      this.ctx.moveTo(from.x, from.y);
      this.ctx.lineTo(to.x, to.y);
      this.ctx.stroke();
      this.ctx.setLineDash([]);
      this.#drawArrowhead(from, to, color);
      const midX = (from.x + to.x) / 2;
      const midY = (from.y + to.y) / 2;
      this.ctx.fillStyle = color;
      this.ctx.font = "600 12px Inter";
      this.ctx.textAlign = "center";
      this.ctx.fillText(message.value, midX, midY - 6);
    });
  }

  #drawMovingDot(from, to, progress, message) {
    const x = from.x + (to.x - from.x) * progress;
    const y = from.y + (to.y - from.y) * progress;
    this.ctx.beginPath();
    this.ctx.arc(x, y, 6, 0, Math.PI * 2);
    this.ctx.fillStyle = message.is_corrupted ? "#dc3545" : "#0d6efd";
    this.ctx.fill();
    this.ctx.closePath();
    this.ctx.font = "600 10px Inter";
    this.ctx.fillStyle = "#fff";
    this.ctx.fillText(message.value, x, y - 12);
  }

  #drawArrowhead(from, to, color) {
    const angle = Math.atan2(to.y - from.y, to.x - from.x);
    const headlen = 10;
    this.ctx.beginPath();
    this.ctx.moveTo(to.x, to.y);
    this.ctx.lineTo(to.x - headlen * Math.cos(angle - Math.PI / 6), to.y - headlen * Math.sin(angle - Math.PI / 6));
    this.ctx.lineTo(to.x - headlen * Math.cos(angle + Math.PI / 6), to.y - headlen * Math.sin(angle + Math.PI / 6));
    this.ctx.lineTo(to.x, to.y);
    this.ctx.fillStyle = color;
    this.ctx.fill();
  }

  #computePositions() {
    const count = this.generals.length || 1;
    const radius = Math.min(this.canvas.width, this.canvas.height) * 0.35;
    const centerX = this.canvas.width / 2;
    const centerY = this.canvas.height / 2;
    this.positions.clear();
    this.generals.forEach((general, index) => {
      const angle = (index / count) * Math.PI * 2;
      this.positions.set(general.id, {
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle),
        radius: 28,
      });
    });
  }
}

window.Visualizer = Visualizer;
