# Submission

| | |
|---|---|
| Submission commit | `a40d17c590fb054ff862a42d87e6e886ba8a8212` (branch `submission-47177289383`) |
| Harness commit | `17344e7` (kit check: success) |
| Model | google-cloud/gemini-4-neon, judge gemini-3.1-pro-preview (Gemini-only proxy) |
| Run | Dev run 47177289383, label v3-neon-submission, 2026-12-03 18:45 UTC |
| Dev mean | 0.544 over 29 tasks |
| Cost | about $27 per task, estimated from tokens (1.43x the v2 run's $18.89) |
| Artifacts | 29 of 29 dev tasks usable (`kit artifacts`) |

The run's export job could not force-update the old `submission` branch (GitHub refuses a workflow-file change from the
Actions token), so the batches were merged with the kit's own `kit artifacts` at rev 5cf736f onto `17344e7` and pushed to
`submission-47177289383`. Export runs now push their own `submission-<run id>` branch.
