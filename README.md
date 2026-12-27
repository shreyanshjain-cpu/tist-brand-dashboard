# TIST brand dashboard (v5.0 prototype)

Static site: one `index.html`, photos in `img/`, the petal mark in `mark/`. No build step, no framework, no environment variables.

## v5.0: the petal mark
The petal mark (TIST's AI and brand symbol) replaces the navy orb everywhere.
- `mark/tist-mark.js` defines `<tist-mark state="idle|thinking|static">`. Safari and iOS get HEVC with alpha (`.mov`), other browsers VP9 with alpha (`.webm`). Reduced motion shows `mark-poster.png`.
- Any `.orb` element becomes the mark automatically; the `busy` class switches it to the thinking loop.
- After login the intro plays once per session, then the mark flies into the brand switcher and a second one pops into the search bar. "Replay intro" in the sidebar, or `?intro=bloom` / `?intro=sunflower`, plays it again.
- Videos are rendered from `mark_intro.blend` (scenes A_Idle, B_Thinking, C_IntroBloom, D_IntroSunflower, 30 fps). The .blend is not in this repo.

## Deploy on Vercel
Framework preset: Other. No build command. Output directory: project root. The site is `noindex`.
