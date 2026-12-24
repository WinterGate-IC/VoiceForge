"""The Voice Lab dialog: Qt presentation for the continuous lab controls.

All preset values, descriptions, ranges and summary logic live in the
Qt-free ``voice_lab`` module so the CLI and web front-ends share them without
importing PySide6.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QSlider, QTabWidget, QVBoxLayout, QWidget,
)

from .settings import PARAMS, advanced_defaults
from .voice_lab import (
    CLEANUP, CHARACTER, GROUPS, KNOBS, PRESETS, PRESET_DESCRIPTIONS,
    SPACE, TONE, Knob, describe_effects, lab_values, random_lab,
)


class KnobRow(QWidget):
    """One labelled slider with a live numeric readout."""

    def __init__(self, knob: Knob, value: float, parent=None) -> None:
        super().__init__(parent)
        self.knob = knob
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(knob.lo, knob.hi)
        self.slider.setValue(self._to_slider(value))
        self.slider.setPageStep(max(1, (knob.hi - knob.lo) // 12))
        self.slider.setToolTip(PARAMS[knob.key].help)

        name = QLabel(knob.label)
        name.setMinimumWidth(150)
        name.setToolTip(PARAMS[knob.key].help)
        self.readout = QLabel()
        self.readout.setMinimumWidth(78)
        self.readout.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(10)
        row.addWidget(name)
        row.addWidget(self.slider, 1)
        row.addWidget(self.readout)

        self.slider.valueChanged.connect(self._refresh)
        self._refresh(self.slider.value())

    def _to_slider(self, value: float) -> int:
        return int(round(float(value) * self.knob.scale))

    def _refresh(self, raw: int) -> None:
        value = raw / self.knob.scale
        if self.knob.scale == 1:
            text = f"{int(value):+d}" if self.knob.signed else str(int(value))
        elif self.knob.suffix == "%":
            # Fractional controls (0..1) with scale=100 should read as real
            # percentages (0.35 -> 35%), not 0.35%.
            pct = value * 100.0
            text = f"{pct:.0f}" if abs(pct - round(pct)) < 0.05 else f"{pct:.1f}"
        else:
            text = f"{value:.2f}".rstrip("0").rstrip(".")
        self.readout.setText(f"{text}{self.knob.suffix}")

    def value(self) -> int | float:
        raw = self.slider.value() / self.knob.scale
        return raw if self.knob.scale != 1 else int(raw)


class AdvancedEffectsDialog(QDialog):
    """Modal voice lab. Read ``values()`` after a successful ``exec()``."""

    def __init__(self, values: dict | None = None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Voice Lab — advanced sound design")
        self.setModal(True)
        self.resize(900, 760)
        self.apply_and_preview = False
        self.apply_and_randomize = False
        self._rows: dict[str, KnobRow] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 14)
        layout.setSpacing(12)

        title = QLabel("Shape the voice itself")
        title.setObjectName("title")
        layout.addWidget(title)
        intro = QLabel(
            "Every control below is a normal setting: preview it, save it into "
            "a voice, and undo it later. Start from a preset or build your own.")
        intro.setWordWrap(True)
        intro.setObjectName("muted")
        layout.addWidget(intro)

        preset_box = QGroupBox("Start from a preset")
        preset_layout = QGridLayout(preset_box)
        preset_layout.setHorizontalSpacing(8)
        preset_layout.setVerticalSpacing(6)
        for index, name in enumerate(PRESETS):
            button = QPushButton(name)
            button.setMinimumHeight(28)
            button.setToolTip(PRESET_DESCRIPTIONS.get(name, "Load this voice lab preset"))
            button.clicked.connect(
                lambda _checked=False, preset=name: self._apply_preset(preset))
            preset_layout.addWidget(button, index // 5, index % 5)
        layout.addWidget(preset_box)

        self.tabs = QTabWidget()
        for title, knobs in GROUPS:
            self.tabs.addTab(self._page(knobs), title)
        layout.addWidget(self.tabs, 1)

        self.summary = QLabel()
        self.summary.setWordWrap(True)
        self.summary.setObjectName("mutedSmall")
        layout.addWidget(self.summary)

        footer = QHBoxLayout()
        reset = QPushButton("Reset all")
        reset.clicked.connect(self._reset)
        footer.addWidget(reset)
        randomize = QPushButton("Surprise me")
        randomize.setToolTip("Randomise the voice lab with a tasteful, safe combination of controls.")
        randomize.clicked.connect(self._randomize)
        footer.addWidget(randomize)
        footer.addStretch(1)
        preview = QPushButton("Apply & preview")
        preview.setToolTip(
            "Keep these settings and render a short preview right away.")
        preview.clicked.connect(self._apply_and_preview)
        footer.addWidget(preview)
        apply_button = QPushButton("Apply")
        apply_button.setObjectName("primary")
        apply_button.setDefault(True)
        apply_button.clicked.connect(self.accept)
        footer.addWidget(apply_button)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        footer.addWidget(cancel)
        layout.addLayout(footer)

        self._set_values(lab_values(values))
        self._update_summary()

    # ---- construction --------------------------------------------------
    def _page(self, knobs: tuple[Knob, ...]) -> QScrollArea:
        content = QWidget()
        column = QVBoxLayout(content)
        column.setContentsMargins(12, 12, 12, 12)
        column.setSpacing(12)
        for knob in knobs:
            row = KnobRow(knob, lab_values().get(knob.key, 0))
            row.slider.valueChanged.connect(self._update_summary)
            self._rows[knob.key] = row
            column.addWidget(row)
        column.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        return scroll

    # ---- values --------------------------------------------------------
    def _set_values(self, values: dict) -> None:
        for key, row in self._rows.items():
            row.slider.blockSignals(True)
            row.slider.setValue(row._to_slider(values.get(key, row.knob.lo)))
            row.slider.blockSignals(False)
            # setValue() does not emit while signals are blocked, so refresh
            # the numeric readout explicitly. Without this, a reopened preset
            # showed the correct slider positions with stale "0" labels.
            row._refresh(row.slider.value())

    def values(self) -> dict:
        out: dict = {}
        for key, row in self._rows.items():
            spec = PARAMS[key]
            value = row.value()
            out[key] = int(value) if spec.kind == "int" else round(float(value), 2)
        return out

    def _reset(self) -> None:
        self._set_values(advanced_defaults())
        self._update_summary()

    def _randomize(self) -> None:
        self._set_values(random_lab())
        self._update_summary()

    def _apply_preset(self, name: str) -> None:
        settings = advanced_defaults()
        settings.update(PRESETS.get(name, {}))
        self._set_values(settings)
        self._update_summary()

    def _update_summary(self) -> None:
        text = describe_effects(self.values())
        self.summary.setText(
            f"Active: {text}" if text else
            "Active: none. The voice is untouched by the lab.")

    def _apply_and_preview(self) -> None:
        self.apply_and_preview = True
        self.accept()
