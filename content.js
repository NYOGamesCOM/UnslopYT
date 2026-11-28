(() => {
  "use strict";

  const api = globalThis.browser ?? globalThis.chrome;

  const DISCLOSURE_KEY = "howThisWasMadeSectionViewModel";
  const HELP_LINK = "youtube/answer/15447836";
  const CACHE_KEY = "verdictCache";
  const CACHE_CAP = 8000;
  const MAX_WORKERS = 3;
  const VIEWPORT_MARGIN = "400px";
  const FALLBACK_KEY = "AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8";
  const FALLBACK_CLIENT_VERSION = "2.20251125.01.00";

  // Match only inside the disclosure node / AI badge — never whole-page text.
  const AI_NEEDLES = [
    "made with ai",
    "content was made with ai",
    "altered or fully generated",
    "altered or synthetic",
    "synthetically generated",
    "digitally generated",
    "significantly edited or digitally generated",
  ];

  const LABEL_EXACT = /^(?:ai:\s*)?(?:content was made with ai|made with ai|altered or synthetic content)$/i;

  const CARD_SELECTORS = [
    "ytd-rich-item-renderer",
    "ytd-video-renderer",
    "ytd-compact-video-renderer",
    "ytd-grid-video-renderer",
    "ytd-playlist-video-renderer",
    "ytd-playlist-panel-video-renderer",
    "ytd-reel-item-renderer",
    "ytd-reel-video-renderer",
    "ytd-shorts-lockup-view-model",
    "ytm-shorts-lockup-view-model",
    "yt-lockup-view-model",
  ];

  let enabled = true;
  let allowThisWatch = false;
  let currentWatchId = null;
  let hiddenCount = 0;
  let sessionHidden = 0;

  const verdict = new Map(); // videoId -> boolean
  const idToCards = new Map(); // videoId -> Set<HTMLElement>
  const seenCards = new WeakSet();
  const queue = [];
  const queued = new Set();
  let running = 0;
  let pausedUntil = 0;
  let backoff = 0;
  let saveTimer = null;
  let scanTimer = null;
  let watchTimer = null;
  let ctx = null;

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function getCtx() {
    if (ctx) return ctx;
    const html = document.documentElement.innerHTML;
    const key = html.match(/"INNERTUBE_API_KEY":"([^"]+)"/)?.[1] || FALLBACK_KEY;
    const ver =
      html.match(/"INNERTUBE_CONTEXT_CLIENT_VERSION":"([^"]+)"/)?.[1] ||
      html.match(/"clientVersion":"(2\.[^"]+)"/)?.[1] ||
      FALLBACK_CLIENT_VERSION;
    ctx = { key, ver };
    return ctx;
  }

  function collectText(node) {
    const out = [];
    const stack = [node];
    while (stack.length) {
      const cur = stack.pop();
      if (typeof cur === "string") out.push(cur);
      else if (Array.isArray(cur)) for (const v of cur) stack.push(v);
      else if (cur && typeof cur === "object") {
        for (const k of Object.keys(cur)) stack.push(cur[k]);
      }
    }
    return out.join(" ").toLowerCase();
  }

  function disclosureIsAi(json) {
    const stack = [json];
    while (stack.length) {
      const cur = stack.pop();
      if (Array.isArray(cur)) {
        for (const v of cur) stack.push(v);
      } else if (cur && typeof cur === "object") {
        for (const k of Object.keys(cur)) {
          if (k === DISCLOSURE_KEY) {
            const text = collectText(cur[k]);
            if (AI_NEEDLES.some((n) => text.includes(n))) return true;
          }
          stack.push(cur[k]);
        }
      }
    }
    return false;
  }

  class RateLimited extends Error {}

  async function lookup(videoId) {
    const { key, ver } = getCtx();
    const res = await fetch(
      `https://www.youtube.com/youtubei/v1/next?key=${encodeURIComponent(key)}&prettyPrint=false`,
      {
        method: "POST",
        credentials: "include",
        headers: {
          "Content-Type": "application/json",
          "X-YouTube-Client-Name": "1",
          "X-YouTube-Client-Version": ver,
        },
        body: JSON.stringify({
          context: {
            client: {
              clientName: "WEB",
              clientVersion: ver,
              hl: "en",
              gl: "US",
            },
          },
          videoId,
        }),
      }
    );
    if (res.status === 429 || res.status === 503) throw new RateLimited();
    if (!res.ok) throw new Error("next " + res.status);
    const raw = await res.text();
    if (!raw.includes(DISCLOSURE_KEY)) return false;
    let json;
    try {
      json = JSON.parse(raw);
    } catch {
      return false;
    }
    return disclosureIsAi(json);
  }

  function saveCacheSoon() {
    if (saveTimer) clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      const entries = [...verdict.entries()];
      const trimmed = entries.slice(Math.max(0, entries.length - CACHE_CAP));
      api.storage.local
        .set({
          [CACHE_KEY]: trimmed.map(([id, v]) => [id, v ? 1 : 0]),
          hiddenCount,
        })
        .catch(() => {});
    }, 800);
  }

  function idFromHref(href) {
    if (!href) return null;
    try {
      const url = new URL(href, location.origin);
      if (url.pathname === "/watch") return url.searchParams.get("v");
      const shorts = url.pathname.match(/^\/shorts\/([\w-]{11})/);
      return shorts?.[1] || null;
    } catch {
      return null;
    }
  }

  function watchIdFromLocation() {
    if (location.pathname === "/watch") return new URLSearchParams(location.search).get("v");
    const shorts = location.pathname.match(/^\/shorts\/([\w-]{11})/);
    return shorts?.[1] || null;
  }

  function cardFor(anchor) {
    for (const sel of CARD_SELECTORS) {
      const el = anchor.closest(sel);
      if (el) return el;
    }
    return null;
  }

  function hasDomAiLabel(root) {
    if (!root) return false;
    if (root.querySelector(`a[href*="${HELP_LINK}"]`)) return true;

    const labeled = [
      ...(root.matches?.("[aria-label], [title]") ? [root] : []),
      ...root.querySelectorAll("[aria-label], [title]"),
    ];
    for (const el of labeled) {
      const aria = (el.getAttribute("aria-label") || "").trim();
      const title = (el.getAttribute("title") || "").trim();
      if (LABEL_EXACT.test(aria) || LABEL_EXACT.test(title)) return true;
    }

    for (const el of root.querySelectorAll(
      "how-this-was-made-section-view-model, [class*='HowThisWasMade'], ytd-video-attribute-view-model, .ytVideoAttributeViewModelHost, badge-shape, yt-metadata-badge-renderer"
    )) {
      const text = (el.textContent || "").replace(/\s+/g, " ").trim().toLowerCase();
      if (AI_NEEDLES.some((n) => text.includes(n))) return true;
      if (/^ai$/.test(text) && el.closest("ytd-watch-metadata, ytd-reel-video-renderer, #below")) {
        return true;
      }
    }
    return false;
  }

  function hideCard(card) {
    if (card.dataset.ytaisHidden === "1") return;
    card.dataset.ytaisHidden = "1";
    card.classList.add("ytais-hidden");
  }

  function unhideAllCards() {
    document.querySelectorAll('[data-ytais-hidden="1"]').forEach((el) => {
      el.classList.remove("ytais-hidden");
      delete el.dataset.ytaisHidden;
    });
  }

  function bumpHidden(id) {
    if (!id) return;
    const key = `seen:${id}`;
    if (sessionStorage.getItem(key)) return;
    sessionStorage.setItem(key, "1");
    sessionHidden += 1;
    hiddenCount += 1;
    api.storage.local.set({ hiddenCount, sessionHidden }).catch(() => {});
  }

  function applyVerdict(id) {
    const cards = idToCards.get(id);
    if (cards) {
      for (const card of cards) {
        if (!card.isConnected) continue;
        observer.unobserve(card);
        hideCard(card);
      }
      bumpHidden(id);
    }
    if (id === currentWatchId && enabled && !allowThisWatch) {
      blockWatchPage(true);
    }
  }

  function enqueue(id) {
    if (!id || !enabled) return;
    if (verdict.has(id)) {
      if (verdict.get(id)) applyVerdict(id);
      return;
    }
    if (queued.has(id)) return;
    queued.add(id);
    queue.push(id);
    kick();
  }

  function kick() {
    for (let i = running; i < MAX_WORKERS; i++) void pump();
  }

  async function pump() {
    if (running >= MAX_WORKERS) return;
    running += 1;
    try {
      while (enabled && queue.length) {
        const wait = pausedUntil - Date.now();
        if (wait > 0) {
          await sleep(wait);
          continue;
        }
        const id = queue.shift();
        queued.delete(id);
        if (verdict.has(id)) {
          if (verdict.get(id)) applyVerdict(id);
          continue;
        }
        try {
          const isAi = await lookup(id);
          verdict.set(id, isAi);
          saveCacheSoon();
          backoff = 0;
          if (isAi) applyVerdict(id);
        } catch (err) {
          if (err instanceof RateLimited) {
            backoff = backoff ? Math.min(backoff * 2, 60_000) : 2_000;
            pausedUntil = Date.now() + backoff;
            queued.add(id);
            queue.unshift(id);
          }
          // Fail open on other errors.
        }
      }
    } finally {
      running -= 1;
    }
  }

  const observer = new IntersectionObserver(
    (entries) => {
      if (!enabled) return;
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        const card = entry.target;
        observer.unobserve(card);
        const id = card.dataset.ytaisId;
        if (id) enqueue(id);
      }
    },
    { rootMargin: VIEWPORT_MARGIN }
  );

  function trackCard(card, id) {
    card.dataset.ytaisId = id;
    let set = idToCards.get(id);
    if (!set) idToCards.set(id, (set = new Set()));
    set.add(card);
  }

  function scanCards() {
    if (!enabled) return;

    document.querySelectorAll('a[href*="/watch?v="], a[href*="/shorts/"]').forEach((a) => {
      const card = cardFor(a);
      if (!card) return;

      const id = idFromHref(a.getAttribute("href")) || card.getAttribute("video-id");
      if (!id) return;

      if (hasDomAiLabel(card)) {
        trackCard(card, id);
        verdict.set(id, true);
        hideCard(card);
        bumpHidden(id);
        return;
      }

      if (seenCards.has(card) && card.dataset.ytaisId === id) return;
      seenCards.add(card);
      trackCard(card, id);

      if (verdict.has(id)) {
        if (verdict.get(id)) hideCard(card);
        return;
      }
      observer.observe(card);
    });
  }

  function scheduleScan() {
    if (scanTimer) clearTimeout(scanTimer);
    scanTimer = setTimeout(scanCards, 250);
  }

  function setPlayerBlocked(blocked) {
    document.querySelectorAll("#player, ytd-player, #movie_player").forEach((el) => {
      el.classList.toggle("ytais-player-blocked", blocked);
    });
    if (blocked) {
      document.querySelectorAll("video").forEach((v) => {
        try {
          v.pause();
          v.muted = true;
        } catch {
          /* ignore */
        }
      });
    }
  }

  function removeWatchBanner() {
    document.getElementById("ytais-watch-banner")?.remove();
    setPlayerBlocked(false);
  }

  function blockWatchPage(force) {
    if (!enabled || allowThisWatch) {
      removeWatchBanner();
      return;
    }
    if (!force && !hasDomAiLabel(document)) return;

    setPlayerBlocked(true);

    let banner = document.getElementById("ytais-watch-banner");
    if (!banner) {
      banner = document.createElement("div");
      banner.id = "ytais-watch-banner";
      banner.className = "ytais-watch-banner";
      banner.innerHTML = `
        <strong>Hidden: Made with AI</strong>
        <p>YouTube labeled this video as AI-generated or altered. Playback is paused.</p>
        <div class="ytais-actions">
          <button type="button" data-action="show">Show this video once</button>
          <button type="button" data-action="home">Back to Home</button>
        </div>
      `;
      banner.addEventListener("click", (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        if (btn.dataset.action === "show") {
          allowThisWatch = true;
          removeWatchBanner();
        } else if (btn.dataset.action === "home") {
          location.href = "/";
        }
      });
    }

    const mount =
      document.querySelector("#below") ||
      document.querySelector("ytd-watch-metadata") ||
      document.querySelector("#primary-inner") ||
      document.querySelector("ytd-reel-video-renderer");
    if (mount && banner.parentElement !== mount) {
      mount.prepend(banner);
    }
    bumpHidden(currentWatchId);
  }

  function evaluateWatchPage() {
    currentWatchId = watchIdFromLocation();
    allowThisWatch = false;
    removeWatchBanner();
    if (!enabled || !currentWatchId) return;

    // Immediate DOM path (badge / how-this-was-made already on page).
    if (hasDomAiLabel(document.querySelector("ytd-watch-flexy") || document.body)) {
      blockWatchPage(true);
      verdict.set(currentWatchId, true);
      saveCacheSoon();
      return;
    }

    if (verdict.has(currentWatchId)) {
      if (verdict.get(currentWatchId)) blockWatchPage(true);
      return;
    }

    enqueue(currentWatchId);
  }

  function scheduleWatchCheck() {
    if (watchTimer) clearTimeout(watchTimer);
    watchTimer = setTimeout(evaluateWatchPage, 400);
  }

  function onNavigate() {
    ctx = null; // refresh innertube key/version after SPA navigations
    scheduleScan();
    scheduleWatchCheck();
  }

  function reapplyHidden() {
    for (const [id, cards] of idToCards) {
      if (!verdict.get(id)) continue;
      for (const card of cards) if (card.isConnected) hideCard(card);
    }
    evaluateWatchPage();
  }

  async function boot() {
    const stored = await api.storage.local.get(["enabled", CACHE_KEY, "hiddenCount"]);
    enabled = stored.enabled !== false;
    hiddenCount = typeof stored.hiddenCount === "number" ? stored.hiddenCount : 0;

    if (Array.isArray(stored[CACHE_KEY])) {
      for (const pair of stored[CACHE_KEY]) {
        if (Array.isArray(pair) && pair.length === 2) {
          verdict.set(String(pair[0]), pair[1] === 1 || pair[1] === true);
        }
      }
    }

    api.storage.onChanged.addListener((changes, area) => {
      if (area !== "local" || !changes.enabled) return;
      enabled = changes.enabled.newValue !== false;
      if (enabled) {
        reapplyHidden();
        scheduleScan();
        kick();
      } else {
        unhideAllCards();
        removeWatchBanner();
      }
    });

    new MutationObserver(() => {
      scheduleScan();
      if (currentWatchId && enabled && !allowThisWatch) {
        if (hasDomAiLabel(document.querySelector("ytd-watch-flexy") || document.body)) {
          blockWatchPage(true);
        }
      }
    }).observe(document.documentElement, { childList: true, subtree: true });

    document.addEventListener("yt-navigate-finish", onNavigate);
    window.addEventListener("yt-navigate-finish", onNavigate);
    window.addEventListener("popstate", onNavigate);

    onNavigate();
  }

  boot().catch(() => {
    enabled = true;
    onNavigate();
  });
})();
