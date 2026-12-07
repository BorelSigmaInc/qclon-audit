/* Live measurement charts for MAER 1.0 — data-driven only. */
(function (global) {
  function syncSize(canvas) {
    const cssW = Math.max(canvas.clientWidth || 320, 280);
    const cssH = Math.max(canvas.clientHeight || 240, 200);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.round(cssW * dpr);
    const h = Math.round(cssH * dpr);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    canvas.style.height = cssH + "px";
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w: cssW, h: cssH, dpr };
  }

  function clear(canvas) {
    const { ctx, w, h } = syncSize(canvas);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#000000";
    ctx.fillStyle = "#000000";
    ctx.lineWidth = 1;
    ctx.font = "12px Inter, -apple-system, sans-serif";
    return { ctx, w, h };
  }

  function text(ctx, s, x, y, align, color) {
    ctx.fillStyle = color || "#6c757d";
    ctx.textAlign = align || "left";
    ctx.textBaseline = "alphabetic";
    ctx.fillText(String(s), x, y);
    ctx.fillStyle = "#000000";
  }

  function attachHover(canvas, hitTest) {
    if (canvas._maerHoverBound) return;
    canvas._maerHoverBound = true;
    const tip = document.createElement("div");
    tip.style.cssText = "position:fixed;z-index:2000;pointer-events:none;display:none;background:#111;color:#fff;font:12px Inter,sans-serif;padding:6px 8px;border:1px solid #111;max-width:240px;";
    document.body.appendChild(tip);
    canvas.addEventListener("mousemove", (ev) => {
      const rect = canvas.getBoundingClientRect();
      const x = ev.clientX - rect.left;
      const y = ev.clientY - rect.top;
      const info = hitTest && hitTest(x, y, rect.width, rect.height);
      if (!info) {
        tip.style.display = "none";
        canvas.style.cursor = "default";
        return;
      }
      tip.style.display = "block";
      tip.style.left = (ev.clientX + 12) + "px";
      tip.style.top = (ev.clientY + 12) + "px";
      tip.textContent = info;
      canvas.style.cursor = "crosshair";
    });
    canvas.addEventListener("mouseleave", () => {
      tip.style.display = "none";
      canvas.style.cursor = "default";
    });
  }

  /** Histogram bins: [{bin_start, bin_end, count}] on fixed QBER axis [0, 0.6]. */
  function qberHistogram(canvas, hist, threshold, meta) {
    const { ctx, w, h } = clear(canvas);
    const hits = [];
    if (!hist || !hist.length) {
      text(ctx, "No histogram yet. Run Monte Carlo IR or Generate Scientific Report.", 14, 28);
      attachHover(canvas, () => null);
      return;
    }
    const xmin = 0, xmax = 0.6;
    const L = 48, T = 28, R = w - 18, B = h - 40;
    const plotW = R - L, plotH = B - T;
    const maxCount = Math.max(...hist.map((b) => Number(b.count) || 0), 1);
    const total = hist.reduce((s, b) => s + (Number(b.count) || 0), 0);

    ctx.strokeStyle = "#000";
    ctx.strokeRect(L, T, plotW, plotH);

    // y ticks
    for (let i = 0; i <= 4; i++) {
      const v = (maxCount * i) / 4;
      const y = B - (i / 4) * plotH;
      ctx.strokeStyle = "#e9ecef";
      ctx.beginPath();
      ctx.moveTo(L, y);
      ctx.lineTo(R, y);
      ctx.stroke();
      text(ctx, String(Math.round(v)), L - 6, y + 4, "right");
    }
    // x ticks
    for (let i = 0; i <= 6; i++) {
      const v = xmin + (i / 6) * (xmax - xmin);
      const x = L + (i / 6) * plotW;
      text(ctx, v.toFixed(1), x, h - 12, "center");
    }

    hist.forEach((b) => {
      const a = Number(b.bin_start), c = Number(b.bin_end), n = Number(b.count) || 0;
      const x0 = L + ((a - xmin) / (xmax - xmin)) * plotW;
      const x1 = L + ((c - xmin) / (xmax - xmin)) * plotW;
      const barW = Math.max(x1 - x0 - 1, 1);
      const ht = (n / maxCount) * (plotH - 2);
      const y = B - ht;
      const mid = (a + c) / 2;
      ctx.fillStyle = threshold != null && mid >= threshold ? "#111111" : "#6c757d";
      ctx.fillRect(x0 + 0.5, y, barW, ht);
      hits.push({
        x0, x1: x0 + barW, y0: y, y1: B,
        tip: `QBER [${a.toFixed(3)}, ${c.toFixed(3)})  count=${n}  share=${total ? ((n / total) * 100).toFixed(1) : 0}%`,
      });
    });

    if (threshold != null) {
      const tx = L + ((Number(threshold) - xmin) / (xmax - xmin)) * plotW;
      ctx.strokeStyle = "#000";
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(tx, T);
      ctx.lineTo(tx, B);
      ctx.stroke();
      ctx.setLineDash([]);
      text(ctx, "abort τ=" + Number(threshold).toFixed(2), Math.min(Math.max(tx + 4, L + 4), R - 80), T + 14, "left", "#000");
    }

    const mean = meta && meta.mean != null ? Number(meta.mean) : null;
    if (mean != null && !Number.isNaN(mean)) {
      const mx = L + ((mean - xmin) / (xmax - xmin)) * plotW;
      ctx.strokeStyle = "#000";
      ctx.beginPath();
      ctx.moveTo(mx, T);
      ctx.lineTo(mx, B);
      ctx.stroke();
      text(ctx, "mean=" + mean.toFixed(4), Math.min(Math.max(mx + 4, L + 4), R - 90), T + 28, "left", "#000");
    }

    text(ctx, "QBER", (L + R) / 2, h - 4, "center");
    text(ctx, "count", 12, T + plotH / 2, "left");
    if (meta && meta.trials != null) {
      text(ctx, `n=${meta.n_photons || "—"}  trials=${meta.trials}  alarm_rate=${meta.alarm_rate != null ? Number(meta.alarm_rate).toFixed(3) : "—"}`, L, 16, "left", "#000");
    }

    attachHover(canvas, (x, y) => {
      const hit = hits.find((b) => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1);
      return hit ? hit.tip : null;
    });
  }

  /** Horizontal metric bars with absolute numeric labels. */
  function metricBars(canvas, rows) {
    const { ctx, w, h } = clear(canvas);
    const hits = [];
    if (!rows || !rows.length) {
      text(ctx, "No measured values yet. Run an evaluation card or Generate Scientific Report.", 14, 28);
      attachHover(canvas, () => null);
      return;
    }
    const L = 128, T = 18, R = w - 70, B = h - 16;
    const max = Math.max(...rows.map((r) => Math.abs(Number(r.value) || 0)), ...rows.map((r) => Math.abs(Number(r.ref) || 0)), 1e-9);
    const rowH = (B - T) / rows.length;

    rows.forEach((r, i) => {
      const y = T + i * rowH + rowH * 0.18;
      const bh = Math.max(rowH * 0.5, 10);
      const val = Number(r.value) || 0;
      const bw = (Math.abs(val) / max) * (R - L);
      ctx.fillStyle = "#111111";
      ctx.fillRect(L, y, Math.max(bw, 1), bh);
      if (r.ref != null && !Number.isNaN(Number(r.ref))) {
        const rx = L + (Math.abs(Number(r.ref)) / max) * (R - L);
        ctx.strokeStyle = "#6c757d";
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(rx, y - 3);
        ctx.lineTo(rx, y + bh + 3);
        ctx.stroke();
        ctx.setLineDash([]);
        text(ctx, "ref " + Number(r.ref).toFixed(4), rx + 4, y - 2, "left", "#6c757d");
      }
      text(ctx, r.label, 8, y + bh - 2, "left", "#000");
      const shown = Number(val).toFixed(6);
      text(ctx, shown, R + 6, y + bh - 2, "left", "#000");
      hits.push({
        x0: L, x1: R + 60, y0: y - 2, y1: y + bh + 2,
        tip: `${r.label} = ${shown}` + (r.ref != null ? `  (reference ${Number(r.ref).toFixed(6)})` : "") + (r.note ? `  ${r.note}` : ""),
      });
    });

    attachHover(canvas, (x, y) => {
      const hit = hits.find((b) => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1);
      return hit ? hit.tip : null;
    });
  }

  global.MaerCharts = { qberHistogram, metricBars, syncSize };
})(window);
