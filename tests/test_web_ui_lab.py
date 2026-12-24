"""Browser (Gradio) UI smoke test for the Voice Lab integration.

Runs in a clean subprocess against a throwaway data folder so the module-level
DATA path and Gradio imports never touch the user's real library.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = textwrap.dedent(r"""
    import os, sys, pathlib
    os.environ.setdefault("VOICEFORGE_NO_BROWSER", "1")
    root = pathlib.Path(sys.argv[1])
    os.environ["VOICEFORGE_DATA"] = str(root)
    os.environ["VOICEFORGE_HOME"] = str(root)
    sys.path.insert(0, sys.argv[2])
    sys.path.insert(0, sys.argv[2] + "/src")
    import app
    from voiceforge.settings import ADVANCED_PARAMS
    blocks = app.build()
    assert blocks is not None
    cleared = app.do_clear_history()
    assert cleared and len(cleared) > 0
    vals = app._slider_values(0, 0, 0, "none", 1.0, 0.75, 50, 0.85, 5.0,
                              "en-US-AndrewMultilingualNeural",
                              lab={"presence": 4, "warmth": 0.3, "deess": 0.25,
                                   "gate": 12})
    assert vals["presence"] == 4 and abs(vals["warmth"] - 0.3) < 1e-9
    assert vals["deess"] == 0.25 and vals["gate"] == 12
    preset = app.on_lab_preset("Podcast clarity")
    assert len(preset) == len(ADVANCED_PARAMS)
    m = dict(zip(ADVANCED_PARAMS, preset))
    assert m["presence"] == 4 and abs(m["warmth"] - 0.15) < 1e-9
    rand = app.on_lab_random()
    assert len(rand) == len(ADVANCED_PARAMS)
    reset = app.on_lab_reset()
    assert len(reset) == len(ADVANCED_PARAMS)
    # style pick returns sliders + effect + lab values + status
    out = app.on_pick_style("podcast")
    assert len(out) == len(app._widgets({})) + 1 + len(ADVANCED_PARAMS) + 1
    app.library.create(app.DATA, "web-smoke", {"rate": "+5%", "presence": 3},
                       notes="web smoke")
    rows, upd, msg = app.do_duplicate("web-smoke", "web-smoke-copy")
    assert "web-smoke-copy" in [r["name"] for r in app.library.listing(app.DATA)]
    print("WEB_LAB_SMOKE_OK")
""")


class TestBrowserUILab(unittest.TestCase):
    def test_gradio_ui_builds_with_voice_lab_and_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, "-c", SCRIPT, tmp, str(ROOT)],
                capture_output=True, text=True, timeout=120,
                env={**os.environ, "VOICEFORGE_NO_BROWSER": "1"})
        out = (proc.stdout or "") + (proc.stderr or "")
        self.assertEqual(proc.returncode, 0, out[-2000:])
        self.assertIn("WEB_LAB_SMOKE_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
