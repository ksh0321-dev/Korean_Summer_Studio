"""상태 표시줄 오른쪽 표시: 화면들이 보내는 표시 이름이 모두 있어야 한다 (없으면 보낼 때마다 KeyError)."""

import re
from pathlib import Path

from PySide6.QtWidgets import QApplication

from ks_studio.ui.widgets.status_bar import INDICATORS, StatusBar

UI_DIR = Path(__file__).resolve().parents[2] / "src" / "ks_studio" / "ui"


def app():
    return QApplication.instance() or QApplication([])


def test_highlight_progress_shows_and_hides():
    app()
    bar = StatusBar()
    bar.set_indicator("highlight", "하이라이트 분석 · a.mp4 40%")
    assert bar._indicators["highlight"].text().endswith("40%") and not bar._indicators["highlight"].isHidden()
    bar.set_indicator("highlight", "")
    assert bar._indicators["highlight"].isHidden()


def test_every_emitted_indicator_is_registered():
    emitted = set()
    for path in UI_DIR.rglob("*.py"):
        emitted |= set(re.findall(r'indicator\.emit\(\s*"([a-z_]+)"', path.read_text(encoding="utf-8")))
    assert emitted  # 찾는 식이 맞는지 (fps · recording · highlight를 보낸다)
    assert emitted <= set(INDICATORS), emitted - set(INDICATORS)
