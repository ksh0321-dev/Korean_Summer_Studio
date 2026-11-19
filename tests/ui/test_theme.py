"""맥 스타일 테마: 다크·라이트 토큰 · QSS 틀 · 아이콘 · 메뉴 둥근 모서리 · 단계 세그먼트 가운데 · 글자 설정."""

import os
import re
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMenu

from ks_studio.ui import theme


def app():
    return QApplication.instance() or QApplication([])


def test_dark_and_light_have_the_same_tokens():
    assert set(theme.TOKENS[theme.DARK]) == set(theme.TOKENS[theme.LIGHT])


def test_template_fills_every_token_and_icons_exist():
    for name in (theme.DARK, theme.LIGHT):
        qss = theme.render(name)
        assert not re.search(r"@[a-z_]+", qss)  # 채우지 못한 자리 없음
        icons = re.findall(r"url\(theme:([^)]+\.svg)\)", qss)
        assert len(icons) >= 8
        for icon in icons:
            assert (theme.THEME_DIR / icon).is_file(), icon
    assert "#3fd1c7" not in theme.render(theme.DARK)  # 예전 청록 강조색은 없다
    assert theme.TOKENS[theme.DARK]["accent"] == "#0a84ff" and theme.TOKENS[theme.LIGHT]["accent"] == "#007aff"


def test_resolve_mode():
    assert theme.resolve(theme.DARK, system_dark=False) == theme.DARK
    assert theme.resolve(theme.LIGHT, system_dark=True) == theme.LIGHT
    assert theme.resolve(theme.SYSTEM, system_dark=True) == theme.DARK
    assert theme.resolve(theme.SYSTEM, system_dark=False) == theme.LIGHT


def test_rgba_tokens_become_translucent_colors():
    c = theme.to_qcolor("rgba(10, 132, 255, 0.22)")
    assert (c.red(), c.green(), c.blue(), c.alpha()) == (10, 132, 255, 56)
    assert theme.to_qcolor("#0a84ff").alpha() == 255


def test_manager_switches_theme_and_painted_colors():
    a = app()
    manager = theme.ThemeManager(a, theme.DARK)
    try:
        assert theme.current() == theme.DARK
        assert theme.color("timeline_bg").name() == theme.TOKENS[theme.DARK]["timeline_bg"]
        assert "#1e1e1e" in a.styleSheet()
        theme.set_mode(theme.LIGHT)
        assert theme.current() == theme.LIGHT and manager.mode == theme.LIGHT
        assert theme.color("timeline_bg").name() == theme.TOKENS[theme.LIGHT]["timeline_bg"]
        assert "#ececec" in a.styleSheet()
        manager.set_mode("이상한 값")  # 모르는 값은 '시스템 따라'
        assert manager.mode == theme.SYSTEM
    finally:
        a.removeEventFilter(manager._rounder)
        theme._manager = None


def test_menus_get_transparent_corners():
    a = app()
    manager = theme.ThemeManager(a, theme.DARK)
    try:
        menu = QMenu()
        menu.addAction("하나")
        menu.ensurePolished()
        assert menu.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        assert menu.windowFlags() & Qt.WindowType.FramelessWindowHint
    finally:
        a.removeEventFilter(manager._rounder)
        theme._manager = None


def test_theme_setting_is_saved_and_old_files_default_to_system(tmp_path):
    from ks_studio.core.settings import AppSettings

    path = tmp_path / "settings.json"
    AppSettings(theme=theme.LIGHT).save(path)
    assert AppSettings.load(path).theme == theme.LIGHT
    path.write_text("{}", encoding="utf-8")  # 예전 설정 파일: 칸이 없다
    assert AppSettings.load(path).theme == theme.SYSTEM


def test_settings_tab_offers_theme_modes():
    app()
    from ks_studio.core.settings import AppSettings
    from ks_studio.ui.settings.general_tabs import DefaultsTab

    tab = DefaultsTab(AppSettings(theme=theme.DARK))
    assert [tab.theme_combo.itemData(i) for i in range(tab.theme_combo.count())] == list(theme.MODES)
    assert tab.apply(AppSettings())["theme"] == theme.DARK
    tab.theme_combo.setCurrentIndex(tab.theme_combo.findData(theme.LIGHT))
    assert tab.apply(AppSettings())["theme"] == theme.LIGHT


def test_smooth_text_only_on_windows_and_never_overrides(monkeypatch):
    from ks_studio.app import fonts

    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setattr(fonts.sys, "platform", "win32")
    fonts.smooth_text()
    assert os.environ["QT_QPA_PLATFORM"] == fonts.SMOOTH_PLATFORM
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")  # 이미 정해 뒀으면 그대로
    fonts.smooth_text()
    assert os.environ["QT_QPA_PLATFORM"] == "offscreen"
    monkeypatch.delenv("QT_QPA_PLATFORM")
    monkeypatch.setattr(fonts.sys, "platform", "darwin")  # 맥은 원래 회색 AA
    fonts.smooth_text()
    assert "QT_QPA_PLATFORM" not in os.environ


def test_ui_and_caption_fonts_are_unhinted():
    app()
    from ks_studio.app.fonts import ui_font
    from ks_studio.services.captions import _font

    assert ui_font(10).hintingPreference() == QFont.HintingPreference.PreferNoHinting
    assert _font(48).hintingPreference() == QFont.HintingPreference.PreferNoHinting


def test_stage_segment_sits_in_the_middle_of_the_top_bar(tmp_path, monkeypatch):
    a = app()
    from ks_studio.core.settings import AppSettings
    from ks_studio.services.devices import DeviceMonitor
    from ks_studio.ui.main_window import MainWindow
    from ks_studio.ui.recorder.recorder_page import RecorderPage

    monkeypatch.setattr(RecorderPage, "_start_devices", lambda self: None)  # 카메라·마이크를 켜지 않는다
    window = MainWindow(AppSettings(workspace_dir=str(tmp_path), check_updates=False), tmp_path / "s.json", tmp_path,
                        DeviceMonitor(a))
    try:
        window.resize(1600, 900)
        window.show()
        for _ in range(5):
            a.processEvents()
            window._center_stages()
            window.top_bar.layout().activate()
        segment = window.stage_segment.geometry()
        assert window.stage_segment.objectName() == "stageSegment"
        assert all(window.stage_buttons.button(i).parent() is window.stage_segment for i in range(5))
        assert abs(segment.center().x() - window.top_bar.width() / 2) <= 2
    finally:
        window.editor_page.deactivate()
        window.hide()
        window.deleteLater()
