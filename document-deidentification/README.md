# 산출물 문서 비식별화 파이프라인

프로젝트 산출물(Office·PDF·이미지·압축 파일) 12만 개, 466GB에서 식별정보를 찾아 가명으로 바꾸거나 가린 **로컬 자동화 파이프라인**입니다.

- **목적:** CJ와 DVT 프로젝트를 진행하는 데 이 산출물을 쓰려고 합니다. 산출물에는 각 회사의 중요 정보가 들어 있어서 비식별화했습니다.
- **바꾸는 것:** 고객사명, 사업장, 담당자 이름, 서버명, IP, 이메일, 전화번호, 주소, 계정, 비밀번호, 로고
- **남기는 것:** 시험값, 설정값, 날짜, 문서 번호, 공개 제품명(SAP, Oracle 등)
- **결과 기준:** 원래 형식과 서식을 유지합니다. 글자뿐 아니라 사람이 문서를 열었을 때 보이는 화면까지 다시 검사해, 통과한 파일만 남깁니다.

> 이 저장소에는 원본 문서, 결과 파일, 실제 고객 정보가 들어 있지 않습니다.
> 고객사·사업장 목록처럼 프로젝트마다 다른 값은 코드 밖 설정 파일로 분리했고, 저장소에는 가상의 예시 값만 있습니다.

---

## 한눈에 보기

- **대상:** 컴퓨터 시스템 밸리데이션(CSV) 프로젝트 119개, 원본 파일 121,586개(466GB)
- **형식:** docx·xlsx·pptx(매크로 포함 형식, 문서 속에 삽입된 Office·Visio 포함), 구형 doc·xls·ppt·rtf, PDF(글자·스캔), 그림(png·jpg·bmp·tif·HEIC …), zip 등 압축, txt·csv·log·html
- **결과:**

  | 결과 | 제외 | 미처리 |
  |---:|---:|---:|
  | 87,948개 | 31,474개 | 2,164개 |

  - 제외: 완전 중복, 내용이 같은 이전 버전, 임시·시스템·빈 파일
  - 미처리: 영상, CAD, 구형 Visio, XPS, 암호 걸린 문서, 손상 파일 등(사유를 기록)
- **환경:** Windows 11, Python 3.12, Microsoft Office(변환·렌더링), NVIDIA GPU 12GB(OCR)
- **보안:** 문서 처리(OCR·변환·렌더링)는 모두 PC 안에서만 했습니다. 원본은 읽기만 했고, 클라우드 OCR 같은 외부 처리 서비스는 쓰지 않았습니다.

## 설계 원칙 — 토큰은 아끼고, 일은 PC가 한다

AI 코딩 에이전트(Claude Code)가 이 코드를 만들고 운영했습니다. 하지만 문서를 AI가 하나씩 읽고 고치는 방식이 아닙니다. AI는 규칙과 코드를 만들고, 12만 개 파일의 처리와 검증은 PC 자원이 맡았습니다.

| 누⁠가 | 맡은 일 | 보는 것 | 쓰는 자원 |
|---|---|---|---|
| **AI** | 규칙과 코드 작성, 치환표·로고 후보 검토, 검증 실패 원인 분석, 코드 보완 | 코드, 치환표 요약, 요약된 상태·로그, 실패한 지적의 짧은 발췌 | 토큰 |
| **PC** | 모든 파일의 처리·검증, OCR, 렌더링, 원본 대조, 결과요약 작성 | 문서 전체 | GPU(OCR), CPU(병렬 처리), Microsoft Office |
| **사⁠람** | 방침 결정(무엇을 지우고 남길지, 우선순위), 결과 표본 확인 | 무작위로 고른 일부 결과 | 짧은 확인 시간 |

사람이 9만 개 가까운 결과를 모두 볼 수는 없습니다. 그래서 **모든 파일의 검증은 코드가 하고, 사람은 무작위 표본으로 확인하는** 구조로 만들었습니다.

이렇게 나눈 이유는 네 가지입니다.

1. **규모** — 466GB, 12만 개 파일을 AI가 직접 읽는 방식은 비용과 시간 모두 감당할 수 없습니다. 코드는 PC에서 밤낮없이 돌고, 작업자 수를 늘려 병렬로 처리합니다.
2. **일관성** — 같은 규칙이 모든 파일에 똑같이 적용됩니다. 규칙을 고치면 [최종 관문](docs/verification.md#최종-관문-final_gatepy)이 이미 끝난 결과에도 새 규칙을 다시 적용합니다.
3. **보안** — 문서 처리는 전부 이 PC 안에서 합니다. 클라우드 OCR이나 외부 변환 서비스를 쓰지 않고, GPU OCR 서버도 `127.0.0.1` 전용입니다.
4. **검증도 코드로** — "사람이 보는 그대로" 확인하기 위해 AI가 화면을 보는 대신, Office로 렌더링한 화면을 OCR과 로고 대조로 검사합니다.

토큰을 아끼려고 운영 방식도 맞췄습니다.

- **AI는 통과한 파일을 보지 않습니다.** 실패 사례와 검토 자료(치환표 요약·로고 후보)만 봅니다. 실패 원인을 코드로 고치면, 최종 관문이 같은 유형을 전체 결과에서 다시 잡습니다.
- **상태는 한 화면 요약으로 봅니다.** [`_status.py`](src/_status.py), [`_recent.py`](src/_recent.py)를 쓰고, 긴 로그를 통째로 읽지 않습니다.
- **보고서도 코드가 씁니다.** 프로젝트마다 결과요약(원본·결과·제외·미처리 수와 사유)을 [`make_summary.py`](src/make_summary.py)가 만듭니다.
- **통과가 이어지면 AI가 들여다보는 빈도를 줄입니다.** 코드 검증은 줄이지 않습니다.

## 처리 흐름

```mermaid
%%{init: {"themeVariables": {"fontSize": "16px"}}}%%
flowchart LR
    subgraph P["준비 (프로젝트마다)"]
        direction TB
        A["① 원본 복사<br/>원본은 읽기만"] --> B["② 선별<br/>중복·이전 버전 제외"]
        B --> C["③ 치환표 생성<br/>회사A · 담당자A …"]
        C --> D["④ 검토<br/>AI 확인 또는 60분 뒤 자동 승인"]
    end
    subgraph Q["처리·검증 (파일마다)"]
        direction TB
        E["⑤ 처리<br/>치환 · 그림 가림"] --> F["⑥ 검증<br/>글자 · 화면 OCR · 원본 대조"]
        F --> G["남으면 수정<br/>치환표 보강 · 강제 가림<br/>→ ⑤ 다시"]
    end
    subgraph R["마무리 (프로젝트마다)"]
        direction TB
        H["⑦ 최종 관문<br/>최신 규칙 재검사 · 전수 점검"] -- 통과 --> J["⑧ 완료<br/>결과요약 · 완료 폴더로"]
        H -. 실패 .-> I["확인 필요<br/>코드 보완 뒤 재시도"]
    end
    P --> Q -- 모두 통과 --> R
    classDef review fill:#fff4d6,stroke:#d9a400,color:#000
    classDef gate fill:#e3f0ff,stroke:#2f6fd0,color:#000
    class D review
    class F,H gate
```

파일마다 반복되는 일은 전부 코드가 PC에서 합니다. **AI는 문서를 하나씩 읽지 않습니다.** 검증을 통과한 파일에는 AI가 관여하지 않고, 실패한 경우에만 지적된 부분의 짧은 발췌를 봅니다.
모든 단계의 코드는 AI가 만들었고, 작업 중에 AI는 아래 "AI로 하는 일"만 맡았습니다.

| 단계 | 코드로 하는 일 | AI로 하는 일 |
|---|---|---|
| ① 원⁠본 복⁠사 | 원본 저장소에서 작업 폴더로 복사합니다(robocopy). 원본은 읽기만 하고, 저장장치가 빠지면 기다렸다가 이어서 복사합니다.<br>[`orchestrate.py`](src/orchestrate.py) | 저장장치가 멈추면 원인을 확인하고 다시 시작 |
| ② 선⁠별 | 내용 해시(SHA-1)가 같은 완전 중복과, 같은 문서의 이전 버전(본문 유사도 0.95 이상)을 뺍니다.<br>[`select_files.py`](src/select_files.py) | — (코드만으로 처리) |
| ③ 치⁠환⁠표 | 모든 파일의 글자와 파일 이름을 훑어 회사·사업장·이름·서버·계정·IP 등을 찾고 같은 대상에 같은 가명을 붙입니다. 일반 낱말로 보이는 위험한 키는 자동으로 빼고, 이름의 로마자 표기도 찾아 넣습니다.<br>[`run_project.py`](src/run_project.py) [`detect.py`](src/detect.py) [`_map_audit.py`](src/_map_audit.py) [`_roman_names.py`](src/_roman_names.py) | 산출물 속 거래처·사원 목록을 찾아 치환표에 추가 |
| ④ 검⁠토 | 치환표를 종류별로 요약하고, 로고 후보 그림을 한 장으로 모읍니다. 60분 안에 승인이 없으면 자동 승인합니다.<br>[`_show_map.py`](src/_show_map.py) [`_logo_candidates.py`](src/_logo_candidates.py) [`_logo_bank_add.py`](src/_logo_bank_add.py) [`_map_add_tool.py`](src/_map_add_tool.py) | 요약과 후보 그림을 보고 잘못 들어간 키를 빼고, 빠진 표기를 넣고, 로고를 고름(문서 원문은 보지 않음) |
| ⑤ 처⁠리 | Office는 XML을 직접 고치고, 그림은 GPU OCR로 글자 위치를 찾아 가리고 로고 목록과 대조합니다. 구형 형식은 Office로 변환하고, 큰 PDF와 큰 프로젝트는 나눠서 병렬로 처리합니다.<br>[`drive.py`](src/drive.py) [`engine.py`](src/engine.py) [`processors.py`](src/processors.py) [`ocr_mask.py`](src/ocr_mask.py) [`ocr_server.py`](src/ocr_server.py) [`convert_office.py`](src/convert_office.py) [`bigpdf.py`](src/bigpdf.py) | 처리가 느려지거나 멈추면 원인을 찾아 조각 수 조정·재시작 |
| ⑥ 검⁠증 | 결과를 글자, Office 렌더링 화면 OCR, 문서 속 그림, 원본 대조로 다시 검사합니다. 남으면 치환표 보강이나 강제 가림 뒤 다시 처리하고, 끝내 남으면 결과에서 빼고 미처리로 기록합니다.<br>[`verify_file.py`](src/verify_file.py) [`perfile.py`](src/perfile.py) [`vecmask.py`](src/vecmask.py) | 같은 유형의 실패가 반복되면 지적된 부분만 보고 원인을 찾아 규칙·코드 보완 |
| ⑦ 최⁠종 관⁠문 | 처리 뒤에 바뀐 코드·치환표로 결과를 다시 검사하고, 걸리면 다시 처리합니다. 결과 전체에 치환표의 원래 값이 남았는지, 원본과 결과가 1:1로 맞는지, 파일이 정상적으로 열리는지도 봅니다.<br>[`final_gate.py`](src/final_gate.py) [`verify_existing.py`](src/verify_existing.py) [`augment_and_reprocess.py`](src/augment_and_reprocess.py) [`account_missing.py`](src/account_missing.py) [`_open_check.py`](src/_open_check.py) [`ocr_verify.py`](src/ocr_verify.py) | "확인 필요"로 멈춘 프로젝트의 원인을 찾아 보완한 뒤 재시도 |
| ⑧ 완⁠료 | 결과요약(원본·결과·제외·미처리 수와 사유)을 쓰고, 작업 파일을 정리한 뒤 완료 폴더로 옮깁니다.<br>[`make_summary.py`](src/make_summary.py) [`orchestrate.py`](src/orchestrate.py) | 완료 뒤 사후 점검 스캔으로 규칙 밖에 남은 이름·계정 ID를 찾아 다시 처리 |

## 핵심 기법

1. **같은 대상은 같은 가명**
   - 같은 회사의 다른 표기(한글·영문·약칭·㈜ 붙은 꼴)는 한 라벨(`회사A`)로 묶습니다.
   - "담당자A가 작성하고 담당자B가 검토했다" 같은 관계가 남아서, 비식별화 뒤에도 문서를 읽을 수 있습니다.
2. **형식을 직접 고친다**
   - Office는 ZIP 안의 XML을 직접 편집합니다. 한 낱말이 여러 run(`<w:r>`)으로 갈라져 있어도 이어서 찾고, 서식은 그대로 둡니다.
   - PDF는 글자 가림(redaction)과 그림 교체로, 그림은 OCR로 찾은 글자 상자만 검게 가리는 방식으로 처리합니다.
3. **사람이 보는 그대로 검증한다**
   - 글자만 검사하면 그림 속 회사명, 도형으로 그린 로고, 작은 캡처 글씨를 놓칩니다.
   - 그래서 결과를 PDF로 렌더링해 화면을 OCR하고, 원본과 대조해 손상이나 과잉 치환이 없는지까지 봅니다.
4. **통과하지 못한 파일은 결과에 남기지 않는다**
   - 남은 것이 있으면 치환표를 보강하거나 그 영역을 강제로 가리고 다시 처리합니다.
   - 끝내 통과하지 못하면 결과에서 빼고 "미처리"로 기록합니다.
5. **최종 관문**
   - 작업 중에 늘어난 규칙을, 완료 직전에 그 프로젝트의 결과 전체에 다시 적용합니다.
6. **대량 처리**
   - 여러 프로젝트를 동시에 돌립니다. GPU OCR은 공유 서버 하나로 모으고, 큰 프로젝트는 조각으로 나눠 병렬 처리합니다.
   - OCR과 로고 대조 결과는 캐시합니다.

## 빠르게 맛보기

가상의 Word 문서 한 개로 감지 → 치환 → 검증을 돌려 봅니다. Office와 GPU가 없어도 됩니다.

```bash
cd document-deidentification
pip install -r requirements.txt
python examples/demo_docx.py
```

```
[결과 문서 글자]
시스템 밸리데이션 보고서
고객사: 회사A 사업장A
작성자: 담당자A 과장 / 검토자: 담당자B 부장
DB 서버: 서버1 (IP [내부IP삭제]), 담당 이메일 [이메일삭제]
시험 결과: 적합 (pH 7.2, 25℃, 2024-03-15) — 문서번호 VAL-2024-001

[검증] 통과
```

원본 문서에서 회사명은 Word 안에 `가나다` + `제약㈜`처럼 두 run으로 갈라져 있지만, 하나로 찾아 바꿨습니다. 시험값·날짜·문서 번호는 그대로입니다.

## 저장소 구조

```
document-deidentification/
├─ README.md                       이 문서
├─ requirements.txt                필요한 파이썬 패키지
├─ .gitignore                      실제 설정·문서·캐시가 커밋되지 않게 막는 목록
├─ config/                         설정 예시 (가상의 값만)
│  ├─ deid_config.example.json     고객사·사업장·별칭·OCR 오독형 등 프로젝트별 목록의 예시
│  └─ targets.example.json         처리할 프로젝트 목록(_대상목록.json)의 형식 예시
├─ docs/                           자세한 설명 문서 7개 (아래 "더 읽기")
├─ examples/
│  └─ demo_docx.py                 가상 Word 문서로 감지 → 치환 → 검증 시연
├─ scripts/
│  └─ scan_identifiers.py          공개 전, 실제 식별정보가 섞였는지 검사
├─ tests/
│  └─ test_demo.py                 데모가 끝까지 도는지 확인하는 테스트
└─ src/                            파이프라인 코드 (파일 39개, 약 9,000줄) — 아래 표
```

### `src/` 파일 안내

**직접 실행하는 시작점은 [`orchestrate.py`](src/orchestrate.py) 하나입니다.** 나머지 파일은 실행 중에 자동으로 불리고, 마지막 "운영 도구" 묶음만 필요할 때 직접 실행합니다.
"단계"는 위 [처리 흐름](#처리-흐름)의 번호입니다.

| 파일 | 하는 일 | 단⁠계 |
|---|---|---|
| **전체 진행** | | |
| [`orchestrate.py`](src/orchestrate.py) | **시작점.** 대상 목록의 프로젝트를 원본 복사부터 완료까지 차례로 돌리고, 공유 OCR 서버를 띄웁니다 | ①~⑧ |
| [`drive.py`](src/drive.py) | 프로젝트 하나를 치환표 정리부터 처리·검증·최종 관문·전수 점검까지 처리합니다(큰 프로젝트는 조각으로 나눠 병렬) | ③~⑦ |
| [`run_project.py`](src/run_project.py) | 단계의 실제 구현: 파일 목록, 치환표 생성, 파일별 처리. 상태를 저장해 멈춰도 이어서 처리합니다 | ③ ⑤ |
| [`select_files.py`](src/select_files.py) | 완전 중복과 같은 문서의 이전 버전을 찾아 제외 목록을 만듭니다 | ② |
| [`deid_config.py`](src/deid_config.py) | 고객사·사업장 목록 같은 프로젝트별 값을 설정 파일에서 읽습니다 | — |
| **감지·치환표·치환** | | |
| [`detect.py`](src/detect.py) | 식별정보 감지 규칙(회사·사업장·이름·서버·계정·IP 등)과 가명 라벨 붙이기 | ③ |
| [`_map_audit.py`](src/_map_audit.py) | 치환표에서 일반 낱말로 보이는 위험한 키를 찾아 뺍니다 | ③ |
| [`_roman_names.py`](src/_roman_names.py) | 한글 이름의 로마자 표기를 원본에서 찾아 같은 가명으로 추가합니다 | ③ |
| [`engine.py`](src/engine.py) | 치환 엔진: 치환표와 정규식으로 글자를 바꿉니다. Office에서 여러 run으로 갈라진 낱말도 이어서 찾습니다 | ⑤ |
| [`mapfix.py`](src/mapfix.py) | 검증에서 새로 찾은 표기를 치환표에 넣을 때의 규칙(같은 대상은 같은 가명, 일반어는 거부) | ⑥ |
| **형식별 처리** | | |
| [`processors.py`](src/processors.py) | Office·PDF·그림 형식별 처리기. 숨은 이름·저장 경로·매크로·외부 링크도 정리합니다 | ⑤ |
| [`convert_office.py`](src/convert_office.py) | Office 자동화: 구형 형식(doc·xls·ppt·rtf) 변환과 검증용 PDF 렌더링 | ⑤ ⑥ |
| [`bigpdf.py`](src/bigpdf.py) | 쪽 수가 많은 PDF를 묶음으로 나눠 여러 프로세스가 처리한 뒤 합칩니다 | ⑤ |
| [`heic2jpg.ps1`](src/heic2jpg.ps1) | 휴대폰 사진(HEIC)을 JPEG로 바꿉니다 | ⑤ |
| **그림·OCR·로고** | | |
| [`ocr_mask.py`](src/ocr_mask.py) | 그림 속 글자를 OCR로 읽어 식별정보가 있는 글자 상자만 검게 가립니다 | ⑤ ⑥ |
| [`ocr_server.py`](src/ocr_server.py) | 여러 작업자가 함께 쓰는 GPU OCR 서버(이 PC 안 127.0.0.1 전용) | ⑤ ⑥ |
| [`logo_mask.py`](src/logo_mask.py) | 로고 목록의 그림을 여러 배율로 대조해 실제 로고 위치를 찾습니다 | ⑤ ⑥ |
| [`vecmask.py`](src/vecmask.py) | 그림이 아니라 도형으로 그린 로고를 찾아 검은 사각형으로 바꿉니다 | ⑥ |
| [`_disk_cache.py`](src/_disk_cache.py) | 로고 대조 결과를 프로세스 사이에 공유하는 캐시(sqlite) | ⑤ ⑥ |
| [`en_words.txt`](src/en_words.txt) | 영어 일반 낱말 목록. 일반 낱말을 회사명으로 오인하지 않게 하는 데 씁니다 | ③ ⑥ |
| **검증** | | |
| [`verify_file.py`](src/verify_file.py) | 결과 파일 하나를 처리 코드와 따로 검사합니다: 글자, 렌더링 화면 OCR, 문서 속 그림, 원본 대조, 숨은 이름 | ⑥ |
| [`perfile.py`](src/perfile.py) | 검증에서 남은 것이 있으면 치환표 보강·강제 가림 후 다시 처리하는 반복을 맡습니다 | ⑥ |
| [`final_gate.py`](src/final_gate.py) | 최종 관문: 처리 뒤 바뀐 코드·치환표로 결과를 다시 검사하고 걸리면 재처리합니다 | ⑦ |
| [`verify_existing.py`](src/verify_existing.py) | 결과 전체에 치환표의 원래 값이 남았는지 한꺼번에 훑습니다 | ⑦ |
| [`augment_and_reprocess.py`](src/augment_and_reprocess.py) | 전수 점검에서 남은 표기를 치환표에 넣고 해당 파일만 다시 처리합니다 | ⑦ |
| [`account_missing.py`](src/account_missing.py) | 원본과 결과를 1:1로 맞춰 보고, 결과가 없는 원본을 사유별로 분류합니다 | ⑦ |
| [`compare_images.py`](src/compare_images.py) | 원본과 결과 그림이 같은지(가림 없음) 다른지(가림 있음) 셉니다 | ⑦ |
| [`_open_check.py`](src/_open_check.py) | 결과 파일이 정상적으로 열리는지 확인합니다 | ⑦ |
| [`ocr_verify.py`](src/ocr_verify.py) | 결과 그림을 다시 OCR해 남은 식별정보가 있는지 봅니다 | ⑦ |
| [`state_summary.py`](src/state_summary.py) | 프로젝트 처리 기록을 상태·오류별로 셉니다 | ⑦ |
| [`make_summary.py`](src/make_summary.py) | 결과요약.md(원본·결과·제외·미처리 수와 사유)를 씁니다 | ⑧ |
| **운영 도구** | 필요할 때 직접 실행하는 도구 | |
| [`_status.py`](src/_status.py) | 전체 상태를 한 화면으로: 단계별 프로젝트 수, 처리 중 프로젝트, 검토 대기 | — |
| [`_recent.py`](src/_recent.py) | 최근 N분 동안 프로젝트별 완료·오류 수와 오류 내용 | — |
| [`_show_map.py`](src/_show_map.py) | 치환표를 가명 종류별로 요약합니다(검토 자료, 준비 단계에서 자동 생성) | ④ |
| [`_logo_candidates.py`](src/_logo_candidates.py) | 로고 후보 그림을 번호 붙여 한 장으로 모읍니다(준비 단계에서 자동 생성) | ④ |
| [`_logo_bank_add.py`](src/_logo_bank_add.py) | 고른 로고 후보를 로고 목록에 넣습니다 | ④ |
| [`_map_add_tool.py`](src/_map_add_tool.py) | 검토에서 찾은 표기를 프로젝트 치환표에 추가합니다 | ④ |
| [`_reprocess_label.py`](src/_reprocess_label.py) | 잘못 들어간 키를 빼고, 그 때문에 과잉 치환된 파일만 다시 처리하게 합니다 | — |
| [`_debug_fix.py`](src/_debug_fix.py) | 파일 하나를 실제와 같은 순서(처리→검증→수정)로 돌려 원인을 재현합니다 | — |

## 더 읽기

| 문서 | 내용 |
|---|---|
| [architecture.md](docs/architecture.md) | 작업 폴더 구성, 프로젝트 단계, 모듈 지도 |
| [techniques.md](docs/techniques.md) | 무엇을 어떻게 바꾸나 — 감지 규칙, Office·PDF·그림 처리 |
| [verification.md](docs/verification.md) | 검증 설계 — 화면 렌더링 OCR, 원본 대조, 수정 루프, 최종 관문 |
| [performance.md](docs/performance.md) | 속도 — 공유 GPU OCR 서버, 조각 병렬, 캐시, 메모리 |
| [lessons-learned.md](docs/lessons-learned.md) | 실제로 겪은 함정과 해결 |
| [configuration.md](docs/configuration.md) | 설정 항목 설명 |
| [operations.md](docs/operations.md) | 실행·감시·재시작·관리자 개입 방법 |

## 실제 문서에 쓰려면

Windows, Microsoft Office(Word·Excel·PowerPoint), GPU OCR 환경이 필요합니다.

1. 작업 폴더를 만듭니다.
2. `src/` 내용을 작업 폴더의 `작업기록/`에 복사합니다.
3. 대상 목록(`_대상목록.json`)과 실제 설정 파일을 준비합니다.

자세한 방법은 [operations.md](docs/operations.md)에 있습니다.

```powershell
$env:DEID_BASE   = 'D:\deid_workspace'                    # 1.원본 · 2.작업중 · 3.완료 · 작업기록
$env:DEID_CONFIG = 'D:\deid_workspace\deid_config.json'
cd D:\deid_workspace\작업기록
python orchestrate.py --workers 8
```

## 한계

- **어떤 규칙에도 걸리지 않는 이름은 놓칠 수 있습니다.** 문맥 없는 표 칸 속 두 글자 이름이나 그림에만 있는 이름이 그런 예입니다. 그래서 완료 뒤 사후 점검 스캔을 따로 돌렸습니다([lessons-learned.md](docs/lessons-learned.md)).
- 이름·주소·사업장 규칙은 한국어 문서에 맞춰져 있습니다.
- 렌더링 검증은 Microsoft Office에 의존합니다(Windows 전용).
- 한 번의 대규모 작업을 위해 만들면서 계속 보완한 코드라 일반 라이브러리처럼 다듬어져 있지는 않습니다. 기법을 참고하는 용도로 보세요.
