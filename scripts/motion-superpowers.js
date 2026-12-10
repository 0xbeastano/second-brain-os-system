/**
 * Deterministic Motion Superpowers for HyperFrames (30fps Seek-Safe Runtime)
 * Combines Three.js WebGL stages, React Bits UI primitives, and Lenis UI scroll
 * under HyperFrames' determinism contract (zero timers, zero unseeded randomness,
 * zero autonomous animation loops; every frame evaluated purely from GSAP timeline seek).
 */
(function (global) {
  "use strict";

  var GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*+-/<>";

  function resolveEl(elOrSelector) {
    if (!elOrSelector) return null;
    if (typeof elOrSelector === "string") {
      return document.querySelector(elOrSelector);
    }
    return elOrSelector;
  }

  /**
   * 1. Deterministic Three.js WebGL Stage
   * Mounts an Icosahedron wireframe + emissive inner core + counter-rotating HUD halos
   * driven 100% by timeline progress inside window.__timelines.
   */
  function threeStageInit(canvasOrSelector, tl, opts) {
    var options = opts || {};
    var canvas = resolveEl(canvasOrSelector);
    if (!canvas || !tl || !global.THREE) return null;

    var THREE = global.THREE;
    var width = options.width || 1080;
    var height = options.height || 1920;
    var wireHex = options.wireColor !== undefined ? options.wireColor : 0x00f0ff;
    var coreHex = options.coreColor !== undefined ? options.coreColor : 0x2563eb;
    var haloHex = options.haloColor !== undefined ? options.haloColor : 0x38bdf8;
    var dur = typeof options.duration === "number" ? options.duration : Math.max(tl.duration(), 3.0);

    var renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: true,
        powerPreference: "high-performance",
      });
    } catch (_err) {
      return null;
    }

    renderer.setPixelRatio(1);
    renderer.setSize(width, height, false);
    renderer.setClearColor(0x000000, 0);

    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 200);
    camera.position.set(0, 0, 8.2);

    var rootGroup = new THREE.Group();
    scene.add(rootGroup);

    var haloMatA = new THREE.MeshBasicMaterial({
      color: haloHex,
      side: THREE.DoubleSide,
      wireframe: true,
      transparent: true,
      opacity: 0.13,
    });
    var haloA = new THREE.Mesh(new THREE.RingGeometry(2.65, 2.88, 48, 2), haloMatA);
    haloA.position.set(0, 3.15, -1.2);
    haloA.rotation.set(1.08, 0.24, 0);
    rootGroup.add(haloA);

    var haloMatB = new THREE.MeshBasicMaterial({
      color: wireHex,
      side: THREE.DoubleSide,
      wireframe: true,
      transparent: true,
      opacity: 0.12,
    });
    var haloB = new THREE.Mesh(new THREE.RingGeometry(2.85, 3.06, 48, 2), haloMatB);
    haloB.position.set(0, -3.15, -1.2);
    haloB.rotation.set(-1.04, -0.28, 0.18);
    rootGroup.add(haloB);

    function renderAt(progress) {
      var p = Math.max(0, Math.min(1, progress || 0));
      var tau = Math.PI * 2;
      haloA.rotation.z = p * tau * 0.45;
      haloB.rotation.z = -p * tau * 0.40;
      camera.position.z = 8.2 - p * 0.45;
      camera.lookAt(0, 0, 0);
      renderer.render(scene, camera);
    }

    renderAt(0);
    var state = { p: 0 };
    tl.to(
      state,
      {
        p: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          renderAt(state.p);
        },
      },
      0
    );

    return { renderAt: renderAt, scene: scene, camera: camera, renderer: renderer };
  }

  /**
   * 2. React Bits Signature Primitives (HTML/CSS/GSAP Seek-Safe)
   */
  function rbDecryptedText(elOrSelector, tl, atSec, opts) {
    var el = resolveEl(elOrSelector);
    if (!el || !tl) return;
    var options = opts || {};
    var targetText = el.getAttribute("data-text") || el.textContent || "";
    el.setAttribute("data-text", targetText);
    var len = targetText.length;
    if (!len) return;

    var seed = typeof options.seed === "number" ? options.seed : 42;
    var rawDur = typeof options.duration === "number" ? options.duration : 0.28;
    var rawStart = typeof atSec === "number" ? atSec : 0.03;
    var start = Math.max(0, Math.min(rawStart, 0.05));
    var dur = Math.max(0.12, Math.min(rawDur, 0.35 - start));
    var state = { p: 0 };

    function updateScramble(progress) {
      if (progress >= 0.96) {
        el.textContent = targetText;
        return;
      }
      var settled = Math.floor(progress * len);
      var stepIdx = Math.floor(progress * 14);
      var out = "";
      for (var i = 0; i < len; i++) {
        var ch = targetText.charAt(i);
        if (i < settled || ch === " " || ch === "\n") {
          out += ch;
        } else {
          var glyphIdx = (stepIdx * 17 + i * 31 + seed) % GLYPHS.length;
          out += GLYPHS.charAt(glyphIdx);
        }
      }
      el.textContent = out;
    }

    tl.to(
      state,
      {
        p: 1,
        duration: dur,
        ease: "power2.out",
        onUpdate: function () {
          updateScramble(state.p);
        },
        onComplete: function () {
          el.textContent = targetText;
        },
      },
      start
    );
  }

  function rbShinyText(elOrSelector, tl, atSec, opts) {
    var el = resolveEl(elOrSelector);
    if (!el || !tl) return;
    var options = opts || {};
    var baseCol = options.baseColor || "#FFFFFF";
    var shineCol = options.shineColor || "#E0F2FE";
    var dur = typeof options.duration === "number" ? options.duration : 0.88;
    var start = typeof atSec === "number" ? atSec : 0.16;

    el.style.backgroundImage =
      "linear-gradient(120deg, " + baseCol + " 36%, " + shineCol + " 50%, " + baseCol + " 64%)";
    el.style.backgroundSize = "240% 100%";
    el.style.webkitBackgroundClip = "text";
    el.style.backgroundClip = "text";
    el.style.color = "transparent";

    tl.fromTo(
      el,
      { backgroundPosition: "120% 0%" },
      { backgroundPosition: "-120% 0%", duration: dur, ease: "power2.inOut", immediateRender: false },
      start
    );
  }

  function rbSpotlightCard(cardOrSelector, tl, atSec, opts) {
    var card = resolveEl(cardOrSelector);
    if (!card || !tl) return;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.18;
    var dur = typeof options.duration === "number" ? options.duration : 1.05;
    var glowCol = options.color || "rgba(56, 189, 248, 0.28)";

    if (!card.style.position) card.style.position = "relative";
    card.style.overflow = "hidden";

    var beam = card.querySelector(".rb-spot-beam");
    if (!beam) {
      beam = document.createElement("div");
      beam.className = "rb-spot-beam";
      beam.setAttribute("data-layout-ignore", "");
      beam.style.position = "absolute";
      beam.style.left = "-40%";
      beam.style.top = "-30%";
      beam.style.width = "180%";
      beam.style.height = "160%";
      beam.style.pointerEvents = "none";
      beam.style.background =
        "radial-gradient(circle 280px at 35% 45%, " + glowCol + " 0%, rgba(0,0,0,0) 70%)";
      beam.style.opacity = "0";
      card.appendChild(beam);
    }

    tl.fromTo(
      beam,
      { xPercent: -35, yPercent: -15, opacity: 0 },
      {
        xPercent: 45,
        yPercent: 18,
        opacity: 0.9,
        duration: dur * 0.65,
        ease: "power2.inOut",
        immediateRender: false,
      },
      start
    ).to(
      beam,
      { opacity: 0, duration: dur * 0.35, ease: "power2.out" },
      start + dur * 0.65
    );
  }

  function rbTiltedCard(cardOrSelector, tl, atSec, opts) {
    var card = resolveEl(cardOrSelector);
    if (!card || !tl) return;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.14;
    var dur = typeof options.duration === "number" ? options.duration : 0.62;

    tl.fromTo(
      card,
      {
        transformPerspective: 1200,
        rotationX: options.fromX !== undefined ? options.fromX : 12,
        rotationY: options.fromY !== undefined ? options.fromY : -8,
        y: 34,
        opacity: 0,
      },
      {
        transformPerspective: 1200,
        rotationX: options.toX !== undefined ? options.toX : -2,
        rotationY: options.toY !== undefined ? options.toY : 3,
        y: 0,
        opacity: 1,
        duration: dur,
        ease: "power4.out",
        immediateRender: false,
      },
      start
    );
  }

  function rbAuroraBackdrop(containerOrSelector, tl, opts) {
    var container = resolveEl(containerOrSelector);
    if (!container || !tl) return;
    var options = opts || {};
    var dur = typeof options.duration === "number" ? options.duration : Math.max(tl.duration(), 3.0);

    if (!container.querySelector(".rb-aurora-a")) {
      var orbA = document.createElement("div");
      orbA.className = "rb-aurora-a";
      orbA.setAttribute("data-layout-ignore", "");
      orbA.setAttribute("data-layout-allow-overflow", "");
      orbA.style.cssText =
        "position:absolute;left:-140px;top:140px;width:620px;height:620px;border-radius:50%;" +
        "background:radial-gradient(circle, rgba(59,130,246,0.22) 0%, rgba(16,185,129,0.12) 48%, rgba(0,0,0,0) 74%);" +
        "filter:blur(48px);pointer-events:none;";

      var orbB = document.createElement("div");
      orbB.className = "rb-aurora-b";
      orbB.setAttribute("data-layout-ignore", "");
      orbB.setAttribute("data-layout-allow-overflow", "");
      orbB.style.cssText =
        "position:absolute;right:-160px;bottom:220px;width:660px;height:660px;border-radius:50%;" +
        "background:radial-gradient(circle, rgba(168,85,247,0.18) 0%, rgba(59,130,246,0.10) 50%, rgba(0,0,0,0) 74%);" +
        "filter:blur(52px);pointer-events:none;";

      container.insertBefore(orbB, container.firstChild);
      container.insertBefore(orbA, container.firstChild);

      tl.fromTo(
        orbA,
        { x: 0, y: 0, scale: 0.96 },
        { x: 90, y: -45, scale: 1.08, duration: dur, ease: "sine.inOut" },
        0
      );
      tl.fromTo(
        orbB,
        { x: 0, y: 0, scale: 1.04 },
        { x: -85, y: 40, scale: 0.94, duration: dur, ease: "sine.inOut" },
        0
      );
    }
  }

  /**
   * 3. Deterministic Lenis Smooth UI Scroll Walkthrough
   * Instantiates Lenis with autoRaf:false and binds wrapper.scrollTop + lenis.raf(ms)
   * purely to GSAP timeline progress so tall Wylth UI captures scroll smoothly and seek-safely.
   */
  function lenisScrollWalkthrough(wrapperOrSelector, tl, targetY, startSec, durSec, opts) {
    var wrapper = resolveEl(wrapperOrSelector);
    if (!wrapper || !tl) return null;
    var options = opts || {};
    var yGoal = typeof targetY === "number" ? targetY : 180;
    var start = typeof startSec === "number" ? startSec : 0.35;
    var dur = typeof durSec === "number" ? durSec : 1.6;
    var content = wrapper.firstElementChild || wrapper;
    var useTransform = options.useTransform !== false;

    var lenis = null;
    if (global.Lenis) {
      try {
        lenis = new global.Lenis({
          wrapper: wrapper,
          content: content,
          autoRaf: false,
          lerp: 0.14,
          smoothWheel: false,
        });
      } catch (_err) {
        lenis = null;
      }
    }

    var state = { y: 0 };
    tl.fromTo(
      state,
      { y: 0 },
      {
        y: yGoal,
        duration: dur,
        ease: options.ease || "power2.inOut",
        immediateRender: false,
        onUpdate: function () {
          if (useTransform && content && content !== wrapper) {
            content.style.transform = "translate3d(0," + (-state.y).toFixed(1) + "px,0)";
          } else {
            wrapper.scrollTop = state.y;
          }
          if (lenis) {
            try {
              lenis.scrollTo(state.y, { immediate: true });
              lenis.raf((start + (state.y / Math.max(Math.abs(yGoal), 1)) * dur) * 1000);
            } catch (_err2) {}
          }
        },
      },
      start
    );

    return lenis;
  }

  /**
   * 4. Live Data-Viz & Graph Primitives (100% Code-Driven, Zero Generated Images)
   * Every chart, gauge, and node-flow runs strictly via window.__timelines / window.__hfAnime.
   */
  function ensureHfAnimeList() {
    global.__hfAnime = global.__hfAnime || [];
    return global.__hfAnime;
  }

  function animateStrokePath(pathEl, tl, atSec, durSec, easeName, startFrac) {
    if (!pathEl || !tl) return 0;
    var len = 600;
    try {
      if (typeof pathEl.getTotalLength === "function") {
        len = Math.max(10, Math.ceil(pathEl.getTotalLength()));
      }
    } catch (_err) {
      len = 600;
    }
    var frac = typeof startFrac === "number" ? Math.max(0, Math.min(0.95, startFrac)) : 0;
    var initOffset = Math.round(len * (1 - frac));
    pathEl.style.strokeDasharray = String(len);
    pathEl.style.strokeDashoffset = String(initOffset);
    tl.fromTo(
      pathEl,
      { strokeDashoffset: initOffset },
      {
        strokeDashoffset: 0,
        duration: durSec || 0.95,
        ease: easeName || "power2.out",
        immediateRender: false,
      },
      atSec
    );
    return len;
  }

  // 4.1 Live SVG Dual-Curve Compounding Graph (LAMF Stay Invested vs Early Redemption)
  function animCompoundingGraph(svgOrSelector, tl, atSec, opts) {
    var svg = resolveEl(svgOrSelector);
    if (!svg || !tl) return null;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.24;
    var drawDur = typeof options.duration === "number" ? options.duration : 2.00;
    var isDark = Boolean(options.dark);
    var gridCol = isDark ? "rgba(255,255,255,0.07)" : "rgba(15,23,42,0.09)";
    var labelCol = isDark ? "#94A3B8" : "#64748B";
    var bgFill = isDark ? "#131822" : "rgba(248,250,252,0.92)";
    var hdrCol = isDark ? "#4ADE80" : "#10B981";
    var rdTxtCol = isDark ? "#FCA5A5" : "#EF4444";

    svg.setAttribute("viewBox", "0 0 780 360");
    svg.innerHTML =
      '<rect x="0" y="0" width="780" height="360" rx="22" fill="' + bgFill + '" data-layout-ignore />' +
      '<g stroke="' + gridCol + '" stroke-width="1.5" data-layout-ignore>' +
        '<line x1="60" y1="68" x2="730" y2="68" />' +
        '<line x1="60" y1="138" x2="730" y2="138" />' +
        '<line x1="60" y1="208" x2="730" y2="208" />' +
        '<line x1="60" y1="278" x2="730" y2="278" />' +
        '<line x1="60" y1="48" x2="60" y2="292" />' +
      "</g>" +
      '<text x="72" y="42" fill="' + hdrCol + '" font-family="JetBrains Mono, monospace" font-size="18" font-weight="700">LAMF // STAY INVESTED</text>' +
      '<text x="480" y="330" fill="' + rdTxtCol + '" font-family="JetBrains Mono, monospace" font-size="18" font-weight="700">EARLY REDEMPTION</text>' +
      '<text x="70" y="330" fill="' + labelCol + '" font-family="JetBrains Mono, monospace" font-size="18" font-weight="600">Y1</text>' +
      '<text x="380" y="330" fill="' + labelCol + '" font-family="JetBrains Mono, monospace" font-size="18" font-weight="600">Y3</text>' +
      '<path class="cg-area-em" d="M 60 250 C 210 234, 430 152, 720 60 L 720 278 L 60 278 Z" fill="rgba(34,197,94,0.14)" opacity="0" data-layout-ignore />' +
      '<path class="cg-path-em" d="M 60 250 C 210 234, 430 152, 720 60" fill="none" stroke="#22C55E" stroke-width="7" stroke-linecap="round" data-layout-ignore />' +
      '<path class="cg-path-rd" d="M 60 250 C 220 256, 430 272, 720 296" fill="none" stroke="#EF4444" stroke-width="6" stroke-linecap="round" data-layout-ignore />' +
      '<circle class="cg-dot" cx="60" cy="250" r="8" fill="#4ADE80" opacity="0" data-layout-ignore />' +
      '<circle class="cg-dot" cx="290" cy="198" r="8" fill="#4ADE80" opacity="0" data-layout-ignore />' +
      '<circle class="cg-dot" cx="515" cy="122" r="8" fill="#4ADE80" opacity="0" data-layout-ignore />' +
      '<circle class="cg-dot" cx="720" cy="60" r="10" fill="#4ADE80" stroke="#0B0E14" stroke-width="3" opacity="0" data-layout-ignore />' +
      '<circle class="cg-dot-rd" cx="720" cy="296" r="9" fill="#EF4444" stroke="#0B0E14" stroke-width="3" opacity="0" data-layout-ignore />';

    var emPath = svg.querySelector(".cg-path-em");
    var rdPath = svg.querySelector(".cg-path-rd");
    var areaEl = svg.querySelector(".cg-area-em");
    var dots = svg.querySelectorAll(".cg-dot, .cg-dot-rd");

    animateStrokePath(emPath, tl, start, drawDur, "power3.out");
    animateStrokePath(rdPath, tl, start + drawDur * 0.14, drawDur * 0.72, "power3.out");
    if (areaEl) {
      tl.fromTo(areaEl, { opacity: 0 }, { opacity: 1, duration: drawDur * 0.55, ease: "power2.out", immediateRender: false }, start + drawDur * 0.25);
    }
    if (dots.length) {
      var dotStep = (drawDur * 0.84) / Math.max(dots.length, 1);
      tl.fromTo(
        dots,
        { scale: 0, opacity: 0, transformOrigin: "center center" },
        { scale: 1, opacity: 1, duration: 0.28, stagger: dotStep, ease: "back.out(1.7)", immediateRender: false },
        start + 0.10
      );
    }
    return svg;
  }

  // 4.2 Animated Side-by-Side Comparison Bar Chart (AUM % Fee vs Flat ~₹10,000/yr Gold Accent)
  function animFeeBarChart(containerOrSelector, tl, atSec, opts) {
    var box = resolveEl(containerOrSelector);
    if (!box || !tl) return null;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.22;
    var isDark = Boolean(options.dark);
    var textCol = isDark ? "#F4F6FA" : "#0F172A";
    var subCol = isDark ? "#94A3B8" : "#64748B";
    var trackBg = isDark ? "#131822" : "rgba(15,23,42,0.06)";
    var trackBorder = isDark ? "1px solid rgba(255,255,255,0.08)" : "none";
    var lblErrCol = isDark ? "#FCA5A5" : "#EF4444";

    box.style.opacity = "0";
    box.innerHTML =
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;align-items:end;width:100%;height:260px;padding:20px 24px;border-radius:28px;background:' + trackBg + ';border:' + trackBorder + ';box-shadow:0 24px 64px rgba(0,0,0,0.55),inset 0 1px 0 rgba(255,255,255,0.06);">' +
        '<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;">' +
          '<div class="fb-lbl-aum" style="font-family:Inter,sans-serif;font-size:22px;font-weight:700;color:' + lblErrCol + ';margin-bottom:8px;">% OF AUM CUT</div>' +
          '<div class="fb-bar-aum" style="width:150px;height:148px;border-radius:16px 16px 8px 8px;background:linear-gradient(180deg,#EF4444 0%,#991B1B 100%);transform-origin:bottom center;transform:scaleY(0);" data-layout-ignore></div>' +
          '<div style="font-size:24px;font-weight:600;color:' + subCol + ';margin-top:10px;">Legacy Fee</div>' +
        "</div>" +
        '<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;">' +
          '<div class="fb-lbl-flat" style="font-family:JetBrains Mono,Inter,sans-serif;font-size:24px;font-weight:700;font-variant-numeric:tabular-nums;color:#C8A96A;margin-bottom:8px;opacity:0;">~&#8377;10,000/yr</div>' +
          '<div class="fb-bar-flat" style="width:150px;min-height:28px;height:48px;border-radius:14px 14px 8px 8px;background:linear-gradient(180deg,#D9BC82 0%,#B08D4E 100%);transform-origin:bottom center;transform:scaleY(0);" data-layout-ignore></div>' +
          '<div style="font-size:24px;font-weight:600;color:' + textCol + ';margin-top:10px;">Wylth Flat OS</div>' +
        "</div>" +
      "</div>";

    var barA = box.querySelector(".fb-bar-aum");
    var barB = box.querySelector(".fb-bar-flat");
    var lblB = box.querySelector(".fb-lbl-flat");
    tl.fromTo(box, { opacity: 0, y: 24, scale: 0.94, rotationX: 10 }, { opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.56, ease: "expo.out", immediateRender: false }, start);
    tl.fromTo(barA, { scaleY: 0 }, { scaleY: 1, duration: 0.60, ease: "power4.out", immediateRender: false }, start + 0.08);
    tl.fromTo(barB, { scaleY: 0 }, { scaleY: 1, duration: 0.48, ease: "back.out(1.4)", immediateRender: false }, start + 0.34);
    if (lblB) {
      tl.fromTo(lblB, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.30, ease: "power3.out", immediateRender: false }, start + 0.40);
    }
    return box;
  }

  // 4.3 Live Semicircular/Radial Telemetry Churn Gauge (0 -> targetScore/100, Tabular Nums)
  function animChurnGauge(svgOrSelector, targetScore, tl, atSec, opts) {
    var svg = resolveEl(svgOrSelector);
    if (!svg || !tl) return null;
    var score = typeof targetScore === "number" ? Math.max(0, Math.min(100, targetScore)) : 87;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.18;
    var sweepDur = typeof options.duration === "number" ? options.duration : 1.75;
    var alertAt = typeof options.alertAt === "number" ? options.alertAt : start + sweepDur * 0.72;
    var isDark = Boolean(options.dark);
    var trackCol = isDark ? "rgba(255,255,255,0.10)" : "#E5E0D5";
    var numCol = isDark ? "#F4F6FA" : "#111111";
    var subCol = isDark ? "#94A3B8" : "#64748B";
    var alertBg = isDark ? "rgba(239,68,68,0.14)" : "#FEE2E2";
    var alertTxt = isDark ? "#FCA5A5" : "#DC2626";
    var arcLen = 490;

    svg.setAttribute("viewBox", "0 0 460 270");
    svg.innerHTML =
      '<path d="M 65 204 A 165 165 0 0 1 395 204" fill="none" stroke="' + trackCol + '" stroke-width="22" stroke-linecap="round" data-layout-ignore />' +
      '<path class="cg-arc-live" d="M 65 204 A 165 165 0 0 1 395 204" fill="none" stroke="#22C55E" stroke-width="22" stroke-linecap="round" stroke-dasharray="' + arcLen + '" stroke-dashoffset="' + arcLen + '" data-layout-ignore />' +
      '<text class="cg-score-num" x="230" y="158" text-anchor="middle" font-family="JetBrains Mono, Inter, sans-serif" font-size="84" font-weight="700" style="font-variant-numeric:tabular-nums;" fill="' + numCol + '">0</text>' +
      '<text x="230" y="194" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="20" font-weight="700" fill="' + subCol + '">/ 100 CHURN SCORE</text>' +
      '<g class="cg-alert-pill" opacity="0" data-layout-ignore>' +
        '<rect x="128" y="218" width="204" height="36" rx="18" fill="' + alertBg + '" />' +
        '<text x="230" y="242" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="17" font-weight="700" fill="' + alertTxt + '">EARLY EXIT ALERT</text>' +
      "</g>";

    var arc = svg.querySelector(".cg-arc-live");
    var num = svg.querySelector(".cg-score-num");
    var pill = svg.querySelector(".cg-alert-pill");
    var state = { val: 0 };

    function updateGauge(v) {
      var cur = Math.round(v);
      var offset = arcLen * (1 - v / 100);
      var col = cur > 70 ? "#EF4444" : cur > 40 ? "#FBBF24" : "#22C55E";
      if (arc) {
        arc.setAttribute("stroke-dashoffset", offset.toFixed(1));
        arc.setAttribute("stroke", col);
      }
      if (num) num.textContent = String(cur);
    }

    updateGauge(0);
    tl.to(
      state,
      {
        val: score,
        duration: sweepDur,
        ease: "power2.inOut",
        onUpdate: function () {
          updateGauge(state.val);
        },
      },
      start
    );
    if (pill) {
      tl.fromTo(
        pill,
        { opacity: 0, y: 10, scale: 0.9 },
        { opacity: 1, y: 0, scale: 1, duration: 0.30, ease: "back.out(1.6)", immediateRender: false },
        alertAt
      );
    }
    return svg;
  }

  // 4.4 Animated Exchange Routing Node-and-Circuit Graph (BSE, NSE, MFU -> Place Order 2.0)
  function animOrderFlowGraph(svgOrSelector, tl, atSec, opts) {
    var svg = resolveEl(svgOrSelector);
    if (!svg || !tl) return null;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.22;
    var isDark = Boolean(options.dark);
    var boxFill = isDark ? "#0F172A" : "#FFFFFF";
    var strokeBox = isDark ? "rgba(56,189,248,0.45)" : "#CBD5E1";
    var labelCol = isDark ? "#F8FAFC" : "#0F172A";

    svg.setAttribute("viewBox", "0 0 780 340");
    svg.innerHTML =
      '<path class="of-wire of-w1" d="M 185 70 C 280 70, 290 170, 365 170" fill="none" stroke="#3B82F6" stroke-width="5" stroke-linecap="round" data-layout-ignore />' +
      '<path class="of-wire of-w2" d="M 185 170 L 365 170" fill="none" stroke="#3B82F6" stroke-width="5" stroke-linecap="round" data-layout-ignore />' +
      '<path class="of-wire of-w3" d="M 185 270 C 280 270, 290 170, 365 170" fill="none" stroke="#3B82F6" stroke-width="5" stroke-linecap="round" data-layout-ignore />' +
      '<path class="of-wire of-out1" d="M 520 170 C 570 170, 575 110, 620 110" fill="none" stroke="#10B981" stroke-width="5" stroke-linecap="round" data-layout-ignore />' +
      '<path class="of-wire of-out2" d="M 520 170 C 570 170, 575 230, 620 230" fill="none" stroke="#10B981" stroke-width="5" stroke-linecap="round" data-layout-ignore />' +
      '<g class="of-node">' +
        '<rect x="20" y="42" width="165" height="56" rx="16" fill="' + boxFill + '" stroke="' + strokeBox + '" stroke-width="2" />' +
        '<text x="102" y="77" text-anchor="middle" font-family="Inter,sans-serif" font-size="22" font-weight="800" fill="' + labelCol + '">BSE Star MF</text>' +
      "</g>" +
      '<g class="of-node">' +
        '<rect x="20" y="142" width="165" height="56" rx="16" fill="' + boxFill + '" stroke="' + strokeBox + '" stroke-width="2" />' +
        '<text x="102" y="177" text-anchor="middle" font-family="Inter,sans-serif" font-size="22" font-weight="800" fill="' + labelCol + '">NSE MF</text>' +
      "</g>" +
      '<g class="of-node">' +
        '<rect x="20" y="242" width="165" height="56" rx="16" fill="' + boxFill + '" stroke="' + strokeBox + '" stroke-width="2" />' +
        '<text x="102" y="277" text-anchor="middle" font-family="Inter,sans-serif" font-size="22" font-weight="800" fill="' + labelCol + '">MFU Portal</text>' +
      "</g>" +
      '<g class="of-hub">' +
        '<rect x="355" y="126" width="175" height="88" rx="22" fill="#2563EB" />' +
        '<text x="442" y="165" text-anchor="middle" font-family="Inter,sans-serif" font-size="22" font-weight="900" fill="#FFFFFF">1 Unified Cart</text>' +
        '<text x="442" y="193" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="16" font-weight="700" fill="#BFDBFE">PLACE ORDER 2.0</text>' +
      "</g>" +
      '<g class="of-pill">' +
        '<rect x="615" y="80" width="150" height="58" rx="16" fill="#ECFDF5" />' +
        '<text x="690" y="116" text-anchor="middle" font-family="Inter,sans-serif" font-size="21" font-weight="900" fill="#047857">LTCG / STCG</text>' +
      "</g>" +
      '<g class="of-pill">' +
        '<rect x="615" y="200" width="150" height="58" rx="16" fill="#D9FF3F" />' +
        '<text x="690" y="236" text-anchor="middle" font-family="Inter,sans-serif" font-size="22" font-weight="900" fill="#111111">Live XIRR</text>' +
      "</g>" +
      '<circle class="of-pkt-1" cx="185" cy="70" r="7" fill="#00F0FF" opacity="0" data-layout-ignore />' +
      '<circle class="of-pkt-2" cx="185" cy="170" r="7" fill="#00F0FF" opacity="0" data-layout-ignore />' +
      '<circle class="of-pkt-3" cx="185" cy="270" r="7" fill="#00F0FF" opacity="0" data-layout-ignore />';

    var wires = svg.querySelectorAll(".of-wire");
    for (var w = 0; w < wires.length; w++) {
      animateStrokePath(wires[w], tl, start + (w < 3 ? 0 : 0.42), 0.52, "power2.out");
    }

    var packetSpecs = [
      { pkt: svg.querySelector(".of-pkt-1"), path: svg.querySelector(".of-w1") },
      { pkt: svg.querySelector(".of-pkt-2"), path: svg.querySelector(".of-w2") },
      { pkt: svg.querySelector(".of-pkt-3"), path: svg.querySelector(".of-w3") },
    ];
    packetSpecs.forEach(function (spec, idx) {
      if (!spec.pkt || !spec.path) return;
      var plen = spec.path.getTotalLength ? spec.path.getTotalLength() : 200;
      var pProxy = { t: 0 };
      if (global.anime) {
        var animInst = global.anime({
          targets: pProxy,
          t: 1,
          duration: 750,
          easing: "easeInOutSine",
          autoplay: false,
        });
        ensureHfAnimeList().push(animInst);
      }
      tl.fromTo(
        pProxy,
        { t: 0 },
        {
          t: 1,
          duration: 0.72,
          ease: "power1.inOut",
          immediateRender: false,
          onUpdate: function () {
            var pt = spec.path.getPointAtLength(pProxy.t * plen);
            spec.pkt.setAttribute("cx", pt.x.toFixed(1));
            spec.pkt.setAttribute("cy", pt.y.toFixed(1));
            spec.pkt.setAttribute("opacity", pProxy.t > 0.02 && pProxy.t < 0.98 ? "1" : "0");
          },
        },
        start + 0.14 + idx * 0.08
      );
    });

    var hub = svg.querySelector(".of-hub");
    var pills = svg.querySelectorAll(".of-pill");
    if (hub) {
      tl.fromTo(hub, { scale: 0.88, transformOrigin: "442px 170px" }, { scale: 1, duration: 0.36, ease: "back.out(1.6)", immediateRender: false }, start + 0.35);
    }
    if (pills.length) {
      tl.fromTo(pills, { opacity: 0, x: -16 }, { opacity: 1, x: 0, duration: 0.34, stagger: 0.12, ease: "back.out(1.4)", immediateRender: false }, start + 0.56);
    }
    return svg;
  }

  // 4.5 Center-Outward 6-Asset Stagger Grid Morphing into Unified Portfolio Ring
  function animMultiAssetMatrix(gridOrSelector, tl, atSec, opts) {
    var box = resolveEl(gridOrSelector);
    if (!box || !tl) return null;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.20;
    var isDark = Boolean(options.dark);
    var tileBg = isDark ? "rgba(255,255,255,0.08)" : "#F8FAFC";
    var tileTxt = isDark ? "#F8FAFC" : "#0F172A";
    var assets = ["Mutual Funds", "Bonds", "Fixed Deposits", "Pre-IPO", "Insurance", "LAMF"];
    var radialOrder = [2, 3, 1, 4, 0, 5];

    var tilesHtml = assets
      .map(function (name, idx) {
        var extra = idx === 5 ? "background:#10B981;color:#FFFFFF;" : "background:" + tileBg + ";color:" + tileTxt + ";";
        return (
          '<div class="ma-tile" data-idx="' + idx + '" style="border-radius:18px;padding:18px 16px;font-size:25px;font-weight:800;text-align:center;' +
          extra + '">' + name + "</div>"
        );
      })
      .join("");

    box.innerHTML =
      '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;width:100%;margin-bottom:18px;">' +
        tilesHtml +
      "</div>" +
      '<div style="display:flex;align-items:center;justify-content:center;gap:18px;padding:14px 24px;border-radius:20px;background:rgba(37,99,235,0.12);">' +
        '<svg width="64" height="64" viewBox="0 0 64 64" data-layout-ignore>' +
          '<path class="ma-morph" d="M32 6 L54 19 L54 45 L32 58 L10 45 L10 19 Z" fill="none" stroke="#2563EB" stroke-width="5" stroke-linejoin="round" />' +
        "</svg>" +
        '<span style="font-size:26px;font-weight:850;color:' + tileTxt + ';">1 Unified White-Label Client Portfolio</span>' +
      "</div>";

    var tiles = box.querySelectorAll(".ma-tile");
    radialOrder.forEach(function (tileIdx, orderIdx) {
      var el = tiles[tileIdx];
      if (!el) return;
      tl.fromTo(
        el,
        { opacity: 0, scale: 0.72, y: 18 },
        { opacity: 1, scale: 1, y: 0, duration: 0.34, ease: "back.out(1.6)", immediateRender: false },
        start + orderIdx * 0.08
      );
    });

    // Deterministic SVG polygon-to-circle morph proxy driven by seek timeline
    var morphPath = box.querySelector(".ma-morph");
    if (morphPath) {
      var mProxy = { p: 0 };
      var hexPts = [[32, 6], [54, 19], [54, 45], [32, 58], [10, 45], [10, 19]];
      var ringPts = [[32, 6], [58, 32], [32, 58], [6, 32], [14, 14], [50, 14]];
      tl.fromTo(
        mProxy,
        { p: 0 },
        {
          p: 1,
          duration: 0.85,
          ease: "power2.inOut",
          immediateRender: false,
          onUpdate: function () {
            var t = mProxy.p;
            var r = 24;
            if (t > 0.78) {
              morphPath.setAttribute("d", "M 32 8 A 24 24 0 1 1 31.9 8 Z");
              morphPath.setAttribute("stroke", "#10B981");
            } else {
              var segs = hexPts.map(function (pt, idx) {
                var ang = (idx / 6) * Math.PI * 2 - Math.PI / 2;
                var cx = 32 + r * Math.cos(ang);
                var cy = 32 + r * Math.sin(ang);
                var x = pt[0] + (cx - pt[0]) * t;
                var y = pt[1] + (cy - pt[1]) * t;
                return (idx === 0 ? "M " : "L ") + x.toFixed(1) + " " + y.toFixed(1);
              });
              morphPath.setAttribute("d", segs.join(" ") + " Z");
              morphPath.setAttribute("stroke", "#2563EB");
            }
          },
        },
        start + 0.32
      );
    }
    return box;
  }

  // 4.6 Odometer 12,000+ Schemes Counter Inside Rotating SVG Precision Ring
  function animSchemeCounterRing(elOrSelector, tl, atSec, opts) {
    var box = resolveEl(elOrSelector);
    if (!box || !tl) return null;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.14;
    var isDark = Boolean(options.dark);
    var numCol = isDark ? "#FFFFFF" : "#111111";
    var subCol = isDark ? "#94A3B8" : "#64748B";
    var ringTrack = isDark ? "rgba(148,163,184,0.22)" : "#E2E8F0";

    box.innerHTML =
      '<div style="position:relative;width:300px;height:300px;display:flex;align-items:center;justify-content:center;flex-direction:column;">' +
        '<svg class="sc-ring-svg" width="300" height="300" viewBox="0 0 300 300" style="position:absolute;inset:0;" data-layout-ignore>' +
          '<circle cx="150" cy="150" r="134" fill="none" stroke="' + ringTrack + '" stroke-width="14" />' +
          '<circle class="sc-ring-arc" cx="150" cy="150" r="134" fill="none" stroke="#2563EB" stroke-width="14" stroke-linecap="round" stroke-dasharray="842" stroke-dashoffset="842" transform="rotate(-90 150 150)" />' +
          '<circle class="sc-ring-dash" cx="150" cy="150" r="114" fill="none" stroke="#38BDF8" stroke-width="3" stroke-dasharray="10 14" />' +
        "</svg>" +
        '<div class="sc-cnt-num" style="font-size:66px;font-weight:900;letter-spacing:-0.04em;color:' + numCol + ';font-variant-numeric:tabular-nums;">00,000</div>' +
        '<div style="font-family:JetBrains Mono,monospace;font-size:18px;font-weight:800;color:' + subCol + ';margin-top:4px;">RESEARCH 360 SCHEMES</div>' +
      "</div>";

    var arc = box.querySelector(".sc-ring-arc");
    var dash = box.querySelector(".sc-ring-dash");
    var num = box.querySelector(".sc-cnt-num");
    var cnt = { val: 0 };

    tl.to(arc, { strokeDashoffset: 80, duration: 1.05, ease: "power2.out" }, start);
    tl.to(dash, { rotation: 140, svgOrigin: "150 150", duration: 1.8, ease: "none" }, start);
    tl.to(
      cnt,
      {
        val: 12000,
        duration: 0.95,
        ease: "power3.out",
        onUpdate: function () {
          if (num) num.textContent = Math.round(cnt.val).toLocaleString("en-US") + "+";
        },
      },
      start
    );
    return box;
  }

  // 4.7 Live AUM Leak & Silent Redemption Alert Curve (Beat 1 Hook for Drain Topics)
  function animAumLeakGraph(svgOrSelector, tl, atSec, opts) {
    var svg = resolveEl(svgOrSelector);
    if (!svg || !tl) return null;
    var options = opts || {};
    var start = typeof atSec === "number" ? atSec : 0.0;
    var preFrac = typeof options.preDrawFrac === "number" ? options.preDrawFrac : 0.30;
    var curveDur = typeof options.duration === "number" ? options.duration : 2.50;
    var pinTimes = Array.isArray(options.pinTimes) && options.pinTimes.length === 3
      ? options.pinTimes
      : [0.12, start + curveDur * 0.56, start + curveDur * 0.92];
    var isDark = Boolean(options.dark);
    var gridCol = isDark ? "rgba(255,255,255,0.07)" : "rgba(15,23,42,0.09)";
    var labelCol = isDark ? "#94A3B8" : "#64748B";
    var bgFill = isDark ? "#131822" : "rgba(254,242,242,0.88)";
    var hdrCol = isDark ? "#FCA5A5" : "#EF4444";

    svg.setAttribute("viewBox", "0 0 780 380");
    svg.innerHTML =
      '<rect x="0" y="0" width="780" height="380" rx="22" fill="' + bgFill + '" data-layout-ignore />' +
      '<g stroke="' + gridCol + '" stroke-width="1.5" data-layout-ignore>' +
        '<line x1="60" y1="76" x2="720" y2="76" />' +
        '<line x1="60" y1="154" x2="720" y2="154" />' +
        '<line x1="60" y1="232" x2="720" y2="232" />' +
        '<line x1="60" y1="310" x2="720" y2="310" />' +
      "</g>" +
      '<text x="64" y="44" fill="' + hdrCol + '" font-family="JetBrains Mono, Inter, sans-serif" font-size="20" font-weight="700">SILENT REDEMPTION DRAIN // -AUM</text>' +
      '<text x="530" y="44" fill="' + labelCol + '" font-family="Inter, sans-serif" font-size="18" font-weight="600">NO EARLY WARNING</text>' +
      '<path class="al-area" d="M 60 98 C 210 118, 430 218, 710 326 L 710 326 L 60 326 Z" fill="rgba(239,68,68,0.14)" opacity="' + (preFrac > 0 ? "0.45" : "0") + '" data-layout-ignore />' +
      '<path class="al-path" d="M 60 98 C 210 118, 430 218, 710 326" fill="none" stroke="#EF4444" stroke-width="8" stroke-linecap="round" data-layout-ignore />' +
      '<g class="al-pin" opacity="' + (preFrac > 0 ? "1" : "0") + '" data-layout-ignore>' +
        '<rect x="234" y="114" width="98" height="36" rx="18" fill="rgba(239,68,68,0.22)" stroke="#EF4444" stroke-width="1.5" />' +
        '<text x="283" y="138" text-anchor="middle" font-family="JetBrains Mono,Inter,sans-serif" font-size="18" font-weight="700" fill="#FCA5A5">-AUM</text>' +
      "</g>" +
      '<g class="al-pin" opacity="0" data-layout-ignore>' +
        '<rect x="452" y="196" width="98" height="36" rx="18" fill="rgba(239,68,68,0.22)" stroke="#EF4444" stroke-width="1.5" />' +
        '<text x="501" y="220" text-anchor="middle" font-family="JetBrains Mono,Inter,sans-serif" font-size="18" font-weight="700" fill="#FCA5A5">-AUM</text>' +
      "</g>" +
      '<g class="al-pin" opacity="0" data-layout-ignore>' +
        '<rect x="598" y="268" width="132" height="36" rx="18" fill="#EF4444" />' +
        '<text x="664" y="292" text-anchor="middle" font-family="JetBrains Mono,Inter,sans-serif" font-size="17" font-weight="700" fill="#F4F6FA">EXIT HIT</text>' +
      "</g>";

    animateStrokePath(svg.querySelector(".al-path"), tl, start, curveDur, "power2.out", preFrac);
    var area = svg.querySelector(".al-area");
    if (area) {
      tl.fromTo(area, { opacity: preFrac > 0 ? 0.45 : 0 }, { opacity: 1, duration: curveDur * 0.72, immediateRender: false }, start + 0.15);
    }
    var pins = svg.querySelectorAll(".al-pin");
    pins.forEach(function (pinEl, pIdx) {
      if (pIdx === 0 && preFrac > 0) {
        tl.fromTo(
          pinEl,
          { opacity: 1, scale: 0.96, transformOrigin: "center center" },
          { opacity: 1, scale: 1.08, duration: 0.55, yoyo: true, repeat: 2, ease: "sine.inOut" },
          0.0
        );
      } else {
        tl.fromTo(
          pinEl,
          { opacity: 0, scale: 0.72, transformOrigin: "center center" },
          { opacity: 1, scale: 1, duration: 0.30, ease: "back.out(1.7)", immediateRender: false },
          pinTimes[pIdx] !== undefined ? pinTimes[pIdx] : start + 0.5 * (pIdx + 1)
        );
      }
    });
    return svg;
  }

  global.MotionSuperpowers = {
    threeStageInit: threeStageInit,
    lenisScrollWalkthrough: lenisScrollWalkthrough,
    animCompoundingGraph: animCompoundingGraph,
    animAumLeakGraph: animAumLeakGraph,
    animFeeBarChart: animFeeBarChart,
    animChurnGauge: animChurnGauge,
    animOrderFlowGraph: animOrderFlowGraph,
    animMultiAssetMatrix: animMultiAssetMatrix,
    animSchemeCounterRing: animSchemeCounterRing,
    reactBitsPrimitives: {
      rbDecryptedText: rbDecryptedText,
      rbShinyText: rbShinyText,
      rbSpotlightCard: rbSpotlightCard,
      rbTiltedCard: rbTiltedCard,
      rbAuroraBackdrop: rbAuroraBackdrop,
    },
  };
})(window);
