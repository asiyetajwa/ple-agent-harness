"""A reply cut off at the output limit with no complete tool call (a large file written in one call) never ends the run."""
import asyncio
import importlib.util
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
_spec = importlib.util.spec_from_file_location("engine_cutoff", os.path.join(os.path.dirname(__file__), "..", "engine.py"))
engine = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(engine)


class S:
  workdir = "/app"
  mcp_servers = []
  final_message = ""
  instruction = "Write the model."

  def __init__(self):
    self.logs = []

  async def log(self, text):
    self.logs.append(text)

  async def exec(self, command, timeout_sec=120):
    return {"exit_code": 0, "output": ""}

  def time_left(self):
    return 3600


def reply(text="", finish="stop", call=None):
  r = engine.Reply()
  r.text, r.finish = text, finish
  if call:
    r.calls = {"0": {"id": "c0", "name": call, "arguments": "{\"command\": \"true\"}", "extra": {}, "function_extra": {}}}
  return r


def run(script):
  a = engine.Agent(S())
  replies = iter(script)

  async def complete(head=""):
    return next(replies)

  async def run_tool(name, args):
    return "exit_code=0"

  a.complete, a.run_tool = complete, run_tool
  return a, asyncio.run(a.run())


def test_empty_cutoffs_do_not_end_the_run():
  a, text = run([reply("Starting.", call="bash"), *[reply(finish="length") for _ in range(3)], reply(call="bash"), reply("Done: model written.")])
  assert text == "Done: model written."
  assert sum("before any tool call" in str(m.get("content")) for m in a.messages) == 3
  assert any("finish=length" in line for line in a.session.logs)


def test_endless_cutoffs_still_stop():
  _, text = run([reply("Starting.", call="bash")] + [reply(finish="length")] * 6 + [reply(), reply(), reply()])
  assert text == "Starting."


def test_spent_budget_ends_the_step_with_a_summary():
  class B(S):
    calls = 0

    def out_of_budget(self):
      return B.calls >= 2

  a = engine.Agent(B())
  replies = iter([reply("Working.", call="bash"), reply("Still working.", call="bash"), reply("Summary of what was written.")])

  async def complete(head=""):
    B.calls += 1
    return next(replies)

  async def run_tool(name, args):
    return "exit_code=0"

  async def finish(why):
    a.finished = why
    return (await complete()).text

  a.complete, a.run_tool, a.finish = complete, run_tool, finish
  text = asyncio.run(a.run())
  assert "budget" in a.finished
  assert text == "Summary of what was written."
