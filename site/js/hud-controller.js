import {
  NeuralEngine,
  CLUSTER_COLORS,
  CLUSTER_CSS_COLORS,
} from "./neural-engine.js";

const TRACE_DEFINITIONS = {
  TRACE_01: {
    label: "REEL PIPELINE",
    mode: "sequential",
    color: 0x00f0ff,
    steps: [
      { id: "CLAUDE.md", note: "Boot control plane & routing map" },
      { id: "context/about-wylth.md", note: "Load Wylth flat ₹10,000/yr & CTA truth" },
      { id: "wiki/index.md", note: "Verify grounded product wiki index" },
      { id: ".agents/skills/kallaway-hooks/SKILL.md", note: "Lock 3 aligned Kallaway hooks (Beat 1)" },
      { id: ".agents/skills/wylth-reel-script/SKILL.md", note: "Draft 8-beat storyboard (94 words)" },
      { id: ".agents/skills/reel-qa-audit/SKILL.md", note: "Pass 100% grounding & length QA gate" },
      { id: ".agents/skills/saas-explainer-video/SKILL.md", note: "Bind Apple-style Remotion + WordBoundary sync" },
      { id: "outputs/reel-final.md", note: "Commit final storyboard -> outputs/wylth-reel.mp4" },
    ],
  },
  TRACE_02: {
    label: "ZERO-HALLUCINATION GUARD",
    mode: "wave",
    color: 0x38bdf8,
    steps: [
      { id: "wiki/index.md", note: "Activate canonical feature graph shield" },
      { id: "wiki/place-order-2.md", note: "Enforce BSE/NSE/MFU cart + LTCG/STCG bounds" },
      { id: "wiki/client-churn-predictor.md", note: "Lock 0-100 churn score claim boundary" },
      { id: "wiki/research-360.md", note: "Lock 12,000+ scheme screener claims" },
      { id: "wiki/white-label-multi-asset.md", note: "Lock LAMF & multi-asset shelf constraints" },
      { id: ".agents/skills/reel-qa-audit/SKILL.md", note: "Reject ungrounded numbers & guaranteed returns" },
    ],
  },
  TRACE_03: {
    label: "BIKE METHOD LOOP",
    mode: "sequential",
    color: 0xffb020,
    steps: [
      { id: "prompts/prompt-log.md", note: "Capture user critique & frame-audit diff" },
      { id: ".agents/skills/wylth-reel-script/SKILL.md", note: "Refine split-screen + 1:1 hook alignment rule" },
      { id: ".agents/skills/saas-explainer-video/SKILL.md", note: "Encode per-beat TTS sync + phonetic map" },
      { id: ".agents/skills/wylth-asset-harvester/SKILL.md", note: "Replace invented mockups with wylth.com captures" },
    ],
  },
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
  sync: ["wordboundary", "timeline", "cue", "edge-tts"],
  four: ["context", "wiki", "skills", "cadence", "architecture", "agents"],
  cs: ["context", "wiki", "skills", "cadence", "architecture"],
  architecture: ["four", "context", "wiki", "skills", "claude.md", "agents.md"],
};

const PIPELINE_STAGES = [
  {
    badge: "STAGE 01 // PORTABLE SETUP (setup.py & /setup)",
    cluster: "control",
    clusterLabel: "CONTROL PLANE",
    desc: "Checks Python, Node.js, FFmpeg, Playwright, and HyperFrames CLI; writes git-ignored brain.config.json & .env; and locks AGENTS.md <-> CLAUDE.md SHA-256 parity.",
    files: "setup.py, brain.config.example.json, AGENTS.md, CLAUDE.md",
    inputs: "Host runtimes, chosen operations & optional Groq/Gemini key",
    outputs: "brain.config.json + synced ACTIVE_RUNTIME_CONFIG",
  },
  {
    badge: "STAGE 02 // TOPIC TRIGGER (start.py & /start)",
    cluster: "skills",
    clusterLabel: "AGENT SKILLS",
    desc: "Accepts any single MFD topic via interactive launcher or --topic CLI and dispatches execution to ReelEngine (with SMTP MailAgent & Vapi VoiceAgent slots ready).",
    files: "start.py, modules/reel_engine.py, modules/mail_agent.py, modules/voice_agent.py",
    inputs: "Topic prompt + brain.config.json active settings",
    outputs: "Routed operation -> ReelEngine / MailAgent / VoiceAgent",
  },
  {
    badge: "STAGE 03 // GROUNDED WIKI GUARD (wiki/ + context/)",
    cluster: "wiki",
    clusterLabel: "GROUNDED WIKI",
    desc: "Scores interconnected Wylth [[wikilink]] notes, retrieves verified Script-safe claims, and enforces every Do-not-claim exclusion against unverified pricing or return promises.",
    files: "context/*.md, wiki/index.md, wiki/place-order-2.md, wiki/client-churn-predictor.md, wiki/research-360.md, wiki/white-label-multi-asset.md",
    inputs: "Topic keywords + Wylth domain corpus",
    outputs: "Top-6 grounded notes + explicit exclusion boundaries",
  },
  {
    badge: "STAGE 04 // KALLAWAY 3-HOOK + WORD-BOUNDARY SYNC",
    cluster: "references",
    clusterLabel: "HOOK CRAFT",
    desc: "Aligns Visual, Spoken (<=12w), and Title (<=6w) hooks, blocks bad renders via a 5-check deterministic QA gate, and synthesizes concurrent Edge-TTS word timestamps.",
    files: "references/kallaway-3-hooks-framework.md, scripts/auto_produce_reel.py, scripts/generate_hyperframes_timings.py",
    inputs: "8-beat storyboard + en-IN-PrabhatNeural speech + TTS_PHONETIC_MAP",
    outputs: "QA PASS report + word-locked work/timings.json (-16 LUFS)",
  },
  {
    badge: "STAGE 05 // 30FPS RENDER & 3D BRAIN SYNC",
    cluster: "outputs",
    clusterLabel: "OUTPUTS & LOGS",
    desc: "Binds 8 safe-zone GSAP layout templates & harvested wylth.com screenshots to word cues, renders 1080x1920 @ 30fps via HyperFrames/Remotion, and recompiles site/brain-data.json.",
    files: "scripts/build_hyperframes_reel.py, scripts/run_reel_pipeline.py, scripts/build_brain_site.py",
    inputs: "work/timings.json + wylth-assets/*.png + SFX WAVs",
    outputs: "Export/<slug>.mp4 (verified via ffprobe) + live 3D Brain node",
  },
];

const TERMINAL_SCRIPTS = {
  setup: {
    caption: "wylth-second-brain — python setup.py",
    lines: [
      "$ python setup.py",
      "",
      "=== WYLTH AI OS // ENVIRONMENT CHECK ===",
      "  Python 3.10+   : PASS (3.12.10)",
      "  Node.js        : PASS (v24.19.0)",
      "  FFmpeg         : PASS (9.0.2-full_build)",
      "  HyperFrames CLI: PASS (0.10.29)",
      "  Py Packages    : edge-tts, playwright, Pillow, openai-whisper [PASS]",
      "",
      "[STEP 1] Operations [default: 1,4] -> reel_generator, neural_brain_ui",
      "[STEP 2] Style Mode -> pretrained (viral-reel-scaler + master-style-sheet.md)",
      "[STEP 3] Visual Engine -> hyperframes_30fps",
      "[STEP 4] Optional LLM Key -> saved strictly to git-ignored .env",
      "",
      "Setup complete. Run `python start.py` or `/start` to launch your AI OS.",
    ],
  },
  start: {
    caption: "wylth-second-brain — python start.py",
    lines: [
      '$ python start.py --topic "How Wylth simplifies MFD operations"',
      "",
      "[ReelEngine] Style: pretrained | Engine: hyperframes_30fps",
      "--- Step 1: Grounded Wiki Retrieval ---",
      "  + wiki/white-label-multi-asset.md (score=16)",
      "  + wiki/place-order-2.md + wiki/client-churn-predictor.md + wiki/research-360.md",
      "--- Step 3: Deterministic QA Gate ---",
      "  [PASS] Spoken Word Count (85-110): 97 words across 8 beats",
      "  [PASS] Kallaway 3-Hook Alignment: Title='5 Messy Tools -> 1 AI' (6/6w)",
      "  [PASS] Zero Corporate Buzzwords & Do-Not-Claim Clean",
      "--- Step 5: Concurrent Edge-TTS + HyperFrames 30fps Render ---",
      "  [COMPLETE] Rendered Export/wylth-beat-big-firms.mp4 (1080x1920, 39.37s)",
      "  [SYNC] Updated site/brain-data.json (50 neurons, 358 synapses)",
    ],
  },
  claude: {
    caption: "claude-code / antigravity — /start",
    lines: [
      "$ claude /start",
      "",
      "> Loaded CLAUDE.md (SHA-256 mirror of AGENTS.md)",
      "> Loaded .claude/commands/start.md + .claude/skills/viral-reel-scaler/SKILL.md",
      "> Grounding against wiki/index.md & references/kallaway-3-hooks-framework.md...",
      "> Applying Bike Method rules: split-screen proof, 1:1 Hook match, phonetic TTS map",
      "> Executing scripts/auto_produce_reel.py --sync-brain...",
      "  - hyperframes lint: 0 errors, 0 warnings",
      "  - snapshot PNGs verified (safe margin top>=220px, bottom>=260px)",
      "  - ffprobe verified: 1080x1920 @ 30fps, aac 48kHz stereo",
      "> Logged iteration to prompts/prompt-log.md. Ready for review.",
    ],
  },
};

function formatINR(num) {
  return "\u20B9" + Math.round(num).toLocaleString("en-IN");
}

/**
 * Recursive-descent safe arithmetic evaluator (+ - * / ( )) without eval().
 */
function evalSafeArithmetic(exprRaw) {
  const cleaned = exprRaw.replace(/,/g, "").replace(/₹/g, "").trim();
  if (!/^[\d\s+\-*/().]+$/.test(cleaned)) return null;
  let pos = 0;

  const peek = () => cleaned[pos];
  const skipWs = () => {
    while (pos < cleaned.length && /\s/.test(cleaned[pos])) pos++;
  };

  function parseFactor() {
    skipWs();
    if (peek() === "(") {
      pos++;
      const v = parseExpr();
      skipWs();
      if (peek() === ")") pos++;
      return v;
    }
    let sign = 1;
    if (peek() === "-") {
      sign = -1;
      pos++;
      skipWs();
    }
    const start = pos;
    while (pos < cleaned.length && /[\d.]/.test(cleaned[pos])) pos++;
    if (pos === start) return NaN;
    return sign * parseFloat(cleaned.slice(start, pos));
  }

  function parseTerm() {
    let val = parseFactor();
    while (true) {
      skipWs();
      const op = peek();
      if (op === "*" || op === "/") {
        pos++;
        const rhs = parseFactor();
        val = op === "*" ? val * rhs : rhs === 0 ? NaN : val / rhs;
      } else break;
    }
    return val;
  }

  function parseExpr() {
    let val = parseTerm();
    while (true) {
      skipWs();
      const op = peek();
      if (op === "+" || op === "-") {
        pos++;
        const rhs = parseTerm();
        val = op === "+" ? val + rhs : val - rhs;
      } else break;
    }
    return val;
  }

  const out = parseExpr();
  skipWs();
  return Number.isFinite(out) && pos === cleaned.length ? out : null;
}

function clearEl(el) {
  while (el.firstChild) el.removeChild(el.firstChild);
}

/**
 * Pure DOM DocumentFragment Markdown renderer.
 * Never assigns untrusted Markdown strings to innerHTML.
 */
function appendInlineFormatted(parent, text, onWikiClick) {
  // Match inline code, bold, italic, markdown link, or [[wikilink]]
  const tokenRe =
    /(`[^`]+`|\[\[[^\]]+\]\]|\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\([^)]+\))/g;
  let lastIdx = 0;
  let match;

  while ((match = tokenRe.exec(text)) !== null) {
    if (match.index > lastIdx) {
      parent.appendChild(document.createTextNode(text.slice(lastIdx, match.index)));
    }
    const tok = match[0];
    if (tok.startsWith("`") && tok.endsWith("`")) {
      const code = document.createElement("code");
      code.textContent = tok.slice(1, -1);
      parent.appendChild(code);
    } else if (tok.startsWith("[[") && tok.endsWith("]]")) {
      const inner = tok.slice(2, -2).split("|")[0].trim();
      const pill = document.createElement("button");
      pill.type = "button";
      pill.className = "wikilink-pill";
      pill.textContent = `[[${inner}]]`;
      pill.addEventListener("click", () => {
        if (onWikiClick) onWikiClick(inner);
      });
      parent.appendChild(pill);
    } else if (tok.startsWith("**") && tok.endsWith("**")) {
      const strong = document.createElement("strong");
      strong.textContent = tok.slice(2, -2);
      parent.appendChild(strong);
    } else if (tok.startsWith("*") && tok.endsWith("*")) {
      const em = document.createElement("em");
      em.textContent = tok.slice(1, -1);
      parent.appendChild(em);
    } else if (tok.startsWith("[")) {
      const linkMatch = /^\[([^\]]+)\]\(([^)]+)\)$/.exec(tok);
      if (linkMatch) {
        const [, label, href] = linkMatch;
        if (/^(https?:|mailto:)/i.test(href)) {
          const a = document.createElement("a");
          a.href = href;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
          a.style.color = "var(--teal)";
          a.textContent = label;
          parent.appendChild(a);
        } else {
          const span = document.createElement("span");
          span.className = "wikilink-pill";
          span.textContent = label;
          span.addEventListener("click", () => {
            if (onWikiClick) onWikiClick(href);
          });
          parent.appendChild(span);
        }
      } else {
        parent.appendChild(document.createTextNode(tok));
      }
    }
    lastIdx = tokenRe.lastIndex;
  }

  if (lastIdx < text.length) {
    parent.appendChild(document.createTextNode(text.slice(lastIdx)));
  }
}

function renderMarkdownSafe(container, rawText, onWikiClick) {
  clearEl(container);
  const frag = document.createDocumentFragment();
  const lines = (rawText || "").replace(/\r\n/g, "\n").split("\n");

  let i = 0;
  // Skip YAML frontmatter visually or show compactly
  if (lines[0] === "---") {
    let end = -1;
    for (let j = 1; j < lines.length && j < 30; j++) {
      if (lines[j].trim() === "---") {
        end = j;
        break;
      }
    }
    if (end > 0) {
      const pre = document.createElement("pre");
      const code = document.createElement("code");
      code.textContent = lines.slice(1, end).join("\n");
      pre.appendChild(code);
      frag.appendChild(pre);
      i = end + 1;
    }
  }

  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i++;
      continue;
    }

    // Fenced code block
    if (trimmed.startsWith("```")) {
      const codeLines = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith("```")) {
        codeLines.push(lines[i]);
        i++;
      }
      i++; // skip closing ```
      const pre = document.createElement("pre");
      const code = document.createElement("code");
      code.textContent = codeLines.join("\n");
      pre.appendChild(code);
      frag.appendChild(pre);
      continue;
    }

    // Horizontal rule
    if (/^(-{3,}|\*{3,})$/.test(trimmed)) {
      const hr = document.createElement("hr");
      hr.style.border = "0";
      hr.style.borderTop = "1px solid var(--border-subtle)";
      hr.style.margin = "12px 0";
      frag.appendChild(hr);
      i++;
      continue;
    }

    // Headings
    const hMatch = /^(#{1,3})\s+(.*)$/.exec(trimmed);
    if (hMatch) {
      const level = hMatch[1].length;
      const h = document.createElement(`h${level}`);
      appendInlineFormatted(h, hMatch[2], onWikiClick);
      frag.appendChild(h);
      i++;
      continue;
    }

    // Blockquote
    if (trimmed.startsWith(">")) {
      const bq = document.createElement("blockquote");
      const quoteText = [];
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        quoteText.push(lines[i].trim().replace(/^>\s?/, ""));
        i++;
      }
      appendInlineFormatted(bq, quoteText.join(" "), onWikiClick);
      frag.appendChild(bq);
      continue;
    }

    // Markdown table
    if (
      trimmed.startsWith("|") &&
      i + 1 < lines.length &&
      /^\|[\s:|-]+\|?$/.test(lines[i + 1].trim())
    ) {
      const parseCells = (row) =>
        row
          .trim()
          .replace(/^\|/, "")
          .replace(/\|$/, "")
          .split("|")
          .map((c) => c.trim());

      const headers = parseCells(lines[i]);
      i += 2; // skip header + separator

      const table = document.createElement("table");
      const thead = document.createElement("thead");
      const htr = document.createElement("tr");
      for (const hCell of headers) {
        const th = document.createElement("th");
        appendInlineFormatted(th, hCell, onWikiClick);
        htr.appendChild(th);
      }
      thead.appendChild(htr);
      table.appendChild(thead);

      const tbody = document.createElement("tbody");
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        const rowCells = parseCells(lines[i]);
        const tr = document.createElement("tr");
        headers.forEach((_, idx) => {
          const td = document.createElement("td");
          appendInlineFormatted(td, rowCells[idx] || "", onWikiClick);
          tr.appendChild(td);
        });
        tbody.appendChild(tr);
        i++;
      }
      table.appendChild(tbody);
      frag.appendChild(table);
      continue;
    }

    // Unordered / Ordered lists
    if (/^[-*+]\s+/.test(trimmed) || /^\d+\.\s+/.test(trimmed)) {
      const isOrdered = /^\d+\.\s+/.test(trimmed);
      const list = document.createElement(isOrdered ? "ol" : "ul");
      while (
        i < lines.length &&
        (/^[-*+]\s+/.test(lines[i].trim()) || /^\d+\.\s+/.test(lines[i].trim()))
      ) {
        const li = document.createElement("li");
        const itemText = lines[i]
          .trim()
          .replace(/^[-*+]\s+/, "")
          .replace(/^\d+\.\s+/, "");
        appendInlineFormatted(li, itemText, onWikiClick);
        list.appendChild(li);
        i++;
      }
      frag.appendChild(list);
      continue;
    }

    // Paragraph
    const pLines = [];
    while (
      i < lines.length &&
      lines[i].trim() &&
      !lines[i].trim().startsWith("#") &&
      !lines[i].trim().startsWith("```") &&
      !lines[i].trim().startsWith(">") &&
      !lines[i].trim().startsWith("|") &&
      !/^[-*+]\s+/.test(lines[i].trim()) &&
      !/^\d+\.\s+/.test(lines[i].trim())
    ) {
      pLines.push(lines[i].trim());
      i++;
    }
    const p = document.createElement("p");
    appendInlineFormatted(p, pLines.join(" "), onWikiClick);
    frag.appendChild(p);
  }

  container.appendChild(frag);
}

class HudController {
  constructor() {
    this.data = null;
    this.engine = null;
    this.nodeMap = new Map();
    this.outgoingMap = new Map();
    this.incomingMap = new Map();
    this.activeArtifactDoc = "outputs/reel-final.md";
    this.serverEngine = { configured: false, engineLabel: "LOCAL RAG ENGINE" };
    this.activeMainTab = "core";
    this.overviewAutoplay = true;
    this.overviewStageIdx = 0;
    this.overviewTimer = null;
    this.termTimer = null;
    this.init();
  }

  async init() {
    try {
      const res = await fetch("brain-data.json");
      if (!res.ok) throw new Error(`Failed to fetch brain-data.json: ${res.status}`);
      this.data = await res.json();

      for (const n of this.data.nodes) {
        this.nodeMap.set(n.id, n);
        this.outgoingMap.set(n.id, []);
        this.incomingMap.set(n.id, []);
      }

      for (const l of this.data.links) {
        const s = typeof l.source === "object" ? l.source.id : l.source;
        const t = typeof l.target === "object" ? l.target.id : l.target;
        if (this.outgoingMap.has(s) && this.nodeMap.has(t) && s !== t) {
          if (!this.outgoingMap.get(s).includes(t)) this.outgoingMap.get(s).push(t);
        }
        if (this.incomingMap.has(t) && this.nodeMap.has(s) && s !== t) {
          if (!this.incomingMap.get(t).includes(s)) this.incomingMap.get(t).push(s);
        }
      }

      const telemetry = document.getElementById("cmd-telemetry");
      if (telemetry) {
        telemetry.textContent = `${this.data.nodes.length} NEURONS • ${this.data.links.length} SYNAPSES • HDR BLOOM`;
      }

      const viewport = document.getElementById("neural-viewport");
      this.engine = new NeuralEngine(viewport, this.data, {
        onSelectNode: (node) => this.openNodeInspector(node),
      });

      this.buildClusterChips();
      this.bindControls();
      this.initOverviewExperience();
      this.initReactBitsAndLenis();
      this.detectServerAiEngine();
      this.populateTheater();
      this.switchMainTab("core");
    } catch (err) {
      console.error("Neural OS boot failure:", err);
      const telemetry = document.getElementById("cmd-telemetry");
      if (telemetry) telemetry.textContent = `BOOT ERROR: ${err.message}`;
    }
  }

  resolveWikiTarget(ref) {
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

  buildClusterChips() {
    const wrap = document.getElementById("cluster-filters");
    if (!wrap) return;
    clearEl(wrap);

    const makeChip = (key, label, colorHex, pressed) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cluster-chip";
      btn.dataset.cluster = key;
      btn.setAttribute("aria-pressed", pressed ? "true" : "false");

      const sw = document.createElement("span");
      sw.className = "swatch";
      sw.style.background = colorHex;
      btn.appendChild(sw);
      btn.appendChild(document.createTextNode(label));

      btn.addEventListener("click", () => {
        wrap.querySelectorAll(".cluster-chip").forEach((c) => c.setAttribute("aria-pressed", "false"));
        btn.setAttribute("aria-pressed", "true");
        this.engine.setClusterFilter(key);
        this.appendTraceLog(`FILTER: ${label.toUpperCase()} NEURONS ISOLATED`);
      });

      wrap.appendChild(btn);
    };

    makeChip("all", `All (${this.data.nodes.length})`, "#FFFFFF", true);
    for (const [key, meta] of Object.entries(this.data.clusters || {})) {
      const count = this.data.counts?.[key] ?? 0;
      const cssColor = CLUSTER_CSS_COLORS[key] || meta.color || "#00F0FF";
      makeChip(key, `${meta.label.split(" ")[0]} (${count})`, cssColor, false);
    }
  }

  bindControls() {
    // Primary Tabs: 00 // SYSTEM OVERVIEW, 01 // NEURAL CORE, 02 // REEL THEATER & ARTIFACTS
    const tabOverview = document.getElementById("tab-overview");
    const tabCore = document.getElementById("tab-core");
    const tabTheater = document.getElementById("tab-theater");
    const panelOverview = document.getElementById("panel-overview");
    const panelCore = document.getElementById("panel-core");
    const panelTheater = document.getElementById("panel-theater");

    this.switchMainTab = (mode, pulseCore = false) => {
      this.activeMainTab = mode;
      const isOverview = mode === "overview";
      const isCore = mode === "core";
      const isTheater = mode === "theater";

      if (tabOverview) tabOverview.setAttribute("aria-selected", isOverview ? "true" : "false");
      tabCore.setAttribute("aria-selected", isCore ? "true" : "false");
      tabTheater.setAttribute("aria-selected", isTheater ? "true" : "false");

      if (panelOverview) panelOverview.hidden = !isOverview;
      panelCore.hidden = !isCore;
      panelTheater.hidden = !isTheater;

      if (isCore) {
        if (this.engine?.controls?.target) {
          this.engine.controls.target.y = 0;
        }
        this.engine.setClusterFilter("all");
        requestAnimationFrame(() => this.engine.resize());
        if (pulseCore) {
          ["wiki/index.md", "AGENTS.md", "context/about-wylth.md"].forEach((id) => {
            if (this.nodeMap.has(id)) this.engine.triggerShockwave(id, 0x00f0ff);
          });
        }
      }
    };

    if (tabOverview) tabOverview.addEventListener("click", () => this.switchMainTab("overview"));
    tabCore.addEventListener("click", () => this.switchMainTab("core"));
    tabTheater.addEventListener("click", () => this.switchMainTab("theater"));

    const ctaCore = document.getElementById("cta-enter-core");
    const ctaReels = document.getElementById("cta-watch-reels");
    if (ctaCore) ctaCore.addEventListener("click", () => this.switchMainTab("core", true));
    if (ctaReels) ctaReels.addEventListener("click", () => this.switchMainTab("theater"));

    // 3 Layout Switcher buttons
    const layoutBtns = document.querySelectorAll(".layout-btn");
    layoutBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const mode = btn.dataset.layout;
        layoutBtns.forEach((b) => b.setAttribute("aria-pressed", b === btn ? "true" : "false"));
        this.engine.setLayout(mode);
        this.appendTraceLog(`TOPOLOGY MORPH -> ${mode} MANIFOLD`);
      });
    });

    // Trace Pipeline Simulators
    document.querySelectorAll(".trace-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        this.runTraceSimulation(btn.dataset.trace);
      });
    });

    // Orbit & Reset
    const btnOrbit = document.getElementById("btn-orbit");
    btnOrbit.addEventListener("click", () => {
      const next = btnOrbit.getAttribute("aria-pressed") !== "true";
      btnOrbit.setAttribute("aria-pressed", next ? "true" : "false");
      const spans = btnOrbit.querySelectorAll("span");
      if (spans.length >= 2) {
        spans[1].textContent = next ? "ON" : "OFF";
      } else {
        btnOrbit.textContent = next ? "ORBIT ON" : "ORBIT OFF";
      }
      this.engine.setAutoOrbit(next);
    });

    document.getElementById("btn-reset").addEventListener("click", () => {
      this.engine.resetCamera();
      this.closeInspector();
      this.appendTraceLog("CAMERA & SYNAPTIC STATE RESET");
    });

    // Inspector Close
    document.getElementById("drawer-close").addEventListener("click", () => {
      this.closeInspector();
      this.engine.clearSelection();
    });

    // Ask Second Brain Query Bar
    const askInput = document.getElementById("ask-input");
    const askBtn = document.getElementById("ask-btn");
    const runAsk = () => this.executeBrainQuery(askInput.value);

    askBtn.addEventListener("click", runAsk);
    askInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        runAsk();
      }
    });

    // Quick Demo Chips
    document.querySelectorAll(".quick-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        const q = chip.dataset.query || chip.textContent;
        askInput.value = q;
        this.executeBrainQuery(q);
      });
    });

    // "/" global shortcut focuses Ask bar
    window.addEventListener("keydown", (e) => {
      if (
        e.key === "/" &&
        document.activeElement !== askInput &&
        !panelCore.hidden
      ) {
        e.preventDefault();
        askInput.focus();
      }
    });
  }

  initOverviewExperience() {
    // 1. Animate counters using verified live brain-data.json counts
    const targets = {
      "cnt-neurons": this.data.nodes?.length ?? 50,
      "cnt-synapses": this.data.links?.length ?? 358,
      "cnt-skills": this.data.counts?.skills ?? 18,
      "cnt-engines": 3,
      "cnt-hallucinations": 0,
    };

    const startTs = performance.now();
    const durationMs = 750;
    const tickCounters = (now) => {
      const p = Math.min(1, (now - startTs) / durationMs);
      const eased = 1 - Math.pow(1 - p, 3);
      for (const [elId, targetVal] of Object.entries(targets)) {
        const el = document.getElementById(elId);
        if (el) el.textContent = String(Math.round(targetVal * eased));
      }
      if (p < 1) requestAnimationFrame(tickCounters);
    };
    requestAnimationFrame(tickCounters);

    // 2. Wire 5-stage pipeline visualizer & auto-play stepper
    const stageBtns = document.querySelectorAll(".pipe-node");
    const autoBtn = document.getElementById("btn-pipeline-autoplay");

    const activateStage = (idx, syncBackground = true) => {
      const stage = PIPELINE_STAGES[idx] || PIPELINE_STAGES[0];
      this.overviewStageIdx = idx;

      stageBtns.forEach((b, bIdx) =>
        b.setAttribute("aria-selected", bIdx === idx ? "true" : "false")
      );

      const badge = document.getElementById("st-badge");
      const clusterTag = document.getElementById("st-cluster-tag");
      const desc = document.getElementById("st-desc");
      const files = document.getElementById("st-files");
      const inputs = document.getElementById("st-inputs");
      const outputs = document.getElementById("st-outputs");

      if (badge) badge.textContent = stage.badge;
      if (clusterTag) clusterTag.textContent = `BACKGROUND 3D LAYER: ${stage.clusterLabel}`;
      if (desc) desc.textContent = stage.desc;
      if (files) files.textContent = stage.files;
      if (inputs) inputs.textContent = stage.inputs;
      if (outputs) outputs.textContent = stage.outputs;

      if (syncBackground && this.activeMainTab === "overview" && this.engine) {
        this.engine.setClusterFilter(stage.cluster);
        const matchNode = (this.data.nodes || []).find((n) => n.cluster === stage.cluster);
        if (matchNode) this.engine.triggerShockwave(matchNode.id, 0x00f0ff);
      }
    };

    stageBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = parseInt(btn.dataset.stage || "0", 10);
        this.overviewAutoplay = false;
        if (autoBtn) {
          autoBtn.setAttribute("aria-pressed", "false");
          autoBtn.textContent = "[ AUTO-PLAY FLOW: OFF ]";
        }
        activateStage(idx, true);
      });
    });

    if (autoBtn) {
      autoBtn.addEventListener("click", () => {
        this.overviewAutoplay = !this.overviewAutoplay;
        autoBtn.setAttribute("aria-pressed", this.overviewAutoplay ? "true" : "false");
        autoBtn.textContent = this.overviewAutoplay
          ? "[ AUTO-PLAY FLOW: ON ]"
          : "[ AUTO-PLAY FLOW: OFF ]";
      });
    }

    activateStage(0, false);
    if (this.overviewTimer) clearInterval(this.overviewTimer);
    this.overviewTimer = setInterval(() => {
      if (this.overviewAutoplay && this.activeMainTab === "overview") {
        activateStage((this.overviewStageIdx + 1) % PIPELINE_STAGES.length, true);
      }
    }, 4200);

    // 3. Interactive CLI & Slash-Command Terminal Simulator
    const termTabs = document.querySelectorAll(".term-tab");
    const termScreen = document.getElementById("term-screen");
    const termCaption = document.getElementById("term-caption");

    const playTerminal = (key) => {
      const spec = TERMINAL_SCRIPTS[key] || TERMINAL_SCRIPTS.setup;
      termTabs.forEach((t) =>
        t.setAttribute("aria-selected", t.dataset.term === key ? "true" : "false")
      );
      if (termCaption) termCaption.textContent = spec.caption;
      if (!termScreen) return;

      if (this.termTimer) {
        clearInterval(this.termTimer);
        this.termTimer = null;
      }
      termScreen.textContent = "";
      let idx = 0;
      const pushNext = () => {
        if (idx >= spec.lines.length) {
          clearInterval(this.termTimer);
          this.termTimer = null;
          return;
        }
        termScreen.textContent += (idx === 0 ? "" : "\n") + spec.lines[idx];
        termScreen.scrollTop = termScreen.scrollHeight;
        idx++;
      };
      // Show initial command + first lines immediately, stream remaining lines smoothly
      pushNext();
      pushNext();
      this.termTimer = setInterval(pushNext, 130);
    };

    termTabs.forEach((tab) => {
      tab.addEventListener("click", () => playTerminal(tab.dataset.term));
    });
    playTerminal("setup");
  }

  initReactBitsAndLenis() {
    // 1. Lenis smooth scroll on 00 // SYSTEM OVERVIEW and 02 // REEL THEATER & ARTIFACTS
    if (window.Lenis) {
      const overviewWrap = document.querySelector(".overview-scroll");
      const overviewContent = document.querySelector(".overview-container");
      if (overviewWrap && overviewContent) {
        try {
          this.overviewLenis = new window.Lenis({
            wrapper: overviewWrap,
            content: overviewContent,
            autoRaf: true,
            smoothWheel: true,
            lerp: 0.09,
          });
          this.overviewLenis.on("scroll", ({ progress }) => {
            if (
              this.engine &&
              this.engine.camera &&
              this.engine.controls &&
              this.activeMainTab === "overview" &&
              !this.engine.cameraFly
            ) {
              const p = Number.isFinite(progress) ? progress : 0;
              this.engine.camera.position.y = 34 - p * 22;
              this.engine.controls.target.y = -p * 8;
            }
          });
        } catch (err) {
          console.warn("Overview Lenis init skipped:", err);
        }
      }

      const theaterWrap = document.querySelector(".theater-scroll");
      const theaterContent = document.querySelector(".theater-container");
      if (theaterWrap && theaterContent) {
        try {
          this.theaterLenis = new window.Lenis({
            wrapper: theaterWrap,
            content: theaterContent,
            autoRaf: true,
            smoothWheel: true,
            lerp: 0.09,
          });
        } catch (err) {
          console.warn("Theater Lenis init skipped:", err);
        }
      }
    }

    // 2. React Bits SpotlightCard mouse-tracking radial glow on Modular AI OS & Pipeline cards
    document.querySelectorAll(".ops-card, .pipe-node").forEach((card) => {
      card.addEventListener("pointermove", (e) => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        card.style.setProperty("--spot-x", `${x.toFixed(1)}px`);
        card.style.setProperty("--spot-y", `${y.toFixed(1)}px`);
        card.style.setProperty("--spot-alpha", "1");
      });
      card.addEventListener("pointerleave", () => {
        card.style.setProperty("--spot-alpha", "0");
      });
    });

    // 3. React Bits DecryptedText scramble-on-view on section telemetry headers
    const GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*+";
    const runDecrypt = (el) => {
      if (el.dataset.rbDecryptedDone === "1") return;
      el.dataset.rbDecryptedDone = "1";
      const target = el.dataset.rbText || el.textContent || "";
      el.dataset.rbText = target;
      const len = target.length;
      if (!len) return;
      let step = 0;
      const maxSteps = 14;
      const timer = setInterval(() => {
        step++;
        if (step >= maxSteps) {
          clearInterval(timer);
          el.textContent = target;
          return;
        }
        const resolved = Math.floor((step / maxSteps) * len);
        let out = "";
        for (let i = 0; i < len; i++) {
          const ch = target.charAt(i);
          if (i < resolved || ch === " ") {
            out += ch;
          } else {
            out += GLYPHS.charAt((step * 17 + i * 31) % GLYPHS.length);
          }
        }
        el.textContent = out;
      }, 34);
    };

    const titles = document.querySelectorAll(".block-title");
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              runDecrypt(entry.target);
              io.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.2 }
      );
      titles.forEach((t) => io.observe(t));
    } else {
      titles.forEach((t) => runDecrypt(t));
    }
  }

  appendTraceLog(line) {
    const log = document.getElementById("trace-log");
    if (!log) return;
    const div = document.createElement("div");
    const ts = new Date().toTimeString().slice(0, 8);
    div.textContent = `[${ts}] ${line}`;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
  }

  runTraceSimulation(traceKey) {
    const def = TRACE_DEFINITIONS[traceKey];
    if (!def) return;
    const log = document.getElementById("trace-log");
    if (log) clearEl(log);

    this.appendTraceLog(`INIT ${traceKey} // ${def.label}`);
    const ids = def.steps.map((s) => s.id).filter((id) => this.nodeMap.has(id));
    this.engine.runSequenceTrace(ids, def.mode, def.color, (nodeId, idx) => {
      const step = def.steps[idx];
      if (step) this.appendTraceLog(`FIRE [${idx + 1}/${def.steps.length}] ${step.note}`);
    });
  }

  async detectServerAiEngine() {
    const pill = document.getElementById("ai-engine-status");
    const isLocalStatic =
      (location.hostname === "127.0.0.1" || location.hostname === "localhost") &&
      location.port !== "3000";
    if (!isLocalStatic) {
      try {
        const resp = await fetch("/api/ask", { method: "GET" });
        if (resp.ok) {
          const info = await resp.json();
          this.serverEngine = {
            configured: Boolean(info?.configured),
            engineLabel: info?.engineLabel || "LOCAL RAG ENGINE",
          };
        }
      } catch {
        this.serverEngine = { configured: false, engineLabel: "LOCAL RAG ENGINE" };
      }
    }
    if (pill) {
      pill.textContent = this.serverEngine.engineLabel;
      pill.classList.remove("is-local", "is-gemini", "is-groq");
      pill.classList.add(this.serverEngine.configured ? "is-groq" : "is-local");
    }
    return this.serverEngine;
  }

  retrieveTopNodes(rawQuery, topK = 6) {
    const rawTokens = rawQuery
      .toLowerCase()
      .split(/[^a-z0-9₹+.%/-]+/)
      .filter((t) => t.length >= 2);
    const expandedTokens = new Set(rawTokens);
    for (const tok of rawTokens) {
      const extra = QUERY_SYNONYMS[tok];
      if (extra) extra.forEach((x) => expandedTokens.add(x));
    }

    const scored = [];
    for (const node of this.data.nodes) {
      const hayTitle = (node.title || "").toLowerCase();
      const hayId = (node.id || "").toLowerCase();
      const haySummary = (node.summary || "").toLowerCase();
      const hayContent = (node.content || "").toLowerCase();

      let score = 0;
      let snippet = "";
      for (const tok of expandedTokens) {
        const isOrig = rawTokens.includes(tok);
        const weight = isOrig ? 1.0 : 0.45;
        if (hayTitle.includes(tok)) score += 9 * weight;
        if (hayId.includes(tok)) score += 7 * weight;
        if (haySummary.includes(tok)) score += 5 * weight;
        const idx = hayContent.indexOf(tok);
        if (idx !== -1) {
          score += 3 * weight;
          if (!snippet && isOrig) {
            const start = Math.max(0, hayContent.lastIndexOf("\n", idx));
            const end = hayContent.indexOf("\n", idx + tok.length);
            snippet = node.content
              .slice(start, end === -1 ? start + 210 : Math.min(end, start + 210))
              .replace(/[#|`*]/g, "")
              .trim();
          }
        }
      }
      scored.push({ node, score, snippet: snippet || node.summary });
    }

    scored.sort((a, b) => b.score - a.score);
    const maxDirectScore = scored[0]?.score || 0;
    const picked = scored.slice(0, topK);

    // Always include core grounding notes: context/about-wylth.md & wiki/index.md
    for (const anchorId of ["context/about-wylth.md", "wiki/index.md"]) {
      if (!picked.some((p) => p.node.id === anchorId)) {
        const anchorNode = this.nodeMap.get(anchorId);
        if (anchorNode) {
          if (picked.length >= topK) picked.pop();
          picked.push({ node: anchorNode, score: 1, snippet: anchorNode.summary });
        }
      }
    }
    return { picked, maxDirectScore };
  }

  buildLocalRagAnswer(query, retrieved) {
    const q = query.trim();
    const ql = q.toLowerCase();
    const lines = [];

    // 1. Check for AUM Fee vs Wylth ~₹10,000/yr comparison or Cr/Lakh fee math
    const crMatch = /(\d+(?:\.\d+)?)\s*(?:cr|crore)\b/i.exec(q);
    const lakhMatch = /(\d+(?:\.\d+)?)\s*(?:l|lac|lakh|lakhs)\b/i.exec(q);
    const pctMatch = /(\d+(?:\.\d+)?)\s*%/.exec(q);
    const isAumMath =
      /aum|wylth|10,?000|fee|pricing|compare/i.test(q) && (crMatch || lakhMatch || pctMatch || /fee|pricing/i.test(q));

    if (isAumMath) {
      const aumRupees = crMatch
        ? parseFloat(crMatch[1]) * 1e7
        : lakhMatch
        ? parseFloat(lakhMatch[1]) * 1e5
        : 25 * 1e7;
      const aumLabel = crMatch
        ? `₹${crMatch[1]} Cr`
        : lakhMatch
        ? `₹${lakhMatch[1]} Lakh`
        : "₹25 Cr";
      const ratePct = pctMatch ? parseFloat(pctMatch[1]) : 0.15;
      const aumFee = aumRupees * (ratePct / 100);
      const wylthFee = 10000;
      const netSavings = aumFee - wylthFee;
      const pctSaved = aumFee > 0 ? ((netSavings / aumFee) * 100).toFixed(1) : "0.0";

      lines.push(`**AUM Fee vs. Wylth Flat Pricing — Step-by-Step Arithmetic**`);
      lines.push(`1. **Portfolio Base:** ${aumLabel} = **${formatINR(aumRupees)}**`);
      lines.push(`2. **${ratePct}% AUM-Linked Software Fee:** ${formatINR(aumRupees)} × ${ratePct}% (${(ratePct / 100).toFixed(4)}) = **${formatINR(aumFee)} / year**`);
      lines.push(`3. **[[About Wylth (by A3 Tech)]] Pricing:** **~₹10,000 / year flat** (not AUM-linked per [[Wylth Product Wiki Index]])`);
      lines.push(`4. **Net Annual Software Savings:** ${formatINR(aumFee)} − ₹10,000 = **${formatINR(netSavings)} / year saved** (**${pctSaved}% lower** software cost)`);
      lines.push(`\nCore promise from [[About Wylth (by A3 Tech)]]: *"The platform is ours. The clients are yours."*`);
      return lines.join("\n");
    }

    // 2. Check for SIP compounding / arithmetic expressions
    const sipMatch = /₹?\s*([\d,]+)\s*(?:\/mo|monthly|sip).*?(\d+)\s*(?:yr|year|years).*?(\d+(?:\.\d+)?)\s*%/i.exec(q);
    if (sipMatch) {
      const p = parseFloat(sipMatch[1].replace(/,/g, ""));
      const yrs = parseInt(sipMatch[2], 10);
      const annRate = parseFloat(sipMatch[3]);
      const n = yrs * 12;
      const i = annRate / 12 / 100;
      const fv = p * (((Math.pow(1 + i, n) - 1) / i) * (1 + i));
      const invested = p * n;
      lines.push(`**SIP Compounding Calculation (Illustrative Arithmetic)**`);
      lines.push(`1. **Monthly SIP:** ${formatINR(p)} × ${n} months = **${formatINR(invested)}** total invested`);
      lines.push(`2. **Monthly Rate:** ${annRate}% ÷ 12 = **${(i * 100).toFixed(3)}%/mo**`);
      lines.push(`3. **Illustrative Future Value:** **${formatINR(fv)}** (wealth gain: **${formatINR(fv - invested)}**)`);
      lines.push(`\n*Note: General compounding arithmetic is outside the Wylth wiki; per [[White-Label App & Multi-Asset Shelf]], Wylth LAMF preserves compounding without promising guaranteed returns.*`);
      return lines.join("\n");
    }

    const arith = evalSafeArithmetic(q);
    if (arith !== null) {
      return `**Step-by-Step Arithmetic Result:**\n- Expression: \`${q}\` = **${arith.toLocaleString("en-IN", { maximumFractionDigits: 4 })}**\n\n*(General calculation evaluated locally; grounded Wylth platform facts live in [[Wylth Product Wiki Index]] & [[About Wylth (by A3 Tech)]].)*`;
    }

    // 3. Domain-grounded synthesizers
    if (ql.includes("churn") && (ql.includes("lamf") || ql.includes("loan"))) {
      return [
        `**How Churn Predictor + LAMF Retain Clients Together**`,
        `- **Early Warning ([[Client Churn Predictor]]):** Wylth AI scores every client **0–100** to flag likely redemptions *before* they happen, letting advisors intervene before AUM leaves.`,
        `- **Retention Tool ([[White-Label App & Multi-Asset Shelf]]):** Instead of liquidating mutual funds for short-term cash, the advisor offers **Loans Against Mutual Funds (LAMF)** so clients access liquidity *without breaking long-term compounding*.`,
        `- **Follow-Through ([[Place Order 2.0]]):** Integrated with the built-in WhatsApp/Email CRM and LTCG/STCG tax preview before executing any switch.`,
      ].join("\n");
    }

    if ((ql.includes("four cs") || ql.includes("4 cs") || ql.includes("architecture")) && this.nodeMap.has("SYSTEM-DESIGN.md")) {
      return [
        `**Four Cs + LLM Wiki Architecture Summary**`,
        `1. **Context:** Evergreen truth in [[About Wylth (by A3 Tech)]], [[Target Avatar & Pain Points: Indian MFDs, IFAs, and RIAs]], and [[Voice and Style Guide]], governed by [[Pranit's Wylth Content & AI Implementation Second Brain]].`,
        `2. **Connections (Curation / Wiki):** Interconnected Markdown notes in [[Wylth Product Wiki Index]] with explicit *Script-safe claims* and *Do not claim* hallucination guardrails.`,
        `3. **Capabilities (Skills):** Modular \`.agents/skills/\` workflows ([[kallaway-hooks]], [[wylth-reel-script]], [[reel-qa-audit]], [[wylth-asset-harvester]], video builders) evolved via the Bike Method in [[Prompt Log]].`,
        `4. **Cadence (Ship & Audit):** End-to-end QA-gated storyboards ([[Wylth Reel Storyboard — Final (V5 Conversational Polish)]]) locked to WordBoundary timestamps in [[SYSTEM-DESIGN.md]].`,
      ].join("\n");
    }

    // 4. Generic top-note extraction + outside-wiki disclaimer when match is weak
    if (retrieved.maxDirectScore < 4) {
      lines.push(`*Note: "${q}" appears outside the core Wylth Second Brain wiki. Closest grounded context:*`);
    } else {
      lines.push(`**Grounded Second Brain Synthesis:**`);
    }
    retrieved.picked.slice(0, 4).forEach((m) => {
      lines.push(`- **[[${m.node.title}]]**: ${m.snippet}`);
    });
    return lines.join("\n");
  }

  async executeBrainQuery(rawQuery) {
    const q = (rawQuery || "").trim();
    if (!q) {
      this.engine.setSearchHighlight(null, []);
      document.getElementById("query-answer-box").hidden = true;
      return;
    }

    // 1. Retrieve top 6 relevant notes (with about-wylth.md & wiki/index.md always included)
    const { picked, maxDirectScore } = this.retrieveTopNodes(q, 6);
    const idSet = new Set(picked.map((m) => m.node.id));
    const sightlines = [];
    for (let i = 0; i < picked.length - 1; i++) {
      sightlines.push([picked[i].node.id, picked[i + 1].node.id]);
    }

    // 2. Fire 3D neural sightlines, camera focus, and trace log immediately
    this.engine.setSearchHighlight(idSet, sightlines);
    this.engine.selectAndFocusNode(picked[0].node.id);
    picked.slice(1, 4).forEach((m) => this.engine.triggerShockwave(m.node.id, 0x00f0ff));

    const engineInfo = this.serverEngine || { configured: false, engineLabel: "LOCAL RAG ENGINE" };
    const primaryNames = picked.slice(0, 3).map((m) => m.node.title).join(", ");
    this.appendTraceLog(`[RAG 6/42] LOCKED (${primaryNames}) via ${engineInfo.engineLabel}`);

    const useLiveProxy = Boolean(engineInfo.configured);
    this.openNodeInspector(picked[0].node, {
      query: q,
      matches: picked,
      engineLabel: engineInfo.engineLabel,
      answerText: useLiveProxy
        ? `Synthesizing grounded response via **${engineInfo.engineLabel}**...`
        : this.buildLocalRagAnswer(q, { picked, maxDirectScore }),
      loading: useLiveProxy,
    });

    if (useLiveProxy) {
      try {
        const resp = await fetch("/api/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            query: q,
            notes: picked.map((m) => ({
              id: m.node.id,
              title: m.node.title,
              content: (m.node.content || "").slice(0, 2600),
            })),
          }),
        });
        if (!resp.ok) {
          const errJson = await resp.json().catch(() => ({}));
          throw new Error(errJson.error || `HTTP ${resp.status}`);
        }
        const result = await resp.json();
        this.openNodeInspector(picked[0].node, {
          query: q,
          matches: picked,
          engineLabel: `${result.engineLabel || engineInfo.engineLabel} • RAG 6 NOTES`,
          answerText: result.answer,
        });
        this.appendTraceLog(`[LLM] Synthesis complete (${result.answer.length} chars)`);
      } catch (err) {
        const fallback = this.buildLocalRagAnswer(q, { picked, maxDirectScore });
        this.appendTraceLog(`[LLM FALLBACK -> LOCAL RAG] ${err.message}`);
        this.openNodeInspector(picked[0].node, {
          query: q,
          matches: picked,
          engineLabel: "LOCAL RAG FALLBACK",
          answerText: fallback,
        });
      }
    }
  }

  openNodeInspector(node, queryContext = null) {
    if (!node) return;
    const drawer = document.getElementById("inspector-drawer");
    const badge = document.getElementById("drawer-badge");
    const title = document.getElementById("drawer-title");
    const path = document.getElementById("drawer-path");
    const stats = document.getElementById("drawer-stats");
    const qBox = document.getElementById("query-answer-box");
    const synOut = document.getElementById("syn-outgoing");
    const synIn = document.getElementById("syn-incoming");
    const md = document.getElementById("drawer-md");

    const color = CLUSTER_CSS_COLORS[node.cluster] || "#00F0FF";
    badge.textContent = node.clusterLabel || node.cluster.toUpperCase();
    badge.style.color = color;
    badge.style.borderColor = `${color}66`;
    badge.style.background = `${color}1A`;

    title.textContent = node.title;
    path.textContent = node.id;

    const outIds = this.outgoingMap.get(node.id) || [];
    const inIds = this.incomingMap.get(node.id) || [];
    stats.textContent = `${node.wordCount} WORDS • ${outIds.length} OUTGOING • ${inIds.length} INCOMING`;

    // Query Answer Box when triggered by Ask Second Brain (DocumentFragment safe)
    clearEl(qBox);
    if (queryContext && queryContext.matches?.length) {
      qBox.hidden = false;

      const metaBar = document.createElement("div");
      metaBar.className = "answer-meta-bar";
      const heading = document.createElement("span");
      heading.className = "answer-engine-tag";
      heading.textContent = queryContext.engineLabel || "LOCAL RAG ENGINE";
      metaBar.appendChild(heading);

      const qTag = document.createElement("span");
      qTag.style.fontFamily = "var(--mono)";
      qTag.style.fontSize = "10.5px";
      qTag.style.color = "var(--muted)";
      qTag.textContent = `QUERY: "${queryContext.query}"`;
      metaBar.appendChild(qTag);
      qBox.appendChild(metaBar);

      const answerMdWrap = document.createElement("div");
      answerMdWrap.className = "md-body";
      answerMdWrap.style.marginTop = "4px";
      answerMdWrap.style.borderTop = "none";
      answerMdWrap.style.paddingTop = "0";
      renderMarkdownSafe(answerMdWrap, queryContext.answerText || "", (wikiRef) => {
        const target = this.resolveWikiTarget(wikiRef);
        if (target) {
          this.engine.selectAndFocusNode(target.id);
          this.openNodeInspector(target);
        }
      });
      qBox.appendChild(answerMdWrap);

      // Extract cited [[nodes]] + merge with retrieved context nodes for clickable chips
      const citedMap = new Map();
      const citeRe = /\[\[([^\]]+)\]\]/g;
      let cm;
      while ((cm = citeRe.exec(queryContext.answerText || "")) !== null) {
        const target = this.resolveWikiTarget(cm[1].split("|")[0]);
        if (target && !citedMap.has(target.id)) {
          citedMap.set(target.id, target);
        }
      }
      queryContext.matches.forEach((m) => {
        if (m.node && !citedMap.has(m.node.id)) {
          citedMap.set(m.node.id, m.node);
        }
      });

      if (citedMap.size > 0) {
        const strip = document.createElement("div");
        strip.className = "cited-strip";
        const lbl = document.createElement("span");
        lbl.className = "cited-label";
        lbl.textContent = "CITED NEURONS:";
        strip.appendChild(lbl);

        Array.from(citedMap.values())
          .slice(0, 6)
          .forEach((cNode) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "cited-chip";
            btn.textContent = `[[${cNode.title || cNode.id}]]`;
            btn.addEventListener("click", () => {
              this.engine.selectAndFocusNode(cNode.id);
              this.openNodeInspector(cNode);
            });
            strip.appendChild(btn);
          });
        qBox.appendChild(strip);
      }
    } else {
      qBox.hidden = true;
    }

    const renderChips = (container, ids, incoming) => {
      clearEl(container);
      if (ids.length === 0) {
        const empty = document.createElement("span");
        empty.style.color = "var(--muted)";
        empty.style.fontSize = "11.5px";
        empty.textContent = "None";
        container.appendChild(empty);
        return;
      }
      ids.slice(0, 14).forEach((targetId) => {
        const targetNode = this.nodeMap.get(targetId);
        if (!targetNode) return;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = incoming ? "syn-chip incoming" : "syn-chip";
        const displayTitle =
          targetId === "AGENTS.md" || targetId === "CLAUDE.md"
            ? targetId
            : targetNode.title || targetId;
        btn.textContent = displayTitle;
        btn.addEventListener("click", () => {
          this.engine.selectAndFocusNode(targetId);
          this.openNodeInspector(targetNode);
        });
        container.appendChild(btn);
      });
    };

    renderChips(synOut, outIds, false);
    renderChips(synIn, inIds, true);

    renderMarkdownSafe(md, node.content, (wikiRef) => {
      const target = this.resolveWikiTarget(wikiRef);
      if (target) {
        this.engine.selectAndFocusNode(target.id);
        this.openNodeInspector(target);
      }
    });

    drawer.classList.add("open");
  }

  closeInspector() {
    document.getElementById("inspector-drawer").classList.remove("open");
    document.getElementById("query-answer-box").hidden = true;
  }

  populateTheater() {
    // 1. Four Cs Scorecard
    const csGrid = document.getElementById("four-cs-grid");
    if (csGrid) {
      clearEl(csGrid);
      (this.data.fourCs || []).forEach((item) => {
        const card = document.createElement("div");
        card.className = "cs-card";

        const key = document.createElement("div");
        key.className = "cs-key";
        key.textContent = item.key;

        const score = document.createElement("div");
        score.className = "cs-score";
        score.textContent = item.score;

        const metric = document.createElement("div");
        metric.className = "cs-metric";
        metric.textContent = item.metric;

        const detail = document.createElement("div");
        detail.className = "cs-detail";
        detail.textContent = item.detail;

        card.appendChild(key);
        card.appendChild(score);
        card.appendChild(metric);
        card.appendChild(detail);
        csGrid.appendChild(card);
      });
    }

    // 2. Video Switcher (V3 3D Spatial vs V1 Practice OS) & Specs
    const specs = document.getElementById("video-specs");
    const videoEl = document.getElementById("reel-video");
    const titleEl = document.getElementById("video-title");
    const reelTabs = document.querySelectorAll(".reel-switch-tab");
    const videos = this.data.videos?.length
      ? this.data.videos
      : this.data.video
      ? [{ id: "v1", title: "Wylth MFD Practice OS Reel (V1)", docId: "outputs/reel-final.md", ...this.data.video }]
      : [];

    const tabs = document.querySelectorAll(".artifact-tab[data-doc]");
    const artifactMd = document.getElementById("artifact-md");

    const loadDoc = (docId) => {
      const node = this.nodeMap.get(docId);
      if (!node) return;
      this.activeArtifactDoc = docId;
      tabs.forEach((t) =>
        t.setAttribute("aria-selected", t.dataset.doc === docId ? "true" : "false")
      );
      renderMarkdownSafe(artifactMd, node.content, (wikiRef) => {
        const target = this.resolveWikiTarget(wikiRef);
        if (target) {
          document.getElementById("tab-core").click();
          this.engine.selectAndFocusNode(target.id);
          this.openNodeInspector(target);
        }
      });
    };

    const selectReel = (reelId) => {
      const target = videos.find((x) => x.id === reelId) || videos[0];
      if (!target) return;
      reelTabs.forEach((t) =>
        t.setAttribute("aria-selected", t.dataset.reel === target.id ? "true" : "false")
      );
      if (videoEl) {
        if (videoEl.getAttribute("src") !== target.src) {
          videoEl.pause();
          videoEl.setAttribute("src", target.src);
          videoEl.load();
        }
        if (target.poster) videoEl.setAttribute("poster", target.poster);
      }
      if (titleEl && target.title) titleEl.textContent = target.title;
      if (specs) {
        specs.textContent = `1080x1920 • ${target.fps}fps • ${target.durationSec}s (${target.totalFrames} frames) • ${target.beatCount} Beats • ${target.voice} • ${target.sizeMb} MB`;
      }
      if (target.docId && this.nodeMap.has(target.docId)) {
        loadDoc(target.docId);
      }
    };

    reelTabs.forEach((tab) => {
      tab.addEventListener("click", () => selectReel(tab.dataset.reel));
    });

    tabs.forEach((tab) => {
      tab.addEventListener("click", () => loadDoc(tab.dataset.doc));
    });

    if (videos.length) {
      selectReel(videos[0].id);
    } else {
      loadDoc("outputs/reel-final.md");
    }
  }
}

window.addEventListener("DOMContentLoaded", () => {
  new HudController();
});
