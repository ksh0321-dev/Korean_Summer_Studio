"""그림 클립 (사진·PNG를 영상으로 바꾸지 않고 그대로): 투명한 곳은 아래가 보이게 · 길이 자유 · 영상 전용 기능에서는 빠진다."""

import numpy as np
import pytest
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from ks_studio.core.project import Clip, Placement, Project
from ks_studio.core.stills import STILL_FPS, STILL_MAX_SECONDS, is_still
from ks_studio.core.workspace import Workspace
from ks_studio.services.render import TimelineRenderer
from ks_studio.services.sources import SourceCache, compute_thumbnails, probe
from tests.services.test_render_tracks import SIZE, make_source

RED = (230, 30, 30)


@pytest.fixture(scope="module", autouse=True)
def app():
    return QApplication.instance() or QApplication([])


def rgba_png(path, w=SIZE, h=SIZE):
    """왼쪽 절반 투명 · 오른쪽 절반 빨강(불투명) · 가운데 두 줄 반투명(알파 128)."""
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[:, w // 2 :] = (*RED, 255)
    rgba[:, w // 2 - 2 : w // 2] = (*RED, 128)
    image = QImage(rgba.tobytes(), w, h, 4 * w, QImage.Format.Format_RGBA8888)
    assert image.save(str(path))
    return path


@pytest.fixture()
def ws(tmp_path):
    make_source(tmp_path / "blue.mp4", 2, 30, 30)  # 파랑 화면 1초
    rgba_png(tmp_path / "logo.png")
    return Workspace(tmp_path)


def render_at(ws, project, t, size=SIZE):
    frames = TimelineRenderer(project, ws, SourceCache(), (size, size), "rgb24").frames(start=t, with_audio=False)
    return next(frames)[1].to_ndarray(format="rgb24").astype(int)


def test_still_sources_are_recognized_and_never_cover():
    assert is_still("media/logo.PNG") and is_still("a.jpg") and not is_still("a.mp4")
    assert not Clip("logo.png", 0, 30).covers  # 투명한 곳 아래가 보여야 하므로 '화면을 다 덮는다'로 보지 않는다
    assert Clip("a.mp4", 0, 30).covers


def test_probe_gives_long_silent_still(ws):
    info = probe(ws.root / "logo.png")
    assert info is not None and info.still and not info.has_audio
    assert (info.width, info.height, info.fps) == (SIZE, SIZE, STILL_FPS)
    assert info.duration == STILL_MAX_SECONDS  # 타임라인에서 마음대로 늘인다
    assert not probe(ws.root / "blue.mp4").still


def test_transparent_png_on_upper_track_shows_video_below(ws):
    project = Project(fps=30, clips=(Clip("blue.mp4", 0, 30, fps=30),),
                      overlays=(Placement(Clip("logo.png", 0, 30, fps=STILL_FPS), 2, 0),))
    frame = render_at(ws, project, 5)
    left, right, edge = frame[SIZE // 2, 4], frame[SIZE // 2, SIZE - 4], frame[SIZE // 2, SIZE // 2 - 1]
    assert left[2] > 200 and left[0] < 30  # 투명한 곳: 아래 파랑 그대로 (예전에는 검게)
    assert np.abs(right - RED).max() <= 6  # 불투명한 곳: 그림
    assert 90 < edge[0] < 160 and 90 < edge[2] < 160  # 알파 128: 반반


def test_opacity_multiplies_alpha_and_still_can_be_longer_than_five_seconds(ws):
    long = 30 * 20  # 20초 (예전에는 사진이 5초짜리 영상이라 못 늘였다)
    project = Project(fps=30, clips=(Clip("blue.mp4", 0, 30, fps=30),),
                      overlays=(Placement(Clip("logo.png", 0, long, fps=STILL_FPS, opacity=0.5), 2, 0),))
    assert project.duration == long
    late = render_at(ws, project, long - 5)  # 파랑 영상이 끝난 뒤: 검은 바탕 위 반투명 빨강
    assert abs(late[SIZE // 2, SIZE - 4][0] - RED[0] * 0.5) <= 8 and late[SIZE // 2, 4].max() <= 6


def test_still_on_main_track_sits_on_black(ws):
    project = Project(fps=30, clips=(Clip("logo.png", 0, 60, fps=STILL_FPS),))
    frame = render_at(ws, project, 10)
    assert frame[SIZE // 2, 4].max() <= 6 and np.abs(frame[SIZE // 2, SIZE - 4] - RED).max() <= 6


def test_shrunk_and_rotated_still_keeps_its_alpha(ws):
    project = Project(fps=30, clips=(Clip("blue.mp4", 0, 30, fps=30),),
                      overlays=(Placement(Clip("logo.png", 0, 30, fps=STILL_FPS, scale=0.5, rotation=90), 2, 0),))
    frame = render_at(ws, project, 3)
    # 90° 돌리면 빨강이 아래 절반으로. 반 크기라 가운데 32px 안에만
    assert np.abs(frame[SIZE // 2 + 10, SIZE // 2] - RED).max() <= 10
    assert frame[SIZE // 2 - 10, SIZE // 2][2] > 200  # 위 절반(투명)은 파랑
    assert frame[4, 4][2] > 200  # 그림 밖도 파랑


def test_thumbnail_and_workspace_lists(ws):
    thumbs = compute_thumbnails(ws.root / "logo.png")
    assert len(thumbs.times) == 1 and thumbs.images.shape[0] == 1
    from ks_studio.core.edits import add_media

    project = add_media(add_media(Project(), "logo.png"), "blue.mp4")
    project.save(ws.project_file)
    assert ws.videos() == ["blue.mp4"]  # AI 보정·색 보정·내보내기 탭에는 영상만


def test_color_and_ai_tabs_list_only_videos(ws):
    """색 보정 · AI 보정 탭은 목록을 따로 만든다 — 그림이 끼면 안 된다 (설명서 화면을 찍다 찾음)."""
    from types import SimpleNamespace

    from ks_studio.core.edits import add_media
    from ks_studio.ui.beautify.beautify_page import BeautifyPage
    from ks_studio.ui.color.color_page import ColorPage

    add_media(add_media(Project(), "logo.png"), "blue.mp4").save(ws.project_file)
    page = SimpleNamespace(_workspace=ws, _state=SimpleNamespace(imported=("other.png",)))
    assert ColorPage._sources_list(page) == ["blue.mp4"]
    assert BeautifyPage._sources_list(page) == ["blue.mp4"]
