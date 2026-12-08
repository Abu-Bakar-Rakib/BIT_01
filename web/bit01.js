// BIT 01 — procedural portfolio robot pet renderer (Canvas 2D).
// Matches the cyan-to-purple gradient robot pet: floating orb, rounded head with ear-pads,
// glowing cyan eyes with specular highlights, rounded torso with chest core, curved arms, and hover shadow.
(() => {
  const cv = document.getElementById("demon");
  const g = cv.getContext("2d");
  let W = 0, H = 0, DPR = 1, S = 1, CX = 0, CY = 0;
  let t0 = performance.now(), last = t0;
  let level = 0, smooth = 0, state = "idle";
  let mouse = { x: 0, y: 0 }, look = { x: 0, y: 0 };
  let blink = 1, nextBlink = 2600;

  let seed = 101;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

  const stars = Array.from({ length: 260 }, () => ({
    x: rnd(), y: rnd(), z: 0.2 + rnd() * 0.8, tw: rnd() * 6.28,
    hue: rnd() < 0.5 ? 195 : 265,
  }));
  const sparks = [];

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = cv.clientWidth; H = cv.clientHeight;
    cv.width = W * DPR; cv.height = H * DPR;
    g.setTransform(DPR, 0, 0, DPR, 0, 0);
    S = Math.min(W, H) / 760;
    CX = W / 2; CY = H * 0.46;
  }
  window.addEventListener("resize", resize);
  window.addEventListener("mousemove", e => {
    mouse.x = e.clientX / W - 0.5;
    mouse.y = e.clientY / H - 0.5;
  });
  resize();

  function makeGrad(x1, y1, x2, y2) {
    const gr = g.createLinearGradient(x1, y1, x2, y2);
    if (state === "thinking") {
      gr.addColorStop(0, "#a855f7");
      gr.addColorStop(1, "#38bdf8");
    } else if (state === "speaking") {
      gr.addColorStop(0, "#22d3ee");
      gr.addColorStop(1, "#c084fc");
    } else {
      gr.addColorStop(0, "#38bdf8");
      gr.addColorStop(1, "#a855f7");
    }
    return gr;
  }

  function background(t) {
    const bg = g.createRadialGradient(CX, CY, 20, CX, CY, Math.max(W, H) * 0.75);
    bg.addColorStop(0, "#0b1528");
    bg.addColorStop(1, "#040812");
    g.fillStyle = bg;
    g.fillRect(0, 0, W, H);

    for (const s of stars) {
      const px = (s.x * W + look.x * s.z * 14 + W) % W;
      const py = (s.y * H + look.y * s.z * 14 + H) % H;
      const tw = 0.3 + 0.7 * Math.sin(t * 0.002 * s.z + s.tw);
      g.fillStyle = `hsla(${s.hue},85%,80%,${0.18 + tw * 0.45})`;
      g.fillRect(px, py, s.z * 1.7, s.z * 1.7);
    }
  }

  function drawPet(t) {
    const bob = Math.sin(t * 0.0026) * 10;
    const pulse = 1 + smooth * 0.12;

    g.save();
    g.translate(CX + look.x * 10, CY + look.y * 6);
    g.scale(S, S);

    // Hover shadow underneath (scales slightly opposite to bob)
    const shadowScale = 1 - bob * 0.008;
    g.fillStyle = "rgba(56, 189, 248, 0.25)";
    g.beginPath();
    g.ellipse(0, 152, 46 * shadowScale, 11 * shadowScale, 0, 0, Math.PI * 2);
    g.fill();

    // Move pet body with bob
    g.translate(0, bob);

    // Subtle ambient aura
    const aura = g.createRadialGradient(0, 0, 20, 0, 0, 190 + smooth * 40);
    aura.addColorStop(0, `rgba(56,189,248,${0.14 + smooth * 0.18})`);
    aura.addColorStop(0.6, `rgba(168,85,247,${0.08 + smooth * 0.1})`);
    aura.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = aura;
    g.beginPath();
    g.arc(0, 0, 220, 0, Math.PI * 2);
    g.fill();

    // Floating cyan orb above head
    const orbY = -126 - Math.sin(t * 0.004) * 4;
    g.fillStyle = "#38bdf8";
    g.shadowColor = "#38bdf8";
    g.shadowBlur = 16 + smooth * 14;
    g.beginPath();
    g.arc(0, orbY, 13 * pulse, 0, Math.PI * 2);
    g.fill();
    g.shadowBlur = 0;

    // Curved arms (drawn behind torso)
    g.lineCap = "round";
    g.lineWidth = 11;
    // Left arm (cyan-blue)
    g.strokeStyle = makeGrad(-85, 35, -95, 105);
    g.beginPath();
    g.moveTo(-48, 42);
    g.quadraticCurveTo(-92, 50, -86, 102);
    g.stroke();
    // Right arm (purple-blue)
    g.strokeStyle = makeGrad(48, 42, 95, 105);
    g.beginPath();
    g.moveTo(48, 42);
    g.quadraticCurveTo(92, 50, 86, 102);
    g.stroke();

    // Torso
    const tw = 96, th = 72, tr = 28;
    const torsoGrad = makeGrad(-tw / 2, 22, tw / 2, 22 + th);
    g.fillStyle = "#0b1222";
    g.strokeStyle = torsoGrad;
    g.lineWidth = 6;
    g.shadowColor = "#38bdf8";
    g.shadowBlur = 14 + smooth * 12;
    g.beginPath();
    g.roundRect(-tw / 2, 22, tw, th, tr);
    g.fill();
    g.stroke();
    g.shadowBlur = 0;

    // Chest core circle (cyan-to-purple gradient)
    const coreGrad = makeGrad(-15, 43, 15, 73);
    g.fillStyle = coreGrad;
    g.shadowColor = state === "speaking" ? "#22d3ee" : "#a855f7";
    g.shadowBlur = 14 + smooth * 20;
    g.beginPath();
    g.arc(0, 58, 15 * (1 + smooth * 0.18), 0, Math.PI * 2);
    g.fill();
    g.shadowBlur = 0;

    // Ear-pads (left cyan, right purple)
    g.fillStyle = "#60a5fa";
    g.beginPath();
    g.roundRect(-102, -52, 18, 44, 9);
    g.fill();
    g.fillStyle = "#8b5cf6";
    g.beginPath();
    g.roundRect(84, -52, 18, 44, 9);
    g.fill();

    // Head outer shell
    const hw = 172, hh = 122, hr = 42;
    const headGrad = makeGrad(-hw / 2, -92, hw / 2, 30);
    g.fillStyle = "#0d1526";
    g.strokeStyle = headGrad;
    g.lineWidth = 7;
    g.shadowColor = "#38bdf8";
    g.shadowBlur = 18 + smooth * 14;
    g.beginPath();
    g.roundRect(-hw / 2, -92, hw, hh, hr);
    g.fill();
    g.stroke();
    g.shadowBlur = 0;

    // Inner dark visor
    g.fillStyle = "#070c18";
    g.strokeStyle = "rgba(148, 163, 184, 0.15)";
    g.lineWidth = 2;
    g.beginPath();
    g.roundRect(-64, -72, 128, 82, 26);
    g.fill();
    g.stroke();

    // Expressive round cyan eyes with white specular dot
    const ex = look.x * 12, ey = look.y * 8;
    const eyeR = 16;
    for (const side of [-1, 1]) {
      const cx = side * 30 + ex;
      const cy = -31 + ey;
      g.save();
      g.translate(cx, cy);
      g.scale(1, blink);

      g.fillStyle = "#38bdf8";
      g.shadowColor = "#38bdf8";
      g.shadowBlur = 18 + smooth * 10;
      g.beginPath();
      g.arc(0, 0, eyeR, 0, Math.PI * 2);
      g.fill();
      g.shadowBlur = 0;

      // Specular highlight
      g.fillStyle = "#ffffff";
      g.beginPath();
      g.arc(5, -5, 4.5, 0, Math.PI * 2);
      g.fill();

      g.restore();
    }

    g.restore();
  }

  function particles(dt) {
    if (Math.random() < 0.2 + smooth * 0.5) {
      const ang = Math.random() * Math.PI * 2;
      const rad = 130 * S;
      sparks.push({
        x: CX + Math.cos(ang) * rad,
        y: CY + Math.sin(ang) * rad,
        vx: (Math.random() - 0.5) * 0.35,
        vy: -0.35 - Math.random() * 0.7,
        life: 1,
        c: Math.random() < 0.5 ? "56,189,248" : "168,85,247",
      });
    }
    for (let i = sparks.length - 1; i >= 0; i--) {
      const s = sparks[i];
      s.x += s.vx * dt * 0.06;
      s.y += s.vy * dt * 0.06;
      s.life -= dt * 0.0008;
      if (s.life <= 0) { sparks.splice(i, 1); continue; }
      g.fillStyle = `rgba(${s.c},${s.life * 0.55})`;
      g.fillRect(s.x, s.y, 2.5, 2.5);
    }
  }

  function frame(now) {
    const dt = Math.min(40, now - last);
    last = now;
    smooth += (level - smooth) * 0.18;
    look.x += (mouse.x - look.x) * 0.08;
    look.y += (mouse.y - look.y) * 0.08;

    nextBlink -= dt;
    if (nextBlink <= 0) {
      blink = Math.max(0.06, blink - dt * 0.014);
      if (blink <= 0.07) nextBlink = 2200 + Math.random() * 2800;
    } else {
      blink = Math.min(1, blink + dt * 0.014);
    }

    background(now - t0);
    drawPet(now - t0);
    particles(dt);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  window.Demon = window.DEMON = {
    setState: s => { state = s || "idle"; },
    setLevel: l => { level = Math.max(0, Math.min(1, l || 0)); },
  };
})();
