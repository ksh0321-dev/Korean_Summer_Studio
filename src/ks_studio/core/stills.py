"""그림 클립: 사진·PNG를 영상으로 바꾸지 않고 그대로 타임라인에 놓는다 (투명한 곳은 아래 줄이 보인다).

그림은 길이가 없으므로 타임라인에서는 STILL_FPS로 STILL_MAX_SECONDS짜리 원본처럼 다룬다 (마음대로 늘이고 줄인다).
놓을 때 기본 길이는 STILL_SECONDS. 순수 계산 — 파일·Qt 접근 없음.
"""

from pathlib import Path

IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
STILL_FPS = 30
STILL_SECONDS = 5.0  # 놓을 때 기본 길이
STILL_MAX_SECONDS = 3600  # 늘일 수 있는 한계 (1시간)


def is_still(source: str | Path) -> bool:
    """그림 원본인가 (확장자로)."""
    return Path(str(source)).suffix.lower() in IMAGE_SUFFIXES


def still_frames(fps: float) -> int:
    """그림을 놓을 때 기본 길이 (프레임)."""
    return round(STILL_SECONDS * fps)
