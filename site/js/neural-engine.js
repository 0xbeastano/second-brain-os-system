import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";

// Okabe-Ito colorblind-safe, dark-tuned institutional palette (#WYLTH_AUDIT v1)
export const CLUSTER_COLORS = {
  wiki: 0x56b4e9,
  control: 0xe69f00,
  context: 0x2bb58e,
  references: 0xf0e442,
  skills: 0xcc79a7,
  outputs: 0xd55e00,
};

export const CLUSTER_CSS_COLORS = {
  wiki: "#56B4E9",
  control: "#E69F00",
  context: "#2BB58E",
  references: "#F0E442",
  skills: "#CC79A7",
  outputs: "#D55E00",
};

const COLOR_DEFAULT = new THREE.Color(0x8c97ad);
const COLOR_SELECTED = new THREE.Color(0xf5d48a);
const COLOR_CITED = new THREE.Color(0xd4a853);
const COLOR_DIM_NODE = new THREE.Color(0x21293c);
const COLOR_DIM_EDGE = new THREE.Color(0x162033);

function cubicBezierEnter(t) {
  // Approximates cubic-bezier(0.16, 1, 0.3, 1) ease-out exponential feel
  return t >= 1 ? 1 : 1 - Math.pow(1 - t, 4);
}

function makeRadialBackdropTexture() {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext("2d");
  const g = ctx.createRadialGradient(256, 224, 10, 256, 256, 310);
  g.addColorStop(0, "#0E1630");
  g.addColorStop(0.7, "#070B16");
  g.addColorStop(1, "#070B16");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 512, 512);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeGlowSpriteTexture() {
  const c = document.createElement("canvas");
  c.width = 64;
  c.height = 64;
  const ctx = c.getContext("2d");
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, "rgba(245, 212, 138, 0.85)");
  g.addColorStop(0.4, "rgba(212, 168, 83, 0.25)");
  g.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}

export class NeuralEngine {
  constructor(containerEl, data, callbacks = {}, options = {}) {
    this.container = containerEl;
    this.data = data;
    this.callbacks = callbacks;
    this.isMobile = Boolean(options.isMobile);
    this.reducedMotion = Boolean(
      options.reducedMotion ?? window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches
    );

    this.R = Math.max(Number(data?.graphMeta?.boundingR) || 95, 65);
    this.clusterFilter = "all";
    this.selectedId = null;
    this.hoveredIdx = -1;
    this.searchMatchSet = null;
    this.citedSet = new Set();
    this.pulseUntilMs = 0;

    this.nodes = [];
    this.nodeIndexById = new Map();
    this.edges = [];
    this.adjacency = new Map();
    this.clusterCentroids = new Map();
    this.clusterLabels = [];
    this.nodeLabels = [];

    this.cameraFly = null;
    this.disposed = false;
    this.isVisibleOnScreen = true;
    this.isTabVisible = !document.hidden;
    this.lastInteractionMs = performance.now();
    this.userInteracted = false;
    this.rafId = 0;
    this.lastFrameMs = performance.now();

    this.raycaster = new THREE.Raycaster();
    this.pointerNDC = new THREE.Vector2(-99, -99);
    this.pointerScreen = { x: 0, y: 0 };
    this.pointerDownPos = { x: 0, y: 0 };
    this._dummy = new THREE.Object3D();
    this._tempVec = new THREE.Vector3();

    this._initScene();
    this._buildInstancedGraph();
    this._buildLabels();
    this._bindEvents();
    this._startTourIfEligible();
    this._tick();
  }

  _getHomeCameraVectors() {
    const az = THREE.MathUtils.degToRad(30);
    const el = THREE.MathUtils.degToRad(20);
    const dist = this.R * 2.2;
    return {
      pos: new THREE.Vector3(
        dist * Math.cos(el) * Math.sin(az),
        dist * Math.sin(el),
        dist * Math.cos(el) * Math.cos(az)
      ),
      look: new THREE.Vector3(0, 0, 0),
    };
  }

  _initScene() {
    const width = Math.max(this.container.clientWidth, 320);
    const height = Math.max(this.container.clientHeight, 360);

    this.scene = new THREE.Scene();
    this.scene.background = makeRadialBackdropTexture();
    this.scene.fog = new THREE.Fog(0x070b16, 1.2 * this.R, 3.5 * this.R);

    this.camera = new THREE.PerspectiveCamera(45, width / height, 0.5, this.R * 8);
    const home = this._getHomeCameraVectors();
    this.camera.position.copy(home.pos);

    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: "high-performance",
      alpha: false,
    });
    const maxDpr = this.isMobile ? 1.5 : 1.75;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, maxDpr));
    this.renderer.setSize(width, height);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.container.appendChild(this.renderer.domElement);

    // Desktop subtle gold bloom; mobile skips bloom for high frame rate
    this.useBloom = !this.isMobile && !this.reducedMotion;
    if (this.useBloom) {
      this.composer = new EffectComposer(this.renderer);
      this.composer.addPass(new RenderPass(this.scene, this.camera));
      this.bloomPass = new UnrealBloomPass(new THREE.Vector2(width, height), 0.6, 0.35, 0.82);
      this.composer.addPass(this.bloomPass);
      this.composer.addPass(new OutputPass());
    }

    this.labelRenderer = new CSS2DRenderer();
    this.labelRenderer.setSize(width, height);
    this.labelRenderer.domElement.style.position = "absolute";
    this.labelRenderer.domElement.style.top = "0";
    this.labelRenderer.domElement.style.left = "0";
    this.labelRenderer.domElement.style.pointerEvents = "none";
    this.container.appendChild(this.labelRenderer.domElement);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.target.copy(home.look);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.08;
    this.controls.minDistance = 0.35 * this.R;
    this.controls.maxDistance = 4.0 * this.R;
    this.controls.autoRotate = !this.reducedMotion;
    this.controls.autoRotateSpeed = 0.67; // ~4 deg/s
  }

  _buildInstancedGraph() {
    let rawNodes = [...(this.data.nodes || [])];
    if (this.isMobile && rawNodes.length > 400) {
      rawNodes = rawNodes
        .sort((a, b) => (b.connections || 0) - (a.connections || 0))
        .slice(0, 400);
    }

    const maxDeg = Math.max(1, ...rawNodes.map((n) => n.connections || 0));
    const sortedByDeg = [...rawNodes].sort((a, b) => (b.connections || 0) - (a.connections || 0));
    const hubCut = Math.max(3, Math.ceil(rawNodes.length * 0.05));
    const hubIds = new Set(sortedByDeg.slice(0, hubCut).map((n) => n.id));
    const midHubCut = Math.max(10, Math.ceil(rawNodes.length * 0.25));
    const midHubIds = new Set(sortedByDeg.slice(0, midHubCut).map((n) => n.id));

    const clusterAccum = new Map();

    rawNodes.forEach((raw, idx) => {
      const r =
        Number(raw.radius) ||
        1.5 + 4.5 * Math.sqrt((raw.connections || 0) / maxDeg);
      const pos = new THREE.Vector3(
        Number(raw.x) || 0,
        Number(raw.y) || 0,
        Number(raw.z) || 0
      );
      const baseHex = CLUSTER_COLORS[raw.cluster] ?? 0x8c97ad;
      const baseColor = new THREE.Color(baseHex);

      const node = {
        ...raw,
        index: idx,
        pos,
        radius: r,
        baseColor,
        isTopHub: hubIds.has(raw.id),
        isMidHub: midHubIds.has(raw.id),
        visible: true,
        currentScale: 1,
      };
      this.nodes.push(node);
      this.nodeIndexById.set(raw.id, idx);
      this.adjacency.set(raw.id, new Set());

      if (!clusterAccum.has(raw.cluster)) {
        clusterAccum.set(raw.cluster, {
          label: raw.clusterLabel || raw.cluster,
          sum: new THREE.Vector3(),
          count: 0,
        });
      }
      const acc = clusterAccum.get(raw.cluster);
      acc.sum.add(pos);
      acc.count += 1;
    });

    clusterAccum.forEach((val, key) => {
      this.clusterCentroids.set(key, {
        label: val.label,
        pos: val.sum.divideScalar(Math.max(val.count, 1)),
      });
    });

    // InstancedMesh for all graph nodes (1 draw call)
    const sphereGeo = new THREE.SphereGeometry(1, 18, 14);
    const nodeMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
    this.nodeInstanced = new THREE.InstancedMesh(sphereGeo, nodeMat, this.nodes.length);
    this.nodeInstanced.instanceMatrix.setUsage(THREE.DynamicDrawUsage);

    // Optional soft halo sprites ONLY for top 5% hubs + selected/cited (zero mobile bloom needed)
    this.haloTexture = makeGlowSpriteTexture();
    const haloMat = new THREE.SpriteMaterial({
      map: this.haloTexture,
      transparent: true,
      opacity: 0.48,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
    this.haloGroup = new THREE.Group();
    this.hubHalos = new Map();
    this.nodes.forEach((n) => {
      const sprite = new THREE.Sprite(haloMat.clone());
      sprite.position.copy(n.pos);
      const s = n.radius * 4.4;
      sprite.scale.set(s, s, 1);
      sprite.material.color.copy(n.baseColor);
      sprite.visible = n.isTopHub;
      this.haloGroup.add(sprite);
      this.hubHalos.set(n.id, sprite);
    });

    this.scene.add(this.haloGroup);
    this.scene.add(this.nodeInstanced);

    // Straight edges inside a single LineSegments draw call
    const rawLinks = this.data.links || [];
    const seenPairs = new Set();
    for (const l of rawLinks) {
      const sId = typeof l.source === "object" ? l.source.id : l.source;
      const tId = typeof l.target === "object" ? l.target.id : l.target;
      const sIdx = this.nodeIndexById.get(sId);
      const tIdx = this.nodeIndexById.get(tId);
      if (sIdx === undefined || tIdx === undefined || sIdx === tIdx) continue;
      const key = sIdx < tIdx ? `${sIdx}|${tIdx}` : `${tIdx}|${sIdx}`;
      if (seenPairs.has(key)) continue;
      seenPairs.add(key);

      this.adjacency.get(sId).add(tId);
      this.adjacency.get(tId).add(sId);
      this.edges.push({ sIdx, tIdx, sId, tId });
    }

    const posArr = new Float32Array(this.edges.length * 6);
    const colArr = new Float32Array(this.edges.length * 6);
    this.edges.forEach((e, i) => {
      const a = this.nodes[e.sIdx].pos;
      const b = this.nodes[e.tIdx].pos;
      const off = i * 6;
      posArr[off] = a.x;
      posArr[off + 1] = a.y;
      posArr[off + 2] = a.z;
      posArr[off + 3] = b.x;
      posArr[off + 4] = b.y;
      posArr[off + 5] = b.z;
    });

    this.edgeGeo = new THREE.BufferGeometry();
    this.edgeGeo.setAttribute("position", new THREE.BufferAttribute(posArr, 3));
    this.edgeColAttr = new THREE.BufferAttribute(colArr, 3);
    this.edgeGeo.setAttribute("color", this.edgeColAttr);

    const edgeMat = new THREE.LineBasicMaterial({
      vertexColors: true,
      transparent: true,
      opacity: 0.9,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
    this.edgeMesh = new THREE.LineSegments(this.edgeGeo, edgeMat);
    this.scene.add(this.edgeMesh);

    // 1.2s Post-ASK edge pulse beads (InstancedMesh capped cleanly)
    const pulseGeo = new THREE.SphereGeometry(0.95, 8, 8);
    const pulseMat = new THREE.MeshBasicMaterial({ color: 0xf5d48a });
    this.maxPulses = 64;
    this.pulseInstanced = new THREE.InstancedMesh(pulseGeo, pulseMat, this.maxPulses);
    this.pulseInstanced.count = 0;
    this.scene.add(this.pulseInstanced);

    this._syncVisualState();
  }

  _buildLabels() {
    this.clusterCentroids.forEach((info, clusterKey) => {
      const div = document.createElement("div");
      div.className = "graph-label";
      div.style.fontSize = "13px";
      div.style.fontWeight = "600";
      div.textContent = info.label;
      const obj = new CSS2DObject(div);
      obj.position.copy(info.pos).add(new THREE.Vector3(0, 9, 0));
      obj.visible = false;
      this.scene.add(obj);
      this.clusterLabels.push({ clusterKey, obj, div });
    });

    this.nodes.forEach((n) => {
      const div = document.createElement("div");
      div.className = "graph-label";
      div.textContent = n.title.length > 26 ? `${n.title.slice(0, 24)}...` : n.title;
      const obj = new CSS2DObject(div);
      obj.position.copy(n.pos).add(new THREE.Vector3(0, n.radius + 2.4, 0));
      obj.visible = false;
      this.scene.add(obj);
      this.nodeLabels.push({ node: n, obj, div });
    });
  }

  _syncVisualState() {
    const hoveredId = this.hoveredIdx >= 0 ? this.nodes[this.hoveredIdx]?.id : null;
    const focusId = this.selectedId || hoveredId;
    const activeNeighbors = focusId ? this.adjacency.get(focusId) : null;
    const hasCited = this.citedSet.size > 0;
    const hasSearch = Boolean(this.searchMatchSet && this.searchMatchSet.size > 0);

    // Update node instances & hub/cited halos
    for (let i = 0; i < this.nodes.length; i++) {
      const n = this.nodes[i];
      const clusterOk = this.clusterFilter === "all" || n.cluster === this.clusterFilter;
      n.visible = clusterOk;

      let color = n.baseColor;
      let scaleFactor = 1.0;

      if (!clusterOk) {
        scaleFactor = 0.0001;
      } else {
        const isSel = n.id === this.selectedId;
        const isCited = this.citedSet.has(n.id);
        const isHover = i === this.hoveredIdx;
        const isMatch = !hasSearch || this.searchMatchSet.has(n.id);
        const isNeighbor = activeNeighbors ? activeNeighbors.has(n.id) : true;

        if (isSel) {
          color = COLOR_SELECTED;
          scaleFactor = 1.45;
        } else if (isCited) {
          color = COLOR_CITED;
          scaleFactor = 1.38;
        } else if (hasCited) {
          color = n.baseColor.clone().lerp(COLOR_DIM_NODE, 0.85);
          scaleFactor = 0.82;
        } else if (this.selectedId && !isNeighbor) {
          color = n.baseColor.clone().lerp(COLOR_DIM_NODE, 0.85);
          scaleFactor = 0.82;
        } else if (hasSearch && !isMatch) {
          color = COLOR_DIM_NODE;
          scaleFactor = 0.78;
        }

        if (isHover) scaleFactor *= 1.3;
      }

      n.targetScale = n.radius * scaleFactor;
      this._dummy.position.copy(n.pos);
      this._dummy.scale.setScalar(n.targetScale);
      this._dummy.updateMatrix();
      this.nodeInstanced.setMatrixAt(i, this._dummy.matrix);
      this.nodeInstanced.setColorAt(i, color);

      const halo = this.hubHalos.get(n.id);
      if (halo) {
        const showHalo =
          clusterOk &&
          (n.id === this.selectedId ||
            this.citedSet.has(n.id) ||
            (!hasCited && !this.selectedId && n.isTopHub));
        halo.visible = showHalo;
        halo.material.color.copy(
          this.citedSet.has(n.id) || n.id === this.selectedId ? COLOR_CITED : n.baseColor
        );
        halo.material.opacity = this.citedSet.has(n.id) || n.id === this.selectedId ? 0.65 : 0.32;
      }
    }

    this.nodeInstanced.instanceMatrix.needsUpdate = true;
    if (this.nodeInstanced.instanceColor) this.nodeInstanced.instanceColor.needsUpdate = true;

    // Update straight LineSegments edge colors
    const colArr = this.edgeColAttr.array;
    for (let i = 0; i < this.edges.length; i++) {
      const e = this.edges[i];
      const sn = this.nodes[e.sIdx];
      const tn = this.nodes[e.tIdx];
      let strength = 0.12;
      let edgeColor = COLOR_DEFAULT;

      if (!sn.visible || !tn.visible) {
        strength = 0.0;
      } else if (hasCited && (this.citedSet.has(e.sId) || this.citedSet.has(e.tId))) {
        const bothCited = this.citedSet.has(e.sId) && this.citedSet.has(e.tId);
        strength = bothCited ? 0.85 : 0.45;
        edgeColor = COLOR_CITED;
      } else if (this.selectedId && (e.sId === this.selectedId || e.tId === this.selectedId)) {
        strength = 0.85;
        edgeColor = COLOR_CITED;
      } else if (hoveredId && (e.sId === hoveredId || e.tId === hoveredId)) {
        strength = 0.5;
        edgeColor = COLOR_DEFAULT;
      } else if (hasCited || this.selectedId) {
        strength = 0.04;
        edgeColor = COLOR_DIM_EDGE;
      }

      const off = i * 6;
      colArr[off] = edgeColor.r * strength;
      colArr[off + 1] = edgeColor.g * strength;
      colArr[off + 2] = edgeColor.b * strength;
      colArr[off + 3] = edgeColor.r * strength;
      colArr[off + 4] = edgeColor.g * strength;
      colArr[off + 5] = edgeColor.b * strength;
    }
    this.edgeColAttr.needsUpdate = true;
  }

  _updateLabelsLOD() {
    const camDist = this.camera.position.distanceTo(this.controls.target);
    const width = this.container.clientWidth || 800;
    const height = this.container.clientHeight || 600;

    // Hide all cluster & node labels initially
    this.clusterLabels.forEach((c) => {
      c.obj.visible = false;
    });
    this.nodeLabels.forEach((nl) => {
      nl.obj.visible = false;
      nl.div.classList.toggle("is-cited", this.citedSet.has(nl.node.id) || nl.node.id === this.selectedId);
    });

    if (camDist > 2.0 * this.R && this.citedSet.size === 0 && !this.selectedId) {
      // Wide distance: show only cluster names
      this.clusterLabels.forEach((c) => {
        const ok = this.clusterFilter === "all" || this.clusterFilter === c.clusterKey;
        c.obj.visible = ok;
      });
      return;
    }

    // Determine eligible nodes by LOD tier + collision culling (max 40)
    const isHubTier = camDist > 1.0 * this.R;
    const prioritized = [];
    for (const nl of this.nodeLabels) {
      const n = nl.node;
      if (!n.visible) continue;
      const mustShow = n.id === this.selectedId || this.citedSet.has(n.id) || n.index === this.hoveredIdx;
      if (this.isMobile && !mustShow) continue;
      if (!mustShow && isHubTier && !n.isMidHub) continue;
      prioritized.push({ nl, priority: mustShow ? 2 : n.isTopHub ? 1 : 0 });
    }
    prioritized.sort((a, b) => b.priority - a.priority || b.nl.node.connections - a.nl.node.connections);

    const occupied = [];
    let shownCount = 0;
    const maxVisible = this.isMobile ? 10 : 40;

    for (const item of prioritized) {
      if (shownCount >= maxVisible) break;
      const { nl } = item;
      this._tempVec.copy(nl.obj.position).project(this.camera);
      if (this._tempVec.z < -1 || this._tempVec.z > 1) continue;
      const sx = (this._tempVec.x * 0.5 + 0.5) * width;
      const sy = (-this._tempVec.y * 0.5 + 0.5) * height;
      if (sx < 40 || sx > width - 40 || sy < 24 || sy > height - 24) continue;

      const box = { x1: sx - 64, x2: sx + 64, y1: sy - 14, y2: sy + 14 };
      const collides = item.priority < 2 && occupied.some(
        (b) => !(box.x2 < b.x1 || box.x1 > b.x2 || box.y2 < b.y1 || box.y1 > b.y2)
      );
      if (collides) continue;

      occupied.push(box);
      nl.obj.visible = true;
      shownCount++;
    }
  }

  _flyCameraTo(endCam, endLook, instantIfReduced = true) {
    if (this.reducedMotion && instantIfReduced) {
      this.camera.position.copy(endCam);
      this.controls.target.copy(endLook);
      this.cameraFly = null;
      return;
    }
    this.cameraFly = {
      startCam: this.camera.position.clone(),
      endCam: endCam.clone(),
      startLook: this.controls.target.clone(),
      endLook: endLook.clone(),
      startMs: performance.now(),
      durationMs: 900,
    };
  }

  selectAndFocusNode(nodeId) {
    const idx = this.nodeIndexById.get(nodeId);
    if (idx === undefined) return;
    const node = this.nodes[idx];
    this.selectedId = nodeId;
    this.citedSet.clear();
    this._syncVisualState();

    const radial = node.pos.clone();
    if (radial.lengthSq() < 1) radial.set(0.4, 0.3, 1);
    radial.normalize();
    const endCam = node.pos.clone().addScaledVector(radial, 0.6 * this.R).add(new THREE.Vector3(0, 12, 0));
    this._flyCameraTo(endCam, node.pos);
  }

  highlightCitedNodes(nodeIds, triggerPulse = true) {
    this.selectedId = null;
    this.citedSet = new Set((nodeIds || []).filter((id) => this.nodeIndexById.has(id)));
    this._syncVisualState();

    if (this.citedSet.size === 0) return;

    // Compute centroid + bounding radius of cited notes to frame cleanly
    const pts = [];
    const centroid = new THREE.Vector3();
    this.citedSet.forEach((id) => {
      const n = this.nodes[this.nodeIndexById.get(id)];
      if (n) {
        pts.push(n.pos);
        centroid.add(n.pos);
      }
    });
    centroid.divideScalar(pts.length);

    let maxSpread = 24;
    pts.forEach((p) => {
      const d = p.distanceTo(centroid);
      if (d > maxSpread) maxSpread = d;
    });

    const dir = new THREE.Vector3(0.45, 0.3, 0.85).normalize();
    const camDist = Math.max(0.7 * this.R, Math.min(2.1 * this.R, maxSpread * 2.6 + 32));
    const endCam = centroid.clone().addScaledVector(dir, camDist);
    this._flyCameraTo(endCam, centroid);

    if (triggerPulse && !this.reducedMotion) {
      this.pulseUntilMs = performance.now() + 1200;
    }
  }

  setClusterFilter(clusterKey) {
    this.clusterFilter = clusterKey || "all";
    this._syncVisualState();
  }

  setSearchMatches(matchIdsSet) {
    this.searchMatchSet = matchIdsSet && matchIdsSet.size > 0 ? matchIdsSet : null;
    this._syncVisualState();
  }

  resetView() {
    this.selectedId = null;
    this.citedSet.clear();
    this.searchMatchSet = null;
    this.clusterFilter = "all";
    this.pulseUntilMs = 0;
    this._syncVisualState();
    const home = this._getHomeCameraVectors();
    this._flyCameraTo(home.pos, home.look);
  }

  _startTourIfEligible() {
    if (this.isMobile || this.reducedMotion) return;
    if (localStorage.getItem("wylth_map_toured_v1") === "1") return;

    const toast = document.getElementById("first-run-toast");
    const cap = document.getElementById("first-run-caption");
    const skipBtn = document.getElementById("skip-tour-btn");
    if (!toast || !cap) return;

    const stops = [
      { key: "wiki", title: "Grounded Wiki", tMs: 1500 },
      { key: "references", title: "Hook Craft", tMs: 2500 },
      { key: "skills", title: "Agent Skills", tMs: 3500 },
    ];
    let cancelled = false;
    const cancel = () => {
      if (cancelled) return;
      cancelled = true;
      toast.hidden = true;
      localStorage.setItem("wylth_map_toured_v1", "1");
    };

    skipBtn?.addEventListener("click", cancel, { once: true });
    this.renderer.domElement.addEventListener("pointerdown", cancel, { once: true });

    const noteCount = this.nodes.length;
    const edgeCount = this.edges.length;
    toast.hidden = false;
    cap.textContent = `${noteCount} notes · ${edgeCount} links — guided overview`;

    stops.forEach((s) => {
      setTimeout(() => {
        if (cancelled || !this.isVisibleOnScreen) return;
        const c = this.clusterCentroids.get(s.key);
        if (c) {
          cap.textContent = `${s.title} (${noteCount} notes · ${edgeCount} links)`;
          const dir = c.pos.clone().normalize().add(new THREE.Vector3(0.2, 0.25, 0.3)).normalize();
          this._flyCameraTo(c.pos.clone().addScaledVector(dir, 0.8 * this.R), c.pos);
        }
      }, s.tMs);
    });

    setTimeout(() => {
      if (cancelled) return;
      cap.textContent = "Ask the brain anything →";
      const home = this._getHomeCameraVectors();
      this._flyCameraTo(home.pos, home.look);
    }, 4500);

    setTimeout(cancel, 6000);
  }

  _bindEvents() {
    const dom = this.renderer.domElement;

    const noteInput = () => {
      this.userInteracted = true;
      this.lastInteractionMs = performance.now();
      if (!this.reducedMotion) this.controls.autoRotate = false;
    };
    this.controls.addEventListener("start", noteInput);

    this._onPointerMove = (ev) => {
      const rect = dom.getBoundingClientRect();
      this.pointerScreen = { x: ev.clientX - rect.left, y: ev.clientY - rect.top };
      this.pointerNDC.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
      this.pointerNDC.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;

      this.raycaster.setFromCamera(this.pointerNDC, this.camera);
      const hits = this.raycaster.intersectObject(this.nodeInstanced, false);
      const nextIdx = hits.length > 0 && hits[0].instanceId !== undefined ? hits[0].instanceId : -1;

      if (nextIdx !== this.hoveredIdx) {
        this.hoveredIdx = nextIdx;
        this._syncVisualState();
        dom.style.cursor = nextIdx >= 0 ? "pointer" : "grab";
        this.callbacks.onHoverNode?.(
          nextIdx >= 0 ? this.nodes[nextIdx] : null,
          this.pointerScreen
        );
      } else if (nextIdx >= 0) {
        this.callbacks.onHoverNode?.(this.nodes[nextIdx], this.pointerScreen);
      }
    };

    this._onPointerDown = (ev) => {
      this.pointerDownPos = { x: ev.clientX, y: ev.clientY };
      noteInput();
    };

    this._onPointerUp = (ev) => {
      const dist = Math.hypot(ev.clientX - this.pointerDownPos.x, ev.clientY - this.pointerDownPos.y);
      if (dist > 6) return;

      const rect = dom.getBoundingClientRect();
      this.pointerNDC.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
      this.pointerNDC.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
      this.raycaster.setFromCamera(this.pointerNDC, this.camera);
      const hits = this.raycaster.intersectObject(this.nodeInstanced, false);
      if (hits.length > 0 && hits[0].instanceId !== undefined) {
        const node = this.nodes[hits[0].instanceId];
        if (node && node.visible) {
          this.selectAndFocusNode(node.id);
          this.callbacks.onSelectNode?.(node);
        }
      }
    };

    this._onResize = () => this.resize();
    this._onVisibility = () => {
      this.isTabVisible = !document.hidden;
    };

    dom.addEventListener("pointermove", this._onPointerMove);
    dom.addEventListener("pointerdown", this._onPointerDown);
    dom.addEventListener("pointerup", this._onPointerUp);
    window.addEventListener("resize", this._onResize);
    document.addEventListener("visibilitychange", this._onVisibility);

    if ("IntersectionObserver" in window) {
      this._io = new IntersectionObserver(
        (entries) => {
          this.isVisibleOnScreen = entries[0]?.isIntersecting ?? true;
        },
        { threshold: 0.05 }
      );
      this._io.observe(this.container);
    }
  }

  resize() {
    if (this.disposed) return;
    const width = Math.max(this.container.clientWidth, 320);
    const height = Math.max(this.container.clientHeight, 360);
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height);
    if (this.useBloom && this.composer) {
      this.composer.setSize(width, height);
      this.bloomPass.setSize(width, height);
    }
    this.labelRenderer.setSize(width, height);
  }

  _tick() {
    if (this.disposed) return;
    this.rafId = requestAnimationFrame(() => this._tick());

    if (!this.isVisibleOnScreen || !this.isTabVisible) return;

    const now = performance.now();
    this.lastFrameMs = now;

    // Resume autoRotate after 8s idle when motion is allowed
    if (!this.reducedMotion && this.userInteracted && !this.controls.autoRotate) {
      if (now - this.lastInteractionMs > 8000) {
        this.controls.autoRotate = true;
      }
    }

    // Hide edges only if > 3000 edges and camera dist > 2.5R
    const camDist = this.camera.position.distanceTo(this.controls.target);
    this.edgeMesh.visible = !(this.edges.length > 3000 && camDist > 2.5 * this.R);

    // Camera flyTo (900ms cubic-bezier ease)
    if (this.cameraFly) {
      const p = Math.min(1, (now - this.cameraFly.startMs) / this.cameraFly.durationMs);
      const e = cubicBezierEnter(p);
      this.camera.position.lerpVectors(this.cameraFly.startCam, this.cameraFly.endCam, e);
      this.controls.target.lerpVectors(this.cameraFly.startLook, this.cameraFly.endLook, e);
      if (p >= 1) this.cameraFly = null;
    }

    // 1.2s post-ASK edge pulse ONLY along cited paths
    if (!this.reducedMotion && now < this.pulseUntilMs && this.citedSet.size > 0) {
      const progress = 1 - (this.pulseUntilMs - now) / 1200;
      let pCount = 0;
      for (let i = 0; i < this.edges.length && pCount < this.maxPulses; i++) {
        const e = this.edges[i];
        if (!this.citedSet.has(e.sId) && !this.citedSet.has(e.tId)) continue;
        const a = this.nodes[e.sIdx].pos;
        const b = this.nodes[e.tIdx].pos;
        this._dummy.position.lerpVectors(a, b, (progress * 1.4) % 1);
        this._dummy.scale.setScalar(1.0);
        this._dummy.updateMatrix();
        this.pulseInstanced.setMatrixAt(pCount++, this._dummy.matrix);
      }
      this.pulseInstanced.count = pCount;
      this.pulseInstanced.instanceMatrix.needsUpdate = true;
    } else if (this.pulseInstanced.count !== 0) {
      this.pulseInstanced.count = 0;
    }

    this.controls.update();
    this._updateLabelsLOD();

    if (this.useBloom && this.composer) {
      this.composer.render();
    } else {
      this.renderer.render(this.scene, this.camera);
    }
    this.labelRenderer.render(this.scene, this.camera);
  }

  dispose() {
    this.disposed = true;
    cancelAnimationFrame(this.rafId);
    this._io?.disconnect();
    window.removeEventListener("resize", this._onResize);
    document.removeEventListener("visibilitychange", this._onVisibility);
    const dom = this.renderer.domElement;
    dom.removeEventListener("pointermove", this._onPointerMove);
    dom.removeEventListener("pointerdown", this._onPointerDown);
    dom.removeEventListener("pointerup", this._onPointerUp);
    this.controls.dispose();
    this.composer?.dispose();
    this.renderer.dispose();
  }
}
