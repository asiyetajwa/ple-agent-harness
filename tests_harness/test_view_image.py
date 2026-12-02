"""view_image: a picture is shown once after the tool results, cropped and scaled, then becomes a text note."""
import asyncio
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import importlib.util  # noqa: E402

# a copy of its own: test_flow replaces engine.Agent with a scripted fake
_spec = importlib.util.spec_from_file_location("engine_view", os.path.join(os.path.dirname(__file__), "..", "engine.py"))
engine = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(engine)
from PIL import Image  # noqa: E402


class S:
  workdir = "/app"
  mcp_servers = []
  final_message = ""

  def __init__(self, data):
    self.data = data

  async def read_file(self, path):
    return self.data

  async def exec(self, command, timeout_sec=120):
    return {"exit_code": 1, "output": ""}

  def time_left(self):
    return 3600


def test_view_image_once():
  buf = io.BytesIO()
  Image.new("RGB", (4000, 2000), "white").save(buf, format="PNG")
  a = engine.Agent(S(buf.getvalue()))
  note = asyncio.run(a.view_image("input/A-101.png", box=[0.5, 0, 1, 0.5]))
  assert "picture follows" in note and "shown at 1568x784" in note  # cropped to 2000x1000, then scaled
  a.messages = [{"role": "tool", "tool_call_id": "1", "content": note}]
  a.show_images()
  assert isinstance(a.messages[-1]["content"], list)
  assert a.messages[-1]["content"][1]["image_url"]["url"].startswith("data:image/png;base64,")
  assert a.estimate_prompt_tokens() < 5000
  a.show_images()  # next round: the shown picture becomes text
  assert isinstance(a.messages[-1]["content"], str) and "shown here once" in a.messages[-1]["content"]


def test_pdf_without_renderer_is_an_error_not_a_crash():
  a = engine.Agent(S(b"%PDF-1.4"))
  assert asyncio.run(a.view_image("x.pdf")).startswith("error:")


def offered(model):
  import subprocess
  out = subprocess.run([sys.executable, "-c", "import engine; print(any(t['function']['name']=='view_image' for t in engine.TOOLS))"],
                       cwd=os.path.join(os.path.dirname(__file__), ".."), env={**os.environ, "MODEL_NAME": model},
                       capture_output=True, text=True)
  return out.stdout.strip()


def test_tool_offered_only_to_vision_models():
  assert offered("gemini-3.8-flash") == "True"
  assert offered("claude-opus-5-5") == "True"
  assert offered("gpt-oss-120b") == "False"
  assert offered("glm-5.2") == "False"
