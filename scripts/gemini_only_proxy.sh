#!/usr/bin/env bash
# Rewrites the kit's model proxy config so it can route only to first-party Gemini models on Vertex AI.
# Partner models (Claude, GLM, gpt-oss, Llama, Gemma MaaS) are billed through the Marketplace to a card, not to the
# GCP credits, and the kit's grader defaults to Claude as the judge of memo-type tasks: with no route, no Claude call
# can leave the proxy, solver and judge alike. Fails the job if anything but gemini-* is still routable.
set -euo pipefail
cfg="$1"
sed -i -E '/^[[:space:]]*- \{model_name: /{/model_name: gemini-/!d}' "$cfg"
# the judge fallback retries a refused judge request on another Claude model
sed -i -E 's/, *judge_fallback\.instance//; s/judge_fallback\.instance, *//' "$cfg"
left=$(grep -E '^[[:space:]]*- \{model_name: ' "$cfg" | grep -vE 'model_name: gemini-' || true)
routes=$(grep -vE '^[[:space:]]*#' "$cfg" | grep -ciE 'claude|anthropic|maas|judge_fallback' || true)
if [ -n "$left" ] || [ "$routes" != "0" ]; then echo "::error::proxy config still routes a non-Gemini model"; exit 1; fi
echo "proxy routes only: $(grep -oE 'model_name: gemini-[^,]+' "$cfg" | cut -d' ' -f2 | tr '\n' ' ')"
