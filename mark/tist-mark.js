/* <tist-mark state="idle|thinking|static">  — the TIST petal mark (AI + brand symbol).
   Transparent video rendered in Blender (mark_intro.blend). Safari/iOS get HEVC-with-alpha (.mov),
   everyone else VP9-alpha (.webm). prefers-reduced-motion, or state="static", shows the poster PNG.
   Every video is full-frame 1:1 with the mark at the same size and position, so the intros,
   the idle loop and the poster line up exactly.
   API: el.state = "idle" | "thinking" | "static";  await el.playIntro("bloom" | "sunflower")      */
(() => {
  if (customElements.get("tist-mark")) return;
  const BASE = (document.currentScript && document.currentScript.src.replace(/[^/]*$/, "")) || "mark/";
  const REDUCED = matchMedia("(prefers-reduced-motion: reduce)");
  const ua = navigator.userAgent;
  const WEBKIT = /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ||
    (/Safari\//.test(ua) && !/Chrome|Chromium|CriOS|Edg|OPR|Android|Firefox|FxiOS/.test(ua));
  // mark spans ~52% of the video frame: scale the video so the mark fills the host box
  const K = 1.92;

  const css = `
  tist-mark{display:inline-block;position:relative;width:100%;height:100%;vertical-align:middle;contain:layout style}
  tist-mark>.tm-l{position:absolute;left:50%;top:50%;width:${K * 100}%;height:${K * 100}%;transform:translate(-50%,-50%);
    pointer-events:none;object-fit:contain;transition:opacity .16s linear;max-width:none}
  tist-mark>.tm-l.off{opacity:0}
  tist-mark>.tm-intro{z-index:2}`;
  const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  const src = name => {
    const mov = `<source src="${BASE}mark-${name}.mov" type='video/mp4; codecs="hvc1"'>`;
    const webm = `<source src="${BASE}mark-${name}.webm" type='video/webm; codecs="vp9"'>`;
    return WEBKIT ? mov + webm : webm + mov;
  };
  const makeVideo = (name, loop) => {
    const v = document.createElement("video");
    v.className = "tm-l"; v.muted = true; v.defaultMuted = true; v.playsInline = true; v.loop = loop;
    v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.setAttribute("aria-hidden", "true");
    v.preload = "auto"; v.disablePictureInPicture = true;
    v.innerHTML = src(name);
    return v;
  };
  const io = "IntersectionObserver" in window ? new IntersectionObserver(es => es.forEach(e => {
    e.target._vis = e.isIntersecting; e.target._sync();
  }), { rootMargin: "80px" }) : null;

  class TistMark extends HTMLElement {
    static get observedAttributes() { return ["state"]; }
    get state() { return this.getAttribute("state") || "idle"; }
    set state(v) { this.setAttribute("state", v); }
    connectedCallback() {
      if (!this._b) {
        this._b = true; this._vis = true; this._v = {};
        this.setAttribute("aria-hidden", "true");
        const p = this._poster = document.createElement("img");
        p.className = "tm-l"; p.alt = ""; p.decoding = "async"; p.src = BASE + "mark-poster.png";
        this.appendChild(p);
      }
      io && io.observe(this);
      this._sync();
    }
    disconnectedCallback() { io && io.unobserve(this); Object.values(this._v || {}).forEach(v => v.pause()); }
    attributeChangedCallback() { this._b && this._sync(); }
    _layer(name) {
      if (!this._v[name]) { const v = this._v[name] = makeVideo(name, true); v.classList.add("off"); this.appendChild(v); }
      return this._v[name];
    }
    _sync() {
      if (!this._b) return;
      const s = (REDUCED.matches || this.state === "static") ? "static" : this.state === "thinking" ? "thinking" : "idle";
      if (s === "static") { Object.values(this._v).forEach(v => { v.pause(); v.classList.add("off"); }); this._poster.classList.remove("off"); return; }
      if (this._intro) return;               // an intro is playing; it hands over to idle itself
      const on = this._layer(s);
      Object.entries(this._v).forEach(([n, v]) => { if (n !== s) { v.classList.add("off"); setTimeout(() => v.classList.contains("off") && v.pause(), 200); } });
      if (this._vis) {
        const go = () => { if (this._intro || this.state !== s) return; on.classList.remove("off"); this._poster.classList.add("off"); };
        on.readyState >= 2 ? go() : on.addEventListener("loadeddata", go, { once: true });
        on.play().catch(() => {});
      } else on.pause();
    }
    /* Plays an intro once, then cuts to the idle loop on the identical frame. Resolves when idle is showing. */
    playIntro(name = "bloom") {
      if (REDUCED.matches) { this.state = "static"; return Promise.resolve(); }
      return new Promise(resolve => {
        this._intro = true;                  // claim the element first so a pending idle load can't show through
        const idle = this._layer("idle"); idle.pause(); idle.currentTime = 0; idle.classList.add("off");
        this._poster.classList.add("off");   // intros start from an empty frame: don't flash the finished mark first
        const v = this._intro = makeVideo("intro-" + name, false);
        v.classList.add("tm-intro", "off");
        this.appendChild(v);
        let done = false;
        const finish = () => {
          if (done) return; done = true;
          this._intro = null;
          idle.currentTime = 0; idle.classList.remove("off"); this._poster.classList.add("off");
          const p = idle.play(); (p && p.catch) && p.catch(() => {});
          const drop = () => { v.remove(); this._sync(); resolve(); };
          idle.requestVideoFrameCallback ? idle.requestVideoFrameCallback(drop) : setTimeout(drop, 50);
        };
        this._skipIntro = finish;
        v.addEventListener("ended", finish, { once: true });
        v.addEventListener("error", finish, { once: true });
        v.addEventListener("loadeddata", () => { v.classList.remove("off"); this._poster.classList.add("off"); }, { once: true });
        const t = setTimeout(() => { if (v.readyState < 2) finish(); }, 4000);   // never block the page on a slow network
        v.addEventListener("playing", () => clearTimeout(t), { once: true });
        v.play().catch(finish);
      });
    }
    skipIntro() { this._skipIntro && this._skipIntro(); }
  }
  customElements.define("tist-mark", TistMark);
  REDUCED.addEventListener && REDUCED.addEventListener("change", () => document.querySelectorAll("tist-mark").forEach(m => m._sync()));
})();
