"""이전 버전에서 가져오기: 설정 · user 안 파일 · AI 모델 · 프로젝트 경로 (폴더를 가짜로 만들어서)."""

import json
from pathlib import Path

import pytest

from ks_studio.app.import_old import OldVersionError, imported_settings, plan_import, run_import
from ks_studio.core.settings import AppSettings, DeviceRef


def write(path: Path, text: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def old_version(root: Path, settings: dict) -> Path:
    """0.3.x 배치: 앱 폴더/user/… · 앱 폴더/models/…"""
    write(root / "user" / "settings.json", json.dumps(settings))
    write(root / "user" / "presets" / "자연스럽게.json", "{}")
    write(root / "user" / "caption_styles" / "노란 자막.json", "{}")
    write(root / "user" / "glossary.json", "{}")
    write(root / "user" / "logs" / "ks_studio.log", "옛 로그")
    write(root / "user" / "workspace" / "project.json", "{}")  # 기본 프로젝트
    write(root / "models" / "buffalo_l" / "det.onnx", "모델" * 100)
    return root


def new_version(root: Path) -> tuple[Path, Path, Path]:
    return root, root / "user", root / "models"


def test_plan_lists_user_files_models_and_projects(tmp_path):
    old = old_version(tmp_path / "old", {"fps": 60, "recent_projects": ["."], "workspace_dir": "."})
    write(old / "project.json", "{}")  # 앱 폴더 자체가 프로젝트였다 (이 PC의 실제 경우)
    app, user, models = new_version(tmp_path / "new")
    write(user / "glossary.json", "지금 것")  # 같은 이름은 지금 것을 둔다
    plan = plan_import(old, app, user, models)
    copied = {dst.relative_to(user).as_posix() for _, dst in plan.copies}
    assert copied == {"presets/자연스럽게.json", "caption_styles/노란 자막.json"}  # 설정·로그·기본 프로젝트는 빼고
    assert [p.relative_to(user).as_posix() for p in plan.kept] == ["glossary.json"]
    assert [dst.relative_to(models).as_posix() for _, dst in plan.models] == ["buffalo_l/det.onnx"]
    assert plan.models_bytes == len(("모델" * 100).encode())
    assert plan.projects == [old.resolve()]


def test_user_folder_itself_can_be_picked(tmp_path):
    old = old_version(tmp_path / "old", {})
    app, user, models = new_version(tmp_path / "new")
    assert plan_import(old / "user", app, user, models).old_app == old.resolve()


def test_oldest_layout_settings_at_app_root(tmp_path):
    old = tmp_path / "old"
    write(old / "settings.json", json.dumps({"fps": 25}))
    write(old / "preset" / "예전.json", "{}")  # user 폴더가 생기기 전: preset/
    app, user, models = new_version(tmp_path / "new")
    plan = plan_import(old, app, user, models)
    assert [dst.relative_to(user).as_posix() for _, dst in plan.copies] == ["presets/예전.json"]
    assert imported_settings(plan, AppSettings(), app).fps == 25


def test_refuses_folder_without_settings_and_same_folder(tmp_path):
    app, user, models = new_version(tmp_path / "new")
    write(user / "settings.json", "{}")
    with pytest.raises(OldVersionError):
        plan_import(tmp_path / "빈 폴더", app, user, models)
    with pytest.raises(OldVersionError):
        plan_import(app, app, user, models)


def test_run_copies_files_and_models_only_when_asked(tmp_path):
    old = old_version(tmp_path / "old", {})
    app, user, models = new_version(tmp_path / "new")
    plan = plan_import(old, app, user, models)
    seen = []
    run_import(plan, models=False, progress=lambda done, total: seen.append((done, total)))
    assert (user / "presets" / "자연스럽게.json").exists() and not (models / "buffalo_l" / "det.onnx").exists()
    assert not list(user.rglob("*.part"))
    assert seen and seen[-1][0] == seen[-1][1]
    run_import(plan_import(old, app, user, models), models=True)
    assert (models / "buffalo_l" / "det.onnx").read_text(encoding="utf-8") == "모델" * 100
    assert (old / "user" / "presets" / "자연스럽게.json").exists()  # 이전 버전은 그대로 (복사)


def test_settings_keep_old_values_and_open_old_projects_where_they_are(tmp_path):
    camera = {"name": "Logi C920", "id": "cam1"}
    old = old_version(tmp_path / "old", {
        "camera": camera, "fps": 60, "shortcuts": {"분할": ["S"]}, "workspace_dir": "projects/여름",
        "recent_projects": ["projects/여름", str(tmp_path / "밖의 프로젝트")], "모르는 칸": 1,
    })
    write(old / "projects" / "여름" / "project.json", "{}")
    write(tmp_path / "밖의 프로젝트" / "project.json", "{}")
    app, user, models = new_version(tmp_path / "new")
    current = AppSettings(theme="light", recent_projects=["user/workspace"])
    plan = plan_import(old, app, user, models)
    settings = imported_settings(plan, current, app)
    assert settings.camera == DeviceRef(**camera) and settings.fps == 60 and settings.shortcuts == {"분할": ["S"]}
    assert settings.theme == "light"  # 0.3.x 설정에는 테마 칸이 없다 → 지금 값
    summer = str((old / "projects" / "여름").resolve())
    assert settings.workspace_dir == summer  # 이전 폴더 안 프로젝트: 그 자리 그대로 (전체 경로로)
    assert settings.recent_projects[:2] == [summer, str((tmp_path / "밖의 프로젝트").resolve())]
    assert "user/workspace" in settings.recent_projects  # 지금 목록도 남긴다


def test_default_workspace_of_old_version_is_opened(tmp_path):
    old = old_version(tmp_path / "old", {})  # workspace_dir 없음 = 이전 버전의 기본 프로젝트 (user/workspace)
    app, user, models = new_version(tmp_path / "new")
    plan = plan_import(old, app, user, models)
    assert plan.projects == [(old / "user" / "workspace").resolve()]
    assert imported_settings(plan, AppSettings(), app).workspace_dir == str((old / "user" / "workspace").resolve())
