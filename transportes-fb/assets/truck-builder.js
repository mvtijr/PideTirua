/**
 * Truck 3D Engine - Transportes Fuentealba Bastida
 * Modelado procedural, shaders fotorrealistas y controles de cámara para Three.js
 */
(function(window) {
  'use strict';

  function createTruck3D(canvasElement, options) {
    if (!canvasElement || typeof THREE === 'undefined') return null;

    options = options || {};
    var PI = Math.PI;
    var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

    var renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas: canvasElement, antialias: true, alpha: true, powerPreference: 'high-performance' });
    } catch (e) {
      console.warn('WebGL not supported for truck viewer', e);
      return null;
    }

    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = options.exposure || 1.12;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    var scene = new THREE.Scene();
    var fov = options.fov || 30;
    var camera = new THREE.PerspectiveCamera(fov, 1, 0.1, 150);
    var controls = new THREE.OrbitControls(camera, canvasElement);
    
    var targetY = options.targetY !== undefined ? options.targetY : 1.4;
    controls.target.set(0.2, targetY, 0);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.enablePan = !!options.enablePan;
    controls.enableZoom = options.enableZoom !== undefined ? options.enableZoom : true;
    controls.minDistance = options.minDistance || 4;
    controls.maxDistance = options.maxDistance || 35;
    controls.maxPolarAngle = PI / 2 - 0.02;
    controls.autoRotate = options.autoRotate !== undefined ? options.autoRotate : !reduceMotion;
    controls.autoRotateSpeed = options.autoRotateSpeed || 1.4;

    function col(h) { return new THREE.Color(h).convertSRGBToLinear(); }

    /* ---------- Entorno de estudio: cielo degradado y cajas de luz ---------- */
    (function buildEnvironment() {
      var envScene = new THREE.Scene();
      var skyGeo = new THREE.SphereGeometry(40, 36, 18);
      var p = skyGeo.attributes.position, colors = [];
      var top = col(0xcfe0f2), hor = col(0xf4f6f8), low = col(0x4f555c), c = new THREE.Color();
      for (var i = 0; i < p.count; i++) {
        var t = p.getY(i) / 40;
        if (t >= 0) { c.copy(hor).lerp(top, Math.pow(t, 0.55)); }
        else { c.copy(hor).lerp(low, Math.min(1, Math.pow(-t, 0.45) * 1.4)); }
        colors.push(c.r, c.g, c.b);
      }
      skyGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
      envScene.add(new THREE.Mesh(skyGeo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));

      var bright = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 1, 1).multiplyScalar(7), side: THREE.DoubleSide });
      function panel(w, h, x, y, z, rx, ry) {
        var m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), bright);
        m.position.set(x, y, z); m.rotation.set(rx, ry, 0);
        envScene.add(m);
      }
      panel(16, 9, 0, 20, 0, PI / 2, 0);        // luz cenital
      panel(26, 5, 0, 8, 17, 0, 0);             // tira lateral
      panel(26, 3, 0, 4, -17, 0, 0);            // tira lateral baja
      panel(8, 6, 18, 9, 0, 0, PI / 2);         // luz frontal
      panel(8, 5, -18, 7, 0, 0, PI / 2);        // luz trasera

      var pm = new THREE.PMREMGenerator(renderer);
      scene.environment = pm.fromScene(envScene, 0.03).texture;
      pm.dispose();
    })();

    /* ---------- Luces ---------- */
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8b95a1, 0.18));
    var sun = new THREE.DirectionalLight(0xffffff, 1.5);
    sun.position.set(6, 11, 5);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    var sc = sun.shadow.camera;
    sc.left = -8; sc.right = 8; sc.top = 8; sc.bottom = -8; sc.near = 1; sc.far = 30;
    sun.shadow.bias = -0.0004;
    scene.add(sun);
    var inner = new THREE.PointLight(0xffffff, 0.6, 5);
    inner.position.set(-0.6, 2.8, 0);
    scene.add(inner);

    /* ---------- Suelo y sombra de contacto ---------- */
    var ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.22 }));
    ground.rotation.x = -PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    (function contactShadow() {
      var cv = document.createElement('canvas');
      cv.width = cv.height = 256;
      var cx = cv.getContext('2d');
      var g = cx.createRadialGradient(128, 128, 8, 128, 128, 128);
      g.addColorStop(0, 'rgba(0,0,0,0.85)');
      g.addColorStop(0.55, 'rgba(0,0,0,0.45)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      cx.fillStyle = g;
      cx.fillRect(0, 0, 256, 256);
      var tex = new THREE.CanvasTexture(cv);
      var m = new THREE.Mesh(
        new THREE.PlaneGeometry(8.6, 3.8),
        new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0.55 })
      );
      m.rotation.x = -PI / 2;
      m.position.set(0.2, 0.012, 0);
      scene.add(m);
    })();

    /* ---------- Materiales ---------- */
    function std(hex, rough, metal, extra) {
      var o = { color: col(hex), roughness: rough, metalness: metal };
      if (extra) for (var k in extra) o[k] = extra[k];
      return new THREE.MeshStandardMaterial(o);
    }
    var paint = new THREE.MeshPhysicalMaterial({
      color: col(options.initialPaintColor || '#f2f3f1'),
      roughness: 0.3, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.08
    });
    var glass = std(0x222c38, 0.05, 1, { side: THREE.DoubleSide });
    var frameBlack = std(0x0c0d0f, 0.6, 0, { side: THREE.DoubleSide });
    var plastic = std(0x17191c, 0.55, 0.05);
    var rubber = std(0x15161a, 0.95, 0, { side: THREE.DoubleSide });
    var chrome = std(0xe9edf0, 0.12, 1);
    var rimMat = std(0xd6dbe0, 0.35, 0.85, { side: THREE.DoubleSide });
    var darkSteel = std(0x3b4148, 0.5, 0.6);
    var lampLens = std(0xf4f7fa, 0.08, 0.2, { emissive: col(0xfff1cc), emissiveIntensity: 0.2 });
    var amber = std(0xff8a00, 0.3, 0, { emissive: col(0xff7a00), emissiveIntensity: 0.5 });
    var redLens = std(0xc41e1e, 0.25, 0, { emissive: col(0xc01010), emissiveIntensity: 0.4 });
    var lampMats = [
      { m: lampLens, off: 0.2, on: 2.6 },
      { m: amber, off: 0.5, on: 2.2 },
      { m: redLens, off: 0.4, on: 2.4 }
    ];
    var liner = std(0xd9dde1, 0.85, 0, { envMapIntensity: 0.35 });
    var floorMat = std(0x8f959c, 0.8, 0.1, { envMapIntensity: 0.35 });
    var cardboard = std(0xb08a52, 0.9, 0, { envMapIntensity: 0.35 });
    var seamMat = std(0x1b2025, 0.8, 0);
    var white = std(0xf1f1f1, 0.5, 0);
    var redTape = std(0xb3141c, 0.5, 0);

    var truck = new THREE.Group();
    scene.add(truck);

    /* ---------- Ayudas de Geometría ---------- */
    function place(mesh, x, y, z, parent, shadow) {
      mesh.position.set(x, y, z);
      if (shadow !== false) { mesh.castShadow = true; mesh.receiveShadow = true; }
      (parent || truck).add(mesh);
      return mesh;
    }
    function box(w, h, d, mat, x, y, z, parent, shadow) {
      return place(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat), x, y, z, parent, shadow);
    }
    function cyl(r, len, mat, x, y, z, axis, parent, shadow) {
      var m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 20), mat);
      if (axis === 'x') m.rotation.z = PI / 2;
      if (axis === 'z') m.rotation.x = PI / 2;
      return place(m, x, y, z, parent, shadow);
    }
    function rrShape(w, h, r) {
      var s = new THREE.Shape(), x = -w / 2, y = -h / 2;
      s.moveTo(x + r, y);
      s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
      s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
      s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
      return s;
    }
    function rbox(w, h, d, r, mat, x, y, z, parent, shadow) {
      var iw = Math.max(w - 2 * r, 0.004), ih = Math.max(h - 2 * r, 0.004), id = Math.max(d - 2 * r, 0.004);
      var g = new THREE.ExtrudeGeometry(rrShape(iw, ih, Math.min(r * 0.6, iw / 2, ih / 2)), {
        depth: id, bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: 3, curveSegments: 4
      });
      g.translate(0, 0, -id / 2);
      return place(new THREE.Mesh(g, mat), x, y, z, parent, shadow);
    }
    function poly(points, mat, z) {
      var s = new THREE.Shape();
      points.forEach(function (p, i) { if (i) s.lineTo(p[0], p[1]); else s.moveTo(p[0], p[1]); });
      s.closePath();
      var m = new THREE.Mesh(new THREE.ShapeGeometry(s), mat);
      m.position.z = z;
      truck.add(m);
      return m;
    }

    /* ---------- Bajos del camión ---------- */
    box(5.5, 0.16, 0.9, plastic, 0.3, 0.78, 0);                           // largueros
    box(0.1, 0.18, 2.0, darkSteel, -2.86, 0.72, 0);                       // defensa trasera
    [-0.95, -0.76, -0.57, -0.38, -0.19, 0, 0.19, 0.38, 0.57, 0.76, 0.95].forEach(function (z, i) {
      box(0.014, 0.12, 0.17, i % 2 ? white : redTape, -2.922, 0.72, z, truck, false);   // cinta reflectante
    });
    cyl(0.22, 0.95, darkSteel, 0.3, 0.6, 0.7, 'x');                       // tanque combustible
    cyl(0.15, 0.7, darkSteel, 0.95, 0.62, -0.62, 'x');                    // tanque de aire
    cyl(0.04, 1.9, darkSteel, 0.25, 0.56, 0, 'x', truck, false);          // cardán
    [0.55, -0.55].forEach(function (z) {
      box(1.3, 0.045, 0.1, darkSteel, 2.2, 0.62, z);                      // ballestas delanteras
      box(1.6, 0.045, 0.1, darkSteel, -0.7, 0.62, z);                     // ballestas traseras
    });
    var diff = new THREE.Mesh(new THREE.SphereGeometry(0.17, 20, 14), darkSteel);
    place(diff, -0.7, 0.45, 0);

    /* ---------- Cabina ---------- */
    var prof = new THREE.Shape();
    prof.moveTo(1.3, 0.9);
    prof.lineTo(3.0, 0.9);
    prof.lineTo(3.0, 1.5);
    prof.lineTo(2.8, 2.3);
    prof.quadraticCurveTo(2.76, 2.38, 2.62, 2.38);
    prof.lineTo(1.3, 2.38);
    prof.closePath();
    var cabGeo = new THREE.ExtrudeGeometry(prof, {
      depth: 1.9, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 5, curveSegments: 8
    });
    cabGeo.translate(0, 0, -0.95);
    place(new THREE.Mesh(cabGeo, paint), 0, 0, 0);

    // Parabrisas curvo e inclinado
    var wsGroup = new THREE.Group();
    wsGroup.position.set(2.955, 1.95, 0);
    wsGroup.rotation.z = Math.atan(0.25);
    truck.add(wsGroup);
    function bentPlane(w, h, bend) {
      var g = new THREE.PlaneGeometry(w, h, 16, 1), p = g.attributes.position;
      for (var i = 0; i < p.count; i++) {
        var u = p.getX(i) / (w / 2);
        p.setZ(i, -bend * u * u);
      }
      g.computeVertexNormals();
      return g;
    }
    var wsFrame = new THREE.Mesh(bentPlane(1.84, 0.74, 0.02), frameBlack);
    wsFrame.rotation.y = PI / 2; wsFrame.position.x = 0.003;
    wsGroup.add(wsFrame);
    var wsGlass = new THREE.Mesh(bentPlane(1.72, 0.66, 0.02), glass);
    wsGlass.rotation.y = PI / 2; wsGlass.position.x = 0.007;
    wsGroup.add(wsGlass);
    [-0.32, 0.38].forEach(function (z) {                                  // limpiaparabrisas
      var w = box(0.008, 0.016, 0.5, plastic, 0.012, -0.26, z, wsGroup, false);
      w.rotation.x = z < 0 ? 0.12 : 0.12;
    });

    // Laterales de la cabina
    [1, -1].forEach(function (s) {
      var zf = s * 1.0105;
      poly([[1.94, 1.59], [2.9, 1.59], [2.77, 2.25], [1.94, 2.25]], frameBlack, zf + s * 0.0006);
      poly([[1.99, 1.63], [2.87, 1.63], [2.75, 2.2], [1.99, 2.2]], glass, zf + s * 0.002);
      box(0.012, 1.45, 0.012, seamMat, 1.9, 1.62, s * 1.012, truck, false);        // costura puerta trasera
      box(0.012, 0.66, 0.012, seamMat, 2.93, 1.27, s * 1.012, truck, false);       // costura puerta delantera
      box(1.03, 0.012, 0.012, seamMat, 2.415, 0.96, s * 1.012, truck, false);      // costura inferior
      rbox(0.2, 0.04, 0.04, 0.012, plastic, 2.12, 1.5, s * 1.03, truck, false);    // manilla
      var arch = new THREE.Mesh(new THREE.CircleGeometry(0.56, 28, 0, PI), frameBlack);
      arch.position.set(2.2, 0.452, s * 1.0115);
      truck.add(arch);
      var lip = new THREE.Mesh(new THREE.TorusGeometry(0.575, 0.032, 8, 32, PI), paint);
      place(lip, 2.2, 0.452, s * 1.016);
      box(0.42, 0.04, 0.2, plastic, 1.45, 0.58, s * 1.1);                           // estribo
      box(0.03, 0.03, 0.27, darkSteel, 2.93, 1.78, s * 1.14, truck, false);        // brazo espejo
      box(0.03, 0.03, 0.27, darkSteel, 2.93, 2.2, s * 1.14, truck, false);
      rbox(0.1, 0.62, 0.2, 0.025, plastic, 2.95, 1.99, s * 1.3);
      box(0.008, 0.54, 0.15, chrome, 2.896, 1.99, s * 1.3, truck, false);
      rbox(0.08, 0.3, 0.58, 0.02, plastic, 3.07, 1.12, s * 0.72);                  // faro
      rbox(0.03, 0.24, 0.5, 0.012, lampLens, 3.108, 1.13, s * 0.72, truck, false);
      cyl(0.07, 0.03, plastic, 3.118, 1.15, s * 0.82, 'x', truck, false);
      cyl(0.07, 0.03, plastic, 3.118, 1.15, s * 0.62, 'x', truck, false);
      box(0.02, 0.05, 0.22, amber, 3.12, 1.03, s * 0.72, truck, false);
      box(0.02, 0.05, 0.12, amber, 2.95, 0.98, s * 1.02, truck, false);
      cyl(0.06, 0.03, lampLens, 3.35, 0.62, s * 0.8, 'x', truck, false);            // antiniebla
    });

    // Frente
    box(0.04, 0.34, 0.74, plastic, 3.075, 1.12, 0, truck, false);
    [1.01, 1.09, 1.17, 1.25].forEach(function (y) { box(0.02, 0.022, 0.72, chrome, 3.1, y, 0, truck, false); });
    box(0.03, 0.045, 1.18, chrome, 3.08, 1.34, 0, truck, false);
    rbox(0.36, 0.46, 2.06, 0.06, plastic, 3.16, 0.64, 0);
    box(0.02, 0.1, 0.95, frameBlack, 3.342, 0.77, 0, truck, false);
    box(0.012, 0.15, 0.42, white, 3.342, 0.53, 0, truck, false);
    [-0.5, 0, 0.5].forEach(function (z) { box(0.05, 0.06, 0.12, amber, 2.72, 2.46, z, truck, false); });

    /* ---------- Ruedas ---------- */
    var R = 0.452;
    function tireGeo(w) {
      var h = w / 2, pts = [
        [0.265, -h], [0.36, -h], [0.41, -h + 0.008], [0.44, -h + 0.03], [R, -h + 0.06],
        [R, h - 0.06], [0.44, h - 0.03], [0.41, h - 0.008], [0.36, h], [0.265, h]
      ].map(function (p) { return new THREE.Vector2(p[0], p[1]); });
      return new THREE.LatheGeometry(pts, 48);
    }
    function makeWheel(w, side) {
      var g = new THREE.Group(), h = w / 2, i, a;
      var tire = new THREE.Mesh(tireGeo(w), rubber);
      tire.castShadow = true;
      g.add(tire);
      var barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, w + 0.01, 32, 1, true), rimMat);
      g.add(barrel);
      var disc = new THREE.Mesh(new THREE.CylinderGeometry(0.262, 0.262, 0.02, 32), rimMat);
      disc.position.y = side * (h - 0.045);
      g.add(disc);
      var ring = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.013, 8, 32), rimMat);
      ring.rotation.x = PI / 2; ring.position.y = side * (h + 0.003);
      g.add(ring);
      var hub = new THREE.Mesh(new THREE.CylinderGeometry(0.095, 0.095, 0.06, 20), chrome);
      hub.position.y = side * (h - 0.012);
      g.add(hub);
      var faceY = side * (h - 0.035);
      for (i = 0; i < 8; i++) {
        a = i / 8 * PI * 2;
        var nut = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.03, 6), darkSteel);
        nut.position.set(Math.cos(a) * 0.15, side * (h - 0.026), Math.sin(a) * 0.15);
        g.add(nut);
      }
      for (i = 0; i < 6; i++) {
        a = i / 6 * PI * 2 + 0.26;
        var hole = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.006, 12), frameBlack);
        hole.position.set(Math.cos(a) * 0.205, faceY + side * 0.0105, Math.sin(a) * 0.205);
        g.add(hole);
      }
      g.rotation.x = PI / 2;
      return g;
    }
    function addWheel(x, z, w, side) {
      var wh = makeWheel(w, side);
      wh.position.set(x, R, z);
      truck.add(wh);
    }
    [1, -1].forEach(function (s) {
      addWheel(2.2, s * 0.95, 0.28, s);
      addWheel(-0.7, s * 0.72, 0.25, s);
      addWheel(-0.7, s * 0.98, 0.25, s);
      var mg = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.52, 0.72, 24, 1, true, PI / 2, PI), rubber);
      mg.rotation.x = PI / 2;
      place(mg, -0.7, R, s * 0.85);
      box(0.025, 0.34, 0.5, rubber, -1.24, 0.5, s * 0.98);
    });
    [2.2, -0.7].forEach(function (x) { cyl(0.07, 2.0, darkSteel, x, R, 0, 'z', truck, false); });

    /* ---------- Caja de carga (hueca, con nervaduras) ---------- */
    var bx0 = -2.7, bx1 = 1.2, bw = 2.2, by0 = 0.95, bh = 2.2, t = 0.06;
    var bxc = (bx0 + bx1) / 2, blen = bx1 - bx0, byc = by0 + bh / 2, btop = by0 + bh;
    box(blen, 0.08, bw, floorMat, bxc, by0 + 0.04, 0);
    box(blen, t, bw, paint, bxc, btop - t / 2, 0);
    box(blen, bh, t, paint, bxc, byc, bw / 2 - t / 2);
    box(blen, bh, t, paint, bxc, byc, -bw / 2 + t / 2);
    box(t, bh, bw, paint, bx1 - t / 2, byc, 0);
    // forros interiores
    box(blen - 0.1, bh - 0.2, 0.01, liner, bxc, byc + 0.04, bw / 2 - t - 0.005, truck, false);
    box(blen - 0.1, bh - 0.2, 0.01, liner, bxc, byc + 0.04, -bw / 2 + t + 0.005, truck, false);
    box(blen - 0.1, 0.01, bw - 0.2, liner, bxc, btop - t - 0.005, 0, truck, false);
    box(0.01, bh - 0.2, bw - 0.2, liner, bx1 - t - 0.005, byc + 0.04, 0, truck, false);
    // carga interior
    box(0.8, 0.8, 0.9, cardboard, 0.7, 1.43, -0.55);
    box(0.8, 0.65, 0.8, cardboard, 0.7, 1.355, 0.5);
    box(0.5, 0.45, 0.5, cardboard, -0.1, 1.255, -0.6);
    // nervaduras y molduras
    [1, -1].forEach(function (s) {
      for (var x = bx0 + 0.45; x < bx1 - 0.2; x += 0.45) {
        box(0.06, bh - 0.3, 0.03, paint, x, byc, s * (bw / 2 + 0.012), truck, false);
      }
      box(blen, 0.1, 0.04, darkSteel, bxc, by0 + 0.1, s * (bw / 2 + 0.015), truck, false);
      box(blen, 0.06, 0.04, paint, bxc, btop - 0.12, s * (bw / 2 + 0.015), truck, false);
      cyl(0.04, bh + 0.02, paint, bx1, byc, s * (bw / 2), 'y');
      cyl(0.04, blen + 0.04, paint, bxc, btop, s * (bw / 2), 'x');
    });
    cyl(0.04, bw + 0.04, paint, bx1, btop, 0, 'z');
    cyl(0.04, bw + 0.04, paint, bx0, btop, 0, 'z');
    [-1, 0, 1].forEach(function (k) { box(0.05, 0.07, 0.14, amber, bx1 + 0.015, btop + 0.06, k * 0.85, truck, false); });

    // Puertas traseras con bisagra
    function makeDoor(side) {
      var pivot = new THREE.Group();
      pivot.position.set(bx0, 2.06, side * (bw / 2));
      box(t, 2.06, 1.085, paint, -t / 2, 0, -side * 0.5425, pivot);
      box(0.02, 1.8, 0.05, paint, -t - 0.008, 0, -side * 0.3, pivot, false);
      box(0.02, 1.8, 0.05, paint, -t - 0.008, 0, -side * 0.8, pivot, false);
      cyl(0.013, 1.9, chrome, -t - 0.03, 0, -side * 0.97, 'y', pivot, false);
      box(0.05, 0.16, 0.03, darkSteel, -t - 0.045, 0, -side * 0.97, pivot, false);
      rbox(0.04, 0.3, 0.1, 0.01, redLens, -t - 0.012, -0.8, -side * 0.14, pivot, false);
      [-0.7, 0, 0.7].forEach(function (y) { cyl(0.028, 0.2, darkSteel, -t / 2, y, 0, 'y', pivot, false); });
      truck.add(pivot);
      return pivot;
    }
    var doorP = makeDoor(1);
    var doorN = makeDoor(-1);

    /* ---------- Cámara y Vistas ---------- */
    var scaleFactor = options.scaleFactor || 1.0;
    var views = {
      front: [9.5 * scaleFactor, 2.2 * scaleFactor, 0.001],
      side: [0.001, 2.4 * scaleFactor, 10.5 * scaleFactor],
      rear: [-10.5 * scaleFactor, 2.6 * scaleFactor, 0.001],
      top: [0.001, 13.5 * scaleFactor, 0.001],
      start: [(options.startX || 8) * scaleFactor, (options.startY || 3.6) * scaleFactor, (options.startZ || 8) * scaleFactor]
    };

    var tween = null;
    function fit() {
      var w = canvasElement.clientWidth || 300;
      var h = canvasElement.clientHeight || 300;
      var a = w / Math.max(h, 1);
      return Math.max(1, Math.pow(1.25 / a, 0.7));
    }

    function goTo(name, instant) {
      var v = views[name] || views.start;
      var k = fit();
      var end = new THREE.Vector3(v[0] * k, v[1] * (name === 'top' ? k : Math.max(1, k * 0.8)), v[2] * k);
      if (instant) {
        camera.position.copy(end);
        controls.update();
        return;
      }
      tween = { from: camera.position.clone(), to: end, t0: performance.now(), dur: 750 };
    }
    function ease(p) { return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
    controls.addEventListener('start', function () { tween = null; });

    /* ---------- Estados y Controles Públicos ---------- */
    var doorTarget = options.initialDoorOpen ? 1 : 0;
    var door = doorTarget;
    var lightsOn = false;

    function setDoor(target) {
      doorTarget = target ? 1 : 0;
      return doorTarget;
    }
    function toggleDoor() {
      return setDoor(!doorTarget);
    }
    function setLights(on) {
      lightsOn = !!on;
      lampMats.forEach(function (l) { l.m.emissiveIntensity = lightsOn ? l.on : l.off; });
      return lightsOn;
    }
    function toggleLights() {
      return setLights(!lightsOn);
    }
    function setSpin(on) {
      controls.autoRotate = !!on;
      return controls.autoRotate;
    }
    function setColor(hex) {
      paint.color.copy(col(hex));
    }

    /* ---------- Detección Táctil y Clic en Puertas Traseras (Sin Botones) ---------- */
    var downPos = null;
    var raycaster = new THREE.Raycaster();
    var pointer = new THREE.Vector2();

    function getPointerNDC(event) {
      var rect = canvasElement.getBoundingClientRect();
      var clientX = event.clientX;
      var clientY = event.clientY;
      if (event.touches && event.touches.length) {
        clientX = event.touches[0].clientX;
        clientY = event.touches[0].clientY;
      } else if (event.changedTouches && event.changedTouches.length) {
        clientX = event.changedTouches[0].clientX;
        clientY = event.changedTouches[0].clientY;
      }
      return {
        x: ((clientX - rect.left) / rect.width) * 2 - 1,
        y: -((clientY - rect.top) / rect.height) * 2 + 1
      };
    }

    function checkDoorIntersection(ndc) {
      pointer.set(ndc.x, ndc.y);
      raycaster.setFromCamera(pointer, camera);
      var hits = raycaster.intersectObjects([doorP, doorN], true);
      if (hits.length > 0) return true;

      // También comprobar si se tocó el área del marco/interior trasero de la caja
      var allHits = raycaster.intersectObjects(truck.children, true);
      for (var i = 0; i < allHits.length; i++) {
        var pt = allHits[i].point;
        if (pt.x < -2.35 && pt.y > 0.8 && pt.y < 3.3 && Math.abs(pt.z) < 1.25) {
          return true;
        }
      }
      return false;
    }

    canvasElement.addEventListener('pointerdown', function(e) {
      downPos = { x: e.clientX, y: e.clientY, time: performance.now() };
    });

    canvasElement.addEventListener('pointermove', function(e) {
      if (!downPos) {
        var ndc = getPointerNDC(e);
        if (checkDoorIntersection(ndc)) {
          canvasElement.style.cursor = 'pointer';
          canvasElement.title = 'Toca las puertas para abrir o cerrar';
        } else {
          canvasElement.style.cursor = 'grab';
          canvasElement.title = '';
        }
      }
    });

    canvasElement.addEventListener('pointerup', function(e) {
      if (!downPos) return;
      var dist = Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y);
      var elapsed = performance.now() - downPos.time;
      downPos = null;

      // Tap o clic intencional (sin arrastre de rotación)
      if (dist < 12 && elapsed < 450) {
        var ndc = getPointerNDC(e);
        if (checkDoorIntersection(ndc)) {
          toggleDoor();
        }
      }
    });

    /* ---------- Tamaño y ResizeObserver ---------- */
    function resize() {
      var parent = canvasElement.parentElement || canvasElement;
      var w = parent.clientWidth || canvasElement.clientWidth;
      var h = parent.clientHeight || canvasElement.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
    var ro = null;
    if (window.ResizeObserver) {
      ro = new ResizeObserver(resize);
      ro.observe(canvasElement.parentElement || canvasElement);
    }
    window.addEventListener('resize', resize);
    resize();
    goTo('start', true);

    /* ---------- Bucle de Animación ---------- */
    var last = performance.now();
    var isRunning = true;
    function frame(now) {
      if (!isRunning) return;
      var dt = Math.min((now - last) / 1000, 0.05);
      last = now;

      door += (doorTarget - door) * (1 - Math.exp(-6 * dt));
      doorP.rotation.y = 1.75 * door;
      doorN.rotation.y = -1.75 * door;

      if (tween) {
        var p = Math.min((now - tween.t0) / tween.dur, 1);
        camera.position.lerpVectors(tween.from, tween.to, ease(p));
        if (p >= 1) tween = null;
      }
      controls.update();
      renderer.render(scene, camera);
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);

    return {
      renderer: renderer,
      scene: scene,
      camera: camera,
      controls: controls,
      truck: truck,
      paintMaterial: paint,
      goTo: goTo,
      setDoor: setDoor,
      toggleDoor: toggleDoor,
      setLights: setLights,
      toggleLights: toggleLights,
      setSpin: setSpin,
      setColor: setColor,
      resize: resize,
      destroy: function() {
        isRunning = false;
        if (ro) ro.disconnect();
        window.removeEventListener('resize', resize);
        renderer.dispose();
      }
    };
  }

  window.createTruck3D = createTruck3D;
})(window);
