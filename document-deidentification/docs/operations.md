# 실행과 운영

## 필요한 것

- Windows 10/11
- Python 3.12와 `requirements.txt`의 패키지
- **Microsoft Office**(Word·Excel·PowerPoint): 구형 형식 변환과 렌더링 검증에 필요
- **NVIDIA GPU**(권장 12GB 이상)와 `onnxruntime-gpu`, CUDA·cuDNN 런타임
  - GPU가 없으면 CPU로 돌지만 매우 느립니다.
  - 한국어 인식 모델(`korean_PP-OCRv4_rec_mobile.onnx`와 `korean_dict.txt`)을 `rapidocr_onnxruntime/models/`에 두면 그것을 씁니다.
- 선택: Bandizip CLI(7z·rar·egg 풀기), Windows HEIF 확장(HEIC), `py-spy`(멈춤 진단)

## 작업 폴더 준비

```
<DEID_BASE>/
├─ 1.원본/  2.작업중/  3.완료/      (없으면 자동 생성)
└─ 작업기록/
   └─ _대상목록.json               config/targets.example.json 형식
```

`_대상목록.json`의 내용:
- `ext`: 원본이 있는 최상위 경로(외장 저장장치 등)
- `projects`: 그 아래 프로젝트 폴더 이름의 목록. 하위 폴더는 `상위\하위`로 적습니다.

원본은 처리 시작 때 `1.원본`으로 복사하고, 원래 위치는 읽기만 합니다.

**원래 운영 방식**은 `src/` 내용을 `작업기록/`에 복사해서 실행하는 것이었습니다. 일부 도구가 코드 옆의 `_logo_templates`를 찾기 때문입니다. 설정 파일 위치는 `DEID_CONFIG`로 지정하세요.

## 실행

```powershell
$env:DEID_BASE = 'D:\deid_workspace'
$env:DEID_CONFIG = 'D:\deid_workspace\deid_config.json'
$env:PYTHONIOENCODING = 'utf-8'
cd D:\deid_workspace\작업기록
python orchestrate.py --workers 8
```

- 로그: `작업기록/_orchestrator.log`
- 한 화면 상태: `python _status.py`
- 최근 30분 처리와 오류: `python _recent.py 30`
- 프로젝트 하나만: `python drive.py "<프로젝트>"`
- 파일 하나 재현: `python _debug_fix.py "<프로젝트>" "<상대경로>"`

## 관리자 개입 (제어 파일)

모두 `작업기록/<프로젝트>/`에 만듭니다. 실행 중에 만들어도 됩니다.

| 파일 | 효과 |
|---|---|
| `_approved` | 검토 단계를 바로 승인(없으면 60분 뒤 자동 승인) |
| `_retry` | "확인 필요(attention)" 프로젝트의 실패 파일과 관문만 다시 처리 |
| `_redo` | 끝난 프로젝트를 처음부터 다시(결과·치환표 삭제) |
| `_map_add.json` | `{원래 값: 가명}` 추가. 처리 중인 작업자도 파일마다 다시 읽음 |
| `_map_remove.json` | `[키…]` 치환표에서 뺌. 추가보다 우선 |
| `_shard_n.txt` | 조각 수 강제 |
| `작업기록/_stop` | 전체를 정상 중지(현재 파일을 끝내고 멈춤). 다시 시작하면 이어서 처리 |

검토 자료는 준비 단계에서 만들어집니다.
- `_map_review.txt`: 치환표를 유형별로 요약한 것
- `logo_cands.png`: 로고 후보 목록

로고는 번호를 골라 `python _logo_bank_add.py 0,3,4`로 목록에 넣습니다.

## 잘못 들어간 키를 되돌릴 때

그 프로젝트의 작업자가 멈춘 상태에서 실행합니다.

```powershell
python _reprocess_label.py "<프로젝트>" "<키>"           # 영향받는 파일 미리 보기
python _reprocess_label.py "<프로젝트>" "<키>" --apply   # 제거 목록에 넣고 영향 파일 기록을 지움
```

그 뒤 `_retry`를 만들면 기록이 지워진 파일만 다시 처리하고, 최종 관문을 다시 거칩니다.

## 끝나고 지울 것

작업 폴더에는 원본과 같은 등급의 정보가 남습니다. 결과를 넘긴 뒤 아래를 정리하세요.
- `1.원본/`
- `작업기록/<프로젝트>/`의 치환표·상태
- `_ocr_cache.sqlite`, `_logo_cache.sqlite`
- 렌더링·변환 임시 폴더

`결과요약.md`에는 원래 식별값이 들어 있지 않습니다.

## 공개 저장소에 올리기 전

```powershell
python scripts\scan_identifiers.py --config D:\deid_workspace\deid_config.json
```

이 명령은 실제 설정의 회사·사업장·별칭·이름과 이메일·IP·전화 모양이 저장소 파일에 들어 있지 않은지 확인합니다.

광역 행정구역 이름처럼 일반 지명이라 검토 후 허용한 줄에는 `scan:allow` 표시를 붙여 검사에서 뺍니다.
