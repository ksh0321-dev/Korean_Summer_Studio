"""배포용 exe 만들기: Python·CUDA가 없는 Windows PC에서도 폴더째 복사해서 바로 실행.

    python tools\\build_exe.py                 dist\\KS_Studio-<버전>\\ 를 만든다
    python tools\\build_exe.py --with-models   이 PC의 models\\(얼굴·음성 인식 모델)도 넣는다 — 인터넷 없는 PC용, +3GB

버전은 src/ks_studio/__init__.py의 __version__ 하나 (폴더 이름·창 제목이 따른다).
결과 폴더 구조 (모두 상대 경로라 어디에 두어도 된다):
    KS Studio.exe     실행 파일
    _internal\\        Python·Qt·FFmpeg·CUDA·cuDNN·글꼴
    models\\           AI 모델 (없으면 처음 쓸 때 내려받는다)
    user\\             개인 설정·프리셋·기본 프로젝트·로그 (처음 켤 때 생긴다 — 새 버전에서는 설정 › 기본값 › 이전 버전에서 가져오기)
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from ks_studio import __version__  # noqa: E402

GUIDE = """KS Studio {version}

실행: KS Studio.exe
- Python·CUDA 설치 없이 돈다. NVIDIA 그래픽 카드(드라이버)가 있으면 AI 보정·음성 인식·인코딩이 GPU로, 없으면 CPU로 돈다.
- AI 모델은 AI 보정 탭 위 '모델' 버튼으로 받는다 (models\\ 폴더, 인터넷 필요):
  얼굴 약 300MB · 체형 약 70MB · 배경 메꾸기 MI-GAN 28MB · LaMa 208MB · 자막(음성 인식) 약 3GB.
  자막 모델은 안 받아 두면 자막을 처음 만들 때 받는다.
- 개인 설정·프리셋·기본 프로젝트·로그는 user\\ 폴더에 생긴다.

새 버전으로 바꿀 때: 새 폴더에 풀고 KS Studio.exe를 켠 뒤 ⚙ 설정 › 기본값 › '이전 버전에서 가져오기…'에서
  예전 폴더를 고른다. 설정·프리셋·자막 모양·용어집과 (고르면) AI 모델을 복사하고, 예전 프로젝트는 그 자리에서 이어서 연다.
  예전 폴더 안에 프로젝트가 있으면, 예전 폴더를 지우기 전에 프로젝트 › 프로젝트 복제…로 옮겨 둔다.
문제가 생기면: user\\logs\\ks_studio.log 를 보내 주세요.
라이선스: KS Studio 코드는 MIT (LICENSE). AI 모델·글꼴은 각자의 라이선스 (THIRD_PARTY_NOTICES.md) —
  얼굴 보정·얼굴 흐리기에 쓰는 InsightFace 모델은 비상업 연구 목적으로만 쓸 수 있다.
"""


def folder_size(path: Path) -> float:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / 1e9


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--with-models", action="store_true", help="models\\ 폴더도 함께 넣는다 (+약 3GB)")
    parser.add_argument("--zip", action="store_true", help="dist 폴더에 KS_Studio-<버전>.zip 으로도 묶는다 (전달용)")
    args = parser.parse_args()

    started = time.monotonic()
    out = ROOT / "dist" / f"KS_Studio-{__version__}"
    command = [sys.executable, "-m", "PyInstaller", str(ROOT / "tools" / "ks_studio.spec"), "--noconfirm",
               "--distpath", str(ROOT / "dist"), "--workpath", str(ROOT / "build")]
    # conda 파이썬은 자기 DLL(ffi·lzma·bz2·expat)을 Library/bin에 둔다 — conda activate 없이 돌리면 PATH에 없어
    # PyInstaller가 못 찾고, 그러면 exe가 다른 PC에서 _ctypes를 못 연다 (실측: 첫 빌드 경고) → 직접 넣어 준다
    env = dict(os.environ)
    library_bin = Path(sys.prefix) / "Library" / "bin"
    if library_bin.exists():
        env["PATH"] = os.pathsep.join([str(library_bin), env.get("PATH", "")])
    print("빌드:", " ".join(command), flush=True)
    subprocess.run(command, check=True, cwd=ROOT, env=env)
    (out / "사용법.txt").write_text(GUIDE.format(version=__version__), encoding="utf-8")
    for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):  # 코드 라이선스(MIT) · 모델·글꼴 라이선스 고지
        shutil.copy2(ROOT / name, out / name)
    if args.with_models and (ROOT / "models").exists():
        shutil.copytree(ROOT / "models", out / "models", dirs_exist_ok=True)
    print(f"\n완성: {out}  ({folder_size(out):.1f}GB, {time.monotonic() - started:.0f}초)", flush=True)
    if args.zip:
        archive = shutil.make_archive(str(out), "zip", root_dir=out.parent, base_dir=out.name)
        print(f"묶음: {archive}  ({Path(archive).stat().st_size / 1e9:.1f}GB)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
