"""Voice Lab depth pack: new DSP controls, presets, voice duplicate and cloning.

Pure-core tests except the small Qt dialog check (offscreen).
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from voiceforge import library, styles  # noqa: E402
from voiceforge.effects import (  # noqa: E402
    apply_advanced_to_signal, has_effects,
)
from voiceforge.preferences import Preferences  # noqa: E402
from voiceforge.settings import (  # noqa: E402
    ADVANCED_PARAMS, PARAMS, ParamError, advanced_defaults, defaults, spec,
)
from voiceforge.voice_lab import (  # noqa: E402
    GROUPS, KNOBS, PRESETS, PRESET_DESCRIPTIONS, describe_effects,
    lab_values, random_lab,
)

SR = 24000
NEW_KNOBS = ("presence", "air", "warmth", "deess", "gate", "growl",
             "reverb_size", "hiss")


def voice_like(seconds: float = 0.8) -> np.ndarray:
    t = np.linspace(0.0, seconds, int(SR * seconds), endpoint=False)
    return (0.30 * np.sin(2 * np.pi * 180 * t)
            + 0.15 * np.sin(2 * np.pi * 440 * t)
            + 0.08 * np.sin(2 * np.pi * 6500 * t)).astype(np.float32)


class TestNewLabParameters(unittest.TestCase):
    def test_new_knobs_are_registered_and_default_neutral(self):
        defaults_ = advanced_defaults()
        for key in NEW_KNOBS:
            self.assertIn(key, PARAMS)
            self.assertIn(key, ADVANCED_PARAMS)
            self.assertIn(key, KNOBS)
            self.assertIn(key, defaults_)
        # Defaults make the whole lab a no-op.
        self.assertFalse(has_effects(defaults_))
        self.assertFalse(has_effects(lab_values()))
        self.assertEqual(describe_effects(defaults_), "")

    def test_new_knob_validation_ranges(self):
        for key, bad in (("presence", "13"), ("presence", "-13"),
                         ("air", "20"), ("gate", "101"), ("gate", "-1"),
                         ("hiss", "150"), ("reverb_size", "101"),
                         ("warmth", "1.2"), ("warmth", "-0.1"),
                         ("deess", "2"), ("growl", "1.5")):
            with self.subTest(key=key, bad=bad):
                with self.assertRaises(ParamError):
                    spec(key).coerce(bad)
        self.assertEqual(spec("presence").coerce("-12"), -12)
        self.assertEqual(spec("air").coerce("12"), 12)
        self.assertEqual(spec("warmth").coerce("0.5"), 0.5)
        self.assertEqual(spec("deess").coerce("0.25"), 0.25)
        self.assertEqual(spec("reverb_size").coerce("80"), 80)
        self.assertEqual(spec("gate").coerce("40"), 40)
        self.assertEqual(spec("hiss").coerce("15"), 15)
        self.assertEqual(spec("growl").coerce("0.3"), 0.3)

    def test_defaults_and_project_roundtrip_include_new_keys(self):
        d = defaults()
        for key in NEW_KNOBS:
            self.assertIn(key, d)
        # Coercion through the generic project path works for all new keys.
        from voiceforge.project import Project

        with tempfile.TemporaryDirectory() as tmp:
            p = Project.load(Path(tmp))
            p.apply_settings({"presence": 4, "warmth": 0.4, "deess": 0.3,
                              "gate": 12, "growl": 0.2, "hiss": 10,
                              "reverb_size": 85})
            reloaded = Project.load(Path(tmp))
            self.assertEqual(reloaded.settings["presence"], 4)
            self.assertAlmostEqual(reloaded.settings["warmth"], 0.4)
            self.assertAlmostEqual(reloaded.settings["deess"], 0.3)
            self.assertEqual(reloaded.settings["gate"], 12)
            self.assertEqual(reloaded.settings["reverb_size"], 85)

    def _changed(self, base: dict, extra: dict) -> bool:
        x = voice_like(0.6)
        a = apply_advanced_to_signal(x, SR, base)
        b = apply_advanced_to_signal(x, SR, {**base, **extra})
        self.assertEqual(len(a), len(b))
        self.assertTrue(np.all(np.isfinite(b)))
        self.assertLessEqual(float(np.max(np.abs(b))), 1.0)
        return float(np.mean(np.abs(np.asarray(a) - np.asarray(b)))) > 1e-4

    def test_each_new_knob_is_audibly_different(self):
        cases = {
            "presence": ({"punch": 0}, {"presence": 8}),
            "air": ({"punch": 0}, {"air": 8}),
            "warmth": ({"punch": 0}, {"warmth": 0.6}),
            "deess": ({"punch": 0}, {"deess": 0.85}),
            "growl": ({"punch": 0}, {"growl": 0.55}),
            "hiss": ({"punch": 0}, {"hiss": 50}),
            "reverb_size": ({"punch": 0, "reverb": 0.3, "reverb_size": 15},
                            {"reverb_size": 95}),
        }
        for key, (base, extra) in cases.items():
            with self.subTest(key=key):
                self.assertTrue(self._changed(base, extra))

        # Gate should act on a quiet tail, so use a dedicated signal.
        x = np.concatenate([
            (0.35 * np.sin(2 * np.pi * 220 * np.linspace(0, 0.4, int(SR * 0.4)))).astype(np.float32),
            (0.004 * np.sin(2 * np.pi * 220 * np.linspace(0, 0.4, int(SR * 0.4)))).astype(np.float32),
        ])
        a = apply_advanced_to_signal(x, SR, {})
        b = apply_advanced_to_signal(x, SR, {"gate": 80})
        self.assertGreater(float(np.mean(np.abs(a - b))), 1e-4)

    def test_new_knobs_accept_extremes(self):
        x = voice_like(0.5)
        settings = {
            "presence": 12, "air": 12, "warmth": 1.0, "deess": 1.0,
            "gate": 100, "growl": 1.0, "reverb_size": 100, "hiss": 100,
            "reverb": 1.0, "punch": 100, "drive": 1.0,
        }
        y = apply_advanced_to_signal(x, SR, settings)
        self.assertEqual(len(y), len(x))
        self.assertTrue(np.all(np.isfinite(y)))
        self.assertLessEqual(float(np.max(np.abs(y))), 1.0)

    def test_mono_stereo_width_actually_widens_edge_style_mono(self):
        x = voice_like(0.4)
        narrower = apply_advanced_to_signal(x, SR, {"width": 70})
        self.assertEqual(narrower.ndim, 1, "mono cannot be narrowed further")
        wider = apply_advanced_to_signal(x, SR, {"width": 150})
        self.assertEqual(wider.ndim, 2)
        self.assertEqual(wider.shape, (len(x), 2))
        self.assertTrue(np.all(np.isfinite(wider)))
        self.assertLessEqual(float(np.max(np.abs(wider))), 1.0)
        self.assertFalse(np.allclose(wider[:, 0], wider[:, 1]),
                         "left and right must differ for a widened mono voice")
        # Neutral remains exact identity.
        np.testing.assert_array_equal(apply_advanced_to_signal(x, SR, {}), x)

    def test_presets_and_descriptions_are_complete_and_valid(self):
        self.assertGreaterEqual(len(PRESETS), 15)
        for name, values in PRESETS.items():
            self.assertIn(name, PRESET_DESCRIPTIONS, name)
            self.assertTrue(PRESET_DESCRIPTIONS[name].strip(), name)
            self.assertTrue(values, name)
            for key, value in values.items():
                with self.subTest(preset=name, key=key):
                    self.assertIn(key, ADVANCED_PARAMS)
                    spec(key).coerce(str(value))
        for expected in ("Podcast clarity", "Tube radio", "Growling beast",
                         "Close whisper", "Void oracle", "Lo-fi cassette"):
            self.assertIn(expected, PRESETS)

    def test_random_lab_is_reproducible_valid_and_audible(self):
        for seed in range(12):
            vals = random_lab(seed)
            self.assertEqual(set(vals), set(ADVANCED_PARAMS))
            self.assertTrue(has_effects(vals), seed)
            for key, value in vals.items():
                spec(key).coerce(str(value))
            self.assertEqual(vals, random_lab(seed))
        self.assertNotEqual(random_lab(1), random_lab(2))

    def test_describe_effects_mentions_new_controls(self):
        text = describe_effects({
            "presence": 3, "air": 2, "warmth": 0.4, "deess": 0.3,
            "gate": 20, "growl": 0.25, "hiss": 12, "reverb": 0.3,
            "reverb_size": 80,
        })
        for label in ("Presence", "Air", "Warmth", "De-ess", "Gate",
                      "Growl", "Hiss", "Reverb", "room 80%"):
            self.assertIn(label, text)

    def test_lab_groups_cover_every_advanced_parameter_once(self):
        order = [k.key for _, group in GROUPS for k in group]
        self.assertEqual(sorted(order), sorted(ADVANCED_PARAMS))
        self.assertEqual(len(order), len(set(order)))


class TestExpandedStyles(unittest.TestCase):
    def test_new_styles_exist_and_use_new_depth(self):
        for name in ("podcast", "audiobook", "news-anchor", "asmr", "trailer",
                     "radio-drama", "villain", "oracle", "assistant",
                     "storyteller"):
            self.assertIn(name, styles.STYLES)
        self.assertGreaterEqual(len(styles.STYLES), 28)
        self.assertGreater(styles.get("podcast").params["presence"], 0)
        self.assertGreater(styles.get("villain").params["growl"], 0)
        self.assertGreater(styles.get("radio-drama").params["warmth"], 0)
        self.assertIn("deess", styles.get("news-anchor").params)
        self.assertGreater(styles.get("oracle").params["reverb_size"], 50)


class TestLibraryDuplicateAndClonePath(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.sample = self.root / "sample.wav"
        # attach_sample only needs a valid audio suffix and readable file.
        import soundfile as sf
        sf.write(str(self.sample), np.zeros(1600, dtype=np.float32), 8000)

    def tearDown(self):
        self.tmp.cleanup()

    def test_duplicate_copies_settings_notes_and_recording(self):
        library.create(self.root, "hero", {"rate": "+7%", "presence": 4,
                                           "warmth": 0.3}, notes="my hero",
                       builtin=True)
        library.attach_sample(self.root, "hero", self.sample)
        copy = library.duplicate(self.root, "hero", "hero-copy")
        self.assertEqual(copy.name, "hero-copy")
        self.assertFalse(copy.builtin)
        self.assertTrue(copy.has_audio)
        self.assertEqual(copy.notes, "my hero")
        self.assertEqual(copy.settings, {"rate": "+7%", "presence": 4,
                                         "warmth": 0.3})
        self.assertIsNotNone(library.audio_in(self.root, "hero-copy"))
        # Original untouched
        self.assertIsNotNone(library.audio_in(self.root, "hero"))

    def test_duplicate_rejects_existing_or_same_name(self):
        library.create(self.root, "hero", {"rate": "+5%"})
        library.create(self.root, "other", {"rate": "+1%"})
        with self.assertRaises(library.LibraryError):
            library.duplicate(self.root, "hero", "other")
        with self.assertRaises(library.LibraryError):
            library.duplicate(self.root, "hero", "hero")
        with self.assertRaises(library.LibraryError):
            library.duplicate(self.root, "missing", "new")

    def test_clone_engine_reference_path_honours_relocated_voices_dir(self):
        prefs = Preferences(self.root)
        custom = self.root / "custom-voices"
        prefs.set("voices_dir", str(custom))
        prefs.save()
        library.create(self.root, "cloned", {"reference": "cloned"})
        library.attach_sample(self.root, "cloned", self.sample)
        self.assertTrue((custom / "cloned" / "reference.wav").exists())
        from voiceforge.engines.clone_engine import CloneEngine

        engine = CloneEngine(self.root)
        found = engine.reference_path("cloned")
        self.assertIsNotNone(found)
        self.assertEqual(found.parent.name, "cloned")
        self.assertEqual(found.resolve().parent.parent, custom.resolve())

    def test_duplicate_without_sample_stays_designed(self):
        library.create(self.root, "plain", {"rate": "+1%"})
        copy = library.duplicate(self.root, "plain", "plain-copy")
        self.assertFalse(copy.has_audio)
        self.assertEqual(copy.kind, "designed")


class TestVoiceLabDialogOffscreen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def test_dialog_has_groups_presets_percent_readout_and_randomize(self):
        from voiceforge.advanced_effects import AdvancedEffectsDialog
        dialog = AdvancedEffectsDialog({"deess": 0.35, "echo_mix": 0.40,
                                        "presence": 4, "warmth": 0.25})
        try:
            self.assertEqual(dialog.tabs.count(), len(GROUPS))
            self.assertIn("35%", dialog._rows["deess"].readout.text())
            self.assertIn("40%", dialog._rows["echo_mix"].readout.text())
            self.assertIn("+4 dB", dialog._rows["presence"].readout.text())
            self.assertIn("25%", dialog._rows["warmth"].readout.text())
            vals = dialog.values()
            self.assertEqual(vals["presence"], 4)
            self.assertAlmostEqual(vals["deess"], 0.35, places=2)
            dialog._apply_preset("Podcast clarity")
            vals = dialog.values()
            self.assertEqual(vals["presence"], 4)
            self.assertAlmostEqual(vals["deess"], 0.35, places=2)
            dialog._randomize()
            rand = dialog.values()
            self.assertEqual(set(rand), set(ADVANCED_PARAMS))
            for key, value in rand.items():
                spec(key).coerce(str(value))
        finally:
            dialog.deleteLater()


if __name__ == "__main__":
    unittest.main()
