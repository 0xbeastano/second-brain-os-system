import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";

export const CLUSTER_COLORS = {
  control: 0xffb020,
  wiki: 0x38bdf8,
  context: 0x10b981,
  references: 0xa855f7,
  skills: 0x00f0ff,
  outputs: 0xff3b5c,
};

export const CLUSTER_CSS_COLORS = {
  control: "#FFB020",
  wiki: "#38BDF8",
  context: "#10B981",
  references: "#A855F7",
  skills: "#00F0FF",
  outputs: "#FF3B5C",
};

const PRIMARY_HUB_IDS = new Set([
  "CLAUDE.md",
  "wiki/place-order-2.md",
  "wiki/client-churn-predictor.md",
  "wiki/research-360.md",
  "wiki/white-label-multi-asset.md",
  ".agents/skills/kallaway-hooks/SKILL.md",
  ".agents/skills/saas-explainer-video/SKILL.md",
  "outputs/reel-final.md",
]);

const CURVE_SEGMENTS = 14;

function seededRandom(seed) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

function makeSoftParticleTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = 64;
  canvas.height = 64;
  const ctx = canvas.getContext("2d");
  const grad = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  grad.addColorStop(0, "rgba(255,255,255,1)");
  grad.addColorStop(0.35, "rgba(180,245,255,0.65)");
  grad.addColorStop(0.7, "rgba(0,240,255,0.18)");
  grad.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(canvas);
  tex.needsUpdate = true;
  return tex;
}

/**
 * J.A.R.V.I.S. / Ultron Holographic 3D Neural Engine.
 * Zero-build Three.js + HDR UnrealBloomPass + CSS2DRenderer.
 */
export class NeuralEngine {
  constructor(containerEl, data, callbacks = {}) {
    this.container = containerEl;
    this.data = data;
    this.callbacks = callbacks;

    this.layoutMode = "CORTICAL";
    this.clusterFilter = "all";
    this.selectedId = null;
    this.hoveredId = null;
    this.searchHighlightSet = null;
    this.traceActiveIds = new Set();
    this.traceEdges = new Set();
    this.autoOrbit = true;
    this.disposed = false;

    this.clock = new THREE.Clock();
    this.elapsed = 0;

    this.nodes = [];
    this.nodeMap = new Map();
    this.edges = [];
    this.adjacency = new Map(); // id -> Set<neighborId>
    this.nodeEdgeMap = new Map(); // id -> number[] (edge indices)

    this.shockwaves = [];
    this.burstPulses = [];
    this.ambientPulses = [];
    this.traceTimerIds = [];

    this.cameraFly = null; // { targetCamPos, targetLookAt, progress }
    this.pointerDownPos = { x: 0, y: 0 };
    this.raycaster = new THREE.Raycaster();
    this.pointerNDC = new THREE.Vector2(-99, -99);

    this._initScene();
    this._buildEnvironment();
    this._buildCorticalShell();
    this._buildReactorRings();
    this._buildNodesAndEdges();
    this._buildAmbientPulses();
    this._buildLaserGroup();
    this._bindEvents();

    this.setLayout("CORTICAL", true);
    this._animate();
  }

  _initScene() {
    const width = Math.max(this.container.clientWidth, 640);
    const height = Math.max(this.container.clientHeight, 480);

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x070b16);
    this.scene.fog = new THREE.FogExp2(0x070b16, 0.0021);

    this.camera = new THREE.PerspectiveCamera(46, width / height, 0.5, 1200);
    this.camera.position.set(0, 34, 178);

    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: "high-performance",
      alpha: false,
    });
    this.renderer.setSize(width, height);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setClearColor(0x070b16, 1);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.08;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.container.appendChild(this.renderer.domElement);

    // Post-processing HDR Bloom
    this.composer = new EffectComposer(this.renderer);
    this.renderPass = new RenderPass(this.scene, this.camera);
    this.composer.addPass(this.renderPass);

    this.bloomPass = new UnrealBloomPass(
      new THREE.Vector2(width, height),
      0.42, // crisp Stark neon glow without white blowout
      0.32, // tight glow radius
      0.58  // only bright cores/pulses bloom
    );
    this.composer.addPass(this.bloomPass);

    this.outputPass = new OutputPass();
    this.composer.addPass(this.outputPass);

    // Crisp HUD Labels Renderer (renders in DOM above canvas, immune to bloom blur)
    this.labelRenderer = new CSS2DRenderer();
    this.labelRenderer.setSize(width, height);
    this.labelRenderer.domElement.style.position = "absolute";
    this.labelRenderer.domElement.style.top = "0";
    this.labelRenderer.domElement.style.left = "0";
    this.labelRenderer.domElement.style.pointerEvents = "none";
    this.container.appendChild(this.labelRenderer.domElement);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.06;
    this.controls.rotateSpeed = 0.65;
    this.controls.zoomSpeed = 0.85;
    this.controls.minDistance = 42;
    this.controls.maxDistance = 320;
    this.controls.autoRotate = this.autoOrbit;
    this.controls.autoRotateSpeed = 0.42;

    // Subtle Stark lighting for 3D faceted icosahedrons
    const ambient = new THREE.AmbientLight(0x88bbee, 0.9);
    this.scene.add(ambient);

    const keyLight = new THREE.PointLight(0x00f0ff, 2.2, 420);
    keyLight.position.set(70, 90, 110);
    this.scene.add(keyLight);

    const rimLight = new THREE.PointLight(0xffb020, 1.4, 420);
    rimLight.position.set(-90, -40, -80);
    this.scene.add(rimLight);
  }

  _buildEnvironment() {
    const rand = seededRandom(4209);
    const count = 1200;
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const palette = [
      new THREE.Color(0x00f0ff),
      new THREE.Color(0x38bdf8),
      new THREE.Color(0xffb020),
      new THREE.Color(0xa855f7),
    ];

    for (let i = 0; i < count; i++) {
      const r = 110 + rand() * 260;
      const theta = rand() * Math.PI * 2;
      const phi = Math.acos(2 * rand() - 1);
      positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      positions[i * 3 + 1] = r * Math.cos(phi) * 0.85;
      positions[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);

      const c = palette[Math.floor(rand() * palette.length)];
      const dim = 0.28 + rand() * 0.45;
      colors[i * 3] = c.r * dim;
      colors[i * 3 + 1] = c.g * dim;
      colors[i * 3 + 2] = c.b * dim;
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));

    const mat = new THREE.PointsMaterial({
      size: 1.65,
      map: makeSoftParticleTexture(),
      vertexColors: true,
      transparent: true,
      opacity: 0.65,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });

    this.dustField = new THREE.Points(geo, mat);
    this.scene.add(this.dustField);
  }

  _buildCorticalShell() {
    this.corticalGroup = new THREE.Group();
    const rand = seededRandom(1337);
    const pts = [];
    const cols = [];
    const cyan = new THREE.Color(0x00f0ff);
    const blue = new THREE.Color(0x38bdf8);

    // Sculpt left & right cerebral hemisphere point cloud
    for (let hemi of [-1, 1]) {
      for (let i = 0; i < 650; i++) {
        const u = rand() * Math.PI * 2;
        const v = Math.acos(2 * rand() - 1);
        let x = Math.sin(v) * Math.cos(u);
        let y = Math.cos(v);
        let z = Math.sin(v) * Math.sin(u);

        // Keep outer surface concentrated + fold into cortex silhouette
        if (hemi < 0 && x > 0.08) x = -x * 0.2;
        if (hemi > 0 && x < -0.08) x = -x * 0.2;

        // Flatten inferior base & bulge temporal/parietal lobes
        if (y < -0.35) y = -0.35 + (y + 0.35) * 0.35;
        const frontalTaper = z > 0 ? 1 - 0.14 * z : 1.02;

        const px = hemi * (3.2 + Math.abs(x) * 48) * frontalTaper;
        const py = y * 44 + 8 + Math.sin(z * 3.0) * 2.2;
        const pz = z * 62;

        pts.push(px, py, pz);
        const mixC = rand() > 0.45 ? cyan : blue;
        cols.push(mixC.r * 0.42, mixC.g * 0.42, mixC.b * 0.42);
      }
    }

    const shellGeo = new THREE.BufferGeometry();
    shellGeo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    shellGeo.setAttribute("color", new THREE.Float32BufferAttribute(cols, 3));

    const shellMat = new THREE.PointsMaterial({
      size: 1.45,
      map: makeSoftParticleTexture(),
      vertexColors: true,
      transparent: true,
      opacity: 0.55,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
    this.corticalPoints = new THREE.Points(shellGeo, shellMat);
    this.corticalGroup.add(this.corticalPoints);

    // Subtle translucent wireframe hemisphere ribs
    for (let hemi of [-1, 1]) {
      const lobeGeo = new THREE.IcosahedronGeometry(42, 2);
      lobeGeo.scale(0.68, 0.86, 1.24);
      const wire = new THREE.WireframeGeometry(lobeGeo);
      const wireMat = new THREE.LineBasicMaterial({
        color: 0x00f0ff,
        transparent: true,
        opacity: 0.075,
        depthWrite: false,
      });
      const mesh = new THREE.LineSegments(wire, wireMat);
      mesh.position.set(hemi * 27, 6, 0);
      this.corticalGroup.add(mesh);
    }

    // Subtle basal reference grid ring
    const baseRingGeo = new THREE.RingGeometry(68, 69, 96);
    baseRingGeo.rotateX(-Math.PI / 2);
    const baseRingMat = new THREE.MeshBasicMaterial({
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.14,
      side: THREE.DoubleSide,
      depthWrite: false,
    });
    const baseRing = new THREE.Mesh(baseRingGeo, baseRingMat);
    baseRing.position.y = -32;
    this.corticalGroup.add(baseRing);

    this.scene.add(this.corticalGroup);
  }

  _buildReactorRings() {
    this.reactorGroup = new THREE.Group();
    this.reactorRings = [];

    const specs = [
      { r: 24, tube: 0.32, color: 0xffb020, tilt: [0.45, 0.2, 0.1], speed: [0.22, 0.45, 0.15] },
      { r: 46, tube: 0.28, color: 0xffb020, tilt: [-0.55, 0.7, -0.25], speed: [-0.18, 0.35, -0.28] },
      { r: 72, tube: 0.26, color: 0xffb020, tilt: [1.05, -0.35, 0.4], speed: [0.14, -0.26, 0.2] },
      { r: 94, tube: 0.18, color: 0x00f0ff, tilt: [Math.PI / 2, 0.1, 0], speed: [0.04, 0.14, -0.06] },
    ];

    for (const s of specs) {
      const ringGeo = new THREE.TorusGeometry(s.r, s.tube, 8, 96);
      const ringMat = new THREE.MeshBasicMaterial({
        color: s.color,
        transparent: true,
        opacity: 0.55,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      });
      const ring = new THREE.Mesh(ringGeo, ringMat);
      ring.rotation.set(s.tilt[0], s.tilt[1], s.tilt[2]);

      // Add dashed tick ring around each gyro ring
      const ticksGeo = new THREE.RingGeometry(s.r + 1.4, s.r + 2.2, 48, 1);
      const wireTicks = new THREE.WireframeGeometry(ticksGeo);
      const tickMat = new THREE.LineBasicMaterial({
        color: s.color,
        transparent: true,
        opacity: 0.28,
        depthWrite: false,
      });
      const ticks = new THREE.LineSegments(wireTicks, tickMat);
      ring.add(ticks);

      ring.userData.speed = s.speed;
      this.reactorRings.push(ring);
      this.reactorGroup.add(ring);
    }

    this.reactorGroup.visible = false;
    this.reactorGroup.scale.setScalar(0.01);
    this.scene.add(this.reactorGroup);
  }

  _computeLayoutPositions(rawNodes) {
    const rand = seededRandom(8842);
    const byCluster = new Map();
    for (const n of rawNodes) {
      if (!byCluster.has(n.cluster)) byCluster.set(n.cluster, []);
      byCluster.get(n.cluster).push(n);
    }

    // Cortical lobe targets per cluster
    const corticalZones = {
      control: { cx: 0, cy: 14, cz: 32, rx: 14, ry: 12, rz: 14 },
      context: { cx: -28, cy: 20, cz: 26, rx: 15, ry: 14, rz: 16 },
      wiki: { cx: -32, cy: 8, cz: -14, rx: 16, ry: 18, rz: 24 },
      references: { cx: 0, cy: 34, cz: 6, rx: 12, ry: 8, rz: 12 },
      skills: { cx: 31, cy: 14, cz: 6, rx: 17, ry: 22, rz: 34 },
      outputs: { cx: 24, cy: -2, cz: -38, rx: 18, ry: 16, rz: 18 },
    };

    // Reactor shells
    const reactorShells = {
      control: { r: 10, ySpread: 8 },
      context: { r: 35, ySpread: 16 },
      references: { r: 35, ySpread: 16 },
      wiki: { r: 58, ySpread: 22 },
      skills: { r: 82, ySpread: 28 },
      outputs: { r: 104, ySpread: 24 },
    };

    // Galaxy centroids
    const galaxyCenters = {
      control: new THREE.Vector3(0, 12, 0),
      context: new THREE.Vector3(-68, 34, 34),
      wiki: new THREE.Vector3(-72, -26, -32),
      references: new THREE.Vector3(16, 62, -22),
      skills: new THREE.Vector3(74, 18, 28),
      outputs: new THREE.Vector3(46, -42, -52),
    };

    const positions = new Map();

    for (const [cluster, list] of byCluster.entries()) {
      const zone = corticalZones[cluster] || corticalZones.wiki;
      const shell = reactorShells[cluster] || reactorShells.wiki;
      const gCenter = galaxyCenters[cluster] || new THREE.Vector3();

      list.forEach((n, idx) => {
        const t = list.length <= 1 ? 0.5 : idx / list.length;
        const goldenAngle = idx * 2.3999632;

        // 1. Cortical Brain position
        const phi = Math.acos(1 - 2 * ((idx + 0.5) / Math.max(list.length, 1)));
        const cx =
          zone.cx +
          Math.sin(phi) * Math.cos(goldenAngle) * zone.rx * (0.65 + 0.35 * rand());
        const cy = zone.cy + Math.cos(phi) * zone.ry * (0.7 + 0.3 * rand());
        const cz =
          zone.cz +
          Math.sin(phi) * Math.sin(goldenAngle) * zone.rz * (0.65 + 0.35 * rand());

        // 2. Reactor concentric shell position
        const angOffset =
          cluster === "references"
            ? Math.PI * 0.7
            : cluster === "control"
            ? 0
            : 0.4;
        const rAng = goldenAngle + angOffset;
        const rr = cluster === "control" && idx === 0 ? 0 : shell.r;
        const rx = rr * Math.cos(rAng);
        const rz = rr * Math.sin(rAng);
        const ry =
          cluster === "control"
            ? (idx - 1.5) * 6.5
            : Math.sin(t * Math.PI * 2 + idx) * shell.ySpread;

        // 3. Semantic Galaxy nebula position
        const gRadius = 16 + (idx % 4) * 8.5;
        const gx = gCenter.x + Math.cos(goldenAngle) * gRadius;
        const gy = gCenter.y + Math.sin(idx * 1.7) * 14;
        const gz = gCenter.z + Math.sin(goldenAngle) * gRadius;

        positions.set(n.id, {
          CORTICAL: new THREE.Vector3(cx, cy, cz),
          REACTOR: new THREE.Vector3(rx, ry, rz),
          GALAXY: new THREE.Vector3(gx, gy, gz),
        });
      });
    }

    return positions;
  }

  _buildNodesAndEdges() {
    const rawNodes = this.data.nodes || [];
    const rawLinks = this.data.links || [];
    const layoutMap = this._computeLayoutPositions(rawNodes);

    this.nodesGroup = new THREE.Group();
    this.hitMeshes = [];

    const coreGeo = new THREE.IcosahedronGeometry(1.75, 1);
    const cageGeo = new THREE.IcosahedronGeometry(2.55, 0);
    const cageWireGeo = new THREE.WireframeGeometry(cageGeo);
    const lockGeo = new THREE.TorusGeometry(3.15, 0.085, 8, 36);
    const hitGeo = new THREE.SphereGeometry(4.4, 12, 12);
    const hitMat = new THREE.MeshBasicMaterial({ visible: false });

    for (const raw of rawNodes) {
      const hex = CLUSTER_COLORS[raw.cluster] ?? 0x38bdf8;
      const baseColor = new THREE.Color(hex);
      const deg = (raw.connections && raw.connections.length) || 1;
      const scale = THREE.MathUtils.clamp(0.82 + Math.sqrt(deg) * 0.24, 0.85, 2.15);

      const group = new THREE.Group();
      const targets = layoutMap.get(raw.id);
      group.position.copy(targets.CORTICAL);
      group.scale.setScalar(scale);

      const coreMat = new THREE.MeshStandardMaterial({
        color: baseColor,
        emissive: baseColor,
        emissiveIntensity: 1.55,
        roughness: 0.2,
        metalness: 0.35,
        transparent: true,
        opacity: 0.96,
      });
      const coreMesh = new THREE.Mesh(coreGeo, coreMat);
      group.add(coreMesh);

      const cageMat = new THREE.LineBasicMaterial({
        color: baseColor,
        transparent: true,
        opacity: 0.45,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      });
      const cageMesh = new THREE.LineSegments(cageWireGeo, cageMat);
      group.add(cageMesh);

      const lockMat = new THREE.MeshBasicMaterial({
        color: baseColor,
        transparent: true,
        opacity: 0.34,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      });
      const lockRing = new THREE.Mesh(lockGeo, lockMat);
      lockRing.rotation.x = Math.PI / 2;
      group.add(lockRing);

      // Invisible raycast sphere
      const hitMesh = new THREE.Mesh(hitGeo, hitMat);
      hitMesh.userData.nodeId = raw.id;
      group.add(hitMesh);
      this.hitMeshes.push(hitMesh);

      // Floating holographic label (CSS2DRenderer)
      const labelEl = document.createElement("div");
      labelEl.className = "holo-label";
      labelEl.textContent = raw.title || raw.id;
      labelEl.style.borderLeftColor = CLUSTER_CSS_COLORS[raw.cluster] || "#00F0FF";
      const labelObj = new CSS2DObject(labelEl);
      labelObj.position.set(0, 3.8, 0);
      const isPrimaryHub = PRIMARY_HUB_IDS.has(raw.id);
      labelObj.visible = isPrimaryHub;
      group.add(labelObj);

      this.nodesGroup.add(group);

      const nodeObj = {
        raw,
        id: raw.id,
        cluster: raw.cluster,
        baseColor,
        baseScale: scale,
        group,
        coreMesh,
        coreMat,
        cageMesh,
        cageMat,
        lockRing,
        lockMat,
        labelEl,
        labelObj,
        isPrimaryHub,
        targets,
        currentPos: group.position,
        phase: Math.random() * Math.PI * 2,
        pulseBoost: 0,
      };

      this.nodes.push(nodeObj);
      this.nodeMap.set(raw.id, nodeObj);
      this.adjacency.set(raw.id, new Set());
      this.nodeEdgeMap.set(raw.id, []);
    }

    this.scene.add(this.nodesGroup);

    // Build curved synapses in a single merged LineSegments geometry
    const validLinks = [];
    for (const l of rawLinks) {
      const sId = typeof l.source === "object" ? l.source.id : l.source;
      const tId = typeof l.target === "object" ? l.target.id : l.target;
      const sNode = this.nodeMap.get(sId);
      const tNode = this.nodeMap.get(tId);
      if (!sNode || !tNode || sId === tId) continue;
      validLinks.push({ source: sNode, target: tNode, kind: l.kind || "ref" });
    }

    const totalLineVertices = validLinks.length * CURVE_SEGMENTS * 2;
    this.edgePositions = new Float32Array(totalLineVertices * 3);
    this.edgeColors = new Float32Array(totalLineVertices * 3);

    validLinks.forEach((link, idx) => {
      this.adjacency.get(link.source.id).add(link.target.id);
      this.adjacency.get(link.target.id).add(link.source.id);
      this.nodeEdgeMap.get(link.source.id).push(idx);
      this.nodeEdgeMap.get(link.target.id).push(idx);

      // Compute stable normal arc offset per edge
      const seed = (idx + 1) * 0.6180339;
      const arcDir = new THREE.Vector3(
        Math.sin(seed * 11.3),
        Math.abs(Math.cos(seed * 7.1)) * 0.8 + 0.25,
        Math.cos(seed * 5.7)
      ).normalize();

      this.edges.push({
        index: idx,
        source: link.source,
        target: link.target,
        kind: link.kind,
        arcDir,
        curve: new THREE.QuadraticBezierCurve3(
          new THREE.Vector3(),
          new THREE.Vector3(),
          new THREE.Vector3()
        ),
        heat: 0,
      });
    });

    this.edgeGeometry = new THREE.BufferGeometry();
    this.edgePosAttr = new THREE.BufferAttribute(this.edgePositions, 3);
    this.edgeColAttr = new THREE.BufferAttribute(this.edgeColors, 3);
    this.edgeGeometry.setAttribute("position", this.edgePosAttr);
    this.edgeGeometry.setAttribute("color", this.edgeColAttr);

    const edgeMat = new THREE.LineBasicMaterial({
      vertexColors: true,
      transparent: true,
      opacity: 0.78,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });

    this.edgeMesh = new THREE.LineSegments(this.edgeGeometry, edgeMat);
    this.scene.add(this.edgeMesh);

    this._updateEdgeCurvesAndColors(true);
  }

  _buildAmbientPulses() {
    const maxInstances = 340;
    const sphereGeo = new THREE.SphereGeometry(0.48, 8, 8);
    const pulseMat = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.95,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    this.pulseInstanced = new THREE.InstancedMesh(sphereGeo, pulseMat, maxInstances);
    this.pulseInstanced.instanceMatrix.setUsage(THREE.DynamicDrawUsage);

    // Initialize ambient action potentials across edges
    this.ambientCount = Math.min(220, maxInstances);
    for (let i = 0; i < this.ambientCount; i++) {
      const edgeIdx = this.edges.length > 0 ? i % this.edges.length : 0;
      const e = this.edges[edgeIdx];
      this.ambientPulses.push({
        edgeIdx,
        t: Math.random(),
        speed: 0.16 + Math.random() * 0.24,
        forward: Math.random() > 0.35,
        color: e ? e.source.baseColor.clone() : new THREE.Color(0x00f0ff),
      });
    }

    this.maxPulseInstances = maxInstances;
    this.scene.add(this.pulseInstanced);
  }

  _buildLaserGroup() {
    this.laserGroup = new THREE.Group();
    this.scene.add(this.laserGroup);
  }

  _bindEvents() {
    const dom = this.renderer.domElement;

    this._onPointerMove = (e) => {
      const rect = dom.getBoundingClientRect();
      this.pointerNDC.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      this.pointerNDC.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      this._updateHover();
    };

    this._onPointerDown = (e) => {
      this.pointerDownPos = { x: e.clientX, y: e.clientY };
    };

    this._onPointerUp = (e) => {
      const dx = e.clientX - this.pointerDownPos.x;
      const dy = e.clientY - this.pointerDownPos.y;
      if (Math.hypot(dx, dy) > 6) return; // drag orbit, not click

      const rect = dom.getBoundingClientRect();
      this.pointerNDC.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      this.pointerNDC.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      this.raycaster.setFromCamera(this.pointerNDC, this.camera);
      const hits = this.raycaster.intersectObjects(this.hitMeshes, false);
      if (hits.length > 0) {
        const hitNodeId = hits[0].object.userData.nodeId;
        const node = this.nodeMap.get(hitNodeId);
        if (node && node.group.visible) {
          this.selectAndFocusNode(hitNodeId);
          if (this.callbacks.onSelectNode) {
            this.callbacks.onSelectNode(node.raw);
          }
        }
      }
    };

    dom.addEventListener("pointermove", this._onPointerMove);
    dom.addEventListener("pointerdown", this._onPointerDown);
    dom.addEventListener("pointerup", this._onPointerUp);

    this._onResize = () => this.resize();
    window.addEventListener("resize", this._onResize);
  }

  _updateHover() {
    this.raycaster.setFromCamera(this.pointerNDC, this.camera);
    const hits = this.raycaster.intersectObjects(this.hitMeshes, false);
    let nextHover = null;
    for (const h of hits) {
      const id = h.object.userData.nodeId;
      const node = this.nodeMap.get(id);
      if (node && node.group.visible) {
        nextHover = id;
        break;
      }
    }
    if (nextHover !== this.hoveredId) {
      this.hoveredId = nextHover;
      this.renderer.domElement.style.cursor = nextHover ? "pointer" : "grab";
    }
  }

  setLayout(mode, instant = false) {
    if (!["CORTICAL", "REACTOR", "GALAXY"].includes(mode)) return;
    this.layoutMode = mode;
    if (instant) {
      for (const n of this.nodes) {
        n.currentPos.copy(n.targets[mode]);
      }
      this._updateEdgeCurvesAndColors(true);
    }
  }

  setClusterFilter(cluster) {
    this.clusterFilter = cluster || "all";
    for (const n of this.nodes) {
      const show = this.clusterFilter === "all" || n.cluster === this.clusterFilter;
      n.group.visible = show;
      n.labelObj.visible = show && (n.isPrimaryHub || n.id === this.selectedId || n.id === this.hoveredId);
    }
  }

  setSearchHighlight(idSet, sightlinePairs = []) {
    this.searchHighlightSet = idSet && idSet.size > 0 ? new Set(idSet) : null;

    // Clear previous laser beams
    while (this.laserGroup.children.length > 0) {
      const child = this.laserGroup.children[0];
      child.geometry.dispose();
      child.material.dispose();
      this.laserGroup.remove(child);
    }

    if (sightlinePairs.length > 0) {
      for (const [aId, bId] of sightlinePairs) {
        const na = this.nodeMap.get(aId);
        const nb = this.nodeMap.get(bId);
        if (!na || !nb) continue;
        const geo = new THREE.BufferGeometry().setFromPoints([
          na.currentPos.clone(),
          nb.currentPos.clone(),
        ]);
        const mat = new THREE.LineBasicMaterial({
          color: 0x00f0ff,
          transparent: true,
          opacity: 0.92,
          blending: THREE.AdditiveBlending,
          depthWrite: false,
        });
        const line = new THREE.Line(geo, mat);
        line.userData = { aId, bId };
        this.laserGroup.add(line);
      }
    }
  }

  selectAndFocusNode(nodeId) {
    const node = this.nodeMap.get(nodeId);
    if (!node) return;
    this.selectedId = nodeId;
    this.clearTrace();

    // Smooth camera fly-to framing node from outward radial offset
    const target = node.currentPos.clone();
    const radial = target.clone();
    if (radial.lengthSq() < 4) radial.set(0, 0.3, 1);
    radial.normalize();
    const camTarget = target
      .clone()
      .addScaledVector(radial, 88)
      .add(new THREE.Vector3(-18, 18, 28));

    this.cameraFly = {
      startCam: this.camera.position.clone(),
      endCam: camTarget,
      startLook: this.controls.target.clone(),
      endLook: target,
      t: 0,
    };

    // Shockwave + fire sequential pulses along connected edges
    this.triggerShockwave(nodeId, CLUSTER_COLORS[node.cluster] ?? 0x00f0ff);
    const edgeIndices = this.nodeEdgeMap.get(nodeId) || [];
    edgeIndices.slice(0, 18).forEach((eIdx, i) => {
      const e = this.edges[eIdx];
      if (!e) return;
      e.heat = 1.0;
      const forward = e.source.id === nodeId;
      this.burstPulses.push({
        edgeIdx: eIdx,
        t: forward ? 0 : 1,
        speed: 1.05 + (i % 3) * 0.2,
        forward,
        color: node.baseColor.clone().lerp(new THREE.Color(0xffffff), 0.35),
      });
    });
  }

  clearSelection() {
    this.selectedId = null;
  }

  triggerShockwave(nodeId, colorHex = 0x00f0ff) {
    const node = this.nodeMap.get(nodeId);
    if (!node) return;
    const ringGeo = new THREE.RingGeometry(2.1, 2.42, 64);
    const ringMat = new THREE.MeshBasicMaterial({
      color: colorHex,
      transparent: true,
      opacity: 0.62,
      side: THREE.DoubleSide,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const mesh = new THREE.Mesh(ringGeo, ringMat);
    mesh.position.copy(node.currentPos);
    mesh.lookAt(this.camera.position);
    this.scene.add(mesh);

    this.shockwaves.push({
      mesh,
      mat: ringMat,
      geo: ringGeo,
      age: 0,
      duration: 0.85,
    });
  }

  clearTrace() {
    for (const id of this.traceTimerIds) clearTimeout(id);
    this.traceTimerIds = [];
    this.traceActiveIds.clear();
    this.traceEdges.clear();
  }

  runSequenceTrace(nodeIds, mode = "sequential", colorHex = 0x00f0ff, onStep) {
    this.clearTrace();
    this.selectedId = null;
    this.searchHighlightSet = null;

    if (mode === "wave") {
      // Simultaneous protective shield wave across all listed nodes
      nodeIds.forEach((id, idx) => {
        const tid = setTimeout(() => {
          this.traceActiveIds.add(id);
          const n = this.nodeMap.get(id);
          if (n) n.pulseBoost = 1.3;
          this.triggerShockwave(id, colorHex);
          const connected = this.nodeEdgeMap.get(id) || [];
          connected.forEach((eIdx) => {
            const e = this.edges[eIdx];
            if (e && (nodeIds.includes(e.source.id) || nodeIds.includes(e.target.id))) {
              this.traceEdges.add(eIdx);
              e.heat = 1.0;
            }
          });
          if (onStep) onStep(id, idx);
        }, idx * 240);
        this.traceTimerIds.push(tid);
      });
      return;
    }

    // Sequential cascade firing with traveling pulses between steps
    nodeIds.forEach((id, idx) => {
      const tid = setTimeout(() => {
        this.traceActiveIds.add(id);
        const curr = this.nodeMap.get(id);
        if (curr) {
          curr.pulseBoost = 1.5;
          this.triggerShockwave(id, CLUSTER_COLORS[curr.cluster] ?? colorHex);
        }

        if (idx > 0) {
          const prevId = nodeIds[idx - 1];
          const prevEdges = this.nodeEdgeMap.get(prevId) || [];
          let linked = false;
          for (const eIdx of prevEdges) {
            const e = this.edges[eIdx];
            if (
              e &&
              ((e.source.id === prevId && e.target.id === id) ||
                (e.target.id === prevId && e.source.id === id))
            ) {
              this.traceEdges.add(eIdx);
              e.heat = 1.0;
              const forward = e.source.id === prevId;
              this.burstPulses.push({
                edgeIdx: eIdx,
                t: forward ? 0 : 1,
                speed: 1.5,
                forward,
                color: new THREE.Color(colorHex),
              });
              linked = true;
            }
          }
          if (!linked && curr) {
            // Fire neighbor edges for visual chain
            (this.nodeEdgeMap.get(id) || []).slice(0, 4).forEach((eIdx) => {
              this.traceEdges.add(eIdx);
              if (this.edges[eIdx]) this.edges[eIdx].heat = 0.85;
            });
          }
        }

        if (onStep) onStep(id, idx);
      }, idx * 460);
      this.traceTimerIds.push(tid);
    });
  }

  setAutoOrbit(enabled) {
    this.autoOrbit = Boolean(enabled);
    this.controls.autoRotate = this.autoOrbit;
  }

  resetCamera() {
    this.selectedId = null;
    this.searchHighlightSet = null;
    this.clearTrace();
    this.setSearchHighlight(null, []);
    this.cameraFly = {
      startCam: this.camera.position.clone(),
      endCam: new THREE.Vector3(0, 34, 178),
      startLook: this.controls.target.clone(),
      endLook: new THREE.Vector3(0, 4, 0),
      t: 0,
    };
  }

  resize() {
    if (this.disposed) return;
    const width = Math.max(this.container.clientWidth, 320);
    const height = Math.max(this.container.clientHeight, 320);
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height);
    this.composer.setSize(width, height);
    this.bloomPass.setSize(width, height);
    this.labelRenderer.setSize(width, height);
  }

  _updateEdgeCurvesAndColors(forceGeom = false) {
    const dimColor = new THREE.Color(0x0c1828);
    const activeCyan = new THREE.Color(0x00f0ff);
    const activeGold = new THREE.Color(0xffb020);
    const selectedNeighbors = this.selectedId ? this.adjacency.get(this.selectedId) : null;

    let posPtr = 0;
    let colPtr = 0;

    for (let i = 0; i < this.edges.length; i++) {
      const e = this.edges[i];
      const sVisible = e.source.group.visible;
      const tVisible = e.target.group.visible;
      const visible = sVisible && tVisible;

      const p0 = e.source.currentPos;
      const p2 = e.target.currentPos;

      if (forceGeom || this.isMorphing) {
        const dist = p0.distanceTo(p2);
        const mid = p0.clone().add(p2).multiplyScalar(0.5);
        mid.addScaledVector(e.arcDir, Math.min(dist * 0.2, 20));
        e.curve.v0.copy(p0);
        e.curve.v1.copy(mid);
        e.curve.v2.copy(p2);

        let prevPt = p0;
        for (let s = 1; s <= CURVE_SEGMENTS; s++) {
          const pt = e.curve.getPoint(s / CURVE_SEGMENTS);
          this.edgePositions[posPtr++] = prevPt.x;
          this.edgePositions[posPtr++] = prevPt.y;
          this.edgePositions[posPtr++] = prevPt.z;
          this.edgePositions[posPtr++] = pt.x;
          this.edgePositions[posPtr++] = pt.y;
          this.edgePositions[posPtr++] = pt.z;
          prevPt = pt;
        }
      }

      // Compute edge color highlight level
      let intensity = visible ? 0.24 : 0.0;
      let edgeColor = e.source.baseColor.clone().lerp(e.target.baseColor, 0.5);

      if (visible) {
        if (this.traceEdges.has(i) || e.heat > 0.08) {
          intensity = 0.85 + Math.min(e.heat, 1.0) * 0.65;
          edgeColor = activeCyan.clone().lerp(activeGold, 0.3);
        } else if (this.selectedId) {
          const touchesSel =
            e.source.id === this.selectedId || e.target.id === this.selectedId;
          intensity = touchesSel ? 0.92 : 0.06;
          if (touchesSel) edgeColor.lerp(activeCyan, 0.4);
        } else if (this.hoveredId) {
          const touchesHover =
            e.source.id === this.hoveredId || e.target.id === this.hoveredId;
          intensity = touchesHover ? 0.85 : 0.14;
        } else if (this.searchHighlightSet) {
          const bothMatched =
            this.searchHighlightSet.has(e.source.id) &&
            this.searchHighlightSet.has(e.target.id);
          const oneMatched =
            this.searchHighlightSet.has(e.source.id) ||
            this.searchHighlightSet.has(e.target.id);
          intensity = bothMatched ? 0.9 : oneMatched ? 0.35 : 0.05;
        } else if (selectedNeighbors) {
          intensity = 0.22;
        }
      }

      const finalCol = visible ? dimColor.clone().lerp(edgeColor, Math.min(intensity, 1)) : dimColor;
      const mul = visible ? Math.max(intensity, 0.12) : 0.0;

      for (let s = 0; s < CURVE_SEGMENTS * 2; s++) {
        this.edgeColors[colPtr++] = finalCol.r * mul;
        this.edgeColors[colPtr++] = finalCol.g * mul;
        this.edgeColors[colPtr++] = finalCol.b * mul;
      }
    }

    if (forceGeom || this.isMorphing) {
      this.edgePosAttr.needsUpdate = true;
    }
    this.edgeColAttr.needsUpdate = true;
  }

  _animate() {
    if (this.disposed) return;
    requestAnimationFrame(() => this._animate());

    const dt = Math.min(this.clock.getDelta(), 0.05);
    this.elapsed += dt;

    // 1. Dust ambient drift
    if (this.dustField) {
      this.dustField.rotation.y += dt * 0.018;
      this.dustField.rotation.x = Math.sin(this.elapsed * 0.08) * 0.04;
    }

    // 2. Cortical Shell & Reactor Rings transitions
    const showCortical = this.layoutMode === "CORTICAL";
    const showReactor = this.layoutMode === "REACTOR";
    if (this.corticalGroup) {
      const targetScale = showCortical ? 1 + 0.018 * Math.sin(this.elapsed * 1.4) : 0.01;
      const s = THREE.MathUtils.lerp(this.corticalGroup.scale.x, targetScale, 1 - Math.exp(-5 * dt));
      this.corticalGroup.scale.setScalar(s);
      this.corticalGroup.visible = s > 0.05;
      if (this.corticalGroup.visible) {
        this.corticalGroup.rotation.y = Math.sin(this.elapsed * 0.16) * 0.05;
      }
    }
    if (this.reactorGroup) {
      const targetScale = showReactor ? 1 : 0.01;
      const s = THREE.MathUtils.lerp(this.reactorGroup.scale.x, targetScale, 1 - Math.exp(-5.5 * dt));
      this.reactorGroup.scale.setScalar(s);
      this.reactorGroup.visible = s > 0.05;
      if (this.reactorGroup.visible) {
        for (const ring of this.reactorRings) {
          const [sx, sy, sz] = ring.userData.speed;
          ring.rotation.x += sx * dt;
          ring.rotation.y += sy * dt;
          ring.rotation.z += sz * dt;
        }
      }
    }

    // 3. Smooth damped node morphing + multi-layer holographic rotation
    let maxMove = 0;
    const lerpAlpha = 1 - Math.exp(-5.4 * dt);
    const activeNeighbors = this.selectedId ? this.adjacency.get(this.selectedId) : null;

    for (const n of this.nodes) {
      const dest = n.targets[this.layoutMode];
      const distSq = n.currentPos.distanceToSquared(dest);
      if (distSq > 0.002) {
        n.currentPos.lerp(dest, lerpAlpha);
        maxMove = Math.max(maxMove, distSq);
      }

      if (n.pulseBoost > 0) {
        n.pulseBoost = Math.max(0, n.pulseBoost - dt * 1.1);
      }

      const isSelected = n.id === this.selectedId;
      const isHovered = n.id === this.hoveredId;
      const isTraceActive = this.traceActiveIds.has(n.id);
      const isSearchHit = this.searchHighlightSet ? this.searchHighlightSet.has(n.id) : false;

      let focusFactor = 1.0;
      if (this.selectedId) {
        focusFactor = isSelected ? 1.45 : activeNeighbors.has(n.id) ? 1.08 : 0.24;
      } else if (this.searchHighlightSet) {
        focusFactor = isSearchHit ? 1.4 : 0.22;
      } else if (this.traceActiveIds.size > 0) {
        focusFactor = isTraceActive ? 1.45 : 0.35;
      }

      const spinRate = isSelected || isHovered || isTraceActive ? 2.8 : 0.65;
      n.coreMesh.rotation.y += dt * 0.45 * spinRate;
      n.cageMesh.rotation.y -= dt * 0.72 * spinRate;
      n.cageMesh.rotation.x += dt * 0.31 * spinRate;
      n.lockRing.rotation.z += dt * 1.15 * spinRate;

      const lockTargetScale = isHovered || isSelected || isTraceActive ? 1.45 : 1.0;
      n.lockRing.scale.setScalar(
        THREE.MathUtils.lerp(n.lockRing.scale.x, lockTargetScale, lerpAlpha * 1.4)
      );

      n.coreMat.emissiveIntensity =
        (0.95 + n.pulseBoost * 1.15 + (isSelected || isHovered ? 0.65 : 0)) *
        (focusFactor < 0.5 ? 0.35 : 1.0);
      n.coreMat.opacity = focusFactor < 0.5 ? 0.35 : 0.96;
      n.cageMat.opacity = focusFactor < 0.5 ? 0.12 : isSelected || isHovered ? 0.85 : 0.44;
      n.lockMat.opacity = focusFactor < 0.5 ? 0.08 : isSelected || isHovered ? 0.88 : 0.32;

      const targetNodeScale =
        n.baseScale *
        (isSelected || isHovered ? 1.24 : 1 + n.pulseBoost * 0.22) *
        (1 + 0.04 * Math.sin(this.elapsed * 2.1 + n.phase));
      n.group.scale.setScalar(THREE.MathUtils.lerp(n.group.scale.x, targetNodeScale, lerpAlpha));

      // Label visibility & state
      if (n.group.visible) {
        const showLabel =
          isSelected ||
          isHovered ||
          isTraceActive ||
          isSearchHit ||
          (n.isPrimaryHub && !this.selectedId && !this.searchHighlightSet);
        n.labelObj.visible = showLabel;
        n.labelEl.classList.toggle("active", isSelected || isHovered || isTraceActive || isSearchHit);
      }
    }

    this.isMorphing = maxMove > 0.004;

    // 4. Decay edge heat & refresh merged edges
    for (const e of this.edges) {
      if (e.heat > 0) e.heat = Math.max(0, e.heat - dt * 0.68);
    }
    this._updateEdgeCurvesAndColors(false);

    // 5. Update Laser Sightlines during morph
    if (this.laserGroup.children.length > 0 && this.isMorphing) {
      for (const line of this.laserGroup.children) {
        const na = this.nodeMap.get(line.userData.aId);
        const nb = this.nodeMap.get(line.userData.bId);
        if (na && nb) {
          line.geometry.setFromPoints([na.currentPos.clone(), nb.currentPos.clone()]);
        }
      }
    }

    // 6. Animate Travelling Action Potentials (Ambient + Bursts)
    const dummy = new THREE.Object3D();
    let instanceIdx = 0;

    // Prioritize high-energy burst pulses
    for (let b = this.burstPulses.length - 1; b >= 0; b--) {
      const p = this.burstPulses[b];
      p.t += (p.forward ? 1 : -1) * p.speed * dt;
      if (p.t < 0 || p.t > 1) {
        this.burstPulses.splice(b, 1);
        continue;
      }
      if (instanceIdx < this.maxPulseInstances) {
        const e = this.edges[p.edgeIdx];
        if (e && e.source.group.visible && e.target.group.visible) {
          dummy.position.copy(e.curve.getPoint(p.t));
          dummy.scale.setScalar(1.9);
          dummy.updateMatrix();
          this.pulseInstanced.setMatrixAt(instanceIdx, dummy.matrix);
          this.pulseInstanced.setColorAt(instanceIdx, p.color);
          instanceIdx++;
        }
      }
    }

    const boostSpeed = this.traceActiveIds.size > 0 || this.selectedId ? 1.8 : 1.0;
    for (let i = 0; i < this.ambientPulses.length && instanceIdx < this.maxPulseInstances; i++) {
      const p = this.ambientPulses[i];
      p.t += (p.forward ? 1 : -1) * p.speed * boostSpeed * dt;
      if (p.t > 1) {
        p.t = 0;
        p.edgeIdx = (p.edgeIdx + 7) % Math.max(this.edges.length, 1);
      } else if (p.t < 0) {
        p.t = 1;
        p.edgeIdx = (p.edgeIdx + 11) % Math.max(this.edges.length, 1);
      }
      const e = this.edges[p.edgeIdx];
      if (!e || !e.source.group.visible || !e.target.group.visible) continue;

      dummy.position.copy(e.curve.getPoint(p.t));
      const pulseScale = this.traceEdges.has(p.edgeIdx) ? 1.35 : 0.72;
      dummy.scale.setScalar(pulseScale);
      dummy.updateMatrix();
      this.pulseInstanced.setMatrixAt(instanceIdx, dummy.matrix);
      this.pulseInstanced.setColorAt(instanceIdx, p.color);
      instanceIdx++;
    }

    this.pulseInstanced.count = instanceIdx;
    this.pulseInstanced.instanceMatrix.needsUpdate = true;
    if (this.pulseInstanced.instanceColor) {
      this.pulseInstanced.instanceColor.needsUpdate = true;
    }

    // 7. Shockwaves expansion
    for (let i = this.shockwaves.length - 1; i >= 0; i--) {
      const sw = this.shockwaves[i];
      sw.age += dt;
      const p = sw.age / sw.duration;
      if (p >= 1) {
        this.scene.remove(sw.mesh);
        sw.geo.dispose();
        sw.mat.dispose();
        this.shockwaves.splice(i, 1);
        continue;
      }
      const easeOut = 1 - Math.pow(1 - p, 3);
      sw.mesh.scale.setScalar(1 + easeOut * 5.2);
      sw.mesh.lookAt(this.camera.position);
      sw.mat.opacity = (1 - p) * 0.62;
    }

    // 8. Smooth Camera Fly-To
    if (this.cameraFly) {
      this.cameraFly.t = Math.min(1, this.cameraFly.t + dt * 1.45);
      const ease = 1 - Math.pow(1 - this.cameraFly.t, 3);
      this.camera.position.lerpVectors(this.cameraFly.startCam, this.cameraFly.endCam, ease);
      this.controls.target.lerpVectors(this.cameraFly.startLook, this.cameraFly.endLook, ease);
      if (this.cameraFly.t >= 1) this.cameraFly = null;
    }

    this.controls.update();
    this.composer.render();
    this.labelRenderer.render(this.scene, this.camera);
  }

  dispose() {
    this.disposed = true;
    this.clearTrace();
    window.removeEventListener("resize", this._onResize);
    this.renderer.domElement.removeEventListener("pointermove", this._onPointerMove);
    this.renderer.domElement.removeEventListener("pointerdown", this._onPointerDown);
    this.renderer.domElement.removeEventListener("pointerup", this._onPointerUp);
    this.controls.dispose();
    this.composer.dispose();
    this.renderer.dispose();
  }
}
