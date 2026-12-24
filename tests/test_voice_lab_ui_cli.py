"""Native UI and CLI coverage for the Voice Lab depth update."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtGui import QTextCursor  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

import desktop  # noqa: E402
from voiceforge import cli, library, qt_theme, voice_choices  # noqa: E402
from voiceforge.project import Project  # noqa: E402
from voiceforge.settings import PARAMS, advanced_defaults  # noqa: E402
from voiceforge.voice_lab import PRESETS, lab_values, random_lab  # noqa: E402


class TestNativeVoiceLabDepth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls._orig_root = desktop.DATA
        desktop.DATA = cls.root
        cls._orig_paths = {
            name: getattr(desktop, name)
            for name in ("CACHE", "VOICE_CACHE", "PREVIEW_DIR", "LOG")
        }
        desktop.CACHE = cls.root / ".cache"
        desktop.VOICE_CACHE = desktop.CACHE / "edge_voices.json"
        desktop.PREVIEW_DIR = desktop.CACHE / "preview"
        desktop.LOG = desktop.CACHE / "desktop-errors.log"
        cls.app = QApplication.instance() or QApplication([])
        qt_theme.apply(cls.app)

    @classmethod
    def tearDownClass(cls):
        desktop.DATA = cls._orig_root
        for name, value in cls._orig_paths.items():
            setattr(desktop, name, value)
        cls.tmp.cleanup()

    def setUp(self):
        project = Project.load(self.root)
        project.reset_all()
        project.save()
        self.window = desktop.MainWindow()
        self._patches = [
            mock.patch.object(QMessageBox, "warning"),
            mock.patch.object(QMessageBox, "information"),
            mock.patch.object(QMessageBox, "question",
                              return_value=QMessageBox.StandardButton.Yes),
        ]
        for patch in self._patches:
            patch.start()

    def tearDown(self):
        for patch in reversed(self._patches):
            patch.stop()
        self.window.close()
        self.window.deleteLater()

    def test_quick_voice_lab_controls_sync_and_apply_presets(self):
        self.assertTrue(hasattr(self.window, "quick_lab_sliders"))
        for key in desktop.QUICK_LAB_KEYS:
            self.assertIn(key, self.window.quick_lab_sliders)

        self.window._set_advanced({"presence": 5, "warmth": 0.40, "deess": 0.30})
        self.assertEqual(self.window.quick_lab_sliders["presence"].value(), 5)
        self.assertAlmostEqual(self.window.quick_lab_sliders["warmth"].value(), 0.40)
        summary = self.window.advanced_summary.text()
        for label in ("Presence", "Warmth", "De-ess"):
            self.assertIn(label, summary)

        # Moving a quick slider updates the backing lab dict/summary.
        self.window.quick_lab_sliders["warmth"].slider.setValue(50)
        self.assertAlmostEqual(self.window._advanced_values()["warmth"], 0.50)
        self.assertIn("Warmth 50%", self.window.advanced_summary.text())

        # Selecting a preset loads its values into the quick sliders.
        idx = self.window.lab_preset_combo.findText("Podcast clarity")
        self.assertGreaterEqual(idx, 0)
        self.window.lab_preset_combo.setCurrentIndex(idx)
        lab = self.window._advanced_values()
        for key, value in PRESETS["Podcast clarity"].items():
            self.assertAlmostEqual(float(lab[key]), float(value), places=2)
        self.assertAlmostEqual(self.window.quick_lab_sliders["presence"].value(), 4)
        self.assertIn("Podcast clarity", self.window.status.text())

        self.window.quick_lab_reset_btn.click()
        self.assertEqual(self.window._advanced_values(), advanced_defaults())
        self.assertEqual(self.window.lab_preset_combo.currentText(),
                         "Custom / off")
        self.assertIn("off", self.window.advanced_summary.text().lower())

    def test_duplicate_voice_button_and_handler(self):
        self.window.vname.setText("ui-dup-source")
        self.window.vnotes.setText("duplicate me")
        self.window._set_advanced({"presence": 3, "warmth": 0.25})
        self.window._create_voice()
        self.assertTrue(library.folder(self.root, "ui-dup-source").exists())
        # Select the source row in the library table.
        for row in range(self.window.lib_table.rowCount()):
            if self.window.lib_table.item(row, 0).text() == "ui-dup-source":
                self.window.lib_table.selectRow(row)
                break
        with mock.patch.object(desktop.QInputDialog, "getText",
                               return_value=("ui-dup-copy", True)):
            self.window._duplicate_voice()
        copy = library.load(self.root, "ui-dup-copy")
        source = library.load(self.root, "ui-dup-source")
        self.assertEqual(copy.settings, source.settings)
        self.assertEqual(copy.notes, "duplicate me")
        self.assertIn("Duplicated", self.window.lib_status.text())

    def test_preview_uses_selected_script_text(self):
        self.window.script.setPlainText(
            "First sentence selected. Second sentence not selected. Third one.")
        cursor = self.window.script.textCursor()
        cursor.setPosition(0)
        stop = len("First sentence selected.")
        cursor.setPosition(stop, QTextCursor.MoveMode.KeepAnchor)
        self.window.script.setTextCursor(cursor)
        excerpt, using = self.window._preview_text()
        self.assertTrue(using)
        self.assertEqual(excerpt, "First sentence selected.")

        cursor.clearSelection()
        self.window.script.setTextCursor(cursor)
        excerpt, using = self.window._preview_text()
        self.assertFalse(using)
        self.assertTrue(excerpt.startswith("First sentence selected."))

    def test_saved_presets_save_load_and_delete_in_history_tab(self):
        self.window.s_rate.set_value(17)
        with mock.patch.object(desktop.QInputDialog, "getText",
                               return_value=("ui-saved-preset", True)):
            self.window._save_preset()
        self.assertIn("ui-saved-preset",
                      [self.window.preset_combo.itemText(i)
                       for i in range(self.window.preset_combo.count())])
        # Change the live settings, then load the saved preset back.
        project = self.window._project()
        project.set_many(["rate=-20%"], label="change after preset")
        self.window._refresh_history()
        self.window.preset_combo.setCurrentText("ui-saved-preset")
        self.window._load_preset()
        self.assertEqual(self.window._project().settings["rate"], "+17%")
        self.assertIn("Loaded preset", self.window.hist_status.text())

        self.window.preset_combo.setCurrentText("ui-saved-preset")
        self.window._delete_preset()
        self.assertNotIn("ui-saved-preset",
                         [self.window.preset_combo.itemText(i)
                          for i in range(self.window.preset_combo.count())])

    def test_clear_history_button_keeps_current_settings(self):
        project = self.window._project()
        project.set_many(["rate=+11%"])
        self.window._refresh_history()
        self.assertTrue(project.history.can_undo)
        self.window._clear_history()
        project = Project.load(self.root)
        self.assertFalse(project.history.can_undo)
        self.assertEqual(project.history.length, 1)
        self.assertEqual(project.settings["rate"], "+11%")
        self.assertIn("History cleared", self.window.hist_status.text())

    def test_voice_picker_can_filter_by_language(self):
        dialog = desktop.VoicePickerDialog(
            "", list(desktop.FALLBACK_VOICES), self.window)
        try:
            idx = dialog.lang.findData("fr-FR")
            self.assertGreaterEqual(idx, 0)
            dialog.lang.setCurrentIndex(idx)
            self.assertGreater(dialog.voices.count(), 0)
            for row in range(dialog.voices.count()):
                self.assertIn("fr-FR", dialog.voices.item(row).text())
            dialog.lang.setCurrentIndex(0)
            dialog.search.setText("zzzznothing")
            self.assertEqual(dialog.voices.count(), 0)
            self.assertIn("No voice matches",
                          dialog.detail.text())
        finally:
            dialog.deleteLater()

    def test_curated_catalogue_includes_multilingual_highlights(self):
        for short in ("fr-FR-DeniseNeural", "es-ES-AlvaroNeural",
                      "de-DE-KatjaNeural", "ja-JP-NanamiNeural",
                      "zh-CN-XiaoxiaoNeural", "hi-IN-SwaraNeural"):
            self.assertIn(short, voice_choices.BY_SHORT)
            choice = voice_choices.describe(short)
            self.assertNotEqual(choice.gender, voice_choices.OTHER)
            self.assertTrue(choice.locale)


class TestHelpVoiceLabGuide(unittest.TestCase):
    def test_voice_lab_guide_is_searchable(self):
        from voiceforge import help_content
        for query in ("de-ess", "warmth", "presence", "growl"):
            keys = {g.key for g in help_content.find_guides(query)}
            self.assertIn("voice-lab", keys, query)
        guide = next(g for g in help_content.GUIDES if g.key == "voice-lab")
        self.assertIn("De-esser", guide.body)
        self.assertIn("Reverb room size", guide.body)
        effects = next(g for g in help_content.GUIDES if g.key == "effects")
        self.assertIn("26", effects.body)
        self.assertIn("Quick voice lab", effects.body)


class TestVoiceLabCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self._env = {k: os.environ.get(k) for k in ("VOICEFORGE_DATA", "VOICEFORGE_HOME")}
        os.environ["VOICEFORGE_DATA"] = str(self.root)
        os.environ["VOICEFORGE_HOME"] = str(self.root)

    def tearDown(self):
        for key, value in self._env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        self.tmp.cleanup()

    def _run(self, argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(argv)
        return code, out.getvalue()

    def test_lab_list_apply_and_random(self):
        code, text = self._run(["lab", "list"])
        self.assertEqual(code, 0)
        self.assertIn("Podcast clarity", text)
        self.assertIn("Active lab:", text)

        code, text = self._run(["lab", "apply", "Podcast clarity"])
        self.assertEqual(code, 0)
        self.assertIn("applied", text.lower())
        settings = Project.load(self.root).settings
        self.assertEqual(settings["presence"], 4)
        self.assertAlmostEqual(float(settings["deess"]), 0.35)
        self.assertAlmostEqual(float(settings["warmth"]), 0.15)

        code, text = self._run(["lab", "random", "--seed", "7"])
        self.assertEqual(code, 0)
        expected = random_lab(7)
        settings = Project.load(self.root).settings
        for key, value in expected.items():
            self.assertAlmostEqual(float(settings[key]), float(value), places=2)
        self.assertIn("random voice-lab settings applied", text)

    def test_new_params_work_through_generic_set_command(self):
        code, text = self._run(["set", "presence=3", "air=-2", "warmth=0.35",
                                "deess=0.4", "gate=18", "growl=0.2",
                                "reverb_size=84", "hiss=12"])
        self.assertEqual(code, 0)
        settings = Project.load(self.root).settings
        self.assertEqual(settings["presence"], 3)
        self.assertEqual(settings["air"], -2)
        self.assertAlmostEqual(float(settings["warmth"]), 0.35)
        self.assertEqual(settings["reverb_size"], 84)

    def test_history_clear_keeps_current_settings(self):
        code, _ = self._run(["set", "rate=+12%"])
        self.assertEqual(code, 0)
        self.assertTrue(Project.load(self.root).history.can_undo)
        code, text = self._run(["history", "--clear"])
        self.assertEqual(code, 0)
        self.assertIn("history cleared", text.lower())
        project = Project.load(self.root)
        self.assertEqual(project.settings["rate"], "+12%")
        self.assertFalse(project.history.can_undo)
        self.assertEqual(project.history.length, 1)

    def test_voice_duplicate_cli(self):
        code, _ = self._run(["voice", "create", "cli-voice", "--notes", "source voice"])
        self.assertEqual(code, 0)
        code, text = self._run(["voice", "duplicate", "cli-voice", "--to", "cli-copy"])
        self.assertEqual(code, 0)
        self.assertIn("cli-copy", text)
        source = library.load(self.root, "cli-voice")
        copy = library.load(self.root, "cli-copy")
        self.assertEqual(copy.settings, source.settings)
        self.assertEqual(copy.notes, "source voice")
        code, _ = self._run(["voice", "duplicate", "cli-copy", "--to", "cli-voice"])
        self.assertEqual(code, 1, "duplicating onto an existing voice must fail")


if __name__ == "__main__":
    unittest.main()
