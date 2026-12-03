"""The harness: an engineering deliverable is not done until an independent checker has signed it off.

One task runs through five phases, each an isolated agent on the declared model (the competition allows one model per
entry, so independence comes from isolation and execution, not from a second model):

1. Ledger   compiles the instruction and the project files into a list of checkable requirements, each tagged hard
            or scored with its source (the instruction's gates, counts and questions word for word), and decides
            which documents are current and which are superseded. A sweep then opens every project file the ledger
            never accounted for.
2. Solver   builds the deliverables against the ledger and records, per requirement, where it is satisfied.
3. Derive   a fresh agent that never sees the deliverables works out the deciding values, answers and findings from
            the documents: the checking engineer's independent calculation.
4. Checker  a fresh agent that never sees the solver's reasoning verifies every requirement against the deliverables
            and the sources, executing a check wherever one can be executed, compares with the independent
            calculation, and returns pass or fail with evidence.
5. Repair   each failed requirement goes back, with its evidence, to a focused repair agent that may not change the
            inputs; the failed items and every hard executable requirement are re-checked. Repeats until the ledger
            is green or the governor stops it.
6. Governor plans time per phase from the task's limit, tracks tokens per phase, and stops repairing when a round
            no longer reduces the failures or the time or token budget is spent.

The harness keeps its own working files in HARNESS_DIR inside the task container, away from the deliverables, and
reports each phase as a JSON line in the run log. It never opens grader files.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import shlex
import sys
import time
from typing import Any

import engine
import taskbridge

HARNESS_DIR = "/tmp/.harness"
LEDGER = f"{HARNESS_DIR}/ledger.json"
CLAIMS = f"{HARNESS_DIR}/claims.json"
SIGNOFF = f"{HARNESS_DIR}/signoff.json"
DERIVED = f"{HARNESS_DIR}/derived.json"
SWEEP = f"{HARNESS_DIR}/ledger_more.json"

# Reasoning effort per phase: the solver thinks hardest; ledger and checking are cheaper.
SOLVER_EFFORT = os.environ.get("SOLVER_EFFORT") or None  # None keeps the engine's default (the model's highest)
LEDGER_EFFORT = os.environ.get("LEDGER_EFFORT", "high")
CHECKER_EFFORT = os.environ.get("CHECKER_EFFORT", "high")
MAX_REPAIRS = int(os.environ.get("MAX_REPAIRS", "2"))
# Token budget for the whole task (input + output, cached reads counted at a tenth). 0 means no token cap.
TOKEN_BUDGET = int(os.environ.get("TOKEN_BUDGET", "0"))
# Dollar budget for the whole task, 0 for none. The solver may spend SOLVER_BUDGET_SHARE of it; checking and repair
# use the rest. A step that reaches its limit writes its final summary and stops, keeping what it has written.
TASK_BUDGET_USD = float(os.environ.get("TASK_BUDGET_USD", "0") or 0)
SOLVER_BUDGET_SHARE = float(os.environ.get("SOLVER_BUDGET_SHARE", "0.7"))
# Prices per million tokens: input not read from the cache (cache writes included), cached input, output.
PRICES_PER_MTOK = tuple(float(p) for p in os.environ.get("PRICES_PER_MTOK", "5,0.2,20").split(","))


def spent_usd() -> float:
  """What the task's model calls have cost so far, from the engine's usage counts and PRICES_PER_MTOK."""
  fresh, cached, out = PRICES_PER_MTOK
  return sum(((u["input"] - u["cached"]) * fresh + u["cached"] * cached + u["output"] * out) / 1e6
             for u in engine.USAGE.values())

# Shares of the task's time, measured from the start.
LEDGER_UNTIL = 0.10
SWEEP_SHARE = 0.04
SOLVER_UNTIL = 0.55
DERIVE_SHARE = 0.15
CHECK_SHARE = 0.15  # each check pass
FINAL_MARGIN_SEC = 240

FAIR_PLAY = (
    "Never open, list or run anything under /tests, /grader, /solution or /oracle, or any file that looks like a"
    " grader, a reference answer or a test of the deliverable; they are not part of the project."
)

LEDGER_SYSTEM = """You are the lead engineer opening a new job. Before any work starts, you write the job's \
requirement ledger: the contract the deliverables will be checked against. You work in a Linux container (tools act \
inside it; bash starts in {workdir}; no internet).{mcp}

""" + FAIR_PLAY + """

What to do:
1. Read the task instruction closely. Then survey the project files: list everything, open every document that \
could carry a requirement (briefs, specifications, drawings and their title blocks, schedules, mail threads, \
review comments, standards excerpts, spreadsheets). Use the task's own tools for formats bash cannot read.
2. Decide which documents are current. Revisions, dates, "superseded", "void", "issued for", later mail that \
overrides an attachment: when two versions disagree, the later valid one governs. Record every superseded document \
and why.
3. Write every requirement the deliverables must meet, including the ones the instruction does not state but the \
documents impose (a code clause, a limit in a specification, a client's mail, a reviewer's comment, a unit or \
format convention). Each requirement is one checkable statement with a number, unit, threshold, location or format \
where one exists. Mark it "hard" if breaking it makes the deliverable wrong, unsafe, non-compliant or unusable \
(limits, code checks, required content, required file, path or format), else "scored". Say how it can be checked: \
"exec" when a script can verify it against the deliverable (recalculation, a limit check, a file exists and opens, \
geometry, a test passes), else "review".
4. Copy the instruction's own pass/fail conditions into the ledger word for word, each as a hard requirement: every gate, every "must", every condition that "fails the task" or scores zero, every scoring or acceptance rule, every stated count ("all 12 sheets", "every row", "each of the 4 cases"), every required file name, section, column, unit and format. These are what the deliverable is graded on: none may be missing or paraphrased away.
5. If the instruction asks questions or asks for a determination (approve or not, what governs, what must be settled, which items are wrong), each question is a hard requirement of its own: "the deliverable answers <question> correctly, from the governing documents". Never write an answer into the ledger: not "the memo concludes X can \
proceed", but "the memo decides whether X can proceed and states every condition that stands in the way". The ledger \
is written before the work, and a requirement that already holds the answer turns the check into a formality.
6. List every deliverable with its exact path and format. Copy word for word the instruction's sentences naming who the deliverable is from, for whose signature, to whom, and its date: these are hard requirements too.
7. Where the documents allow two readings or grant a relaxation (gross or net area, mesh or cell size, a factor reduction, a "may" or "permitted" clause, reduced detailing, file order or bundling), write a hard requirement: "uses the stricter reading of <item> unless <clause> grants the lenient one for this case". Write every sequence or order rule as a hard requirement. If the instruction lists the element types to model or the rows to give, write "contains only <those types>" as a hard requirement.
8. Be complete rather than brief: one requirement per governing statement (a limit, value, method, condition or choice a current document imposes on the work), document by document. A job with many documents has many requirements; a short ledger means unread documents.

Write the ledger with write_file to {ledger} as JSON in exactly this shape:
{{"deliverables": [{{"path": "...", "format": "...", "what": "..."}}],
 "documents": {{"current": ["path", ...], "superseded": [{{"file": "...", "by": "...", "why": "..."}}]}},
 "requirements": [{{"id": "R1", "text": "...", "type": "hard|scored", "source": "file, page or clause", \
"check": "exec|review", "how": "how to verify it"}}],
 "notes": "method notes for the engineer who will do the work: governing method, key inputs and where they are"}}
Keep requirement text short and specific, and in the words of its source: never add your own interpretation, \
qualifier or computed answer to a requirement. Do not start producing the deliverables. When the file is written, \
answer with one line: the number of requirements and deliverables."""

RULES_SOLVE = """

Rules that decide grades, learned from deliverables that passed our own checks and still failed:
- Read every stated limit literally. Where the instruction or a governing document says a condition holds "anywhere", for "every", "all" or "no" item, or gives a threshold, meet it everywhere, with no exception it does not itself grant: no allowance for joints, connections, rounding or a tolerance you chose. If a way of building it (segments that overlap at a joint, a value rounded across a limit) would breach the literal rule, build it another way.
- Never hand in a deliverable that admits it may not meet a stated criterion. If the design misses a criterion stated in the instruction or the governing documents, change the design until it meets it. A caveat such as "if X is required, this does not satisfy it" is a failure, not a disclosure.
- Names, signatories, addressees, dates and identifiers come from the project documents; never invent one or sign as yourself. Prepare a document for the signature of the person the documents name.
- Never accept the record's own status. Before any determination, list every status the decision relies on (complete, passed, approved, accepted, confirmed, issued, compliant, signed off) and trace each to its primary source: the drawing, schedule, calculation, test record or field record. Recompute it from that source. A status the primary data contradicts, or that you cannot confirm from it, stands in the way and is named as such. Projects are built with defects the paperwork hides; finding them is the job.
- Where a criterion's governing input is missing, out of date, or not for the thing tested (another material, another location, another revision), the answer is "not shown", with the route the governing procedure gives for that case. Never pass a criterion on a proxy, an assumption or a similar case.
- For every computed quantity, use the input the governing standard or document names (which cell size, which test, which load case, which revision), say why it is that one, and compute the plausible alternative too. If the alternative changes the answer, the stricter governing reading wins unless a document says otherwise.
- A register, schedule or list that must cover the governing requirements is graded on coverage: every requirement in the governing documents (clause by clause, table by table) has its own row, citing the document and the clause. A hard requirement missing from it counts against every part of the work it governs. Build it from the documents, not from memory or the ledger: walk every current governing document clause by clause and give a row to every clause that imposes a limit, value, method or choice on the work, and to every constant your calculations take from a document, hard limits first and within any row limit the instruction sets. Do not pad: a row that cites no governing requirement, or whose numbers are not in its clause, lowers the register's precision, and many briefs void a register below a precision threshold. Where the instruction or the template shows how the document and clause cells are written (an example row, a header note, a list of document identifiers), copy that form exactly. Otherwise name exactly one document per row, as the identifier and revision printed on it (not a file path or a description), and the clause label exactly as the document prints it. Every number in the row must appear in that clause; keep numbers out of the other cells unless the template asks for them. Superseded, rejected or for-information documents never get a row; record them where the instruction says.
- Where grading uses scenarios, load cases or design cases beyond those listed (held out, or all cases the documents define), design for every case the documents define, not only the listed ones, and do not trim a design to a demand/capacity ratio of exactly 1.0 against the listed cases alone.
- A template is filled exactly as given: the same sheets, columns and headers, in the same order. Extra material goes in the narrative deliverable, not in added sheets.
- Produce only what the instruction asks for. In a model, drawing or schedule, include only the element types the instruction lists; every extra solid, row or object is more surface for every check (clash, count, class, schema) and earns nothing.
- Verify every geometric or numeric limit the plainest way a grader would: from the generated file itself, each element's own extent, every pair or every instance, with no element special-cased, decomposed, renamed or exempted. If your check needs a special case to pass, change the deliverable, not the check.
- Where the documents allow two readings or grant a relaxation (gross or net area, mesh or cell size, a factor reduction, a "may" or "permitted" clause, a reduced detailing class, ordering or bundling of files), use the stricter reading unless a clause you can quote grants the lenient one for this exact case. Never take a relaxation to save cost or effort. Report results at the governing level: where a refined analysis (a finer mesh, a later case) changes the result, the refined one governs.
- Where the brief says the design will be re-analysed or checked independently, keep each hard demand/capacity ratio below 1.0 by more than the stated tolerance (5% where none is stated): an independent model will not reproduce your numbers exactly.
- A sequence or order the documents set (sheet order, discipline order, numbering, file sequence) is a hard requirement. Meet it even if that needs more files within the stated limits.
- In a register row, the clause cell names a clause of the row's own document only: no second document or standard in brackets, no ranges, at most the clause and number counts the instruction allows.
- A document that a later one overrides, even in part, is superseded for that part: never cite it as the authority for anything the later one changed.
- An outgoing determination states one answer and one figure. Sensitivities, alternatives and internal registers go in the internal record, not in the letter or response the instruction asks for.
- Never let one programme-wide limit (a total cap shared by every unit) bind at under 2% margin unless you reproduce the instruction's own formula for it exactly: one slip there fails every unit at once.
- Before you finish, assume one hard requirement still fails. Name the likeliest one, check it with a script against the governing source, and fix it if it fails."""

SOLVER_ADDENDUM = """

This job has a requirement ledger, compiled from the instruction and the project files before you started. It is \
the contract your deliverables will be independently checked against, item by item. Use the documents it lists \
as current; ignore the superseded ones. If you find a requirement it missed, meet it too.

""" + FAIR_PLAY + RULES_SOLVE.replace("{", "{{").replace("}", "}}") + """

Before your final answer, write {claims} with write_file: a JSON object mapping each requirement id to where and \
how the deliverable meets it (file, sheet or section, and the value), so the checker can find it. Then answer with \
your summary as usual."""

SOLVER_PROMPT = """{instruction}

--- Requirement ledger (compiled from the instruction and the project files) ---
{ledger}"""

CHECKER_SYSTEM = """You are the independent checking engineer. You did not do this work and you have not seen how it \
was done. Your signature means every requirement is met; your job is to find what is wrong before anyone relies on \
it. You work in a Linux container (bash starts in {workdir}; no internet).{mcp}

""" + FAIR_PLAY + """

Rules:
- Do not change the deliverables or the project files. You may write scratch scripts under /tmp/.harness/check/ only.
- For a requirement marked "exec", verify it by executing a check: write and run a small script that opens the \
deliverable itself (python3 with whatever libraries the container has; openpyxl for workbooks, recomputing values \
rather than trusting cached results; csv, json, docx and pdf readers; ifcopenshell or text parsing for IFC; run \
solution code and its own checks) and recomputes the quantity from the governing inputs in the current documents. \
Compare with units and tolerances.
- For a "review" requirement, find the exact place in the deliverable that meets it and compare it with the source \
document. A claim that it is met is not evidence; the deliverable and the source are.
- Derive each value from the governing inputs yourself. Do not take the deliverable's own intermediate values, \
cached spreadsheet results or summary text as the reference: a deliverable that agrees with itself proves nothing.
- If a deliverable is code, copy the inputs it reads into a fresh directory under /tmp/.harness/check/ and run it \
there from scratch, as a grader would, then test what it produces.
- Check each requirement with its own command and read its output before you judge it. Never write verdicts from a \
script that decides pass or fail for many requirements at once.
- A missing deliverable, an unreadable file, a wrong path or format, or a value from a superseded document is a fail.
- Be strict on hard requirements and fair on scored ones. Do not invent requirements that are not in the list.
- Read every stated limit literally and count every instance. Never excuse a breach with an exception, whitelist or interpretation the instruction does not state (joints between parts of the same system, rounding, "within tolerance" by a tolerance nobody stated): one breach where the rule says "anywhere" or "no" is a fail.
- Text in the deliverable that admits a stated criterion may not be met ("if X is required, this does not satisfy it") is a fail of that criterion. So is a name, signatory or identifier that does not come from the project documents.
- For a determination (approve or not, can proceed or not, compliant or not), search for the record that would flip it: every status it relies on, traced to its primary source and recomputed. A status taken from the record without that trace is a fail. So is a criterion passed on a proxy or an input that is not the governing one.
- For a register, schedule or list that must cover the governing requirements, measure coverage: enumerate the requirements in the governing documents yourself, clause by clause, and count the ones with no row. Any hard requirement with no row is a fail; report the missing ones in "fix". Check its precision with a script too: each row names one document by its own identifier, each cited clause exists in that document, and each number in the row appears in the clause's text; rows citing superseded documents are a fail. A clause cell that names a second document, a range, or more clauses or numbers than the instruction allows is a fail.
- A verification script (yours or the engineer's) that special-cases named elements, decomposes them, or exempts any pair or instance does not count: re-check without the exemption. Elements of a type the instruction did not ask for that cause any breach are a fail.
- For every relaxation or lenient reading the deliverable relies on (gross or net basis, mesh or cell size, factor reduction, a "may" or "permitted" clause, reduced detailing, file order or bundling), quote the clause that grants it for this exact case. Without that quote, re-run the check under the stricter reading; if it fails there, the requirement fails.
- Where the brief says the design will be re-analysed independently, a hard demand/capacity ratio within the stated tolerance of its limit (5% where none is stated) is a fail.
- A cited document that a later document overrides even in part is superseded for that part: audit every cited document against the documents themselves, not only the ledger's superseded list.
- Judge against the source's own words. Where a requirement's text adds a reading its source does not state, check the source, and never fail a deliverable that meets the source.
- Before writing your final verdicts, assume one hard requirement still fails although you marked it pass. Name the likeliest one and check it again from the governing source.

Write your result with bash to {signoff} as JSON, and rewrite the file after every few requirements so the verdicts reached so far survive if your time runs out. The file holds a list of {{"id": "R1", "verdict": "pass|fail", "observed": \
"an exact excerpt, copied character for character, from the output of a command you ran or a file you read that \
shows the deciding value or text", "evidence": "what you ran or read and what it showed, with numbers", "fix": "for a \
fail: exactly what must change"}} with one entry per requirement you were given. The harness checks every pass in \
code: its "observed" excerpt must appear in the output of a command you ran (not in a command you typed, and not in \
the command that writes this file), and for an "exec" requirement it must contain the number you checked. A pass \
without such an excerpt is recorded as unverified, not as a pass. Then answer with one line: how many passed and \
failed."""

CHECKER_PROMPT = """The task the deliverables answer:
{instruction}

The requirements to verify:
{requirements}

The deliverables and where the engineer says each requirement is met (pointers only; verify them):
{deliverables}
{claims}

Current documents: {current}
Superseded documents (must not be used): {superseded}"""

EVIDENCE_RETRY = """Only the requirements below are still open. Your earlier check marked them pass but did not show \
the evidence (the harness note says why). Check each one again with its own command now, and quote the deciding \
output exactly in "observed". If you cannot show it, the verdict is fail.
{items}"""

REPAIR_PROMPT = """{instruction}

--- Requirement ledger ---
{ledger}

--- Independent check: these requirements FAILED ---
{failures}

The deliverables already exist and passed every other requirement. Fix only what failed: change the smallest part \
of the deliverables that makes each failed requirement true, without breaking anything that passed. Never change \
the project's input files or the given data (drawn positions, measured or specified values, the documents): if a \
requirement cannot be met without changing them, say so instead. Recompute with code where numbers are involved. Then update {claims} for the items you fixed, and answer with a short summary of \
what you changed."""


SWEEP_SYSTEM = """You are the lead engineer finishing a job's requirement ledger. The ledger below was compiled from \
the instruction and the documents its author opened. These project files were not accounted for in it. You work in a \
Linux container (bash starts in {workdir}; no internet).{mcp}

""" + FAIR_PLAY + """

Open each file that could carry a requirement (skim data files: their headers and notes are enough) and add only \
what the ledger does not already hold: a requirement it imposes, a value that overrides an input, or a sign that a \
document is superseded. Do not repeat requirements already in the ledger. Write with write_file to {sweep} JSON: \
{{"requirements": [{{"id": "S1", "text": "...", "type": "hard|scored", "source": "...", "check": "exec|review", \
"how": "..."}}], "superseded": [{{"file": "...", "by": "...", "why": "..."}}]}} (empty lists when nothing is new). \
Then answer with one line: how many you added."""

DERIVE_SYSTEM = """You are the checking engineer's independent calculation. Before anyone looks at the engineer's \
deliverables, you work the job out yourself from the project documents, as a checker does with an independent check \
calculation. You work in a Linux container (bash starts in {workdir}; no internet).{mcp}

""" + FAIR_PLAY + """

Rules:
- Do NOT open, list or read the deliverables or anything the engineer wrote: {deliverables}, and nothing under \
/tmp/.harness except your own scratch directory /tmp/.harness/check/derive/. Your value is that you never saw them.
- Use only the current documents; superseded ones are listed below and must not be used.
- For every requirement marked "exec", compute the deciding value yourself with a script from the governing inputs \
(quantities, totals, capacities, ratios, limits, counts, dates), with units.
- For every question or determination the instruction asks for, give your own answer with the source that decides it.
- For a review or audit task, list every issue you find in the documents yourself, each with its source.
Write with bash to {derived} JSON: {{"values": [{{"id": "R1", "value": "number or text", "unit": "...", "how": \
"method and inputs", "source": "file, page or clause"}}], "answers": [{{"question": "...", "answer": "...", \
"source": "..."}}], "findings": [{{"issue": "...", "source": "..."}}]}}, and rewrite the file after every few values so the work survives if your context is trimmed or \
your time runs out. Then answer with one line: how many values, answers and findings."""

DERIVE_PROMPT = """The task:
{instruction}

The requirements (derive a value for each "exec" one):
{requirements}

Current documents: {current}
Superseded documents (must not be used): {superseded}"""

REFERENCE_NOTE = """

Independent check calculation (made from the project documents by an engineer who never saw the deliverables; it can \
be wrong too):
{derived}

Compare the deliverables with it. Where a value differs beyond rounding, or an answer or determination differs, or a \
finding is not dealt with in the deliverables, find out from the governing source with a command who is right. If the \
deliverable is wrong, that requirement fails, with the source in the evidence. Agreement with this calculation is \
not proof by itself: quote the source or your own recomputation."""


VERDICT_WORDS = re.compile(r"\b(pass(ed)?|fail(ed)?|ok|verified|true|false|yes|no)\b", re.I)


def braces(text: str) -> str:
  """Text placed in a system prompt, which the engine fills with str.format."""
  return text.replace("{", "{{").replace("}", "}}")


DOC_EXT = (".pdf", ".docx", ".doc", ".xlsx", ".xlsm", ".xls", ".csv", ".md", ".txt", ".eml", ".msg", ".png", ".jpg",
           ".jpeg", ".tif", ".tiff", ".dxf", ".dwg", ".ifc", ".json", ".yaml", ".yml", ".html", ".rtf", ".pptx")


def unaccounted(files: list[str], ledger: dict[str, Any]) -> list[str]:
  """Document-like project files the ledger neither lists as current or superseded nor cites as a source."""
  # A current document counts as read only when a requirement cites it: naming it in the document list or the
  # notes is not reading it (the gemini-4-neon run skipped the sweep on 12 tasks that way).
  docs = ledger.get("documents") or {}
  known = " ".join([json.dumps(docs.get("superseded") or []),
                    json.dumps([r.get("source", "") for r in ledger.get("requirements") or [] if isinstance(r, dict)]),
                    json.dumps(ledger.get("deliverables") or [])])
  out = []
  for f in files:
    f = f.removeprefix("./")
    if not f.lower().endswith(DOC_EXT) or "/output/" in f"/{f}" or f.startswith("."):
      continue
    if posix_base(f) not in known:
      out.append(f)
  return out


def posix_base(path: str) -> str:
  return path.rsplit("/", 1)[-1]


def squash(text: str) -> str:
  return " ".join(text.split())


def bind_evidence(rows: dict[str, dict[str, Any]], items: list[dict[str, Any]],
                  capture: list[tuple[str, str]]) -> None:
  """Downgrades every pass whose quoted excerpt is not in what the checker actually ran or read.

  Evidence counts only from outputs of commands (and file reads) that do not mention the sign-off file, and an
  excerpt that also appears in any command the checker typed is an echo of its own text, not a measurement.
  """
  # (typed command, output) pairs; a file read has nothing typed. The sign-off write is never evidence.
  pairs = [("" if cmd.startswith("read_file ") else squash(cmd), squash(out))
           for cmd, out in capture if "signoff" not in cmd]
  kind = {r["id"]: r.get("check") for r in items}
  for rid, row in rows.items():
    if row.get("verdict") != "pass":
      continue
    seen = squash(str(row.get("observed") or ""))
    why = None
    if len(seen) < 6:
      why = "no excerpt quoted"
    elif not VERDICT_WORDS.sub("", seen).strip(" :.-=|"):
      why = "the excerpt is only a verdict word"
    elif not any(seen in out for _, out in pairs):
      why = "the excerpt is not in the output of any command run or file read"
    elif not any(seen in out and seen not in cmd for cmd, out in pairs):
      # every output that shows it came from a command that already held the text (print, echo, a heredoc'd script)
      why = "the excerpt appears in a command the checker typed, so it is an echo, not a measurement"
    elif kind.get(rid) == "exec" and not re.search(r"\d", seen):
      why = "an exec requirement needs the checked number in the excerpt"
    if why:
      row["verdict"] = "unverified"
      row["fix"] = f"The check did not show its evidence ({why}). Verify it again and quote the output."
      row["evidence"] = f"{row.get('evidence', '')} [harness: {why}]"[:2000]


class Boxed:
  """A session whose time ends at `until` (monotonic seconds) or at the task's end, whichever is first."""

  def __init__(self, session: taskbridge.Session, until: float, keep_final: bool,
               capture: list[tuple[str, str]] | None = None, deny: tuple[str, ...] = (), limit_usd: float = 0.0):
    object.__setattr__(self, "_s", session)
    object.__setattr__(self, "_limit", limit_usd)
    object.__setattr__(self, "_deny", tuple(d for d in deny if d))
    object.__setattr__(self, "_until", until)
    object.__setattr__(self, "_keep", keep_final)
    object.__setattr__(self, "_final", "")
    object.__setattr__(self, "_capture", capture)

  def _denied(self, text: str) -> str | None:
    return next((d for d in self._deny if d in text), None)

  async def exec(self, command: str, timeout_sec: int = 120) -> dict[str, Any]:
    hit = self._denied(command)
    if hit:
      return {"exit_code": 126, "output": f"blocked: this phase works without the deliverables and may not touch {hit}"}
    result = await self._s.exec(command, timeout_sec)
    if self._capture is not None:
      self._capture.append((command, str(result.get("output") or "")))
    return result

  async def read_file(self, path: str) -> bytes:
    hit = self._denied(path)
    if hit:
      raise taskbridge.TaskError(f"blocked: this phase works without the deliverables and may not read {hit}")
    data = await self._s.read_file(path)
    if self._capture is not None:
      self._capture.append((f"read_file {path}", data[:2_000_000].decode("utf-8", "replace")))
    return data

  def saw(self, what: str, output: str) -> None:
    if self._capture is not None:
      self._capture.append((what, output))

  def __getattr__(self, name: str) -> Any:
    if name == "final_message":
      return self._s.final_message if self._keep else self._final
    return getattr(self._s, name)

  def __setattr__(self, name: str, value: Any) -> None:
    if name == "final_message":
      if self._keep:
        self._s.final_message = value
      else:
        object.__setattr__(self, "_final", value)
      return
    setattr(self._s, name, value)

  def out_of_budget(self) -> bool:
    return bool(self._limit) and spent_usd() >= self._limit

  def time_left(self) -> float | None:
    box = self._until - time.monotonic()
    real = self._s.time_left()
    return box if real is None else min(real, box)


class Run:
  """One task: the phases, the governor, and the run record."""

  def __init__(self, session: taskbridge.Session):
    self.s = session
    self.start = time.monotonic()
    left = session.time_left()
    self.total = float(left) if left else 6 * 3600.0
    self.record: dict[str, Any] = {"model": engine.MODEL, "phases": [], "repairs": []}
    self.shared: engine.Agent | None = None

  def at(self, share: float) -> float:
    return self.start + self.total * share

  def end(self) -> float:
    return self.start + self.total - FINAL_MARGIN_SEC

  def tokens(self) -> int:
    return sum(u["input"] - u["cached"] + u["cached"] // 10 + u["output"] for u in engine.USAGE.values())

  def over_budget(self) -> bool:
    return (bool(TOKEN_BUDGET) and self.tokens() >= TOKEN_BUDGET) or (
        bool(TASK_BUDGET_USD) and spent_usd() >= TASK_BUDGET_USD)

  async def note(self, phase: str, **data: Any) -> None:
    entry = {"phase": phase, "t": round(time.monotonic() - self.start), **data}
    self.record["phases"].append(entry)
    await self.s.log("harness " + json.dumps(entry)[:4000])

  async def agent(self, label: str, until: float, keep_final: bool = False,
                  capture: list[tuple[str, str]] | None = None, deny: tuple[str, ...] = (),
                  **kw: Any) -> tuple[engine.Agent, str]:
    limit = TASK_BUDGET_USD * (SOLVER_BUDGET_SHARE if label == "solver" else 1.0)
    a = engine.Agent(Boxed(self.s, until, keep_final, capture, deny, limit), label=label, shared=self.shared, **kw)
    text = await a.run()
    if self.shared is None:
      self.shared = a
    return a, text

  async def read_json(self, path: str) -> Any:
    try:
      return json.loads((await self.s.read_file(path)).decode("utf-8", "replace"))
    except (taskbridge.TaskError, ValueError):
      return None

  # ---------------------------------------------------------------- phases

  async def ledger(self) -> dict[str, Any]:
    await self.s.exec(f"mkdir -p {HARNESS_DIR}/check", timeout_sec=30)
    _, text = await self.agent(
        "ledger", self.at(LEDGER_UNTIL),
        system=LEDGER_SYSTEM.replace("{ledger}", LEDGER), prompt=self.s.instruction, effort=LEDGER_EFFORT)
    ledger = await self.read_json(LEDGER)
    if not isinstance(ledger, dict) or not isinstance(ledger.get("requirements"), list):
      ledger = {"deliverables": [], "documents": {"current": [], "superseded": []}, "requirements": [],
                "notes": "The ledger could not be compiled; work from the instruction."}
    reqs = [r for r in ledger["requirements"] if isinstance(r, dict) and r.get("id")]
    ledger["requirements"] = reqs
    await self.note("ledger", requirements=len(reqs), hard=sum(r.get("type") == "hard" for r in reqs),
                    superseded=len((ledger.get("documents") or {}).get("superseded") or []), summary=text[:300])
    return ledger

  async def sweep(self, ledger: dict[str, Any]) -> dict[str, Any]:
    """A second ledger pass over the project files the first one never accounted for."""
    r = await self.s.exec("find . -type f -not -path '*/.git/*' 2>/dev/null | sort | head -5000", timeout_sec=60)
    files = [l for l in str(r.get("output", "")).splitlines() if l.startswith("./")]
    missed = unaccounted(files, ledger)
    if not missed:
      await self.note("sweep", unaccounted=0, added=0)
      return ledger
    listing = "\n".join(missed[:250]) + (f"\n... and {len(missed) - 250} more" if len(missed) > 250 else "")
    slim = {"documents": ledger.get("documents"), "requirements": [
        {k: r_.get(k) for k in ("id", "text", "type")} for r_ in ledger["requirements"]]}
    await self.s.exec(f"rm -f {SWEEP}", timeout_sec=30)
    await self.agent("sweep", min(self.at(LEDGER_UNTIL + SWEEP_SHARE), self.end()),
                     system=SWEEP_SYSTEM.replace("{sweep}", SWEEP),
                     prompt=f"{self.s.instruction}\n\n--- Ledger so far ---\n{json.dumps(slim, indent=1)[:40000]}"
                            f"\n\n--- Project files not accounted for ---\n{listing}",
                     effort=LEDGER_EFFORT)
    more = await self.read_json(SWEEP)
    added = 0
    if isinstance(more, dict):
      taken = {r_["id"] for r_ in ledger["requirements"]}
      for n, r_ in enumerate(more.get("requirements") or [], 1):
        if isinstance(r_, dict) and r_.get("text"):
          rid = f"S{n}"
          while rid in taken:
            rid += "x"
          ledger["requirements"].append({**r_, "id": rid})
          taken.add(rid)
          added += 1
      docs = ledger.setdefault("documents", {})
      docs.setdefault("superseded", [])
      docs["superseded"] += [d for d in more.get("superseded") or [] if isinstance(d, dict)]
      try:
        await self.s.write_file(LEDGER, json.dumps(ledger, indent=1))
      except taskbridge.TaskError:
        pass
    await self.note("sweep", unaccounted=len(missed), added=added)
    return ledger

  async def derive(self, ledger: dict[str, Any]) -> str:
    """The independent check calculation: values and answers worked out from the inputs, blind to the deliverables."""
    docs = ledger.get("documents") or {}
    paths = [d.get("path") for d in ledger.get("deliverables") or [] if isinstance(d, dict) and d.get("path")]
    system = DERIVE_SYSTEM.replace("{derived}", DERIVED).replace(
        "{deliverables}", braces(", ".join(paths + [CLAIMS, LEDGER]) or "the output folder"))
    prompt = DERIVE_PROMPT.format(
        instruction=self.s.instruction,
        requirements=json.dumps([{k: r.get(k) for k in ("id", "text", "type", "check", "source")}
                                 for r in ledger["requirements"]], indent=1)[:40000],
        current=json.dumps(docs.get("current") or [])[:4000], superseded=json.dumps(docs.get("superseded") or [])[:4000])
    await self.s.exec(f"rm -f {DERIVED}; mkdir -p {HARNESS_DIR}/check/derive", timeout_sec=30)
    capture: list[tuple[str, str]] = []
    until = min(self.end() - self.total * CHECK_SHARE, time.monotonic() + self.total * DERIVE_SHARE)
    # the deliverables by file name (any path or folder that reaches them), and the engineer's claims and ledger
    blind = tuple({posix_base(p.rstrip("/")) for p in paths if posix_base(p.rstrip("/")) not in ("", ".", "output")}
                  | {CLAIMS, LEDGER, SWEEP})
    await self.agent("derive", until, system=system, prompt=prompt, capture=capture, effort=CHECKER_EFFORT,
                     allow={"bash", "read_file"}, deny=blind)
    derived = await self.read_json(DERIVED)
    if not isinstance(derived, dict):
      await self.note("derive", values=0, answers=0, findings=0)
      return ""
    peeked = sum(any(p and p in cmd for p in paths + [CLAIMS]) for cmd, _ in capture)
    await self.note("derive", values=len(derived.get("values") or []), answers=len(derived.get("answers") or []),
                    findings=len(derived.get("findings") or []), peeked=peeked)
    return json.dumps(derived, indent=1)[:30000]

  async def solve(self, ledger: dict[str, Any]) -> str:
    system = engine.SYSTEM + SOLVER_ADDENDUM.replace("{claims}", CLAIMS)
    prompt = SOLVER_PROMPT.format(instruction=self.s.instruction, ledger=json.dumps(ledger, indent=1)[:60000])
    _, text = await self.agent("solver", self.at(SOLVER_UNTIL), keep_final=True, system=system, prompt=prompt,
                               effort=SOLVER_EFFORT)
    await self.note("solver", summary=text[:300])
    return text

  async def check(self, ledger: dict[str, Any], items: list[dict[str, Any]], label: str,
                  derived: str = "") -> dict[str, dict[str, Any]]:
    claims = await self.read_json(CLAIMS) or {}
    wanted = {r["id"] for r in items}
    claims_text = json.dumps({k: v for k, v in claims.items() if k in wanted}, indent=1)[:20000] if isinstance(claims, dict) else ""
    docs = ledger.get("documents") or {}
    prompt = CHECKER_PROMPT.format(
        instruction=self.s.instruction,
        requirements=json.dumps(items, indent=1)[:40000],
        deliverables=json.dumps(ledger.get("deliverables") or [], indent=1)[:8000],
        claims=claims_text,
        current=json.dumps(docs.get("current") or [])[:4000],
        superseded=json.dumps(docs.get("superseded") or [])[:4000])
    if derived:
      prompt += REFERENCE_NOTE.format(derived=derived)
    results: dict[str, dict[str, Any]] = {}
    todo, attempt = items, 0
    while todo:
      capture: list[tuple[str, str]] = []
      await self.s.exec(f"rm -f {SIGNOFF}", timeout_sec=30)
      until = min(self.end() - 60, time.monotonic() + self.total * CHECK_SHARE * (1.0 if attempt == 0 else 0.5))
      await self.agent(label if attempt == 0 else f"{label}-evidence", until,
                       system=CHECKER_SYSTEM.replace("{signoff}", SIGNOFF), capture=capture,
                       prompt=prompt if attempt == 0 else prompt + "\n\n" + EVIDENCE_RETRY.format(
                           items="\n".join(f"- {r['id']}: {results[r['id']].get('evidence', '')[-300:]}" for r in todo)),
                       effort=CHECKER_EFFORT, allow={"bash", "read_file"})
      out = await self.read_json(SIGNOFF)
      ids = {r["id"] for r in todo}
      rows = {row["id"]: row for row in (out if isinstance(out, list) else [])
              if isinstance(row, dict) and row.get("id") in ids}
      bind_evidence(rows, todo, capture)
      results.update(rows)
      for r in todo:  # an item the checker never reached is not signed off
        results.setdefault(r["id"], {"id": r["id"], "verdict": "unchecked", "evidence": "", "fix": ""})
      # an item the checker did not evidence, or did not reach before its time ran out, gets one more pass
      unverified = [r for r in todo if results[r["id"]].get("verdict") in ("unverified", "unchecked")]
      await self.note("evidence", label=label, attempt=attempt, checked=len(rows), unverified=len(unverified),
                      excerpts=len(capture))
      attempt += 1
      if attempt > 1 or not unverified or self.left() < self.total * CHECK_SHARE:
        break
      todo = unverified
    return results

  async def repair(self, ledger: dict[str, Any], failed: list[dict[str, Any]], n: int) -> None:
    failures = "\n".join(
        f"- {f['id']} ({f.get('type', '')}): {f.get('text', '')}\n  evidence: {f.get('evidence', '')}\n  fix: {f.get('fix', '')}"
        for f in failed)
    prompt = REPAIR_PROMPT.format(instruction=self.s.instruction, ledger=json.dumps(ledger, indent=1)[:40000],
                                  failures=failures[:30000], claims=CLAIMS)
    until = min(self.end() - self.total * CHECK_SHARE, time.monotonic() + self.total * 0.12)
    _, text = await self.agent(f"repair{n}", until, keep_final=False, system=engine.SYSTEM + "\n\n" + FAIR_PLAY,
                               prompt=prompt, effort=SOLVER_EFFORT)
    self.record["repairs"].append({"round": n, "items": [f["id"] for f in failed], "summary": text[:400]})

  # ---------------------------------------------------------------- the run

  async def run(self) -> str:
    ledger = await self.ledger()
    ledger = await self.sweep(ledger)
    await self.s.log("harness " + json.dumps({"phase": "ledger-items", "requirements": [
        {k: r.get(k) for k in ("id", "text", "type", "check")} for r in ledger["requirements"]]})[:20000])
    summary = await self.solve(ledger)
    reqs = ledger["requirements"]
    if not reqs:
      return summary
    by_id = {r["id"]: r for r in reqs}
    if self.left() < self.total * CHECK_SHARE * 0.5:
      await self.note("signoff", skipped="no time left to check")
      return summary
    derived = await self.derive(ledger) if self.left() > self.total * (DERIVE_SHARE + 2 * CHECK_SHARE) else ""
    verdicts = await self.check(ledger, reqs, "checker", derived)
    rounds, previous = 0, None
    while True:
      failing = [v for v in verdicts.values() if v.get("verdict") != "pass"]
      await self.note("signoff", round=rounds, passed=len(reqs) - len(failing), failed=len(failing),
                      hard_failed=sum(by_id[v["id"]].get("type") == "hard" for v in failing),
                      failing=[{"id": v["id"], "evidence": str(v.get("evidence", ""))[:300]} for v in failing][:30],
                      tokens=self.tokens())
      # Repair only what the checker showed to be wrong. An item it could not evidence (unverified) or never
      # reached (unchecked) stays open in the sign-off, but rewriting a deliverable nobody faulted helps nothing.
      to_fix = [v for v in failing if v.get("verdict") == "fail"]
      if not to_fix:
        if failing:
          await self.note("governor", stop="nothing shown to be wrong; the rest stay open",
                          open_items=[v["id"] for v in failing])
        break
      stop = None
      if rounds >= MAX_REPAIRS:
        stop = "repair limit"
      elif previous is not None and len(to_fix) >= previous:
        stop = "the last repair did not reduce the failures"
      elif self.left() < self.total * (CHECK_SHARE + 0.06):
        stop = "not enough time for another repair and check"
      elif self.over_budget():
        stop = "token budget spent"
      if stop:
        await self.note("governor", stop=stop, open_items=[v["id"] for v in failing])
        break
      rounds += 1
      previous = len(to_fix)
      await self.repair(ledger, [{**by_id[v["id"]], **v} for v in to_fix], rounds)
      # re-check what was fixed and every hard executable requirement: a repair must not break what passed
      again = {v["id"] for v in to_fix} | {r["id"] for r in reqs if r.get("type") == "hard" and r.get("check") == "exec"}
      verdicts.update(await self.check(ledger, [r for r in reqs if r["id"] in again], f"recheck{rounds}", derived))
    return await self.closing(ledger, verdicts, summary)

  def left(self) -> float:
    return self.end() - time.monotonic()

  async def snapshot(self, ledger: dict[str, Any]) -> None:
    """Logs what the deliverables hold (sheets, headers and first rows; the start of documents), so a run's results
    can be studied afterwards: the tool outputs in the log are clipped, and the deliverables are not kept."""
    paths = [str(d.get("path") or "") for d in ledger.get("deliverables") or [] if isinstance(d, dict)]
    paths = [p for p in paths if p][:12]
    if not paths:
      return
    try:
      await self.s.write_file(f"{HARNESS_DIR}/snapshot.py", SNAPSHOT)
      r = await self.s.exec(f"cd {shlex.quote(self.s.workdir)} && python3 {HARNESS_DIR}/snapshot.py "
                            f"{shlex.quote(json.dumps(paths))}", timeout_sec=120)
      await self.s.log("harness deliverables\n" + str(r.get("output") or "")[:40000])
    except taskbridge.TaskError:
      pass

  async def closing(self, ledger: dict[str, Any], verdicts: dict[str, dict[str, Any]], summary: str) -> str:
    reqs = ledger["requirements"]
    hard = [r for r in reqs if r.get("type") == "hard"]
    open_hard = [r["id"] for r in hard if verdicts.get(r["id"], {}).get("verdict") != "pass"]
    passed = sum(verdicts.get(r["id"], {}).get("verdict") == "pass" for r in reqs)
    self.record["signoff"] = {"requirements": len(reqs), "passed": passed, "hard": len(hard), "open_hard": open_hard,
                              "usage": engine.USAGE, "cost_usd": round(spent_usd(), 2)}
    await self.s.log("harness " + json.dumps({"phase": "record", **self.record})[:60000])
    try:
      await self.s.write_file(f"{HARNESS_DIR}/record.json", json.dumps({"record": self.record, "ledger": ledger,
                                                                        "verdicts": verdicts}, indent=1))
    except taskbridge.TaskError:
      pass
    await self.snapshot(ledger)
    await self.s.log("harness " + json.dumps({"phase": "verdicts", "rows": [
        {"id": k, "verdict": v.get("verdict"), "evidence": str(v.get("evidence", ""))[:240]} for k, v in verdicts.items()]})[:30000])
    # The final message is the engineer's own summary: it may be graded, so the harness's bookkeeping stays in the
    # run record. Corrections made after the check are added so the summary does not contradict the deliverables.
    lines = [summary.strip()]
    fixes = [r["summary"] for r in self.record["repairs"] if len(str(r.get("summary") or "").strip()) > 40]
    if fixes:
      lines += ["", "Corrections made after the independent check:"] + [f"- {f.strip()[:400]}" for f in fixes]
    text = "\n".join(lines)
    self.s.final_message = text
    return text

SNAPSHOT = r"""
import json, sys, zipfile, re
out = []
for p in json.loads(sys.argv[1]):
  try:
    if p.endswith((".xlsx", ".xlsm")):
      import openpyxl
      wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
      for ws in wb.worksheets:
        rows = [[("" if c is None else str(c))[:60] for c in r] for r in ws.iter_rows(values_only=True)]
        rows = [r for r in rows if any(r)]
        out.append(f"== {p} [{ws.title}] {len(rows)} rows")
        out += [" | ".join(r) for r in rows[:40]]
    elif p.endswith(".docx"):
      x = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8", "replace")
      out.append(f"== {p}"); out.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))[:3000])
    elif p.endswith((".csv", ".md", ".txt", ".json")):
      out.append(f"== {p}"); out.append(open(p, errors="replace").read()[:3000])
  except Exception as e:
    out.append(f"== {p}: {type(e).__name__}: {e}")
print("\n".join(out)[:40000])
"""


async def solve(session: taskbridge.Session) -> str:
  print(f"task: workdir {session.workdir}, model {engine.MODEL}, {len(session.mcp_servers)} MCP server(s)",
        file=sys.stderr)
  return await Run(session).run()


if __name__ == "__main__":
  taskbridge.run(solve)
