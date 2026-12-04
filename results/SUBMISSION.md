# Submission

| | |
|---|---|
| Submission commit | `57b69af48c30714b1294bdaedf6c50ab7daa5e7f` (branch `submission-47224840037`) |
| Harness commit | `b8fba2a` (kit check: success) |
| Model | google-cloud/gemini-4-neon, judge gemini-3.1-pro-preview (Gemini-only proxy) |
| Run | Dev run 47224840037, label v4-neon-submission, 2026-12-03 23:10 UTC |
| Dev mean | 0.579 over 29 tasks |
| Cost | about $27.7 per task, estimated from tokens |
| Artifacts | 29 of 29 dev tasks usable (`kit artifacts`) |

Previous candidate: v3, commit `a40d17c` on `submission-47177289383` (harness `17344e7`), 0.544 at about $27.1 per task.
v4 scores 0.035 higher for about $0.7 more per task.

| Run | Mean | $ per task |
|---|---|---|
| Neon v2 | 0.514 | 18.89 |
| Neon v3 | 0.544 | ~27.1 |
| Neon v4 (submitted) | 0.579 | ~27.7 |
| Opus | 0.545 | 33.07 |

## Per task (dev set, judged by gemini-3.1-pro-preview)

| Task | v3 | v4 (submitted) |
|---|---|---|
| backfeed-energization-reply | 1.000 | 1.000 |
| cooling-water-flush-plan | 0.333 | 0.319 |
| data-center-site-model | 1.000 | 1.000 |
| data-hall-device-takeoff | 0.348 | 0.948 |
| data-hall-mep-routing | 0.921 | 0.914 |
| data-hall-mep-routing-offset | 0.000 | 0.000 |
| division-26-specifications | 0.322 | 0.324 |
| emergency-spillway-check | 0.595 | 0.703 |
| engineers-estimate-check | 0.543 | 0.326 |
| eor-review-corrections | 0.308 | 0.312 |
| fill-compaction-acceptance | 0.806 | 0.676 |
| fire-solve-convergence | 0.535 | 0.574 |
| fire-test-validation-memo | 0.524 | 0.548 |
| footing-settlement-verification | 0.532 | 0.387 |
| foundation-strategy | 0.509 | 0.497 |
| frame-extension-method | 0.791 | 0.794 |
| heat-rejection-life-cycle-cost | 0.371 | 0.371 |
| landscape-sheet-revision | 0.727 | 0.870 |
| les-mesh-resolution | 0.427 | 0.317 |
| lv-cable-sizing | 0.814 | 0.854 |
| mv-conveyance-study | 0.358 | 0.350 |
| permission-to-operate-memo | 0.523 | 0.909 |
| pre-application-capacity-response | 0.282 | 0.538 |
| roof-deck-design | 0.300 | 0.343 |
| seismic-diaphragm-shear | 0.316 | 0.271 |
| shoring-design-verification | 0.631 | 0.582 |
| solar-supplemental-review | 0.688 | 0.753 |
| solar-witness-test-package | 0.955 | 0.955 |
| wind-diaphragm-shear | 0.310 | 0.360 |
| **Mean** | **0.544** | **0.579** |
