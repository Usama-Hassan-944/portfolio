/* Native scroll, independent chapter tracks. CSS owns all choreography. */
(() => {
  'use strict';

  const chapters = [...document.querySelectorAll('.chapter[data-scene]')];
  if (!chapters.length || !window.IntersectionObserver || !window.matchMedia) return;

  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const compact = matchMedia('(max-width: 640px), (pointer: coarse)');
  const toggles = [...document.querySelectorAll('[data-motion-toggle]')];
  const visible = new Set();
  // Deliberately different speeds for the chapter lighting layers.
  const ambientPeriods = { arrival: 12000, motion: 16000, portrait: 13000, finale: 18000 };
  const TAU = Math.PI * 2;
  let paused = false;
  let frame = null;
  let needsMeasure = true;
  let ambientTime = 0;
  let lastAmbientTick = null;
  const ambientScenes = new Set();

  try { paused = localStorage.getItem('portfolio-pause-motion') === 'true'; } catch {}

  const isEnabled = () => !paused && !reduced.matches;
  const isRunning = () => isEnabled() && !document.hidden;
  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
  // Viewport-relative cues finish before the visitor reaches the primary content.
  // The shorter track also works for chapters several screens tall on mobile.
  function ease(value) {
    const p = clamp(value, 0, 1);
    return p * p * (3 - 2 * p);
  }

  function requestFrame() {
    if (frame === null && isRunning() && visible.size) frame = requestAnimationFrame(render);
  }

  function stopFrame() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
    lastAmbientTick = null;
  }

  function invalidate() {
    needsMeasure = true;
    requestFrame();
  }

  function render(now) {
    frame = null;
    if (!isRunning() || !visible.size) {
      lastAmbientTick = null;
      return;
    }
    if (needsMeasure) {
      needsMeasure = false;
      const viewport = Math.max(1, root.clientHeight);
      // Batch reads before writing properties so no chapter scripts cause forced reflow.
      const positions = [...visible].map(chapter => {
        const { top, height } = chapter.getBoundingClientRect();
        const progress = clamp((viewport - top) / (viewport + height), 0, 1);
        const center = clamp((viewport / 2 - top - height / 2) / ((viewport + height) / 2), -1, 1);
        const entry = clamp((viewport - top) / (viewport * 0.8), 0, 1);
        const departure = ease((viewport * 0.24 - top - height) / (viewport * 0.24));
        return { chapter, progress, center, entry, departure };
      });
      for (const { chapter, progress, center, entry, departure } of positions) {
        const attenuation = compact.matches ? 0.44 : 1;
        const put = (key, value) => chapter.style.setProperty(key, value.toFixed(4));
        put('--progress', progress);
        put('--center', center * attenuation);
        put('--depth', attenuation);
        put('--entry', ease(entry));
        put('--entry-late', ease((entry - 0.18) / 0.82));
        put('--exit', departure);
        // These clocks are independent, including their phase, not just their distance.
        put('--near', (ease(progress) * 2 - 1) * attenuation);
        put('--mid', center * attenuation);
        put('--far', (ease(0.12 + progress * 0.7) * 2 - 1) * attenuation);
      }
    }
    // Handhelds keep the reversible scroll treatment but omit perpetual ambient animation.
    if (!compact.matches && ambientScenes.size) {
      if (lastAmbientTick === null || now - lastAmbientTick >= 1000 / 30) {
        ambientTime += lastAmbientTick === null ? 0 : Math.min(50, now - lastAmbientTick);
        lastAmbientTick = now;
        for (const chapter of ambientScenes) {
          const period = ambientPeriods[chapter.dataset.scene];
          chapter.style.setProperty('--ambient', Math.sin((ambientTime / period) * TAU).toFixed(4));
        }
      }
      requestFrame();
    } else {
      lastAmbientTick = null;
    }
  }

  const observer = new IntersectionObserver(entries => {
    for (const { target, isIntersecting, intersectionRatio } of entries) {
      // Ignore edge contact with zero painted area.
      const active = isIntersecting && intersectionRatio > 0;
      if (active) {
        visible.add(target);
        if (ambientPeriods[target.dataset.scene]) ambientScenes.add(target);
      } else {
        visible.delete(target);
        ambientScenes.delete(target);
      }
      target.toggleAttribute('data-active', active && isRunning());
    }
    if (!visible.size) stopFrame();
    invalidate();
  }, { threshold: [0, 0.005] });

  for (const chapter of chapters) observer.observe(chapter);

  const resizeObserver = window.ResizeObserver ? new ResizeObserver(invalidate) : null;
  if (resizeObserver) for (const chapter of chapters) resizeObserver.observe(chapter);

  function sync() {
    stopFrame();
    root.dataset.motion = isEnabled() ? 'on' : 'off';
    for (const chapter of chapters) {
      chapter.toggleAttribute('data-active', isRunning() && visible.has(chapter));
      if (!isRunning() || compact.matches) chapter.style.removeProperty('--ambient');
    }
    for (const toggle of toggles) {
      toggle.hidden = reduced.matches;
      toggle.setAttribute('aria-pressed', String(paused));

    }
    invalidate();
  }

  for (const toggle of toggles) {
    toggle.addEventListener('click', () => {
      paused = !paused;
      try { localStorage.setItem('portfolio-pause-motion', String(paused)); } catch {}
      sync();
    });
  }

  for (const preference of [reduced, compact]) {
    if (preference.addEventListener) preference.addEventListener('change', sync);
    else if (preference.addListener) preference.addListener(sync);
  }

  addEventListener('scroll', invalidate, { passive: true });
  addEventListener('resize', invalidate, { passive: true });
  addEventListener('pageshow', sync);
  if (window.visualViewport) visualViewport.addEventListener('resize', invalidate, { passive: true });
  document.addEventListener('visibilitychange', sync);

  sync();
})();
