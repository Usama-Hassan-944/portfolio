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
        return { chapter, progress, center };
      });
      for (const { chapter, progress, center } of positions) {
        chapter.style.setProperty('--progress', progress.toFixed(4));
        // Mobile gets reduced parallax even when CSS reuses the desktop geometry.
        chapter.style.setProperty('--center', (center * (compact.matches ? 0.45 : 1)).toFixed(4));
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
      const label = toggle.querySelector('[data-motion-label]') || toggle;
      if (label) label.textContent = paused ? 'Resume motion' : 'Pause motion';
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
