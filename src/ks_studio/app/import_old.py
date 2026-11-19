"""이전 버전에서 가져오기: 새 버전(exe 폴더)을 따로 받았을 때, 이전 버전 폴더의 개인 설정·프리셋·AI 모델을 가져온다.

- 설정(settings.json): 이전 값을 쓰고, 이전 설정에 없던 칸(새 버전에서 생긴 칸)은 지금 값을 둔다.
- user/ 안의 다른 파일(AI 보정·자막 모양·색 보정 프리셋, 용어집, 등록한 사람 …): 같은 이름이 이미 있으면 지금 것을 둔다.
  로그와 기본 프로젝트(user/workspace)는 복사하지 않는다.
- AI 모델(models/): 고르면 없는 파일만 복사한다 (몇 GB라 오래 걸릴 수 있다).
- 프로젝트: 복사하지 않고 이전 폴더에 있는 그대로 이어서 연다 (영상이 크다). 설정에는 전체 경로로 적는다.

이전 버전 폴더는 건드리지 않는다 (복사만). 쓰는 중인 파일은 .part로 쓰고 다 쓰면 이름을 바꾼다.
"""

import json
import os
import shutil
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ks_studio.core.settings import RECENT_LIMIT, AppSettings

SKIP_IN_USER = ("settings.json", "logs", "workspace")  # user/ 아래에서 파일로 복사하지 않는 것
OLD_RENAMES = {"preset": "presets"}  # user 폴더가 생기기 전 배치: 앱 폴더 바로 아래 preset/ → user/presets/


class OldVersionError(ValueError):
    """가져올 수 없는 폴더 (화면에 그대로 보여 줄 문장)."""


@dataclass
class ImportPlan:
    old_app: Path
    old_settings: Path
    copies: list[tuple[Path, Path]] = field(default_factory=list)  # (이전 파일, 새 자리) — user 안 파일
    kept: list[Path] = field(default_factory=list)  # 같은 이름이 이미 있어 지금 것을 둔 파일 (새 자리)
    models: list[tuple[Path, Path]] = field(default_factory=list)  # 새 버전에 없는 모델 파일
    projects: list[Path] = field(default_factory=list)  # 이어서 열 프로젝트 (이전 폴더 안 · 밖, 그 자리 그대로)

    @property
    def models_bytes(self) -> int:
        return sum(src.stat().st_size for src, _ in self.models)


def _from_base(text: str, base: Path) -> Path:
    path = Path(text)
    return (path if path.is_absolute() else base / path).resolve()


def _to_base(path: Path, base: Path) -> str:
    """새 앱 폴더 안이면 상대 경로(폴더째 옮겨도 맞게), 밖이면 전체 경로."""
    try:
        return path.relative_to(base.resolve()).as_posix() or "."
    except ValueError:
        return str(path)


def _locate(folder: Path) -> tuple[Path, Path, Path | None]:
    """고른 폴더 → (이전 앱 폴더, settings.json, 이전 user 폴더 또는 None). 앱 폴더나 그 안의 user 폴더를 골라도 된다."""
    folder = folder.resolve()
    for app in (folder, folder.parent):
        if (app / "user" / "settings.json").is_file():
            return app, app / "user" / "settings.json", app / "user"
    if (folder / "settings.json").is_file():  # user 폴더가 생기기 전: 앱 폴더 바로 아래
        return folder, folder / "settings.json", None
    raise OldVersionError(f"이 폴더에서 KS Studio 설정(user\\settings.json)을 찾지 못했습니다:\n{folder}")


def plan_import(folder: Path, new_app: Path, new_user: Path, new_models: Path) -> ImportPlan:
    """무엇을 가져올지 정한다 (아직 아무것도 복사하지 않는다)."""
    old_app, old_settings, old_user = _locate(Path(folder))
    if old_app == new_app.resolve():
        raise OldVersionError("지금 쓰고 있는 KS Studio 폴더입니다. 이전 버전의 폴더를 골라 주세요.")
    plan = ImportPlan(old_app, old_settings)
    sources: list[tuple[Path, Path]] = []  # (이전 파일, user 기준 상대 위치)
    if old_user is not None:
        for path in sorted(old_user.rglob("*")):
            relative = path.relative_to(old_user)
            if path.is_file() and relative.parts[0] not in SKIP_IN_USER and path.suffix != ".part":
                sources.append((path, relative))
    for old_name, new_name in OLD_RENAMES.items():
        old_dir = old_app / old_name
        if old_dir.is_dir():
            sources += [(p, Path(new_name) / p.relative_to(old_dir)) for p in sorted(old_dir.rglob("*")) if p.is_file()]
    for src, relative in sources:
        dst = new_user / relative
        if dst.exists():
            plan.kept.append(dst)
        else:
            plan.copies.append((src, dst))
    old_models = old_app / "models"
    if old_models.is_dir():
        for src in sorted(old_models.rglob("*")):
            dst = new_models / src.relative_to(old_models)
            if src.is_file() and src.suffix != ".part" and not dst.exists():
                plan.models.append((src, dst))
    plan.projects = _old_projects(old_app, old_settings)
    return plan


def _old_projects(old_app: Path, old_settings: Path) -> list[Path]:
    """이전 설정의 지금 프로젝트(없으면 이전 기본 프로젝트) + 최근 프로젝트 — project.json이 있는 것만, 순서대로."""
    data = json.loads(old_settings.read_text(encoding="utf-8"))
    workspace = data.get("workspace_dir")
    folders = [_from_base(workspace, old_app) if workspace else (old_app / "user" / "workspace").resolve()]
    folders += [_from_base(p, old_app) for p in data.get("recent_projects", [])]
    return [f for f in dict.fromkeys(folders) if (f / "project.json").is_file()]


def run_import(plan: ImportPlan, models: bool, progress: Callable[[int, int], None] | None = None) -> None:
    """파일을 복사한다 (이전 폴더는 그대로). progress(복사한 바이트, 전체 바이트)."""
    jobs = plan.copies + (plan.models if models else [])
    total = sum(src.stat().st_size for src, _ in jobs)
    done = 0
    for src, dst in jobs:
        dst.parent.mkdir(parents=True, exist_ok=True)
        part = dst.with_name(dst.name + ".part")
        shutil.copy2(src, part)
        os.replace(part, dst)
        done += src.stat().st_size
        if progress is not None:
            progress(done, total)
    if progress is not None and not jobs:
        progress(0, 0)


def imported_settings(plan: ImportPlan, current: AppSettings, new_app: Path) -> AppSettings:
    """이전 설정 + (이전 설정에 없는 칸은) 지금 설정. 프로젝트는 이전 자리 그대로 연다."""
    old = json.loads(plan.old_settings.read_text(encoding="utf-8"))
    merged = AppSettings.from_dict({**asdict(current), **old})
    projects = [_to_base(p, new_app) for p in plan.projects]
    recent = list(dict.fromkeys(projects + list(current.recent_projects)))[:RECENT_LIMIT]
    return AppSettings.from_dict({
        **asdict(merged),
        "workspace_dir": projects[0] if projects else current.workspace_dir,
        "recent_projects": recent,
    })
