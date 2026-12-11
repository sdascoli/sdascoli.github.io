(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const isLight = () => root.dataset.theme ? root.dataset.theme === "light" : matchMedia("(prefers-color-scheme: light)").matches;
  const randn = () => { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  const g = (x, mu, s) => Math.exp(-(((x - mu) / s) ** 2));
  const onVisible = (el, cb) => { const io = new IntersectionObserver(([en]) => cb(en.isIntersecting)); io.observe(el); };

  /* theme */
  $(".theme-toggle")?.addEventListener("click", () => {
    const next = isLight() ? "dark" : "light";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (e) {}
  });

  /* nav */
  const nav = $(".nav"), menuBtn = $(".menu-toggle"), links = $("#nav-links");
  const onScroll = () => {
    nav.classList.toggle("scrolled", scrollY > 20);
    const tb = $(".toolbar"), pubs = $("#publications");
    if (tb && pubs) {
      const r = pubs.getBoundingClientRect(), t = tb.getBoundingClientRect().top;
      tb.classList.toggle("stuck", t <= 80 && r.bottom > 200 && r.top < 0);
    }
  };
  addEventListener("scroll", () => requestAnimationFrame(onScroll), { passive: true }); onScroll();
  menuBtn?.addEventListener("click", () => { const o = links.classList.toggle("open"); menuBtn.setAttribute("aria-expanded", o); });
  $$("#nav-links a").forEach(a => a.addEventListener("click", () => { links.classList.remove("open"); menuBtn?.setAttribute("aria-expanded", false); }));
  const navMap = new Map($$("#nav-links a[href^='#']").map(a => [a.getAttribute("href").slice(1), a]));
  const secIO = new IntersectionObserver(ens => ens.forEach(en => {
    if (en.isIntersecting) { navMap.forEach(a => a.classList.remove("active")); navMap.get(en.target.id)?.classList.add("active"); }
  }), { rootMargin: "-45% 0px -50% 0px" });
  $$("main .section, .hero").forEach(s => secIO.observe(s));

  /* reveal */
  const revIO = new IntersectionObserver(ens => {
    let k = 0;
    ens.forEach(en => { if (en.isIntersecting) { en.target.style.setProperty("--d", `${Math.min(k++, 6) * 70}ms`); en.target.classList.add("in"); revIO.unobserve(en.target); } });
  }, { threshold: 0.08, rootMargin: "0px 0px -6% 0px" });
  $$("[data-reveal]").forEach(el => revIO.observe(el));

  /* hero: five recording devices, live */
  const canvas = $(".signals");
  if (canvas) {
    const ctx = canvas.getContext("2d");
    const GROUPS = [
      { name: "EEG", color: [79, 140, 255], n: 5, kind: "eeg" },
      { name: "MEG", color: [25, 195, 166], n: 4, kind: "meg" },
      { name: "iEEG", color: [139, 92, 246], n: 4, kind: "ieeg" },
      { name: "fMRI", color: [255, 79, 160], n: 4, kind: "fmri" },
      { name: "fNIRS", color: [255, 138, 61], n: 4, kind: "fnirs" },
    ];
    const FS = 60, STEP = 3;
    let W = 0, H = 0, len = 0, head = 0, t = 0, chans = [], events = [], nextEvent = 2.5, raf = 0, running = false;
    const ptr = { x: -1e4, y: -1e4, on: false };
    GROUPS.forEach((gr, gi) => { for (let c = 0; c < gr.n; c++) chans.push({ gr, gi, c, ph: Math.random() * 6.28, ph2: Math.random() * 6.28, f: 0.85 + Math.random() * 0.3, gain: 0.6 + Math.random() * 0.6, lat: Math.random() * 0.06, n1: 0, n2: 0, spike: 0, buf: null, boost: 0 }); });

    const sample = ch => {
      const k = ch.gr.kind; let v;
      ch.n1 = 0.82 * ch.n1 + 0.18 * randn(); ch.n2 = 0.985 * ch.n2 + 0.015 * randn();
      if (k === "eeg") v = (0.32 + 0.18 * Math.sin(2 * Math.PI * 0.25 * t + ch.ph2)) * Math.sin(2 * Math.PI * 5 * ch.f * t + ch.ph) + 0.35 * ch.n1;
      else if (k === "meg") v = 0.26 * Math.sin(2 * Math.PI * 3.2 * ch.f * t + ch.ph) + 0.18 * Math.sin(2 * Math.PI * 1.1 * t + ch.ph2) + 0.22 * ch.n1;
      else if (k === "ieeg") { if (Math.random() < 0.006) ch.spike = 1; v = 0.22 * ch.n1 + 0.12 * Math.sin(2 * Math.PI * 7 * ch.f * t + ch.ph) + 1.1 * ch.spike; ch.spike *= -0.55; }
      else if (k === "fmri") v = 0.42 * Math.sin(2 * Math.PI * 0.16 * ch.f * t + ch.ph) + 0.22 * Math.sin(2 * Math.PI * 0.41 * t + ch.ph2) + 2.2 * ch.n2;
      else v = 0.32 * Math.sin(2 * Math.PI * 0.22 * ch.f * t + ch.ph) + 0.07 * Math.sin(2 * Math.PI * 1.3 * t) + 1.8 * ch.n2;
      for (const te of events) {
        const tau = t - te - ch.lat;
        if (tau < 0 || tau > 4) continue;
        if (k === "fmri" || k === "fnirs") v += ch.gain * (1.25 * g(tau, 1.35, 0.45) - 0.35 * g(tau, 2.5, 0.5));
        else v += ch.gain * (-0.9 * g(tau, 0.1, 0.035) + 1.5 * g(tau, 0.3, 0.075)) + (k === "ieeg" ? 0.5 * Math.sin(2 * Math.PI * 9 * tau) * g(tau, 0.18, 0.08) : 0);
      }
      return v * (1 + 1.3 * ch.boost);
    };
    const layout = () => {
      const r = canvas.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
      W = r.width; H = r.height; canvas.width = W * dpr; canvas.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const nl = Math.ceil(W / STEP) + 2;
      if (nl !== len) {
        len = nl; head = 0; t = 0; events = [len / FS * 0.55]; nextEvent = len / FS + 2;
        chans.forEach(ch => { ch.buf = new Float32Array(len); });
        for (let i = 0; i < len; i++) tick(true);
      }
      const top = H * 0.13, bot = H * 0.93, units = chans.length + (GROUPS.length - 1) * 0.9;
      const sp = (bot - top) / units;
      chans.forEach((ch, i) => { ch.y = top + (i + ch.gi * 0.9) * sp + sp / 2; ch.amp = sp * 0.55; });
    };
    const tick = (silent) => {
      t += 1 / FS;
      if (t > nextEvent) { events.push(t); nextEvent = t + 4 + Math.random() * 3; }
      events = events.filter(te => t - te < (len * 1.1) / FS);
      for (const ch of chans) {
        const target = ptr.on ? g(ptr.y, ch.y || 0, 60) : 0;
        ch.boost += (target - ch.boost) * 0.08;
        ch.buf[head] = sample(ch);
      }
      head = (head + 1) % len;
      if (!silent) draw();
    };
    const draw = () => {
      ctx.clearRect(0, 0, W, H);
      const light = isLight(), right = W - 64, base = light ? 0.62 : 0.5;
      ctx.lineJoin = "round";
      ctx.font = "500 10px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      for (const te of events) {
        const x = right - (t - te) * FS * STEP;
        if (x < 0 || x > right) continue;
        ctx.strokeStyle = light ? "rgba(20,22,28,.14)" : "rgba(255,255,255,.12)"; ctx.setLineDash([2, 5]); ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(x, H * 0.08); ctx.lineTo(x, H * 0.95); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = light ? "rgba(20,22,28,.4)" : "rgba(255,255,255,.35)"; ctx.fillText("stimulus", x, H * 0.08 - 8);
      }
      for (const ch of chans) {
        const [r, gg, b] = ch.gr.color, a = Math.min(1, base + ch.boost * 0.5);
        const grad = ctx.createLinearGradient(0, 0, right, 0);
        grad.addColorStop(0, `rgba(${r},${gg},${b},${a * 0.25})`); grad.addColorStop(0.7, `rgba(${r},${gg},${b},${a * 0.8})`); grad.addColorStop(1, `rgba(${r},${gg},${b},${a})`);
        ctx.strokeStyle = grad; ctx.lineWidth = 1.15 + ch.boost * 0.9;
        ctx.beginPath();
        for (let i = 0; i < len; i++) {
          const v = ch.buf[(head + i) % len], x = right - (len - 1 - i) * STEP, y = ch.y - v * ch.amp;
          i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        }
        ctx.stroke();
        const last = ch.buf[(head + len - 1) % len];
        ctx.fillStyle = `rgba(${r},${gg},${b},${Math.min(1, a + 0.3)})`;
        ctx.beginPath(); ctx.arc(right, ch.y - last * ch.amp, 2, 0, 6.29); ctx.fill();
      }
      if (W < 700) return;
      ctx.textAlign = "left";
      GROUPS.forEach((gr, gi) => {
        const cs = chans.filter(c => c.gi === gi), y = (cs[0].y + cs[cs.length - 1].y) / 2;
        const [r, gg, b] = gr.color; ctx.fillStyle = `rgba(${r},${gg},${b},.95)`; ctx.fillText(gr.name, right + 14, y + 3);
      });
    };
    const loop = () => { tick(false); raf = requestAnimationFrame(loop); };
    const start = () => { if (!running && !reduced) { running = true; raf = requestAnimationFrame(loop); } };
    const stop = () => { running = false; cancelAnimationFrame(raf); };
    layout(); draw();
    new ResizeObserver(() => { layout(); draw(); }).observe(canvas);
    onVisible(canvas, v => v && !document.hidden ? start() : stop());
    document.addEventListener("visibilitychange", () => document.hidden ? stop() : start());
    const hero = $(".hero");
    hero.addEventListener("pointermove", e => { const r = canvas.getBoundingClientRect(); ptr.x = e.clientX - r.left; ptr.y = e.clientY - r.top; ptr.on = true; });
    hero.addEventListener("pointerleave", () => { ptr.on = false; });
    hero.addEventListener("click", e => { if (!e.target.closest("a,button")) { events.push(t); nextEvent = t + 4 + Math.random() * 3; if (reduced) draw(); } });
    new MutationObserver(() => draw()).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  }

  /* tagline decoded from noise (a nod to Brain2Qwerty) */
  const dec = $(".decode");
  if (dec && !reduced) {
    const text = dec.dataset.text, status = $(".decode-status"), cer = $(".decode-status .cer"), st = $(".decode-status .status-text");
    const abc = "qwertyuiopasdfghjklzxcvbnm";
    dec.setAttribute("aria-hidden", "true"); dec.textContent = "";
    const spans = [...text].map((ch, i) => { const s = document.createElement("span"); s.textContent = ch === " " ? " " : abc[(Math.random() * 26) | 0]; dec.appendChild(s); return { s, ch, at: 500 + i * 24 + Math.random() * 650 }; });
    const letters = spans.filter(o => o.ch !== " ").length;
    let t0 = 0, frame = 0;
    const step = ts => {
      t0 ||= ts; const el = ts - t0; let left = 0; frame++;
      for (const o of spans) {
        if (o.ch === " ") continue;
        if (el >= o.at) { if (!o.done) { o.s.textContent = o.ch; o.s.className = ""; o.done = true; } }
        else { left++; if (frame % 3 === 0) { o.s.textContent = abc[(Math.random() * 26) | 0]; o.s.className = Math.random() < 0.18 ? "w" : "u"; } }
      }
      cer.textContent = `CER ${Math.round((100 * left) / letters)}%`;
      if (left) requestAnimationFrame(step);
      else { status.classList.add("done"); st.textContent = "decoded from 21 channels"; cer.textContent = "CER 0%"; }
    };
    setTimeout(() => requestAnimationFrame(step), 350);
  } else if (dec) { $(".decode-status")?.remove(); }

  /* featured card spotlight */
  $$(".fcard").forEach(c => c.addEventListener("pointermove", e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty("--mx", `${e.clientX - r.left}px`); c.style.setProperty("--my", `${e.clientY - r.top}px`);
  }));

  /* featured videos play only while visible */
  $$("video[data-autoplay]").forEach(v => {
    if (reduced) return;
    onVisible(v, on => {
      if (on) { if (v.preload === "none") v.preload = "auto"; v.play().catch(() => {}); }
      else v.pause();
    });
  });

  /* Brain2Qwerty: typing → MEG → decoding */
  const kd = $(".kbd-demo");
  if (kd) {
    const typed = kd.dataset.typed, decoded = kd.dataset.decoded;
    const tEl = $(".typed", kd), dEl = $(".decoded", kd), path = $(".kbd-trace path", kd);
    const keys = new Map($$(".key", kd).map(k => [k.dataset.k, k]));
    const N = 140, sig = new Array(N).fill(0); let bump = 0, n1 = 0, live = false, timer = 0, sraf = 0;
    const drawTrace = () => {
      n1 = 0.7 * n1 + 0.3 * randn(); sig.push(0.18 * n1 + bump); sig.shift(); bump *= 0.82;
      path.setAttribute("d", sig.map((v, i) => `${i ? "L" : "M"}${(i / (N - 1)) * 600} ${35 - v * 22}`).join(""));
    };
    const traceLoop = () => { drawTrace(); sraf = requestAnimationFrame(traceLoop); };
    const wait = ms => new Promise(r => { timer = setTimeout(r, ms); });
    const run = async () => {
      while (live) {
        tEl.textContent = ""; dEl.textContent = "";
        for (const ch of typed) {
          if (!live) return;
          const k = keys.get(ch); k?.classList.add("hit"); setTimeout(() => k?.classList.remove("hit"), 170);
          tEl.textContent += ch; bump = ch === " " ? 0.5 : 1.1 + Math.random() * 0.5;
          await wait(70 + Math.random() * 90);
        }
        await wait(500);
        const tw = typed.split(" "), dw = decoded.split(" ");
        for (let i = 0; i < dw.length; i++) {
          if (!live) return;
          const s = document.createElement("span"); s.textContent = dw[i] + (i < dw.length - 1 ? " " : "");
          if (dw[i] !== tw[i]) s.className = "miss";
          dEl.appendChild(s); await wait(150);
        }
        await wait(3200);
      }
    };
    if (reduced) { tEl.textContent = typed; dEl.innerHTML = decoded.split(" ").map((w, i) => w === typed.split(" ")[i] ? w : `<span class="miss">${w}</span>`).join(" "); for (let i = 0; i < N; i++) drawTrace(); }
    else onVisible(kd, v => {
      if (v && !live) { live = true; run(); traceLoop(); }
      else if (!v && live) { live = false; clearTimeout(timer); cancelAnimationFrame(sraf); }
    });
  }

  /* publications: filter, search, expand */
  const cards = $$(".pcard"), groups = $$(".year-group"), empty = $(".pubs .empty"), input = $(".search input");
  let filter = "all";
  const apply = () => {
    const q = (input?.value || "").toLowerCase().trim().split(/\s+/).filter(Boolean);
    let shown = 0;
    cards.forEach(c => { const ok = (filter === "all" || c.dataset.topic === filter) && q.every(w => c.dataset.search.includes(w)); c.hidden = !ok; shown += ok; });
    groups.forEach(gr => { gr.hidden = !$$(".pcard", gr).some(c => !c.hidden); });
    if (empty) empty.hidden = shown > 0;
  };
  $$(".chip").forEach(ch => ch.addEventListener("click", () => {
    $$(".chip").forEach(c => { c.classList.toggle("active", c === ch); c.setAttribute("aria-pressed", c === ch); });
    filter = ch.dataset.filter; apply();
  }));
  input?.addEventListener("input", apply);
  addEventListener("keydown", e => {
    if (e.key === "/" && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); input?.focus(); }
    if (e.key === "Escape" && document.activeElement === input) { input.value = ""; apply(); input.blur(); }
  });
  const toggle = (card, force, animate = true) => {
    const open = force ?? !card.classList.contains("open");
    const set = () => { card.classList.toggle("open", open); $(".pcard-head", card).setAttribute("aria-expanded", open); };
    if (animate && document.startViewTransition && !reduced) {
      const sib = $$(".pcard", card.parentElement);
      sib.forEach(c => { c.style.viewTransitionName = "pc-" + c.id.slice(4); });
      document.startViewTransition(set).finished.finally(() => sib.forEach(c => { c.style.viewTransitionName = ""; }));
    } else set();
    if (open) history.replaceState(null, "", "#" + card.id);
  };
  cards.forEach(c => $(".pcard-head", c).addEventListener("click", () => toggle(c)));
  $$(".copy-bib").forEach(b => b.addEventListener("click", async () => {
    const txt = $(".bib", b.closest(".pcard-text")).textContent, label = $("span", b);
    try { await navigator.clipboard.writeText(txt); label.textContent = "Copied!"; } catch (e) { label.textContent = "Copy failed"; }
    b.classList.add("done"); setTimeout(() => { label.textContent = "BibTeX"; b.classList.remove("done"); }, 1600);
  }));
  const fromHash = () => {
    const el = location.hash.startsWith("#pub-") ? document.getElementById(location.hash.slice(1)) : null;
    if (el && el.classList.contains("pcard")) { toggle(el, true, false); setTimeout(() => el.scrollIntoView({ block: "center" }), 60); }
  };
  addEventListener("hashchange", fromHash); fromHash();

  /* click-to-load YouTube */
  $$(".yt").forEach(b => b.addEventListener("click", () => {
    const f = document.createElement("iframe");
    f.src = `https://www.youtube-nocookie.com/embed/${b.dataset.id}?autoplay=1&rel=0`;
    f.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen"; f.allowFullscreen = true; f.title = b.getAttribute("aria-label");
    b.replaceChildren(f); b.style.backgroundImage = "none";
  }, { once: true }));

  /* footer wave */
  const fw = $(".footer-wave path");
  if (fw) {
    let ft = 0, fraf = 0;
    const wave = () => {
      ft += 0.012;
      let d = "";
      for (let i = 0; i <= 120; i++) { const x = i * 10, y = 30 + 9 * Math.sin(i * 0.11 + ft * 2) * Math.sin(i * 0.023 + ft * 0.7) + 4 * Math.sin(i * 0.37 - ft * 3) * g(i, 60 + 40 * Math.sin(ft * 0.5), 14); d += `${i ? "L" : "M"}${x} ${y.toFixed(1)}`; }
      fw.setAttribute("d", d);
      if (!reduced) fraf = requestAnimationFrame(wave);
    };
    wave(); cancelAnimationFrame(fraf);
    onVisible(fw.closest("svg"), v => { cancelAnimationFrame(fraf); if (v && !reduced) fraf = requestAnimationFrame(wave); });
  }
})();
