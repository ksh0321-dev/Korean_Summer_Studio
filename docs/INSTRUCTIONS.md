# 작업 안내 (새 대화에서 먼저 읽기)

KS Studio를 이어서 작업할 때 알아야 할 것: 지금 상태, 정해 둔 방식, 코드 구조와 고칠 때 주의할 점, 실측으로 알게 된 것.
할 일 목록은 [TODO.md](TODO.md), 버전별 바뀐 점은 [CHANGELOG.md](CHANGELOG.md), 날마다의 기록은 [devlog/](devlog/)에 있다.

마지막 정리: 2026-11-19

---

## 1. 지금 상태

- **프로그램:** KS Studio — Windows용 Python 3.12 + PySide6 녹화·편집 프로그램 (맥은 실험적). 공개 저장소 `ksh0321-dev/Korean_Summer_Studio`.
- **단계(탭):** 녹화 → 컷편집 → 색 보정 → AI 보정 → 내보내기
- **버전:** `__version__ = "0.5.0"` (2026-11-19 판올림). 이 뒤의 변경은 CHANGELOG의 '다음 버전 (작업 중)'에 쌓는다.
- **0.5.0에 들어간 것 (2026-11-19):** 투명 PNG 그림 클립 (5장 '그림 클립') · 색 보정을 줄인 뒤에 (4K 내보내기 333 → 183초) · 콧기둥 좁히기 · 얼굴 없는 영상 AI 보정 오류 고침
- **0.4.0에 들어간 것 (2026-11-09~10):**
  - **맥 스타일 화면** — 다크·라이트·시스템 따라, 강조 파랑, 단계 버튼 가운데 세그먼트, 둥근 메뉴, 글자 회색 AA (5장 '화면 테마 · 글자')
  - **✨ 하이라이트 분할** 1~5단계 (점수 매기기 → 하이라이트 앞뒤에서 V1 자르기 → 맨 아래 점수 줄 · 컷 뱃지 · 초록 띠 → ▾ 메뉴: 하이라이트만 남기기 · 점수 낮은 컷 지우기 · 모두 선택 · 분할 설정)
  - **AI 보정을 내보낼 때 입히기** (보정본 파일을 만들어 다시 자르지 않는다)
  - **팔자주름 지우기** 새 칸 · **콧볼 축소는 콧볼만** (코끝 그대로) · '몸매' → **'체형'**
  - 컷편집 도구모음 두 줄 · `docs/TODO.md` (할 일 목록) · 이 문서
- **테스트:** 427개 (`python -m pytest -q`, 아래 4장). 커밋 전에 늘 전체를 돌린다.

## 2. 사용자와 일하는 방식 (정해 둔 것)

- **말투:** 한국어 반말, **결과 먼저**. 계획을 물으면 계획만(구현하지 않는다). 시작 전에 걸릴 시간을 알린다.
- **커밋·푸시는 요청할 때만.** 커밋과 푸시는 따로 실행한다.
- **CLAUDE.md는 일부러 지운 상태 — 절대 커밋하지 않는다.** 스테이지는 늘 `git add -A -- . ':!CLAUDE.md'`.
- **저장소에 올리지 않는 것:** `models/` · `user/` · 영상 파일 · `backup(s)/` · `dist/` · `build/` · `sample_*` 폴더 · `.claude/`. 올리기 전에 스테이지된 내용에 개인 정보(내 PC 경로 · 메일 · 사람 이름 · 촬영 위치)가 없는지 본다.
- **패키지:** pip만 (conda-forge 섞지 않는다).
- **하지 말 것:** 보안 설정 약하게 하기 · 시스템 설정 바꾸기 · 생성형(무거운) 영상 모델 넣기 (사용자가 "프로그램이 무거워진다"며 거절).
- **라이선스 (2026-12-15 정함):** 코드는 MIT (`LICENSE`, 저작권자 `ksh0321-dev` — 실명은 쓰지 않는다). 모델·글꼴은 `THIRD_PARTY_NOTICES.md`.
  - InsightFace buffalo_l은 원문상 비상업 연구용이다. 상업 라이선스 문의 또는 모델 교체는 TODO에 있다. 이 주제는 꺼내도 된다.
  - 수익에 관한 문구는 "프로그램 자체는 무료 배포, 작성자는 소프트웨어 자체로 수익을 얻지 않는다"만 쓴다. 과거의 쓰임새를 단정하는 문장은 쓰지 않는다.
  - 새 모델·글꼴·데이터를 넣으면 `THIRD_PARTY_NOTICES.md`와 README 모델 표에 라이선스를 더한다.
- **기록:**
  - 기능을 넣은 날은 `docs/devlog/YYYY-MM-DD.md`에 블로그처럼 (무엇을 · 왜 · 실측 · 확인).
  - `docs/CHANGELOG.md`의 '다음 버전 (작업 중)'을 그때그때 고친다.
  - **판올림:** 개발일지와 git을 보고 그 칸에 버전·날짜를 붙인다. `src/ks_studio/__init__.py`의 `__version__`과 README의 버전 줄을 고친다.
  - 미룬 일은 그 자리에서 `docs/TODO.md`에 더한다. "todo 진행해줘"라고 하면 TODO부터 읽는다.
- **목표 PC:** i5-14600K · 64GB · RTX 5060 8GB. 개발 PC(RTX 5080)에서 잰 속도는 낙관적인 값이다.
- 색 보정의 **자동 맞춤은 [Beta]** 표시를 유지한다.

## 3. 코드 구조

```
src/ks_studio/
  core/      순수 계산 — Qt·파일 접근 없이 (테스트하기 쉽게). Project/편집 연산은 새 객체를 돌려준다 (원본 불변)
  services/  영상·소리·모델·캐시를 다루는 일 (일부 QObject 작업자)
  ui/        화면 (PySide6)
  app/       경로·글꼴·시작
tests/       core · services · ui · app (tests 아래에 __init__.py 없음 → 테스트 파일 이름이 겹치면 안 된다)
```

자주 만지는 곳:

| 무엇 | 파일 |
|---|---|
| 프로젝트 · 클립 · 글자 | `core/project.py`, 편집 연산 `core/edits.py` (V1은 자석식, `follow_main` = 연동) |
| 타임라인 그리기(재생·내보내기 공통) | `services/render.py` `TimelineRenderer` |
| 내보내기 | `services/deliver.py` `export_timeline` (임시 내보내기 `services/export.py`도 있다) |
| 색 보정 | `core/grade.py` (보정값 → 33³ LUT), `services/grade.py` (.cube 캐시, FFmpeg lut3d) |
| YUV ↔ RGB | `services/yuv.py` — **모든 변환은 여기 함수로** (아래 5장) |
| AI 보정 | `core/beauty.py` (설정·얼굴 점 계산), `services/beautify.py` (화소), `services/reshape.py`·`body.py` (몸) |
| 내보낼 때 AI 보정 | `services/timeline_beauty.py` |
| 하이라이트 | `core/highlight.py` (점수), `core/highlight_cuts.py` (하이라이트 찾기·자르기·▾ 메뉴 계산), `services/highlight.py` (재료 뽑기·캐시·작업자) |
| 컷편집 화면 | `ui/editor/editor_page.py`, `ui/editor/timeline.py` |
| 화면 테마 (맥 스타일 다크·라이트) | `ui/theme/__init__.py` (색 `TOKENS` · `ThemeManager` · `color()`), `ui/theme/style.qss` (`@토큰` 틀), `ui/theme/icons/` |
| 글자 렌더링 | `app/fonts.py` (`smooth_text` · `ui_font`) |
| 그림 클립 (사진·PNG 그대로, 투명도) | `core/stills.py` (판별·기본 길이), `services/still.py` (`read_image_rgba`), `services/render.py` (`_still` · `_prepare_still` · `resize_rgba` · `_paste`의 RGBA) |
| 이전 버전에서 가져오기 (설정 › 기본값) | `app/import_old.py` (목록·복사·설정 합치기), `ui/settings/import_dialog.py` (화면) |
| 프로젝트 정리(캐시 지우기) | `services/cleanup.py` |

## 4. 개발 환경 · 테스트

- 프로젝트 conda 환경(`KS_Recoder`)의 python으로 실행한다. 경로는 PC마다 다르다.
- `PYTHONPATH=src`
- 전체 테스트: `python -m pytest -q`
- 화면이 있는 테스트·확인 스크립트: `QT_QPA_PLATFORM=offscreen`
- **오프스크린은 한글 글꼴이 네모로 나온다.** 배치·색은 확인되지만 글자 모양은 실제 창에서 봐야 한다.
- **소스 파일 대부분이 CRLF다.** 큰 수정은 Write 도구로 만든 파이썬 패치 스크립트로 한다: 바이트로 읽기 → `\r\n`을 `\n`으로 → 바꾸기 → 원래 줄바꿈으로 되돌리기.
  - Bash 히어독 안의 `\\n`은 진짜 줄바꿈으로 바뀌어 문자열이 깨진다. 히어독으로 파이썬 코드를 넣을 때 `\n`이 든 문자열은 피한다.
  - Git Bash의 `sed`로 `\r$`를 다루는 것은 믿을 수 없다.
- 실측·디버그 스크립트는 세션 scratchpad 폴더에 둔다 (저장소에 넣지 않는다).

## 5. 고칠 때(리팩토링) 주의할 점

### 영상·색
- **YUV ↔ RGB는 `services/yuv`의 `convert` / `to_rgb` / `from_rgb`만 쓴다.**
  - PyAV 기본 `reformat`·`to_ndarray(format="rgb24")`는 버림 반올림이라 화면이 1단계 어두워진다.
  - 색 규격 태그도 어긋난다 (+1.4 / −1.1).
  - 규칙: 프레임 태그를 따른다 (1 → bt709, 5/6 → bt601, 9/10 → bt2020). 태그가 없으면 높이 720 이상은 bt709, 미만은 bt601. yuv → yuv는 행렬을 바꾸지 않는다 (`KEEP_MATRIX`).
- **화질을 잴 때는 원시 Y 판으로.** `to_ndarray(format="gray")`는 태그에 따라 달라져서 틀린 숫자가 나온다.
- **색 보정**
  - 보정값을 33³ LUT로 굽고, 영상에는 FFmpeg lut3d로, 미리보기에는 numpy로 입힌다.
  - 노출·화이트밸런스는 선형광(감마 2.2)에서 계산한다.
  - 설정은 `color/settings.json`에 따로 둔다 (컷편집이 project.json을 메모리에 들고 있다가 덮어쓰기 때문).
  - AI 보정본(`ai/<이름>_보정.mp4`)은 원본의 색 보정을 따른다 (`ColorState.grade_for`).
- **`TimelineRenderer._prepare`의 순서:** (내보낼 때) AI 보정 → 원본 색 보정 LUT → 클립 LUT → 자르기·회전·뒤집기 → 클립 색 → 화면 합치기 → (내보내기에서) 글자·자막을 맨 마지막에 굽기 (`OverlayBurner`).
  - 글자를 보정보다 먼저 구우면 체형 보정이 글자를 휘게 한다.
  - 보정을 합친 화면에 입히면 위 줄 클립·디졸브의 얼굴까지 바뀐다.
- **먼저 줄이기:** `_prepare`는 무엇이든 하기 전에 출력을 채울 만큼(`timeline_beauty.work_size` — 클립 확대·자르기·90°/270° 회전까지 따진다)만 줄인다. 그 뒤 순서는 위와 같다. 4K 원본에 색 보정을 4K 그대로 입혔을 때 54.8초 쇼츠 내보내기 333초 → 줄인 뒤 183초 (2026-11-19).

### 내보낼 때 AI 보정 (`services/timeline_beauty.py`)
- 입히는 조건: AI 보정 탭에서 샘플 컷을 보고 **OK한(`approved`)** 설정 + 효과가 있거나 다른 얼굴 흐리기. 원본(`Clip.source`)마다 하나다 — **클립마다 다른 보정은 TODO**.
- 원본 프레임 번호 = `round(decoded.time * clip.fps)`. 얼굴 점은 원본 좌표라 줄인 크기 비율로 곱한다. 보정 크기는 `work_size` (출력을 채울 만큼, 원본보다 크게는 안 함).
- 얼굴 분석은 타임라인이 쓰는 구간 ± 3프레임만 한다. `cache/<키>.faces_<사람>.spans.npz`에 쌓는다. AI 탭에서 영상 전체를 분석해 둔 `.faces_<사람>.npy`가 있으면 그것을 쓴다.
- `BodyFrames`(몸 분리, 앞 프레임 배경 기억)는 **클립마다** 따로 둔다.
- 컷편집 미리보기(재생)에는 입히지 않는다 (사용자 결정 — 보정한 모습은 AI 보정 탭에서 본다).

### 캐시 · 정리
- 캐시 이름은 `services/sources.cache_name(path)` (원본 이름 + 경로·크기·시각 해시).
- **새 캐시 파일을 만들면 `services/cleanup.py`에 등록한다.** `cache/` 바로 아래 파일은 `CURRENT_SUFFIXES`, 얼굴 분석류(`.faces_` 포함)는 `project_files`의 keep 목록. 등록하지 않으면 프로젝트를 열 때 sweep이 지운다.
- 쓰는 중인 파일은 `.part` 이름으로 쓰고 `os.replace`로 바꾼다.

### 설정 · 저장 파일
- `AppSettings.load`는 모르는 칸을 버린다 (새 칸은 기본값과 함께 더하면 된다).
- `BeautySettings.from_dict`·`CaptionStyle.from_dict`는 없는 칸을 기본값으로 둔다. 옛 파일과 호환되므로 칸을 지우거나 이름을 바꾸지 말 것.
- 컷편집이 설정을 바꾸면 `settings_edited` 신호 → `main_window._apply_settings`가 저장한다.
- AI 보정 효과를 하나 더할 때 고칠 곳:
  - `core/beauty.py`: `BeautySettings` 칸과 `EFFECTS`
  - `services/beautify.py`: `_apply_face` (색 → 변형 순서), `REGION_COLORS`와 `_areas` (적용 범위 보기)
  - `ui/beautify/beautify_page.py`: `EFFECT_TABS`, 필요하면 `EFFECT_TIPS`
  - 테스트

### 컷편집 화면
- 도구모음 버튼은 `_action(text, tip, slot, keys)` 하나로 버튼과 단축키를 같이 만든다. **단축키 이름(버튼 글자에서 기호를 뺀 것)은 겹치면 안 된다.** 긴 도움말은 `_long_tips`에 넣는다 (`_set_keys`가 툴팁을 다시 쓰기 때문).
- 타임라인 맨 아래 점수 줄(`SCORE_H`)은 줄 영역 밖에 고정이다. 줄 영역의 아래 끝은 `_tracks_bottom()` — 높이 계산에 `self.height()`를 바로 쓰지 말 것.

### 화면 테마 · 글자
- **색은 `ui/theme`의 `TOKENS` 한 곳에 있다** (다크·라이트 같은 이름 — 테스트가 확인). `style.qss`는 `@이름` 자리에 값을 채우는 틀이다.
- **코드에서 직접 칠하는 색은 `theme.color("이름")`을 그릴 때마다 부른다.** 모듈 상수로 `QColor`를 만들어 두면 테마를 바꿔도 안 바뀐다.
  - 의미가 있는 색은 고정이다: 재생 헤드 빨강 · 파형 초록 · 클립·자막·글자·소리 블록 · 노란 선택 · 영상 화면 검정.
- 아이콘은 `url(theme:icons/…)` (QDir 검색 경로 "theme"). 선 색이 다른 `*-dark.svg` / `*-light.svg` 두 벌이고, 틀에서는 `@icons`로 고른다.
- **메뉴 둥근 모서리:** `_RoundPopups`가 `QMenu`에 틀 없음 + 투명 바탕을 준다 (창을 만들기 전, Polish 때). 그래서 메뉴 그림자는 없다.
- **단계 세그먼트 가운데:** 오른쪽 묶음(장치 상태·설정)이 더 넓다. 그래서 `MainWindow._center_stages`가 좁은 쪽에 `Maximum` 여백을 둬 창 가운데에 맞춘다. 창이 좁으면 그 여백이 먼저 줄어든다.
- 설정 '기본값' 탭의 **화면 테마**(시스템 설정 따라 · 다크 · 라이트) → `theme.set_mode`. '시스템 설정 따라'면 Windows 설정이 바뀔 때 같이 바뀐다.
- **글자:** Windows에서는 `smooth_text()`가 QApplication 전에 `QT_QPA_PLATFORM=windows:fontengine=freetype`을 정한다 (이미 정해 뒀으면 그대로).
  - DirectWrite + ClearType은 글자 가장자리에 빨강·파랑 번짐이 있다.
  - 화면 글꼴은 `ui_font` (힌팅 없음 = 맥 방식). 크기만 다른 글꼴은 `QFont(widget.font())`에서 크기를 바꿔 만든다 (`QFont(family, 크기)`로 새로 만들면 힌팅 설정이 빠진다).
  - 자막(`services/captions._font`)도 힌팅 없음 → 글꼴 엔진과 상관없이 같은 자막이 구워진다.
- **캡처·확인 스크립트:** `AppSettings`에 `theme`을 넣지 않으면, 시작할 때 설정이 저장되면서 '시스템 따라'로 돌아간다.

### 그림 클립
- 사진·PNG는 영상으로 바꾸지 않는다. 원본 = 그림 파일 (`core.stills.is_still`, 확장자로).
- `probe`는 그림을 **30fps · 1시간짜리 · 소리 없음**(`MediaInfo.still`)으로 준다 → 타임라인 늘이기 한계가 1시간. 놓을 때 길이는 `still_frames` (5초).
- **`Clip.covers`는 그림이면 False.** 투명한 곳 아래가 보여야 하므로 바탕이 되지 않고 늘 위에 겹쳐 그린다 (V1이면 검은 바탕 위).
- 렌더러: 그림은 RGBA로 한 번 읽어(`_stills`) 클립마다 한 번 준비해 모든 프레임에 쓴다. 크기 바꾸기는 `resize_rgba`(알파를 곱한 채 줄였다 되돌림 — 그냥 줄이면 투명한 곳 색이 가장자리로 번진다). 색 보정·클립 색은 RGB에만, 자르기·회전은 알파도.
- 영상 전용 기능에서 뺀 곳: 편집용 사본(`_optimize_state`) · 하이라이트 작업 목록 · `Workspace.videos()`(AI·색·내보내기 탭) · 소리(`SourceCache.audio`는 빈 배열).

### 이전 버전에서 가져오기
- user 안에 새 파일 종류를 더해도 따로 할 일이 없다 (로그·기본 프로젝트·settings.json 빼고 모두 가져온다). user 밖에 개인 파일을 두면 `import_old.py`에 더해야 한다.
- 설정 칸을 더할 때는 기본값을 꼭 둔다: 이전 설정에 없는 칸은 지금 값을 쓰고, `AppSettings.from_dict`가 없는 칸을 기본값으로 채운다.
- 프로젝트는 복사하지 않고 그 자리에서 연다 (설정에 전체 경로).

### 상태 표시줄
- 화면이 `indicator.emit("이름", …)`으로 보내는 오른쪽 표시는 `ui/widgets/status_bar.INDICATORS`에 이름이 있어야 한다 (없으면 KeyError — 테스트가 소스를 훑어 확인한다).

### 하이라이트
- 점수는 **원본 시각**에 붙는다 (`HighlightBook`, 열쇠는 `Clip.source`). 컷을 옮기거나 다듬어도 그 장면을 따라간다.
- 표시 점수는 영상마다 상대값이다 (평소 20백분위 = 0, 99백분위 = 100. 폭이 좁은 영상은 덜 키움).
- 분할 기준은 그 영상 전체 점수에서 정한다. 같은 영상의 조용한 클립에서 하이라이트를 지어내지 않게 하려는 것이다.
- 분석은 영상 디코딩이 대부분이다 (20분 4K30 ≈ 6.5분, 개발 PC). GPU 디코딩(NVDEC)은 오히려 느렸다.

## 6. 실측으로 알게 된 것 (다시 재지 않아도 되는 것)

| 항목 | 값 |
|---|---|
| 내보낼 때 AI 보정 vs 보정본 파일 (4K60 81초 → 54.8초 쇼츠) | 약 14분 30초 vs 약 41분 40초. 결과 PSNR 41.9dB (거의 같음) |
| AI 보정 1080p 프레임당 | 몸 변형·배경 메꾸기 161ms + 몸 분리 57ms + 얼굴 14ms → **체형 보정이 88%** (TODO 3) |
| 콧볼 축소 100% (`NOSE_SQUEEZE_MAX` 0.3, 코끝 40% 그대로) | 다시 찾은 얼굴 점으로 콧볼 폭 약 −5% (얼굴 크기로 나눠 −5.2%, 안 나눠 −5.4%). 옛 방식(둥글게 당기기) −10.6%는 코끝·콧구멍까지 줄인 값이었다 (코 가운데 −11.4%). 얼굴 점 숫자는 검출기가 코 전체 모양에 맞춰 찍어서, 콧볼만 줄였는지 코끝까지 줄였는지 가르지 못한다 (목표 쇼츠도 콧볼 −11.0% · 가운데 −11.5%) → 코 모양은 확대 그림으로 판단 |
| 글자 (Windows 150%) | DirectWrite+ClearType: 글자 화소 거의 전부 색 번짐 → FreeType 힌팅 없음: 0%. 다시 그리기 0.17~0.18ms → 0.15~0.16ms (두 번 잼) |
| 자막 굽기 (글꼴 엔진별) | 힌팅 없음이면 DirectWrite는 전과 화소까지 같고, FreeType은 크기·위치 같고 PSNR 59~62dB |
| 팔자주름 슬라이더 25/50/75/100% | 그늘 21/46/68/93% 지움 (가짜 주름) |
| CapCut 값 → KS 값 | 그대로 옮기면 안 맞는다. 예: 작은 얼굴 0.13 → 목표는 얼굴 크기 그대로, 색온도 −0.154 → KS −0.3, 베이비 핑크 메이크업 ≈ 블러셔 0.6~0.8 |
| 영상 편집 화질 (기본 / 최고) | PSNR 46.3~46.6 / 48.7~49.6 dB, 밝기 차 ±0.1 이내 |
| 색 보정을 줄인 뒤에 (4K60 세로 → 54.8초 1080×1920, AI 보정 끔) | 내보내기 333 → 183초 (색 보정 없이 124초) · 재생 미리보기 초당 7 → 48~53프레임 (1080, 두 번 잼) · 전후 PSNR 44.2dB, 밝기 차 0.02 |

## 7. 샘플 쇼츠 테스트 (저장소 밖 `sample_editing_example/`)

CapCut으로 만든 54.8초 세로 쇼츠(`target_video.mp4`)를 원본(`original_video.MOV`, 4K60)에서 KS Studio 기능만으로 다시 만드는 테스트다. **개인 자료라 저장소에 없다** (.gitignore). 이 폴더가 있는 PC에서만 돌릴 수 있다.

- `ks_edit_steps.py`: 앱이 쓰는 함수를 단계별로 부르는 재현 스크립트. 단계마다 "앱에서는:"에 화면에서 하는 법이 적혀 있다.
  - 실행: `python sample_editing_example/ks_edit_steps.py all`
  - 일부만: `texts preview` (글자만 고치고 목표와 나란히) · `beauty export compare` · `face_compare` · 예전 방식 `beauty_file old beauty_compare`
- `편집_단계_스크립트.md`: 단계별 설명서 (목표 / 앱에서는 / 결과 / ❗수정점), 실행 기록, 수정점 우선순위.
- `calibrate_beauty.py` · `calibrate_grade.py`: 목표 영상과 같은 장면 5곳에서 얼굴 점·피부색·벽색·팔자 그늘·허리를 재서 보정값을 맞추는 도구.
  - `base`: 목표 vs 보정 없음
  - `sweep <칸…>`: 칸마다 값을 바꿔 보기
  - `check`: 지금 값으로 목표와 견주기
- `nose_experiment.py` · `fold_experiment.py`: 콧볼·팔자 방식 비교 그림.
- **지금 맞춘 값** (`ks_edit_steps.py`의 `BEAUTY` · `GRADE`):
  - 얼굴: 콧볼 1.0 · 팔자 1.0 · 갸름 0.65 · 턱 −0.7 · 눈 0.5 · 블러셔 0.8 (조금 진함 — 0.6~0.7 검토) · 매끈 0.5 · 눈 또렷 0.25 · 허리 0.2
  - 색: 하이라이트 +0.11 · 색온도 −0.3 · 노출 +0.02
- **남은 차이:** 피부 노란 기 (KS에 칸이 없음 — TODO 10-1) · 엔딩 그림(투명 PNG를 못 얹음 — TODO 7) · 글자 모양(상자 크기·줄 간격·글꼴 굵기 — TODO 5·8·9).

## 8. 정해 둔 결정 (다시 묻지 않을 것)

- 생성형 배경·날씨 바꾸기는 하지 않는다 (무겁다). 합성 정도만, 요청이 있으면.
- AI 보정은 **내보낼 때** 입힌다. 컷편집 미리보기에는 보이지 않아도 된다.
- 코 가운데(코끝·콧기둥) 폭은 따로 '콧기둥 좁히기'(`nose_tip`, 2026-11-19)로 줄인다. 100% = 코끝 폭 약 −23% (`NOSE_TIP_MAX` 0.3 — 0.2는 약하고 0.4는 콧구멍이 붙어 보였다).
- 콧볼 축소는 **콧볼만** 좁힌다. 코끝·콧기둥(가운데 폭)이 같이 작아지면 이상하다 (사용자 지적, 2026-11-10). 100% 세기는 샘플 장면 확대 그림으로 정했다 (0.4는 볼 쪽에 휜 자국).
- 팔자주름 100% = 거의 다 지움. 자연스러운 정도는 슬라이더로 (툴팁에 60~80% 안내).
- 하이라이트 분할: V1만 대상, 점수 줄은 맨 아래, 민감도는 사용자가 조절. 기준(가중치) 맞추기는 사용자가 실제 촬영본을 보고 판단한다.
- 클립마다 다른 AI 보정은 나중에.
- 화면은 맥 스타일: 다크·라이트를 고를 수 있고 기본은 '시스템 설정 따라'. 강조색은 맥 시스템 파랑, 단계 버튼은 상단 가운데 세그먼트.
- 창 제목줄에 맥 단추(빨강·노랑·초록)는 넣지 않는다 (Windows에서 창 끌기·스냅이 어색해진다). Windows 창 틀을 그대로 쓴다.
- 글자는 맥처럼 회색 안티에일리어싱 (FreeType, 힌팅 없음).

## 9. `.claude/` (저장소 밖, 이 PC)

- `.claude/CLAUDE.md`: 작업 규칙 — 큰 일 쪼개기 · 버그는 재현 테스트부터 · 요청 안 한 변경 금지 · 확인한 것/못 한 것 나눠 보고 · 오래 걸리는 일은 백그라운드로 · 커밋과 푸시 따로 · 맥락 관리
- 스킬: `/handoff` (`.claude/HANDOFF.md`에 인수인계) · `/verify` (결과를 다시 확인해서 표로) · `/review-instructions` (지시 파일 점검 제안)
- `.claude/output-styles/`: 사용자가 둔 출력 스타일 (건드리지 않는다)
