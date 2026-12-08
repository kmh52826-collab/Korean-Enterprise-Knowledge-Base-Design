# 구조

## 작업 폴더

환경변수 `DEID_BASE`가 가리키는 폴더 하나에서 모든 일이 일어납니다.

```
<DEID_BASE>/
├─ 1.원본/        원본 사본 (원본 저장소에서 robocopy로 복사, 원래 원본은 읽기만)
├─ 2.작업중/      처리 중인 프로젝트 결과
├─ 3.완료/        최종 관문을 통과한 프로젝트 결과 (자동 이동)
└─ 작업기록/
   ├─ _대상목록.json         처리할 프로젝트 목록 (형식: config/targets.example.json)
   ├─ _orchestrator.json     프로젝트별 단계
   ├─ _orchestrator.log      진행 로그
   ├─ _진행현황.md           프로젝트 하나가 끝날 때마다 한 줄
   ├─ _logo_templates/       로고 목록(bank.json + 템플릿 png)
   ├─ _ocr_cache.sqlite      OCR 결과 디스크 캐시 (문서 글자가 들어 있으므로 작업 끝나면 삭제)
   └─ <프로젝트>/
      ├─ _state.json         파일 목록·치환표·파일별 처리/검증 기록 (재개의 기준)
      ├─ _repl_map.json      치환표 (원래 값 → 가명)
      ├─ _select.json        선별에서 제외한 파일과 사유
      ├─ _map_add.json       관리자가 추가한 치환 (처리 중에도 파일마다 다시 읽음)
      ├─ _map_remove.json    빼야 할 키 (일반어 오인 등)
      ├─ _review_ready / _approved / _retry / _redo   제어 파일 (operations.md)
      └─ 결과요약.md          끝나면 이것만 남기고 작업 파일 정리
```

처음 운영할 때는 코드 파일도 `작업기록\`에 함께 두었습니다. 그래서 일부 도구는 코드 옆 폴더·파일(`_logo_templates`, `en_words.txt`)를 찾습니다. 이 저장소의 `src\` 내용을 `작업기록\`에 복사해서 돌리는 것이 원래 방식과 같습니다.

## 프로젝트 단계

`orchestrate.py`가 프로젝트마다 아래 단계를 관리합니다. 상태는 `_orchestrator.json`에 있습니다.

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> copying: 준비 스레드가 가져감
    copying --> review: 복사·목록·선별·치환표·검토 자료
    copying --> copy_failed: 원본 읽기 실패
    review --> approved: _approved 또는 60분 경과
    approved --> processing: 워커가 가져감 (drive.py)
    processing --> final_gate: 처리 끝, 기록 누락 없음
    processing --> attention: 비정상 종료·기록 누락
    final_gate --> finished: 통과 → 결과요약 → 정리 → 3.완료로 이동
    final_gate --> attention: 실패 남음
    attention --> approved: _retry (코드 보완 뒤)
    finished --> queued: _redo (처음부터 다시)
```

- **준비 스레드 2개**는 원본 복사부터 검토 자료 생성까지 맡습니다. 처리 워커보다 먼저 일정 수(`PREP_AHEAD`)를 준비해 둡니다.
- **처리 워커 N개**(`--workers`)는 승인된 프로젝트를 하나씩 맡아 `drive.py`를 새 프로세스로 실행합니다.
- **최종 관문**은 항상 새 프로세스(`final_gate.py`)로 실행합니다. 작업 도중 고친 규칙이 바로 적용되게 하기 위해서입니다.
- 언제 멈춰도 다시 시작하면 이어서 처리합니다. 처리 중이던 프로젝트는 `approved`로 되돌아가고, 파일 단위 기록(`_state.json`)을 기준으로 남은 것만 처리합니다.

## 프로젝트 하나의 처리 (drive.py)

```
inventory  파일 목록 (확장자·크기·종류)
map        치환표 자동 구축 (detect.MapBuilder) — 없을 때만
정리       같은 회사·사업장의 다른 표기를 한 가명으로 (fix_map_consistency)
점검       _map_audit --fix : 과잉 치환 위험 키 제거
보강       _roman_names : 한글 이름 키의 로마자 표기를 원본에서 찾아 같은 가명으로
조각       남은 파일이 많으면 n개 프로세스로 나눠 처리 → 상태·치환표 병합
process    파일마다: 처리 → 검증 → 수정·재처리 (perfile.verify_and_fix)
           5개마다 직전 5개를 지금 치환표로 다시 검증, 10개마다 원본·결과 첫 쪽 비교 그림 생성 (checkpoint)
재시도     검증 실패 파일 한 번 더
최종 관문  판본이 바뀐 결과 재검사·재처리
전수 점검  verify_existing → 남으면 augment_and_reprocess (최대 2회)
사후 점검  누락 대조·그림 비교·열림 확인·결과 그림 OCR 재검사
```

## 파일 하나의 처리 (run_project.phase_process)

| 원본 형식 | 처리 |
|---|---|
| docx·xlsx·pptx 계열 | ZIP 안 XML 직접 치환(문서 속에 삽입된 Office·Visio 문서 포함), 문서 속 그림은 OCR 가림·로고 가림, 메타데이터·숨은 이름·경로 정리, 매크로 제거 |
| doc·xls·ppt·rtf | Office COM으로 새 형식 변환 → 위와 같이 (결과 확장자는 새 형식) |
| PDF | 글자층 가림(redaction) + 쪽 그림 OCR 가림, 전자서명 필드 제거, 큰 PDF는 묶음 병렬(bigpdf) |
| 그림 | OCR 글자 상자 가림 + 로고 대조 가림, HEIC는 JPEG로 변환 후 |
| zip(·tar·7z·rar·egg) | 안의 파일을 같은 규칙으로 하나씩 처리해 다시 압축 (비zip은 풀어서 zip으로) |
| txt·csv·log·html·xml | 인코딩 판별(CP949·UTF-8, 섞인 인코딩은 원래 바이트 보존) 후 치환 |
| 파일·폴더 이름 | 같은 치환표 적용 |
| 영상·CAD·암호 문서·손상 | 미처리(사유 기록) |

## 모듈 지도

| 역할 | 모듈 |
|---|---|
| 진행 | `orchestrate.py`(전체), `drive.py`(프로젝트), `run_project.py`(단계 구현·상태), `select_files.py`(선별) |
| 감지·치환표 | `detect.py`(규칙·라벨), `mapfix.py`(보강 규칙), `deid_config.py`(프로젝트 고유 목록) |
| 치환 | `engine.py`(치환 엔진), `processors.py`(형식별), `convert_office.py`(Office COM), `bigpdf.py` |
| 그림 | `ocr_mask.py`(OCR 가림), `ocr_server.py`(GPU OCR 서버), `logo_mask.py`(로고 대조), `vecmask.py`(도형 로고), `_disk_cache.py` |
| 검증 | `verify_file.py`(파일 검증), `perfile.py`(수정 루프), `final_gate.py`(최종 관문), `verify_existing.py`·`augment_and_reprocess.py`(전수 점검·보강) |
| 사후 점검 | `account_missing.py`, `compare_images.py`, `_open_check.py`, `ocr_verify.py`, `state_summary.py`, `make_summary.py` |
| 운영 도구 | `_status.py`, `_recent.py`, `_show_map.py`, `_map_audit.py`, `_map_add_tool.py`, `_reprocess_label.py`, `_roman_names.py`, `_logo_candidates.py`, `_logo_bank_add.py`, `_debug_fix.py` |
