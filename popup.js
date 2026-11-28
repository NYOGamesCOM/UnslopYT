const api = globalThis.browser ?? globalThis.chrome;

const enabledEl = document.getElementById("enabled");
const countEl = document.getElementById("count");

async function refresh() {
  const stored = await api.storage.local.get(["enabled", "hiddenCount"]);
  enabledEl.checked = stored.enabled !== false;
  countEl.textContent = String(stored.hiddenCount || 0);
}

enabledEl.addEventListener("change", () => {
  api.storage.local.set({ enabled: enabledEl.checked });
});

api.storage.onChanged.addListener((changes, area) => {
  if (area !== "local") return;
  if (changes.hiddenCount) countEl.textContent = String(changes.hiddenCount.newValue || 0);
  if (changes.enabled) enabledEl.checked = changes.enabled.newValue !== false;
});

refresh();
