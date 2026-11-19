"""앱 글꼴: Pretendard (SIL Open Font License 1.1 — 무료, 프로그램에 넣어 배포 가능, 영상에 자막으로 써도 된다).

assets/fonts/에 Regular·SemiBold·Bold를 넣어 두고 앱을 켤 때 등록한다 (사용자 PC에 설치할 필요 없음).
화면 글꼴과 자막(내보내기에 굽는 글씨)이 같은 글꼴을 쓴다. 등록을 못 하면 맑은 고딕으로 그린다.
"""

import os
import sys
from pathlib import Path

FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
FAMILY = "Pretendard"
FALLBACK = "Malgun Gothic"
_loaded: bool | None = None


def register_fonts() -> bool:
    """한 번만 등록한다 (QGuiApplication이 있어야 한다). 성공하면 True."""
    global _loaded
    if _loaded is None:
        from PySide6.QtGui import QFontDatabase

        ids = [QFontDatabase.addApplicationFont(str(path)) for path in sorted(FONT_DIR.glob("*.otf"))]
        _loaded = bool(ids) and all(i >= 0 for i in ids)
    return _loaded


def family() -> str:
    return FAMILY if register_fonts() else FALLBACK


SMOOTH_PLATFORM = "windows:fontengine=freetype"


def smooth_text() -> None:
    """QApplication을 만들기 전에. Windows 기본(DirectWrite + ClearType)은 글자 가장자리에 빨강·파랑 번짐이 생기고
    힌팅으로 획이 깎여 글자가 조금씩 깨져 보인다. FreeType 엔진 + 힌팅 없음(ui_font) = 맥처럼 회색으로 부드럽게.
    실측(2026-11-10): 색 번짐 화소 100% → 0%, 다시 그리는 시간 0.17~0.18ms → 0.15~0.16ms (느려지지 않음).
    QT_QPA_PLATFORM을 이미 정했으면(테스트의 offscreen 등) 건드리지 않는다."""
    if sys.platform == "win32" and not os.environ.get("QT_QPA_PLATFORM"):
        os.environ["QT_QPA_PLATFORM"] = SMOOTH_PLATFORM


def ui_font(point_size: float = 10, bold: bool = False):
    """화면 글꼴: 힌팅 없이 (글꼴 모양 그대로, 맥과 같은 방식)."""
    from PySide6.QtGui import QFont

    font = QFont(family())
    font.setPointSizeF(point_size)
    font.setBold(bold)
    font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    return font
