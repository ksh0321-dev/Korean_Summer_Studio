"""설정 › 기본값 › 이전 버전에서 가져오기: 확인 글 · 끝까지 한 바퀴(작업자 스레드 복사) · 설정 창이 가져온 설정으로 닫힘."""

import json

from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QMessageBox

from ks_studio.core.settings import AppSettings
from ks_studio.ui.settings import import_dialog
from tests.app.test_import_old import old_version, write


def app():
    return QApplication.instance() or QApplication([])


def _accept_everything(monkeypatch, folder):
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", staticmethod(lambda *a, **k: str(folder)))
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    monkeypatch.setattr(QMessageBox, "clickedButton", lambda self: next(
        b for b in self.buttons() if self.buttonRole(b) == QMessageBox.ButtonRole.AcceptRole))
    monkeypatch.setattr(QMessageBox, "information", staticmethod(lambda *a, **k: None))
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", staticmethod(lambda *a, **k: warnings.append(a[2])))
    return warnings


def test_summary_warns_when_projects_live_inside_old_folder(tmp_path):
    old = old_version(tmp_path / "old", {"workspace_dir": "."})
    write(old / "project.json", "{}")
    plan = import_dialog.plan_import(old, tmp_path / "new", tmp_path / "new" / "user", tmp_path / "new" / "models")
    text = import_dialog.summary(plan)
    assert "파일 3개" in text and "프로젝트 1개" in text and "지우기 전에" in text


def test_whole_import_copies_in_background_and_returns_settings(tmp_path, monkeypatch):
    app()
    old = old_version(tmp_path / "old", {"fps": 60})
    new = tmp_path / "new"
    monkeypatch.setattr(import_dialog, "APP_DIR", new)
    monkeypatch.setattr(import_dialog, "USER_DIR", new / "user")
    monkeypatch.setattr(import_dialog, "MODELS_DIR", new / "models")
    warnings = _accept_everything(monkeypatch, old)
    settings = import_dialog.import_old_version(None, AppSettings(theme="dark"))
    assert warnings == []
    assert settings.fps == 60 and settings.theme == "dark"
    assert (new / "user" / "presets" / "자연스럽게.json").exists()
    assert (new / "models" / "buffalo_l" / "det.onnx").exists()  # 모델 복사 체크는 기본으로 켜져 있다


def test_wrong_folder_says_why(tmp_path, monkeypatch):
    app()
    monkeypatch.setattr(import_dialog, "APP_DIR", tmp_path / "new")
    warnings = _accept_everything(monkeypatch, tmp_path / "아무 폴더")
    assert import_dialog.import_old_version(None, AppSettings()) is None
    assert warnings and "찾지 못했습니다" in warnings[0]


def test_defaults_tab_button_closes_settings_with_imported(monkeypatch, tmp_path):
    app()
    from ks_studio.ui.settings.settings_dialog import SettingsDialog
    from ks_studio.services.devices import DeviceMonitor

    imported = AppSettings(fps=24)
    monkeypatch.setattr(import_dialog, "import_old_version", lambda parent, current: imported)
    dialog = SettingsDialog(AppSettings(), DeviceMonitor(QApplication.instance()))
    assert dialog.defaults_tab.import_button.text() == "이전 버전에서 가져오기…"
    dialog.defaults_tab.import_button.click()
    assert dialog.imported is imported and dialog.result() == QDialog.DialogCode.Accepted
    dialog.done(0)
