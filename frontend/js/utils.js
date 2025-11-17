window.Utils = (() => {
  const HISTORY_KEY = "bgp-history";

  const formatTimestamp = (ts) => {
    const date = ts ? new Date(ts) : new Date();
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  };

  const loadHistory = () => {
    try {
      return JSON.parse(localStorage.getItem(HISTORY_KEY)) || [];
    } catch (err) {
      console.error("Failed to load history", err);
      return [];
    }
  };

  const saveHistory = (entry) => {
    const history = loadHistory();
    history.unshift({ ...entry, timestamp: new Date().toISOString() });
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, 10)));
    return history.slice(0, 10);
  };

  const renderHistory = (container) => {
    const history = loadHistory();
    container.innerHTML = history
      .map((item) => `
        <div class="history-item">
          <div class="fw-semibold">${item.algorithm} • ${item.size}</div>
          <small class="text-muted">${formatTimestamp(item.timestamp)} • Consensus: ${item.consensus ? "✅" : "❌"}</small>
        </div>`)
      .join("") || '<p class="text-muted mb-0">No runs yet.</p>';
  };

  const downloadJSON = (data, filename = "simulation-log.json") => {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  };

  const debounce = (fn, wait = 300) => {
    let timeoutId;
    return (...args) => {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(() => fn.apply(null, args), wait);
    };
  };

  const progressPercentage = (current, max) => {
    if (!max) return 0;
    return Math.round((current / max) * 100);
  };

  return {
    formatTimestamp,
    saveHistory,
    renderHistory,
    downloadJSON,
    debounce,
    progressPercentage,
  };
})();
