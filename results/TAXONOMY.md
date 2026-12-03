# Failure taxonomy and catch stories

How the harness lost points on the dev set, counted from our own run logs (`agent/ple-agent-harness.txt` beside each
results.json). No grader, test or solution file was opened. The grader reports one reward per task, so what the
grader tested is inferred from the task's brief and the score arithmetic, never read.

Base: version 1 of the harness on gemini-3.8-flash, the 26 tasks it measured (`results/20261130-*` and `20261201-*`,
mean 0.278). The last section says what version 2 changed in response and what the later runs showed.

## Headline

- **The checker almost never disagreed.** On the first pass it failed 23 of about 1,000 requirement checks (2.3%),
  spread over 5 tasks. After repair, all 26 runs signed off every hard requirement, yet the grader's mean was 0.278.
- **The gate failed on every gated task.** 10 co-authored tasks score `0.4p + 0.6·G·O`, where G is 1 only if every
  hard constraint holds. All 10 scored at most 0.36, so G was 0 every time and 60% of each score was never in reach.
  Our checker had passed every hard item on all 10.
- **Checks read the deliverable, not the inputs.** A median of 16% of checker commands named a project input file
  (0% on one task, 3% and 8% on others). The rest read only what the solver wrote.
- **Most of the time went unused.** Runs averaged 59 of the 360 minutes available, and none ran past 167.

## Taxonomy (a task can show several)

| Code | Failure | Tasks | Evidence |
|---|---|---|---|
| B | The checker confirms presence or self-consistency, not correctness: string and regex matches on the deliverable, never a value recomputed from the governing inputs | 24 of 26 | Strong: e.g. les-mesh "R4: Passed (7.52 / 7.5 present)"; wind checked a published verification example by finding "20.00 kips" in the PDF |
| F | The co-authored gate failed although every hard item signed off: the ledger was never reconciled with the constraint register the brief asks for, and nothing counted coverage against the stated family counts | 10 | Strong (score arithmetic) |
| D | The determination was never challenged: no pass asks what on the record contradicts the memo's conclusion | 10 | Medium: low scores and no challenge step |
| C | The ledger leans on form (file, format, addressee, date, signature), and the brief's explicit questions are not each an item with a sourced answer | about 8 | Medium (ledger text was not logged in full) |
| A | No way to see images: plan sheets given only as PNGs were decoded pixel by pixel with zlib and numpy | 3, plus 1 in part | Strong |
| E | Governing inputs never opened: the wind task's as-built scan and control targets, the seismic task's current roof plan and basis of design | 3, plus the 3 under A | Strong (0 commands named them) |
| H | Repair fixed the symptom: it moved a drawn sprinkler head to clear a clash check, and recheck looked only at the failed items | 2 | Strong for mep-routing |
| I | The harness overwrote the final message with its own bookkeeping, which the grader reads on rubric tasks | 2 explicit, every rubric task exposed | Medium |
| G | Stops when the checker is green, with most of the budget left | 26 | Strong |

No run was lost to a timeout, a full context window or a units error.

Found later, on claude-opus-5-5 with version 2:

| Code | Failure | Tasks | Evidence |
|---|---|---|---|
| J | Replies that ran to the output limit with no complete tool call (most likely one large file written in a single call) came back empty, and three empty turns in a row read as done: the solver stopped with the deliverable still the starter file | 3 of the first 9 measured | Strong for the effect: solver phases of 15 to 31 minutes with no command after the inputs were read; data-center-site-model scored 0 (1.0 on gemini-3.8-flash). Cause confirmed by the finish-reason log added in 6041ea8: on claude-opus-5-5 the cut-off turns carry 32,000 output tokens with no text and no reasoning, so the whole output went into one tool call the endpoint dropped unfinished, and the model repeats it after being told (data-hall-mep-routing-offset retry: 6 in a row). On glm-5.2 the same symptom is 32,000 tokens of reasoning |

## Catch stories

The checker found a real defect and repair fixed it. Paths are under `results/`.

1. **division-26-specifications**: 18 hard defects in one pass
   (`20261201-1032-ours-flash-rest/batch-3/.../division-26-specifications__HjYevGZ`).
   - The draft permitted aluminum conductors, against OPR 5.1 and IES-26 4.1.
   - It permitted MC and AC cable, against IES-26 4.4.
   - It specified a 3-wire switchboard and omitted the 1600 A main breaker shown on E-601 Rev C.
   - It kept MV cable testing that the scope excludes, and kept the Navy tailoring text.
   - One repair round fixed all 18, and the recheck passed 50 of 50. The score was still 0.19: the first draft
     missed 18 of 50 hard items, and what was fixed was only what the ledger had listed.
2. **cooling-water-flush-plan**: a procurement date that could not work
   (`20261201-1032-ours-flash-rest/batch-3/...TkM97gt`).
   - Chemical MO-500 was ordered on day -17 with a 21-day lead time, so it arrived on day 4. Stage C7 needed it on
     day 1 (R43).
   - Repair moved the order, and the recheck passed.
3. **data-hall-device-takeoff**: the wrong device in damp locations
   (`20261201-1032-ours-flash-rest/batch-2/...ZQczHAV`).
   - Receptacles in damp locations used the standard duplex DEV-DUP-20, where spec 26 20 00 2.3 and 3.3 require
     GFCI (R19, R20).
   - Repair swapped in DEV-GFCI-20, and the recheck passed.
4. **foundation-strategy**: the governing check mislabelled
   (`20261130-1434-ours-flash-all/batch-2/...vsg9jh3`).
   - Pad CR-P4 was labelled settlement-governed (0.776 in, 77.6% of the limit), while bearing was at 98.2% (R49).
   - Repair relabelled it bearing-governed, and the recheck passed.
5. **data-hall-mep-routing**: a cautionary one (`20261130-1434-ours-flash-all/batch-1/...sUj4CbQ`).
   - The checker caught two sprinklers penetrating columns by 50 mm (R16).
   - Repair moved a drawn sprinkler head from 16.2 to 15.8 m instead of correcting how the drawing had been read.
     The recheck passed and the task scored 0. Version 2 forbids repair from changing any given input.

## What version 2 changed in response

| Failure | Change in version 2 |
|---|---|
| B, D | A blind derive phase: an agent that may not read the deliverable works out the values and answers from the inputs first, and the checker compares the deliverable with them |
| C, F | The ledger copies gates, family counts and the brief's questions verbatim, and never writes an answer into an item |
| E | A sweep phase lists every project document no ledger item cites and sends an agent to account for each |
| A | A `view_image` tool for models that take images: PNG and JPG crops, PDF pages rendered in the container |
| H | Repair may not change inputs, and the recheck covers every hard exec item as well as the failed ones |
| I | The final message is the solver's own summary plus the corrections made after the independent check |
| J | A cut-off reply with no complete tool call tells the model nothing ran and to write large files in parts, and never counts as an empty turn (commit 6041ea8) |

What it did on gemini-3.8-flash, one trial on the 26 tasks both versions measured: 0.261 against 0.278 (standard
error of the difference 0.023), so no measurable change, at $0.95 more per task. The same model scores the same task
very differently from run to run (engineers-estimate-check 0.11 and 0.54), so one trial cannot separate versions this
close. On claude-opus-5-5, heat-rejection-life-cycle-cost scored 0.69, the first gated task above 0.4: the gate held.
`SUMMARY.md` has the current numbers for every model.
