"""그림 읽기(RGBA · 깨진 파일)와 지금 화면 저장."""

import numpy as np
import pytest

pytest.importorskip("cv2")

from PySide6.QtGui import QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from ks_studio.services.still import is_image, read_image, read_image_rgba, save_still  # noqa: E402


@pytest.fixture(scope="module", autouse=True)
def app():
    return QApplication.instance() or QApplication([])


def _png(path, w=101, h=60):
    image = QImage(w, h, QImage.Format.Format_RGB888)
    image.fill(0x3366CC)
    assert image.save(str(path))
    return path


def test_read_image_gives_rgb_and_rgba(tmp_path):
    photo = _png(tmp_path / "photo.png")
    assert is_image(photo) and not is_image(tmp_path / "a.mp4")
    rgb, rgba = read_image(photo), read_image_rgba(photo)
    assert rgb.shape == (60, 101, 3) and rgba.shape == (60, 101, 4)
    assert abs(int(rgb[30, 50, 2]) - 0xCC) < 3 and (rgba[..., 3] == 255).all()  # 투명도 없는 그림은 알파 255


def test_broken_image_reads_as_none(tmp_path):
    bad = tmp_path / "bad.png"
    bad.write_bytes(b"not an image")
    assert read_image(bad) is None and read_image_rgba(bad) is None


def test_save_still_roundtrip(tmp_path):
    rgb = np.zeros((40, 60, 3), np.uint8)
    rgb[:, :30] = (250, 10, 10)
    out = save_still(rgb, tmp_path / "shots" / "a.png")
    back = read_image(out)
    assert back.shape == (40, 60, 3) and back[5, 5, 0] > 240 and back[5, 50, 0] < 15
