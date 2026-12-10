// Okabe-Ito cluster CSS colors matching neural-engine.js (#WYLTH_AUDIT v1)
const CLUSTER_CSS_COLORS = {
  wiki: "#56B4E9",
  control: "#E69F00",
  context: "#2BB58E",
  references: "#F0E442",
  skills: "#CC79A7",
  outputs: "#D55E00",
};

const QUERY_SYNONYMS = {
  lamf: ["loan against mutual funds", "compounding", "liquidity", "white-label"],
  churn: ["redemption", "0-100", "score", "early", "predictor"],
  tax: ["ltcg", "stcg", "xirr", "place order"],
  cart: ["bse", "nse", "mfu", "unified", "place-order-2"],
  price: ["10,000", "flat", "aum", "pricing", "about-wylth"],
  pricing: ["10,000", "flat", "aum", "about-wylth"],
  fee: ["10,000", "flat", "aum", "pricing", "about-wylth"],
  aum: ["10,000", "flat", "pricing", "about-wylth", "redemption"],
  math: ["10,000", "aum", "pricing", "compounding"],
  hook: ["kallaway", "visual", "spoken", "title"],
  hooks: ["kallaway", "alignment"],
  qa: ["audit", "hallucination", "word count", "do not claim"],
};

const CLI_SNIPPETS = {
  auto: `$ .\\.venv\\Scripts\\python.exe scripts/auto_produce_reel.py --topic "Stop client redemptions and grow SIPs" --sync-brain
[1/5] Grounded Retrieval   -> matched 6 notes (client-churn-predictor, white-label-multi-asset, place-order-2)
[2/5] Kallaway 3-Hook Lock -> visual=AUM outflow curve | spoken=10 words | title="Why Best Clients Leave Quietly"
[3/5] 5-Gate QA Audit      -> PASS (96 words, 33.0s, 0 buzzwords, 0 Do-not-claim violations)
[4/5] Audio + 30fps Render -> Export/wylth-stop-redemptions-v3.mp4 verified (1080x1920, 30fps, AAC stereo)
[5/5] Knowledge Map Sync   -> site/brain-data.json rebuilt + SSR proof counters updated`,

  start: `$ .\\.venv\\Scripts\\python.exe start.py --topic "How Wylth helps MFDs beat large wealth firms"
> Archetype: Speed & Consolidation Demo
> Visual template: obsidian_jarvis (1080x1920, 30fps)
> Generating storyboard -> outputs/reel-beat-big-firms.md
> QA Audit (5/5 gates) -> outputs/qa-beat-big-firms.md [PASS]
> Exporting MP4 -> Export/wylth-beat-big-firms.mp4`,

  setup: `$ .\\.venv\\Scripts\\python.exe setup.py
[OK] Python 3.12 + Edge-TTS + Pillow + Whisper
[OK] Node.js + HyperFrames CLI ready
[OK] AGENTS.md <-> CLAUDE.md SHA-256 parity verified
[OK] Written brain.config.json (offline_grounded + hyperframes_30fps)`,
};

function clearEl(el) {
  while (el && el.firstChild) el.removeChild(el.firstChild);
}

function formatINR(num) {
  return "₹" + Math.round(num).toLocaleString("en-IN");
}

function appendInlineMarkdown(parent, text, onWikiClick) {
  const tokenRe = /(\[\[[^\]]+\]\]|`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let lastIdx = 0;
  let m;
  while ((m = tokenRe.exec(text)) !== null) {
    if (m.index > lastIdx) {
      parent.appendChild(document.createTextNode(text.slice(lastIdx, m.index)));
    }
    const tok = m[0];
    if (tok.startsWith("[[") && tok.endsWith("]]")) {
      const inner = tok.slice(2, -2);
      const [target, alias] = inner.split("|");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "wiki-inline-btn";
      btn.textContent = (alias || target).trim();
      btn.addEventListener("click", () => onWikiClick(target.trim()));
      parent.appendChild(btn);
    } else if (tok.startsWith("`") && tok.endsWith("`")) {
      const code = document.createElement("code");
      code.textContent = tok.slice(1, -1);
      parent.appendChild(code);
    } else if (tok.startsWith("**") && tok.endsWith("**")) {
      const strong = document.createElement("strong");
      appendInlineMarkdown(strong, tok.slice(2, -2), onWikiClick);
      parent.appendChild(strong);
    } else if (tok.startsWith("*") && tok.endsWith("*")) {
      const em = document.createElement("em");
      em.textContent = tok.slice(1, -1);
      parent.appendChild(em);
    }
    lastIdx = tokenRe.lastIndex;
  }
  if (lastIdx < text.length) {
    parent.appendChild(document.createTextNode(text.slice(lastIdx)));
  }
}

function renderMarkdownSafe(container, markdownText, onWikiClick) {
  clearEl(container);
  const frag = document.createDocumentFragment();
  const lines = (markdownText || "").replace(/\r\n/g, "\n").split("\n");
  let ul = null;

  const flushList = () => {
    if (ul) {
      frag.appendChild(ul);
      ul = null;
    }
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line || line === "---") {
      flushList();
      continue;
    }
    if (line.startsWith("### ")) {
      flushList();
      const h = document.createElement("h3");
      appendInlineMarkdown(h, line.slice(4), onWikiClick);
      frag.appendChild(h);
    } else if (line.startsWith("## ")) {
      flushList();
      const h = document.createElement("h2");
      appendInlineMarkdown(h, line.slice(3), onWikiClick);
      frag.appendChild(h);
    } else if (line.startsWith("# ")) {
      flushList();
      const h = document.createElement("h1");
      appendInlineMarkdown(h, line.slice(2), onWikiClick);
      frag.appendChild(h);
    } else if (/^[-*]\s+/.test(line)) {
      if (!ul) ul = document.createElement("ul");
      const li = document.createElement("li");
      appendInlineMarkdown(li, line.replace(/^[-*]\s+/, ""), onWikiClick);
      ul.appendChild(li);
    } else {
      flushList();
      const p = document.createElement("p");
      appendInlineMarkdown(p, line, onWikiClick);
      frag.appendChild(p);
    }
  }
  flushList();
  container.appendChild(frag);
}

class MidnightBrainController {
  constructor() {
    this.data = null;
    this.nodeMap = new Map();
    this.outgoingMap = new Map();
    this.incomingMap = new Map();
    this.engine = null;
    this.enginePromise = null;
    this.isListView = false;
    this.activeCluster = "all";
    this.searchQuery = "";
    this.reducedMotion = Boolean(
      window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches
    );
    this.stepAutoplay = false;
    this.stepIdx = 0;
    this.stepTimer = null;

    this.init();
  }

  async init() {
    this._bindStaticUI();
    this._initProofCounterAnimation();
    this._initScrollReveals();

    try {
      const res = await fetch("brain-data.json");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      this.data = await res.json();

      for (const n of this.data.nodes || []) {
        this.nodeMap.set(n.id, n);
        this.outgoingMap.set(n.id, []);
        this.incomingMap.set(n.id, []);
      }

      for (const l of this.data.links || []) {
        const s = typeof l.source === "object" ? l.source.id : l.source;
        const t = typeof l.target === "object" ? l.target.id : l.target;
        if (this.outgoingMap.has(s) && this.nodeMap.has(t) && s !== t) {
          if (!this.outgoingMap.get(s).includes(t)) this.outgoingMap.get(s).push(t);
        }
        if (this.incomingMap.has(t) && this.nodeMap.has(s) && s !== t) {
          if (!this.incomingMap.get(t).includes(s)) this.incomingMap.get(t).push(s);
        }
      }

      this.buildClusterFilters();
      this.renderListView();
      this.setupLazyGraphTrigger();
    } catch (err) {
      console.error("Failed loading brain-data.json:", err);
    }
  }

  _bindStaticUI() {
    // Mobile nav toggle
    const navToggle = document.getElementById("nav-mobile-toggle");
    const primaryNav = document.getElementById("primary-nav");
    navToggle?.addEventListener("click", () => {
      const open = primaryNav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", String(open));
    });
    primaryNav?.querySelectorAll("a").forEach((a) => {
      a.addEventListener("click", () => {
        primaryNav.classList.remove("is-open");
        navToggle?.setAttribute("aria-expanded", "false");
      });
    });

    // Hero phone reel unmute & "Watch a sample reel"
    const heroVideo = document.getElementById("hero-reel-video");
    const heroAudioBtn = document.getElementById("hero-audio-toggle");
    const toggleHeroSound = (forceUnmute = false) => {
      if (!heroVideo || !heroAudioBtn) return;
      heroVideo.muted = forceUnmute ? false : !heroVideo.muted;
      if (!heroVideo.muted) {
        heroVideo.currentTime = 0;
        heroVideo.play().catch(() => {});
      }
      const unmuted = !heroVideo.muted;
      heroAudioBtn.textContent = unmuted ? "Sound on" : "Sound off";
      heroAudioBtn.setAttribute("aria-pressed", String(unmuted));
      heroAudioBtn.setAttribute("aria-label", unmuted ? "Mute sample reel" : "Unmute sample reel");
    };
    heroAudioBtn?.addEventListener("click", () => toggleHeroSound(false));

    document.getElementById("hero-watch-btn")?.addEventListener("click", () => {
      if (window.innerWidth <= 960) {
        document.getElementById("sample-reels")?.scrollIntoView({ behavior: this.reducedMotion ? "auto" : "smooth" });
      } else {
        toggleHeroSound(true);
      }
    });

    // Hero "Built from 6 notes -> View sources"
    document.getElementById("hero-view-sources-btn")?.addEventListener("click", async () => {
      const featured = (this.data?.videos || [])[0];
      const noteIds = featured?.sourceNotes?.map((s) => s.id) || [
        "context/about-wylth.md",
        "context/mfd-avatar-pain-points.md",
        "wiki/client-churn-predictor.md",
        "wiki/white-label-multi-asset.md",
        "wiki/place-order-2.md",
        "wiki/research-360.md",
      ];
      await this.highlightNotesInMap(noteIds, "Featured Reel Sources");
    });

    // Sample reel citation chips, "See in map", and "Read script"
    document.querySelectorAll(".cite-chip[data-cite-id]").forEach((btn) => {
      btn.addEventListener("click", () => this.focusSingleNoteInMap(btn.dataset.citeId));
    });
    document.querySelectorAll(".reel-see-map-btn[data-reel-id]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const vid = (this.data?.videos || []).find((v) => v.id === btn.dataset.reelId);
        const ids = vid?.sourceNotes?.map((s) => s.id) || ["wiki/index.md", "context/about-wylth.md"];
        await this.highlightNotesInMap(ids, vid?.title || "Reel Sources");
      });
    });
    document.querySelectorAll(".reel-script-btn[data-doc-id]").forEach((btn) => {
      btn.addEventListener("click", () => this.focusSingleNoteInMap(btn.dataset.docId));
    });

    // How it works 5-step autoplay toggle (pauses on hover/focus, respects reducedMotion)
    const stepAutoBtn = document.getElementById("steps-autoplay-btn");
    const stepsList = document.getElementById("steps-list");
    const stepCards = Array.from(document.querySelectorAll(".step-card[data-step-idx]"));

    const setStepActive = (idx) => {
      this.stepIdx = idx;
      stepCards.forEach((c, i) => c.classList.toggle("is-active", i === idx));
    };

    stepCards.forEach((c, i) => {
      c.addEventListener("click", () => setStepActive(i));
    });

    const stopStepTimer = () => {
      if (this.stepTimer) {
        clearInterval(this.stepTimer);
        this.stepTimer = null;
      }
    };

    const startStepTimer = () => {
      stopStepTimer();
      if (!this.stepAutoplay || this.reducedMotion) return;
      this.stepTimer = setInterval(() => {
        setStepActive((this.stepIdx + 1) % Math.max(stepCards.length, 1));
      }, 4000);
    };

    if (stepAutoBtn) {
      if (this.reducedMotion) {
        stepAutoBtn.disabled = true;
        stepAutoBtn.textContent = "Autoplay disabled (reduced motion)";
      } else {
        stepAutoBtn.addEventListener("click", () => {
          this.stepAutoplay = !this.stepAutoplay;
          stepAutoBtn.setAttribute("aria-pressed", String(this.stepAutoplay));
          stepAutoBtn.textContent = `Autoplay steps: ${this.stepAutoplay ? "On" : "Off"}`;
          if (this.stepAutoplay) startStepTimer();
          else stopStepTimer();
        });
      }
    }
    stepsList?.addEventListener("mouseenter", stopStepTimer);
    stepsList?.addEventListener("focusin", stopStepTimer);
    stepsList?.addEventListener("mouseleave", () => {
      if (this.stepAutoplay) startStepTimer();
    });
    stepsList?.addEventListener("focusout", () => {
      if (this.stepAutoplay) startStepTimer();
    });

    // Mobile lazy load button
    document.getElementById("mobile-load-graph-btn")?.addEventListener("click", async () => {
      await this.ensureEngine(true);
    });

    // Ask form & example prompts
    document.getElementById("ask-form")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const q = document.getElementById("ask-input")?.value.trim();
      if (q) this.runAskQuery(q);
    });
    document.querySelectorAll(".example-btn[data-example]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const input = document.getElementById("ask-input");
        if (input) input.value = btn.dataset.example;
        this.runAskQuery(btn.dataset.example);
      });
    });
    document.getElementById("ask-close-btn")?.addEventListener("click", () => {
      document.getElementById("ask-answer-panel").hidden = true;
      this.engine?.resetView();
    });

    // Search, List View toggle, Reset view, Inspector drawer
    const searchInput = document.getElementById("node-search");
    searchInput?.addEventListener("input", () => {
      this.searchQuery = searchInput.value.trim().toLowerCase();
      this.applySearch();
    });
    searchInput?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && this.searchQuery) {
        const first = (this.data?.nodes || []).find((n) => this._nodeMatchesFilter(n));
        if (first) this.focusSingleNoteInMap(first.id);
      }
    });

    document.getElementById("toggle-list-view-btn")?.addEventListener("click", () => {
      this.toggleListView();
    });
    document.getElementById("reset-graph-btn")?.addEventListener("click", () => {
      this.resetAllMapState();
    });

    document.getElementById("drawer-close-btn")?.addEventListener("click", () => {
      this.closeInspector();
    });
    document.getElementById("drawer-expand-btn")?.addEventListener("click", () => {
      const dr = document.getElementById("inspector-drawer");
      dr?.classList.toggle("is-expanded");
    });

    // Keyboard shortcuts: Cmd+K or / focuses search; Escape resets view / closes drawer
    window.addEventListener("keydown", (e) => {
      const activeTag = document.activeElement?.tagName;
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        searchInput?.focus();
      } else if (e.key === "/" && activeTag !== "INPUT" && activeTag !== "TEXTAREA") {
        e.preventDefault();
        searchInput?.focus();
      } else if (e.key === "Escape") {
        const dr = document.getElementById("inspector-drawer");
        if (dr?.classList.contains("is-open")) {
          this.closeInspector();
        } else {
          this.engine?.resetView();
        }
      }
    });

    // Builders CLI tabs + Copy
    document.querySelectorAll(".term-tab[data-term]").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".term-tab").forEach((t) => t.setAttribute("aria-selected", "false"));
        tab.setAttribute("aria-selected", "true");
        const pre = document.getElementById("terminal-output");
        if (pre) pre.textContent = CLI_SNIPPETS[tab.dataset.term] || CLI_SNIPPETS.auto;
      });
    });
    const copyBtn = document.getElementById("copy-cli-btn");
    copyBtn?.addEventListener("click", async () => {
      const txt = document.getElementById("terminal-output")?.textContent || "";
      try {
        await navigator.clipboard.writeText(txt);
        copyBtn.textContent = "Copied";
        setTimeout(() => {
          copyBtn.textContent = "Copy";
        }, 1400);
      } catch {
        copyBtn.textContent = "Copy failed";
      }
    });
  }

  _initProofCounterAnimation() {
    const ids = ["stat-notes-val", "stat-links-val", "stat-reels-val"];
    const els = ids.map((id) => document.getElementById(id)).filter(Boolean);
    if (this.reducedMotion || !("IntersectionObserver" in window)) return;

    const animate85To100 = (el) => {
      const target = Number(el.dataset.target || el.textContent);
      if (!Number.isFinite(target) || target <= 0) return;
      const startVal = Math.max(1, Math.floor(target * 0.85));
      const startMs = performance.now();
      const dur = 600;
      const step = (now) => {
        const p = Math.min(1, (now - startMs) / dur);
        const eased = 1 - Math.pow(1 - p, 3);
        el.textContent = String(Math.round(startVal + (target - startVal) * eased));
        if (p < 1) requestAnimationFrame(step);
        else el.textContent = String(target);
      };
      requestAnimationFrame(step);
    };

    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          els.forEach(animate85To100);
          io.disconnect();
        }
      },
      { threshold: 0.25 }
    );
    const strip = document.querySelector(".proof-section");
    if (strip) io.observe(strip);
  }

  _initScrollReveals() {
    const items = document.querySelectorAll(".reveal");
    if (this.reducedMotion || !("IntersectionObserver" in window)) {
      items.forEach((el) => el.classList.add("is-visible"));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.15 }
    );
    items.forEach((el) => io.observe(el));
  }

  setupLazyGraphTrigger() {
    if (window.innerWidth <= 768) {
      // Mobile stays lightweight until explicit tap
      return;
    }
    const mapSection = document.getElementById("knowledge-map");
    if (!mapSection || !("IntersectionObserver" in window)) {
      this.ensureEngine();
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          io.disconnect();
          this.ensureEngine();
        }
      },
      { rootMargin: "320px 0px" }
    );
    io.observe(mapSection);
  }

  async ensureEngine(forceOnMobile = false) {
    if (this.engine) return this.engine;
    if (!this.data) return null;

    const mobileGate = document.getElementById("mobile-graph-gate");
    const isMobile = window.innerWidth <= 768;
    if (isMobile && forceOnMobile && mobileGate) {
      mobileGate.hidden = true;
    } else if (isMobile && !forceOnMobile) {
      return null;
    } else if (mobileGate) {
      mobileGate.hidden = true;
    }

    if (!this.enginePromise) {
      this.enginePromise = (async () => {
        const mod = await import("./neural-engine.js");
        const viewport = document.getElementById("neural-viewport");
        if (!viewport) return null;
        this.engine = new mod.NeuralEngine(
          viewport,
          this.data,
          {
            onSelectNode: (node) => this.openNodeInspector(node),
            onHoverNode: (node, pos) => this.updateTooltip(node, pos),
          },
          { isMobile, reducedMotion: this.reducedMotion }
        );
        return this.engine;
      })();
    }
    return this.enginePromise;
  }

  updateTooltip(node, pos) {
    const tip = document.getElementById("graph-tooltip");
    const tTitle = document.getElementById("tooltip-title");
    const tMeta = document.getElementById("tooltip-meta");
    if (!tip || !tTitle || !tMeta) return;

    if (!node || !pos) {
      tip.hidden = true;
      return;
    }
    tTitle.textContent = node.title;
    tMeta.textContent = `${node.clusterLabel} · ${node.connections || 0} links`;
    tip.style.left = `${Math.min(pos.x + 14, (document.getElementById("map-stage-wrap")?.clientWidth || 600) - 270)}px`;
    tip.style.top = `${Math.max(12, pos.y - 12)}px`;
    tip.hidden = false;
  }

  buildClusterFilters() {
    const wrap = document.getElementById("cluster-filters");
    if (!wrap || !this.data?.clusters) return;
    clearEl(wrap);

    const makeChip = (key, label, colorHex, pressed) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cluster-chip";
      btn.dataset.cluster = key;
      btn.setAttribute("aria-pressed", String(pressed));

      const sw = document.createElement("span");
      sw.className = "cluster-swatch";
      sw.style.background = colorHex;
      btn.appendChild(sw);
      btn.appendChild(document.createTextNode(label));

      btn.addEventListener("click", async () => {
        this.activeCluster = key;
        wrap.querySelectorAll(".cluster-chip").forEach((c) => c.setAttribute("aria-pressed", "false"));
        btn.setAttribute("aria-pressed", "true");
        const eng = await this.ensureEngine(false);
        eng?.setClusterFilter(key);
        this.renderListView();
      });
      wrap.appendChild(btn);
    };

    makeChip("all", "All notes", "#F1F5F9", true);
    Object.entries(this.data.clusters).forEach(([k, info]) => {
      const count = this.data.counts?.[k] || 0;
      if (count > 0) makeChip(k, `${info.label} (${count})`, info.color, false);
    });
  }

  _nodeMatchesFilter(n) {
    const clusterOk = this.activeCluster === "all" || n.cluster === this.activeCluster;
    if (!clusterOk) return false;
    if (!this.searchQuery) return true;
    return `${n.title} ${n.id} ${n.summary}`.toLowerCase().includes(this.searchQuery);
  }

  applySearch() {
    const matches = new Set(
      (this.data?.nodes || []).filter((n) => this._nodeMatchesFilter(n)).map((n) => n.id)
    );
    this.engine?.setSearchMatches(this.searchQuery ? matches : null);
    this.renderListView();
  }

  renderListView() {
    const ul = document.getElementById("note-list-ul");
    if (!ul || !this.data?.nodes) return;
    clearEl(ul);

    const items = this.data.nodes.filter((n) => this._nodeMatchesFilter(n));
    items.forEach((n) => {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "note-list-btn";

      const top = document.createElement("div");
      top.style.display = "flex";
      top.style.alignItems = "center";
      top.style.justifyContent = "space-between";
      top.style.gap = "8px";

      const title = document.createElement("strong");
      title.textContent = n.title;
      title.style.fontSize = "15px";

      const badge = document.createElement("span");
      badge.className = "badge";
      badge.textContent = n.clusterLabel;
      badge.style.color = CLUSTER_CSS_COLORS[n.cluster] || "#F1F5F9";
      badge.style.background = "rgba(255,255,255,0.06)";

      top.appendChild(title);
      top.appendChild(badge);

      const meta = document.createElement("div");
      meta.className = "mono";
      meta.style.fontSize = "12px";
      meta.style.color = "var(--text-secondary)";
      meta.textContent = `${n.id} · ${n.connections || 0} links`;

      btn.appendChild(top);
      btn.appendChild(meta);
      btn.addEventListener("click", () => this.focusSingleNoteInMap(n.id));
      li.appendChild(btn);
      ul.appendChild(li);
    });
  }

  toggleListView() {
    this.isListView = !this.isListView;
    const btn = document.getElementById("toggle-list-view-btn");
    const stage = document.getElementById("map-stage-wrap");
    const list = document.getElementById("list-view-panel");
    btn?.setAttribute("aria-pressed", String(this.isListView));
    if (btn) btn.textContent = this.isListView ? "3D map view" : "List view";
    if (stage) stage.hidden = this.isListView;
    if (list) list.hidden = !this.isListView;
  }

  async highlightNotesInMap(noteIds, headingLabel) {
    document.getElementById("knowledge-map")?.scrollIntoView({
      behavior: this.reducedMotion ? "auto" : "smooth",
    });
    const eng = await this.ensureEngine(true);
    if (this.isListView) this.toggleListView();
    eng?.highlightCitedNodes(noteIds, true);

    const panel = document.getElementById("ask-answer-panel");
    const badge = document.getElementById("ask-engine-badge");
    const echo = document.getElementById("ask-query-echo");
    const body = document.getElementById("ask-answer-body");
    const chips = document.getElementById("ask-cited-chips");
    if (panel && badge && body && chips) {
      panel.hidden = false;
      badge.textContent = headingLabel || "Cited notes";
      if (echo) echo.textContent = `${noteIds.length} source notes highlighted in gold`;
      clearEl(body);
      const p = document.createElement("p");
      p.textContent =
        "The verified source notes used to construct this reel are highlighted on the 3D map. Click any note below to inspect its full text and Do-not-claim boundaries.";
      body.appendChild(p);
      clearEl(chips);
      noteIds.forEach((id) => {
        const node = this.nodeMap.get(id);
        if (!node) return;
        const b = document.createElement("button");
        b.type = "button";
        b.className = "cite-chip";
        b.textContent = node.title;
        b.addEventListener("click", () => this.focusSingleNoteInMap(node.id));
        chips.appendChild(b);
      });
    }
  }

  async focusSingleNoteInMap(nodeId) {
    const node = this.resolveWikiTarget(nodeId) || this.nodeMap.get(nodeId);
    if (!node) return;
    document.getElementById("knowledge-map")?.scrollIntoView({
      behavior: this.reducedMotion ? "auto" : "smooth",
    });
    const eng = await this.ensureEngine(true);
    if (this.isListView) this.toggleListView();
    eng?.selectAndFocusNode(node.id);
    this.openNodeInspector(node);
  }

  resetAllMapState() {
    this.activeCluster = "all";
    this.searchQuery = "";
    const s = document.getElementById("node-search");
    if (s) s.value = "";
    document.querySelectorAll("#cluster-filters .cluster-chip").forEach((c) => {
      c.setAttribute("aria-pressed", c.dataset.cluster === "all" ? "true" : "false");
    });
    this.closeInspector();
    document.getElementById("ask-answer-panel").hidden = true;
    this.engine?.resetView();
    this.renderListView();
  }

  resolveWikiTarget(ref) {
    if (!ref || !this.data?.nodes) return null;
    const clean = ref.replace(/^\.\//, "").trim().toLowerCase();
    for (const n of this.data.nodes) {
      if (n.id.toLowerCase() === clean) return n;
      if (n.id.toLowerCase() === `wiki/${clean}.md`) return n;
      if (n.id.toLowerCase().endsWith(`/${clean}`)) return n;
      if (n.id.toLowerCase().endsWith(`/${clean}.md`)) return n;
      if ((n.title || "").toLowerCase() === clean) return n;
    }
    for (const n of this.data.nodes) {
      if ((n.title || "").toLowerCase().includes(clean) && clean.length >= 4) return n;
    }
    return null;
  }

  openNodeInspector(node) {
    if (!node) return;
    const drawer = document.getElementById("inspector-drawer");
    const badge = document.getElementById("drawer-badge");
    const title = document.getElementById("drawer-title");
    const path = document.getElementById("drawer-path");
    const stats = document.getElementById("drawer-stats");
    const chipsWrap = document.getElementById("drawer-links-chips");
    const md = document.getElementById("drawer-md");

    const color = CLUSTER_CSS_COLORS[node.cluster] || "#D4A853";
    badge.textContent = node.clusterLabel || node.cluster;
    badge.style.color = color;
    badge.style.background = `${color}1F`;

    title.textContent = node.title;
    path.textContent = node.id;

    const outIds = this.outgoingMap.get(node.id) || [];
    const inIds = this.incomingMap.get(node.id) || [];
    stats.textContent = `${node.wordCount} words · ${outIds.length} outgoing · ${inIds.length} incoming`;

    clearEl(chipsWrap);
    const neighbors = [...new Set([...outIds, ...inIds])].slice(0, 8);
    neighbors.forEach((nid) => {
      const target = this.nodeMap.get(nid);
      if (!target) return;
      const b = document.createElement("button");
      b.type = "button";
      b.className = "cite-chip";
      b.textContent = target.title;
      b.addEventListener("click", () => this.focusSingleNoteInMap(target.id));
      chipsWrap.appendChild(b);
    });

    renderMarkdownSafe(md, node.content, (wikiRef) => {
      this.focusSingleNoteInMap(wikiRef);
    });

    drawer?.classList.add("is-open");
    drawer?.setAttribute("aria-hidden", "false");
  }

  closeInspector() {
    const drawer = document.getElementById("inspector-drawer");
    drawer?.classList.remove("is-open", "is-expanded");
    drawer?.setAttribute("aria-hidden", "true");
  }

  retrieveTopNotes(query, topK = 6) {
    const rawTokens = query
      .toLowerCase()
      .replace(/[^a-z0-9\s-]/g, " ")
      .split(/\s+/)
      .filter((t) => t.length >= 2);
    const expanded = new Set(rawTokens);
    rawTokens.forEach((t) => {
      (QUERY_SYNONYMS[t] || []).forEach((s) => s.split(/\s+/).forEach((x) => expanded.add(x)));
    });

    const scored = (this.data?.nodes || []).map((node) => {
      const hay = `${node.title} ${node.id} ${node.summary} ${node.content}`.toLowerCase();
      let score = 0;
      expanded.forEach((tok) => {
        if (node.title.toLowerCase().includes(tok)) score += 10;
        else if (hay.includes(tok)) score += 4;
      });
      return { node, score, snippet: node.summary };
    });

    scored.sort((a, b) => b.score - a.score);
    const picked = scored.slice(0, topK);
    ["context/about-wylth.md", "wiki/index.md"].forEach((anchor) => {
      if (!picked.some((p) => p.node.id === anchor) && this.nodeMap.has(anchor)) {
        if (picked.length >= topK) picked.pop();
        picked.push({ node: this.nodeMap.get(anchor), score: 1, snippet: this.nodeMap.get(anchor).summary });
      }
    });
    return picked;
  }

  buildLocalRagAnswer(query, matches) {
    const q = query.trim();
    const ql = q.toLowerCase();
    const crMatch = /(\d+(?:\.\d+)?)\s*(?:cr|crore)\b/i.exec(q);
    const pctMatch = /(\d+(?:\.\d+)?)\s*%/.exec(q);

    if (/aum|wylth|10,?000|fee|pricing|compare/i.test(q)) {
      const aumRupees = (crMatch ? parseFloat(crMatch[1]) : 25) * 1e7;
      const aumLabel = crMatch ? `₹${crMatch[1]} Cr` : "₹25 Cr";
      const ratePct = pctMatch ? parseFloat(pctMatch[1]) : 0.15;
      const aumFee = aumRupees * (ratePct / 100);
      const wylthFee = 10000;
      const net = aumFee - wylthFee;
      return [
        `**AUM-Linked Fee vs. Wylth Flat Pricing**`,
        `- **AUM Base:** ${aumLabel} (${formatINR(aumRupees)})`,
        `- **${ratePct}% AUM Software Fee:** ${formatINR(aumFee)} / year`,
        `- [[context/about-wylth.md|About Wylth]]: **~₹10,000 / year flat** (not AUM-linked per [[wiki/index.md|Wylth Product Wiki]])`,
        `- **Estimated Annual Software Savings:** **${formatINR(net)} / year**`,
        `Promise: *"The platform is ours. The clients are yours."*`,
      ].join("\n");
    }

    if (ql.includes("churn") || ql.includes("lamf")) {
      return [
        `**Client Churn Predictor + LAMF Retention Workflow**`,
        `- [[wiki/client-churn-predictor.md|Client Churn Predictor]]: Scores every client 0-100 to surface premature redemption risk early.`,
        `- [[wiki/white-label-multi-asset.md|LAMF & Multi-Asset Shelf]]: Distributors can offer Loans Against Mutual Funds for client liquidity so investments stay invested without promising guaranteed returns.`,
      ].join("\n");
    }

    const bullets = matches.slice(0, 4).map((m) => `- [[${m.node.id}|${m.node.title}]]: ${m.snippet}`);
    return [`**Grounded Notes Retrieved**`, ...bullets].join("\n");
  }

  async runAskQuery(query) {
    if (!this.data) return;
    const submitBtn = document.getElementById("ask-submit-btn");
    const panel = document.getElementById("ask-answer-panel");
    const badge = document.getElementById("ask-engine-badge");
    const echo = document.getElementById("ask-query-echo");
    const body = document.getElementById("ask-answer-body");
    const chips = document.getElementById("ask-cited-chips");

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = "Searching...";
    }

    const matches = this.retrieveTopNotes(query, 6);
    let answerText = "";
    let engineLabel = "Local grounded RAG";

    try {
      const resp = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          notes: matches.map((m) => ({
            id: m.node.id,
            title: m.node.title,
            content: (m.node.content || "").slice(0, 2200),
          })),
        }),
      });
      if (resp.ok) {
        const json = await resp.json();
        if (json.answer) {
          answerText = json.answer;
          engineLabel = json.engineLabel || "Groq RAG via /api/ask";
        }
      }
    } catch {
      // Offline / static localhost preview falls back cleanly to local grounded synthesis
    }

    if (!answerText) {
      answerText = this.buildLocalRagAnswer(query, matches);
    }

    // Collect cited node IDs from answer [[...]] + retrieved notes
    const citedSet = new Map();
    const citeRe = /\[\[([^\]]+)\]\]/g;
    let m;
    while ((m = citeRe.exec(answerText)) !== null) {
      const tgt = this.resolveWikiTarget(m[1].split("|")[0]);
      if (tgt && !citedSet.has(tgt.id)) citedSet.set(tgt.id, tgt);
    }
    matches.forEach((item) => {
      if (item.node && !citedSet.has(item.node.id)) citedSet.set(item.node.id, item.node);
    });
    const citedNodes = Array.from(citedSet.values()).slice(0, 6);

    if (panel && badge && body && chips) {
      panel.hidden = false;
      badge.textContent = engineLabel;
      if (echo) echo.textContent = `Query: "${query}"`;
      renderMarkdownSafe(body, answerText, (ref) => this.focusSingleNoteInMap(ref));

      clearEl(chips);
      citedNodes.forEach((cn) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "cite-chip";
        b.textContent = `${cn.title}`;
        b.addEventListener("click", () => this.focusSingleNoteInMap(cn.id));
        chips.appendChild(b);
      });
    }

    const eng = await this.ensureEngine(true);
    if (this.isListView) this.toggleListView();
    eng?.highlightCitedNodes(
      citedNodes.map((n) => n.id),
      true
    );

    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.textContent = "Ask";
    }
  }
}

window.addEventListener("DOMContentLoaded", () => {
  new MidnightBrainController();
});
