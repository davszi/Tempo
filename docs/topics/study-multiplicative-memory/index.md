+++
toc = [
  ["The question and the answer", "#question"],
  ["How these players forget", "#memory"],
  ["Two fits", "#arms"],
  ["Prediction", "#prediction"],
  ["The remaining error", "#remaining-gap"],
  ["Days error", "#days"],
  ["Limits", "#limits"],
  ["What came next", "#next"],
]
title = "Fitting on multiplicative memory"
slug = "study-multiplicative-memory"
description = "Study of 2026-11-13: does fitting FSRS-6 weights pay off when the players' hidden memory is multiplicative, and do perfect labels help?"
brand_sub = "study · 2026-11-13 · arms A2 and B2 · synthetic players"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css"]
math = true
page_only = "Study page of the 2026-11-13 experiment; its record is the experiment record ml/experiments/2026-11-13-fsrs-synthetic-v2/2026-11-13-fsrs-synthetic-v2.md, shown as study-multiplicative-memory-record.html."
+++

# Fitting on multiplicative memory

<section class="card" id="question">

<!-- slide -->
<style>
/* Page-local drawings. Face rules use container units of the slide face and !important (kit rule); below 720 px they switch to fixed px sizes. */
.mm-sw {display:inline-block;width:.9em;height:.9em;border-radius:3px;vertical-align:-.1em;margin-right:.35em;}
.mm-k-def {background:#8b96a5;} .mm-k-con {background:transparent;border:2px dashed #8b96a5;} .mm-k-a2 {background:#39d2c0;} .mm-k-b2 {background:#bc8cff;} .mm-k-bad {background:#f47067;}

/* Face 1: matrix of options by factor */
.slide-face .mm-matrix {display:grid!important;grid-template-columns:24cqi repeat(3,minmax(0,1fr))!important;column-gap:2.2cqi!important;row-gap:0!important;align-items:center!important;}
.slide-face .mm-matrix > .mm-h {font:600 1.25cqi/1.2 "IBM Plex Mono",monospace!important;letter-spacing:.08em!important;text-transform:uppercase!important;color:var(--sf-sub)!important;padding:0 0 1cqi!important;border-bottom:1px solid var(--sf-line)!important;}
.slide-face .mm-matrix > .mm-h.is-a2 {color:var(--sf-accent)!important;}
.slide-face .mm-matrix > .mm-h.is-b2 {color:var(--sf-alt)!important;}
.slide-face .mm-matrix > .mm-f {padding:1.5cqi 0!important;border-bottom:1px solid var(--sf-line)!important;align-self:stretch!important;display:flex!important;flex-direction:column!important;justify-content:center!important;}
.slide-face .mm-matrix > .mm-f b {font:600 1.7cqi/1.2 "IBM Plex Sans",sans-serif!important;color:var(--sf-ink)!important;}
.slide-face .mm-matrix > .mm-f small {font-size:1.15cqi!important;line-height:1.3!important;color:var(--sf-dim)!important;}
.slide-face .mm-matrix > .mm-c {padding:1.5cqi 0!important;border-bottom:1px solid var(--sf-line)!important;align-self:stretch!important;display:flex!important;flex-direction:column!important;justify-content:center!important;gap:.5cqi!important;}
.slide-face .mm-c .mm-n {font:600 2.6cqi/1 "IBM Plex Sans",sans-serif!important;color:var(--sf-ink)!important;}
.slide-face .mm-c .mm-n small {font-size:1.2cqi!important;font-weight:400!important;color:var(--sf-dim)!important;}
.slide-face .mm-c.is-a2 .mm-n {color:var(--sf-accent)!important;}
.slide-face .mm-c.is-bad .mm-n {color:var(--sf-alert)!important;}
.slide-face .mm-track {position:relative!important;height:1.3cqi!important;border-radius:.65cqi!important;background:color-mix(in srgb,var(--sf-line) 55%,transparent)!important;overflow:hidden!important;}
.slide-face .mm-track > i {position:absolute!important;top:0!important;bottom:0!important;left:0!important;border-radius:.65cqi!important;background:#8b96a5!important;}
.slide-face .mm-c.is-a2 .mm-track > i {background:var(--sf-accent)!important;box-shadow:0 0 1.2cqi color-mix(in srgb,var(--sf-accent) 45%,transparent)!important;}
.slide-face .mm-c.is-b2 .mm-track > i {background:var(--sf-alt)!important;}
.slide-face .mm-c.is-bad .mm-track > i {background:var(--sf-alert)!important;left:auto!important;right:0!important;}

/* Face 2: one line, six moves */
.slide-face .mm-mech {display:grid!important;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr)!important;gap:4cqi!important;align-items:stretch!important;}
.slide-face .mm-panel {display:flex!important;flex-direction:column!important;gap:1.2cqi!important;justify-content:center!important;}
.slide-face .mm-ptitle {font:600 1.35cqi/1.2 "IBM Plex Mono",monospace!important;letter-spacing:.1em!important;text-transform:uppercase!important;color:var(--sf-sub)!important;}
.slide-face .mm-moves {display:flex!important;align-items:center!important;gap:.45cqi!important;}
.slide-face .mm-move {flex:none!important;display:grid!important;place-items:center!important;width:5.6cqi!important;height:5.6cqi!important;border-radius:50%!important;border:2px solid var(--sf-accent)!important;background:color-mix(in srgb,var(--sf-accent) 12%,var(--sf-tile))!important;font:600 1.75cqi/1 "IBM Plex Mono",monospace!important;color:var(--sf-ink)!important;}
.slide-face .mm-times {font:1.6cqi "IBM Plex Mono",monospace!important;color:var(--sf-dim)!important;}
.slide-face .mm-result {display:flex!important;align-items:baseline!important;gap:1.4cqi!important;}
.slide-face .mm-result .mm-eq {font:2.4cqi "IBM Plex Mono",monospace!important;color:var(--sf-dim)!important;}
.slide-face .mm-result .mm-big {font:700 9cqi/1 "IBM Plex Sans",sans-serif!important;color:var(--sf-accent)!important;text-shadow:0 0 2.4cqi color-mix(in srgb,var(--sf-accent) 35%,transparent)!important;}
.slide-face .mm-result p {font-size:1.6cqi!important;line-height:1.35!important;color:var(--sf-sub)!important;max-width:24cqi!important;}
.slide-face .mm-notes {font-size:1.55cqi!important;line-height:1.4!important;color:var(--sf-sub)!important;}
.slide-face .mm-notes b {color:var(--sf-ink)!important;}
.slide-face .mm-srows {display:grid!important;grid-template-columns:13cqi minmax(0,1fr)!important;gap:1.1cqi 1.4cqi!important;align-items:center!important;}
.slide-face .mm-srows > span {font-size:1.55cqi!important;line-height:1.25!important;color:var(--sf-sub)!important;}
.slide-face .mm-sbar {position:relative!important;height:4.4cqi!important;}
.slide-face .mm-sbar > i {position:absolute!important;left:0!important;top:0!important;bottom:0!important;border-radius:.6cqi!important;background:#5b6b80!important;}
.slide-face .mm-sbar.is-up > i {background:var(--sf-accent)!important;}
.slide-face .mm-sbar.is-down > i {background:var(--sf-alert)!important;}
.slide-face .mm-sbar > em {position:absolute!important;top:50%!important;transform:translateY(-50%)!important;font:600 1.7cqi "IBM Plex Mono",monospace!important;font-style:normal!important;color:var(--sf-ink)!important;white-space:nowrap!important;}

/* Face 3: the split */
.slide-face .mm-split {display:flex!important;flex-direction:column!important;gap:2.2cqi!important;}
.slide-face .mm-pop {display:grid!important;grid-template-columns:70fr 10fr 20fr 3fr 20fr!important;gap:0!important;align-items:stretch!important;}
.slide-face .mm-seg {padding:1.4cqi 1.4cqi!important;border:2px solid var(--sf-line)!important;background:var(--sf-tile)!important;display:flex!important;flex-direction:column!important;gap:.3cqi!important;min-width:0!important;}
.slide-face .mm-seg b {font:700 4cqi/1 "IBM Plex Sans",sans-serif!important;color:var(--sf-ink)!important;}
.slide-face .mm-seg span {font:600 1.25cqi/1.2 "IBM Plex Mono",monospace!important;letter-spacing:.06em!important;text-transform:uppercase!important;color:var(--sf-sub)!important;}
.slide-face .mm-seg small {font-size:1.35cqi!important;color:var(--sf-dim)!important;}
.slide-face .mm-seg.is-fit {border-color:color-mix(in srgb,var(--sf-accent) 60%,var(--sf-line))!important;background:color-mix(in srgb,var(--sf-accent) 9%,var(--sf-tile))!important;border-radius:1cqi 0 0 1cqi!important;}
.slide-face .mm-seg.is-test {border-radius:0 1cqi 1cqi 0!important;}
.slide-face .mm-seg.is-hold {grid-column:5!important;border-style:dashed!important;border-color:var(--sf-held)!important;background:transparent!important;border-radius:1cqi!important;}
.slide-face .mm-arms {display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr) 30cqi!important;gap:2cqi!important;align-items:stretch!important;}
.slide-face .mm-arm {padding:1.6cqi 1.8cqi!important;border-radius:1cqi!important;border:2px solid var(--sf-accent)!important;background:var(--sf-tile2)!important;display:flex!important;flex-direction:column!important;gap:.5cqi!important;}
.slide-face .mm-arm.is-b2 {border:2px dashed var(--sf-alt)!important;}
.slide-face .mm-arm .mm-tag {font:600 1.15cqi "IBM Plex Mono",monospace!important;letter-spacing:.08em!important;text-transform:uppercase!important;color:var(--sf-accent)!important;}
.slide-face .mm-arm.is-b2 .mm-tag {color:var(--sf-alt)!important;}
.slide-face .mm-arm b {font:600 2.4cqi/1.2 "IBM Plex Sans",sans-serif!important;color:var(--sf-ink)!important;}
.slide-face .mm-arm p {font-size:1.55cqi!important;line-height:1.35!important;color:var(--sf-sub)!important;}
.slide-face .mm-same {border-left:1px solid var(--sf-line)!important;padding-left:2cqi!important;display:flex!important;flex-direction:column!important;justify-content:center!important;gap:.6cqi!important;}
.slide-face .mm-same p {font-size:1.55cqi!important;line-height:1.35!important;color:var(--sf-sub)!important;}
.slide-face .mm-same p b {color:var(--sf-ink)!important;}
.slide-face .mm-flowline {display:grid!important;grid-template-columns:70fr 10fr 20fr 3fr 20fr!important;font:600 1.25cqi "IBM Plex Mono",monospace!important;letter-spacing:.06em!important;text-transform:uppercase!important;color:var(--sf-dim)!important;}
.slide-face .mm-flowline span {border-top:2px solid var(--sf-line)!important;padding-top:.4cqi!important;}
.slide-face .mm-flowline span.is-fit {border-color:var(--sf-accent)!important;color:var(--sf-accent)!important;}
.slide-face .mm-flowline span.is-score {grid-column:3 / 6!important;border-color:var(--sf-ink)!important;color:var(--sf-sub)!important;}

/* Faces 4, 5, 6, 7: dot and bar plots */
.slide-face .mm-panels {display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:2.6cqi!important;}
.slide-face .mm-pl {display:flex!important;flex-direction:column!important;gap:.9cqi!important;}
.slide-face .mm-pl > .mm-ptitle {padding-bottom:.6cqi!important;border-bottom:1px solid var(--sf-line)!important;}
.slide-face .mm-pl > .mm-ptitle small {display:block!important;text-transform:none!important;letter-spacing:0!important;font:1.1cqi "IBM Plex Sans",sans-serif!important;color:var(--sf-dim)!important;margin-top:.2cqi!important;}
.slide-face .mm-row {display:grid!important;grid-template-columns:9.6cqi minmax(0,1fr)!important;gap:.8cqi!important;align-items:center!important;}
.slide-face .mm-row > span {font-size:1.5cqi!important;color:var(--sf-sub)!important;white-space:nowrap!important;}
.slide-face .mm-row.is-a2 > span {color:var(--sf-accent)!important;font-weight:600!important;}
.slide-face .mm-row.is-b2 > span {color:var(--sf-alt)!important;}
.slide-face .mm-axis {position:relative!important;height:5cqi!important;}
.slide-face .mm-axis::before {content:""!important;position:absolute!important;left:0!important;right:0!important;top:50%!important;height:1px!important;background:var(--sf-line)!important;}
.slide-face .mm-axis > .mm-ref {position:absolute!important;top:-.4cqi!important;bottom:-.4cqi!important;width:0!important;border-left:2px dashed var(--sf-warm)!important;}
.slide-face .mm-dot {position:absolute!important;top:50%!important;width:2.1cqi!important;height:2.1cqi!important;margin:-1.05cqi 0 0 -1.05cqi!important;border-radius:50%!important;background:#8b96a5!important;}
.slide-face .mm-dot.is-con {background:transparent!important;border:2px dashed #8b96a5!important;}
.slide-face .mm-dot.is-a2 {background:var(--sf-accent)!important;box-shadow:0 0 1cqi color-mix(in srgb,var(--sf-accent) 60%,transparent)!important;}
.slide-face .mm-dot.is-b2 {background:var(--sf-alt)!important;}
.slide-face .mm-ring {position:absolute!important;top:50%!important;width:1.1cqi!important;height:2.6cqi!important;margin:-1.3cqi 0 0 -.55cqi!important;border-left:2px solid var(--sf-ink)!important;opacity:.55!important;}
.slide-face .mm-val {position:absolute!important;top:50%!important;transform:translate(1.5cqi,-50%)!important;font:600 1.5cqi "IBM Plex Mono",monospace!important;color:var(--sf-ink)!important;white-space:nowrap!important;}
.slide-face .mm-val.is-left {transform:translate(calc(-100% - 1.4cqi),-50%)!important;}
.slide-face .mm-reflabel {font-size:1.15cqi!important;color:var(--sf-warm)!important;}
.slide-face .mm-gap {position:absolute!important;top:15%!important;bottom:15%!important;left:0!important;border-radius:.4cqi!important;background:repeating-linear-gradient(135deg,color-mix(in srgb,var(--sf-alert) 30%,transparent) 0 .5cqi,transparent .5cqi 1.1cqi)!important;border-right:2px solid var(--sf-alert)!important;}
.slide-face .mm-dumb {position:absolute!important;top:50%!important;height:.5cqi!important;margin-top:-.25cqi!important;background:#5b6b80!important;}
.slide-face .mm-hbar {position:absolute!important;top:22%!important;bottom:22%!important;border-radius:.4cqi!important;background:#8b96a5!important;}
.slide-face .mm-hbar.is-a2 {background:var(--sf-accent)!important;}
.slide-face .mm-hbar.is-b2 {background:var(--sf-alt)!important;}
.slide-face .mm-hbar.is-bad.is-a2 {background:var(--sf-alert)!important;box-shadow:0 0 1.2cqi color-mix(in srgb,var(--sf-alert) 45%,transparent)!important;}
.slide-face .mm-hbar.is-bad.is-b2 {background:color-mix(in srgb,var(--sf-alert) 65%,var(--sf-alt))!important;}
.slide-face .mm-zero {position:absolute!important;top:-.6cqi!important;bottom:-.6cqi!important;border-left:2px solid var(--sf-sub)!important;}
.slide-face .mm-gapplot {display:grid!important;grid-template-columns:minmax(0,1fr) 26cqi!important;gap:3.4cqi!important;align-items:center!important;}
.slide-face .mm-gapplot .mm-row {grid-template-columns:11cqi minmax(0,1fr)!important;}
.slide-face .mm-gapplot .mm-axis {height:6.2cqi!important;}
.slide-face .mm-ticks {display:grid!important;grid-template-columns:11cqi minmax(0,1fr)!important;gap:.8cqi!important;}
.slide-face .mm-ticks > div {position:relative!important;height:2cqi!important;border-top:1px solid var(--sf-line)!important;}
.slide-face .mm-ticks em {position:absolute!important;top:.4cqi!important;transform:translateX(-50%)!important;white-space:nowrap!important;font:1.3cqi "IBM Plex Mono",monospace!important;font-style:normal!important;color:var(--sf-dim)!important;}
.slide-face .mm-side {display:flex!important;flex-direction:column!important;gap:1.6cqi!important;}
.slide-face .mm-side .mm-bignum {font:700 5.6cqi/1 "IBM Plex Sans",sans-serif!important;color:var(--sf-ink)!important;}
.slide-face .mm-side .mm-bignum.is-bad {color:var(--sf-alert)!important;}
.slide-face .mm-side p {font-size:1.55cqi!important;line-height:1.4!important;color:var(--sf-sub)!important;}
.slide-face .mm-side p b {color:var(--sf-ink)!important;}
.slide-face .mm-days {display:grid!important;grid-template-columns:minmax(0,.8fr) minmax(0,.8fr) minmax(0,1.6fr)!important;gap:3cqi!important;}
.slide-face .mm-days .mm-row {grid-template-columns:7cqi minmax(0,1fr)!important;}
.slide-face .mm-days .mm-pl.is-bad > .mm-ptitle {color:var(--sf-alert)!important;border-color:color-mix(in srgb,var(--sf-alert) 55%,var(--sf-line))!important;}
.slide-face .mm-keys {display:flex!important;flex-wrap:wrap!important;gap:.4cqi 2.2cqi!important;font-size:1.35cqi!important;color:var(--sf-sub)!important;}
.slide-face .mm-keys .mm-sw {width:1.2cqi!important;height:1.2cqi!important;}
.slide-face .mm-keys .mm-tick {display:inline-block!important;width:0!important;height:1.4cqi!important;border-left:2px solid var(--sf-ink)!important;opacity:.6!important;margin:0 .6cqi -.25cqi .3cqi!important;}
.slide-face .mm-lim {display:grid!important;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr)!important;gap:5cqi!important;align-items:center!important;}
.slide-face .mm-lim .mm-row {grid-template-columns:5.4cqi minmax(0,1fr)!important;}
.slide-face .mm-lim .mm-axis {height:9cqi!important;}
.slide-face .mm-wall {position:absolute!important;right:0!important;top:-1cqi!important;bottom:-1cqi!important;border-right:3px solid var(--sf-alert)!important;}
.slide-face .mm-wall-l {font:600 1.3cqi "IBM Plex Mono",monospace!important;color:var(--sf-alert)!important;text-align:right!important;letter-spacing:.06em!important;text-transform:uppercase!important;}
.slide-face .mm-note {font-size:1.55cqi!important;line-height:1.4!important;color:var(--sf-sub)!important;}
.slide-face .mm-note b {color:var(--sf-ink)!important;}

/* Face 8: timeline */
.slide-face .mm-time {display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:0 3cqi!important;position:relative!important;}
.slide-face .mm-time::before {content:""!important;position:absolute!important;left:1cqi!important;right:1cqi!important;top:1.1cqi!important;height:3px!important;background:linear-gradient(90deg,var(--sf-accent),var(--sf-alt))!important;opacity:.7!important;}
.slide-face .mm-stop {position:relative!important;display:flex!important;flex-direction:column!important;gap:.7cqi!important;padding-top:3.4cqi!important;}
.slide-face .mm-stop::before {content:""!important;position:absolute!important;left:0!important;top:0!important;width:2.2cqi!important;height:2.2cqi!important;border-radius:50%!important;background:var(--sf-tile)!important;border:3px solid var(--sf-alt)!important;box-sizing:border-box!important;}
.slide-face .mm-stop.is-here::before {background:var(--sf-accent)!important;border-color:var(--sf-accent)!important;box-shadow:0 0 1.4cqi color-mix(in srgb,var(--sf-accent) 60%,transparent)!important;}
.slide-face .mm-stop .mm-date {font:600 1.45cqi "IBM Plex Mono",monospace!important;color:var(--sf-sub)!important;letter-spacing:.06em!important;}
.slide-face .mm-stop b {font:600 2.5cqi/1.2 "IBM Plex Sans",sans-serif!important;color:var(--sf-ink)!important;}
.slide-face .mm-stop.is-here b {color:var(--sf-accent)!important;}
.slide-face .mm-stop p {font-size:1.6cqi!important;line-height:1.4!important;color:var(--sf-sub)!important;}
.slide-face .mm-notrun {display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:2cqi!important;margin-top:3cqi!important;}
.slide-face .mm-notrun > div {border:2px dashed var(--sf-held)!important;border-radius:1cqi!important;padding:1.4cqi 1.6cqi!important;}
.slide-face .mm-notrun .mm-tag {font:600 1.1cqi "IBM Plex Mono",monospace!important;letter-spacing:.08em!important;text-transform:uppercase!important;color:var(--sf-dim)!important;}
.slide-face .mm-notrun p {font-size:1.55cqi!important;line-height:1.35!important;color:var(--sf-sub)!important;margin-top:.3cqi!important;}

@container (max-width: 719.98px) {
  .slide-face .mm-matrix {grid-template-columns:repeat(3,minmax(0,1fr))!important;column-gap:12px!important;}
  .slide-face .mm-matrix > .mm-h.is-corner {display:none!important;}
  .slide-face .mm-matrix > .mm-h {font-size:11px!important;padding-bottom:6px!important;}
  .slide-face .mm-matrix > .mm-f {grid-column:1 / -1!important;border-bottom:0!important;padding:12px 0 4px!important;}
  .slide-face .mm-matrix > .mm-f b {font-size:15px!important;}
  .slide-face .mm-matrix > .mm-f small {font-size:12px!important;}
  .slide-face .mm-matrix > .mm-c {padding:4px 0 10px!important;gap:5px!important;}
  .slide-face .mm-c .mm-n {font-size:20px!important;}
  .slide-face .mm-c .mm-n small {font-size:11px!important;}
  .slide-face .mm-track {height:8px!important;}
  .slide-face :is(.mm-mech,.mm-gapplot,.mm-lim) {grid-template-columns:1fr!important;gap:22px!important;}
  .slide-face .mm-ptitle {font-size:12px!important;}
  .slide-face .mm-move {width:34px!important;height:34px!important;font-size:12px!important;}
  .slide-face .mm-moves {gap:3px!important;flex-wrap:wrap!important;}
  .slide-face .mm-times {font-size:13px!important;}
  .slide-face .mm-result .mm-eq {font-size:18px!important;}
  .slide-face .mm-result .mm-big {font-size:44px!important;}
  .slide-face .mm-result p,.slide-face .mm-notes,.slide-face .mm-arm p,.slide-face .mm-same p,.slide-face .mm-side p,.slide-face .mm-note,.slide-face .mm-stop p,.slide-face .mm-notrun p {font-size:14px!important;max-width:none!important;}
  .slide-face .mm-srows {grid-template-columns:96px minmax(0,1fr)!important;gap:10px!important;}
  .slide-face .mm-srows > span {font-size:13px!important;}
  .slide-face .mm-sbar {height:24px!important;}
  .slide-face :is(.mm-sbar > em,.mm-val) {font-size:12px!important;}
  .slide-face .mm-pop {grid-template-columns:56fr 20fr 24fr!important;row-gap:8px!important;}
  .slide-face .mm-val {transform:translate(10px,-50%)!important;}
  .slide-face .mm-val.is-left {transform:translate(calc(-100% - 10px),-50%)!important;}
  .slide-face .mm-seg {padding:6px!important;}
  .slide-face .mm-seg.is-hold {grid-column:1 / -1!important;}
  .slide-face .mm-seg b {font-size:18px!important;}
  .slide-face .mm-seg span,.slide-face .mm-seg small {font-size:11px!important;}
  .slide-face .mm-flowline {display:none!important;}
  .slide-face .mm-arms {grid-template-columns:1fr!important;gap:12px!important;}
  .slide-face .mm-arm .mm-tag,.slide-face .mm-notrun .mm-tag {font-size:11px!important;}
  .slide-face .mm-arm b,.slide-face .mm-stop b {font-size:16px!important;}
  .slide-face .mm-same {border-left:0!important;padding-left:0!important;}
  .slide-face :is(.mm-panels,.mm-days) {grid-template-columns:1fr!important;gap:20px!important;}
  .slide-face .mm-pl > .mm-ptitle small {font-size:12px!important;}
  .slide-face .mm-row,.slide-face .mm-days .mm-row,.slide-face .mm-lim .mm-row,.slide-face .mm-gapplot .mm-row,.slide-face .mm-ticks {grid-template-columns:76px minmax(0,1fr)!important;gap:8px!important;}
  .slide-face .mm-row > span {font-size:13px!important;}
  .slide-face .mm-lim .mm-row {grid-template-columns:36px minmax(0,1fr)!important;}
  .slide-face .mm-axis,.slide-face .mm-gapplot .mm-axis,.slide-face .mm-lim .mm-axis {height:26px!important;}
  .slide-face .mm-dot {width:12px!important;height:12px!important;margin:-6px 0 0 -6px!important;}
  .slide-face .mm-ring {height:18px!important;margin-top:-9px!important;}
  .slide-face .mm-ticks em {font-size:11px!important;}
  .slide-face .mm-ticks > div {height:16px!important;}
  .slide-face .mm-reflabel,.slide-face .mm-wall-l,.slide-face .mm-keys {font-size:12px!important;}
  .slide-face .mm-keys .mm-sw {width:11px!important;height:11px!important;}
  .slide-face .mm-keys .mm-tick {height:12px!important;}
  .slide-face .mm-side .mm-bignum {font-size:34px!important;}
  .slide-face .mm-time {grid-template-columns:1fr!important;gap:18px!important;}
  .slide-face .mm-time::before {display:none!important;}
  .slide-face .mm-stop {padding:0 0 0 28px!important;}
  .slide-face .mm-stop::before {width:16px!important;height:16px!important;top:2px!important;}
  .slide-face .mm-stop .mm-date {font-size:12px!important;}
  .slide-face .mm-notrun {grid-template-columns:1fr!important;gap:10px!important;}
}

/* Chapter figures: page theme variables, fixed px sizes */
.mm-legend {display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:var(--muted);margin:4px 0 10px;}
.mm-hold {display:inline-block;width:0;height:13px;border-left:2px solid var(--text);opacity:.7;margin:0 6px -2px 4px;}
.mm-cfig {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 36px;}
.mm-cfig .mm-cp h4 {margin:0 0 8px;font:600 12px/1.3 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--muted);}
.mm-crow {display:grid;grid-template-columns:96px minmax(0,1fr) 124px;gap:10px;align-items:center;margin:5px 0;font-size:13px;color:var(--muted);}
.mm-crow > b {font:600 13px var(--mono);color:var(--bright);text-align:right;white-space:nowrap;}
.mm-ctrack {position:relative;height:16px;background:color-mix(in srgb,var(--border) 45%,transparent);border-radius:4px;}
.mm-ctrack > i {position:absolute;top:0;bottom:0;border-radius:4px;background:#8b96a5;}
.mm-ctrack > i.is-a2 {background:var(--accent);}
.mm-ctrack > i.is-b2 {background:var(--secondary);}
.mm-ctrack > i.is-con {background:transparent;border:2px dashed #8b96a5;box-sizing:border-box;}
.mm-ctrack > i.is-bad {background:var(--red);}
.mm-ctrack > s {position:absolute;top:-4px;bottom:-4px;width:0;border-left:2px solid var(--text);opacity:.75;text-decoration:none;}
.mm-ctrack > u {position:absolute;top:-5px;bottom:-5px;width:0;border-left:2px solid var(--muted);text-decoration:none;}
@media (max-width: 760px) {.mm-cfig {grid-template-columns:1fr;} .mm-crow {grid-template-columns:64px minmax(0,1fr) 104px;gap:8px;} .mm-crow > b {font-size:12px;}}
.mm-wex {font-size:14px;}
</style>
<p class="slide-eyebrow">Fitting on multiplicative memory · the answer</p>
<p class="slide-title">Fitting on pass/fail halves FSRS-6's error on these players, but long-lived lines still come due about 45 days early.</p>
<div class="slide-main">
<div class="mm-matrix" role="img" aria-label="Matrix of the default weights, arm A2 trained on pass/fail and arm B2 trained on the hidden chance, on test clients. RMSE against the hidden chance: 27.7, 14.1 and 13.8 percentage points. Calibration RMSE: 19.2, 2.6 and 2.1 points. Log-loss: 0.723, 0.562 and 0.560. Median days error on lines whose true time is 30 days or more: minus 38.6, minus 47.0 and minus 45.0 days.">
<p class="mm-h is-corner">Test clients · lower is better</p><p class="mm-h">FSRS-6 defaults</p><p class="mm-h is-a2">A2 · fit on pass/fail</p><p class="mm-h is-b2">B2 · fit on hidden chance</p>
<div class="mm-f"><b>Error against the hidden chance</b><small>RMSE, percentage points</small></div>
<div class="mm-c"><p class="mm-n">27.7<small> pp</small></p><div class="mm-track"><i style="width:92.3%"></i></div></div>
<div class="mm-c is-a2"><p class="mm-n">14.1<small> pp</small></p><div class="mm-track"><i style="width:47%"></i></div></div>
<div class="mm-c is-b2"><p class="mm-n">13.8<small> pp</small></p><div class="mm-track"><i style="width:46%"></i></div></div>
<div class="mm-f"><b>Calibration error</b><small>calibration RMSE, percentage points</small></div>
<div class="mm-c"><p class="mm-n">19.2<small> pp</small></p><div class="mm-track"><i style="width:96%"></i></div></div>
<div class="mm-c is-a2"><p class="mm-n">2.6<small> pp</small></p><div class="mm-track"><i style="width:13%"></i></div></div>
<div class="mm-c is-b2"><p class="mm-n">2.1<small> pp</small></p><div class="mm-track"><i style="width:10.5%"></i></div></div>
<div class="mm-f"><b>Log-loss</b><small>nats per review</small></div>
<div class="mm-c"><p class="mm-n">0.723</p><div class="mm-track"><i style="width:96.4%"></i></div></div>
<div class="mm-c is-a2"><p class="mm-n">0.562</p><div class="mm-track"><i style="width:74.9%"></i></div></div>
<div class="mm-c is-b2"><p class="mm-n">0.560</p><div class="mm-track"><i style="width:74.7%"></i></div></div>
<div class="mm-f"><b>Days error, long-lived lines</b><small>median, true time 30 days or more; negative is early</small></div>
<div class="mm-c is-bad"><p class="mm-n">−38.6<small> d</small></p><div class="mm-track"><i style="width:77.2%"></i></div></div>
<div class="mm-c is-bad is-a2"><p class="mm-n">−47.0<small> d</small></p><div class="mm-track"><i style="width:94%"></i></div></div>
<div class="mm-c is-bad is-b2"><p class="mm-n">−45.0<small> d</small></p><div class="mm-track"><i style="width:90%"></i></div></div>
</div>
</div>
<p class="slide-scope">60 synthetic test clients · multiplicative hidden memory · one fit per arm, B2 not converged · not measured on human players</p>
<!-- /slide -->

## Does fitting FSRS-6 still pay off when memory is not FSRS?

<p class="bs-lead">Yes for prediction on these synthetic players: fitting on pass/fail halves the error against the hidden chance, and fitting on the hidden chance itself adds only 0.3 pp; both fits, however, make long-lived lines come due early.</p>

The app schedules lines with FSRS-6, a memory model with 21 weights; [How FSRS models memory](fsrs-memory.html) explains them. This study ran on 2026-11-13. It used simulated players, called *synthetic clients*, whose hidden memory is deliberately not FSRS. The study asked two questions:

1. Do FSRS-6 weights fitted on pass/fail still beat the default weights, in percentage points and in days?
2. How much closer do the weights get when they are fitted on the *hidden chance* instead of pass/fail? The hidden chance is the simulator's true chance of a *clean session*, a session in which every move is right. Real players supply only pass or fail, so this second fit is a diagnostic. It shows how much better labels could help.

<figure id="fig-answer">

<div class="scroll" role="region" aria-label="Answer table; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:560px">

| Test clients | FSRS-6 defaults | A2 · fit on pass/fail | B2 · fit on hidden chance |
|---|---:|---:|---:|
| RMSE against the hidden chance | 27.7 pp | 14.1 pp | 13.8 pp |
| Calibration RMSE | 19.2 pp | 2.6 pp | 2.1 pp |
| Log-loss | 0.723 | 0.562 | 0.560 |
| Median days error, true time 30 days or more | −38.6 d | −47.0 d | −45.0 d |

</div>
</div>

<figcaption><strong>Figure 1.</strong> The answer on 60 synthetic test clients. Source: <a href="study-multiplicative-memory-record.html#results">the experiment's Results</a>; every number and its source is in the <a href="study-multiplicative-memory-record.html#results-predicting-pass-and-the-hidden-chance">experiment record</a>.</figcaption>
</figure>

[Figure 1](#fig-answer) gives both answers. First, fitting pays off. A2 halves the error against the hidden chance (27.7 to 14.1 pp) and removes most of the calibration error (19.2 to 2.6 pp). Second, better labels help little: B2 ends 0.3 pp closer to the truth than A2. The last row of the table shows the limit of both fits. On lines whose true time is 30 days or more, both fitted models expect the player to forget weeks too soon, by a median of 45 to 47 days. The defaults are also early on these lines, but by less.

Every number on this page is synthetic. The players, their memory and the hidden chance come from a simulator; nothing on this page was measured on people. The [experiment record](study-multiplicative-memory-record.html#page-figures-and-number-sources) lists each number with its source.

</section>

<section class="card" id="memory">

<!-- slide -->
<p class="slide-eyebrow">The players' hidden memory</p>
<p class="slide-title">A line passes only if every move is recalled, so six moves at 90% each give a clean session 53% of the time.</p>
<div class="slide-main">
<div class="mm-mech">
<div class="mm-panel" role="img" aria-label="Six moves, each recalled with chance 0.9, multiply to a 53 percent chance of a clean session.">
<p class="mm-ptitle">One 6-move line, reviewed on time</p>
<div class="mm-moves"><span class="mm-move">0.9</span><span class="mm-times">×</span><span class="mm-move">0.9</span><span class="mm-times">×</span><span class="mm-move">0.9</span><span class="mm-times">×</span><span class="mm-move">0.9</span><span class="mm-times">×</span><span class="mm-move">0.9</span><span class="mm-times">×</span><span class="mm-move">0.9</span></div>
<div class="mm-result"><span class="mm-eq">=</span><span class="mm-big">53%</span><p>chance of a clean session: every move right, the pass rule of this study</p></div>
<p class="mm-notes"><b>FSRS-6 sees one card per line</b>, with one recall curve; the hidden memory forgets move by move.</p>
</div>
<div class="mm-panel" role="img" aria-label="Stability of a line with S of 4 days: a clean on-time review raises it to 11.3 days, a factor of 2.83 whatever the grade; a mistake drops it to 1.2 days.">
<p class="mm-ptitle">What one review does to stability S</p>
<div class="mm-srows">
<span>Before the review</span><div class="mm-sbar"><i style="width:35.4%"></i><em style="left:37%">S = 4 d</em></div>
<span>Clean review, any grade</span><div class="mm-sbar is-up"><i style="width:100%"></i><em style="left:auto;right:1.2cqi;color:#0d1117">11.3 d · ×2.83</em></div>
<span>One mistake</span><div class="mm-sbar is-down"><i style="width:10.6%"></i><em style="left:12.5%">1.2 d · ×0.30</em></div>
</div>
<p class="mm-notes"><b>Growth depends only on recall R</b>, not on Hard, Good or Easy, the line's history or its strength.</p>
</div>
</div>
</div>
<p class="slide-scope">Multiplicative memory of the 2026-11-13 study, removed from the code on 2026-11-16 · worked example from the package's update functions, not a simulation run</p>
<!-- /slide -->

## The players recall each move separately, and a clean session needs every move

<p class="bs-lead">The simulated players hold one memory per line but recall it move by move, so a clean session gets much harder as lines get longer; FSRS-6 instead treats the whole line as one card with a single recall curve.</p>

The study ran on 300 simulated players, called synthetic clients. [Synthetic players](synthetic-clients.html) explains how they play. Each client has a hidden memory of every line. In this study, that memory followed the **multiplicative** model. The code no longer contains this model: it was removed on 2026-11-16 and replaced by FSRS-style hidden memory.

**Recall of one move.** After $t$ days, each move of a line with stability $S$ is recalled with chance

$$R(t, S) = \left(1 + F\,\frac{t}{S}\right)^{-C}, \qquad F = 0.9^{-1/C} - 1,$$

so $R = 0.9$ when $t = S$. $C$ is the client's own decay power.

**A clean session.** A session passes only when all $M$ moves of the line are right, so its hidden chance is $p_\text{clean} = R^M$. This was the pass rule before 2026-11-16; [Grading a review](session-grading.html) explains the rule that replaced it.

**Stability.** A first exposure sets $S$ to 1 day. A clean session multiplies $S$ by $1 + 1.5\,e^{2(1-R)}$; the factor is 2.83 at $R = 0.9$ and 5.08 at $R = 0.5$. A session with a mistake sets $S$ to $\min(S, \max(1\text{ day}, 0.3\,S))$.

<figure id="fig-worked-review">

<div class="scroll mm-wex" role="region" aria-label="Worked review table; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:520px">

| One review of a 6-move line | Per-move R | Clean-session chance | New stability |
|---|---:|---:|---:|
| On time ($t = 4$, $S = 4$ days), clean, any grade | 0.900 | 53% | 11.3 d (×2.83) |
| Late ($t = 8$), clean | 0.825 | 32% | 12.5 d (×3.13) |
| On time, one mistake | 0.900 | 53% | 1.2 d (×0.30) |
| Strong line, $S = 40$ days, on time, clean | 0.900 | 53% | 113.3 d (×2.83) |

</div>
</div>

<figcaption><strong>Figure 2.</strong> One review under multiplicative memory, for a balanced client ($C = 0.5$). The values were computed with the package's own update functions on 2026-11-16; they are not taken from a simulation run. Source: <a href="synthetic-clients-record.html#worked-example-one-review-under-both-rules">synthetic-clients record, worked example</a>.</figcaption>
</figure>

[Figure 2](#fig-worked-review) shows the two features that matter for the 2026-11-13 study. First, even a perfectly timed review of a 6-move line is clean only 53% of the time. All six moves must be recalled, each with chance 0.900 (90%). Second, every clean on-time review grows stability by the same factor, ×2.83. The factor does not depend on the grade or on how strong the line already is.

FSRS-6 cannot represent either feature exactly. It gives the whole line one recall curve, and its stability growth depends on grade, difficulty and current stability. A fitted FSRS-6 model can only approximate this memory, so the study has no "true weights" to recover. In other words, there is no oracle.

</section>

<section class="card" id="arms">

<!-- slide -->
<p class="slide-eyebrow">The two arms and the split</p>
<p class="slide-title">Both fits learn from the same 210 players; they differ only in what they are asked to predict.</p>
<div class="slide-main">
<div class="mm-split">
<div class="mm-pop" role="img" aria-label="300 clients split into 210 fit clients, 30 validation clients and 60 test clients, plus 60 new hold-out clients generated separately.">
<div class="mm-seg is-fit"><span>Fit clients</span><b>210</b><small>71,751 tested reviews</small></div>
<div class="mm-seg"><span>Val.</span><b>30</b><small>8,836</small></div>
<div class="mm-seg is-test"><span>Test</span><b>60</b><small>20,503 reviews</small></div>
<div class="mm-seg is-hold"><span>Hold-out</span><b>60</b><small>new clients · 20,269</small></div>
</div>
<div class="mm-flowline"><span class="is-fit">fit both arms on these</span><span></span><span class="is-score">score every model on these</span></div>
<div class="mm-arms">
<div class="mm-arm"><p class="mm-tag">Arm A2</p><b>Pass or fail of each session</b><p>Loss: log-loss. The only target real players can supply.</p></div>
<div class="mm-arm is-b2"><p class="mm-tag">Arm B2 · diagnostic</p><b>Hidden chance <code>p_clean</code></b><p>Loss: mean squared error. Exists only in the simulator.</p></div>
<div class="mm-same"><p><b>Same for both:</b> L-BFGS-B, started at the default weights, at most 300 iterations.</p><p><b>Each returns</b> one global set of 21 FSRS-6 weights.</p></div>
</div>
</div>
</div>
<p class="slide-scope">Split by player type with seed 7 · hold-out clients from seed 20261112 · no per-player fine-tuning · baselines: default weights and a constant 58.1%</p>
<!-- /slide -->

## The two fits differ only in their target

<p class="bs-lead">Any difference between A2 and B2 is the effect of better labels, because the two fits share data, split, optimizer and starting point and differ only in the target and its loss.</p>

The 300 clients belong to three player types: balanced, blitzer and diligent. Together they produced 131,981 sessions, of which 101,090 were tested reviews. A split within each player type, with seed 7, gave 210 *fit clients*, 30 validation clients and 60 test clients. The fit clients' reviews train the weights. A separate run generated 60 new *hold-out* clients with seed 20261112. This second population is only scored.

<figure id="fig-arms-flow">
<div class="bs-flow" role="img" aria-label="210 fit clients feed two fits: A2 on pass or fail with log-loss, and B2 on the hidden chance with mean squared error. Both fits and the two baselines are then scored on 60 test clients and 60 hold-out clients.">
<div class="bs-node bs-teal"><span class="bs-label">Fit clients</span><b>210 players</b><small>71,751 tested reviews; validation 30 players, 8,836 reviews.</small></div>
<div class="bs-arrow"><span>fit</span></div>
<div class="bs-node bs-violet"><span class="bs-label">Two arms</span><b>A2 and B2</b><small>A2: pass or fail, log-loss. B2: hidden <code>p_clean</code>, mean squared error. Both: L-BFGS-B from the defaults, at most 300 iterations.</small></div>
<div class="bs-arrow"><span>score</span></div>
<div class="bs-node bs-orange"><span class="bs-label">Unseen players</span><b>Test and hold-out</b><small>60 test clients, 20,503 reviews; 60 hold-out clients, 20,269 reviews.</small></div>
</div>
<figcaption><strong>Figure 3.</strong> How the arms were fitted and scored. Drawn in this page from the <a href="study-multiplicative-memory-record.html#protocol-from-the-plan-fixed-before-the-run">experiment protocol</a> and its <a href="study-multiplicative-memory-record.html#inputs-code-and-environment">inputs</a>.</figcaption>
</figure>

[Figure 3](#fig-arms-flow) shows that no test or hold-out player trains the weights. The study calls each fit an *arm*: one training variant that the experiment compares. Both arms used the same optimizer: L-BFGS-B within the FSRS-6 bounds, started at the default weights and limited to 300 iterations. Each arm returns one global set of 21 weights for all players. Per-player fine-tuning was switched off.

- **A2** predicts pass or fail of each session and minimises log-loss.
- **B2** predicts the hidden chance of a clean session, $p_\text{clean}$, and minimises mean squared error. Real players have no $p_\text{clean}$, so B2 is a diagnostic, not a candidate for the app.

The study also scores two baselines: the FSRS-6 default weights, and a constant that always predicts the fit clients' pass rate of 58.1%.

The study uses the metrics of [Fitting FSRS weights](fsrs-training.html): log-loss, calibration RMSE, RMSE against the hidden chance, and the days metric. Calibration RMSE is the gap between predicted and observed pass rates across 20 probability bins. This study used the clean-session days metric: the predicted minus the true days until the chance of a clean session falls to 90%. A negative error means the review comes early. These days errors are not comparable with those under the later pass-chance definition.

</section>

<section class="card" id="prediction">

<!-- slide -->
<p class="slide-eyebrow">Predicting pass and the hidden chance</p>
<p class="slide-title">Both fits pull predictions down to the observed pass rate and halve the error against the hidden chance.</p>
<div class="slide-main">
<div class="mm-panels">
<div class="mm-pl" role="img" aria-label="Log-loss, test clients: constant 0.680, defaults 0.723, A2 0.562, B2 0.560.">
<p class="mm-ptitle">Log-loss<small>nats per review</small></p>
<div class="mm-row"><span>Constant</span><div class="mm-axis"><i class="mm-dot is-con" style="left:72%"></i><i class="mm-ring" style="left:72.4%"></i><b class="mm-val is-left" style="left:72%">0.680</b></div></div>
<div class="mm-row"><span>Defaults</span><div class="mm-axis"><i class="mm-dot" style="left:89.2%"></i><i class="mm-ring" style="left:94%"></i><b class="mm-val is-left" style="left:89.2%">0.723</b></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-dot is-a2" style="left:24.8%"></i><i class="mm-ring" style="left:28%"></i><b class="mm-val" style="left:28%">0.562</b></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-dot is-b2" style="left:24%"></i><i class="mm-ring" style="left:27.2%"></i><b class="mm-val" style="left:27.2%">0.560</b></div></div>
</div>
<div class="mm-pl" role="img" aria-label="Calibration RMSE, test clients: constant 0.0, defaults 19.2, A2 2.6, B2 2.1 percentage points.">
<p class="mm-ptitle">Calibration RMSE<small>percentage points</small></p>
<div class="mm-row"><span>Constant</span><div class="mm-axis"><i class="mm-dot is-con" style="left:0%"></i><i class="mm-ring" style="left:1.5%"></i><b class="mm-val" style="left:1.5%">0.0</b></div></div>
<div class="mm-row"><span>Defaults</span><div class="mm-axis"><i class="mm-dot" style="left:96%"></i><i class="mm-ring" style="left:97.5%"></i><b class="mm-val is-left" style="left:96%">19.2</b></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-dot is-a2" style="left:13%"></i><i class="mm-ring" style="left:15.5%"></i><b class="mm-val" style="left:15.5%">2.6</b></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-dot is-b2" style="left:10.5%"></i><i class="mm-ring" style="left:13%"></i><b class="mm-val" style="left:13%">2.1</b></div></div>
</div>
<div class="mm-pl" role="img" aria-label="RMSE against the hidden chance, test clients: constant 27.0, defaults 27.7, A2 14.1, B2 13.8 percentage points.">
<p class="mm-ptitle">Error against hidden chance<small>RMSE, percentage points</small></p>
<div class="mm-row"><span>Constant</span><div class="mm-axis"><i class="mm-dot is-con" style="left:90%"></i><i class="mm-ring" style="left:88.67%"></i><b class="mm-val is-left" style="left:88.67%">27.0</b></div></div>
<div class="mm-row"><span>Defaults</span><div class="mm-axis"><i class="mm-dot" style="left:92.33%"></i><i class="mm-ring" style="left:92.33%"></i><b class="mm-val is-left" style="left:92.33%">27.7</b></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-dot is-a2" style="left:47%"></i><i class="mm-ring" style="left:46%"></i><b class="mm-val" style="left:47%">14.1</b></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-dot is-b2" style="left:46%"></i><i class="mm-ring" style="left:45%"></i><b class="mm-val" style="left:46%">13.8</b></div></div>
</div>
<div class="mm-pl" role="img" aria-label="Mean prediction, test clients, against the observed pass rate of 58.2 percent: constant 58.1, defaults 76.9, A2 58.6, B2 58.5 percent.">
<p class="mm-ptitle">Mean prediction<small>observed pass rate 58.2%, dashed</small></p>
<div class="mm-row"><span>Constant</span><div class="mm-axis"><i class="mm-ref" style="left:27.33%"></i><i class="mm-dot is-con" style="left:27%"></i><b class="mm-val" style="left:27%">58.1%</b></div></div>
<div class="mm-row"><span>Defaults</span><div class="mm-axis"><i class="mm-ref" style="left:27.33%"></i><i class="mm-dot" style="left:89.67%"></i><b class="mm-val is-left" style="left:89.67%">76.9%</b></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-ref" style="left:27.33%"></i><i class="mm-dot is-a2" style="left:28.67%"></i><b class="mm-val" style="left:28.67%">58.6%</b></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-ref" style="left:27.33%"></i><i class="mm-dot is-b2" style="left:28.33%"></i><b class="mm-val" style="left:28.33%">58.5%</b></div></div>
</div>
</div>
<p class="mm-keys"><span><span class="mm-sw mm-k-a2"></span>A2 · pass/fail</span><span><span class="mm-sw mm-k-b2"></span>B2 · hidden chance</span><span><span class="mm-sw mm-k-def"></span>defaults</span><span><span class="mm-sw mm-k-con"></span>constant</span><span><span class="mm-tick"></span>hold-out clients</span><span>dots: test clients · each panel on its own linear scale</span></p>
</div>
<p class="slide-scope">60 synthetic test clients, 20,503 reviews · hold-out marks: 60 new clients, 20,269 reviews · multiplicative hidden memory</p>
<!-- /slide -->

## Fitting fixes calibration and halves the error against the truth

<p class="bs-lead">Both fits correct the default weights, which expect 76.9% of test reviews to pass where 58.2% do, and halve the error against the hidden chance on test and hold-out clients alike.</p>

<figure id="fig-prediction">
<p class="mm-legend"><span><span class="mm-sw mm-k-con"></span>constant 58.1%</span><span><span class="mm-sw mm-k-def"></span>FSRS-6 defaults</span><span><span class="mm-sw mm-k-a2"></span>A2 · pass/fail</span><span><span class="mm-sw mm-k-b2"></span>B2 · hidden chance</span><span><span class="mm-hold"></span>hold-out clients</span><span>bars: test clients</span></p>
<div class="mm-cfig" role="img" aria-label="Four bar charts. Calibration RMSE in percentage points, test then hold-out: constant 0.0 and 0.3, defaults 19.2 and 19.5, A2 2.6 and 3.1, B2 2.1 and 2.6. RMSE against the hidden chance: constant 27.0 and 26.6, defaults 27.7 and 27.7, A2 14.1 and 13.8, B2 13.8 and 13.5. Log-loss: constant 0.680 and 0.681, defaults 0.723 and 0.735, A2 0.562 and 0.570, B2 0.560 and 0.568. Mean prediction: constant 58.1 and 58.1, defaults 76.9 and 76.9, A2 58.6 and 58.4, B2 58.5 and 58.3 percent.">
<div class="mm-cp"><h4>Calibration RMSE, pp</h4>
<div class="mm-crow"><span>Constant</span><div class="mm-ctrack"><i class="is-con" style="left:0;width:1%"></i><s style="left:1.5%"></s></div><b>0.0 · 0.3</b></div>
<div class="mm-crow"><span>Defaults</span><div class="mm-ctrack"><i style="left:0;width:96%"></i><s style="left:97.5%"></s></div><b>19.2 · 19.5</b></div>
<div class="mm-crow"><span>A2</span><div class="mm-ctrack"><i class="is-a2" style="left:0;width:13%"></i><s style="left:15.5%"></s></div><b>2.6 · 3.1</b></div>
<div class="mm-crow"><span>B2</span><div class="mm-ctrack"><i class="is-b2" style="left:0;width:10.5%"></i><s style="left:13%"></s></div><b>2.1 · 2.6</b></div>
</div>
<div class="mm-cp"><h4>RMSE against the hidden chance, pp</h4>
<div class="mm-crow"><span>Constant</span><div class="mm-ctrack"><i class="is-con" style="left:0;width:90%"></i><s style="left:88.67%"></s></div><b>27.0 · 26.6</b></div>
<div class="mm-crow"><span>Defaults</span><div class="mm-ctrack"><i style="left:0;width:92.33%"></i><s style="left:92.33%"></s></div><b>27.7 · 27.7</b></div>
<div class="mm-crow"><span>A2</span><div class="mm-ctrack"><i class="is-a2" style="left:0;width:47%"></i><s style="left:46%"></s></div><b>14.1 · 13.8</b></div>
<div class="mm-crow"><span>B2</span><div class="mm-ctrack"><i class="is-b2" style="left:0;width:46%"></i><s style="left:45%"></s></div><b>13.8 · 13.5</b></div>
</div>
<div class="mm-cp"><h4>Log-loss, nats per review</h4>
<div class="mm-crow"><span>Constant</span><div class="mm-ctrack"><i class="is-con" style="left:0;width:85%"></i><s style="left:85.13%"></s></div><b>0.680 · 0.681</b></div>
<div class="mm-crow"><span>Defaults</span><div class="mm-ctrack"><i style="left:0;width:90.38%"></i><s style="left:91.88%"></s></div><b>0.723 · 0.735</b></div>
<div class="mm-crow"><span>A2</span><div class="mm-ctrack"><i class="is-a2" style="left:0;width:70.25%"></i><s style="left:71.25%"></s></div><b>0.562 · 0.570</b></div>
<div class="mm-crow"><span>B2</span><div class="mm-ctrack"><i class="is-b2" style="left:0;width:70%"></i><s style="left:71%"></s></div><b>0.560 · 0.568</b></div>
</div>
<div class="mm-cp"><h4>Mean prediction, % (observed 58.2% test, 57.9% hold-out)</h4>
<div class="mm-crow"><span>Constant</span><div class="mm-ctrack"><u style="left:72.75%"></u><i class="is-con" style="left:0;width:72.63%"></i><s style="left:72.63%"></s></div><b>58.1 · 58.1</b></div>
<div class="mm-crow"><span>Defaults</span><div class="mm-ctrack"><u style="left:72.75%"></u><i style="left:0;width:96.13%"></i><s style="left:96.13%"></s></div><b>76.9 · 76.9</b></div>
<div class="mm-crow"><span>A2</span><div class="mm-ctrack"><u style="left:72.75%"></u><i class="is-a2" style="left:0;width:73.25%"></i><s style="left:73%"></s></div><b>58.6 · 58.4</b></div>
<div class="mm-crow"><span>B2</span><div class="mm-ctrack"><u style="left:72.75%"></u><i class="is-b2" style="left:0;width:73.13%"></i><s style="left:72.88%"></s></div><b>58.5 · 58.3</b></div>
</div>
</div>
<figcaption><strong>Figure 4.</strong> Prediction metrics on 60 test clients (bars) and 60 hold-out clients (thin marks); values read test · hold-out. Scales are linear from zero: 0–20 pp, 0–30 pp, 0–0.8 nats and 0–80%; the grey line in the last panel is the observed test pass rate. Drawn in this page from the <a href="study-multiplicative-memory-record.html#results">experiment's test and hold-out tables</a>.</figcaption>
</figure>

[Figure 4](#fig-prediction) covers 20,503 test reviews and 20,269 hold-out reviews. Its panels read from left to right. The default weights are badly calibrated. They predict a mean of 76.9% while 58.2% of test reviews pass; their calibration RMSE is 19.2 pp. Their log-loss of 0.723 is even worse than that of the constant guess of 58.1% (0.680). Yet the defaults rank reviews better than chance (AUC 0.701 against 0.500).

Both fits move the mean prediction to the observed rate: A2 predicts 58.6% and B2 58.5%. In the same order, they cut calibration RMSE to 2.6 and 2.1 pp and lower log-loss to 0.562 and 0.560. They also raise AUC to 0.774 and 0.775. The error against the hidden chance falls from 27.7 pp to 14.1 pp for A2 and to 13.8 pp for B2.

The hold-out clients give the same picture. They were generated separately and never seen during fitting or setting choice. For the defaults, A2 and B2, the RMSE against the hidden chance is 27.7, 13.8 and 13.5 pp. Their calibration RMSE is 19.5, 3.1 and 2.6 pp. [Fitting FSRS weights](fsrs-training.html) explains what each metric measures.

</section>

<section class="card" id="remaining-gap">

<!-- slide -->
<p class="slide-eyebrow">Do better labels help?</p>
<p class="slide-title">Fitting on the hidden chance instead of pass/fail lowers the error by only 0.2–0.3 pp; about 13.5–14 pp of error remains for every player type.</p>
<div class="slide-main">
<div class="mm-gapplot">
<div class="mm-pl" role="img" aria-label="RMSE against the hidden chance per player type, test clients, for defaults, A2 and B2. Balanced 26.0, 11.8, 11.5. Blitzer 31.4, 17.2, 16.9. Diligent 24.5, 12.2, 12.0. All test clients 27.7, 14.1, 13.8 percentage points. The shaded band from zero to B2 is the error that remains.">
<p class="mm-ptitle">Error against the hidden chance, RMSE in pp, test clients</p>
<div class="mm-row"><span>balanced</span><div class="mm-axis"><i class="mm-gap" style="width:35.94%"></i><i class="mm-dumb" style="left:35.94%;width:45.31%"></i><i class="mm-dot is-b2" style="left:35.94%"></i><i class="mm-dot is-a2" style="left:36.88%"></i><i class="mm-dot" style="left:81.25%"></i><b class="mm-val" style="left:81.25%">26.0</b><b class="mm-val is-left" style="left:35.94%">11.5</b></div></div>
<div class="mm-row"><span>blitzer</span><div class="mm-axis"><i class="mm-gap" style="width:52.81%"></i><i class="mm-dumb" style="left:52.81%;width:45.31%"></i><i class="mm-dot is-b2" style="left:52.81%"></i><i class="mm-dot is-a2" style="left:53.75%"></i><i class="mm-dot" style="left:98.13%"></i><b class="mm-val is-left" style="left:94%">31.4</b><b class="mm-val is-left" style="left:52.81%">16.9</b></div></div>
<div class="mm-row"><span>diligent</span><div class="mm-axis"><i class="mm-gap" style="width:37.5%"></i><i class="mm-dumb" style="left:37.5%;width:39.06%"></i><i class="mm-dot is-b2" style="left:37.5%"></i><i class="mm-dot is-a2" style="left:38.13%"></i><i class="mm-dot" style="left:76.56%"></i><b class="mm-val" style="left:76.56%">24.5</b><b class="mm-val is-left" style="left:37.5%">12.0</b></div></div>
<div class="mm-row is-a2"><span>all players</span><div class="mm-axis"><i class="mm-gap" style="width:43.13%"></i><i class="mm-dumb" style="left:43.13%;width:43.44%"></i><i class="mm-dot is-b2" style="left:43.13%"></i><i class="mm-dot is-a2" style="left:44.06%"></i><i class="mm-dot" style="left:86.56%"></i><b class="mm-val" style="left:86.56%">27.7</b><b class="mm-val is-left" style="left:43.13%">13.8</b></div></div>
<div class="mm-ticks"><span></span><div><em style="left:0%">0</em><em style="left:31.25%"><span data-face-only="axis tick of the drawing">10</span></em><em style="left:62.5%"><span data-face-only="axis tick of the drawing">20</span></em><em style="left:93.75%"><span data-face-only="axis tick of the drawing">30</span></em></div></div>
<p class="mm-keys"><span><span class="mm-sw mm-k-def"></span>defaults</span><span><span class="mm-sw mm-k-a2"></span>A2 · pass/fail</span><span><span class="mm-sw mm-k-b2"></span>B2 · hidden chance</span><span><span class="mm-sw mm-k-bad"></span>error that remains</span></p>
</div>
<div class="mm-side">
<div><p class="mm-bignum">0.3 pp</p><p><b>B2 over A2</b>, all test clients: 14.1 against 13.8 pp. A2 and B2 nearly coincide in every row.</p></div>
<div><p class="mm-bignum is-bad">13.8 pp</p><p><b>Still left after B2.</b> The study reads it as the gap between one global FSRS-6 and per-move memory, not label noise.</p></div>
</div>
</div>
</div>
<p class="slide-scope">60 synthetic test clients · B2 stopped at the 300-iteration limit without converging · no run isolated the cause of the remaining gap</p>
<!-- /slide -->

## Fitting on the hidden chance instead of pass/fail lowers the error by only 0.2–0.3 pp

<p class="bs-lead">The study reads the remaining error as the distance between one global FSRS-6 and this memory, not as noise in pass/fail, because B2 sees the hidden chance itself yet ends only 0.2–0.3 pp closer to the truth than A2.</p>

<figure id="fig-per-type">

<div class="scroll" role="region" aria-label="Error per player type; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:480px">

| RMSE against the hidden chance, test clients | FSRS-6 defaults | A2 · pass/fail | B2 · hidden chance |
|---|---:|---:|---:|
| balanced | 26.0 pp | 11.8 pp | 11.5 pp |
| blitzer | 31.4 pp | 17.2 pp | 16.9 pp |
| diligent | 24.5 pp | 12.2 pp | 12.0 pp |
| all test clients | 27.7 pp | 14.1 pp | 13.8 pp |

</div>
</div>

<figcaption><strong>Figure 5.</strong> Error against the hidden chance per player type, 60 test clients. Source: <a href="study-multiplicative-memory-record.html#results">experiment Results, by archetype</a>.</figcaption>
</figure>

[Figure 5](#fig-per-type) shows the same pattern for every player type. Fitting cuts the error roughly in half, and B2 gains 0.2 to 0.3 pp over A2. Between 11.5 and 16.9 pp of error remains. After B2, 13.8 pp remains across all test clients and 13.5 pp across the hold-out clients. B2 stopped at the 300-iteration limit without converging, so its edge comes from one unfinished fit; the [limits](#limits) explain this.

If the remaining error came from noisy pass/fail labels, training on the noiseless hidden chance should have removed much of it. It did not. The study therefore reads the remaining 13.5–14 pp as the gap between FSRS-6 with one global weight set and this memory. This memory has recall per move, a clean session that needs all moves, and a decay power per client. The reading is the study's interpretation; no run here tested it directly. On this reading, richer labels would not close the gap, while a model closer to the memory, or per-player parameters, might.

The fitted weights point the same way. The decay weight `w20` moves from 0.154 (defaults) to 0.510 (A2) and 0.715 (B2). Both arms push several weights onto a bound (`w9` = 0, `w13` = 0.9, `w15` and `w16` = 1.0). A2 and B2 also differ strongly in `w8` (0.779 and 4.500), `w10` (0.328 and 0.009) and `w12` (0.250 and 0.001). Yet the two arms predict almost the same. The weights compensate for each other, so a single fitted value should not be read as a property of the players.

</section>

<section class="card" id="days">

<!-- slide -->
<p class="slide-eyebrow">Days to 90%</p>
<p class="slide-title">Both fits call long-lived lines early: by 47 and 45 days when the true time to 90% is 30 days or more.</p>
<div class="slide-main">
<div class="mm-days">
<div class="mm-pl" role="img" aria-label="Median days error for sessions whose true time to 90 percent is under 7 days, 21,185 sessions: defaults plus 0.08, A2 minus 0.10, B2 minus 0.07 days.">
<p class="mm-ptitle">True time under 7 days<small>21,185 sessions</small></p>
<div class="mm-row"><span>Defaults</span><div class="mm-axis"><i class="mm-zero" style="left:60%"></i><i class="mm-hbar" style="left:60%;width:32%"></i><i class="mm-ring" style="left:88%"></i></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-zero" style="left:60%"></i><i class="mm-hbar is-a2" style="left:20%;width:40%"></i><i class="mm-ring" style="left:20%"></i></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-zero" style="left:60%"></i><i class="mm-hbar is-b2" style="left:32%;width:28%"></i><i class="mm-ring" style="left:28%"></i></div></div>
<p class="mm-note"><b>+0.08 / −0.10 / −0.07 d</b></p>
</div>
<div class="mm-pl" role="img" aria-label="Median days error for true time 7 to 30 days, 2,975 sessions: defaults minus 3.4, A2 minus 5.2, B2 minus 4.8 days.">
<p class="mm-ptitle">7–30 days<small>2,975 sessions</small></p>
<div class="mm-row"><span>Defaults</span><div class="mm-axis"><i class="mm-zero" style="left:85.71%"></i><i class="mm-hbar" style="left:37.14%;width:48.57%"></i><i class="mm-ring" style="left:28.57%"></i></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-zero" style="left:85.71%"></i><i class="mm-hbar is-a2" style="left:11.43%;width:74.29%"></i><i class="mm-ring" style="left:11.43%"></i></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-zero" style="left:85.71%"></i><i class="mm-hbar is-b2" style="left:17.14%;width:68.57%"></i><i class="mm-ring" style="left:17.14%"></i></div></div>
<p class="mm-note"><b>−3.4 / −5.2 / −4.8 d</b></p>
</div>
<div class="mm-pl is-bad" role="img" aria-label="Median days error for true time 30 days or more, 2,603 sessions: defaults minus 38.6, A2 minus 47.0, B2 minus 45.0 days. Hold-out clients: minus 37.2, minus 43.9 and minus 42.4 days.">
<p class="mm-ptitle">30 days or more<small>2,603 sessions</small></p>
<div class="mm-row"><span>Defaults</span><div class="mm-axis"><i class="mm-zero" style="left:94.34%"></i><i class="mm-hbar" style="left:21.51%;width:72.83%"></i><i class="mm-ring" style="left:24.15%"></i><b class="mm-val is-left" style="left:21.51%">−38.6 d</b></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-zero" style="left:94.34%"></i><i class="mm-hbar is-a2 is-bad" style="left:5.66%;width:88.68%"></i><i class="mm-ring" style="left:11.51%"></i><b class="mm-val" style="left:60%;color:#0d1117">−47.0 d</b></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-zero" style="left:94.34%"></i><i class="mm-hbar is-b2 is-bad" style="left:9.43%;width:84.91%"></i><i class="mm-ring" style="left:14.34%"></i><b class="mm-val" style="left:60%;color:#0d1117">−45.0 d</b></div></div>
<p class="mm-note">Hold-out clients: <b>−37.2 / −43.9 / −42.4 d</b>. Defaults are early here too, but less.</p>
</div>
</div>
<p class="mm-keys"><span>bars: median error, test clients; left of the zero line is early</span><span><span class="mm-tick"></span>hold-out clients</span><span>each panel on its own scale</span><span>values: defaults / A2 / B2</span></p>
</div>
<p class="slide-scope">60 synthetic test clients, 26,763 sessions · clean-session days metric, not comparable with later studies · FSRS card is the whole line, hidden memory is per move</p>
<!-- /slide -->

## Long-lived lines come due weeks early

<p class="bs-lead">On lines whose true time is 30 days or more, both fitted models schedule the review a median of 45–47 days early, more than the defaults, even though they look accurate in days over all sessions.</p>

The days metric asks a scheduling question: after each session, how many days pass until the chance of a clean session falls to 90%? The simulator reads the answer from the hidden memory; this answer is the *true time*. The error is the predicted minus the true days, so a negative error means the review would come too early. Most sessions have a very short true time, with a median of 0.57 days. The reason is that a long line's clean chance drops below 90% quickly.

<figure id="fig-days">

<div class="scroll" role="region" aria-label="Days error by true time; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:620px">

| True days to 90% | Test sessions | FSRS-6 defaults | A2 · pass/fail | B2 · hidden chance | Hold-out: defaults / A2 / B2 |
|---|---:|---:|---:|---:|---:|
| under 7 | 21,185 | +0.08 d (+23%) | −0.10 d (−46%) | −0.07 d (−34%) | +0.07 / −0.10 / −0.08 d |
| 7–30 | 2,975 | −3.4 d (−30%) | −5.2 d (−46%) | −4.8 d (−43%) | −4.0 / −5.2 / −4.8 d |
| 30 or more | 2,603 | −38.6 d (−68%) | −47.0 d (−74%) | −45.0 d (−72%) | −37.2 / −43.9 / −42.4 d |
| all sessions | 26,763 | +0.00 d | −0.14 d | −0.10 d | +0.00 / −0.14 / −0.11 d |

</div>
</div>

<figcaption><strong>Figure 6.</strong> Median days error by true time to 90%, with median relative error in brackets; negative is early. Sources: <a href="study-multiplicative-memory-record.html#results">experiment Results, days tables</a> for test clients and <a href="ml.experiments.2026-11-13-fsrs-synthetic-v2.results.benchmark-data.md.html#2-days-to-90">the collected benchmark data</a> for hold-out clients.</figcaption>
</figure>

[Figure 6](#fig-days) shows why the overall median hides the problem. Across all 26,763 sessions of the 60 test clients, the median errors are small: +0.00 days for the defaults, −0.14 for A2 and −0.10 for B2. However, 82% of A2's predictions and 77% of B2's are early, against 50% for the defaults. The median predicted time is 0.42 days for A2 and 0.46 days for B2, against a true median of 0.57 days. The fitted models predict about half of the true time.

On the 2,603 sessions whose true time is 30 days or more, A2 is a median of 47.0 days early and B2 45.0 days early. Both are worse than the defaults, which are 38.6 days early. The data cannot check the 486 sessions whose true time lies beyond the 180-day simulated horizon.

Early is the safe direction, because it means more reviews and no extra forgetting. However, a scheduler that used these weights would over-review strong lines. The probability metrics and the days metric look at different parts of the curve. Log-loss and calibration weigh the region near the observed 58% pass rate. The days metric reads the curve near 90%, where few reviews happen. A model can therefore improve on one metric while it gets worse on the other.

</section>

<section class="card" id="limits">

<!-- slide -->
<p class="slide-eyebrow">Limits that change the meaning</p>
<p class="slide-title">Each arm is one fit: B2 stopped at the 300-iteration limit, and A2 stopped at a higher loss than other weights reach.</p>
<div class="slide-main">
<div class="mm-lim">
<div class="mm-pl" role="img" aria-label="Optimizer iterations out of a limit of 300: A2 converged after 90 iterations; B2 reached the limit of 300 without converging.">
<p class="mm-ptitle">Optimizer iterations, limit 300</p>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-hbar is-a2" style="left:0;width:30%"></i><b class="mm-val" style="left:30%">90 · converged</b></div></div>
<div class="mm-row is-b2"><span>B2</span><div class="mm-axis"><i class="mm-wall"></i><i class="mm-hbar is-b2 is-bad" style="left:0;width:100%"></i><b class="mm-val" style="left:40%;color:#0d1117">300 · not converged</b></div></div>
<p class="mm-wall-l">limit reached</p>
<p class="mm-note"><b>B2's small edge over A2</b> comes from one unconverged fit, not from the best fit a hidden-chance target can reach.</p>
</div>
<div class="mm-pl" role="img" aria-label="Log-loss on A2's own 210 fit clients: the earlier v1 weights reach 0.5532, below A2's 0.5602.">
<p class="mm-ptitle">Log-loss on A2's own 210 fit clients</p>
<div class="mm-row"><span>v1</span><div class="mm-axis"><i class="mm-dot" style="left:12%"></i><b class="mm-val" style="left:12%">0.5532</b></div></div>
<div class="mm-row is-a2"><span>A2</span><div class="mm-axis"><i class="mm-dot is-a2" style="left:82%"></i><b class="mm-val is-left" style="left:82%">0.5602</b></div></div>
<p class="mm-note"><b>Lower is better.</b> Weights fitted earlier on the old catalog beat A2 on A2's own objective: A2, started at the defaults, stopped in a worse local optimum.</p>
</div>
</div>
</div>
<p class="slide-scope">Synthetic multiplicative memory, not FSRS and not people · one generator and one seed per dataset · reruns with other settings would be new attempts</p>
<!-- /slide -->

## Each arm is one fit, on one kind of memory

<p class="bs-lead">Three limits change how far the results reach: the memory is synthetic and multiplicative, B2 did not converge, and each arm is a single recorded fit that did not find the best weights.</p>

**Synthetic, multiplicative memory.** The simulator generates the players, their memory and the hidden chance. Multiplicative memory is not FSRS, and it has since been removed from the code. Which hidden model resembles real players is an open question. The results show what fitting does to prediction on these clients. They do not show better retention for people. The fitted weights must not be used as weights for real players.

<figure id="fig-optimizer">

<div class="scroll" role="region" aria-label="Optimizer runs; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:520px">

| Arm | Iterations (limit 300) | Evaluations | Stopped because | Final fit loss |
|---|---:|---:|---|---:|
| A2 | 90 | 3,256 | converged | 0.5602 log-loss |
| B2 | 300 | 8,118 | iteration limit reached, not converged | 0.0177 MSE |

</div>
</div>

<figcaption><strong>Figure 7.</strong> The two optimizer runs. Source: the arms' training logs, collected in <a href="ml.experiments.2026-11-13-fsrs-synthetic-v2.results.benchmark-data.md.html#4-training-runs">benchmark data, training runs</a>.</figcaption>
</figure>

**B2 did not converge.** [Figure 7](#fig-optimizer) shows that B2 stopped at the 300-iteration limit without meeting the convergence test. The limit was the plan's setting and was not changed after the results were seen. A run with a higher limit would be a new attempt. B2's 0.2–0.3 pp edge over A2 is therefore the result of one unconverged fit. It is not the most that hidden-chance training can give.

**A2 found a worse optimum.** A2 converged after 90 iterations. Yet the earlier v1 weights, fitted on the old catalog, reach a lower log-loss on A2's own 210 fit clients: 0.5532 against 0.5602. A2's run started at the defaults and stopped in a worse local optimum. A2 is still better calibrated than v1, and slightly less early in days. A2 was not rerun from the v1 weights, nor from several starts with the best chosen on validation.

**One generator, one seed.** Each dataset comes from one generator and one seed. Its families were drawn uniformly from a 91-family grouping, which was later regrouped to 82 families. The days metric compares a whole-line FSRS-6 curve with a per-move hidden memory; the two curves have different shapes.

</section>

<section class="card" id="next">

<!-- slide -->
<p class="slide-eyebrow">What came next</p>
<p class="slide-title">The follow-up asked the same questions with FSRS-6 itself as the players' hidden memory.</p>
<div class="slide-main">
<div class="mm-time" role="img" aria-label="Timeline of three studies. 2026-11-13: this study, multiplicative memory, arms A2 and B2. 2026-11-14: FSRS-6 as hidden memory, arms A1, A1c and B1. 2026-11-16: line-level against per-move FSRS under the decided grading rule; multiplicative memory removed.">
<div class="mm-stop is-here"><p class="mm-date">2026-11-13 · this study</p><b>Multiplicative memory</b><p>A2 and B2: fitting pays off, better labels add little, long lines come due early.</p></div>
<div class="mm-stop"><p class="mm-date">2026-11-14</p><b>FSRS-6 as hidden memory</b><p>A1, A1c and B1 ask the same questions when the memory has FSRS-6's own form. The catalog grouping also changed.</p></div>
<div class="mm-stop"><p class="mm-date">2026-11-16</p><b>Per-move FSRS</b><p>A model closer to per-move memory, under the decided grading rule. Multiplicative memory removed.</p></div>
</div>
<div class="mm-notrun">
<div><p class="mm-tag">Not run</p><p>A2 started from the v1 weights, or from several starts chosen on validation.</p></div>
<div><p class="mm-tag">Not run</p><p>B2 with a higher iteration limit.</p></div>
<div><p class="mm-tag">Not tested here</p><p>Per-player parameters to close the remaining gap.</p></div>
</div>
</div>
<p class="slide-scope">Studies on synthetic players only · each later study is a separate within-run comparison, not a controlled change of one factor</p>
<!-- /slide -->

## The follow-ups changed the hidden memory; the fixes for these fits were not run

<p class="bs-lead">The next study kept the setup but made the hidden memory FSRS-6 itself; each untried fix for this study's two fits would be a new attempt.</p>

This study, run on 2026-11-13, left one question open: is the remaining error the price of fitting a memory that FSRS-6 cannot represent? The follow-up on 2026-11-14 answered part of that question. It changed the hidden memory to FSRS-6 itself and ran arms A1, A1c and B1 with the same configuration, split, trainer and metrics. Its catalog grouping had 82 families instead of 91, so the two studies together do not isolate the change of memory alone. [The FSRS-memory study](study-fsrs-memory.html) reports what the follow-up found.

On 2026-11-16, the project removed multiplicative memory and adopted the decided grading rule. The project also compared line-level FSRS, which treats the whole line as one card, with per-move FSRS, a model closer to per-move memory. [The move-recall study](study-move-recall.html) reports that comparison. Its days metric uses the pass-chance definition, so its days errors are not comparable with those on this page.

<figure id="fig-next">

<div class="scroll" role="region" aria-label="Follow-ups; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:520px">

| Follow-up | Status | Where |
|---|---|---|
| Same questions with FSRS-6 as hidden memory (2026-11-14) | Run | [The FSRS-memory study](study-fsrs-memory.html) |
| Line-level against per-move FSRS (2026-11-16) | Run | [The move-recall study](study-move-recall.html) |
| A2 started from the v1 weights, or several starts chosen on validation | Not run; would be a new recorded attempt | [Experiment record](study-multiplicative-memory-record.html#what-next) |
| B2 with a higher iteration limit | Not run; would be a new attempt | [Experiment record](study-multiplicative-memory-record.html#what-next) |
| Per-player parameters | Not tested in this study | [Experiment record](study-multiplicative-memory-record.html#what-next) |

</div>
</div>

<figcaption><strong>Figure 8.</strong> What followed this study and what it left untried. Source: <a href="study-multiplicative-memory-record.html#what-next">experiment record, What next</a>.</figcaption>
</figure>

[Figure 8](#fig-next) separates the studies that were run from the attempts that were only named. None of the studies was run on people. [Direction](direction.html) describes where the project goes from here, including which weights the app should load.

</section>
