/* Measurement charts only — no decorative geometry. */
(function (global) {
  function clear(canvas) {
    const ctx = canvas.getContext("2d");
    const w = canvas.width, h = canvas.height;
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#000000";
    ctx.fillStyle = "#000000";
    ctx.lineWidth = 1.25;
    ctx.font = "12px Inter, sans-serif";
    return { ctx, w, h };
  }

  function label(ctx, text, x, y, align) {
    ctx.fillStyle = "#6c757d";
    ctx.textAlign = align || "left";
    ctx.fillText(text, x, y);
    ctx.fillStyle = "#000000";
  }

  /** Histogram from Monte Carlo QBER bins: [{bin_start, bin_end, count}, ...] */
  function qberHistogram(canvas, hist, threshold) {
    const { ctx, w, h } = clear(canvas);
    if (!hist || !hist.length) {
      label(ctx, "No histogram samples yet. Run Monte Carlo or Generate Scientific Report.", 16, 28);
      return;
    }
    const L = 44, T = 24, R = w - 16, B = h - 36;
    ctx.strokeRect(L, T, R - L, B - T);
    const max = Math.max(...hist.map((b) => b.count), 1);
    const bw = (R - L) / hist.length;
    hist.forEach((b, i) => {
      const mid = (Number(b.bin_start) + Number(b.bin_end)) / 2;
      const ht = (b.count / max) * (B - T - 4);
      const x = L + i * bw + 1;
      const y = B - ht;
      ctx.fillStyle = threshold != null && mid >= threshold ? "#111111" : "#6c757d";
      ctx.fillRect(x, y, Math.max(bw - 2, 1), ht);
    });
    ctx.fillStyle = "#000";
    if (threshold != null) {
      const xmax = Math.max(...hist.map((b) => Number(b.bin_end)), threshold);
      const xmin = Math.min(...hist.map((b) => Number(b.bin_start)), 0);
      const tx = L + ((threshold - xmin) / (xmax - xmin || 1)) * (R - L);
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(tx, T);
      ctx.lineTo(tx, B);
      ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "abort τ=" + Number(threshold).toFixed(2), Math.min(tx + 6, R - 70), T + 14);
    }
    label(ctx, "QBER", (L + R) / 2, h - 10, "center");
    label(ctx, "count", 8, (T + B) / 2);
  }

  /** Simple value bars: [{label, value, ref?}] */
  function metricBars(canvas, rows) {
    const { ctx, w, h } = clear(canvas);
    if (!rows || !rows.length) {
      label(ctx, "No measurement series yet.", 16, 28);
      return;
    }
    const L = 120, T = 20, R = w - 24, B = h - 24;
    const max = Math.max(...rows.map((r) => Math.abs(Number(r.value) || 0)), 1e-9);
    const rowH = (B - T) / rows.length;
    rows.forEach((r, i) => {
      const y = T + i * rowH + rowH * 0.2;
      const bh = rowH * 0.55;
      const val = Number(r.value) || 0;
      const bw = Math.abs(val) / max * (R - L);
      ctx.fillStyle = "#111111";
      ctx.fillRect(L, y, Math.max(bw, 1), bh);
      if (r.ref != null) {
        const rx = L + (Math.abs(Number(r.ref)) / max) * (R - L);
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(rx, y - 2);
        ctx.lineTo(rx, y + bh + 2);
        ctx.stroke();
        ctx.setLineDash([]);
      }
      label(ctx, r.label, 8, y + bh - 2);
      label(ctx, (Math.round(val * 1e6) / 1e6).toString(), L + bw + 6, y + bh - 2);
    });
  }

  global.MaerCharts = { qberHistogram, metricBars };
})(window);
