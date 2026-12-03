"""Builds results/SUMMARY.md and results/summary.json from the committed dev runs.

Every number comes from a results.json the kit wrote and from the harness's own run log
(agent/ple-agent-harness.txt) kept next to it. Cost is token usage at list prices, cached reads
included, from results/models.json (the price table of the LiteLLM version the kit's model proxy pins).

  python3 scripts/summarize.py [--since 20261130]

For each (entry, model, task), score and cost are the mean over its measured trials, except that a run whose
label holds "retry" replaces the earlier runs of its tasks (they were spoiled by a harness or setup fault, which
the retry's commit fixed). A task never measured is listed with its last status. Runs before --since used
earlier harness versions and are left out.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import statistics

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
DEV_SET_IDS_FILE = RESULTS / "dev_set_ids.txt"
# what a row's numbers cannot say, from the run logs
NOTES = {
    "gpt-oss-120b": "Stopped after 14 tasks, all 0: on this endpoint the model's tool calls come back as plain text in its own "
                    "chat format (`<|channel|>commentary<|message|>{...}`) or not at all, so no command ran. Not a measure of the model.",
}
TARGET = {"score": 0.506, "cost": 17.18}  # SPEC.md: beat 50.6% on the dev set at a fraction of $17.18 per task


def prices() -> dict[str, dict]:
  return json.loads((RESULTS / "models.json").read_text())["prices"]


def cost(model: str, tokens: dict | None, table: dict) -> float | None:
  """List-price cost of one task: `input` counts cached tokens too (Chat Completions convention)."""
  if not tokens:
    return None
  p = table.get(model)
  if not p or p.get("input_per_mtok") is None:
    return None
  inp, cache, out = tokens.get("input", 0), tokens.get("cache", 0), tokens.get("output", 0)
  cached_rate = p["cached_read_per_mtok"] if p.get("cached_read_per_mtok") is not None else p["input_per_mtok"]
  return ((inp - cache) * p["input_per_mtok"] + cache * cached_rate + out * p["output_per_mtok"]) / 1e6


def harness_log(batch: pathlib.Path, trial: str) -> list[dict]:
  """The structured phase lines our harness writes (`harness: harness {...}`), in order."""
  if not trial:
    return []
  f = batch / trial / "agent" / "ple-agent-harness.txt"
  if not f.is_file():
    return []
  out = []
  for line in f.read_text(errors="replace").splitlines():
    if line.startswith("harness: harness {"):
      try:
        out.append(json.loads(line[len("harness: harness "):]))
      except json.JSONDecodeError:
        pass
  return out


def phase_facts(lines: list[dict]) -> dict:
  ledger = next((p for p in lines if p.get("phase") == "ledger"), None)
  signoffs = [p for p in lines if p.get("phase") == "signoff"]
  record = next((p for p in lines if p.get("phase") == "record"), {})
  if not ledger and not signoffs:
    return {}
  first, last = (signoffs[0], signoffs[-1]) if signoffs else ({}, {})
  return {
      "requirements": (ledger or {}).get("requirements"),
      "hard": (ledger or {}).get("hard"),
      "superseded": (ledger or {}).get("superseded"),
      "repair_rounds": last.get("round", 0) if signoffs else None,
      "caught": [f.get("id") for f in first.get("failing", [])],
      "caught_evidence": [f.get("evidence", "")[:400] for f in first.get("failing", [])],
      "signed_off_all_hard": (last.get("hard_failed") == 0) if signoffs else None,
      "model_per_phase": record.get("models") or {k: record.get("model") for k in ("ledger", "solver", "checker", "repair")} if record else None,
  }


def collect(since: str) -> dict:
  table = prices()
  best: dict[tuple, dict] = {}
  for rj in sorted(RESULTS.glob("*/batch-*/results.json")):
    run = rj.parent.parent.name
    if run[:8] < since:
      continue
    d = json.loads(rj.read_text())
    model = d["model"].removeprefix("google-cloud/")
    # harness versions are kept apart by the run's label (results/<stamp>-<label>): "v2-..." is version 2
    ver = re.match(r"\d{8}-\d{4}-(v\d+)-", run)
    entry = d["submission"] + (f" {ver.group(1)}" if ver else "")
    for t in d["tasks"]:
      key = (entry, model, t["id"])
      row = {
          "entry": entry, "model": model, "task": t["id"], "run": f"{run}/{rj.parent.name}",
          "measured": bool(t.get("measured")), "score": t.get("score") if t.get("measured") else None,
          "status": t.get("status"), "seconds": t.get("seconds"), "tokens": t.get("tokens"),
          "cost_usd": cost(model, t.get("tokens"), table) if t.get("measured") else None,
          **phase_facts(harness_log(rj.parent, t.get("trial", ""))),
      }
      trials = best.setdefault(key, [])
      if row["measured"] and "retry" in run:
        # a retry re-runs a task whose earlier run a harness or setup fault spoiled: it replaces those runs
        trials[:] = [row]
      elif row["measured"]:
        # repeat trials are averaged: unmeasured placeholders give way to the first measurement
        trials[:] = [t for t in trials if t["measured"]] + [row]
      elif not trials:
        trials.append(row)
  rows = [merged(ts) for ts in best.values()]
  return {"rows": sorted(rows, key=lambda r: (r["entry"], r["model"], r["task"])), "prices": table}


def merged(trials: list[dict]) -> dict:
  """One row per (entry, model, task): the newest trial's details, with score and cost averaged over measured trials."""
  row = dict(trials[-1])
  m = [t for t in trials if t["measured"]]
  if len(m) > 1:
    row["score"] = statistics.mean(t["score"] for t in m)
    costs = [t["cost_usd"] for t in m if t["cost_usd"] is not None]
    row["cost_usd"] = statistics.mean(costs) if costs else None
    row["trial_scores"] = [round(t["score"], 3) for t in m]
  row["trials"] = len(m)
  return row


def newest_version(names: list[str]) -> str:
  """The highest harness version among entry names like 'ple-agent-harness v2' (no suffix is version 1)."""
  return max(names, key=lambda n: int(n.rsplit(" v", 1)[1]) if " v" in n else 1)


def pareto(points: list[dict]) -> set[int]:
  """Indexes of the points no other point beats on both score (higher) and cost (lower)."""
  keep = set()
  for i, a in enumerate(points):
    if not any(b is not a and b["score"] >= a["score"] and b["cost"] <= a["cost"] and (b["score"], b["cost"]) != (a["score"], a["cost"])
               for b in points):
      keep.add(i)
  return keep


def cross_model(summary: list[dict], by: dict, ids: list[str]) -> list[str]:
  """The cross-model table and the score-against-cost chart (results/score-vs-cost.svg)."""
  ours = newest_version([s["entry"] for s in summary if s["entry"].startswith("ple-agent-harness")] or ["-"])
  rows = [s for s in summary if s["entry"] in (ours, "reference") and s["mean_cost"] is not None]
  if not rows:
    return []
  rows.sort(key=lambda s: (s["entry"] != ours, -(s["mean_all"] or 0)))
  pts = [{"label": s["model"], "entry": s["entry"], "score": s["mean_all"], "cost": s["mean_cost"]} for s in rows]
  front = pareto(pts)
  out = ["", "## Across models", "",
         f"{ours} and the kit's reference entry on each model, all {len(ids)} dev tasks, one trial per task unless the per-task table shows more. The score counts an unmeasured task as 0, "
         "as the leaderboard would; cost is the mean over measured tasks. Pareto: no other row scores at least as high for less. "
         f"The target in SPEC.md is {TARGET['score']} at a fraction of ${TARGET['cost']} per task.", "",
         "| Entry | Model | Measured | Mean score (all, unmeasured = 0) | Mean score (measured) | Mean cost per task | Cost for all tasks | Pareto |",
         "|---|---|---|---|---|---|---|---|"]
  for i, s in enumerate(rows):
    out.append(f"| {s['entry']} | {s['model']} | {s['measured']}/{s['of']} | {fmt(s['mean_all'])} | {fmt(s['mean_measured'])} | ${s['mean_cost']:.2f} | "
               f"${s['mean_cost'] * s['of']:.0f} | {'yes' if i in front else ''} |")
  out += [""] + [f"- **{m}**: {n}" for m, n in NOTES.items() if any(r["model"] == m for r in rows)]
  # paired against the first model on the tasks both measured, so a model is not credited for easier tasks
  base = next((s for s in rows if s["entry"] == ours), None)
  if base:
    out += ["", f"Paired with {ours} on {base['model']}, on the tasks both measured:", ""]
    for s in rows:
      if s is base:
        continue
      a, b = by[(s["entry"], s["model"])], by[(base["entry"], base["model"])]
      common = [t for t in ids if t in a and t in b and a[t]["measured"] and b[t]["measured"]]
      if len(common) < 2:
        continue
      d = [a[t]["score"] - b[t]["score"] for t in common]
      se = statistics.stdev(d) / len(d) ** 0.5
      out.append(f"- {s['entry']} on {s['model']}: {len(common)} tasks, {statistics.mean(a[t]['score'] for t in common):.3f} against "
                 f"{statistics.mean(b[t]['score'] for t in common):.3f} ({statistics.mean(d):+.3f}, standard error {se:.3f}).")
  (RESULTS / "score-vs-cost.svg").write_text(scatter(pts, front, ours))
  out += ["", "![Mean score against mean cost per task, one point per entry and model](score-vs-cost.svg)", ""]
  return out


def scatter(pts: list[dict], front: set[int], ours: str) -> str:
  """A static SVG scatter: cost per task on a log axis, mean score, the Pareto points ringed, light and dark themes."""
  import math
  W, H, L, R, T, B = 760, 440, 64, 170, 40, 56
  costs = [p["cost"] for p in pts] + [TARGET["cost"]]
  lo, hi = 10 ** math.floor(math.log10(min(costs))), 10 ** math.ceil(math.log10(max(costs)))
  top = max(0.6, math.ceil(max(p["score"] for p in pts) * 10) / 10)
  x = lambda c: L + (math.log10(c) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * (W - L - R)
  y = lambda v: T + (1 - v / top) * (H - T - B)
  e = []
  for k in range(int(round(top * 10)) + 1):
    v = k / 10
    e.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}"/><text class="tick" x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{v:.1f}</text>')
  c = lo
  while c <= hi * 1.0001:
    e.append(f'<line class="grid" y1="{T}" y2="{H - B}" x1="{x(c):.1f}" x2="{x(c):.1f}"/><text class="tick" y="{H - B + 18}" x="{x(c):.1f}" text-anchor="middle">${c:g}</text>')
    c *= 10
  e.append(f'<text class="axis" x="{(L + W - R) / 2}" y="{H - 14}" text-anchor="middle">Mean cost per task at list prices (log scale)</text>')
  e.append(f'<text class="axis" x="16" y="{(T + H - B) / 2}" text-anchor="middle" transform="rotate(-90 16 {(T + H - B) / 2})">Mean score, all tasks</text>')
  for i, p in enumerate(pts):
    px, py = x(p["cost"]), y(p["score"])
    cls = "ours" if p["entry"] == ours else "ref"
    mark = (f'<circle class="{cls}" cx="{px:.1f}" cy="{py:.1f}" r="6"/>' if cls == "ours"
            else f'<rect class="{cls}" x="{px - 5.5:.1f}" y="{py - 5.5:.1f}" width="11" height="11" rx="2"/>')
    ring = f'<circle class="ring" cx="{px:.1f}" cy="{py:.1f}" r="11"/>' if i in front else ""
    name = p["label"] + ("" if cls == "ours" else " (reference)")
    e.append(f'<g><title>{name}: score {p["score"]:.3f}, ${p["cost"]:.2f} per task</title>{ring}{mark}'
             f'<text class="label" x="{px + 14:.1f}" y="{py + 4:.1f}">{name}</text></g>')
  # the bar SPEC.md sets: 0.506 on the dev set at $17.18 per task
  tx, ty = x(TARGET["cost"]), y(TARGET["score"])
  e.append(f'<g><title>Target in SPEC.md: score {TARGET["score"]}, ${TARGET["cost"]} per task</title>'
           f'<path class="target" d="M{tx:.1f} {ty - 8:.1f} L{tx + 8:.1f} {ty:.1f} L{tx:.1f} {ty + 8:.1f} L{tx - 8:.1f} {ty:.1f} Z"/>'
           f'<text class="label" x="{tx + 14:.1f}" y="{ty + 4:.1f}">target to beat</text></g>')
  lx = W - R + 20
  e.append(f'<circle class="ours" cx="{lx}" cy="{T + 6}" r="6"/><text class="label" x="{lx + 12}" y="{T + 10}">{ours}</text>'
           f'<rect class="ref" x="{lx - 5.5}" y="{T + 24.5}" width="11" height="11" rx="2"/><text class="label" x="{lx + 12}" y="{T + 34}">reference</text>'
           f'<circle class="ring" cx="{lx}" cy="{T + 54}" r="8"/><text class="label" x="{lx + 12}" y="{T + 58}">Pareto</text>'
           f'<path class="target" d="M{lx} {T + 70} L{lx + 7} {T + 77} L{lx} {T + 84} L{lx - 7} {T + 77} Z"/><text class="label" x="{lx + 12}" y="{T + 81}">target</text>')
  style = """
  svg { --surface:#ffffff; --text:#191919; --muted:#666666; --grid:#e6e6e6; --ours:#257de0; --ref:#f47230; }
  @media (prefers-color-scheme: dark) { svg { --surface:#191919; --text:#efefef; --muted:#9c9c9c; --grid:#333333; --ours:#338ced; --ref:#e76624; } }
  .bg { fill: var(--surface); } .grid { stroke: var(--grid); stroke-width: 1; }
  .tick { fill: var(--muted); font: 12px sans-serif; } .axis { fill: var(--muted); font: 13px sans-serif; }
  .label { fill: var(--text); font: 12px sans-serif; } .title { fill: var(--text); font: 600 15px sans-serif; }
  .ours { fill: var(--ours); stroke: var(--surface); stroke-width: 2; } .ref { fill: var(--ref); stroke: var(--surface); stroke-width: 2; }
  .ring { fill: none; stroke: var(--text); stroke-width: 1.5; }
  .target { fill: none; stroke: var(--text); stroke-width: 2; }"""
  return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Mean score against mean cost per task">'
          f'<style>{style}</style><rect class="bg" width="{W}" height="{H}" rx="8"/>'
          f'<text class="title" x="{L}" y="24">Dev set: score against cost</text>' + "".join(e) + "</svg>")


def fmt(x, nd=3):
  return "-" if x is None else f"{x:.{nd}f}"


def main() -> None:
  ap = argparse.ArgumentParser()
  ap.add_argument("--since", default="20261130")
  args = ap.parse_args()
  data = collect(args.since)
  rows = data["rows"]
  ids = DEV_SET_IDS_FILE.read_text().split() if DEV_SET_IDS_FILE.is_file() else sorted({r["task"] for r in rows})
  by = collections.defaultdict(dict)
  for r in rows:
    by[(r["entry"], r["model"])][r["task"]] = r
  combos = sorted(by)

  md = ["# Dev-set results", "",
        f"Generated by `scripts/summarize.py` from the kit's results.json files under `results/` (runs from {args.since}).",
        "Score and cost per task are means over its trials (most tasks have one). Cost is token usage at list prices, cached reads included, from `results/models.json`",
        "(the price table of LiteLLM 1.90.0, the version the kit's model proxy pins). The judge's tokens are not counted.", ""]

  # headline per entry and model
  md += ["## Summary", "", "| Entry | Model | Measured | Mean score (measured) | Mean score (all 29, unmeasured = 0) | Mean cost per task | Checker signed off all hard | Runs with a catch |",
         "|---|---|---|---|---|---|---|---|"]
  summary = []
  for c in combos:
    rs = [by[c].get(t) for t in ids]
    m = [r for r in rs if r and r["measured"]]
    costs = [r["cost_usd"] for r in m if r["cost_usd"] is not None]
    so = [r for r in m if r.get("signed_off_all_hard") is not None]
    s = {
        "entry": c[0], "model": c[1], "measured": len(m), "of": len(ids),
        "mean_measured": statistics.mean(r["score"] for r in m) if m else None,
        "mean_all": sum(r["score"] for r in m) / len(ids) if ids else None,
        "mean_cost": statistics.mean(costs) if costs else None,
        "signed_off": f"{sum(r['signed_off_all_hard'] for r in so)}/{len(so)}" if so else "-",
        "caught": f"{sum(bool(r.get('caught')) for r in so)}/{len(so)}" if so else "-",
    }
    summary.append(s)
    md.append(f"| {s['entry']} | {s['model']} | {s['measured']}/{s['of']} | {fmt(s['mean_measured'])} | {fmt(s['mean_all'])} | {('$' + fmt(s['mean_cost'], 2)) if s['mean_cost'] is not None else '-'} | {s['signed_off']} | {s['caught']} |")

  # head to head on tasks both sides measured, per model
  md += ["", "## Head to head on tasks both entries measured", ""]
  for model in sorted({c[1] for c in combos}):
    ref = by.get(("reference", model), {})
    for name in sorted({c[0] for c in combos if c[0].startswith("ple-agent-harness") and c[1] == model}):
      ours = by[(name, model)]
      common = [t for t in ids if t in ours and t in ref and ours[t]["measured"] and ref[t]["measured"]]
      if not common:
        continue
      a = statistics.mean(ours[t]["score"] for t in common)
      b = statistics.mean(ref[t]["score"] for t in common)
      wins = sum(ours[t]["score"] > ref[t]["score"] for t in common)
      ties = sum(ours[t]["score"] == ref[t]["score"] for t in common)
      ca = [ours[t]["cost_usd"] for t in common if ours[t]["cost_usd"] is not None]
      cb = [ref[t]["cost_usd"] for t in common if ref[t]["cost_usd"] is not None]
      md.append(f"- **{name} on {model}**: {len(common)} tasks. Ours {a:.3f}, reference {b:.3f} ({a - b:+.3f}); ours higher on {wins}, equal on {ties}, lower on {len(common) - wins - ties}."
                + (f" Mean cost per task: ours ${statistics.mean(ca):.2f}, reference ${statistics.mean(cb):.2f}." if ca and cb else ""))

  # cross-model: the newest harness version on each model, beside the reference entry
  md += cross_model(summary, by, ids)

  # per task
  md += ["", "## Per task", ""]
  for c in combos:
    md += [f"### {c[0]} on {c[1]}", "", "| Task | Score | Cost | Minutes | Ledger (req / hard / superseded) | Repair rounds | Checker caught | Signed off all hard | Status |", "|---|---|---|---|---|---|---|---|---|"]
    for t in ids:
      r = by[c].get(t)
      if not r:
        md.append(f"| {t} | - | - | - | - | - | - | - | not run |")
        continue
      led = f"{r.get('requirements')} / {r.get('hard')} / {r.get('superseded')}" if r.get("requirements") is not None else "-"
      md.append(f"| {t} | {fmt(r['score'])} | {('$' + fmt(r['cost_usd'], 2)) if r['cost_usd'] is not None else '-'} | {round(r['seconds'] / 60) if r.get('seconds') else '-'} | {led} | "
                f"{r.get('repair_rounds') if r.get('repair_rounds') is not None else '-'} | {', '.join(r.get('caught') or []) or '-'} | "
                f"{ {True: 'yes', False: 'no', None: '-'}[r.get('signed_off_all_hard')] } | {(r['status'] or '').split(';')[0][:60]} |")
    md.append("")

  md += ["## What these numbers do not show", "",
         "- The grader reports one reward per task, not which hard constraints passed, so the all-hard-pass column is our own checker's sign-off, not the grader's. "
         "Where it says yes and the score is low, the checker passed requirements the grader did not: our ledger missed what the grader tests, or the checker was too lenient.",
         "- Most tasks have one trial: the leaderboard runs three, and scores on the same task move between runs.", ""]
  (RESULTS / "SUMMARY.md").write_text("\n".join(md))
  (RESULTS / "summary.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
  print("\n".join(md[:20]))


if __name__ == "__main__":
  main()
