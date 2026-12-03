"""Small browser UI for the GrowwCG Weekly Pulse prototype."""

PAGE_STYLE = """
<style>
:root {
  color-scheme: light;
  --ink: #263a32;
  --muted: #718078;
  --line: #e7dfce;
  --paper: #fbf6e9;
  --card: #fffdf7;
  --green: #237b63;
  --green-soft: #e2f1e7;
  --mint: #cce8d8;
  --coral: #e88770;
  --coral-soft: #f9e3d9;
  --mango: #e4b85e;
  --mango-soft: #f7edcf;
  --lagoon: #75b9b0;
  --lavender: #e9e3f2;
  --amber: #805b16;
  --amber-soft: #fbf0d2;
  --red: #a43b37;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background:
    radial-gradient(ellipse at 4% 4%, rgb(204 232 216 / 32%), transparent 28rem),
    radial-gradient(ellipse at 96% 28rem, rgb(249 227 217 / 28%), transparent 25rem),
    var(--paper);
  color: var(--ink);
  font: 16px/1.55 ui-rounded, "Avenir Next", system-ui, -apple-system, "Segoe UI", sans-serif;
}
a { color: var(--green); }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible {
  outline: 3px solid var(--coral);
  outline-offset: 3px;
}
.skip { position: absolute; left: -10000px; top: auto; }
.skip:focus { left: 1rem; top: 1rem; background: var(--card); padding: .7rem; z-index: 5; }
.topbar {
  position: sticky;
  top: 0;
  z-index: 2;
  background: rgb(251 246 233 / 94%);
  border-bottom: 1px solid var(--line);
  backdrop-filter: blur(12px);
}
.nav {
  max-width: 1180px;
  min-height: 76px;
  margin: auto;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}
.brand { display: inline-flex; align-items: center; text-decoration: none; }
.brand svg { display: block; width: 244px; height: auto; overflow: visible; }
.brand .brand-word {
  fill: var(--ink);
  font: 750 23px/1 ui-rounded, "Avenir Next", system-ui, sans-serif;
  letter-spacing: -1.15px;
}
.brand .brand-trace {
  fill: none;
  stroke: var(--green);
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.brand .brand-trace-tail { stroke: var(--coral); }
.navlinks { display: flex; gap: 20px; align-items: center; }
.navlinks a {
  color: var(--muted);
  flex-shrink: 0;
  font-size: .92rem;
  text-decoration: none;
  white-space: nowrap;
  padding: 8px 2px;
  border-bottom: 2px solid transparent;
}
.navlinks a:hover, .navlinks a[aria-current=page] {
  color: var(--green);
  border-bottom-color: var(--coral);
  font-weight: 700;
}
.wrap { max-width: 1180px; margin: 0 auto; padding: 42px 24px 70px; }
.eyebrow {
  text-transform: uppercase;
  letter-spacing: .13em;
  color: var(--green);
  font-size: .72rem;
  font-weight: 750;
}
.hero {
  position: relative;
  max-width: 940px;
  margin-bottom: 28px;
  padding: 26px 30px 25px;
  overflow: hidden;
  border: 1px solid rgb(231 223 206 / 80%);
  border-radius: 22px;
  background:
    radial-gradient(ellipse at 95% 0%, rgb(249 227 217 / 78%), transparent 20rem),
    linear-gradient(115deg, rgb(255 253 247 / 96%), rgb(242 247 230 / 88%));
  box-shadow: 0 8px 30px rgb(75 90 63 / 5%);
}
.hero:after {
  position: absolute;
  right: -40px;
  bottom: -82px;
  width: 210px;
  height: 150px;
  border: 1px solid rgb(117 185 176 / 28%);
  border-radius: 50%;
  content: "";
  transform: rotate(-24deg);
  pointer-events: none;
}
.hero h1 {
  position: relative;
  z-index: 1;
  max-width: 780px;
  margin: .45rem 0 1rem;
  font-size: clamp(2rem, 4vw, 3.4rem);
  line-height: 1.08;
  letter-spacing: -.055em;
}
.hero p { position: relative; z-index: 1; max-width: 740px; color: var(--muted); font-size: 1.04rem; }
.notice {
  margin: 20px 0;
  padding: 12px 15px;
  border: 1px solid #ead8ad;
  border-radius: 12px;
  background: var(--amber-soft);
  color: #61450d;
  font-size: .88rem;
}
.grid { display: grid; gap: 16px; }
.metrics { grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 24px 0; }
.card, .metric {
  position: relative;
  overflow: hidden;
  padding: 20px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: rgb(255 253 247 / 94%);
  box-shadow: 0 7px 22px rgb(75 90 63 / 4%);
}
.metric { min-height: 124px; }
.metric:nth-child(4n + 1) { border-top: 3px solid var(--lagoon); }
.metric:nth-child(4n + 2) { border-top: 3px solid var(--mango); }
.metric:nth-child(4n + 3) { border-top: 3px solid var(--coral); }
.metric:nth-child(4n) { border-top: 3px solid #b9a8d1; }
.metric span { display: block; max-width: 86%; color: var(--muted); font-size: .84rem; }
.metric strong { display: block; margin-top: 3px; font-size: 1.75rem; letter-spacing: -.04em; }
.metric-pulse {
  position: absolute;
  right: 15px;
  bottom: 17px;
  width: 48px;
  height: 24px;
  fill: none;
  stroke: var(--green);
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
  opacity: .52;
}
.metric:nth-child(4n + 2) .metric-pulse { stroke: #b1832d; }
.metric:nth-child(4n + 3) .metric-pulse { stroke: #c96e5c; }
.metric:nth-child(4n) .metric-pulse { stroke: #8b75ad; }
.layout { grid-template-columns: minmax(0, 1.35fr) minmax(280px, .8fr); align-items: start; }
.card h2 { margin: 0 0 7px; font-size: 1.2rem; letter-spacing: -.025em; }
.sub { margin: 0 0 18px; color: var(--muted); font-size: .9rem; }
.issue { padding: 15px 0; border-top: 1px solid var(--line); }
.issue:first-child { border-top: 0; }
.issue-head { display: flex; justify-content: space-between; gap: 12px; align-items: center; font-weight: 650; }
.issue-count { font-variant-numeric: tabular-nums; white-space: nowrap; }
.bar { height: 8px; margin: 10px 0 7px; overflow: hidden; border-radius: 99px; background: var(--mango-soft); }
.bar i {
  display: block;
  height: 100%;
  border-radius: 99px;
  background: linear-gradient(90deg, var(--lagoon), var(--green), var(--coral));
  box-shadow: 0 0 8px rgb(35 123 99 / 18%);
}
.minor { color: var(--muted); font-size: .82rem; }
.chip {
  display: inline-flex;
  align-items: center;
  padding: 4px 9px;
  border: 1px solid rgb(35 123 99 / 12%);
  border-radius: 99px;
  background: var(--green-soft);
  color: #235e43;
  font-size: .75rem;
  font-weight: 650;
}
.fee-list { margin: 0; padding: 0; list-style: none; }
.fee-list li { display: flex; justify-content: space-between; gap: 16px; padding: 11px 0; border-bottom: 1px solid var(--line); }
.fee-list li:last-child { border-bottom: 0; }
.draft { width: 100%; min-height: 170px; padding: 12px; border: 1px solid var(--line); border-radius: 12px; background: #fffefb; color: var(--ink); font: inherit; resize: vertical; }
.actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 12px; }
.button {
  padding: 9px 14px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--card);
  color: var(--ink);
  font: inherit;
  font-weight: 650;
  text-decoration: none;
  cursor: pointer;
  transition: transform .16s ease, box-shadow .16s ease, background-color .16s ease;
}
.button:hover:not(:disabled) { transform: translateY(-1px); box-shadow: 0 5px 14px rgb(42 72 56 / 10%); }
.button:disabled { opacity: .55; cursor: not-allowed; }
.button.primary { border-color: var(--green); background: var(--green); color: white; }
.button.primary:hover:not(:disabled) { background: #1b6b55; }
.status { min-height: 1.5em; margin: 12px 0 0; color: var(--green); font-size: .88rem; font-weight: 650; }
.pipeline { grid-template-columns: repeat(5, minmax(0, 1fr)); margin-top: 16px; }
.step { padding-top: 12px; border-top: 2px solid var(--mint); }
.step strong { display: block; }
.step span { color: var(--muted); font-size: .82rem; }
.toolbar { display: grid; grid-template-columns: 1fr 1fr 2fr auto; gap: 10px; margin: 20px 0; }
.field label { display: block; margin: 0 0 5px; color: var(--muted); font-size: .8rem; }
.field input, .field select { width: 100%; height: 42px; padding: 0 10px; border: 1px solid var(--line); border-radius: 10px; background: var(--card); color: var(--ink); font: inherit; }
.review-list { display: grid; gap: 11px; }
.review { padding: 16px; border: 1px solid var(--line); border-radius: 15px; background: var(--card); }
.review-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 9px; }
.review-meta strong { font-size: .87rem; }
.review p { margin: 0 0 10px; overflow-wrap: anywhere; }
.review-footer { display: flex; justify-content: space-between; gap: 12px; color: var(--muted); font-size: .8rem; }
.pagination { display: flex; justify-content: center; align-items: center; gap: 14px; margin: 20px 0; }
.empty { padding: 30px; color: var(--muted); text-align: center; }
.workflow { display: grid; gap: 12px; counter-reset: phase; }
.workflow article {
  display: grid;
  grid-template-columns: 48px 1fr;
  gap: 12px;
  padding: 17px;
  border: 1px solid var(--line);
  border-radius: 15px;
  background: var(--card);
}
.workflow article:before {
  display: grid;
  width: 34px;
  height: 34px;
  place-items: center;
  border-radius: 50%;
  background: var(--coral-soft);
  color: #a95949;
  content: counter(phase);
  counter-increment: phase;
  font-weight: 750;
}
.workflow h2 { margin: 0 0 5px; font-size: 1rem; }
.workflow p { margin: 0; color: var(--muted); font-size: .92rem; }
.footer { padding: 19px 24px; border-top: 1px solid var(--line); background: rgb(251 246 233 / 85%); color: var(--muted); font-size: .82rem; }
.footer-inner { display: flex; max-width: 1180px; margin: auto; justify-content: space-between; gap: 15px; flex-wrap: wrap; }
.platform-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); margin-top: 20px; align-items: start; }
.platform-card { width: 100%; max-width: 410px; margin: auto; padding: 0; border: 0; background: transparent; box-shadow: none; }
.phone-shell {
  position: relative;
  width: 100%;
  padding: 9px;
  border: 6px solid #3d4c44;
  border-radius: 37px;
  background: #3d4c44;
  box-shadow: 0 18px 34px rgb(52 64 54 / 16%), 0 4px 8px rgb(52 64 54 / 12%);
}
.android-device .phone-shell { border-radius: 31px; border-color: #42564b; background: #42564b; }
.iphone-device .phone-shell {
  padding: 8px;
  border: 7px solid #bdb5a8;
  border-radius: 46px;
  background: linear-gradient(145deg, #e0d9ce, #aaa397);
  box-shadow: 0 18px 34px rgb(91 72 61 / 15%), 0 4px 8px rgb(91 72 61 / 12%);
}
.phone-hardware {
  position: absolute;
  z-index: 2;
  top: 10px;
  left: 50%;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #19221e;
  transform: translateX(-50%);
}
.iphone-device .phone-hardware { top: 9px; width: 76px; height: 17px; border-radius: 99px; }
.phone-screen {
  min-height: 570px;
  padding: 31px 16px 18px;
  overflow: hidden;
  border-radius: 25px;
  background: linear-gradient(160deg, #fffef9, #f5f8ee);
}
.android-device .phone-screen { border-radius: 22px; }
.iphone-device .phone-screen { border-radius: 36px; background: linear-gradient(160deg, #fffdf9, #fcf0e9); }
.platform-title { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.platform-card h3 { margin: 0; font-size: 1rem; letter-spacing: -.02em; }
.phone-range { margin: 6px 0 14px; color: var(--muted); font-size: .74rem; }
.phone-rating-row { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }
.phone-rating-box { padding: 10px; border: 1px solid var(--line); border-radius: 12px; background: rgb(255 253 247 / 85%); }
.phone-rating-box span { display: block; color: var(--muted); font-size: .7rem; }
.phone-rating-box strong { display: block; font-size: 1.28rem; font-variant-numeric: tabular-nums; }
.phone-low-share { margin: 12px 1px 14px; }
.phone-low-share-head { display: flex; justify-content: space-between; gap: 8px; color: var(--muted); font-size: .73rem; }
.phone-low-share-head strong { color: var(--ink); }
.phone-meter { height: 6px; margin-top: 6px; overflow: hidden; border-radius: 99px; background: var(--coral-soft); }
.phone-meter i { display: block; height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--mango), var(--coral)); }
.phone-section-title { margin: 14px 0 5px; font-size: .8rem; font-weight: 750; }
.platform-issue { display: flex; justify-content: space-between; gap: 8px; padding: 7px 0; border-top: 1px solid rgb(231 223 206 / 75%); }
.platform-issue:first-child { border-top: 0; }
.platform-issue strong { display: block; font-size: .76rem; }
.platform-issue span { color: var(--muted); font-size: .69rem; text-align: right; white-space: nowrap; }
.phone-reviews { display: grid; gap: 8px; }
.phone-review { padding: 9px 10px; border: 1px solid rgb(231 223 206 / 85%); border-radius: 12px; background: rgb(255 255 255 / 75%); }
.phone-review-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 5px; }
.phone-review-theme { color: var(--green); font-size: .68rem; font-weight: 750; }
.phone-review-rating { color: #a64f43; font-size: .68rem; font-weight: 750; white-space: nowrap; }
.phone-review blockquote { margin: 0; color: var(--ink); font-size: .74rem; line-height: 1.45; overflow-wrap: anywhere; }
.phone-review cite { display: block; margin-top: 5px; color: var(--muted); font-size: .66rem; font-style: normal; }
.phone-footnote { margin: 10px 0 0; color: var(--muted); font-size: .65rem; }
.evidence { display: grid; gap: 7px; margin-top: 10px; }
.quote { margin: 0; padding: 9px 11px; border-left: 3px solid var(--lagoon); border-radius: 0 9px 9px 0; background: #f1f7ee; font-size: .86rem; }
.quote cite { display: block; margin-top: 4px; color: var(--muted); font-size: .76rem; font-style: normal; }
.divergence-list { margin: 8px 0 0; padding-left: 20px; }
.divergence-list li { margin: 6px 0; }
.sample-note { margin-top: 10px; }
@media (max-width: 850px) {
  .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .layout { grid-template-columns: 1fr; }
  .pipeline { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .toolbar { grid-template-columns: 1fr 1fr; }
  .toolbar .search { grid-column: span 2; }
}
@media (max-width: 700px) { .platform-grid { grid-template-columns: 1fr; } }
@media (max-width: 540px) {
  .nav { min-height: 0; padding: 12px 16px 0; align-items: flex-start; flex-direction: column; justify-content: center; gap: 5px; }
  .brand svg { width: 215px; }
  .navlinks { max-width: 100%; gap: 14px; overflow: auto; padding-bottom: 8px; }
  .wrap { padding: 25px 16px 48px; }
  .hero { padding: 22px 19px; border-radius: 17px; }
  .metrics { gap: 9px; }
  .metric, .card { padding: 15px; border-radius: 14px; }
  .metric strong { font-size: 1.45rem; }
  .toolbar { grid-template-columns: 1fr; }
  .toolbar .search { grid-column: auto; }
  .review-footer { flex-direction: column; gap: 4px; }
}
@media (prefers-reduced-motion: reduce) {
  *, *:before, *:after { scroll-behavior: auto !important; transition-duration: .01ms !important; }
}
.dashboard-hero { max-width: none; margin-bottom: 18px; padding: 21px 26px; }
.dashboard-hero h1 { margin-bottom: 8px; font-size: clamp(1.9rem, 3vw, 2.65rem); }
.dashboard-hero p { margin: 0 0 10px; font-size: .9rem; }
.dashboard-hero .actions { margin-top: 8px; }
.dashboard-heading { display: flex; justify-content: space-between; align-items: end; gap: 12px; margin: 18px 0 10px; }
.dashboard-heading h2 { margin: 0; font-size: 1.16rem; }
.dashboard-heading p { margin: 2px 0 0; color: var(--muted); font-size: .78rem; }
.metrics { margin: 14px 0; gap: 12px; }
.metric-snapshot {
  width: 100%;
  min-height: 108px;
  padding: 15px 16px;
  color: var(--ink);
  text-align: left;
  font: inherit;
  cursor: pointer;
  transition: transform .16s ease, box-shadow .16s ease;
}
.metric-snapshot:hover, .signal-snapshot:hover, .trend-theme:hover, .review-snapshot:hover {
  transform: translateY(-2px);
  box-shadow: 0 9px 24px rgb(75 90 63 / 11%);
}
.metric-snapshot .metric-hint { display: block; margin-top: 8px; color: var(--muted); font-size: .67rem; }
.dashboard-grid { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(300px, .85fr); gap: 14px; align-items: stretch; }
.dashboard-panel { min-width: 0; padding: 17px 19px; }
.dashboard-panel h2 { font-size: 1.04rem; }
.panel-heading { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 10px; }
.panel-heading h2 { margin: 0; }
.icon-button, .snapshot-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 32px;
  padding: 5px 9px;
  border: 1px solid var(--line);
  border-radius: 99px;
  background: var(--card);
  color: var(--green);
  font: inherit;
  font-size: .72rem;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
}
.icon-button:hover:not(:disabled), .snapshot-link:hover { border-color: var(--lagoon); background: var(--green-soft); }
.icon-button:disabled { opacity: .5; cursor: not-allowed; }
.platform-grid { gap: 12px; margin-top: 10px; }
.platform-card { max-width: 350px; cursor: pointer; }
.phone-shell { padding: 7px; border-width: 5px; border-radius: 32px; transition: transform .18s ease, box-shadow .18s ease; }
.platform-card:hover .phone-shell { transform: translateY(-3px); box-shadow: 0 22px 38px rgb(52 64 54 / 19%); }
.iphone-device .phone-shell { padding: 7px; border-width: 6px; border-radius: 39px; }
.phone-screen { min-height: 0; padding: 26px 13px 15px; }
.android-device .phone-screen { border-radius: 21px; }
.iphone-device .phone-screen { border-radius: 31px; }
.phone-range { margin: 4px 0 9px; font-size: .67rem; }
.phone-rating-row { gap: 7px; }
.phone-rating-box { padding: 7px 8px; border-radius: 9px; }
.phone-rating-box strong { font-size: 1.06rem; }
.phone-low-share { margin: 9px 1px 9px; }
.phone-section-title { margin: 10px 0 3px; font-size: .74rem; }
.platform-issue { padding: 5px 0; }
.platform-issue strong { font-size: .71rem; }
.platform-issue span { font-size: .66rem; }
.phone-reviews, .phone-footnote { display: none; }
.phone-more { display: flex; justify-content: space-between; align-items: center; margin-top: 9px; color: var(--green); font-size: .68rem; font-weight: 750; }
.live-platform-snapshot {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 7px 10px;
  width: 100%;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 15px;
  background: linear-gradient(145deg, #fffdf7, #f1f7ee);
  color: var(--ink);
  text-align: left;
  font: inherit;
  cursor: pointer;
  transition: transform .16s ease, box-shadow .16s ease;
}
.live-platform-snapshot:hover { transform: translateY(-2px); box-shadow: 0 9px 24px rgb(75 90 63 / 11%); }
.live-platform-snapshot > strong { align-self: center; }
.live-platform-rating { font-size: 1.25rem; font-weight: 750; }
.live-platform-themes { grid-column: 1 / -1; color: var(--muted); font-size: .74rem; }
.coverage-link { margin: 7px 0 0; padding: 0; border: 0; background: transparent; color: var(--muted); font: inherit; font-size: .72rem; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.signal-list { display: grid; gap: 3px; }
.signal-snapshot {
  display: grid;
  width: 100%;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 4px 12px;
  padding: 9px 8px;
  border: 0;
  border-top: 1px solid rgb(231 223 206 / 75%);
  border-radius: 8px;
  background: transparent;
  color: var(--ink);
  text-align: left;
  font: inherit;
  cursor: pointer;
}
.signal-snapshot:first-child { border-top: 0; }
.signal-name { font-size: .84rem; font-weight: 750; }
.signal-count { font-size: .76rem; font-variant-numeric: tabular-nums; }
.signal-meta { color: var(--muted); font-size: .7rem; }
.signal-meter { grid-column: 1 / -1; height: 4px; overflow: hidden; border-radius: 99px; background: var(--mango-soft); }
.signal-meter i { display: block; height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--lagoon), var(--coral)); }
.fee-visual { display: grid; grid-template-columns: minmax(110px, .8fr) minmax(0, 1.2fr); align-items: center; gap: 14px; }
.fee-donut {
  display: grid;
  width: min(100%, 150px);
  aspect-ratio: 1;
  place-items: center;
  margin: auto;
  padding: 14px;
  border: 0;
  border-radius: 50%;
  background: conic-gradient(var(--lagoon) 0 25%, var(--green) 25% 50%, var(--mango) 50% 75%, var(--coral) 75% 100%);
  cursor: pointer;
}
.fee-donut-center { display: grid; width: 100%; height: 100%; place-content: center; border-radius: 50%; background: var(--card); text-align: center; }
.fee-donut-center strong { font-size: 1.9rem; line-height: 1.1; }
.fee-donut-center span { color: var(--muted); font-size: .68rem; }
.fee-list { display: grid; gap: 2px; }
.fee-list li { padding: 5px 0; border-bottom: 0; }
.fee-item {
  display: grid;
  width: 100%;
  grid-template-columns: 9px minmax(0, 1fr) auto;
  align-items: center;
  gap: 7px;
  padding: 5px 0;
  border: 0;
  background: transparent;
  color: var(--ink);
  text-align: left;
  font: inherit;
  cursor: pointer;
}
.fee-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--lagoon); }
.fee-item-label { font-size: .72rem; }
.fee-item strong { font-size: .74rem; }
.fee-brief { margin: 9px 0 0; color: var(--muted); font-size: .68rem; }
.trend-card { margin-top: 14px; padding: 17px 19px; }
.trend-header { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.trend-header h2 { margin: 0; }
.trend-legend { display: flex; gap: 14px; color: var(--muted); font-size: .7rem; }
.trend-legend span { display: inline-flex; align-items: center; gap: 5px; }
.trend-legend i { width: 16px; height: 3px; border-radius: 99px; background: var(--green); }
.trend-legend .ios-key { background: #849ab9; }
.trend-chart { display: block; width: 100%; height: auto; margin: 7px 0 0; overflow: visible; }
.trend-gridline { stroke: #e8e0d1; stroke-width: 1; }
.trend-android { fill: none; stroke: var(--green); stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
.trend-ios { fill: none; stroke: #849ab9; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
.trend-dot-android { fill: var(--green); }
.trend-dot-ios { fill: #849ab9; }
.trend-labels { display: grid; grid-template-columns: repeat(var(--trend-count, 5), minmax(0, 1fr)); gap: 5px; }
.trend-theme {
  min-height: 48px;
  padding: 6px;
  border: 1px solid transparent;
  border-radius: 10px;
  background: transparent;
  color: var(--ink);
  font: inherit;
  cursor: pointer;
}
.trend-theme:hover { border-color: var(--line); background: var(--card); }
.trend-theme strong { display: block; font-size: .68rem; line-height: 1.25; }
.trend-theme span { display: block; margin-top: 3px; color: var(--muted); font-size: .63rem; }
.draft-snapshot { display: flex; justify-content: space-between; align-items: center; gap: 14px; margin-top: 14px; padding: 13px 16px; }
.draft-snapshot h2 { margin: 0; font-size: .94rem; }
.draft-snapshot p { margin: 2px 0 0; color: var(--muted); font-size: .72rem; }
.draft-snapshot-actions { display: flex; flex-wrap: wrap; gap: 8px; }
.pulse-hero h1 { max-width: 650px; }
.pulse-hero > p { max-width: 620px; }
.hero-flourish {
  position: absolute;
  z-index: 1;
  top: 50%;
  right: 28px;
  display: grid;
  width: 184px;
  gap: 5px;
  padding: 15px;
  transform: translateY(-42%) rotate(4deg);
  border: 1px solid #dfd2b7;
  border-radius: 17px;
  background: linear-gradient(145deg, #fffdf7, #f8edcf);
  box-shadow: 0 9px 22px rgb(75 90 63 / 11%);
}
.hero-flourish-tag { color: #8b7550; font-size: .55rem; font-weight: 800; letter-spacing: .12em; }
.hero-flourish strong { font-family: Georgia, serif; font-size: 1.08rem; line-height: 1.2; }
.hero-flourish small { color: var(--muted); font-size: .65rem; }
.hero-flourish-line { width: 100%; height: 22px; color: var(--green); }
.hero-flourish-line svg { width: 100%; height: 100%; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.detail-dialog {
  width: min(680px, calc(100vw - 28px));
  max-width: none;
  max-height: min(82vh, 820px);
  margin: auto;
  padding: 0;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 21px;
  background: var(--card);
  color: var(--ink);
  box-shadow: 0 24px 80px rgb(38 58 50 / 25%);
}
.detail-dialog::backdrop { background: rgb(25 42 35 / 48%); backdrop-filter: blur(3px); }
.detail-head { position: sticky; top: 0; z-index: 1; display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 16px 19px; border-bottom: 1px solid var(--line); background: rgb(255 253 247 / 96%); }
.detail-head h2 { margin: 0; font-size: 1.12rem; }
.detail-close { width: 34px; height: 34px; border: 1px solid var(--line); border-radius: 50%; background: var(--card); color: var(--ink); font-size: 1.15rem; cursor: pointer; }
.detail-body { max-height: calc(82vh - 68px); padding: 18px 20px 22px; overflow: auto; }
.detail-body p { margin: 0 0 12px; color: var(--muted); font-size: .9rem; }
.detail-body .detail-lead { color: var(--ink); font-weight: 650; }
.detail-body .detail-full-review { color: var(--ink); overflow-wrap: anywhere; white-space: pre-wrap; }
.detail-body blockquote { margin: 9px 0; padding: 11px 13px; border-left: 3px solid var(--lagoon); border-radius: 0 11px 11px 0; background: #f1f7ee; line-height: 1.55; overflow-wrap: anywhere; white-space: pre-wrap; }
.detail-body cite { display: block; margin-top: 6px; color: var(--muted); font-size: .75rem; font-style: normal; }
.detail-body textarea { width: 100%; min-height: 220px; padding: 13px; border: 1px solid var(--line); border-radius: 12px; background: #fffefb; color: var(--ink); font: inherit; resize: vertical; }
.review-filter-card { margin: 14px 0 12px; padding: 18px; }
.review-filter-heading { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.review-filter-heading h2 { margin: 0; font-size: 1rem; }
.review-filter-heading p { margin: 3px 0 0; color: var(--muted); font-size: .73rem; }
.filter-choices { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 8px; }
.filter-group { min-width: 0; margin: 14px 0 0; padding: 0; border: 0; }
.filter-group legend, .review-filter-field label { color: var(--muted); font-size: .72rem; font-weight: 700; }
.filter-choice { min-height: 36px; padding: 6px 11px; border: 1px solid var(--line); border-radius: 999px; background: #fffefb; color: var(--ink); font: inherit; font-size: .75rem; font-weight: 700; cursor: pointer; transition: transform .14s ease, background .14s ease, border-color .14s ease; }
.filter-choice:hover:not(:disabled) { transform: translateY(-1px); border-color: var(--lagoon); }
.filter-choice[aria-pressed="true"] { border-color: var(--green); background: var(--green-soft); color: var(--green); }
.filter-choice[data-filter-group="tone"][data-value="sarcastic"][aria-pressed="true"] { border-color: var(--coral); background: var(--coral-soft); color: #854d3d; }
.filter-choice[data-filter-group="tone"][data-value="genuine"][aria-pressed="true"] { border-color: var(--lagoon); background: #e2f2eb; color: #286c59; }
.filter-choice[data-filter-group="tone"][data-value="frustrated"][aria-pressed="true"] { border-color: var(--mango); background: var(--mango-soft); color: #805b16; }
.filter-choice[data-filter-group="rating"] { min-width: 42px; color: #956b18; }
.filter-choice[data-filter-group="rating"][aria-pressed="true"] { border-color: var(--mango); background: var(--mango-soft); color: #805b16; }
.review-filter-help { margin: 6px 0 0; color: var(--muted); font-size: .68rem; }
.review-filter-bottom { display: grid; grid-template-columns: minmax(170px, .75fr) minmax(210px, 1.25fr) minmax(120px, .55fr) auto; align-items: end; gap: 10px; margin-top: 14px; }
.review-filter-field label { display: block; margin-bottom: 5px; }
.review-filter-field input, .review-filter-field select { width: 100%; height: 40px; padding: 0 10px; border: 1px solid var(--line); border-radius: 10px; background: #fffefb; color: var(--ink); font: inherit; font-size: .82rem; }
.review-filter-actions { display: flex; flex-wrap: wrap; gap: 7px; }
.review-filter-actions .button { min-height: 40px; padding: 8px 12px; font-size: .78rem; }
.review-results-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin: 17px 0 10px; }
.review-results-head h2 { margin: 0; font-size: 1rem; }
.review-results-head p { margin: 2px 0 0; color: var(--muted); font-size: .73rem; }
.review-active-filters { max-width: 55%; color: var(--green); text-align: right; font-size: .7rem; font-weight: 700; }
.review-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 850px) {
  .review-filter-bottom { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .review-filter-actions { grid-column: span 2; }
}
@media (max-width: 600px) {
  .review-filter-card { padding: 14px; }
  .review-filter-bottom { grid-template-columns: 1fr; }
  .review-filter-actions { grid-column: auto; }
  .review-results-head { align-items: flex-start; flex-direction: column; }
  .review-active-filters { max-width: 100%; text-align: left; }
}
.review-snapshot {
  display: grid;
  gap: 6px;
  width: 100%;
  min-height: 132px;
  padding: 13px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--card);
  color: var(--ink);
  text-align: left;
  font: inherit;
  cursor: pointer;
  transition: transform .16s ease, box-shadow .16s ease;
}
.review-snapshot.tone-sarcastic { border-left: 4px solid var(--coral); background: linear-gradient(110deg, #fff8f4, var(--card) 48%); }
.review-snapshot.tone-insulting { border-left: 4px solid #c96561; background: linear-gradient(110deg, #fff4f3, var(--card) 48%); }
.review-snapshot.tone-genuine { border-left: 4px solid var(--lagoon); background: linear-gradient(110deg, #f3fbf5, var(--card) 48%); }
.review-snapshot.tone-playful { border-left: 4px solid #b9a8d1; background: linear-gradient(110deg, #faf6ff, var(--card) 48%); }
.review-snapshot.tone-frustrated { border-left: 4px solid var(--mango); background: linear-gradient(110deg, #fffbef, var(--card) 48%); }
.review-snapshot.tone-confused { border-left: 4px solid #88a8c9; background: linear-gradient(110deg, #f3f8fc, var(--card) 48%); }
.review-snapshot.tone-unclear { border-left: 4px solid #b7acc9; }
.review-snapshot-head { display: flex; justify-content: space-between; gap: 8px; align-items: center; }
.review-snapshot-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; color: var(--muted); font-size: .68rem; }
.star-rating { color: #956b18; font-size: .84rem; letter-spacing: .04em; white-space: nowrap; }
.tone-badge { padding: 3px 8px; border-radius: 999px; background: var(--lavender); color: #645777; font-size: .64rem; font-weight: 750; white-space: nowrap; }
.review-snapshot-text { display: -webkit-box; overflow: hidden; color: var(--ink); font-size: .78rem; line-height: 1.42; -webkit-box-orient: vertical; -webkit-line-clamp: 3; }
.review-snapshot-hint { color: var(--green); font-size: .67rem; font-weight: 700; }
.search-note { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin: 0 0 12px; color: var(--muted); font-size: .73rem; }
.search-note button { border: 0; background: transparent; color: var(--green); font: inherit; text-decoration: underline; cursor: pointer; }
.fetch-disclaimer { display: flex; align-items: center; gap: 8px; margin-top: 8px; color: var(--muted); font-size: .74rem; }
.fetch-disclaimer button { border: 0; background: transparent; color: var(--green); font: inherit; text-decoration: underline; cursor: pointer; }
.batch-meta { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin: 10px 0; }
.batch-themes { display: grid; gap: 5px; }
.archive-snapshot { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.archive-snapshot h2 { margin: 0; font-size: .94rem; }
.workflow-shell { margin-top: 14px; overflow: hidden; border: 1px solid #3c433f; border-radius: 18px; background: #191d1b; color: #f0f3ef; box-shadow: 0 16px 36px rgb(38 58 50 / 12%); }
.workflow-toolbar { display: grid; gap: 12px; padding: 14px 16px; border-bottom: 1px solid #3c433f; background: #252a27; }
.workflow-toolbar-top { display: flex; justify-content: space-between; align-items: center; gap: 14px; }
.workflow-toolbar-title { display: grid; gap: 2px; }
.workflow-toolbar-title strong { font-size: .9rem; }
.workflow-toolbar-title span { color: #aab4ae; font-size: .68rem; }
.workflow-controls { display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 8px; }
.workflow-run-state { color: #86d4b2; font-size: .7rem; font-weight: 750; }
.workflow-control { padding: 7px 10px; border: 1px solid #505a54; border-radius: 8px; background: #303632; color: #edf2ee; font: inherit; font-size: .7rem; font-weight: 700; cursor: pointer; }
.workflow-control.primary { border-color: #3c9979; background: #237b63; color: white; }
.workflow-control:hover { border-color: #8bcdb1; }
.workflow-routes { display: flex; flex-wrap: wrap; gap: 7px; }
.workflow-route { padding: 6px 10px; border: 1px solid #444d48; border-radius: 999px; background: #2b302d; color: #c5cdc8; font: inherit; font-size: .68rem; cursor: pointer; }
.workflow-route[aria-pressed="true"] { border-color: #71c5a1; background: #29473b; color: #b7efd1; }
.workflow-viewport { overflow: auto; background: #171a19; }
.workflow-size { position: relative; width: 1160px; height: 860px; flex: none; }
.workflow-stage { position: absolute; top: 0; left: 0; width: 1160px; height: 860px; overflow: hidden; transform-origin: top left; background-color: #191d1b; background-image: radial-gradient(rgb(177 194 184 / 17%) .8px, transparent .8px); background-size: 20px 20px; color: #edf1ed; }
.workflow-svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; pointer-events: none; }
.workflow-lane-title { position: absolute; left: 20px; z-index: 1; display: flex; align-items: baseline; gap: 9px; color: #f1f3f0; font-size: .72rem; font-weight: 750; letter-spacing: .035em; text-transform: uppercase; }
.workflow-lane-title small { color: #9da8a1; font-size: .62rem; font-weight: 500; letter-spacing: 0; text-transform: none; }
.workflow-lane-rule { position: absolute; left: 20px; right: 20px; height: 1px; background: #343a36; }
.workflow-lane-rule.one { top: 300px; }
.workflow-lane-rule.two { top: 570px; }
.workflow-node { position: absolute; display: grid; grid-template-rows: auto auto 1fr auto; align-content: start; gap: 3px; width: 145px; height: 82px; padding: 8px 10px; border: 1px solid #4a524d; border-radius: 9px; background: #2a2f2c; color: #f0f3ef; text-align: left; font: inherit; cursor: pointer; transition: border-color .18s ease, background .18s ease, box-shadow .18s ease, opacity .18s ease; }
.workflow-node::before, .workflow-node::after { position: absolute; top: 50%; width: 8px; height: 8px; border: 1px solid #7d8981; border-radius: 50%; background: #202522; content: ""; transform: translateY(-50%); }
.workflow-node::before { left: -5px; }
.workflow-node::after { right: -5px; }
.workflow-node[data-kind="source"] { border-left: 3px solid #e8bd70; }
.workflow-node[data-kind="transform"] { border-left: 3px solid #86bca5; }
.workflow-node[data-kind="output"] { border-left: 3px solid #8ca4f2; }
.workflow-node[data-kind="gate"] { border-left: 3px solid #e7927d; }
.workflow-node:hover { border-color: #a5c9b4; background: #313934; }
.workflow-node.is-running { z-index: 2; border-color: #f08e77; background: #35332f; box-shadow: 0 0 0 2px rgb(240 142 119 / 26%), 0 0 22px rgb(240 142 119 / 17%); }
.workflow-node.is-complete { border-color: #58a987; }
.workflow-node.is-queued { border-color: #505951; }
.workflow-node.is-standby { opacity: .5; }
.workflow-node-kind { display: flex; justify-content: space-between; color: #aeb8b1; font-size: .54rem; font-weight: 750; letter-spacing: .07em; text-transform: uppercase; }
.workflow-node-title { overflow: hidden; font-size: .69rem; font-weight: 750; line-height: 1.2; text-overflow: ellipsis; white-space: nowrap; }
.workflow-node-summary { overflow: hidden; color: #aeb8b1; font-size: .57rem; line-height: 1.2; text-overflow: ellipsis; white-space: nowrap; }
.workflow-node-state { justify-self: end; color: #88948d; font-size: .5rem; font-weight: 750; letter-spacing: .06em; text-transform: uppercase; }
.workflow-node.is-running .workflow-node-state { color: #f5a48f; }
.workflow-node.is-complete .workflow-node-state { color: #81d1ac; }
.workflow-edge { fill: none; stroke: #59635d; stroke-width: 2; marker-end: url(#workflow-arrow); transition: stroke .2s ease, opacity .2s ease; }
.workflow-edge.is-complete { stroke: #51a883; }
.workflow-edge.is-active { stroke: #ee947e; stroke-dasharray: 7 6; animation: workflow-edge-flow .65s linear infinite; }
.workflow-edge.is-standby { opacity: .42; }
.workflow-edge-label { fill: #a5afa9; font-size: 9px; }
.workflow-log { display: flex; align-items: center; gap: 12px; min-height: 58px; padding: 11px 16px; border-top: 1px solid #343a36; background: #222725; }
.workflow-log-title { flex: 0 0 150px; color: #90d2b2; font-size: .63rem; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; }
.workflow-log-message { margin: 0; color: #c2cbc5; font-size: .7rem; }
.workflow-note { margin: 8px 2px 0; color: var(--muted); font-size: .72rem; }
.workflow-limits { margin-top: 14px; }
@keyframes workflow-edge-flow { to { stroke-dashoffset: -26; } }
@media (max-width: 600px) {
  .review-list { grid-template-columns: 1fr; }
  .fee-visual { grid-template-columns: 110px minmax(0, 1fr); gap: 9px; }
  .fee-donut { width: 108px; padding: 10px; }
  .fee-donut-center strong { font-size: 1.5rem; }
  .trend-header { align-items: flex-start; flex-direction: column; }
  .trend-chart { min-width: 580px; }
  #divergence { overflow-x: auto; }
  .trend-labels { min-width: 580px; }
  .draft-snapshot { align-items: flex-start; flex-direction: column; }
  .draft-snapshot-actions { width: 100%; }
  .workflow-toolbar-top { align-items: flex-start; flex-direction: column; }
  .workflow-controls { justify-content: flex-start; }
  .workflow-log { align-items: flex-start; flex-direction: column; gap: 4px; }
  .workflow-log-title { flex-basis: auto; }
  .detail-dialog { border-radius: 17px; }
  .detail-body { padding: 15px; }
}
@media (max-width: 760px) {
  .hero-flourish { display: none; }
  .pulse-hero h1, .pulse-hero > p { max-width: 100%; }
}
.email-preview {
  overflow: hidden;
  border: 1px solid #e7dcc4;
  border-radius: 19px;
  background: #fffdf8;
  box-shadow: 0 12px 30px rgb(75 90 63 / 9%);
}
.email-preview-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 14px 17px;
  border-bottom: 1px dashed #d9c9a9;
  background: linear-gradient(110deg, #f3f8eb, #fff1e8);
}
.email-preview-banner strong { font-family: Georgia, serif; font-size: 1rem; }
.email-preview-stamp { padding: 4px 8px; border: 1px solid #7b9b7a; border-radius: 999px; color: #527254; font-size: .55rem; font-weight: 850; letter-spacing: .08em; white-space: nowrap; }
.email-preview-fields { padding: 10px 17px 4px; }
.email-preview-field { display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 10px; padding: 8px 0; border-bottom: 1px solid #eee8dc; font-size: .78rem; }
.email-preview-field:last-child { border-bottom: 0; }
.email-preview-field span:first-child { color: var(--muted); font-weight: 750; }
.email-preview-field span:last-child { overflow-wrap: anywhere; }
.email-preview-subject { color: var(--ink); font-weight: 750; }
.email-preview-body { max-height: 46vh; padding: 18px; overflow: auto; background: white; color: var(--ink); font-size: .88rem; line-height: 1.7; overflow-wrap: anywhere; white-space: pre-wrap; }
.email-preview-footnote { margin: 0 !important; padding: 10px 17px 14px; background: #fffdf8; color: var(--muted) !important; font-size: .68rem !important; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { scroll-behavior: auto !important; }
  .workflow-edge.is-active { animation: none; }
}
</style>
"""

NAV = """
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><header class="nav">
  <a class="brand" href="/" aria-label="GrowwCG home">
    <svg viewBox="0 0 280 48" role="img" aria-labelledby="brand-title brand-desc">
      <title id="brand-title">GrowwCG</title>
      <desc id="brand-desc">GrowwCG wordmark joined to an ECG pulse line.</desc>
      <path class="brand-trace" d="M3 25h10l5-8 5 16 7-26 8 29 6-14 5 3h7" />
      <text class="brand-word" x="61" y="31">GrowwCG</text>
      <path class="brand-trace brand-trace-tail" d="M171 25h13l5-7 5 14 7-24 8 27 6-13 5 3h57" />
    </svg>
  </a>
  <nav class="navlinks" aria-label="Main navigation">
    <a href="/" data-nav="pulse">Pulse</a>
    <a href="/reviews" data-nav="reviews">Reviews</a>
    <a href="/live-fetch" data-nav="live-fetch">Fetch reviews</a>
    <a href="/about" data-nav="about">How it works</a>
  </nav>
</header></div>
"""

FOOTER = """
<footer class="footer"><div class="footer-inner">
  <span>Independent prototype · Not affiliated with Groww.</span>
  <span>Best-effort review signals · No AI processing.</span>
</div></footer>
"""

DETAIL_DIALOG = """
<dialog id="detail-dialog" class="detail-dialog" aria-labelledby="detail-title">
  <div class="detail-head">
    <h2 id="detail-title"></h2>
    <button class="detail-close" id="detail-close" type="button" aria-label="Close details">×</button>
  </div>
  <div class="detail-body" id="detail-body"></div>
</dialog>
"""

COMMON_SCRIPT = r"""
const growwDetailDialog = document.getElementById("detail-dialog");
function openGrowwDetail(title, content) {
  document.getElementById("detail-title").textContent = title;
  document.getElementById("detail-body").replaceChildren(content);
  growwDetailDialog.showModal();
}
function growwDetailParagraph(text, className = "") {
  const paragraph = document.createElement("p");
  if (className) paragraph.className = className;
  paragraph.textContent = text;
  return paragraph;
}
function growwDetailQuote(text, citation) {
  const quote = document.createElement("blockquote");
  quote.textContent = `“${text}”`;
  const cite = document.createElement("cite");
  cite.textContent = citation;
  quote.append(cite);
  return quote;
}
function openEmailPreview({sender, recipient, subject, body}) {
  const email = document.createElement("article");
  email.className = "email-preview";
  const banner = document.createElement("div");
  banner.className = "email-preview-banner";
  const heading = document.createElement("strong");
  heading.textContent = "A little note from the review desk";
  const stamp = document.createElement("span");
  stamp.className = "email-preview-stamp";
  stamp.textContent = "DRAFT · NOT SENT";
  banner.append(heading, stamp);
  const fields = document.createElement("div");
  fields.className = "email-preview-fields";
  for (const [label, value, className = ""] of [
    ["From", sender],
    ["To", recipient],
    ["Subject", subject, "email-preview-subject"]
  ]) {
    const row = document.createElement("div");
    row.className = "email-preview-field";
    const fieldLabel = document.createElement("span");
    fieldLabel.textContent = label;
    const fieldValue = document.createElement("span");
    fieldValue.className = className;
    fieldValue.textContent = value;
    row.append(fieldLabel, fieldValue);
    fields.append(row);
  }
  const message = document.createElement("div");
  message.className = "email-preview-body";
  message.textContent = body;
  const note = growwDetailParagraph("Preview only. Nothing is emailed, published, or saved to a mailbox.", "email-preview-footnote");
  email.append(banner, fields, message, note);
  openGrowwDetail("Email draft preview", email);
}
document.getElementById("detail-close").addEventListener("click", () => growwDetailDialog.close());
growwDetailDialog.addEventListener("keydown", event => {
  if (event.key === "Escape") {
    event.preventDefault();
    growwDetailDialog.close();
  }
});
growwDetailDialog.addEventListener("click", event => {
  if (event.target === growwDetailDialog) growwDetailDialog.close();
});
"""


def _page(title: str, current: str, content: str, script: str = "") -> str:
    nav = NAV.replace(f'data-nav="{current}"', f'data-nav="{current}" aria-current="page"')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Independent review signals and weekly pulse prototype.">
<title>{title} · GrowwCG</title>{PAGE_STYLE}</head><body>{nav}
<main id="main" class="wrap">{content}</main>{FOOTER}{DETAIL_DIALOG}<script>{COMMON_SCRIPT}</script><script>{script}</script></body></html>"""


PULSE_PAGE = _page(
    "Weekly Pulse",
    "pulse",
    """
<section class="hero dashboard-hero pulse-hero">
  <div class="eyebrow">GROWWCG · WEEKLY PRODUCT PULSE</div>
  <h1>This week at a glance.</h1>
  <p>Customer signals across Android and iOS · original snapshot stays separate from live pulls.</p>
  <div class="hero-flourish" aria-hidden="true">
    <span class="hero-flourish-tag">GROWWCG · FIELD NOTE</span>
    <strong>Signals, not noise.</strong>
    <small>A tiny dispatch from the app stores</small>
    <span class="hero-flourish-line"><svg viewBox="0 0 160 24"><path d="M2 13h28l8-8 9 15 10-19 10 18 8-7h25l8-7 8 14 8-8h32" /></svg></span>
  </div>
  <div id="coverage" class="chip" aria-live="polite">Loading review sample…</div>
  <div class="actions"><a class="button primary" href="/live-fetch">Fetch this week</a></div>
</section>
<section class="grid metrics" aria-label="Original supplied snapshot summary">
  <button class="metric metric-snapshot" id="metric-total-card" type="button" aria-label="Open review sample details"><span>Reviews in snapshot</span><strong id="metric-total">—</strong><span class="metric-hint">Open snapshot ↗</span><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></button>
  <button class="metric metric-snapshot" id="metric-analyzed-card" type="button" aria-label="Open theme analysis details"><span>Used in theme analysis</span><strong id="metric-analyzed">—</strong><span class="metric-hint">Open snapshot ↗</span><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></button>
  <button class="metric metric-snapshot" id="metric-low-card" type="button" aria-label="Open low-rating details"><span>1–2★ reviews</span><strong id="metric-low">—</strong><span class="metric-hint">Open snapshot ↗</span><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></button>
  <button class="metric metric-snapshot" id="metric-platforms-card" type="button" aria-label="Open platform coverage details"><span>Platforms</span><strong id="metric-platforms">—</strong><span class="metric-hint">Open snapshot ↗</span><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></button>
</section>
<section class="card dashboard-panel" aria-labelledby="platform-heading">
  <div class="panel-heading">
    <div><h2 id="platform-heading">Platform pulse</h2><p>Snapshot by store · tap a device for review evidence</p></div>
    <button class="icon-button" id="coverage-details" type="button">Coverage</button>
  </div>
  <p id="comparison-note" class="minor sample-note" aria-live="polite">Checking platform date coverage…</p>
  <div id="platform-segments" class="grid platform-grid" aria-live="polite"><p class="sub">Loading platform comparison…</p></div>
</section>
<div class="dashboard-grid" style="margin-top:14px">
  <section class="card dashboard-panel">
    <div class="panel-heading"><h2>Signals to review</h2><span class="chip">1–2★ themes</span></div>
    <div id="issues" class="signal-list" aria-live="polite"><p class="sub">Loading themes…</p></div>
  </section>
  <section class="card dashboard-panel">
    <div class="panel-heading"><h2>Fee mentions</h2><button class="icon-button" id="fee-details" type="button">Details</button></div>
    <div class="fee-visual">
      <button class="fee-donut" id="fee-donut" type="button" aria-label="Open fee mention details">
        <span class="fee-donut-center"><strong id="fee-total">—</strong><span>mentions</span></span>
      </button>
      <ul class="fee-list" id="fees" aria-label="Fee mention categories"><li>Loading…</li></ul>
    </div>
    <p class="fee-brief">Keyword matches only · not proof of confusion or cause</p>
  </section>
</div>
<section class="card trend-card" aria-labelledby="divergence-heading">
  <div class="trend-header">
    <div><h2 id="divergence-heading">Trend at a glance</h2><p class="minor">Share of analyzed reviews · descriptive</p></div>
    <div class="trend-legend" aria-label="Chart legend"><span><i></i>Android</span><span><i class="ios-key"></i>iOS</span></div>
  </div>
  <div id="divergence" aria-live="polite">Loading platform signals…</div>
</section>
<section class="card draft-snapshot">
  <div><h2>Weekly pulse draft</h2><p>Generated from the current snapshot · editable and session-only</p></div>
  <div class="draft-snapshot-actions">
    <button class="button primary" id="preview-draft" type="button" disabled>Preview as email</button>
    <button class="button" id="open-draft" type="button" disabled>Edit draft</button>
  </div>
</section>
<textarea class="draft" id="draft" hidden disabled aria-label="Editable weekly pulse draft"></textarea>
<p class="status" id="approval-status" role="status" aria-live="polite"></p>
""",
    r"""
const number = value => new Intl.NumberFormat().format(value || 0);
const escapeText = value => String(value ?? "");
function setText(id, value) { document.getElementById(id).textContent = escapeText(value); }
function makeIssue(item, max) {
  const row = document.createElement("button");
  row.type = "button";
  row.className = "signal-snapshot";
  row.setAttribute("aria-label", `Open ${item.theme} review signal details`);
  const name = document.createElement("span");
  name.className = "signal-name";
  name.textContent = item.theme;
  const count = document.createElement("span");
  count.className = "signal-count";
  count.textContent = `${number(item.negative_count)} / ${number(item.review_count)}`;
  const note = document.createElement("span");
  note.className = "signal-meta";
  note.textContent = `${item.negative_share_pct}% rated 1–2★ · ` +
    Object.entries(item.platform_counts)
      .map(([platform, value]) => `${platform === "Google Play" ? "Android" : "iOS"} ${number(value)}`)
      .join(" · ");
  const bar = document.createElement("div");
  bar.className = "signal-meter";
  const fill = document.createElement("i");
  fill.style.width = `${Math.max(3, Math.round(item.negative_count / max * 100))}%`;
  bar.append(fill);
  row.append(name, count, note, bar);
  row.addEventListener("click", () => showIssueDetail(item));
  return row;
}
function showIssueDetail(item) {
  const content = document.createElement("div");
  content.append(growwDetailParagraph(
    `${number(item.negative_count)} low-rated mentions among ${number(item.review_count)} reviews tagged ${item.theme}.`,
    "detail-lead"
  ));
  content.append(growwDetailParagraph(
    `1–2★ share: ${item.negative_share_pct}% · Android: ${number(item.platform_counts["Google Play"] || 0)} · iOS: ${number(item.platform_counts["Apple App Store"] || 0)}.`
  ));
  item.supporting_reviews.forEach(example => {
    content.append(growwDetailQuote(
      example.quote,
      `${example.platform} · ${example.rating === null ? "Rating unavailable" : `${example.rating}★`} · ${example.date || "Date unavailable"}`
    ));
  });
  content.append(growwDetailParagraph("Keyword-classified theme; a low rating is a triage signal, not proof of cause."));
  openGrowwDetail(item.theme, content);
}
function showPlatformDetail(segment) {
  const content = document.createElement("div");
  content.append(growwDetailParagraph(
    `${number(segment.dataset_reviews)} reviews · ${segment.date_range.from || "Date unavailable"} — ${segment.date_range.to || "Date unavailable"}.`,
    "detail-lead"
  ));
  content.append(growwDetailParagraph(
    `Average ${segment.average_rating === null ? "unavailable" : `${segment.average_rating}★`} · ${number(segment.analyzed_reviews)} analyzed · ${segment.low_star_share_pct}% of rated reviews are 1–2★.`
  ));
  segment.top_issues.forEach(issue => {
    const heading = document.createElement("h3");
    heading.textContent = `${issue.theme} · ${number(issue.negative_count)} low-rated`;
    content.append(heading);
    issue.supporting_reviews.forEach(example => {
      content.append(growwDetailQuote(
        example.quote,
        `${example.rating === null ? "Rating unavailable" : `${example.rating}★`} · ${example.date || "Date unavailable"}`
      ));
    });
  });
  content.append(growwDetailParagraph("Excerpts are redacted examples from this sample. Review before sharing."));
  openGrowwDetail(segment.label, content);
}
function makePlatformCard(segment) {
  const card = document.createElement("article");
  const isAndroid = segment.label.includes("Android");
  card.className = `platform-card ${isAndroid ? "android-device" : "iphone-device"}`;
  card.setAttribute("role", "button");
  card.setAttribute("tabindex", "0");
  card.setAttribute("aria-label", `Open ${segment.label} snapshot and review evidence`);
  card.addEventListener("click", () => showPlatformDetail(segment));
  card.addEventListener("keydown", event => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      showPlatformDetail(segment);
    }
  });
  const shell = document.createElement("div");
  shell.className = "phone-shell";
  const hardware = document.createElement("div");
  hardware.className = "phone-hardware";
  hardware.setAttribute("aria-hidden", "true");
  const screen = document.createElement("div");
  screen.className = "phone-screen";
  const titleRow = document.createElement("div");
  titleRow.className = "platform-title";
  const heading = document.createElement("h3");
  heading.textContent = segment.label;
  const sample = document.createElement("span");
  sample.className = "chip";
  sample.textContent = `n=${number(segment.dataset_reviews)}`;
  titleRow.append(heading, sample);
  const range = document.createElement("p");
  range.className = "phone-range";
  range.textContent = `${segment.date_range.from || "Date unavailable"} — ${segment.date_range.to || "Date unavailable"}`;
  const ratingRow = document.createElement("div");
  ratingRow.className = "phone-rating-row";
  const average = segment.average_rating === null ? "Unavailable" : `${segment.average_rating}★`;
  for (const [label, value] of [
    ["Average rating", average],
    ["Analyzed reviews", number(segment.analyzed_reviews)]
  ]) {
    const box = document.createElement("div");
    box.className = "phone-rating-box";
    const title = document.createElement("span");
    const numberValue = document.createElement("strong");
    title.textContent = label;
    numberValue.textContent = value;
    box.append(title, numberValue);
    ratingRow.append(box);
  }
  const lowShare = document.createElement("div");
  lowShare.className = "phone-low-share";
  const lowShareHead = document.createElement("div");
  lowShareHead.className = "phone-low-share-head";
  const lowShareLabel = document.createElement("span");
  lowShareLabel.textContent = "1–2★ of rated reviews";
  const lowShareValue = document.createElement("strong");
  lowShareValue.textContent = `${segment.low_star_share_pct}%`;
  lowShareHead.append(lowShareLabel, lowShareValue);
  const meter = document.createElement("div");
  meter.className = "phone-meter";
  meter.setAttribute("role", "img");
  meter.setAttribute("aria-label", `${segment.low_star_share_pct}% of rated reviews are 1 or 2 stars`);
  const meterFill = document.createElement("i");
  meterFill.style.width = `${Math.max(0, Math.min(segment.low_star_share_pct, 100))}%`;
  meter.append(meterFill);
  lowShare.append(lowShareHead, meter);
  const themesTitle = document.createElement("div");
  themesTitle.className = "phone-section-title";
  themesTitle.textContent = "Top low-rated themes";
  const issues = document.createElement("div");
  issues.className = "phone-issues";
  if (segment.top_issues.length) {
    segment.top_issues.forEach(item => {
      const row = document.createElement("div");
      row.className = "platform-issue";
      const title = document.createElement("strong");
      const detail = document.createElement("span");
      title.textContent = item.theme;
      detail.textContent = `${number(item.negative_count)} · ${item.negative_share_of_analyzed_pct}%`;
      row.append(title, detail);
      issues.append(row);
    });
  } else {
    issues.textContent = "No low-rated themes in the analyzed set.";
  }
  const more = document.createElement("div");
  more.className = "phone-more";
  more.textContent = "Open review evidence ↗";
  screen.append(titleRow, range, ratingRow, lowShare, themesTitle, issues, more);
  shell.append(hardware, screen);
  card.append(shell);
  return card;
}
function renderDivergence(data) {
  const root = document.getElementById("divergence");
  root.replaceChildren();
  const result = data.cross_platform_divergence;
  if (!result.available) {
    root.append(growwDetailParagraph(result.reason));
    return;
  }
  const themes = result.common_themes.slice(0, 5);
  if (!themes.length) {
    root.append(growwDetailParagraph("No shared themes in this comparison window."));
    return;
  }
  const svgNs = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNs, "svg");
  svg.classList.add("trend-chart");
  svg.setAttribute("viewBox", "0 0 760 170");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Android and iOS theme shares across the shared review window");
  const maxShare = Math.max(25, ...themes.map(item => Math.max(item.left_share_pct, item.right_share_pct)));
  [25, 85, 145].forEach(y => {
    const line = document.createElementNS(svgNs, "line");
    line.classList.add("trend-gridline");
    line.setAttribute("x1", "25");
    line.setAttribute("x2", "735");
    line.setAttribute("y1", String(y));
    line.setAttribute("y2", String(y));
    svg.append(line);
  });
  const pointsFor = key => themes.map((item, index) => {
    const x = themes.length === 1 ? 380 : 40 + index * (680 / (themes.length - 1));
    const y = 145 - (item[key] / maxShare) * 112;
    return `${x},${y}`;
  });
  for (const [key, pathClass, dotClass] of [
    ["left_share_pct", "trend-android", "trend-dot-android"],
    ["right_share_pct", "trend-ios", "trend-dot-ios"]
  ]) {
    const points = pointsFor(key);
    const path = document.createElementNS(svgNs, "polyline");
    path.classList.add(pathClass);
    path.setAttribute("points", points.join(" "));
    svg.append(path);
    points.forEach(point => {
      const [cx, cy] = point.split(",");
      const dot = document.createElementNS(svgNs, "circle");
      dot.classList.add(dotClass);
      dot.setAttribute("cx", cx);
      dot.setAttribute("cy", cy);
      dot.setAttribute("r", "4.5");
      svg.append(dot);
    });
  }
  const labels = document.createElement("div");
  labels.className = "trend-labels";
  labels.style.setProperty("--trend-count", String(themes.length));
  themes.forEach(item => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "trend-theme";
    const title = document.createElement("strong");
    title.textContent = item.theme;
    const shares = document.createElement("span");
    shares.textContent = `Android ${item.left_share_pct}% · iOS ${item.right_share_pct}%`;
    button.append(title, shares);
    button.setAttribute("aria-label", `${item.theme}: Android ${item.left_share_pct} percent; iOS ${item.right_share_pct} percent. Open details.`);
    button.addEventListener("click", () => showTrendDetail(item, data));
    labels.append(button);
  });
  root.append(svg, labels);
}
function showTrendDetail(item, data) {
  const content = document.createElement("div");
  content.append(growwDetailParagraph(
    `${item.theme} appears in ${item.left_share_pct}% of analyzed Android reviews and ${item.right_share_pct}% of analyzed iOS reviews.`,
    "detail-lead"
  ));
  for (const [platform, share] of [
    ["Google Play", item.left_share_pct],
    ["Apple App Store", item.right_share_pct]
  ]) {
    const segment = data.platform_segments[platform];
    const theme = segment.themes.find(entry => entry.theme === item.theme);
    content.append(growwDetailParagraph(
      `${platform}: ${number(theme ? theme.review_count : 0)} reviews · ${share}% share · ${number(theme ? theme.negative_count : 0)} rated 1–2★.`
    ));
  }
  content.append(growwDetailParagraph("Shares use each platform’s analyzed reviews in the common date window. This is descriptive, not a significance test."));
  openGrowwDetail(item.theme, content);
}
function pulseDraft(data) {
  const range = data.comparison_window.from && data.comparison_window.to
    ? `${data.comparison_window.from} to ${data.comparison_window.to}` : "no shared date period";
  const topics = data.top_issues.length
    ? data.top_issues.map(item => `${item.theme} (${number(item.negative_count)} low-rated mentions)`).join("; ")
    : "no recurring low-rated themes were found";
  const platformSamples = Object.entries(data.platform_counts)
    .map(([platform, count]) => `${platform} n=${number(count)}`).join("; ");
  return `GrowwCG review pulse — ${range}\n\nThe current sample contains ${number(data.source_dataset_reviews)} records; ${number(data.dataset_reviews)} fall within the shared comparison window (${platformSamples}). ${number(data.analyzed_reviews)} met the prototype's minimum length and non-generic criteria for theme analysis. Among 1–2★ reviews, the leading keyword-classified themes were: ${topics}.\n\nExamples shown are redacted excerpts from this sample. Fee-related keyword matches are shown separately and do not establish that a fee was misunderstood or incorrectly charged. This first-pass analysis is not representative customer research; verify examples and any fee details with a human reviewer before sharing.`;
}
function showCoverageDetail(data) {
  const content = document.createElement("div");
  content.append(growwDetailParagraph(
    `Shared comparison window: ${data.comparison_window.from || "unavailable"} — ${data.comparison_window.to || "unavailable"}.`,
    "detail-lead"
  ));
  Object.entries(data.source_date_ranges).forEach(([platform, dates]) => {
    content.append(growwDetailParagraph(
      `${platform}: source ${number(data.source_platform_counts[platform])} · ${dates.from || "date missing"} — ${dates.to || "date missing"} · aligned ${number(data.platform_counts[platform] || 0)}.`
    ));
  });
  content.append(growwDetailParagraph(
    `${number(data.comparison_window.excluded_reviews)} records are outside the shared window or have no valid date. Each platform’s rate uses its own aligned sample denominator.`
  ));
  openGrowwDetail("Snapshot coverage", content);
}
function showFeeDetail(data) {
  const total = data.fee_mentions.reduce((sum, item) => sum + item.count, 0);
  const content = document.createElement("div");
  content.append(growwDetailParagraph(
    `${number(total)} fee-related keyword matches across the analyzed review sample.`,
    "detail-lead"
  ));
  content.append(growwDetailParagraph("These are keyword mentions, not proof of confusion, an incorrect charge, or cause."));
  data.fee_mentions.forEach(item => {
    const share = total ? Math.round(item.count / total * 100) : 0;
    content.append(growwDetailParagraph(`${item.label}: ${number(item.count)} (${share}%).`));
  });
  openGrowwDetail("Fee mentions", content);
}
function renderFees(data) {
  const fees = document.getElementById("fees");
  const donut = document.getElementById("fee-donut");
  fees.replaceChildren();
  const total = data.fee_mentions.reduce((sum, item) => sum + item.count, 0);
  setText("fee-total", number(total));
  const colors = ["#75b9b0", "#237b63", "#e4b85e", "#e88770", "#b9a8d1"];
  let percentage = 0;
  const stops = data.fee_mentions.map((item, index) => {
    const start = percentage;
    percentage += total ? item.count / total * 100 : 0;
    return `${colors[index % colors.length]} ${start}% ${percentage}%`;
  });
  donut.style.background = total ? `conic-gradient(${stops.join(", ")})` : "conic-gradient(#e7dfce 0 100%)";
  donut.addEventListener("click", () => showFeeDetail(data));
  document.getElementById("fee-details").addEventListener("click", () => showFeeDetail(data));
  if (!data.fee_mentions.length) {
    const empty = document.createElement("li");
    empty.textContent = "No matching terms";
    fees.append(empty);
    return;
  }
  data.fee_mentions.forEach((item, index) => {
    const li = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "fee-item";
    const dot = document.createElement("i");
    dot.className = "fee-dot";
    dot.style.backgroundColor = colors[index % colors.length];
    const label = document.createElement("span");
    label.className = "fee-item-label";
    label.textContent = item.label;
    const count = document.createElement("strong");
    count.textContent = `${number(item.count)} · ${total ? Math.round(item.count / total * 100) : 0}%`;
    button.append(dot, label, count);
    button.addEventListener("click", () => showFeeDetail(data));
    li.append(button);
    fees.append(li);
  });
}
function openDraftDetails() {
  const content = document.createElement("div");
  content.append(growwDetailParagraph("Edit this generated snapshot draft. Approval is session-only; nothing is published or sent."));
  const editor = document.createElement("textarea");
  editor.value = document.getElementById("draft").value;
  const actions = document.createElement("div");
  actions.className = "actions";
  const approve = document.createElement("button");
  approve.type = "button";
  approve.className = "button primary";
  approve.textContent = "Approve for publishing";
  const requestChanges = document.createElement("button");
  requestChanges.type = "button";
  requestChanges.className = "button";
  requestChanges.textContent = "Request changes";
  approve.addEventListener("click", () => {
    document.getElementById("draft").value = editor.value;
    setText("approval-status", "Approved in this browser session only.");
    growwDetailDialog.close();
  });
  requestChanges.addEventListener("click", () => {
    document.getElementById("draft").value = editor.value;
    setText("approval-status", "Changes requested in this browser session only.");
    growwDetailDialog.close();
  });
  actions.append(approve, requestChanges);
  content.append(editor, actions);
  openGrowwDetail("Weekly pulse draft", content);
}
async function loadPulse() {
  const response = await fetch("/api/pulse", {headers: {Accept: "application/json"}});
  if (!response.ok) throw new Error("Could not load the review sample.");
  const data = await response.json();
  const range = data.comparison_window.from && data.comparison_window.to
    ? `${data.comparison_window.from} — ${data.comparison_window.to}` : "No shared date window";
  const androidCount = data.platform_counts["Google Play"] || 0;
  const iosCount = data.platform_counts["Apple App Store"] || 0;
  setText("coverage", `${range} · Android ${number(androidCount)} / iOS ${number(iosCount)}`);
  setText("metric-total", number(data.source_dataset_reviews));
  setText("metric-analyzed", number(data.analyzed_reviews));
  const low = (data.rating_counts["1"] || 0) + (data.rating_counts["2"] || 0);
  setText("metric-low", number(low));
  setText("metric-platforms", number(Object.keys(data.platform_counts).length));
  setText("comparison-note", `${range} · aligned samples use the same date window`);
  document.getElementById("coverage-details").addEventListener("click", () => showCoverageDetail(data));
  document.getElementById("metric-total-card").addEventListener("click", () => {
    const content = document.createElement("div");
    content.append(growwDetailParagraph(`${number(data.source_dataset_reviews)} records in the original supplied snapshot. Live pulls are stored and analyzed separately.`, "detail-lead"));
    content.append(growwDetailParagraph(`The platform comparison uses ${number(data.dataset_reviews)} dated records within the shared window.`));
    openGrowwDetail("Snapshot size", content);
  });
  document.getElementById("metric-analyzed-card").addEventListener("click", () => {
    const content = document.createElement("div");
    content.append(growwDetailParagraph(`${number(data.analyzed_reviews)} records passed the minimum-text and generic-praise filters.`, "detail-lead"));
    content.append(growwDetailParagraph("Themes use deterministic keyword rules. Open a signal or device snapshot to see examples."));
    openGrowwDetail("Theme analysis", content);
  });
  document.getElementById("metric-low-card").addEventListener("click", () => {
    const content = document.createElement("div");
    content.append(growwDetailParagraph(`${number(low)} reviews in the shared comparison window received 1–2 stars.`, "detail-lead"));
    content.append(growwDetailParagraph("Low ratings are a triage signal, not proof of cause. Shares use rated reviews as the denominator."));
    openGrowwDetail("Low ratings", content);
  });
  document.getElementById("metric-platforms-card").addEventListener("click", () => showCoverageDetail(data));

  const platformSegments = document.getElementById("platform-segments");
  platformSegments.replaceChildren();
  Object.values(data.platform_segments).forEach(segment => {
    platformSegments.append(makePlatformCard(segment));
  });
  if (!Object.keys(data.platform_segments).length) {
    platformSegments.textContent = "No reviews can be compared until both platform samples have valid, overlapping dates.";
  }
  renderDivergence(data);

  const issues = document.getElementById("issues");
  issues.replaceChildren();
  if (data.top_issues.length) {
    const max = Math.max(...data.top_issues.map(item => item.negative_count), 1);
    data.top_issues.slice(0, 3).forEach(item => issues.append(makeIssue(item, max)));
  } else {
    issues.append(growwDetailParagraph("No low-rated themes in this snapshot."));
  }
  renderFees(data);
  const draft = document.getElementById("draft");
  draft.value = pulseDraft(data);
  draft.disabled = false;
  document.getElementById("open-draft").disabled = false;
  const previewDraft = document.getElementById("preview-draft");
  previewDraft.dataset.subject = `Weekly review pulse · ${range}`;
  previewDraft.disabled = false;
}
document.getElementById("open-draft").addEventListener("click", openDraftDetails);
document.getElementById("preview-draft").addEventListener("click", () => {
  openEmailPreview({
    sender: "pulse@growwcg.example",
    recipient: "product-team@example.com",
    subject: document.getElementById("preview-draft").dataset.subject,
    body: document.getElementById("draft").value
  });
});
loadPulse().catch(error => {
  setText("coverage", error.message);
  document.getElementById("issues").textContent = "Review data is unavailable.";
  document.getElementById("fees").textContent = "Review data is unavailable.";
});
""",
)


REVIEWS_PAGE = _page(
    "Reviews",
    "reviews",
    """
<section class="hero dashboard-hero">
  <div class="eyebrow">GROWWCG · REVIEW EXPLORER</div>
  <h1>Review snapshots.</h1>
  <p>Find the signal in a few taps. Open a card for the full redacted comment.</p>
</section>
<div class="search-note"><span>Search stays in this request · don’t enter personal or account details.</span><button id="review-limits" type="button">Privacy & limits</button></div>
<form class="card review-filter-card" id="filters">
  <div class="review-filter-heading">
    <div><h2>Explore the reviews</h2><p>Mix filters to narrow the snapshot.</p></div>
  </div>
  <fieldset class="filter-group">
    <legend>Platform</legend>
    <div class="filter-choices" role="group" aria-label="Filter by platform">
      <button class="filter-choice" type="button" data-filter-group="source" data-value="" aria-pressed="true">All stores</button>
      <button class="filter-choice" type="button" data-filter-group="source" data-value="Google Play" aria-pressed="false">Android · Google Play</button>
      <button class="filter-choice" type="button" data-filter-group="source" data-value="Apple App Store" aria-pressed="false">iOS · App Store</button>
    </div>
    <input id="source" type="hidden" value="">
  </fieldset>
  <fieldset class="filter-group">
    <legend>Mood lens · wording cues</legend>
    <div class="filter-choices" role="group" aria-label="Filter by review tone">
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="" aria-pressed="true">All tones</button>
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="sarcastic" aria-pressed="false">Sarcastic</button>
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="insulting" aria-pressed="false">Insulting</button>
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="genuine" aria-pressed="false">Genuine</button>
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="playful" aria-pressed="false">Playful</button>
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="frustrated" aria-pressed="false">Frustrated</button>
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="confused" aria-pressed="false">Confused</button>
      <button class="filter-choice" type="button" data-filter-group="tone" data-value="unclear" aria-pressed="false">Unclear</button>
    </div>
    <input id="tone" type="hidden" value="">
    <p class="review-filter-help">Rule-based wording cues are rough and may misread tone. Use the separate star picker for ratings.</p>
  </fieldset>
  <fieldset class="filter-group">
    <legend>Star rating</legend>
    <div class="filter-choices" role="group" aria-label="Filter by exact star rating">
      <button class="filter-choice" type="button" data-filter-group="rating" data-value="" aria-pressed="true">Any</button>
      <button class="filter-choice" type="button" data-filter-group="rating" data-value="1" aria-label="1 star" aria-pressed="false">1★</button>
      <button class="filter-choice" type="button" data-filter-group="rating" data-value="2" aria-label="2 stars" aria-pressed="false">2★</button>
      <button class="filter-choice" type="button" data-filter-group="rating" data-value="3" aria-label="3 stars" aria-pressed="false">3★</button>
      <button class="filter-choice" type="button" data-filter-group="rating" data-value="4" aria-label="4 stars" aria-pressed="false">4★</button>
      <button class="filter-choice" type="button" data-filter-group="rating" data-value="5" aria-label="5 stars" aria-pressed="false">5★</button>
    </div>
    <input id="rating" type="hidden" value="">
  </fieldset>
  <div class="review-filter-bottom">
    <div class="review-filter-field">
      <label for="theme">Theme</label>
      <select id="theme">
        <option value="">All themes</option>
        <option>Fees and charges</option><option>Account and support</option>
        <option>Trading and orders</option><option>App reliability</option>
        <option>Mutual funds</option><option>Device and notifications</option>
        <option>Feature requests</option><option>Investing education</option>
        <option>Ease of use</option><option>Other / unclear</option>
      </select>
    </div>
    <div class="review-filter-field">
      <label for="query">Find a phrase</label>
      <input id="query" type="search" maxlength="80" autocomplete="off" placeholder="Search comments">
    </div>
    <div class="review-filter-field">
      <label for="sort">Order</label>
      <select id="sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select>
    </div>
    <div class="review-filter-actions">
      <button class="button primary" type="submit" data-apply-filters>Apply</button>
      <button class="button" id="clear-filters" type="button">Clear</button>
    </div>
  </div>
</form>
<div class="review-results-head">
  <div><h2>Review snapshots</h2><p id="result-count" aria-live="polite">Loading reviews…</p></div>
  <span id="active-filters" class="review-active-filters">All reviews</span>
  <span id="page-label" class="chip">Page 1</span>
</div>
<div id="review-list" class="review-list" aria-live="polite"></div>
<div class="pagination"><button class="button" id="previous" type="button" disabled>Previous</button><button class="button" id="next" type="button" disabled>Next</button></div>
""",
    r"""
let currentPage = 1;
let totalPages = 1;
const pageSize = 20;
const filters = document.getElementById("filters");
const toneLabels = {
  sarcastic: {label: "Sarcastic", className: "sarcastic"},
  insulting: {label: "Insulting", className: "insulting"},
  genuine: {label: "Genuine", className: "genuine"},
  playful: {label: "Playful", className: "playful"},
  frustrated: {label: "Frustrated", className: "frustrated"},
  confused: {label: "Confused", className: "confused"},
  unclear: {label: "Unclear", className: "unclear"}
};
function safeStoreUrl(value) {
  try {
    const url = new URL(value);
    if (url.protocol === "https:" && ["play.google.com", "apps.apple.com"].includes(url.hostname)) return url.href;
  } catch (_) {}
  return "";
}
function updateFilterButtons() {
  filters.querySelectorAll("[data-filter-group]").forEach(button => {
    const active = document.getElementById(button.dataset.filterGroup).value === button.dataset.value;
    button.setAttribute("aria-pressed", String(active));
  });
}
function updateActiveFilters() {
  const active = [];
  const source = document.getElementById("source").value;
  const tone = document.getElementById("tone").value;
  const rating = document.getElementById("rating").value;
  const theme = document.getElementById("theme").value;
  const query = document.getElementById("query").value.trim();
  if (source) active.push(source === "Google Play" ? "Android · Google Play" : "iOS · App Store");
  if (tone) active.push(`Tone: ${toneLabels[tone].label}`);
  if (rating) active.push(`${rating}★`);
  if (theme) active.push(theme);
  if (query) active.push(`“${query}”`);
  if (document.getElementById("sort").value === "oldest") active.push("Oldest first");
  document.getElementById("active-filters").textContent = active.length ? active.join(" · ") : "All reviews";
}
function makeReview(item) {
  const card = document.createElement("button");
  card.type = "button";
  const tone = toneLabels[item.tone] || toneLabels.unclear;
  card.className = `review-snapshot tone-${tone.className}`;
  const meta = document.createElement("div");
  meta.className = "review-snapshot-head";
  const rating = document.createElement("strong");
  rating.className = "star-rating";
  rating.textContent = item.rating ? `${"★".repeat(item.rating)}${"☆".repeat(5 - item.rating)}` : "No rating";
  rating.setAttribute("aria-label", item.rating ? `${item.rating} out of 5 stars` : "Rating unavailable");
  const platform = document.createElement("span");
  platform.className = "chip";
  platform.textContent = item.platform === "Google Play" ? "Android · Google Play" : item.platform === "Apple App Store" ? "iOS · App Store" : item.platform;
  meta.append(rating, platform);
  const tags = document.createElement("div");
  tags.className = "review-snapshot-meta";
  const moodBadge = document.createElement("span");
  moodBadge.className = "tone-badge";
  moodBadge.textContent = tone.label;
  const theme = document.createElement("span");
  theme.textContent = item.theme;
  tags.append(moodBadge, theme);
  const text = document.createElement("p");
  text.className = "review-snapshot-text";
  text.textContent = item.text || "(No review text)";
  const date = document.createElement("span");
  date.className = "review-snapshot-meta";
  date.textContent = item.date || "Date unavailable";
  const hint = document.createElement("span");
  hint.className = "review-snapshot-hint";
  hint.textContent = "Open full comment ↗";
  card.append(meta, tags, text, date, hint);
  card.setAttribute("aria-label", `Open ${item.platform}, ${item.rating || "unrated"} star review from ${item.date || "unknown date"}`);
  card.addEventListener("click", () => {
    const content = document.createElement("div");
    content.append(growwDetailParagraph(
      `${item.platform} · ${item.rating ? `${item.rating}★` : "Rating unavailable"} · ${tone.label} tone cue · ${item.date || "Date unavailable"} · ${item.theme}`,
      "detail-lead"
    ));
    content.append(growwDetailParagraph(item.text || "(No review text)", "detail-full-review"));
    content.append(growwDetailParagraph("Tone labels use simple wording cues and can be wrong; star rating is shown separately."));
    if (item.fee_mentions.length) {
      content.append(growwDetailParagraph(`Matched terms: ${item.fee_mentions.join(", ")}.`));
    }
    const href = safeStoreUrl(item.source_url);
    if (href) {
      const link = document.createElement("a");
      link.href = href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = "Open store listing";
      link.className = "snapshot-link";
      content.append(link);
    }
    openGrowwDetail("Review snapshot", content);
  });
  return card;
}
function setFiltersDisabled(disabled) {
  filters.querySelectorAll("button, input, select").forEach(control => { control.disabled = disabled; });
}
async function loadReviews() {
  setFiltersDisabled(true);
  document.getElementById("previous").disabled = true;
  document.getElementById("next").disabled = true;
  try {
    const response = await fetch("/api/reviews", {
      method: "POST",
      headers: {Accept: "application/json", "Content-Type": "application/json"},
      body: JSON.stringify({
        source: document.getElementById("source").value,
        rating: document.getElementById("rating").value ? Number(document.getElementById("rating").value) : null,
        tone: document.getElementById("tone").value,
        theme: document.getElementById("theme").value,
        query: document.getElementById("query").value.trim(),
        sort: document.getElementById("sort").value,
        page: currentPage,
        page_size: pageSize
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Could not load reviews.");
    const list = document.getElementById("review-list");
    list.replaceChildren();
    data.items.forEach(item => list.append(makeReview(item)));
    if (!data.items.length) {
      const empty = document.createElement("p");
      empty.className = "empty";
      empty.textContent = "No reviews match this mix. Try clearing one of the filters.";
      list.append(empty);
    }
    totalPages = Math.max(data.pages, 1);
    const number = new Intl.NumberFormat();
    const first = data.total ? (data.page - 1) * pageSize + 1 : 0;
    const last = Math.min(data.page * pageSize, data.total);
    document.getElementById("result-count").textContent = `Showing ${number.format(first)}–${number.format(last)} of ${number.format(data.total)} reviews`;
    document.getElementById("page-label").textContent = `Page ${data.page} of ${totalPages}`;
    document.getElementById("previous").disabled = data.page <= 1;
    document.getElementById("next").disabled = data.page >= totalPages;
    updateActiveFilters();
  } catch (error) {
    document.getElementById("result-count").textContent = error.message;
    document.getElementById("review-list").replaceChildren();
  } finally {
    setFiltersDisabled(false);
  }
}
filters.addEventListener("click", event => {
  const button = event.target.closest("[data-filter-group]");
  if (!button || button.disabled) return;
  document.getElementById(button.dataset.filterGroup).value = button.dataset.value;
  updateFilterButtons();
  currentPage = 1;
  loadReviews();
});
filters.addEventListener("submit", event => { event.preventDefault(); currentPage = 1; loadReviews(); });
document.getElementById("theme").addEventListener("change", () => { currentPage = 1; loadReviews(); });
document.getElementById("sort").addEventListener("change", () => { currentPage = 1; loadReviews(); });
document.getElementById("clear-filters").addEventListener("click", () => {
  document.getElementById("source").value = "";
  document.getElementById("tone").value = "";
  document.getElementById("rating").value = "";
  document.getElementById("theme").value = "";
  document.getElementById("query").value = "";
  document.getElementById("sort").value = "newest";
  updateFilterButtons();
  currentPage = 1;
  loadReviews();
});
document.getElementById("previous").addEventListener("click", () => { if (currentPage > 1) { currentPage -= 1; loadReviews(); } });
document.getElementById("next").addEventListener("click", () => { if (currentPage < totalPages) { currentPage += 1; loadReviews(); } });
document.getElementById("review-limits").addEventListener("click", () => {
  const content = document.createElement("div");
  content.append(growwDetailParagraph("Review text is user-generated and may be inaccurate or offensive."));
  content.append(growwDetailParagraph("Reviewer IDs are not shown. Automated redaction is limited; verify excerpts before sharing. Search queries are not saved."));
  openGrowwDetail("Privacy & limits", content);
});
loadReviews();
""",
)


LIVE_FETCH_PAGE = _page(
    "Fetch reviews",
    "live-fetch",
    """
<section class="hero dashboard-hero">
  <div class="eyebrow">GROWWCG · LIVE PULSE</div>
  <h1>Fresh reviews, one click.</h1>
  <p>Rolling seven-day pull · live analysis stays separate from the baseline.</p>
  <div class="actions">
    <button class="button primary" id="fetch-live" type="button">Fetch last 7 days</button>
    <a class="button" id="download-archive" href="/api/live-fetch/archive.csv" hidden>Download appended CSV</a>
  </div>
  <div class="fetch-disclaimer"><span id="fetch-status" role="status" aria-live="polite">Unofficial · best-effort · capped</span><button id="fetch-limits" type="button">Storage & limits</button></div>
</section>
<section class="grid metrics" aria-label="Latest fetched batch summary">
  <div class="metric"><span>Reviews fetched</span><strong id="live-total">—</strong><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></div>
  <div class="metric"><span>Theme analyzed</span><strong id="live-analyzed">—</strong><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></div>
  <div class="metric"><span>1–2★ reviews</span><strong id="live-low">—</strong><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></div>
  <div class="metric"><span>Stores represented</span><strong id="live-platforms">—</strong><svg class="metric-pulse" viewBox="0 0 48 24" aria-hidden="true"><path d="M1 13h9l4-7 5 13 6-17 6 19 5-9 4 1h7" /></svg></div>
</section>
<section class="card dashboard-panel" aria-labelledby="live-coverage-heading">
  <div class="panel-heading"><h2 id="live-coverage-heading">Latest batch</h2><button class="icon-button" id="batch-details" type="button" disabled>Batch details</button></div>
  <p id="live-coverage" class="minor">No fetched batch loaded.</p>
  <div id="live-platform-segments" class="grid platform-grid"></div>
</section>
<section class="card dashboard-panel" style="margin-top:14px" aria-labelledby="live-themes-heading">
  <div class="panel-heading"><h2 id="live-themes-heading">Signals in this batch</h2><span class="chip">Keyword themes</span></div>
  <div id="live-issues" class="batch-themes"><p class="sub">Fetch reviews to build this snapshot.</p></div>
</section>
<section class="card draft-snapshot" style="margin-top:14px" aria-labelledby="live-email-heading">
  <div><h2 id="live-email-heading">Seven-day email draft</h2><p id="live-email-note">Fetch a batch to write a review summary · preview only</p></div>
  <div class="draft-snapshot-actions">
    <button class="button primary" id="preview-live-email" type="button" disabled>Preview as email</button>
  </div>
</section>
<section class="card dashboard-panel archive-snapshot" style="margin-top:14px" aria-labelledby="archive-heading">
  <div><h2 id="archive-heading">Local archive</h2><button class="coverage-link" id="archive-status" type="button" aria-live="polite">Checking archive…</button></div>
  <a class="button" id="download-archive-bottom" href="/api/live-fetch/archive.csv" hidden>Download CSV</a>
</section>
""",
    r"""
const LIVE_BATCH_KEY = "growwcg-latest-live-batch";
const number = value => new Intl.NumberFormat().format(value || 0);
function setText(id, value) { document.getElementById(id).textContent = String(value ?? ""); }
let latestBatch = null;
let latestArchive = null;
function storeDate(value) {
  return value ? String(value).slice(0, 10) : "date unavailable";
}
function weeklyReviewDraft(batch) {
  const analysis = batch.analysis;
  const low = (analysis.rating_counts["1"] || 0) + (analysis.rating_counts["2"] || 0);
  const reviewCount = batch.reviews.length;
  const analyzedCount = analysis.analyzed_reviews;
  const themes = analysis.top_issues.length
    ? analysis.top_issues.map(item => `${item.theme} (${number(item.negative_count)} low-rated mention${item.negative_count === 1 ? "" : "s"})`).join("; ")
    : "no recurring low-rated themes were found";
  const platformCounts = Object.entries(batch.counts)
    .map(([platform, count]) => `${platform}: ${number(count)}`).join("; ");
  return `Hello team,\n\nHere is the latest seven-day review snapshot (${storeDate(batch.window_start)} to ${storeDate(batch.window_end)}).\n\nWe fetched ${number(reviewCount)} review${reviewCount === 1 ? "" : "s"} across ${platformCounts}. ${number(analyzedCount)} ${analyzedCount === 1 ? "review met" : "reviews met"} the prototype's minimum-text criteria for theme analysis; ${number(low)} ${low === 1 ? "review was" : "reviews were"} rated 1–2 stars. Leading low-rated themes: ${themes}.\n\nThis is a capped, best-effort sample, not representative customer research. Themes are keyword-classified, ratings are triage signals rather than proof of cause, and all excerpts should be reviewed before sharing.\n\nBest,\nGrowwCG Review Pulse`;
}
async function requestJson(url, options = {}) {
  let response;
  try {
    response = await fetch(url, options);
  } catch (_) {
    throw new Error("Cannot reach the GrowwCG API. Start the local app with `python -m uvicorn app:app --reload`.");
  }
  let data;
  try {
    data = await response.json();
  } catch (_) {
    throw new Error("The GrowwCG API returned an unreadable response.");
  }
  if (!response.ok) throw new Error(data.detail || "The request failed.");
  return data;
}
function makeLiveSegment(segment) {
  const card = document.createElement("button");
  card.type = "button";
  card.className = "live-platform-snapshot";
  const heading = document.createElement("strong");
  heading.textContent = segment.label;
  const sample = document.createElement("span");
  sample.className = "chip";
  sample.textContent = `n=${number(segment.dataset_reviews)}`;
  const rating = document.createElement("span");
  rating.className = "live-platform-rating";
  rating.textContent = segment.average_rating === null ? "Rating unavailable" : `${segment.average_rating}★`;
  const themes = document.createElement("span");
  themes.className = "live-platform-themes";
  themes.textContent = segment.top_issues.slice(0, 2).map(item => item.theme).join(" · ") || "No low-rated themes";
  card.append(heading, sample, rating, themes);
  card.addEventListener("click", () => {
    const content = document.createElement("div");
    content.append(growwDetailParagraph(
      `${number(segment.dataset_reviews)} fetched · ${number(segment.analyzed_reviews)} analyzed · ${segment.low_star_share_pct}% of rated reviews are 1–2★.`,
      "detail-lead"
    ));
    content.append(growwDetailParagraph(`${segment.date_range.from || "Date unavailable"} — ${segment.date_range.to || "Date unavailable"}.`));
    segment.top_issues.forEach(issue => {
      const title = document.createElement("h3");
      title.textContent = `${issue.theme} · ${number(issue.negative_count)} low-rated`;
      content.append(title);
      issue.supporting_reviews.forEach(review => content.append(growwDetailQuote(
        review.quote,
        `${review.platform} · ${review.rating === null ? "Rating unavailable" : `${review.rating}★`} · ${review.date || "Date unavailable"}`
      )));
    });
    openGrowwDetail(segment.label, content);
  });
  return card;
}
function renderBatch(batch) {
  const analysis = batch.analysis;
  if (!analysis) throw new Error("The fetched batch has no analysis result.");
  latestBatch = batch;
  sessionStorage.setItem(LIVE_BATCH_KEY, JSON.stringify(batch));
  const emailPreview = document.getElementById("preview-live-email");
  emailPreview.dataset.subject = `Seven-day review pulse · ${storeDate(batch.window_start)} to ${storeDate(batch.window_end)}`;
  emailPreview.disabled = false;
  setText("live-email-note", `${number(batch.reviews.length)} reviews · generated from this batch · preview only`);
  setText("live-total", number(batch.reviews.length));
  setText("live-analyzed", number(analysis.analyzed_reviews));
  const low = (analysis.rating_counts["1"] || 0) + (analysis.rating_counts["2"] || 0);
  setText("live-low", number(low));
  setText("live-platforms", number(Object.keys(analysis.platform_counts).length));
  setText("live-coverage", `${number(batch.reviews.length)} reviews · ${storeDate(batch.window_start)} — ${storeDate(batch.window_end)}`);
  document.getElementById("batch-details").disabled = false;
  const segments = document.getElementById("live-platform-segments");
  segments.replaceChildren();
  Object.values(analysis.platform_segments).forEach(segment => segments.append(makeLiveSegment(segment)));
  if (!Object.keys(analysis.platform_segments).length) segments.textContent = "No platform reviews were returned.";

  const issues = document.getElementById("live-issues");
  issues.replaceChildren();
  if (!analysis.top_issues.length) {
    issues.textContent = "No low-rated themes could be determined from this batch.";
  } else {
    for (const issue of analysis.top_issues) {
      const card = document.createElement("button");
      card.type = "button";
      card.className = "signal-snapshot";
      const title = document.createElement("span");
      title.className = "signal-name";
      title.textContent = issue.theme;
      const count = document.createElement("span");
      count.className = "signal-count";
      count.textContent = `${number(issue.negative_count)} low-rated`;
      const note = document.createElement("span");
      note.className = "signal-meta";
      note.textContent = `${number(issue.review_count)} tagged · ${issue.negative_share_pct}% rated 1–2★`;
      card.append(title, count, note);
      card.addEventListener("click", () => {
        const content = document.createElement("div");
        content.append(growwDetailParagraph(
          `${number(issue.negative_count)} low-rated mentions among ${number(issue.review_count)} reviews tagged ${issue.theme}.`,
          "detail-lead"
        ));
        issue.supporting_reviews.forEach(review => content.append(growwDetailQuote(
          review.quote,
          `${review.platform} · ${review.rating === null ? "Rating unavailable" : `${review.rating}★`} · ${review.date || "Date unavailable"}`
        )));
        content.append(growwDetailParagraph("Keyword-classified theme; a low rating is a triage signal, not proof of cause."));
        openGrowwDetail(issue.theme, content);
      });
      issues.append(card);
    }
  }
  document.getElementById("download-archive").hidden = !batch.archive;
  document.getElementById("download-archive-bottom").hidden = !batch.archive;
  if (batch.archive) renderArchiveStatus(batch.archive);
}
function renderArchiveStatus(archive) {
  latestArchive = archive;
  setText("archive-status", `${number(archive.archived_live_reviews)} live rows · ${number(archive.total_reviews)} total`);
  document.getElementById("download-archive").hidden = false;
  document.getElementById("download-archive-bottom").hidden = false;
}
async function loadArchiveStatus() {
  const archive = await requestJson("/api/live-fetch/archive-status");
  if (archive.exists) {
    renderArchiveStatus(archive);
    if (!sessionStorage.getItem(LIVE_BATCH_KEY) && archive.latest_batch_id) {
      const latest = await requestJson(`/api/live-fetch/batches/${encodeURIComponent(archive.latest_batch_id)}`);
      renderBatch(latest);
    }
  } else {
    document.getElementById("download-archive").hidden = true;
    document.getElementById("download-archive-bottom").hidden = true;
    latestArchive = archive;
    if (archive.persistence_available === false) {
      latestArchive = null;
      setText("archive-status", "Live batches are not saved on Vercel");
      setText("fetch-status", "Fetch-only mode · batches are not saved on Vercel");
    } else {
      setText("archive-status", `No live batches · ${number(archive.original_reviews)} baseline rows`);
    }
  }
}
document.getElementById("fetch-limits").addEventListener("click", () => {
  const content = document.createElement("div");
  content.append(growwDetailParagraph("Unofficial best-effort collection: up to 100 Google Play and 50 App Store reviews from the rolling seven-day window."));
  content.append(growwDetailParagraph("Reviewer IDs are discarded and common identifiers are redacted; automated redaction can miss details. Review excerpts before sharing."));
  content.append(growwDetailParagraph("CSV writes are local to this machine and are not persistent on Vercel. The original supplied snapshot is never modified."));
  openGrowwDetail("Collection & storage", content);
});
document.getElementById("batch-details").addEventListener("click", () => {
  if (!latestBatch) return;
  const content = document.createElement("div");
  content.append(growwDetailParagraph(
    `Fetched ${new Date(latestBatch.fetched_at).toLocaleString()} · ${number(latestBatch.reviews.length)} reviews.`,
    "detail-lead"
  ));
  content.append(growwDetailParagraph(
    `${storeDate(latestBatch.window_start)} — ${storeDate(latestBatch.window_end)} · ` +
      Object.entries(latestBatch.counts).map(([platform, count]) => `${platform}: ${number(count)}`).join(" · ")
  ));
  content.append(growwDetailParagraph("This panel analyzes the latest batch only. It does not change the original baseline analysis."));
  openGrowwDetail("Latest batch", content);
});
document.getElementById("preview-live-email").addEventListener("click", () => {
  if (!latestBatch) return;
  openEmailPreview({
    sender: "pulse@growwcg.example",
    recipient: "product-team@example.com",
    subject: document.getElementById("preview-live-email").dataset.subject,
    body: weeklyReviewDraft(latestBatch)
  });
});
document.getElementById("archive-status").addEventListener("click", () => {
  if (!latestArchive) return;
  const content = document.createElement("div");
  content.append(growwDetailParagraph(
    `${number(latestArchive.original_reviews)} baseline rows · ${number(latestArchive.archived_live_reviews || 0)} live rows · ${number(latestArchive.total_reviews)} total.`,
    "detail-lead"
  ));
  content.append(growwDetailParagraph("Each successful fetch is stored as a separate batch. Rolling seven-day pulls may contain the same review more than once."));
  openGrowwDetail("Local CSV archive", content);
});
document.getElementById("fetch-live").addEventListener("click", async event => {
  const button = event.currentTarget;
  button.disabled = true;
  setText("fetch-status", "Fetching…");
  try {
    const batch = await requestJson("/api/fetch-weekly-reviews", {
      method: "POST",
      headers: {Accept: "application/json"}
    });
    renderBatch(batch);
    setText("fetch-status", batch.persistence_available === false
      ? `Fetched ${number(batch.reviews.length)} reviews; this batch is not saved on Vercel.`
      : `Fetched ${number(batch.reviews.length)} reviews; appended ${number(batch.archive.appended_reviews)} rows to the local CSV.`);
  } catch (error) {
    setText("fetch-status", error.message);
  } finally {
    button.disabled = false;
  }
});
(async () => {
  try {
    const saved = sessionStorage.getItem(LIVE_BATCH_KEY);
    if (saved) renderBatch(JSON.parse(saved));
    await loadArchiveStatus();
  } catch (error) {
    setText("archive-status", error.message);
    document.getElementById("fetch-live").disabled = true;
  }
})();
""",
)


ABOUT_PAGE = _page(
    "How it works",
    "about",
    """
<section class="hero dashboard-hero">
  <div class="eyebrow">GROWWCG · METHOD</div>
  <h1>From reviews to signals.</h1>
  <p>Explore every stage, branch, and output in the review-intelligence workflow.</p>
</section>
<section class="workflow-shell" aria-label="GrowwCG workflow editor">
  <div class="workflow-toolbar">
    <div class="workflow-toolbar-top">
      <div class="workflow-toolbar-title">
        <strong>GrowwCG · Review intelligence workflow</strong>
        <span>Illustrative execution · nodes are clickable for stage details</span>
      </div>
      <div class="workflow-controls">
        <span class="workflow-run-state" id="workflow-run-state">Demo running · Original snapshot</span>
        <button class="workflow-control primary" id="workflow-toggle" type="button">Pause demo</button>
        <button class="workflow-control" id="workflow-zoom-out" type="button" aria-label="Zoom out">−</button>
        <span class="workflow-zoom-label" id="workflow-zoom-label">100%</span>
        <button class="workflow-control" id="workflow-zoom-in" type="button" aria-label="Zoom in">+</button>
        <button class="workflow-control" id="workflow-fit" type="button">Fit</button>
      </div>
    </div>
    <div class="workflow-routes" role="group" aria-label="Choose workflow to animate">
      <button class="workflow-route" type="button" data-workflow-route="baseline" aria-pressed="true">Original snapshot</button>
      <button class="workflow-route" type="button" data-workflow-route="reviews" aria-pressed="false">Review explorer</button>
      <button class="workflow-route" type="button" data-workflow-route="live" aria-pressed="false">Weekly live pull</button>
      <button class="workflow-route" type="button" data-workflow-route="draft" aria-pressed="false">Draft &amp; human gate</button>
    </div>
  </div>
  <div class="workflow-viewport" id="workflow-viewport" tabindex="0" aria-label="Scrollable workflow schematic">
    <div class="workflow-size" id="workflow-size">
      <div class="workflow-stage" id="workflow-stage">
        <div class="workflow-lane-title" style="top:16px"><span>01 · Original snapshot</span><small>Fixed baseline · never overwritten by live pulls</small></div>
        <div class="workflow-lane-title" style="top:316px"><span>02 · Weekly live pull</span><small>Optional store fetch · appended and analyzed separately</small></div>
        <div class="workflow-lane-title" style="top:586px"><span>03 · Draft &amp; human review</span><small>Optional path from the baseline Pulse · no publishing integration</small></div>
        <div class="workflow-lane-rule one"></div>
        <div class="workflow-lane-rule two"></div>
        <svg class="workflow-svg" viewBox="0 0 1160 860" aria-hidden="true">
          <defs>
            <marker id="workflow-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#77827b"></path>
            </marker>
          </defs>
          <path class="workflow-edge" data-wire="base-source-load" d="M165 151 H190"></path>
          <path class="workflow-edge" data-wire="base-load-review" d="M335 151 C348 151 348 91 360 91"></path>
          <path class="workflow-edge" data-wire="base-review-results" d="M505 91 H540"></path>
          <path class="workflow-edge" data-wire="base-load-window" d="M335 151 C348 151 348 221 360 221"></path>
          <path class="workflow-edge" data-wire="base-window-android" d="M505 221 C522 221 522 176 540 176"></path>
          <path class="workflow-edge" data-wire="base-window-ios" d="M505 221 C522 221 522 266 540 266"></path>
          <path class="workflow-edge" data-wire="base-android-compare" d="M685 176 C701 176 704 221 720 221"></path>
          <path class="workflow-edge" data-wire="base-ios-compare" d="M685 266 C701 266 704 221 720 221"></path>
          <path class="workflow-edge" data-wire="base-compare-pulse" d="M865 221 C885 221 900 176 920 176"></path>
          <path class="workflow-edge" data-wire="base-compare-trends" d="M865 221 C885 221 900 266 920 266"></path>
          <path class="workflow-edge" data-wire="base-pulse-draft" d="M1065 176 H1145 V560 H92 V700"></path>
          <path class="workflow-edge" data-wire="live-trigger-google" d="M165 451 C176 451 176 391 190 391"></path>
          <path class="workflow-edge" data-wire="live-trigger-apple" d="M165 451 C176 451 176 511 190 511"></path>
          <path class="workflow-edge" data-wire="live-google-clean" d="M335 391 H350"></path>
          <path class="workflow-edge" data-wire="live-apple-clean" d="M335 511 H350"></path>
          <path class="workflow-edge" data-wire="live-google-join" d="M495 391 C505 391 500 451 510 451"></path>
          <path class="workflow-edge" data-wire="live-apple-join" d="M495 511 C505 511 500 451 510 451"></path>
          <path class="workflow-edge" data-wire="live-join-archive" d="M655 451 H670"></path>
          <path class="workflow-edge" data-wire="live-archive-analysis" d="M815 451 H830"></path>
          <path class="workflow-edge" data-wire="live-analysis-output" d="M975 451 H990"></path>
          <path class="workflow-edge" data-wire="draft-input-template" d="M165 741 H190"></path>
          <path class="workflow-edge" data-wire="draft-template-edit" d="M335 741 H360"></path>
          <path class="workflow-edge" data-wire="draft-edit-gate" d="M505 741 H530"></path>
          <path class="workflow-edge" data-wire="draft-gate-approve" d="M675 741 C700 741 705 681 730 681"></path>
          <path class="workflow-edge" data-wire="draft-gate-changes" d="M675 741 C700 741 705 791 730 791"></path>
          <path class="workflow-edge" data-wire="draft-approve-session" d="M875 681 C910 681 920 741 960 741"></path>
          <path class="workflow-edge" data-wire="draft-changes-session" d="M875 791 C910 791 920 741 960 741"></path>
          <text class="workflow-edge-label" x="505" y="338">PARALLEL STORE REQUESTS</text>
          <text class="workflow-edge-label" x="691" y="533">LOCAL ARCHIVE ONLY</text>
          <text class="workflow-edge-label" x="708" y="634">ONE SESSION-ONLY OUTCOME</text>
        </svg>
        <button class="workflow-node" type="button" data-node="baseline-source" data-flow-route="baseline" data-kind="source" data-node-type="CSV · SOURCE" data-summary="Fixed supplied baseline" style="left:20px;top:110px">
          <span class="workflow-node-kind"><span>CSV · SOURCE</span><span aria-hidden="true">▤</span></span><strong class="workflow-node-title">Original snapshot</strong><span class="workflow-node-summary">review_snapshot.csv</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="baseline-load" data-flow-route="baseline" data-kind="transform" data-node-type="READ · VALIDATE" data-summary="Read rows and verify required fields" style="left:190px;top:110px">
          <span class="workflow-node-kind"><span>READ · VALIDATE</span><span aria-hidden="true">✓</span></span><strong class="workflow-node-title">Load baseline</strong><span class="workflow-node-summary">Read-only source</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="review-query" data-flow-route="reviews" data-kind="transform" data-node-type="FILTER · SEARCH" data-summary="Platform, rating, and unsaved search filters" style="left:360px;top:50px">
          <span class="workflow-node-kind"><span>FILTER · SEARCH</span><span aria-hidden="true">⌕</span></span><strong class="workflow-node-title">Review filters</strong><span class="workflow-node-summary">Platform · stars · text</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="review-results" data-flow-route="reviews" data-kind="output" data-node-type="VIEW · REDACTED" data-summary="Return redacted, paginated review excerpts" style="left:540px;top:50px">
          <span class="workflow-node-kind"><span>VIEW · REDACTED</span><span aria-hidden="true">↗</span></span><strong class="workflow-node-title">Review explorer</strong><span class="workflow-node-summary">No reviewer IDs</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="baseline-window" data-flow-route="baseline" data-kind="transform" data-node-type="DATE · ALIGN" data-summary="Find the common dated window across platforms" style="left:360px;top:180px">
          <span class="workflow-node-kind"><span>DATE · ALIGN</span><span aria-hidden="true">⌁</span></span><strong class="workflow-node-title">Shared date window</strong><span class="workflow-node-summary">Overlap or unavailable</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="android-analysis" data-flow-route="baseline" data-kind="transform" data-node-type="ANDROID · SEGMENT" data-summary="Apply common filters and calculate Android metrics" style="left:540px;top:135px">
          <span class="workflow-node-kind"><span>ANDROID · SEGMENT</span><span aria-hidden="true">A</span></span><strong class="workflow-node-title">Analyze Android</strong><span class="workflow-node-summary">Own denominator</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="ios-analysis" data-flow-route="baseline" data-kind="transform" data-node-type="IOS · SEGMENT" data-summary="Apply common filters and calculate iOS metrics" style="left:540px;top:225px">
          <span class="workflow-node-kind"><span>IOS · SEGMENT</span><span aria-hidden="true">i</span></span><strong class="workflow-node-title">Analyze iOS</strong><span class="workflow-node-summary">Own denominator</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="baseline-compare" data-flow-route="baseline" data-kind="transform" data-node-type="AGGREGATE · COMPARE" data-summary="Calculate descriptive platform shares and differences" style="left:720px;top:180px">
          <span class="workflow-node-kind"><span>AGGREGATE · COMPARE</span><span aria-hidden="true">∑</span></span><strong class="workflow-node-title">Compare signals</strong><span class="workflow-node-summary">Descriptive only</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="baseline-pulse" data-flow-route="baseline" data-kind="output" data-node-type="OUTPUT · PULSE" data-summary="Render original-snapshot KPI and platform snapshots" style="left:920px;top:135px">
          <span class="workflow-node-kind"><span>OUTPUT · PULSE</span><span aria-hidden="true">↗</span></span><strong class="workflow-node-title">Weekly Pulse</strong><span class="workflow-node-summary">Baseline only</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="baseline-trends" data-flow-route="baseline" data-kind="output" data-node-type="OUTPUT · TRENDS" data-summary="Show platform theme shares and divergence" style="left:920px;top:225px">
          <span class="workflow-node-kind"><span>OUTPUT · TRENDS</span><span aria-hidden="true">↗</span></span><strong class="workflow-node-title">Trend snapshots</strong><span class="workflow-node-summary">Same baseline window</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="fetch-trigger" data-flow-route="live" data-kind="source" data-node-type="TRIGGER · BUTTON" data-summary="Manual click starts the local weekly fetch" style="left:20px;top:410px">
          <span class="workflow-node-kind"><span>TRIGGER · BUTTON</span><span aria-hidden="true">▶</span></span><strong class="workflow-node-title">Fetch this week</strong><span class="workflow-node-summary">User initiated</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="google-fetch" data-flow-route="live" data-kind="source" data-node-type="STORE · GOOGLE PLAY" data-summary="Unofficial fetch, at most 100 newest reviews" style="left:190px;top:350px">
          <span class="workflow-node-kind"><span>STORE · ANDROID</span><span aria-hidden="true">G</span></span><strong class="workflow-node-title">Google Play</strong><span class="workflow-node-summary">Up to 100 reviews</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="apple-fetch" data-flow-route="live" data-kind="source" data-node-type="STORE · APP STORE" data-summary="Unofficial RSS fetch, at most 50 newest reviews" style="left:190px;top:470px">
          <span class="workflow-node-kind"><span>STORE · IOS</span><span aria-hidden="true">A</span></span><strong class="workflow-node-title">Apple App Store</strong><span class="workflow-node-summary">Up to 50 reviews</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="google-clean" data-flow-route="live" data-kind="transform" data-node-type="NORMALIZE · REDACT" data-summary="Keep the last seven days and redact common identifiers" style="left:350px;top:350px">
          <span class="workflow-node-kind"><span>WINDOW · REDACT</span><span aria-hidden="true">✓</span></span><strong class="workflow-node-title">Normalize Android</strong><span class="workflow-node-summary">7-day window</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="apple-clean" data-flow-route="live" data-kind="transform" data-node-type="NORMALIZE · REDACT" data-summary="Keep the last seven days and redact common identifiers" style="left:350px;top:470px">
          <span class="workflow-node-kind"><span>WINDOW · REDACT</span><span aria-hidden="true">✓</span></span><strong class="workflow-node-title">Normalize iOS</strong><span class="workflow-node-summary">7-day window</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="batch-merge" data-flow-route="live" data-kind="transform" data-node-type="MERGE · SORT" data-summary="Join both successful source results and sort by date" style="left:510px;top:410px">
          <span class="workflow-node-kind"><span>MERGE · SORT</span><span aria-hidden="true">⇣</span></span><strong class="workflow-node-title">Create one batch</strong><span class="workflow-node-summary">Both sources required</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="archive-append" data-flow-route="live" data-kind="transform" data-node-type="CSV · APPEND" data-summary="Append sanitized rows and batch metadata locally" style="left:670px;top:410px">
          <span class="workflow-node-kind"><span>CSV · APPEND</span><span aria-hidden="true">＋</span></span><strong class="workflow-node-title">Local archive</strong><span class="workflow-node-summary">Original rows retained</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="batch-analysis" data-flow-route="live" data-kind="transform" data-node-type="ANALYZE · BATCH" data-summary="Analyze only the latest fetched batch" style="left:830px;top:410px">
          <span class="workflow-node-kind"><span>ANALYZE · BATCH</span><span aria-hidden="true">∑</span></span><strong class="workflow-node-title">Separate analysis</strong><span class="workflow-node-summary">Never joins baseline</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="live-output" data-flow-route="live" data-kind="output" data-node-type="OUTPUT · LIVE PAGE" data-summary="Show latest batch and archive status separately" style="left:990px;top:410px">
          <span class="workflow-node-kind"><span>OUTPUT · LIVE</span><span aria-hidden="true">↗</span></span><strong class="workflow-node-title">Fetch reviews</strong><span class="workflow-node-summary">Batch page</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="draft-input" data-flow-route="draft" data-kind="source" data-node-type="INPUT · BASELINE PULSE" data-summary="Draft starts from the original Pulse summary" style="left:20px;top:700px">
          <span class="workflow-node-kind"><span>INPUT · PULSE</span><span aria-hidden="true">↘</span></span><strong class="workflow-node-title">Pulse summary</strong><span class="workflow-node-summary">Original snapshot</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="draft-template" data-flow-route="draft" data-kind="transform" data-node-type="TEMPLATE · NO LLM" data-summary="Build draft copy from deterministic rules" style="left:190px;top:700px">
          <span class="workflow-node-kind"><span>TEMPLATE · NO LLM</span><span aria-hidden="true">✎</span></span><strong class="workflow-node-title">Create draft</strong><span class="workflow-node-summary">Deterministic copy</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="draft-edit" data-flow-route="draft" data-kind="transform" data-node-type="USER · EDIT" data-summary="User can edit the pulse copy in the browser" style="left:360px;top:700px">
          <span class="workflow-node-kind"><span>USER · EDIT</span><span aria-hidden="true">✎</span></span><strong class="workflow-node-title">Edit draft</strong><span class="workflow-node-summary">Browser session</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="human-gate" data-flow-route="draft" data-kind="gate" data-node-type="HUMAN · DECISION" data-summary="Reviewer chooses approve or request changes" style="left:530px;top:700px">
          <span class="workflow-node-kind"><span>HUMAN · GATE</span><span aria-hidden="true">◇</span></span><strong class="workflow-node-title">Review decision</strong><span class="workflow-node-summary">Approve or revise</span><span class="workflow-node-state">Queued</span>
        </button>
        <button class="workflow-node" type="button" data-node="approved-session" data-flow-route="draft" data-kind="gate" data-node-type="OUTCOME · SESSION ONLY" data-summary="Approval state is temporary and does not publish" style="left:730px;top:640px">
          <span class="workflow-node-kind"><span>OUTCOME · APPROVE</span><span aria-hidden="true">✓</span></span><strong class="workflow-node-title">Approved locally</strong><span class="workflow-node-summary">No publish action</span><span class="workflow-node-state">Alternative</span>
        </button>
        <button class="workflow-node" type="button" data-node="changes-session" data-flow-route="draft" data-kind="gate" data-node-type="OUTCOME · SESSION ONLY" data-summary="Change request state is temporary and local" style="left:730px;top:760px">
          <span class="workflow-node-kind"><span>OUTCOME · REVISE</span><span aria-hidden="true">↺</span></span><strong class="workflow-node-title">Changes requested</strong><span class="workflow-node-summary">No external action</span><span class="workflow-node-state">Alternative</span>
        </button>
        <button class="workflow-node" type="button" data-node="session-only" data-flow-route="draft" data-kind="output" data-node-type="END · NO INTEGRATIONS" data-summary="No Docs, email, MCP, or publishing action is configured" style="left:960px;top:700px">
          <span class="workflow-node-kind"><span>END · SESSION ONLY</span><span aria-hidden="true">■</span></span><strong class="workflow-node-title">No external action</strong><span class="workflow-node-summary">No Docs / email</span><span class="workflow-node-state">Prototype limit</span>
        </button>
      </div>
    </div>
    <div class="workflow-log">
      <strong class="workflow-log-title" id="workflow-log-title">SIMULATED EXECUTION</strong>
      <p class="workflow-log-message" id="workflow-log-message">This walkthrough highlights diagram stages only; it does not fetch, analyze, or publish data.</p>
    </div>
  </div>
</section>
<p class="workflow-note">The original snapshot and live batch remain separate. The animation is a walkthrough only; it never triggers a review fetch, file write, approval, or external service.</p>
<section class="card dashboard-panel workflow-limits">
  <div class="panel-heading"><h2>Prototype limits</h2><button class="icon-button" id="method-limits" type="button">Read details</button></div>
  <div class="trend-legend"><span>Unofficial collection</span><span>Keyword-based themes</span><span>Local CSV only</span><span>No publishing</span></div>
</section>
""",
    r"""
const workflowDetails = {
  "baseline-source": ["The supplied data/review_snapshot.csv is the fixed original dataset. Live fetches never replace this file or enter its analysis."],
  "baseline-load": ["The baseline is loaded from the local CSV and its required review columns are checked. The walkthrough does not read or modify the file."],
  "review-query": ["The Review explorer accepts platform, rating, and free-text filters. Searches are not saved, and personal-identifier searches are rejected."],
  "review-results": ["Results are paginated excerpts with common identifiers redacted and reviewer IDs omitted. Only recognized store links are returned."],
  "baseline-window": ["The comparison window is the overlap of dates available from each platform. Reviews outside it are excluded; when dates do not overlap, platform comparison is unavailable."],
  "android-analysis": ["Android uses its own aligned sample denominator. Reviews under four words and exact generic praise are excluded; remaining reviews get one primary keyword-based theme and descriptive rating/theme metrics."],
  "ios-analysis": ["iOS applies the same filters and theme rules as Android, but uses its own aligned sample denominator. The sample sizes are not treated as equally representative."],
  "baseline-compare": ["The comparison shows descriptive counts, theme shares, and cross-platform divergence. It is not a statistical significance test and does not establish cause."],
  "baseline-pulse": ["The Weekly Pulse page renders the original snapshot's counts, rating signals, platform summaries, and evidence cards."],
  "baseline-trends": ["Trend and divergence views compare analyzed theme shares in the shared date window. They do not calculate investment or product performance."],
  "fetch-trigger": ["A user click starts the optional weekly fetch endpoint. A short process-local cooldown prevents rapid repeated triggers."],
  "google-fetch": ["The demo uses an unofficial Google Play scraper, requests the newest English-language reviews, and caps a pull at 100 records."],
  "apple-fetch": ["The demo reads the public Apple customer-review RSS feed, limited to its newest page and at most 50 records."],
  "google-clean": ["Google rows are normalized to the shared record shape, limited to the rolling seven-day window, and redacted before storage. Reviewer identifiers are discarded."],
  "apple-clean": ["Apple rows use the same seven-day filter and sanitized output shape as Google rows. Common identifiers are redacted before storage."],
  "batch-merge": ["Both source requests must succeed. Their sanitized rows are combined, sorted newest-first, and tagged with fetch-window metadata."],
  "archive-append": ["The batch is appended to data/review_snapshot_with_live_reviews.csv with a batch ID. Original rows are retained separately; local file writes are not persistent on Vercel."],
  "batch-analysis": ["The live page calls the same analysis logic with only the newly fetched batch. It does not merge live rows into the original Pulse analysis."],
  "live-output": ["The Fetch reviews page shows the latest batch analysis and archive status separately from the original snapshot dashboard."],
  "draft-input": ["The editable draft starts from the original Pulse summary, not from an automatically merged baseline-plus-live dataset."],
  "draft-template": ["Draft text is produced by a deterministic template. No review text is sent to an LLM."],
  "draft-edit": ["A user can edit the generated copy in the browser. The prototype does not persist edits to a server."],
  "human-gate": ["Approve and request-changes controls are temporary UI state. They are a human review gate, not a publishing action."],
  "approved-session": ["An approval is visible only in the current browser session. No document, email, or external publish is created."],
  "changes-session": ["A change request is visible only in the current browser session. No task or external notification is created."],
  "session-only": ["Google Docs, Gmail, MCP, authentication, and persistent approval integrations are not configured. This workflow ends without external action."]
};
const workflowRoutes = {
  baseline: {
    label: "Original snapshot",
    steps: [
      {nodes: ["baseline-source"]},
      {nodes: ["baseline-load"], wires: ["base-source-load"]},
      {nodes: ["baseline-window"], wires: ["base-load-window"]},
      {nodes: ["android-analysis", "ios-analysis"], wires: ["base-window-android", "base-window-ios"]},
      {nodes: ["baseline-compare"], wires: ["base-android-compare", "base-ios-compare"]},
      {nodes: ["baseline-pulse", "baseline-trends"], wires: ["base-compare-pulse", "base-compare-trends"]}
    ]
  },
  reviews: {
    label: "Review explorer",
    steps: [
      {nodes: ["baseline-source"]},
      {nodes: ["baseline-load"], wires: ["base-source-load"]},
      {nodes: ["review-query"], wires: ["base-load-review"]},
      {nodes: ["review-results"], wires: ["base-review-results"]}
    ]
  },
  live: {
    label: "Weekly live pull",
    steps: [
      {nodes: ["fetch-trigger"]},
      {nodes: ["google-fetch", "apple-fetch"], wires: ["live-trigger-google", "live-trigger-apple"]},
      {nodes: ["google-clean", "apple-clean"], wires: ["live-google-clean", "live-apple-clean"]},
      {nodes: ["batch-merge"], wires: ["live-google-join", "live-apple-join"]},
      {nodes: ["archive-append"], wires: ["live-join-archive"]},
      {nodes: ["batch-analysis"], wires: ["live-archive-analysis"]},
      {nodes: ["live-output"], wires: ["live-analysis-output"]}
    ]
  },
  draft: {
    label: "Draft & human gate",
    steps: [
    {nodes: ["baseline-pulse"]},
    {nodes: ["draft-input"], wires: ["base-pulse-draft"]},
      {nodes: ["draft-template"], wires: ["draft-input-template"]},
      {nodes: ["draft-edit"], wires: ["draft-template-edit"]},
      {nodes: ["human-gate"], wires: ["draft-edit-gate"]}
    ]
  }
};
const workflowNodeElements = [...document.querySelectorAll("[data-node]")];
const workflowEdgeElements = [...document.querySelectorAll("[data-wire]")];
const workflowRouteButtons = [...document.querySelectorAll("[data-workflow-route]")];
const workflowStatus = document.getElementById("workflow-run-state");
const workflowToggle = document.getElementById("workflow-toggle");
const workflowLogTitle = document.getElementById("workflow-log-title");
const workflowLogMessage = document.getElementById("workflow-log-message");
const workflowViewport = document.getElementById("workflow-viewport");
const workflowSize = document.getElementById("workflow-size");
const workflowStage = document.getElementById("workflow-stage");
const workflowZoomLabel = document.getElementById("workflow-zoom-label");
let selectedWorkflowRoute = "baseline";
let activeWorkflowStep = window.matchMedia("(prefers-reduced-motion: reduce)").matches ? -1 : 0;
let workflowRunning = activeWorkflowStep >= 0;
let inspectedWorkflowNode = "";
let workflowZoom = 1;
function currentWorkflow() {
  return workflowRoutes[selectedWorkflowRoute];
}
function setWorkflowZoom(value) {
  workflowZoom = Math.min(1.25, Math.max(0.55, value));
  workflowStage.style.transform = `scale(${workflowZoom})`;
  workflowSize.style.width = `${1160 * workflowZoom}px`;
  workflowSize.style.height = `${860 * workflowZoom}px`;
  workflowZoomLabel.textContent = `${Math.round(workflowZoom * 100)}%`;
}
function renderWorkflow() {
  const workflow = currentWorkflow();
  const activeStage = workflow.steps[activeWorkflowStep];
  const routedNodes = new Set(workflow.steps.flatMap(step => step.nodes));
  const completedNodes = new Set(workflow.steps.slice(0, Math.max(activeWorkflowStep, 0)).flatMap(step => step.nodes));
  const completedEdges = new Set(workflow.steps.slice(0, Math.max(activeWorkflowStep, 0)).flatMap(step => step.wires || []));
  workflowRouteButtons.forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.workflowRoute === selectedWorkflowRoute));
  });
  workflowNodeElements.forEach(button => {
    const nodeId = button.dataset.node;
    const isInspected = nodeId === inspectedWorkflowNode;
    const isActive = isInspected || Boolean(activeStage && activeStage.nodes.includes(nodeId));
    const isComplete = completedNodes.has(nodeId) || (activeWorkflowStep >= workflow.steps.length && routedNodes.has(nodeId));
    const isQueued = !isActive && !isComplete && routedNodes.has(nodeId);
    button.classList.toggle("is-running", isActive);
    button.classList.toggle("is-complete", !isActive && isComplete);
    button.classList.toggle("is-queued", isQueued);
    button.classList.toggle("is-standby", !routedNodes.has(nodeId));
    button.setAttribute("aria-current", isActive ? "step" : "false");
    const state = isInspected ? "Inspecting" : isActive ? (workflowRunning ? "Running" : "Paused") : isComplete ? "Complete" : isQueued ? "Queued" : "";
    button.querySelector(".workflow-node-state").textContent = state;
  });
  workflowEdgeElements.forEach(edge => {
    const edgeId = edge.dataset.wire;
    const isActive = Boolean(activeStage && (activeStage.wires || []).includes(edgeId));
    const isComplete = completedEdges.has(edgeId) || (activeWorkflowStep >= workflow.steps.length && workflow.steps.some(step => (step.wires || []).includes(edgeId)));
    edge.classList.toggle("is-active", isActive && workflowRunning);
    edge.classList.toggle("is-complete", !isActive && isComplete);
    edge.classList.toggle("is-standby", !isActive && !isComplete);
  });
  const activeNode = inspectedWorkflowNode
    ? document.querySelector(`[data-node="${inspectedWorkflowNode}"]`)
    : activeStage && document.querySelector(`[data-node="${activeStage.nodes[0]}"]`);
  const title = activeNode ? activeNode.querySelector(".workflow-node-title").textContent : workflow.label;
  const caption = activeNode ? activeNode.dataset.summary : "Select Run demo to replay this simulated path.";
  if (inspectedWorkflowNode) workflowStatus.textContent = `Inspecting · ${title}`;
  else if (activeWorkflowStep < 0) workflowStatus.textContent = `Ready · ${workflow.label}`;
  else if (activeWorkflowStep >= workflow.steps.length) workflowStatus.textContent = `Demo complete · ${workflow.label}`;
  else workflowStatus.textContent = `${workflowRunning ? "Demo running" : "Demo paused"} · ${title}`;
  workflowToggle.textContent = workflowRunning ? "Pause demo" : activeWorkflowStep >= workflow.steps.length ? "Replay demo" : "Run demo";
  workflowToggle.setAttribute("aria-label", workflowRunning ? "Pause workflow demo" : "Run workflow demo");
  if (inspectedWorkflowNode) {
    workflowLogTitle.textContent = "NODE INSPECTOR";
    workflowLogMessage.textContent = caption;
  } else if (activeWorkflowStep < 0) {
    workflowLogTitle.textContent = "SIMULATED EXECUTION";
    workflowLogMessage.textContent = "Choose a route and run the walkthrough. No review fetching, file writes, or approvals are triggered.";
  } else if (activeWorkflowStep >= workflow.steps.length) {
    workflowLogTitle.textContent = "DEMO COMPLETE";
    workflowLogMessage.textContent = `Walkthrough finished: ${workflow.label}. No data or external systems were changed.`;
  } else {
    workflowLogTitle.textContent = `STEP ${activeWorkflowStep + 1} OF ${workflow.steps.length}`;
    workflowLogMessage.textContent = caption;
  }
}
workflowRouteButtons.forEach(button => {
  button.addEventListener("click", () => {
    selectedWorkflowRoute = button.dataset.workflowRoute;
    inspectedWorkflowNode = "";
    activeWorkflowStep = workflowRunning ? 0 : -1;
    renderWorkflow();
  });
});
workflowToggle.addEventListener("click", () => {
  inspectedWorkflowNode = "";
  if (workflowRunning) {
    workflowRunning = false;
  } else {
    if (activeWorkflowStep < 0 || activeWorkflowStep >= currentWorkflow().steps.length) activeWorkflowStep = 0;
    workflowRunning = true;
  }
  renderWorkflow();
});
document.getElementById("workflow-zoom-out").addEventListener("click", () => setWorkflowZoom(workflowZoom - 0.1));
document.getElementById("workflow-zoom-in").addEventListener("click", () => setWorkflowZoom(workflowZoom + 0.1));
document.getElementById("workflow-fit").addEventListener("click", () => {
  setWorkflowZoom(Math.min(1, (workflowViewport.clientWidth - 8) / 1160));
});
window.setInterval(() => {
  if (!workflowRunning || inspectedWorkflowNode) return;
  if (activeWorkflowStep + 1 >= currentWorkflow().steps.length) {
    activeWorkflowStep = currentWorkflow().steps.length;
    workflowRunning = false;
  } else {
    activeWorkflowStep += 1;
  }
  renderWorkflow();
}, 1800);
workflowNodeElements.forEach(button => {
  button.addEventListener("click", () => {
    const nodeId = button.dataset.node;
    const matchingRoute = Object.entries(workflowRoutes).find(([, route]) =>
      route.steps.some(step => step.nodes.includes(nodeId))
    );
    if (matchingRoute && !currentWorkflow().steps.some(step => step.nodes.includes(nodeId))) {
      selectedWorkflowRoute = matchingRoute[0];
      activeWorkflowStep = -1;
    }
    const routeStep = currentWorkflow().steps.findIndex(step => step.nodes.includes(nodeId));
    if (routeStep >= 0) activeWorkflowStep = routeStep;
    workflowRunning = false;
    inspectedWorkflowNode = nodeId;
    renderWorkflow();
    const content = document.createElement("div");
    workflowDetails[nodeId].forEach(text => content.append(growwDetailParagraph(text)));
    openGrowwDetail(button.querySelector(".workflow-node-title").textContent, content);
  });
});
growwDetailDialog.addEventListener("close", () => {
  inspectedWorkflowNode = "";
  renderWorkflow();
});
setWorkflowZoom(Math.min(1, (workflowViewport.clientWidth - 8) / 1160));
renderWorkflow();
document.getElementById("method-limits").addEventListener("click", () => {
  const content = document.createElement("div");
  content.append(growwDetailParagraph("This prototype is a demonstration, not an official store integration or reporting system.", "detail-lead"));
  content.append(growwDetailParagraph("A 30-second pull cooldown is process-local and is not a production rate limiter. Repeated weekly pulls can contain the same review; batches are recorded separately."));
  content.append(growwDetailParagraph("Automated redaction is imperfect. Review excerpts before sharing. Do not enter or store PAN, Aadhaar, OTPs, account numbers, phone numbers, or email addresses."));
  openGrowwDetail("Prototype limits", content);
});
""",
)
