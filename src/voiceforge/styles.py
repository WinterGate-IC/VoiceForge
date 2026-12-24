"""Signature styles: a named voice setting plus a DSP chain.

A style is the fast path to a character. Everything it does is still just
parameters, so applying one is undoable and every value stays editable
afterwards - a style is a starting point, not a lock-in.

Styles deliberately reach into the voice-lab knobs now. Two scary voices
should not be the same rate/pitch pair wearing a different reverb; the bass
shelf, drive, flutter and echo are part of what makes each one a character.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Style:
    name: str
    description: str
    params: dict = field(default_factory=dict)
    effect: str = "none"


STYLES: dict[str, Style] = {
    "clean": Style(
        "clean", "Untouched voice. No colouring, no effects.", {}, "none"),

    "narrator": Style(
        "narrator", "Warm documentary read: slower, a touch deeper, small room.",
        {"rate": "-8%", "pitch": "-12Hz", "volume": "+4%",
         "bass": 3, "treble": -2, "presence": 1, "warmth": 0.22,
         "deess": 0.18, "reverb": 0.10, "reverb_size": 35}, "room"),

    "broadcast": Style(
        "broadcast", "Punchy trailer/announcer voice with radio polish.",
        {"rate": "-4%", "pitch": "-4Hz", "volume": "+10%",
         "bass": 4, "treble": 2, "presence": 3, "air": 1, "punch": 55,
         "deess": 0.25, "warmth": 0.18, "drive": 0.12,
         "reverb_size": 30}, "broadcast"),

    "scary-deep": Style(
        "scary-deep", "Low, slow and unsettling. Halloween narrator.",
        {"rate": "-18%", "pitch": "-35Hz", "volume": "+2%",
         "bass": 7, "treble": -5, "warmth": 0.25, "growl": 0.22,
         "gate": 10, "drive": 0.20, "reverb": 0.25, "reverb_size": 60,
         "vibrato": 0.10, "vibrato_rate": 3.2}, "demon"),

    "halloween-echo": Style(
        "halloween-echo", "Haunted-house boom with a long tail.",
        {"rate": "-10%", "pitch": "-20Hz", "volume": "+2%",
         "bass": 4, "treble": -2, "echo_ms": 430, "echo_feedback": 0.46,
         "echo_mix": 0.32, "reverb": 0.35, "reverb_size": 60, "deess": 0.15,
         "width": 125}, "hall"),

    "anonymous": Style(
        "anonymous", "Masked, pitch-flattened, identity-hiding tone.",
        {"rate": "-5%", "pitch": "-10Hz", "volume": "+2%",
         "treble": -3, "chorus": 0.08, "crush": 2, "width": 90}, "masked"),

    "hacker": Style(
        "hacker", "Band-limited phone-line grit. Very 'I am in the mainframe'.",
        {"rate": "+2%", "pitch": "-2Hz",
         "treble": 4, "crush": 4, "drive": 0.10}, "telephone"),

    "loudspeaker": Style(
        "loudspeaker", "Old public-address horn: compressed, boxy, cavernous.",
        {"rate": "-12%", "pitch": "-8Hz", "volume": "+8%",
         "bass": 6, "treble": -4, "punch": 70, "drive": 0.18}, "loudspeaker"),

    "propaganda": Style(
        "propaganda", "Mid-century PA announcement: slow, overdriven, enormous room.",
        {"rate": "-15%", "pitch": "-10Hz", "volume": "+10%",
         "bass": 8, "treble": -3, "punch": 72, "drive": 0.25}, "loudspeaker"),

    "cave": Style(
        "cave", "Deep stone chamber: huge tail, dark body, slow delivery.",
        {"rate": "-14%", "pitch": "-22Hz", "bass": 6, "treble": -4,
         "reverb": 0.28, "echo_ms": 280, "echo_feedback": 0.40,
         "echo_mix": 0.25}, "cave"),

    "cathedral": Style(
        "cathedral", "Vast, sacred space. Long, clean reflections.",
        {"rate": "-10%", "pitch": "-12Hz", "reverb": 0.40, "echo_ms": 430,
         "echo_feedback": 0.35, "echo_mix": 0.20, "width": 120}, "cathedral"),

    "robot": Style(
        "robot", "Machine voice: metallic ring, crushed bits, tight image.",
        {"rate": "-2%", "ring": 0.55, "ring_rate": 110, "crush": 4,
         "drive": 0.12, "width": 70}, "robot"),

    "underwater": Style(
        "underwater", "Muffled, slow and swaying, like a voice through water.",
        {"rate": "-16%", "pitch": "-18Hz", "bass": 5, "treble": -10,
         "vibrato": 0.25, "vibrato_rate": 1.4, "chorus": 0.15}, "underwater"),

    "megaphone": Style(
        "megaphone", "Horn speaker at a rally: narrow, loud and overdriven.",
        {"rate": "-3%", "pitch": "+4Hz", "volume": "+8%", "punch": 70,
         "drive": 0.18}, "megaphone"),

    "cinema": Style(
        "cinema", "Trailer-grade weight: deep, wide, compressed and close.",
        {"rate": "-8%", "pitch": "-10Hz", "volume": "+6%", "bass": 8,
         "treble": 1, "presence": 2, "punch": 60, "width": 135,
         "warmth": 0.25, "reverb": 0.15, "reverb_size": 65}, "cinema"),

    "ghost": Style(
        "ghost", "Breathy, detuned and far away, with a very long trail.",
        {"rate": "-12%", "pitch": "-6Hz", "chorus": 0.35, "reverb": 0.45,
         "reverb_size": 60, "width": 150, "vibrato": 0.10,
         "vibrato_rate": 2.2, "deess": 0.25, "gate": 10}, "ghost"),

    "vintage": Style(
        "vintage", "Worn tape or old radio: dull, wobbly and slightly broken.",
        {"rate": "-9%", "pitch": "-5Hz", "bass": 3, "treble": -7,
         "flutter": 0.35, "crush": 2}, "vintage"),

    "alien": Style(
        "alien", "Not from here: ring-modulated, unstable and wide.",
        {"rate": "-4%", "pitch": "+6Hz", "ring": 0.40, "ring_rate": 330,
         "vibrato": 0.40, "vibrato_rate": 8.0, "width": 140}, "alien"),

    # ── New depth pack: modern production, multilingual characters and
    #    fine-tuned voice-lab recipes built on presence/air/warmth/de-ess/gate.
    "podcast": Style(
        "podcast", "Close podcast host: presence, compression, gentle de-ess and a quiet gate.",
        {"rate": "-3%", "pitch": "-2Hz", "volume": "+5%", "bass": 2,
         "treble": 1, "presence": 4, "air": 2, "punch": 50,
         "deess": 0.35, "warmth": 0.15, "gate": 12, "reverb": 0.05,
         "reverb_size": 25}, "broadcast"),

    "audiobook": Style(
        "audiobook", "Audiobook narrator: warm, close and clear with soft room tone.",
        {"rate": "-7%", "pitch": "-6Hz", "volume": "+3%", "bass": 2,
         "treble": -1, "presence": 2, "air": 1, "punch": 35,
         "warmth": 0.28, "deess": 0.22, "gate": 8, "reverb": 0.08,
         "reverb_size": 30, "width": 110}, "room"),

    "news-anchor": Style(
        "news-anchor", "Crisp news anchor: forward presence, tight compression and de-essing.",
        {"rate": "-1%", "pitch": "+1Hz", "volume": "+6%", "bass": 2,
         "treble": 2, "presence": 4, "air": 2, "punch": 55,
         "deess": 0.30, "warmth": 0.12, "gate": 15}, "broadcast"),

    "asmr": Style(
        "asmr", "ASMR whisper-soft: airy, intimate and close with a gentle gate.",
        {"rate": "-14%", "pitch": "-4Hz", "volume": "-6%", "air": 3,
         "presence": 1, "deess": 0.25, "gate": 18, "warmth": 0.10,
         "reverb": 0.12, "reverb_size": 25, "width": 120}, "none"),

    "trailer": Style(
        "trailer", "Cinematic trailer voice: deep, wide, punchy and huge.",
        {"rate": "-8%", "pitch": "-14Hz", "volume": "+8%", "bass": 8,
         "treble": 1, "presence": 3, "punch": 68, "warmth": 0.35,
         "width": 145, "reverb": 0.16, "reverb_size": 70}, "cinema"),

    "radio-drama": Style(
        "radio-drama", "Old-time radio drama: tube warmth, band-limited tone and faint hiss.",
        {"rate": "-6%", "pitch": "-5Hz", "bass": 4, "treble": -3,
         "presence": 3, "warmth": 0.50, "punch": 55, "deess": 0.30,
         "hiss": 12, "gate": 12, "reverb": 0.12, "reverb_size": 35}, "none"),

    "villain": Style(
        "villain", "Low, smooth villain: throaty growl, tube warmth and a dark room.",
        {"rate": "-14%", "pitch": "-24Hz", "volume": "+4%", "bass": 8,
         "treble": -3, "presence": 2, "warmth": 0.38, "growl": 0.35,
         "punch": 60, "drive": 0.18, "width": 120, "reverb": 0.20,
         "reverb_size": 55}, "demon"),

    "oracle": Style(
        "oracle", "Mystic oracle: vast chamber reverb, wide stereo and a dreamy sway.",
        {"rate": "-12%", "pitch": "-10Hz", "bass": 4, "treble": 1,
         "presence": 2, "air": 2, "reverb": 0.38, "reverb_size": 88,
         "echo_ms": 360, "echo_feedback": 0.38, "echo_mix": 0.18,
         "width": 140, "vibrato": 0.08, "vibrato_rate": 2.4}, "cathedral"),

    "assistant": Style(
        "assistant", "Friendly AI assistant: clean, bright, efficient and inviting.",
        {"rate": "+2%", "pitch": "+2Hz", "volume": "+4%", "treble": 2,
         "presence": 4, "air": 3, "punch": 40, "deess": 0.30,
         "warmth": 0.12, "gate": 8}, "none"),

    "storyteller": Style(
        "storyteller", "Warm fireside storyteller: gentle warmth, round body and soft space.",
        {"rate": "-9%", "pitch": "-8Hz", "bass": 3, "treble": -1,
         "presence": 2, "warmth": 0.30, "punch": 35, "deess": 0.20,
         "gate": 6, "reverb": 0.12, "reverb_size": 40, "width": 110}, "room"),
}


class StyleError(ValueError):
    pass


def get(name: str) -> Style:
    key = (name or "").strip().lower().replace("_", "-")
    if key not in STYLES:
        raise StyleError(f"unknown style {name!r}. Known: {', '.join(STYLES)}")
    return STYLES[key]


def as_pairs(style: Style) -> list[str]:
    """Style -> `name=value` list, including the effect chain."""
    pairs = [f"{k}={v}" for k, v in style.params.items()]
    pairs.append(f"effect={style.effect}")
    return pairs


def listing() -> list[Style]:
    return list(STYLES.values())
