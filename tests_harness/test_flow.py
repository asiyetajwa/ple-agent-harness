"""Offline test of the phase flow: a fake task session and scripted agents stand in for the evaluator and model."""
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("MODEL_NAME", "test-model")
import engine  # noqa: E402
import serve  # noqa: E402


class FakeSession:
  instruction = "Write /app/out/calc.txt with the beam moment."
  workdir = "/app"
  mcp_servers = []
  final_message = ""

  def __init__(self):
    self.files = {}
    self.logs = []
    self.outputs = {}  # command -> what it prints
    self.t0 = time.monotonic()

  def time_left(self):
    return 6 * 3600 - (time.monotonic() - self.t0)

  async def exec(self, command, timeout_sec=120):
    if command.startswith("rm -f "):
      self.files.pop(command[6:], None)
    return {"exit_code": 0, "output": self.outputs.get(command, "")}

  async def read_file(self, path):
    if path not in self.files:
      raise serve.taskbridge.TaskError("missing")
    return self.files[path].encode()

  async def write_file(self, path, data, append=False):
    self.files[path] = data if isinstance(data, str) else data.decode()

  async def log(self, text):
    self.logs.append(text)

  async def usage(self, *a):
    pass


def scripted(session, checker_rounds):
  """Builds a fake Agent class whose behaviour depends on its label."""
  calls = []
  session.prompts = []

  class FakeAgent:
    def __init__(self, s, label="agent", shared=None, system=None, prompt=None, effort=None, allow=None):
      self.s, self.label, self.prompt, self.allow = s, label, prompt, allow
      self.mcp, self.tools, self.mcp_prompt = {}, [], ""

    async def run(self):
      calls.append((self.label, self.allow, self.s.time_left()))
      engine.USAGE.setdefault(self.label, {"input": 100, "output": 10, "cached": 0, "calls": 1})
      if self.label == "ledger":
        session.files[serve.LEDGER] = json.dumps({
            "deliverables": [{"path": "/app/out/calc.txt", "format": "txt", "what": "moment"}],
            "documents": {"current": ["spec_rev_B.pdf"], "superseded": [{"file": "spec_rev_A.pdf", "by": "spec_rev_B.pdf", "why": "later revision"}]},
            "requirements": [{"id": "R1", "text": "M within 1%", "type": "hard", "check": "exec"},
                             {"id": "R2", "text": "units stated", "type": "scored", "check": "review"}]})
        return "2 requirements"
      if self.label == "solver":
        session.files[serve.CLAIMS] = json.dumps({"R1": "calc.txt line 3", "R2": "header"})
        return "Wrote /app/out/calc.txt"
      if self.label.startswith("repair"):
        return "fixed R1: the moment now uses the rev B span of 6.2 m, 41.2 kNm"
      if self.label == "derive":
        session.files[serve.DERIVED] = json.dumps({"values": [{"id": "R1", "value": 41.2, "unit": "kNm"}],
                                                   "answers": [], "findings": []})
        return "1 value"
      if self.label == "sweep":
        session.files[serve.SWEEP] = json.dumps({"requirements": [{"text": "deflection L/360", "type": "hard",
                                                                   "check": "exec"}], "superseded": []})
        return "1 added"
      session.prompts.append(self.prompt)
      verdicts = checker_rounds.pop(0)
      # the fake checker "measures": one command whose output holds every excerpt it will quote, unless told to echo
      shown = [v.get("shows", v.get("observed", "")) for v in verdicts]
      cmd = "python3 /tmp/.harness/check/measure.py" + "".join(" " + v["typed"] for v in verdicts if v.get("typed"))
      session.outputs[cmd] = "\n".join(shown)
      await self.s.exec(cmd)
      session.files[serve.SIGNOFF] = json.dumps(verdicts)
      return "checked"

  return FakeAgent, calls


def run_case(checker_rounds, files_listed=""):
  engine.USAGE.clear()
  s = FakeSession()
  s.outputs["find . -type f -not -path '*/.git/*' 2>/dev/null | sort | head -5000"] = files_listed
  fake, calls = scripted(s, checker_rounds)
  serve.engine.Agent = fake
  out = asyncio.run(serve.Run(s).run())
  return s, out, calls


def test_catch_repair_and_sign_off():
  s, out, calls = run_case([
      [{"id": "R1", "verdict": "fail", "evidence": "recomputed 41.2 kNm, file says 45.0", "fix": "use rev B span"},
       {"id": "R2", "verdict": "pass", "evidence": "kNm in header", "observed": "Units: kNm, m, kN"}],
      [{"id": "R1", "verdict": "pass", "evidence": "41.2 kNm", "observed": "M_max = 41.2 kNm"}],
  ])
  labels = [c[0] for c in calls]
  assert labels == ["ledger", "solver", "derive", "checker", "repair1", "recheck1"]
  assert calls[2][1] == calls[3][1] == {"bash", "read_file"}  # neither the derivation nor the checker can write
  assert "41.2" in s.prompts[0] and "never saw the deliverables" in s.prompts[0]  # the checker gets the reference
  # the final message is the engineer's summary plus the correction, not the harness's bookkeeping
  assert out.startswith("Wrote /app/out/calc.txt") and "fixed R1" in out and "verified" not in out
  record = json.loads(s.files["/tmp/.harness/record.json"])
  assert record["record"]["signoff"]["open_hard"] == []
  assert record["record"]["repairs"][0]["items"] == ["R1"]


def test_governor_stops_when_repair_does_not_help():
  s, out, calls = run_case([
      [{"id": "R1", "verdict": "fail", "evidence": "x", "fix": "y"}, {"id": "R2", "verdict": "pass", "observed": "Units: kNm, m"}],
      [{"id": "R1", "verdict": "fail", "evidence": "still x", "fix": "y"}],
  ])
  assert [c[0] for c in calls] == ["ledger", "solver", "derive", "checker", "repair1", "recheck1"]
  assert json.loads(s.files["/tmp/.harness/record.json"])["record"]["signoff"]["open_hard"] == ["R1"]
  assert any('"stop": "the last repair did not reduce the failures"' in l for l in s.logs)


def test_unreached_items_are_not_signed_off():
  # R1 is never reached: the checker gets one more pass at it, and if that does not reach it either, it is not
  # signed off and nothing is rewritten for it
  s, out, calls = run_case([[{"id": "R2", "verdict": "pass", "observed": "Units: kNm, m"}], []])
  assert [c[0] for c in calls] == ["ledger", "solver", "derive", "checker", "checker-evidence"]
  assert json.loads(s.files["/tmp/.harness/record.json"])["record"]["signoff"]["open_hard"] == ["R1"]


def test_phase_time_boxes():
  s, out, calls = run_case([[{"id": "R1", "verdict": "pass", "observed": "M_max = 41.2 kNm"},
                             {"id": "R2", "verdict": "pass", "observed": "Units: kNm, m"}]])
  ledger_box, solver_box = calls[0][2], calls[1][2]
  assert ledger_box <= 6 * 3600 * serve.LEDGER_UNTIL + 1
  assert solver_box <= 6 * 3600 * serve.SOLVER_UNTIL + 1
  assert [c[0] for c in calls] == ["ledger", "solver", "derive", "checker"]


def test_a_pass_without_evidence_is_not_signed_off():
  # first check: bare passes; the evidence retry quotes R2 but still not R1, which stays open without a repair
  s, out, calls = run_case([
      [{"id": "R1", "verdict": "pass"}, {"id": "R2", "verdict": "pass", "observed": "PASS"}],
      [{"id": "R1", "verdict": "pass"}, {"id": "R2", "verdict": "pass", "observed": "Units: kNm, m"}],
  ])
  assert [c[0] for c in calls] == ["ledger", "solver", "derive", "checker", "checker-evidence"]
  rec = json.loads(s.files["/tmp/.harness/record.json"])["record"]["signoff"]
  assert rec["passed"] == 1 and rec["open_hard"] == ["R1"]
  assert any("nothing shown to be wrong" in l for l in s.logs)


def test_echoed_and_unrun_excerpts_do_not_count():
  rows = {"R1": {"id": "R1", "verdict": "pass", "observed": "M = 41.2 kNm"},
          "R2": {"id": "R2", "verdict": "pass", "observed": "moment is fine"},
          "R3": {"id": "R3", "verdict": "pass", "observed": "Units: kN and m"},
          "R4": {"id": "R4", "verdict": "pass", "observed": "Rev B governs"}}
  items = [{"id": "R1", "check": "exec"}, {"id": "R2", "check": "review"},
           {"id": "R3", "check": "exec"}, {"id": "R4", "check": "review"}]
  capture = [("python3 -c 'print(\"M = 41.2 kNm\")'", "M = 41.2 kNm"),        # echo of typed text
             ("python3 calc.py", "Units: kN and m\nmoment ok"),               # real output, but R3 needs a number
             ("read_file /app/out/memo.txt", "Basis: Rev B governs all sheets"),
             (f"cat > {serve.SIGNOFF} <<EOF moment is fine EOF", "moment is fine")]  # the sign-off write itself
  serve.bind_evidence(rows, items, capture)
  assert rows["R1"]["verdict"] == "unverified" and "echo" in rows["R1"]["evidence"]
  assert rows["R2"]["verdict"] == "unverified"
  assert rows["R3"]["verdict"] == "unverified" and "number" in rows["R3"]["evidence"]
  assert rows["R4"]["verdict"] == "pass"


def test_a_quoted_line_found_by_search_counts():
  # grep typed part of the line; the full output line it found is a real excerpt
  rows = {"R1": {"id": "R1", "verdict": "pass", "observed": "S 131 min, D 118 min, E +13 min"}}
  capture = [("grep -n 'S 131 min' memo.txt", "12: S 131 min, D 118 min, E +13 min"),
             ("python3 -c \"print('S 131 min, D 118 min, E +13 min')\"", "S 131 min, D 118 min, E +13 min")]
  serve.bind_evidence(rows, [{"id": "R1", "check": "review"}], capture)
  assert rows["R1"]["verdict"] == "pass"


def test_sweep_adds_what_unread_files_impose():
  s, out, calls = run_case([[{"id": "R1", "verdict": "pass", "observed": "M_max = 41.2 kNm"},
                             {"id": "R2", "verdict": "pass", "observed": "Units: kNm, m"},
                             {"id": "S1", "verdict": "pass", "observed": "delta = L/410"}]],
                           files_listed="./spec_rev_B.pdf\n./notes/site_memo.eml\n./output/calc.txt\n./data.bin")
  assert [c[0] for c in calls] == ["ledger", "sweep", "solver", "derive", "checker"]
  ledger = json.loads(s.files[serve.LEDGER])
  assert [r["id"] for r in ledger["requirements"]] == ["R1", "R2", "S1"]
  assert any('"phase": "sweep", "t": 0, "unaccounted": 1, "added": 1' in l for l in s.logs)


def test_unaccounted_ignores_known_outputs_and_data():
  # listing a current document is not reading it: only a requirement that cites it, or a superseded entry, counts
  ledger = {"documents": {"current": ["specs/spec_rev_B.pdf", "dwg/A-101.png"],
                          "superseded": [{"file": "spec_rev_A.pdf"}]},
            "requirements": [{"source": "memo_02.eml p1"}, {"source": "spec_rev_B.pdf 3.2"}]}
  files = ["./specs/spec_rev_B.pdf", "./specs/spec_rev_A.pdf", "./mail/memo_02.eml", "./output/x.xlsx",
           "./raw/run.bin", "./dwg/A-101.png"]
  assert serve.unaccounted(files, ledger) == ["dwg/A-101.png"]


def test_derivation_cannot_open_the_deliverables():
  s = FakeSession()
  s.files["/app/out/calc.txt"] = "M = 45.0 kNm"
  box = serve.Boxed(s, time.monotonic() + 60, False, [], deny=("calc.txt", serve.CLAIMS))
  r = asyncio.run(box.exec("python3 -c \"print(open('out/calc.txt').read())\""))
  assert r["exit_code"] == 126 and "blocked" in r["output"]
  try:
    asyncio.run(box.read_file("/app/out/calc.txt"))
    raise AssertionError("read was not blocked")
  except serve.taskbridge.TaskError:
    pass
  assert asyncio.run(box.exec("ls /app/inputs"))["exit_code"] == 0


def test_app_tool_output_counts_as_evidence():
  capture = []
  b = serve.Boxed(FakeSession(), 0, False, capture)
  b.saw('openproject_get_work_package {"id": 44}', "status: On hold, assignee: Lena")
  assert capture == [('openproject_get_work_package {"id": 44}', "status: On hold, assignee: Lena")]
