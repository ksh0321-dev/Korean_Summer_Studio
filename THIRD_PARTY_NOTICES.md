# 제3자 라이선스 고지 (Third-Party Notices)

KS Studio의 코드는 [MIT License](LICENSE)를 따릅니다 (Copyright (c) 2026 ksh0321-dev).
MIT License는 **KS Studio 저장소의 코드에만** 적용됩니다. 아래의 AI 모델·글꼴·라이브러리는 각자의 라이선스를 따르며, KS Studio의 MIT License가 그 조건을 바꾸지 않습니다.

## 배포와 수익

KS Studio는 무료로 배포합니다. 작성자는 이 프로그램(소프트웨어) 자체를 팔거나 사용료를 받는 방식으로 수익을 얻지 않습니다.

이 문장은 프로그램 자체에 관한 것입니다. KS Studio로 만든 영상을 어떤 목적에 쓸 수 있는지는 아래 모델·글꼴의 라이선스가 정합니다. 특히 얼굴 보정·얼굴 흐리기에 쓰는 InsightFace 모델은 비상업 연구용으로만 허용됩니다 (아래 참고).

## AI 모델

모델은 저장소와 배포판(exe)에 들어 있지 않습니다. 사용자가 앱에서 처음 쓸 때 내려받아 `models\` 폴더에 저장합니다 (배포판을 `--with-models`로 만든 경우는 예외).

- 내려받는 곳: InsightFace는 InsightFace GitHub 릴리스, RTMPose는 OpenMMLab 배포 서버, faster-whisper는 Hugging Face의 Systran 저장소입니다. MediaPipe selfie multiclass · MI-GAN · LaMa는 Hugging Face에 공개된 **ONNX 변환본**을 받습니다.
- 아래 표의 라이선스는 **원 모델**의 라이선스입니다. ONNX 변환본 저장소에 별도 조건이 있으면 그것도 함께 따릅니다.

| 모델 | KS Studio에서 쓰는 곳 | 라이선스 |
|---|---|---|
| [InsightFace](https://github.com/deepinsight/insightface) buffalo_l (얼굴 찾기 · 106점 · 인식) | AI 보정 전체 · 다른 사람 얼굴 흐리기 · 하이라이트 분할의 표정 점수 | 코드 MIT, **사전학습 모델은 비상업 연구용** (아래 원문) |
| [RTMPose](https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose) (rtmlib) | 체형 보정 · 얼굴 작게 | Apache-2.0 |
| [MediaPipe selfie multiclass](https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter) | 사람 분리 (체형 · 얼굴 작게 · 배경 흐림) | Apache-2.0 |
| [MI-GAN](https://github.com/Picsart-AI-Research/MI-GAN) | 드러난 배경 메꾸기 | MIT |
| [LaMa](https://github.com/advimman/lama) | 드러난 배경 메꾸기 (무늬까지) | Apache-2.0 |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) large-v3 | 음성으로 자막 만들기 | MIT |

### InsightFace 라이선스 원문

[InsightFace 저장소 README의 License 절](https://github.com/deepinsight/insightface)에서 인용합니다 (2026-12-15 확인). "…"은 인용 사이를 줄인 곳입니다.

> The code of InsightFace is released under the MIT License. There is no limitation for both academic and commercial usage.

> The training data containing the annotation (and the models trained with these data) … are available for non-commercial research purposes only.

> Both manual-downloading models from our github repo and auto-downloading models with our python-library … follow the above license policy(which is for non-commercial research purposes only).

같은 절의 2025-11-24 업데이트:

> For open-sourced face recognition models (e.g., buffalo_l package) … please contact recognition-oss-pack@insightface.ai for licensing.

[InsightFace Python 패키지 README](https://github.com/deepinsight/insightface/tree/master/python-package)의 License 절:

> The pretrained models provided with this library are for non-commercial research only … , whether downloaded automatically or manually.

즉 KS Studio의 얼굴 보정·얼굴 흐리기·하이라이트 분할의 표정 점수(모델을 받아 둔 경우)를 상업 목적으로 쓰려면, InsightFace에서 상업 라이선스를 따로 받거나 상업 이용이 허용된 얼굴 모델로 바꿔야 합니다.

## 글꼴

| 글꼴 | 쓰는 곳 | 라이선스 |
|---|---|---|
| [Pretendard](https://github.com/orioncactus/pretendard) | 화면 글꼴 · 자막·글자 기본 글꼴 (`src/ks_studio/assets/fonts/`) | SIL Open Font License 1.1 — 원문 `src/ks_studio/assets/fonts/OFL-Pretendard.txt` (글꼴과 함께 배포판에 들어감) |

## 라이브러리

PySide6(Qt), PyAV(FFmpeg), NumPy, ONNX Runtime, OpenCV, InsightFace(코드), faster-whisper 등 KS Studio가 설치해 쓰는 Python 패키지는 각 패키지의 라이선스를 따릅니다. 배포판(exe)에는 이 패키지들이 `_internal\` 폴더에 함께 들어 있습니다.
