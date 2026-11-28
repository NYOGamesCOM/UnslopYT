const api = globalThis.browser ?? globalThis.chrome;

api.runtime.onInstalled.addListener(() => {
  api.storage.local.get(["enabled", "hiddenCount"]).then((stored) => {
    const patch = {};
    if (typeof stored.enabled !== "boolean") patch.enabled = true;
    if (typeof stored.hiddenCount !== "number") patch.hiddenCount = 0;
    if (Object.keys(patch).length) api.storage.local.set(patch);
  });
});
