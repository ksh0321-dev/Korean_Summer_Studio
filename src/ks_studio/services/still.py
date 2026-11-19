"""그림 읽기·저장: 그림 클립(사진·PNG를 그대로 타임라인에 — core.stills)의 RGBA 읽기, 지금 화면을 사진(썸네일)으로 저장.

예전에는 사진을 5초짜리 영상으로 바꿔 넣었다 (알파가 버려져 투명한 곳이 검게 나오고 5초를 넘길 수 없었다).
그렇게 만든 옛 프로젝트의 .mp4는 영상으로 그대로 열린다.
"""

from pathlib import Path

import numpy as np

from ks_studio.core.stills import is_still
from ks_studio.services.yuv import to_rgb

PHOTO_LONG_SIDE = 3840  # 이보다 큰 그림은 줄인다 (4K)


def is_image(path: Path) -> bool:
    return is_still(path)


def read_image(path: Path) -> np.ndarray | None:
    """사진 → RGB 배열 (휴대폰 사진의 회전 정보까지 반영). 못 읽으면 None."""
    rgba = read_image_rgba(path)
    return None if rgba is None else np.ascontiguousarray(rgba[..., :3])


def read_image_rgba(path: Path) -> np.ndarray | None:
    """그림 → RGBA 배열 (알파는 곱하지 않은 값, 투명도 없는 그림은 255). EXIF 회전 반영, 긴 변 4K까지. 못 읽으면 None."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage, QImageReader

    reader = QImageReader(str(path))
    reader.setAutoTransform(True)  # EXIF 회전
    image = reader.read()
    if image.isNull():
        return None
    if max(image.width(), image.height()) > PHOTO_LONG_SIDE:
        image = image.scaled(PHOTO_LONG_SIDE, PHOTO_LONG_SIDE, Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
    image = image.convertToFormat(QImage.Format.Format_RGBA8888)
    h, w = image.height(), image.width()
    return np.frombuffer(image.constBits(), np.uint8).reshape(h, image.bytesPerLine())[:, : w * 4].reshape(h, w, 4).copy()


def save_still(rgb: np.ndarray, output: Path) -> Path:
    """RGB 배열 → JPG·PNG (확장자대로)."""
    from PySide6.QtGui import QImage

    rgb = np.ascontiguousarray(rgb)
    h, w = rgb.shape[:2]
    output.parent.mkdir(parents=True, exist_ok=True)
    if not QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888).save(str(output), quality=95):
        raise OSError(f"저장하지 못했습니다: {output}")
    return output


def timeline_still(project, workspace, sources, frame: int, with_overlays: bool = True) -> np.ndarray:
    """타임라인 frame번째 장면을 결과물 크기 그대로 (글자·자막까지 구워서) — 썸네일용."""
    from ks_studio.services.captions import OverlayBurner
    from ks_studio.services.render import TimelineRenderer, canvas_size

    size = canvas_size(project, workspace, sources)
    renderer = TimelineRenderer(project, workspace, sources, size, "yuv420p")
    for t, image, _ in renderer.frames(max(0, frame), with_audio=False):
        if with_overlays and (project.subtitles.cues or project.texts):
            image.pts = t
            image = OverlayBurner(project.subtitles, project.texts, size, project.fps)(image)
        return to_rgb(image)
    raise ValueError("타임라인이 비어 있습니다")
