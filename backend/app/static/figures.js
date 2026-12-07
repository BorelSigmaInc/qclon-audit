/* Sober geometric figures for QClonAudit submission pages. Line drawings only. */
(function (global) {
  function style(ctx, w, h) {
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#000000";
    ctx.fillStyle = "#000000";
    ctx.lineWidth = 1.25;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.font = "12px Inter, sans-serif";
  }

  function label(ctx, text, x, y, align) {
    ctx.fillStyle = "#6c757d";
    ctx.textAlign = align || "left";
    ctx.fillText(text, x, y);
    ctx.fillStyle = "#000000";
  }

  function arrow(ctx, x1, y1, x2, y2) {
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
    const ang = Math.atan2(y2 - y1, x2 - x1);
    const s = 6;
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - s * Math.cos(ang - 0.4), y2 - s * Math.sin(ang - 0.4));
    ctx.lineTo(x2 - s * Math.cos(ang + 0.4), y2 - s * Math.sin(ang + 0.4));
    ctx.closePath();
    ctx.fill();
  }

  /** Bloch sphere: equator, meridians, |0>, |1>, |+>, |−| */
  function bloch(canvas) {
    const w = canvas.width, h = canvas.height;
    const ctx = canvas.getContext("2d");
    style(ctx, w, h);
    const cx = w * 0.42, cy = h * 0.52, r = Math.min(w, h) * 0.32;
    ctx.beginPath();
    ctx.ellipse(cx, cy, r, r * 0.38, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(cx, cy, r * 0.38, r, 0, 0, Math.PI * 2);
    ctx.strokeStyle = "#adb5bd";
    ctx.stroke();
    ctx.strokeStyle = "#000";
    arrow(ctx, cx, cy + r + 8, cx, cy - r - 8);
    arrow(ctx, cx - r - 8, cy, cx + r + 8, cy);
    const th = Math.PI / 4, ph = Math.PI / 5;
    const x = cx + r * Math.sin(th) * Math.cos(ph);
    const y = cy - r * Math.cos(th);
    arrow(ctx, cx, cy, x, y);
    ctx.beginPath();
    ctx.arc(x, y, 3, 0, Math.PI * 2);
    ctx.fill();
    label(ctx, "|0⟩", cx + 6, cy - r - 14);
    label(ctx, "|1⟩", cx + 6, cy + r + 18);
    label(ctx, "|+⟩", cx + r + 12, cy + 4);
    label(ctx, "|ψ⟩", x + 8, y - 6);
    label(ctx, "Figure 1. Bloch sphere for a qubit state |ψ⟩.", 16, h - 14);
  }

  /** No-cloning obstruction: unknown state, attempted copy, disturbance */
  function cloningMap(canvas) {
    const w = canvas.width, h = canvas.height;
    const ctx = canvas.getContext("2d");
    style(ctx, w, h);
    function box(x, y, tw, th, t) {
      ctx.strokeRect(x, y, tw, th);
      ctx.textAlign = "center";
      ctx.fillText(t, x + tw / 2, y + th / 2 + 4);
    }
    box(40, 70, 90, 40, "|ψ⟩");
    box(200, 40, 100, 40, "U ?");
    box(200, 110, 100, 40, "|0⟩ blank");
    box(380, 40, 100, 40, "|ψ⟩'");
    box(380, 110, 100, 40, "|ψ⟩''");
    arrow(ctx, 130, 90, 200, 60);
    arrow(ctx, 130, 90, 200, 130);
    arrow(ctx, 300, 60, 380, 60);
    arrow(ctx, 300, 130, 380, 130);
    ctx.beginPath();
    ctx.moveTo(170, 160);
    ctx.lineTo(470, 160);
    ctx.stroke();
    label(ctx, "exact independent copy for unknown non-orthogonal |ψ⟩ is excluded", 170, 178);
    label(ctx, "Figure 2. Cloning map. Linearity forbids a unitary U for all |ψ⟩.", 16, h - 14);
  }

  /** Fidelity curve vs polar angle; horizontal line at 5/6 */
  function fidelityBound(canvas) {
    const w = canvas.width, h = canvas.height;
    const ctx = canvas.getContext("2d");
    style(ctx, w, h);
    const L = 50, T = 30, R = w - 30, B = h - 40;
    ctx.strokeRect(L, T, R - L, B - T);
    const ceil = 5 / 6;
    const yCeil = B - ceil * (B - T);
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(L, yCeil);
    ctx.lineTo(R, yCeil);
    ctx.stroke();
    ctx.setLineDash([]);
    label(ctx, "F = 5/6", R - 50, yCeil - 6, "left");
    ctx.beginPath();
    for (let i = 0; i <= 100; i++) {
      const t = i / 100;
      const theta = t * Math.PI;
      // BH mean fidelity is constant 5/6 for universal cloner; show cos² envelope of trivial measure-and-prepare
      const F = 0.5 + 0.5 * Math.cos(theta) * Math.cos(theta); // measure-prepare upper sketch for |0>/|+| family
      const x = L + t * (R - L);
      const y = B - Math.min(1, F) * (B - T);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = "#6c757d";
    ctx.stroke();
    ctx.strokeStyle = "#000";
    // constant BH line already drawn; emphasize measured point
    const xm = L + 0.5 * (R - L);
    ctx.beginPath();
    ctx.arc(xm, yCeil, 3.5, 0, Math.PI * 2);
    ctx.fill();
    label(ctx, "θ", (L + R) / 2, h - 12, "center");
    label(ctx, "F", 16, (T + B) / 2);
    label(ctx, "Figure 3. Copy fidelity. Universal 1→2 cloner ceiling F ≤ 5/6.", 16, h - 14);
  }

  /** BB84 bases as two orthogonal frames in the plane */
  function bb84Bases(canvas) {
    const w = canvas.width, h = canvas.height;
    const ctx = canvas.getContext("2d");
    style(ctx, w, h);
    function frame(cx, cy, rot, name) {
      const r = 55;
      const axes = [
        [Math.cos(rot), Math.sin(rot)],
        [Math.cos(rot + Math.PI / 2), Math.sin(rot + Math.PI / 2)],
      ];
      axes.forEach((a, i) => {
        arrow(ctx, cx - a[0] * r, cy - a[1] * r, cx + a[0] * r, cy + a[1] * r);
        label(ctx, i === 0 ? (name === "Z" ? "|0⟩" : "|+⟩") : (name === "Z" ? "|1⟩" : "|−⟩"),
          cx + a[0] * (r + 14), cy + a[1] * (r + 14) + 4, "center");
      });
      label(ctx, name + " basis", cx, cy + r + 34, "center");
    }
    frame(w * 0.28, h * 0.42, 0, "Z");
    frame(w * 0.72, h * 0.42, Math.PI / 4, "X");
    label(ctx, "Figure 4. BB84 complementary bases. Non-orthogonal states across bases.", 16, h - 14);
  }

  /** Intercept-resend geometry: TX — ADV — RX */
  function interceptResend(canvas) {
    const w = canvas.width, h = canvas.height;
    const ctx = canvas.getContext("2d");
    style(ctx, w, h);
    function node(x, y, t) {
      ctx.strokeRect(x - 36, y - 18, 72, 36);
      ctx.textAlign = "center";
      ctx.fillText(t, x, y + 4);
    }
    node(80, 90, "TX");
    node(w / 2, 90, "ADV");
    node(w - 80, 90, "RX");
    arrow(ctx, 116, 90, w / 2 - 36, 90);
    arrow(ctx, w / 2 + 36, 90, w - 116, 90);
    ctx.setLineDash([3, 3]);
    arrow(ctx, w / 2, 108, w / 2, 150);
    ctx.setLineDash([]);
    label(ctx, "measure / resend", w / 2 + 8, 148);
    label(ctx, "QBER ≈ 1/4 under random IR on BB84", 80, 180);
    label(ctx, "Figure 5. Intercept-resend. Interaction disturbs sifted bits.", 16, h - 14);
  }

  /** CHSH classical diamond vs quantum arc (schematic) */
  function chshRegion(canvas) {
    const w = canvas.width, h = canvas.height;
    const ctx = canvas.getContext("2d");
    style(ctx, w, h);
    const cx = w * 0.45, cy = h * 0.5, s = 70;
    ctx.beginPath();
    ctx.moveTo(cx, cy - s);
    ctx.lineTo(cx + s, cy);
    ctx.lineTo(cx, cy + s);
    ctx.lineTo(cx - s, cy);
    ctx.closePath();
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx, cy, s * Math.SQRT2 * 0.92, -Math.PI / 2 - 0.2, Math.PI / 2 + 0.2);
    ctx.strokeStyle = "#6c757d";
    ctx.stroke();
    ctx.strokeStyle = "#000";
    label(ctx, "|S| ≤ 2", cx + s + 20, cy - 4);
    label(ctx, "|S| ≤ 2√2", cx + s + 10, cy - 40);
    label(ctx, "Figure 6. CHSH. Classical diamond; quantum Tsirelson bound 2√2.", 16, h - 14);
  }

  /** BV circuit skeleton: H^n — oracle — H^n — measure */
  function bvCircuit(canvas) {
    const w = canvas.width, h = canvas.height;
    const ctx = canvas.getContext("2d");
    style(ctx, w, h);
    const n = 4;
    const y0 = 40, dy = 28, x0 = 60, x1 = w - 60;
    for (let i = 0; i < n; i++) {
      const y = y0 + i * dy;
      ctx.beginPath();
      ctx.moveTo(x0, y);
      ctx.lineTo(x1, y);
      ctx.stroke();
      label(ctx, "q" + i, x0 - 24, y + 4);
      ctx.strokeRect(x0 + 40, y - 10, 24, 20);
      ctx.fillText("H", x0 + 52, y + 4);
      ctx.textAlign = "center";
      ctx.strokeRect(x1 - 64, y - 10, 24, 20);
      ctx.fillText("H", x1 - 52, y + 4);
      ctx.beginPath();
      ctx.arc(x1 - 20, y, 5, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.strokeRect(w * 0.42, y0 - 18, 70, dy * (n - 1) + 36);
    ctx.textAlign = "center";
    ctx.fillText("U_f", w * 0.42 + 35, y0 + dy * 1.5);
    label(ctx, "Figure 7. Bernstein–Vazirani. One oracle query recovers s ∈ {0,1}^n.", 16, h - 14);
  }

  const FIG = {
    bloch, cloningMap, fidelityBound, bb84Bases, interceptResend, chshRegion, bvCircuit,
  };

  function mount(root) {
    const nodes = (root || document).querySelectorAll("canvas[data-fig]");
    nodes.forEach((c) => {
      const name = c.getAttribute("data-fig");
      const fn = FIG[name];
      if (!fn) return;
      if (!c.width) c.width = Number(c.getAttribute("width") || 640);
      if (!c.height) c.height = Number(c.getAttribute("height") || 240);
      fn(c);
    });
  }

  global.QClonFigures = { mount, ...FIG };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => mount(document));
  } else {
    mount(document);
  }
})(window);
