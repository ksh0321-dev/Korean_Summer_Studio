"""화면 테마: 맥 스타일 다크 · 라이트.

색은 TOKENS 한 곳에 모은다. style.qss는 `@이름` 자리에 그 값을 채운 틀이고,
코드에서 직접 칠하는 곳(타임라인 · 레벨 미터 등)은 color("이름")으로 같은 값을 쓴다.
'시스템 설정 따라'면 Windows(맥) 설정이 바뀔 때 같이 바뀐다.
"""

import re
from pathlib import Path

from PySide6.QtCore import QDir, QEvent, QObject, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication, QMenu

THEME_DIR = Path(__file__).resolve().parent
TEMPLATE = THEME_DIR / "style.qss"

SYSTEM, DARK, LIGHT = "system", "dark", "light"
MODES = {SYSTEM: "시스템 설정 따라", DARK: "다크", LIGHT: "라이트"}

# macOS 시스템 색을 바탕으로 (강조 = 시스템 파랑)
TOKENS: dict[str, dict[str, str]] = {
    DARK: {
        "icons": "dark",
        "bg": "#1e1e1e",
        "bar": "#2b2b2d",
        "bar_line": "#000000",
        "field": "#1c1c1e",
        "control": "#3a3a3c",
        "control_border": "#3a3a3c",
        "control_top": "#4a4a4d",
        "control_hover": "#444447",
        "control_down": "#545458",
        "control_off": "#2c2c2e",
        "text": "#e5e5ea",
        "text_strong": "#ffffff",
        "muted": "#8e8e93",
        "faint": "#636366",
        "line": "#3a3a3c",
        "line_soft": "#2c2c2e",
        "group": "#252527",
        "group_line": "#333336",
        "seg_bg": "#1c1c1e",
        "seg_on": "#545458",
        "seg_text": "#aeaeb2",
        "menu": "#2c2c2e",
        "menu_line": "#48484a",
        "hover": "rgba(255, 255, 255, 0.08)",
        "press": "rgba(255, 255, 255, 0.14)",
        "scroll": "rgba(255, 255, 255, 0.28)",
        "scroll_hover": "rgba(255, 255, 255, 0.45)",
        "groove": "#48484a",
        "knob": "#f2f2f7",
        "knob_border": "#f2f2f7",
        "check_border": "#636366",
        "check_bg": "#2c2c2e",
        "accent": "#0a84ff",
        "accent_top": "#3d9bff",
        "accent_soft": "rgba(10, 132, 255, 0.22)",
        "accent_text": "#4da3ff",
        "select": "#0a64d0",
        "warn": "#ff9f0a",
        "yellow": "#ffd60a",
        "red": "#ff453a",
        "red_hover": "#ff5e55",
        # 코드에서 직접 칠하는 곳
        "timeline_bg": "#161618",
        "track_bg": "#1c1c1f",
        "audio_bg": "#1a1c1b",
        "header_bg": "#232325",
        "lane_bg": "#141416",
        "off_bg": "#5a2a2a",
        "off_text": "#c8a0a0",
        "grid": "rgba(255, 255, 255, 0.27)",
        "hidden_shade": "rgba(22, 22, 26, 0.67)",
        "current_row": "#0a3d78",
        "meter_bg": "#111114",
    },
    LIGHT: {
        "icons": "light",
        "bg": "#ececec",
        "bar": "#e3e3e3",
        "bar_line": "#c4c4c4",
        "field": "#ffffff",
        "control": "#ffffff",
        "control_border": "#c8c8cc",
        "control_top": "#d4d4d8",
        "control_hover": "#f4f4f6",
        "control_down": "#e2e2e6",
        "control_off": "#f2f2f2",
        "text": "#1d1d1f",
        "text_strong": "#000000",
        "muted": "#6e6e73",
        "faint": "#a1a1a6",
        "line": "#d1d1d6",
        "line_soft": "#e0e0e3",
        "group": "#f6f6f6",
        "group_line": "#d8d8dc",
        "seg_bg": "#dcdcdf",
        "seg_on": "#ffffff",
        "seg_text": "#3c3c43",
        "menu": "#f6f6f6",
        "menu_line": "#c8c8cc",
        "hover": "rgba(0, 0, 0, 0.06)",
        "press": "rgba(0, 0, 0, 0.11)",
        "scroll": "rgba(0, 0, 0, 0.30)",
        "scroll_hover": "rgba(0, 0, 0, 0.48)",
        "groove": "#d1d1d6",
        "knob": "#ffffff",
        "knob_border": "#c8c8cc",
        "check_border": "#b0b0b5",
        "check_bg": "#ffffff",
        "accent": "#007aff",
        "accent_top": "#007aff",
        "accent_soft": "rgba(0, 122, 255, 0.15)",
        "accent_text": "#0064d2",
        "select": "#0063e1",
        "warn": "#c96d00",
        "yellow": "#a07800",
        "red": "#ff3b30",
        "red_hover": "#ff5a50",
        "timeline_bg": "#e4e4e6",
        "track_bg": "#f1f1f3",
        "audio_bg": "#edf0ee",
        "header_bg": "#dcdcdf",
        "lane_bg": "#e9e9ec",
        "off_bg": "#f3d3d3",
        "off_text": "#9b3a3a",
        "grid": "rgba(0, 0, 0, 0.24)",
        "hidden_shade": "rgba(236, 236, 236, 0.67)",
        "current_row": "#cfe3ff",
        "meter_bg": "#d8d8dc",
    },
}

_current = DARK
_TOKEN = re.compile(r"@([a-z_]+)")
_RGBA = re.compile(r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\)")


def resolve(mode: str, system_dark: bool) -> str:
    """설정값(system · dark · light) → 실제로 쓸 테마."""
    if mode in (DARK, LIGHT):
        return mode
    return DARK if system_dark else LIGHT


def render(name: str) -> str:
    """style.qss 틀의 `@이름`을 그 테마 값으로 채운다 (모르는 이름이면 KeyError — 오타를 숨기지 않는다)."""
    tokens = TOKENS[name]
    return _TOKEN.sub(lambda m: tokens[m.group(1)], TEMPLATE.read_text(encoding="utf-8"))


def to_qcolor(value: str) -> QColor:
    match = _RGBA.fullmatch(value)
    if match:
        r, g, b, a = match.groups()
        return QColor(int(r), int(g), int(b), round(float(a) * 255))
    return QColor(value)


def current() -> str:
    return _current


def color(key: str) -> QColor:
    """지금 테마의 색 (코드에서 직접 칠하는 곳에서 그릴 때마다 부른다)."""
    return to_qcolor(TOKENS[_current][key])


def palette(name: str) -> QPalette:
    """QSS가 닿지 않는 곳(대화상자 기본색 · 표 · 직접 그리는 글자)도 같은 색이 되게."""
    t = {k: to_qcolor(v) for k, v in TOKENS[name].items() if k != "icons"}
    p = QPalette()
    roles = QPalette.ColorRole
    for role, key in (
        (roles.Window, "bg"), (roles.WindowText, "text"), (roles.Base, "field"), (roles.AlternateBase, "group"),
        (roles.Text, "text"), (roles.Button, "control"), (roles.ButtonText, "text"), (roles.BrightText, "text_strong"),
        (roles.ToolTipBase, "menu"), (roles.ToolTipText, "text"), (roles.PlaceholderText, "faint"),
        (roles.Highlight, "accent"), (roles.HighlightedText, "text_strong" if name == DARK else "field"),
        (roles.Link, "accent_text"), (roles.Mid, "line"), (roles.Dark, "bar_line"), (roles.Light, "control_top"),
    ):
        p.setColor(role, t[key])
    p.setColor(QPalette.ColorGroup.Disabled, roles.Text, t["faint"])
    p.setColor(QPalette.ColorGroup.Disabled, roles.WindowText, t["faint"])
    p.setColor(QPalette.ColorGroup.Disabled, roles.ButtonText, t["faint"])
    return p


class _RoundPopups(QObject):
    """메뉴를 둥글게: 창 틀 없이 바탕을 투명하게 해야 QSS의 border-radius 바깥이 비어 보인다 (창을 만들기 전에)."""

    def eventFilter(self, obj, event) -> bool:
        if event.type() == QEvent.Type.Polish and isinstance(obj, QMenu) and not obj.testAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        ):
            obj.setWindowFlags(obj.windowFlags() | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
            obj.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        return False


class ThemeManager(QObject):
    """앱에 테마를 입히고, '시스템 설정 따라'면 시스템이 바뀔 때 다시 입힌다."""

    changed = Signal(str)  # 실제로 쓰는 테마 (dark · light)

    def __init__(self, app: QApplication, mode: str = SYSTEM) -> None:
        global _manager
        super().__init__(app)
        _manager = self
        self._app = app
        self._mode = mode if mode in MODES else SYSTEM
        QDir.setSearchPaths("theme", [str(THEME_DIR)])  # style.qss의 url(theme:icons/…)
        self._rounder = _RoundPopups(self)
        app.installEventFilter(self._rounder)
        app.styleHints().colorSchemeChanged.connect(self._on_system_changed)
        self._apply()

    @property
    def mode(self) -> str:
        return self._mode

    def set_mode(self, mode: str) -> None:
        mode = mode if mode in MODES else SYSTEM
        if mode != self._mode:
            self._mode = mode
            self._apply()

    def _system_dark(self) -> bool:
        return self._app.styleHints().colorScheme() == Qt.ColorScheme.Dark

    def _on_system_changed(self, _scheme) -> None:
        if self._mode == SYSTEM and resolve(SYSTEM, self._system_dark()) != _current:
            self._apply()

    def _apply(self) -> None:
        global _current
        hints = self._app.styleHints()
        # 시스템 따라: 앱이 정한 값을 지워야 시스템 값이 읽힌다. 다크·라이트: 창 제목줄도 그 색으로
        hints.blockSignals(True)
        hints.setColorScheme(
            Qt.ColorScheme.Unknown if self._mode == SYSTEM else Qt.ColorScheme.Dark if self._mode == DARK else Qt.ColorScheme.Light
        )
        hints.blockSignals(False)
        name = resolve(self._mode, self._system_dark())
        _current = name
        self._app.setPalette(palette(name))
        self._app.setStyleSheet(render(name))
        for widget in self._app.allWidgets():  # 직접 칠하는 위젯도 새 색으로
            widget.update()
        self.changed.emit(name)


_manager: ThemeManager | None = None


def set_mode(mode: str) -> None:
    """설정에서 테마를 바꿨을 때 (앱이 ThemeManager로 켜지지 않았으면 — 테스트 — 아무것도 안 한다)."""
    if _manager is not None:
        _manager.set_mode(mode)


def apply_static(app: QGuiApplication, name: str) -> None:
    """테스트·캡처용: 시스템을 보지 않고 그 테마를 바로 입힌다."""
    global _current
    QDir.setSearchPaths("theme", [str(THEME_DIR)])
    _current = name
    app.setPalette(palette(name))
    app.setStyleSheet(render(name))
