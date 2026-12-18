/* ==========================================================================
   BOARDTAPE.ORG: PROGRESSIVE ENHANCEMENTS (PLAIN ES2020)
   ========================================================================== */

(() => {
  "use strict";

  const announcer = document.getElementById("live-announcer");

  function announce(message) {
    if (!announcer) return;
    announcer.textContent = "";
    window.requestAnimationFrame(() => {
      announcer.textContent = message;
    });
  }

  /* ------------------------------------------------------------------------
     1. DISCIPLINED GPU PARALLAX (prefers-reduced-motion & >= 768px aware)
     ------------------------------------------------------------------------ */
  function initParallax() {
    const items = Array.from(document.querySelectorAll("[data-parallax]"));
    if (items.length === 0) return;

    const MAX_SHIFT = 44;
    const reducedQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    const desktopQuery = window.matchMedia("(min-width: 768px)");

    const entries = items.map((el) => ({
      el,
      depth: Number.parseFloat(el.dataset.parallax || "0") || 0,
      visible: false,
      isFixed: false,
      baseTop: 0,
      height: 0,
    }));

    let rafId = 0;

    function clearTransforms() {
      for (const item of entries) {
        item.el.style.transform = "";
        item.el.style.willChange = "";
      }
    }

    function measure() {
      const scrollY = window.scrollY;
      for (const item of entries) {
        const prev = item.el.style.transform;
        item.el.style.transform = "";
        item.isFixed = window.getComputedStyle(item.el.parentElement || item.el).position === "fixed";
        const rect = item.el.getBoundingClientRect();
        item.baseTop = rect.top + scrollY;
        item.height = rect.height;
        item.el.style.transform = prev;
      }
    }

    function update() {
      rafId = 0;
      if (reducedQuery.matches || !desktopQuery.matches) {
        clearTransforms();
        return;
      }

      const scrollY = window.scrollY;
      const vh = window.innerHeight || 1;

      for (const item of entries) {
        if (!item.visible) continue;
        let rawOffset;
        if (item.isFixed) {
          rawOffset = scrollY * item.depth * 0.25;
        } else {
          const centerDelta = item.baseTop + item.height * 0.5 - (scrollY + vh * 0.5);
          rawOffset = centerDelta * item.depth;
        }
        const clamped = Math.max(-MAX_SHIFT, Math.min(MAX_SHIFT, rawOffset));
        item.el.style.transform = `translate3d(0, ${clamped.toFixed(2)}px, 0)`;
      }
    }

    function schedule() {
      if (rafId !== 0) return;
      rafId = window.requestAnimationFrame(update);
    }

    const observer = new IntersectionObserver(
      (records) => {
        for (const rec of records) {
          const entry = entries.find((item) => item.el === rec.target);
          if (!entry) continue;
          entry.visible = rec.isIntersecting;
          entry.el.style.willChange = rec.isIntersecting && !reducedQuery.matches ? "transform" : "";
        }
        schedule();
      },
      { rootMargin: "120px 0px" }
    );

    for (const item of entries) {
      observer.observe(item.el);
    }

    measure();
    schedule();

    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", () => {
      measure();
      schedule();
    }, { passive: true });

    const handlePolicyChange = () => {
      if (reducedQuery.matches || !desktopQuery.matches) {
        clearTransforms();
      } else {
        measure();
        schedule();
      }
    };

    reducedQuery.addEventListener("change", handlePolicyChange);
    desktopQuery.addEventListener("change", handlePolicyChange);
  }

  /* ------------------------------------------------------------------------
     2. HERO SAMPLE ARCHIVE SPECIMEN
     ------------------------------------------------------------------------ */
  function initTapeSpecimen() {
    const buttons = Array.from(document.querySelectorAll(".chapter-btn"));
    const timecodeEl = document.getElementById("specimen-timecode");
    const cueEl = document.getElementById("specimen-cue");
    const renditionEl = document.getElementById("specimen-rendition");
    const segments = Array.from(document.querySelectorAll("#specimen-meter .meter-seg"));

    if (buttons.length === 0 || !timecodeEl || !cueEl || !renditionEl) return;

    function selectChapter(btn) {
      const time = btn.dataset.time || "00:00:00";
      const head = Number.parseInt(btn.dataset.head || "0", 10);
      const cue = btn.dataset.cue || "";
      const rendition = btn.dataset.rendition || "";

      for (const item of buttons) {
        item.setAttribute("aria-pressed", item === btn ? "true" : "false");
      }

      timecodeEl.textContent = time;
      cueEl.textContent = cue;
      renditionEl.textContent = rendition;

      segments.forEach((seg, index) => {
        seg.classList.toggle("is-filled", index < head);
        seg.classList.toggle("is-head", index === head);
      });
    }

    for (const btn of buttons) {
      btn.addEventListener("click", () => selectChapter(btn));
    }
  }

  /* ------------------------------------------------------------------------
     3. REUSABLE COPY-TO-CLIPBOARD BUTTONS
     ------------------------------------------------------------------------ */
  function initCopyButtons() {
    const copyButtons = Array.from(document.querySelectorAll("[data-copy]"));
    if (copyButtons.length === 0) return;

    async function writeText(text) {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return;
      }
      const textarea = document.createElement("textarea");
      textarea.value = text;
      textarea.setAttribute("readonly", "");
      textarea.className = "sr-only";
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand("copy");
      textarea.remove();
    }

    for (const btn of copyButtons) {
      let resetTimer = 0;
      const labelEl = btn.querySelector(".copy-btn__text");
      const defaultLabel = labelEl ? labelEl.textContent : "Copy";

      btn.addEventListener("click", async () => {
        const value = btn.dataset.copy;
        if (!value) return;

        try {
          await writeText(value);
          btn.dataset.copied = "true";
          if (labelEl) labelEl.textContent = "Copied";
          announce(`Copied ${value} to clipboard.`);
        } catch {
          btn.dataset.copied = "false";
          if (labelEl) labelEl.textContent = "Failed";
          announce("Could not copy to clipboard.");
        }

        window.clearTimeout(resetTimer);
        resetTimer = window.setTimeout(() => {
          delete btn.dataset.copied;
          if (labelEl) labelEl.textContent = defaultLabel;
        }, 1800);
      });
    }
  }

  /* ------------------------------------------------------------------------
     4. SECTION-ALIGNED TIMECODE RAIL
     ------------------------------------------------------------------------ */
  function initTimecodeRail() {
    const ticks = Array.from(document.querySelectorAll(".timecode-tick[data-section]"));
    if (ticks.length === 0) return;

    const pairs = ticks
      .map((tick) => ({
        tick,
        id: tick.dataset.section || "",
        section: document.getElementById(tick.dataset.section || ""),
      }))
      .filter((item) => item.section !== null);

    if (pairs.length === 0) return;

    let currentId = "";
    let rafId = 0;

    function applyActive(nextId) {
      if (nextId === currentId) return;
      currentId = nextId;
      for (const item of pairs) {
        const active = item.id === nextId;
        item.tick.classList.toggle("is-active", active);
        if (active) {
          item.tick.setAttribute("aria-current", "location");
        } else {
          item.tick.removeAttribute("aria-current");
        }
      }
    }

    function update() {
      rafId = 0;
      const docEl = document.documentElement;
      const atBottom = window.scrollY + window.innerHeight >= docEl.scrollHeight - 24;
      if (atBottom) {
        applyActive(pairs[pairs.length - 1].id);
        return;
      }

      const threshold = (window.innerHeight || 900) * 0.35;
      let nextId = pairs[0].id;
      for (const item of pairs) {
        if (item.section.getBoundingClientRect().top <= threshold) {
          nextId = item.id;
        }
      }
      applyActive(nextId);
    }

    function schedule() {
      if (rafId !== 0) return;
      rafId = window.requestAnimationFrame(update);
    }

    update();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule, { passive: true });
  }

  /* ------------------------------------------------------------------------
     5. INTERACTIVE FOOTER CASSETTE DECK (GAPLESS WEB AUDIO)
     ------------------------------------------------------------------------ */
  function initCassetteDeck() {
    const deck = document.getElementById("cassette-deck");
    const soundBtn = document.getElementById("cassette-sound");
    const soundIconOff = document.getElementById("sound-icon-off");
    const soundIconOn = document.getElementById("sound-icon-on");
    const playBtn = document.getElementById("cassette-play");
    const playIcon = document.getElementById("cassette-play-icon");
    const sideBtn = document.getElementById("cassette-side");
    const sideLabel = document.getElementById("cassette-side-label");
    const counterEl = document.getElementById("cassette-counter");

    if (!deck || !playBtn || !sideBtn || !sideLabel || !counterEl) return;

    const SIDES = {
      A: {
        src: "/assets/audio/house-loop.mp3",
        label: "SIDE A · C-90 · HOUSE SET",
        btnText: "Side A",
        startSec: 24 * 60 + 15,
        loopDuration: 7.5,
      },
      B: {
        src: "/assets/audio/trance-loop.mp3",
        label: "SIDE B · C-90 · TRANCE SET",
        btnText: "Side B",
        startSec: 45 * 60 + 10,
        loopDuration: 7.111111,
      },
    };

    const reducedQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    let playing = !reducedQuery.matches;
    let soundOn = false;
    let activeKey = "A";
    let inView = false;
    let seconds = SIDES.A.startSec;

    let audioCtx = null;
    let gainNode = null;
    let activeSource = null;
    let activeEntry = null;
    let startedAt = 0;
    let startOffset = 0;
    let playToken = 0;
    const savedOffsets = { A: 0, B: 0 };
    const decodedCache = {};

    function formatTime(totalSeconds) {
      const hrs = Math.floor(totalSeconds / 3600);
      const mins = Math.floor((totalSeconds % 3600) / 60);
      const secs = totalSeconds % 60;
      return [hrs, mins, secs].map((n) => String(n).padStart(2, "0")).join(":");
    }

    function ensureAudioEngine() {
      if (audioCtx) return audioCtx;
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      audioCtx = new Ctx();
      gainNode = audioCtx.createGain();
      gainNode.gain.value = 0;
      gainNode.connect(audioCtx.destination);
      return audioCtx;
    }

    function unlockAudio() {
      try {
        if ("audioSession" in navigator && navigator.audioSession) {
          navigator.audioSession.type = "playback";
        }
      } catch {
        // audioSession not supported or read-only
      }
      const ctx = ensureAudioEngine();
      if (!ctx) return;
      if (ctx.state !== "running") {
        ctx.resume().catch(() => {});
      }
      try {
        const silent = ctx.createBuffer(1, 1, 22050);
        const src = ctx.createBufferSource();
        src.buffer = silent;
        src.connect(ctx.destination);
        src.start(0);
      } catch {
        // ignore if context is not yet ready
      }
    }

    function snapZeroCrossing(channel, idx, maxStep) {
      const lo = Math.max(1, idx - maxStep);
      for (let i = idx; i >= lo; i--) {
        if (channel[i] * channel[i - 1] <= 0) return i;
      }
      return idx;
    }

    function loadSide(key) {
      if (decodedCache[key]) return decodedCache[key];
      const ctx = ensureAudioEngine();
      if (!ctx) return Promise.reject(new Error("Web Audio unavailable"));

      decodedCache[key] = fetch(SIDES[key].src)
        .then((res) => {
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          return res.arrayBuffer();
        })
        .then((buf) => ctx.decodeAudioData(buf))
        .then((buffer) => {
          const ch = buffer.getChannelData(0);
          const sr = buffer.sampleRate;
          const scanLimit = Math.min(ch.length, Math.round(sr * 0.12));
          let onset = 0;
          for (let i = 0; i < scanLimit; i++) {
            if (Math.abs(ch[i]) > 0.025) {
              onset = snapZeroCrossing(ch, i, Math.round(sr * 0.002));
              break;
            }
          }
          const loopStart = onset / sr;
          const targetEnd = Math.min(
            buffer.length - 1,
            onset + Math.round(SIDES[key].loopDuration * sr)
          );
          const endIdx = snapZeroCrossing(ch, targetEnd, Math.round(sr * 0.002));
          const loopEnd = Math.max(loopStart + 0.5, endIdx / sr);
          return { buffer, loopStart, loopEnd };
        });

      return decodedCache[key];
    }

    function stopAudio() {
      playToken += 1;
      if (!audioCtx || !gainNode) return;
      if (activeSource && activeEntry) {
        const span = activeEntry.loopEnd - activeEntry.loopStart;
        const elapsed = Math.max(0, audioCtx.currentTime - startedAt);
        savedOffsets[activeKey] = (startOffset + elapsed) % span;
        const src = activeSource;
        activeSource = null;
        activeEntry = null;
        const now = audioCtx.currentTime;
        gainNode.gain.cancelScheduledValues(now);
        gainNode.gain.setValueAtTime(gainNode.gain.value, now);
        gainNode.gain.linearRampToValueAtTime(0, now + 0.015);
        window.setTimeout(() => {
          try {
            src.stop();
            src.disconnect();
          } catch {
            // already stopped
          }
        }, 25);
      }
    }

    async function syncAudio() {
      if (!soundOn || !playing) {
        stopAudio();
        return;
      }

      const token = ++playToken;
      const key = activeKey;
      try {
        const ctx = ensureAudioEngine();
        if (!ctx) throw new Error("Web Audio unavailable");
        if (ctx.state !== "running") {
          await ctx.resume();
        }
        const entry = await loadSide(key);
        if (token !== playToken || !soundOn || !playing || key !== activeKey) return;

        if (activeSource) {
          try {
            activeSource.stop();
            activeSource.disconnect();
          } catch {
            // already stopped
          }
        }

        const source = ctx.createBufferSource();
        source.buffer = entry.buffer;
        source.loop = true;
        source.loopStart = entry.loopStart;
        source.loopEnd = entry.loopEnd;
        source.connect(gainNode);

        const span = entry.loopEnd - entry.loopStart;
        const offsetInLoop = (savedOffsets[key] || 0) % span;
        const now = ctx.currentTime;
        gainNode.gain.cancelScheduledValues(now);
        gainNode.gain.setValueAtTime(0, now);
        gainNode.gain.linearRampToValueAtTime(0.7, now + 0.015);

        source.start(now, entry.loopStart + offsetInLoop);
        activeSource = source;
        activeEntry = entry;
        startedAt = now;
        startOffset = offsetInLoop;
      } catch {
        soundOn = false;
        syncSoundState();
      }
    }

    function syncSoundState() {
      if (!soundBtn) return;
      soundBtn.setAttribute("aria-pressed", soundOn ? "true" : "false");
      soundBtn.setAttribute("aria-label", soundOn ? "Mute cassette audio" : "Unmute cassette audio");
      const textEl = soundBtn.querySelector(".deck-btn__text");
      if (textEl) textEl.textContent = soundOn ? "Sound On" : "Muted";
      if (soundIconOff) soundIconOff.toggleAttribute("hidden", soundOn);
      if (soundIconOn) soundIconOn.toggleAttribute("hidden", !soundOn);
    }

    function syncPlayState() {
      deck.dataset.playing = playing ? "true" : "false";
      playBtn.setAttribute("aria-pressed", playing ? "true" : "false");
      const textEl = playBtn.querySelector(".deck-btn__text");
      if (textEl) textEl.textContent = playing ? "Pause" : "Play";
      if (playIcon) {
        playIcon.innerHTML = playing
          ? '<rect x="2" y="2" width="3" height="8" /><rect x="7" y="2" width="3" height="8" />'
          : '<polygon points="3,2 10,6 3,10" />';
      }
      syncAudio();
    }

    if (soundBtn) {
      soundBtn.addEventListener("click", () => {
        soundOn = !soundOn;
        if (soundOn) {
          unlockAudio();
        }
        if (soundOn && !playing) {
          playing = true;
          syncPlayState();
        } else {
          syncAudio();
        }
        syncSoundState();
        announce(soundOn ? `Audio unmuted: ${SIDES[activeKey].btnText} loop playing.` : "Audio muted.");
      });
    }

    playBtn.addEventListener("click", () => {
      playing = !playing;
      if (playing && soundOn) {
        unlockAudio();
      }
      syncPlayState();
      announce(playing ? "Cassette deck playing." : "Cassette deck paused.");
    });

    sideBtn.addEventListener("click", () => {
      stopAudio();
      activeKey = activeKey === "A" ? "B" : "A";
      savedOffsets[activeKey] = 0;
      const side = SIDES[activeKey];
      sideBtn.setAttribute("aria-pressed", activeKey === "B" ? "true" : "false");
      const textEl = sideBtn.querySelector(".deck-btn__text");
      if (textEl) textEl.textContent = side.btnText;
      sideLabel.textContent = side.label;
      seconds = side.startSec;
      counterEl.textContent = formatTime(seconds);
      if (soundOn && playing) {
        unlockAudio();
        syncAudio();
      }
      announce(`Flipped cassette to ${side.btnText}.`);
    });

    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          inView = entry.isIntersecting;
        }
      },
      { threshold: 0.05 }
    );
    observer.observe(deck);

    window.setInterval(() => {
      if (!playing || !inView || document.visibilityState !== "visible") return;
      seconds = (seconds + 1) % 5400;
      counterEl.textContent = formatTime(seconds);
    }, 1000);

    reducedQuery.addEventListener("change", () => {
      if (reducedQuery.matches && playing) {
        playing = false;
        syncPlayState();
      }
    });

    syncSoundState();
    syncPlayState();
  }

  /* ------------------------------------------------------------------------
     6. REUSABLE FILTER BARS (COMPATIBILITY MATRIX & CHANGELOG)
     ------------------------------------------------------------------------ */
  function initFilterBars() {
    const bars = Array.from(document.querySelectorAll("[data-filter-bar]"));
    if (bars.length === 0) return;

    for (const bar of bars) {
      const targetSelector = bar.dataset.filterTarget || "";
      const target = targetSelector ? document.querySelector(targetSelector) : null;
      if (!target) continue;

      const buttons = Array.from(bar.querySelectorAll("[data-filter]"));
      const items = Array.from(target.querySelectorAll("[data-filter-item]"));
      const countEl = bar.querySelector("[data-filter-count]");
      const section = bar.closest("section") || document;
      const emptyEl = section.querySelector("[data-filter-empty]");

      if (buttons.length === 0) continue;

      const applyFilter = (activeBtn) => {
        const filter = (activeBtn.dataset.filter || "all").toLowerCase();
        let visibleCount = 0;

        for (const btn of buttons) {
          btn.setAttribute("aria-pressed", btn === activeBtn ? "true" : "false");
        }

        for (const item of items) {
          const rawTags = item.dataset.filterTags || "";
          const tags = rawTags.toLowerCase().split(/\s+/).filter(Boolean);
          const match = filter === "all" || tags.includes(filter);
          item.hidden = !match;
          if (match) visibleCount += 1;
        }

        if (countEl) {
          countEl.textContent =
            filter === "all" ? `${items.length} shown` : `${visibleCount} of ${items.length} shown`;
        }

        if (emptyEl) {
          emptyEl.hidden = visibleCount > 0;
        }

        announce(`Showing ${visibleCount} of ${items.length} entries for ${activeBtn.textContent.trim()}.`);
      };

      bar.addEventListener("click", (event) => {
        const btn = event.target instanceof Element ? event.target.closest("[data-filter]") : null;
        if (!btn || !bar.contains(btn)) return;
        applyFilter(btn);
      });
    }
  }

  function initAll() {
    for (const init of [
      initParallax,
      initTapeSpecimen,
      initCopyButtons,
      initTimecodeRail,
      initCassetteDeck,
      initFilterBars,
    ]) {
      try {
        init();
      } catch (err) {
        console.error("[boardtape]", err);
      }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAll, { once: true });
  } else {
    initAll();
  }
})();
