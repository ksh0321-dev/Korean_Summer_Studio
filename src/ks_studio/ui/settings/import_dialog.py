"""설정 › 기본값 › '이전 버전에서 가져오기…': 폴더 고르기 → 무엇을 가져올지 확인 → 복사(진행 막대) → 가져온 설정.

계산·복사는 app/import_old.py. 여기는 화면만.
"""

from pathlib import Path

from PySide6.QtCore import QEventLoop, Qt, QThread, Signal
from PySide6.QtWidgets import QCheckBox, QFileDialog, QMessageBox, QProgressDialog, QWidget

from ks_studio.app.import_old import ImportPlan, OldVersionError, imported_settings, plan_import, run_import
from ks_studio.app.paths import APP_DIR, MODELS_DIR, USER_DIR
from ks_studio.core.settings import AppSettings

TITLE = "이전 버전에서 가져오기"


class _CopyWorker(QThread):
    progress = Signal(object, object)  # 복사한 바이트, 전체 바이트 (몇 GB라 int 대신 object)
    failed = Signal(str)

    def __init__(self, plan: ImportPlan, models: bool) -> None:
        super().__init__()
        self._plan, self._models = plan, models

    def run(self) -> None:
        try:
            run_import(self._plan, self._models, lambda done, total: self.progress.emit(done, total))
        except OSError as error:
            self.failed.emit(str(error))


def summary(plan: ImportPlan) -> str:
    """확인 창에 보일 글."""
    lines = [f"이전 버전 폴더: {plan.old_app}", "", "• 설정 (장치 · 싱크 보정 · 단축키 · 성능 · 기본값)"]
    if plan.copies or plan.kept:
        line = f"• 프리셋 · 자막 모양 · 용어집 등 파일 {len(plan.copies)}개"
        if plan.kept:
            line += f" (같은 이름 {len(plan.kept)}개는 지금 것을 둡니다)"
        lines.append(line)
    if plan.projects:
        lines.append(f"• 프로젝트 {len(plan.projects)}개는 복사하지 않고, 지금 있는 자리에서 그대로 이어서 엽니다")
        inside = [p for p in plan.projects if p == plan.old_app or plan.old_app in p.parents]
        if inside:
            lines += ["", f"⚠ 프로젝트 {len(inside)}개가 이전 버전 폴더 안에 있습니다. 이전 버전 폴더를 지우기 전에",
                      "   프로젝트 › 프로젝트 복제…로 다른 곳에 옮겨 두세요."]
    return "\n".join(lines)


def import_old_version(parent: QWidget, current: AppSettings) -> AppSettings | None:
    """끝까지 가져오면 새 설정, 취소·실패면 None."""
    folder = QFileDialog.getExistingDirectory(parent, "이전 버전 KS Studio 폴더 고르기 (KS Studio.exe가 있는 폴더)", str(APP_DIR.parent))
    if not folder:
        return None
    try:
        plan = plan_import(Path(folder), APP_DIR, USER_DIR, MODELS_DIR)
    except (OldVersionError, OSError, ValueError) as error:
        QMessageBox.warning(parent, TITLE, str(error))
        return None
    box = QMessageBox(QMessageBox.Icon.Question, TITLE, "이렇게 가져옵니다. 이전 버전 폴더는 그대로 둡니다 (복사).", parent=parent)
    box.setInformativeText(summary(plan))
    models = None
    if plan.models:
        models = QCheckBox(f"AI 모델도 복사 ({plan.models_bytes / 1e9:.1f}GB · 몇 분 걸릴 수 있음 — 안 하면 쓸 때 다시 받습니다)")
        models.setChecked(True)
        box.setCheckBox(models)
    start = box.addButton("가져오기", QMessageBox.ButtonRole.AcceptRole)
    box.addButton("취소", QMessageBox.ButtonRole.RejectRole)
    box.exec()
    if box.clickedButton() is not start:
        return None

    dialog = QProgressDialog("복사하는 중…", None, 0, 1000, parent)
    dialog.setWindowTitle(TITLE)
    dialog.setWindowModality(Qt.WindowModality.WindowModal)
    dialog.setMinimumDuration(300)
    worker = _CopyWorker(plan, bool(models and models.isChecked()))
    errors: list[str] = []
    worker.progress.connect(lambda done, total: dialog.setValue(round(1000 * done / total) if total else 1000))
    worker.failed.connect(errors.append)
    loop = QEventLoop()
    worker.finished.connect(loop.quit)
    worker.start()
    loop.exec()
    dialog.close()
    if errors:
        QMessageBox.warning(parent, TITLE, f"복사하다 멈췄습니다 (이미 복사한 파일은 남습니다):\n{errors[0]}")
        return None
    settings = imported_settings(plan, current, APP_DIR)
    QMessageBox.information(parent, TITLE, "가져왔습니다." + ("\n이전 프로젝트를 엽니다." if plan.projects else ""))
    return settings
