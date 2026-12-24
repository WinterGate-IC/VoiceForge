"""Qt-free Voice Lab definitions shared by the dialog, web UI and CLI.

The Speak tab keeps the quick knobs (rate, pitch, volume, chain) plus a Quick
voice lab. The full workshop adds presence, air, tube warmth, growl, reverb
room size, noise gate, dynamic de-esser, tape hiss and every classic control:
tone shelves, compression, stereo width, echo, reverb, chorus, saturation,
ring modulation, tremolo, vibrato, tape flutter and bit-crush.

Everything here is plain data and pure functions: knob groups, 18 presets,
descriptions, effect summaries and a safe randomizer. Every value writes one
registered setting, so a lab experiment can be previewed, saved into a voice
profile, undone, or rendered from the CLI/web UI exactly like a pitch shift.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from .settings import ADVANCED_PARAMS, PARAMS, advanced_defaults


@dataclass(frozen=True)
class Knob:
    key: str
    label: str
    lo: int
    hi: int
    scale: int = 1
    suffix: str = ""
    signed: bool = False


TONE: tuple[Knob, ...] = (
    Knob("bass", "Bass shelf", -18, 18, suffix=" dB", signed=True),
    Knob("treble", "Treble shelf", -16, 16, suffix=" dB", signed=True),
    Knob("presence", "Presence / clarity", -12, 12, suffix=" dB", signed=True),
    Knob("air", "Air / brilliance", -12, 12, suffix=" dB", signed=True),
    Knob("punch", "Punch / compression", 0, 100, suffix="%"),
    Knob("width", "Stereo width", 0, 200, suffix="%"),
)

SPACE: tuple[Knob, ...] = (
    Knob("echo_ms", "Echo delay", 40, 1500, suffix=" ms"),
    Knob("echo_feedback", "Echo repeats", 0, 95, scale=100, suffix="%"),
    Knob("echo_mix", "Echo amount", 0, 100, scale=100, suffix="%"),
    Knob("reverb", "Reverb", 0, 100, scale=100, suffix="%"),
    Knob("reverb_size", "Reverb room size", 0, 100, suffix="%"),
    Knob("chorus", "Chorus / double", 0, 100, scale=100, suffix="%"),
)

CHARACTER: tuple[Knob, ...] = (
    Knob("warmth", "Tube warmth", 0, 100, scale=100, suffix="%"),
    Knob("drive", "Saturation", 0, 100, scale=100, suffix="%"),
    Knob("growl", "Growl / throat grit", 0, 100, scale=100, suffix="%"),
    Knob("ring", "Ring modulation", 0, 100, scale=100, suffix="%"),
    Knob("ring_rate", "Ring frequency", 20, 2000, suffix=" Hz"),
    Knob("tremolo", "Tremolo depth", 0, 100, scale=100, suffix="%"),
    Knob("tremolo_rate", "Tremolo speed", 5, 140, scale=10, suffix=" Hz"),
    Knob("vibrato", "Vibrato depth", 0, 100, scale=100, suffix="%"),
    Knob("vibrato_rate", "Vibrato speed", 10, 120, scale=10, suffix=" Hz"),
    Knob("flutter", "Tape flutter", 0, 100, scale=100, suffix="%"),
    Knob("crush", "Bit-crush", 0, 12, suffix=" / 12"),
)

CLEANUP: tuple[Knob, ...] = (
    Knob("gate", "Noise gate", 0, 100, suffix="%"),
    Knob("deess", "De-esser", 0, 100, scale=100, suffix="%"),
    Knob("hiss", "Tape / room hiss", 0, 100, suffix="%"),
)

# Tab order for both the native dialog and the browser front-end.
GROUPS: tuple[tuple[str, tuple[Knob, ...]], ...] = (
    ("Tone & EQ", TONE),
    ("Space & echo", SPACE),
    ("Character", CHARACTER),
    ("Cleanup & noise", CLEANUP),
)

KNOBS: dict[str, Knob] = {k.key: k for _, group in GROUPS for k in group}

PRESETS: dict[str, dict] = {
    "Bass boost": {"bass": 12, "treble": -2, "punch": 35, "drive": 0.08},
    "Podcast clarity": {
        "presence": 4, "air": 3, "punch": 45, "deess": 0.35,
        "gate": 15, "warmth": 0.15,
    },
    "Crisp narrator": {
        "bass": 2, "presence": 3, "air": 1, "warmth": 0.20,
        "punch": 35, "deess": 0.20, "width": 110,
    },
    "Deep cinema": {
        "bass": 9, "treble": 2, "punch": 65, "width": 130,
        "reverb": 0.18, "drive": 0.15,
    },
    "Tube radio": {
        "bass": 4, "treble": -4, "presence": 2, "warmth": 0.55,
        "punch": 35, "hiss": 18, "reverb": 0.10, "reverb_size": 25,
    },
    "Cathedral echo": {
        "echo_ms": 520, "echo_feedback": 0.52, "echo_mix": 0.35,
        "reverb": 0.45, "reverb_size": 85, "width": 120,
    },
    "Cinema hall": {
        "bass": 3, "presence": 2, "reverb": 0.38, "reverb_size": 90,
        "echo_ms": 180, "echo_feedback": 0.32, "echo_mix": 0.12, "width": 140,
    },
    "Robot": {
        "ring": 0.55, "ring_rate": 110, "crush": 4, "drive": 0.20,
        "width": 70,
    },
    "Haunted": {
        "bass": 6, "echo_ms": 360, "echo_feedback": 0.45, "echo_mix": 0.30,
        "reverb": 0.55, "reverb_size": 65, "vibrato": 0.18,
        "vibrato_rate": 3.0,
    },
    "Ghost whisper": {
        "reverb": 0.70, "reverb_size": 60, "chorus": 0.50, "width": 160,
        "treble": 2, "echo_mix": 0.15, "deess": 0.25,
    },
    "Close whisper": {
        "gate": 30, "deess": 0.25, "air": 2, "reverb": 0.08,
        "reverb_size": 15, "width": 115,
    },
    "Growling beast": {
        "growl": 0.65, "warmth": 0.35, "bass": 8, "drive": 0.35,
        "gate": 10, "width": 130, "punch": 50,
    },
    "Alien signal": {
        "ring": 0.45, "ring_rate": 340, "vibrato": 0.55, "vibrato_rate": 8.5,
        "crush": 3, "width": 150,
    },
    "Worn tape": {
        "bass": 3, "treble": -8, "crush": 2, "flutter": 0.45,
        "reverb": 0.12, "reverb_size": 20, "punch": 25, "warmth": 0.30,
        "hiss": 20,
    },
    "Lo-fi cassette": {
        "bass": 3, "treble": -7, "warmth": 0.30, "flutter": 0.35,
        "crush": 2, "hiss": 25, "reverb": 0.08, "reverb_size": 20,
    },
    "Radio drama": {
        "warmth": 0.45, "presence": 3, "punch": 55, "hiss": 10,
        "gate": 15, "deess": 0.30,
    },
    "Void oracle": {
        "reverb": 0.60, "reverb_size": 95, "echo_ms": 420,
        "echo_feedback": 0.45, "echo_mix": 0.18, "width": 150,
        "growl": 0.15, "warmth": 0.20,
    },
    "Wide stage": {
        "width": 175, "chorus": 0.35, "reverb": 0.22, "reverb_size": 45,
        "treble": 3,
    },
}

PRESET_DESCRIPTIONS: dict[str, str] = {
    "Bass boost": "Thick low-end shelf with a touch of punch and warmth.",
    "Podcast clarity": "Close, clear broadcast presence with gentle de-essing and noise gate.",
    "Crisp narrator": "Natural audiobook clarity: warm, present and slightly wide.",
    "Deep cinema": "Big trailer body: deep lows, compression, subtle room and drive.",
    "Tube radio": "Warm tube saturation with band-limited radio tone and faint hiss.",
    "Cathedral echo": "Long echoing hall with a large reverb chamber.",
    "Cinema hall": "Wide cinematic room: deep space with light echo and stereo spread.",
    "Robot": "Metallic ring modulation, crushed bits and a tight image.",
    "Haunted": "Dark, wobbly haunted-house voice with a long tail.",
    "Ghost whisper": "Airy, chorused whisper from far away with a huge reverb tail.",
    "Close whisper": "Intimate ASMR-style whisper with noise gate and soft air.",
    "Growling beast": "Throaty monster growl with warmth, bass and gritty drive.",
    "Alien signal": "Unstable ring-modulated transmission with wide vibrato.",
    "Worn tape": "Old cassette: dull highs, wow/flutter, gentle crush and hiss.",
    "Lo-fi cassette": "Dusty lo-fi tape bed with flutter, crackle and rolled-off treble.",
    "Radio drama": "Vintage radio-theatre warmth with compression and subtle hiss.",
    "Void oracle": "Vast, resonant prophecy from a huge echoing chamber.",
    "Wide stage": "Wide doubled voice with chorus and an open stereo image.",
}

# Moderate, musical ranges for the 'Surprise me' lab randomizer.
_RANDOM_RANGES: dict[str, tuple[float, float]] = {
    "bass": (-6, 8), "treble": (-6, 6), "presence": (0, 5), "air": (-2, 4),
    "punch": (15, 70), "width": (100, 150),
    "echo_ms": (90, 520), "echo_feedback": (0.20, 0.50),
    "echo_mix": (0.06, 0.24), "reverb": (0.08, 0.38),
    "reverb_size": (20, 90), "chorus": (0.10, 0.35),
    "warmth": (0.10, 0.55), "drive": (0.05, 0.28),
    "growl": (0.08, 0.40), "ring": (0.10, 0.30),
    "ring_rate": (90, 340), "tremolo": (0.08, 0.25),
    "tremolo_rate": (3.0, 8.0), "vibrato": (0.08, 0.22),
    "vibrato_rate": (3.0, 7.0), "flutter": (0.10, 0.35),
    "crush": (1, 4), "gate": (5, 30), "deess": (0.10, 0.45),
    "hiss": (4, 20),
}


def random_lab(seed: int | None = None) -> dict:
    """A tasteful, always-safe random voice-lab experiment.

    Every returned value is coerced into the registered parameter range so it
    can be saved into a profile or replayed from the CLI without surprises.
    The result always has at least one audible change.
    """
    rng = random.Random(seed)
    vals = advanced_defaults()
    vals["bass"] = rng.randint(-4, 8)
    vals["treble"] = rng.randint(-5, 6)
    vals["presence"] = rng.randint(0, 5)
    vals["punch"] = rng.randint(20, 65)
    vals["warmth"] = round(rng.uniform(0.12, 0.55), 2)
    vals["deess"] = round(rng.uniform(0.10, 0.40), 2)
    if rng.random() < 0.65:
        vals["air"] = rng.randint(1, 4)
    if rng.random() < 0.55:
        vals["width"] = rng.choice((110, 125, 140))
    if rng.random() < 0.45:
        vals["reverb"] = round(rng.uniform(0.10, 0.36), 2)
        vals["reverb_size"] = rng.randint(25, 90)
    if rng.random() < 0.35:
        vals["echo_mix"] = round(rng.uniform(0.08, 0.22), 2)
        vals["echo_ms"] = rng.randint(100, 480)
        vals["echo_feedback"] = round(rng.uniform(0.20, 0.45), 2)
    if rng.random() < 0.35:
        vals["chorus"] = round(rng.uniform(0.12, 0.34), 2)
    if rng.random() < 0.30:
        vals["drive"] = round(rng.uniform(0.08, 0.25), 2)
    if rng.random() < 0.28:
        vals["growl"] = round(rng.uniform(0.10, 0.38), 2)
    if rng.random() < 0.30:
        vals["tremolo"] = round(rng.uniform(0.08, 0.22), 2)
        vals["tremolo_rate"] = round(rng.uniform(3.0, 7.5), 1)
    if rng.random() < 0.30:
        vals["vibrato"] = round(rng.uniform(0.08, 0.22), 2)
        vals["vibrato_rate"] = round(rng.uniform(3.0, 6.5), 1)
    if rng.random() < 0.20:
        vals["flutter"] = round(rng.uniform(0.12, 0.35), 2)
    if rng.random() < 0.25:
        vals["crush"] = rng.randint(1, 3)
    if rng.random() < 0.25:
        vals["ring"] = round(rng.uniform(0.10, 0.28), 2)
        vals["ring_rate"] = rng.choice((90, 130, 200, 300))
    if rng.random() < 0.35:
        vals["gate"] = rng.randint(5, 28)
    if rng.random() < 0.25:
        vals["hiss"] = rng.randint(4, 18)
    # Guarantee the result is never a no-op even if every dice roll missed.
    if not any(abs(float(vals[k]) - float(PARAMS[k].default)) > 1e-6
               for k in ADVANCED_PARAMS):
        vals["warmth"] = 0.25
        vals["presence"] = 2
    return vals


def describe_effects(values: dict | None) -> str:
    """A short, human sentence for the current lab settings."""
    if not values:
        return ""

    def number(key: str, default: float = 0.0) -> float:
        try:
            return float(values.get(key, default))
        except (TypeError, ValueError):
            return default

    parts: list[str] = []
    if number("bass"):
        parts.append(f"Bass {int(round(number('bass'))):+d} dB")
    if number("treble"):
        parts.append(f"Treble {int(round(number('treble'))):+d} dB")
    if number("presence"):
        parts.append(f"Presence {int(round(number('presence'))):+d} dB")
    if number("air"):
        parts.append(f"Air {int(round(number('air'))):+d} dB")
    if number("punch"):
        parts.append(f"Punch {number('punch'):.0f}%")
    if number("width", 100) != 100:
        parts.append(f"Width {number('width', 100):.0f}%")
    if number("echo_mix"):
        parts.append(f"Echo {number('echo_ms', 300):.0f} ms "
                     f"({number('echo_mix') * 100:.0f}%)")
    if number("reverb"):
        size = number("reverb_size", 50)
        size_note = f" room {size:.0f}%" if abs(size - 50) >= 1 else ""
        parts.append(f"Reverb {number('reverb') * 100:.0f}%{size_note}")
    if number("chorus"):
        parts.append(f"Chorus {number('chorus') * 100:.0f}%")
    if number("warmth"):
        parts.append(f"Warmth {number('warmth') * 100:.0f}%")
    if number("drive"):
        parts.append(f"Drive {number('drive') * 100:.0f}%")
    if number("growl"):
        parts.append(f"Growl {number('growl') * 100:.0f}%")
    if number("ring"):
        parts.append(f"Ring {number('ring_rate', 220):.0f} Hz")
    if number("tremolo"):
        parts.append(f"Tremolo {number('tremolo_rate', 5):g} Hz")
    if number("vibrato"):
        parts.append(f"Vibrato {number('vibrato_rate', 5.5):g} Hz")
    if number("flutter"):
        parts.append(f"Flutter {number('flutter') * 100:.0f}%")
    if number("crush"):
        parts.append(f"Crush {number('crush'):.0f}")
    if number("gate"):
        parts.append(f"Gate {number('gate'):.0f}%")
    if number("deess"):
        parts.append(f"De-ess {number('deess') * 100:.0f}%")
    if number("hiss"):
        parts.append(f"Hiss {number('hiss'):.0f}%")
    return " · ".join(parts)


def lab_values(settings: dict | None = None) -> dict:
    """Neutral defaults, overlaid with whichever lab keys exist."""
    values = advanced_defaults()
    if settings:
        for key in ADVANCED_PARAMS:
            if key in settings:
                values[key] = settings[key]
    return values


