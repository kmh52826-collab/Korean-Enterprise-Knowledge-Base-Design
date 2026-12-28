<a id="top"></a>

# 데이터 테이블 정의서

> Validation Management Platform 데이터 모델 문서  
> **예시값 기준**: 개인정보 및 민감정보는 비식별 샘플 값으로 표기

업무 영역별 테이블 연결은 **[ERD 명세서](./erd-specifications.md)**, 영역 간 전체 구조는 **[전체 데이터 구조도](./erd-overview.md)** 를 참고하세요.

## 목차

- [1. 문서 개요](#1-문서-개요)
- [2. 표기 기준](#2-표기-기준)
- [3. 테이블 목록](#3-테이블-목록)
- [4. 도메인별 바로가기](#4-도메인별-바로가기)
- [5. 상세 테이블 및 컬럼 정의](#5-상세-테이블-및-컬럼-정의)

## 1. 문서 개요

- 전체 테이블: **87개**
- 전체 컬럼: **1,402개**
- 도메인: **27개**
- 명명 규칙: 테이블 및 컬럼은 `snake_case`, PK는 엔터티별 식별자 컬럼 사용
- 날짜/시간 기준: DB에는 UTC 저장, 화면에서는 사용자 또는 사업장 Timezone 적용
- GxP 원칙: 승인 기록은 직접 수정하지 않고 Revision 및 상태 이력으로 관리하며 주요 변경은 Audit Trail에 기록

## 2. 표기 기준

| 표기 | 의미 |
|---|---|
| `Y` | 적용 또는 필수 |
| `N` | 미적용 또는 선택 |
| `-` | 해당 없음 또는 미지정 |
| PK | Primary Key |
| FK | Foreign Key |
| Not Null | NULL 허용 여부의 반대 조건 |
| Audit | Audit Trail 기록 대상 여부 |
| UQ | 개별 컬럼의 유일성 여부. 복합·조건부 유일성은 해당 테이블의 제약조건에 별도 정의 |
| IDX | 인덱스 지정 여부. PK·개별 UNIQUE가 생성하는 인덱스도 Y로 표기하며 복합·조건부 인덱스는 제약조건을 함께 확인 |
| 민감 | 개인/민감정보 구분 |
| Default | SQL 표현식. 문자열은 작은따옴표, Boolean은 TRUE/FALSE, 함수는 함수식 그대로 표기하며 `-`는 기본값 미지정 |

`date` 예시는 `YYYY-MM-DD`, `timestamptz` 예시는 UTC 기준 `YYYY-MM-DDTHH:mm:ssZ`로 표기합니다.

복합·조건부 유일성의 구성 컬럼을 각각 `UQ=Y`로 표기하지 않습니다. 활성 데이터의 판정은 해당 제약조건의 `WHERE` 조건을 따릅니다.

민감=Y인 값은 허용된 사용자·처리 목적에 한해 조회·내보내기한다. 실명, 이메일, IP, 감사자·승인자 성명 및 개인정보를 포함할 수 있는 Audit JSON을 이 분류에 포함한다. password_hash·previous_password_hash와 user_signature_credential.signature_password_hash·previous_signature_password_hash는 응답·일반 내보내기·Audit JSON에서 제외하고 Audit=N을 유지한다.

NN=N은 승인·완료 시에도 항상 선택이라는 뜻은 아닙니다. 조건부 필수값은 해당 테이블의 제약조건·업무 규칙을 따릅니다. 복수 테이블을 가리키는 유형+ID 및 JSON 내부 참조는 실제 FK와 구분합니다.

DB의 PK·FK·CHECK·UNIQUE는 저장 시 강제하는 제약이다. 제약조건 표는 한 행에 하나의 DB 제약 또는 업무 검증을 정의한다. 조건부 UNIQUE는 해당 WHERE 조건의 행에만 적용한다. 업무 검증은 서버에서 수행하고 UI의 선택 제한만으로 대체하지 않는다.

참조 저장·상신·승인 시 대상 존재, 부모·프로젝트·프로토콜 개정의 일치 및 현재 사용·승인 가능 상태를 검사한다. 다형 참조와 JSON 내부 참조는 허용된 실제 테이블·PK·버전과 객체 형식을 검사한다. 프로젝트 업무끼리의 연결은 소속 프로젝트 일치를 요구하고 공용 규정·라이브러리 등 프로젝트 외 자료는 해당 자료의 조회 및 사용 권한을 검사한다. 신규 업무 연결에는 삭제된 대상과 다른 프로젝트의 업무 기록을 허용하지 않는다. 과거 승인 참조의 조회는 당시 원문을 유지하고 이후의 폐기·유효성 상실 상태와 구분한다.

동시 요청은 서버 트랜잭션과 대상 행 잠금 또는 저장 버전 비교로 제어한다. 중복 승인·번호 발급·최신 개정 전환·진행 중 종료 요청 생성은 검사와 저장을 분리하지 않는다. 저장 버전이 바뀐 요청은 충돌로 처리하고 이전 화면의 값으로 최신 데이터를 덮어쓰지 않는다. 상태 전환·서명·감사기록은 함께 확정하거나 함께 취소하며 감사 변경 필드를 임의로 생략하지 않는다.

버전별 질문·판정 규칙 정의(QIA Part 11·GxP 질문, FRA 위험 판정, 활동 선후행 판정 의미)는 별도 마스터 테이블에 두지 않고 버전 이름으로 식별하는 서버 배포 설정으로 관리한다. 같은 버전 이름에 다른 정의를 배포하지 않으며, 각 평가·문서·프로젝트에 복사한 원문(question_set_snapshot, rule_snapshot, evaluation_definition_snapshot, dependency_snapshot)을 감사 근거로 삼는다.

승인 상태를 가진 업무 개정은 상신(REVIEW) 이후 본문·하위 절차·구성·첨부를 잠근다. 상신 전 DRAFT의 저장은 같은 행을 갱신하고 변경 전후 값을 Audit Trail에 기록한다. 반려(REJECTED)와 취소(CANCELLED)는 해당 개정의 종결 상태이며 DRAFT로 되돌리지 않는다. 반려·취소 후의 수정과 승인 후의 변경은 같은 논리키의 새 개정(DRAFT)으로 처리하고, 종결된 개정과 그 Workflow·전자서명은 보존한다(인벤토리는 revision_number 증가이며 승인 후 변경은 REAPPROVAL_REQUIRED로 표시, 시험 수행 결과는 같은 attempt_no의 record_revision 증가). 화면에서는 이를 '수정'으로 표시할 수 있으나 DB에는 새 개정 행이 생성된다. 표시 버전(version)은 최종 승인 때만 올린다. 승인 전 개정은 다음 승인 예정 버전을 표시하고 승인 시 확정하며, 반려·취소된 개정과 그 뒤 다시 작성한 개정은 같은 표시 버전을 가지고 PK와 revision_number로 구분한다.

## 3. 테이블 목록

| No | Domain | 논리 테이블명 | 물리 테이블명 | PK | 주요 참조(FK) | GxP | Audit |
|---:|---|---|---|---|---|:---:|:---:|
| 1 | Organization | 조직/고객사 | [`organization`](#table-organization) | `organization_id` | - | High | Y |
| 2 | Security | 사용자 | [`app_user`](#table-app_user) | `user_id` | `organization_id` | High | Y |
| 3 | Security | 역할 | [`role`](#table-role) | `role_id` | - | High | Y |
| 4 | Security | 사용자 역할 | [`user_role`](#table-user_role) | `user_role_id` | `user_id, role_id, created_by, updated_by` | High | Y |
| 5 | Security | 사용자 그룹 | [`user_group`](#table-user_group) | `user_group_id` | `organization_id, created_by, updated_by` | High | Y |
| 6 | Security | 사용자 그룹 구성원 | [`user_group_member`](#table-user_group_member) | `user_group_member_id` | `user_group_id, user_id, created_by, updated_by` | High | Y |
| 7 | Security | 사용자 그룹 역할 | [`group_role`](#table-group_role) | `group_role_id` | `user_group_id, role_id, project_id, created_by, updated_by` | High | Y |
| 8 | Security | 메뉴·프로젝트 접근권한 | [`access_permission_grant`](#table-access_permission_grant) | `grant_id` | `user_id, user_group_id, project_id, created_by, updated_by` | High | Y |
| 9 | Security | 인벤토리 업무 역할 | [`inventory_role_grant`](#table-inventory_role_grant) | `grant_id` | `user_id, user_group_id, created_by, updated_by` | High | Y |
| 10 | Security | 전자서명 비밀번호 | [`user_signature_credential`](#table-user_signature_credential) | `credential_id` | `user_id, reset_requested_by, created_by, updated_by` | High | Y |
| 11 | Security | 로그인 세션 | [`login_session`](#table-login_session) | `session_id` | `user_id` | High | Y |
| 12 | Security | 메일 링크 토큰 | [`email_link_token`](#table-email_link_token) | `link_token_id` | `user_id, created_by` | High | Y |
| 13 | Security | SSO 로그인 진행 정보 | [`sso_login_request`](#table-sso_login_request) | `request_id` | `link_token_id` | High | N |
| 14 | Compliance | 전자서명 | [`electronic_signature`](#table-electronic_signature) | `signature_id` | `signer_id` | Critical | Y |
| 15 | Compliance | Audit Trail | [`audit_trail`](#table-audit_trail) | `audit_id` | `actor_id` | Critical | Y |
| 16 | File | 파일 자산 | [`file_asset`](#table-file_asset) | `file_id` | `uploader_id` | High | Y |
| 17 | File | 파일 악성코드 검사 작업 | [`file_scan_job`](#table-file_scan_job) | `scan_job_id` | `previous_scan_job_id, project_id, uploaded_by, requested_by, result_file_id` | High | Y |
| 18 | File | 증적 파일 연결 | [`evidence_link`](#table-evidence_link) | `evidence_link_id` | `project_id, file_id, created_by, updated_by` | High | Y |
| 19 | File | 파일 연결 예약 | [`file_link_request`](#table-file_link_request) | `link_request_id` | `project_id, file_id, evidence_link_id, created_by, updated_by` | High | Y |
| 20 | System | 시스템/장비 식별 정보 | [`system_asset`](#table-system_asset) | `system_id` | `organization_id` | High | Y |
| 21 | System | 시스템 인벤토리 개정 이력 | [`system_asset_revision`](#table-system_asset_revision) | `system_revision_id` | `system_id, processed_by, signature_id` | High | Y |
| 22 | Library | 라이브러리 항목 마스터 | [`library_item`](#table-library_item) | `library_id` | `category_id` | High | Y |
| 23 | Library | 검증 분류 | [`validation_category`](#table-validation_category) | `category_id` | `parent_category_id, created_by, updated_by` | High | Y |
| 24 | Validation | Validation 프로젝트 | [`validation_project`](#table-validation_project) | `project_id` | `system_id, created_by, updated_by, closure_requested_by, current_closure_request_id, current_system_baseline_id` | High | Y |
| 25 | Validation | 프로젝트 검증 대상 개정 | [`project_system_baseline`](#table-project_system_baseline) | `baseline_id` | `project_id, system_revision_id, adopted_by` | Critical | Y |
| 26 | Validation | 프로젝트 참여자 | [`project_member`](#table-project_member) | `project_member_id` | `project_id, user_id, role_id, created_by, updated_by` | High | Y |
| 27 | Validation | 밸리데이션 활동 마스터 | [`validation_activity`](#table-validation_activity) | `activity_id` | `created_by, updated_by` | High | Y |
| 28 | Validation | 프로젝트 수행 활동 | [`project_activity`](#table-project_activity) | `project_activity_id` | `project_id, activity_id, created_by, updated_by` | Critical | Y |
| 29 | Validation | 프로젝트 수행 조직 | [`project_party`](#table-project_party) | `party_id` | `project_id, created_by, updated_by` | High | Y |
| 30 | Validation | 단계별 역할 배분 | [`project_activity_assignment`](#table-project_activity_assignment) | `activity_assignment_id` | `project_activity_id, party_id, created_by, updated_by` | High | Y |
| 31 | Validation | 활동 선후행 조건 | [`activity_dependency`](#table-activity_dependency) | `activity_dependency_id` | `successor_activity_id, predecessor_activity_id, created_by, updated_by` | Critical | Y |
| 32 | Validation | 프로젝트 종료 요청 | [`project_closure_request`](#table-project_closure_request) | `closure_request_id` | `project_id, requested_by, workflow_instance_id, created_by, updated_by` | High | Y |
| 33 | VP | 검증 계획 | [`vp_plan`](#table-vp_plan) | `vp_id` | `project_id, workflow_instance_id, created_by, updated_by, disposal_workflow_id` | High | Y |
| 34 | VP | 검증 계획 목차 | [`vp_section`](#table-vp_section) | `vp_section_id` | `vp_id, created_by, updated_by` | High | Y |
| 35 | QIA | 품질 영향 평가 헤더 | [`qia_assessment`](#table-qia_assessment) | `qia_id` | `project_id, created_by, updated_by` | High | Y |
| 36 | QIA | QIA 모듈 상세 평가 | [`qia_module_item`](#table-qia_module_item) | `qia_module_item_id` | `qia_id, workflow_instance_id, created_by, updated_by, disposal_workflow_id` | High | Y |
| 37 | QIA | QIA 프로세스 평가 | [`qia_process`](#table-qia_process) | `qia_process_id` | `qia_module_item_id, created_by, updated_by` | High | Y |
| 38 | VA | 공급업체 감사 평가 | [`vendor_audit`](#table-vendor_audit) | `audit_id` | `project_id, auditor_user_id, workflow_instance_id, created_by, updated_by, disposal_workflow_id` | High | Y |
| 39 | URS | 사용자 요구사항 명세 | [`requirement`](#table-requirement) | `requirement_id` | `project_id, created_by, workflow_instance_id, updated_by, disposal_workflow_id, source_library_id` | High | Y |
| 40 | FDS | 기능 설계 명세서 | [`fds_spec`](#table-fds_spec) | `fds_id` | `project_id, created_by, updated_by, workflow_instance_id, disposal_workflow_id, file_id, uploaded_by` | High | Y |
| 41 | DDS | 상세 설계 명세서 | [`dds_spec`](#table-dds_spec) | `dds_id` | `project_id, created_by, updated_by, workflow_instance_id, disposal_workflow_id, file_id, uploaded_by` | High | Y |
| 42 | DQ | 설계 적격성 평가 | [`dq_assessment`](#table-dq_assessment) | `dq_id` | `project_id, created_by, updated_by` | High | Y |
| 43 | DQ | DQ 상세 평가 항목 | [`dq_item`](#table-dq_item) | `dq_item_id` | `dq_id, requirement_id, created_by, updated_by, fds_revision_id, dds_revision_id, executed_by, workflow_instance_id, disposal_workflow_id` | High | Y |
| 44 | FRA | 기능 위험평가 | [`fra_assessment`](#table-fra_assessment) | `fra_id` | `project_id, created_by, updated_by` | High | Y |
| 45 | FRA | FRA 위험 상세 항목 | [`fra_item`](#table-fra_item) | `fra_item_id` | `fra_id, requirement_id, created_by, updated_by, sop_clause_id, workflow_instance_id, disposal_workflow_id, source_library_id` | High | Y |
| 46 | IQ | 설치 적격성 평가 | [`iq_assessment`](#table-iq_assessment) | `iq_id` | `project_id, created_by, updated_by` | High | Y |
| 47 | IQ | IQ 상세 테스트 항목 | [`iq_item`](#table-iq_item) | `iq_item_id` | `iq_id, created_by, updated_by, source_library_id, protocol_workflow_id, disposal_workflow_id, disposal_signature_id, disposed_by` | High | Y |
| 48 | IQ | IQ 시험 절차 | [`iq_step`](#table-iq_step) | `step_id` | `iq_item_id, created_by, updated_by` | High | Y |
| 49 | IQ | IQ 시험 수행 | [`iq_execution`](#table-iq_execution) | `execution_id` | `iq_item_id, executed_by, execution_signature_id, abort_signature_id, result_workflow_id, created_by, updated_by, system_baseline_id` | High | Y |
| 50 | IQ | IQ 절차 수행 | [`iq_step_execution`](#table-iq_step_execution) | `step_execution_id` | `execution_id, step_id, confirmed_by, created_by, updated_by` | High | Y |
| 51 | OQ | 운전 적격성 평가 | [`oq_assessment`](#table-oq_assessment) | `oq_id` | `project_id, created_by, updated_by` | High | Y |
| 52 | OQ | OQ 상세 테스트 항목 | [`oq_item`](#table-oq_item) | `oq_item_id` | `oq_id, created_by, updated_by, source_library_id, protocol_workflow_id, disposal_workflow_id, disposal_signature_id, disposed_by` | High | Y |
| 53 | OQ | OQ 시험 절차 | [`oq_step`](#table-oq_step) | `step_id` | `oq_item_id, created_by, updated_by` | High | Y |
| 54 | OQ | OQ 시험 수행 | [`oq_execution`](#table-oq_execution) | `execution_id` | `oq_item_id, executed_by, execution_signature_id, abort_signature_id, result_workflow_id, created_by, updated_by, system_baseline_id` | High | Y |
| 55 | OQ | OQ 절차 수행 | [`oq_step_execution`](#table-oq_step_execution) | `step_execution_id` | `execution_id, step_id, confirmed_by, created_by, updated_by` | High | Y |
| 56 | PQ | 성능 적격성 평가 | [`pq_assessment`](#table-pq_assessment) | `pq_id` | `project_id, created_by, updated_by` | High | Y |
| 57 | PQ | PQ 상세 테스트 항목 | [`pq_item`](#table-pq_item) | `pq_item_id` | `pq_id, created_by, updated_by, source_library_id, protocol_workflow_id, disposal_workflow_id, disposal_signature_id, disposed_by` | High | Y |
| 58 | PQ | PQ 시험 절차 | [`pq_step`](#table-pq_step) | `step_id` | `pq_item_id, created_by, updated_by` | High | Y |
| 59 | PQ | PQ 시험 수행 | [`pq_execution`](#table-pq_execution) | `execution_id` | `pq_item_id, executed_by, execution_signature_id, abort_signature_id, result_workflow_id, created_by, updated_by, system_baseline_id` | High | Y |
| 60 | PQ | PQ 절차 수행 | [`pq_step_execution`](#table-pq_step_execution) | `step_execution_id` | `execution_id, step_id, confirmed_by, created_by, updated_by` | High | Y |
| 61 | VSR | 밸리데이션 종합 보고서 | [`vsr_assessment`](#table-vsr_assessment) | `vsr_id` | `project_id, created_by, updated_by, workflow_instance_id, approval_signature_id` | Critical | Y |
| 62 | VSR | VSR 활동 요약 항목 | [`vsr_item`](#table-vsr_item) | `vsr_item_id` | `vsr_id, created_by, updated_by, project_activity_id, document_revision_id` | Critical | Y |
| 63 | Workflow | Workflow 인스턴스 | [`workflow_instance`](#table-workflow_instance) | `workflow_instance_id` | `requested_by, created_by, updated_by, project_id, workflow_config_id` | Critical | Y |
| 64 | Workflow | Workflow 단계 | [`workflow_step`](#table-workflow_step) | `workflow_step_id` | `workflow_instance_id, created_by, updated_by` | Critical | Y |
| 65 | Workflow | 결재 단계 담당자 | [`workflow_step_assignee`](#table-workflow_step_assignee) | `assignment_id` | `workflow_step_id, assignee_id, substitute_user_id, created_by, updated_by` | Critical | Y |
| 66 | Workflow | 승인 처리 이력 | [`approval_action`](#table-approval_action) | `approval_action_id` | `workflow_step_id, workflow_step_assignee_id, actor_id, signature_id` | Critical | Y |
| 67 | Workflow | 프로젝트 결재선 설정 | [`project_workflow_config`](#table-project_workflow_config) | `config_id` | `project_id, project_activity_id, applied_signature_id, created_by, updated_by` | Critical | Y |
| 68 | Traceability | 공통 추적 관계 | [`traceability_link`](#table-traceability_link) | `traceability_link_id` | `project_id, created_by, updated_by` | Critical | Y |
| 69 | Deviation | 일탈 관리 | [`deviation`](#table-deviation) | `deviation_id` | `project_id, approved_by, created_by, updated_by, action_workflow_id, action_signature_id, completion_signature_id, closure_signature_id, current_action_round_id, current_completion_revision_id` | Critical | Y |
| 70 | Deviation | 일탈 조치 회차 | [`deviation_action_round`](#table-deviation_action_round) | `action_round_id` | `deviation_id, workflow_instance_id, signature_id, created_by, updated_by` | Critical | Y |
| 71 | Deviation | 일탈 종결 보고 개정 | [`deviation_completion_revision`](#table-deviation_completion_revision) | `completion_revision_id` | `deviation_id, action_round_id, workflow_instance_id, signature_id, created_by, updated_by` | Critical | Y |
| 72 | Document | 산출물 문서 | [`deliverable_document`](#table-deliverable_document) | `document_id` | `project_id, project_activity_id, created_by, updated_by` | Critical | Y |
| 73 | Document | 산출물 개정 | [`deliverable_revision`](#table-deliverable_revision) | `document_revision_id` | `document_id, workflow_instance_id, approved_by, file_id, created_by, updated_by, system_baseline_id` | Critical | Y |
| 74 | Document | 산출물 목차/본문 | [`deliverable_section`](#table-deliverable_section) | `section_id` | `document_revision_id, created_by, updated_by` | Critical | Y |
| 75 | Report | 리포트 생성 작업 | [`report_generation`](#table-report_generation) | `report_generation_id` | `project_id, requested_by, result_file_id, created_by, updated_by, document_revision_id, vp_id, deviation_id` | High | Y |
| 76 | AI | AI 생성 작업 | [`ai_generation_job`](#table-ai_generation_job) | `ai_job_id` | `project_id, requested_by, created_by, updated_by` | High | Y |
| 77 | AI | AI 생성 결과 | [`ai_generation_result`](#table-ai_generation_result) | `ai_result_id` | `ai_job_id, selected_by, created_by, updated_by` | High | Y |
| 78 | AI | AI 생성 결과 항목 | [`ai_result_item`](#table-ai_result_item) | `ai_result_item_id` | `ai_result_id, created_by, updated_by` | High | Y |
| 79 | AI | AI 전송 데이터 민감정보 검출 결과 | [`ai_sensitive_detection`](#table-ai_sensitive_detection) | `detection_id` | `ai_job_id, chat_message_id, created_by` | High | Y |
| 80 | AI | AI 감사대응 챗봇 대화 | [`ai_chat_session`](#table-ai_chat_session) | `chat_session_id` | `project_id, user_id, login_session_id, created_by, updated_by` | High | Y |
| 81 | AI | AI 감사대응 챗봇 메시지 | [`ai_chat_message`](#table-ai_chat_message) | `chat_message_id` | `chat_session_id, question_message_id, created_by` | High | Y |
| 82 | AI | AI 감사대응 챗봇 답변 근거 | [`ai_chat_citation`](#table-ai_chat_citation) | `chat_citation_id` | `chat_message_id, created_by` | High | Y |
| 83 | Regulation | 규정 근거 문서 | [`regulatory_source`](#table-regulatory_source) | `regulatory_source_id` | `file_id, verified_by, created_by, updated_by` | High | Y |
| 84 | Regulation | 규정 조항 | [`regulatory_clause`](#table-regulatory_clause) | `regulatory_clause_id` | `regulatory_source_id, created_by, updated_by` | High | Y |
| 85 | Regulation | 요구사항 규정 근거 | [`requirement_regulation`](#table-requirement_regulation) | `requirement_regulation_id` | `requirement_id, regulatory_clause_id, created_by, updated_by` | High | Y |
| 86 | Regulation | 라이브러리 규정 근거 | [`library_item_regulation`](#table-library_item_regulation) | `library_item_regulation_id` | `library_id, regulatory_clause_id, created_by, updated_by` | High | Y |
| 87 | Operation | 점검 모드 이력 | [`maintenance_window`](#table-maintenance_window) | `maintenance_window_id` | `created_by, started_by, ended_by` | High | Y |

## 4. 도메인별 바로가기

- **Organization**: [`organization`](#table-organization)
- **Security**: [`app_user`](#table-app_user), [`role`](#table-role), [`user_role`](#table-user_role), [`user_group`](#table-user_group), [`user_group_member`](#table-user_group_member), [`group_role`](#table-group_role), [`access_permission_grant`](#table-access_permission_grant), [`inventory_role_grant`](#table-inventory_role_grant), [`user_signature_credential`](#table-user_signature_credential), [`login_session`](#table-login_session), [`email_link_token`](#table-email_link_token), [`sso_login_request`](#table-sso_login_request)
- **Compliance**: [`electronic_signature`](#table-electronic_signature), [`audit_trail`](#table-audit_trail)
- **File**: [`file_asset`](#table-file_asset), [`file_scan_job`](#table-file_scan_job), [`evidence_link`](#table-evidence_link), [`file_link_request`](#table-file_link_request)
- **System**: [`system_asset`](#table-system_asset), [`system_asset_revision`](#table-system_asset_revision)
- **Library**: [`library_item`](#table-library_item), [`validation_category`](#table-validation_category)
- **Validation**: [`validation_project`](#table-validation_project), [`project_system_baseline`](#table-project_system_baseline), [`project_member`](#table-project_member), [`validation_activity`](#table-validation_activity), [`project_activity`](#table-project_activity), [`project_party`](#table-project_party), [`project_activity_assignment`](#table-project_activity_assignment), [`activity_dependency`](#table-activity_dependency), [`project_closure_request`](#table-project_closure_request)
- **VP**: [`vp_plan`](#table-vp_plan), [`vp_section`](#table-vp_section)
- **QIA**: [`qia_assessment`](#table-qia_assessment), [`qia_module_item`](#table-qia_module_item), [`qia_process`](#table-qia_process)
- **VA**: [`vendor_audit`](#table-vendor_audit)
- **URS**: [`requirement`](#table-requirement)
- **FDS**: [`fds_spec`](#table-fds_spec)
- **DDS**: [`dds_spec`](#table-dds_spec)
- **DQ**: [`dq_assessment`](#table-dq_assessment), [`dq_item`](#table-dq_item)
- **FRA**: [`fra_assessment`](#table-fra_assessment), [`fra_item`](#table-fra_item)
- **IQ**: [`iq_assessment`](#table-iq_assessment), [`iq_item`](#table-iq_item), [`iq_step`](#table-iq_step), [`iq_execution`](#table-iq_execution), [`iq_step_execution`](#table-iq_step_execution)
- **OQ**: [`oq_assessment`](#table-oq_assessment), [`oq_item`](#table-oq_item), [`oq_step`](#table-oq_step), [`oq_execution`](#table-oq_execution), [`oq_step_execution`](#table-oq_step_execution)
- **PQ**: [`pq_assessment`](#table-pq_assessment), [`pq_item`](#table-pq_item), [`pq_step`](#table-pq_step), [`pq_execution`](#table-pq_execution), [`pq_step_execution`](#table-pq_step_execution)
- **VSR**: [`vsr_assessment`](#table-vsr_assessment), [`vsr_item`](#table-vsr_item)
- **Workflow**: [`workflow_instance`](#table-workflow_instance), [`workflow_step`](#table-workflow_step), [`workflow_step_assignee`](#table-workflow_step_assignee), [`approval_action`](#table-approval_action), [`project_workflow_config`](#table-project_workflow_config)
- **Traceability**: [`traceability_link`](#table-traceability_link)
- **Deviation**: [`deviation`](#table-deviation), [`deviation_action_round`](#table-deviation_action_round), [`deviation_completion_revision`](#table-deviation_completion_revision)
- **Document**: [`deliverable_document`](#table-deliverable_document), [`deliverable_revision`](#table-deliverable_revision), [`deliverable_section`](#table-deliverable_section)
- **Report**: [`report_generation`](#table-report_generation)
- **AI**: [`ai_generation_job`](#table-ai_generation_job), [`ai_generation_result`](#table-ai_generation_result), [`ai_result_item`](#table-ai_result_item), [`ai_sensitive_detection`](#table-ai_sensitive_detection), [`ai_chat_session`](#table-ai_chat_session), [`ai_chat_message`](#table-ai_chat_message), [`ai_chat_citation`](#table-ai_chat_citation)
- **Regulation**: [`regulatory_source`](#table-regulatory_source), [`regulatory_clause`](#table-regulatory_clause), [`requirement_regulation`](#table-requirement_regulation), [`library_item_regulation`](#table-library_item_regulation)
- **Operation**: [`maintenance_window`](#table-maintenance_window)

---

# 5. 상세 테이블 및 컬럼 정의

## Organization

<a id="table-organization"></a>
### 1. 조직/고객사 (`organization`)

| 항목 | 정의 |
|---|---|
| 설명 | 고객사 또는 운영 조직 기본정보 |
| Primary Key | `organization_id` |
| 주요 참조(FK) | - |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 물리 삭제하지 않고 상태값(status)으로만 관리한다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1 | 조직 ID | `organization_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 조직 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 2 | 조직 코드 | `organization_code` | `varchar(50)` | N | N | - | Y | - | Y | Y | N | Y | 조직/회사 식별 코드 | `ORG-SAMPLE-01` |
| 3 | 조직명 | `organization_name` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 회사/사업장명 | `샘플 주식회사` |
| 4 | 조직 유형 | `organization_type` | `varchar(50)` | N | N | - | Y | `'HEADQUARTERS'` | N | N | N | Y | HEADQUARTERS=본사, PLANT=공장, LAB=연구소, OVERSEAS=해외법인, SYSTEM=시스템 전용 조직, VENDOR=개발사 운영 조직. SYSTEM은 SYSTEM 계정이 소속되는 내부 전용 조직으로 DB당 1건이며 화면의 조직 목록·선택지에서 제외한다. 화면 표시명은 코드별 한글 라벨로 매핑한다 | `HEADQUARTERS` |
| 5 | 상태 | `status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE \| INACTIVE | `ACTIVE` |
| 6 | AI 기능 사용 여부 | `ai_enabled` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | AI 관련 기능(ai_generation_job으로 처리하는 AI 기능)과 감사대응 봇을 한 번에 켜고 끄는 조직 단위 스위치. 기본값은 OFF(FALSE)이며 화면의 AI ON/OFF 스위치는 관리자 등급에게만 표시한다. FALSE이면 화면에서 AI 관련 기능 버튼을 표시하지 않고 서버에서 신규 AI 작업 생성과 봇 질의를 거부한다. SYSTEM 조직은 FALSE 고정 | `TRUE` |
| 7 | SSO 사용 여부 | `sso_enabled` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 조직의 로그인 방식. TRUE이면 소속 HUMAN 계정은 회사 IdP(SSO)로 로그인하고, FALSE이면 플랫폼 자체 비밀번호(LOCAL)로 로그인한다. 고객사마다 SSO 도입 여부가 다르므로 조직 단위로 지정한다. IdP 연결 정보(발급처·인증서·클라이언트 설정)는 이 표가 아닌 서버 설정에서 관리한다. SYSTEM 조직은 FALSE. 고객사 DB를 만들 때 정하고 운영 중에는 바꾸지 않는다(rule_organization_6) | `TRUE` |
| 8 | 설명 | `description` | `text` | N | N | - | N | - | N | N | N | Y | 조직 설명 | `기업 IT 및 데이터 운영 조직` |
| 9 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-01T00:00:00Z` |
| 10 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T16:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_organization_1` | CHECK | `status` | CHECK (status IN ('ACTIVE','INACTIVE')) |
| `ck_organization_2` | CHECK | `organization_type` | CHECK (organization_type IN ('HEADQUARTERS','PLANT','LAB','OVERSEAS','SYSTEM','VENDOR')) |
| `ck_organization_3` | CHECK | `organization_type, ai_enabled` | CHECK (organization_type <> 'SYSTEM' OR ai_enabled = FALSE) |
| `rule_organization_4` | 업무 검증 | `organization_type` | organization_type='SYSTEM'인 조직은 DB당 1건이며 account_type=SYSTEM 계정만 소속된다. 프로젝트·시스템 자산·사용자 그룹을 소유할 수 없고 화면의 조직 목록·선택지·보고서에 표시하지 않는다. 삭제하지 않으며 비활성(INACTIVE) 상태도 DB당 1건에 포함한다(uq_organization_system_vendor). 다시 사용할 때는 새로 만들지 않고 같은 행을 다시 활성화한다. |
| `rule_organization_5` | 업무 검증 | `ai_enabled` | ai_enabled 변경은 관리자 등급(SYSTEM_ADMIN 또는 해당 조직 ADMIN)만 수행하며 변경 전후 값을 Audit Trail(menu_code=ACCOUNTS)에 기록한다. |
| `rule_organization_6` | 업무 검증 | `sso_enabled` | sso_enabled는 고객사 DB를 만들 때 조직과 함께 확정하며 운영 중에는 바꾸지 않는다. sso_enabled를 바꾸는 기능과 소속 계정의 로그인 방식을 일괄 전환하는 기능은 두지 않는다. |
| `ck_organization_7` | CHECK | `organization_type, sso_enabled` | CHECK (organization_type <> 'SYSTEM' OR sso_enabled = FALSE) |
| `rule_organization_8` | 업무 검증 | `organization_type` | organization_type='VENDOR'인 조직은 DB당 1건이며 개발사 운영 인력(permission_level=SYSTEM_ADMIN)만 소속된다. 프로젝트·시스템 자산·사용자 그룹을 소유할 수 없고 고객사 화면의 조직 목록·선택지·통계에서 제외한다. sso_enabled는 개발사 IdP 사용 여부에 따라 지정한다. 삭제하지 않으며 비활성(INACTIVE) 상태도 DB당 1건에 포함한다(uq_organization_system_vendor). 다시 사용할 때는 새로 만들지 않고 같은 행을 다시 활성화한다. |
| `uq_organization_system_vendor` | UNIQUE | `organization_type` | UNIQUE (organization_type) WHERE organization_type IN ('SYSTEM','VENDOR') |

#### 업무 규칙

사용자·그룹·시스템의 소속 조직을 관리한다.

ai_enabled는 조직 단위 AI 사용 정책이며 새 조직은 FALSE(OFF)로 시작한다. TRUE이면 AI 관련 기능(ai_generation_job)과 감사대응 봇을 모두 사용할 수 있고, FALSE이면 모두 함께 차단하며 화면에서 AI 관련 기능 버튼을 표시하지 않는다. 기능별 개별 스위치는 두지 않는다. FALSE로 전환한 뒤에는 새 AI 작업을 생성하지 않으며, 전환 시점에 이미 PENDING/PROCESSING인 작업은 완료까지 허용한다. 감사대응 봇은 전환 후 다음 요청에서 진행 중 대화를 AI_DISABLED로 종료하며, 이미 처리 중인 답변은 완료까지 허용한다(rule_ai_chat_session_1, rule_ai_chat_message_4).

SYSTEM 조직은 배치·자동 처리용 SYSTEM 계정의 소속을 나타내기 위한 내부 조직이다. 업무 데이터의 소유 주체가 아니며 고객사 화면과 통계에서 제외한다.

VENDOR 조직은 개발사 운영 인력(SYSTEM_ADMIN)이 소속되는 조직이다. 고객사 조직과 분리하여 고객사 IdP 장애와 무관하게 개발사 IdP(SSO) 또는 비상 접근(LOCAL)으로 접속한다. 업무 데이터의 소유 주체가 아니며 고객사 화면과 통계에서 제외한다.

sso_enabled는 조직의 로그인 방식을 정한다. TRUE인 조직의 사람 계정은 SSO로만 로그인하며 IdP 장애 대비 비상 접근 계정만 예외로 LOCAL을 쓴다. FALSE인 조직의 사람 계정은 모두 LOCAL로 로그인한다. 전자서명은 두 방식 모두 user_signature_credential의 서명 전용 비밀번호로 재인증한다.

[↑ 맨 위로](#top)

---

## Security

<a id="table-app_user"></a>
### 2. 사용자 (`app_user`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자 계정 및 기본 프로필 정보 |
| Primary Key | `user_id` |
| 주요 참조(FK) | `organization_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 물리 삭제하지 않고 상태값(status)으로만 관리한다. 예외: 최초 진입 전(INVITED) 계정의 초대를 취소하면 계정 행을 삭제한다(rule_app_user_13) |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 11 | 사용자 ID | `user_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 사용자 계정 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 12 | 조직 ID | `organization_id` | `uuid` | N | Y | `organization.organization_id` | Y | - | N | Y | N | Y | organization.organization_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 13 | 비밀번호 해시 | `password_hash` | `varchar(255)` | N | N | - | N | - | N | N | Y | N | 플랫폼 자체 로그인(auth_provider=LOCAL) 비밀번호 검증용 해시값. auth_provider=LOCAL 계정(SSO 미사용 조직의 사용자, SSO 사용 조직의 비상 접근 계정)에서 필수이며(초대 대기 상태에서는 초대 링크로 최초 진입해 설정하기 전까지 NULL, ck_app_user_6) SSO 계정과 SYSTEM 계정은 NULL을 유지한다. 전자서명 재인증에는 사용하지 않는다(서명 비밀번호는 user_signature_credential). 응답·일반 내보내기·감사로그에 해시 원문을 포함하지 않는다. Audit=N을 유지한다. | `[REDACTED_PASSWORD_HASH]` |
| 14 | 직전 비밀번호 해시 | `previous_password_hash` | `varchar(255)` | N | N | - | N | - | N | N | Y | N | 직전 로그인 비밀번호(password_hash)의 해시값. LOCAL 계정이 비밀번호를 변경·재설정할 때 직전 비밀번호와 같은 값을 거부하는 데 사용한다(요구사항 1.3). SSO·SYSTEM 계정은 NULL. 응답·일반 내보내기·감사로그에 포함하지 않으며 Audit=N을 유지한다. | `[REDACTED_PASSWORD_HASH]` |
| 15 | 사용자 실명 | `full_name` | `varchar(100)` | N | N | - | N | - | N | Y | Y | Y | 사용자 이름. 초대 대기(INVITED) 상태에서는 NULL일 수 있으며, LOCAL 계정은 초대 링크로 최초 진입할 때 본인이 입력하고 SSO 계정은 IdP 정보로 채운다. INVITED가 아니면 필수(ck_app_user_full_name) | `홍길동` |
| 16 | 이메일 | `email` | `varchar(254)` | N | N | - | Y | - | Y | Y | Y | Y | 계정 초대·로그인에 사용하는 이메일. 앞뒤 공백 제거·소문자로 정규화한 값으로 저장한다. 화면의 계정 값이며 별도 로그인 ID를 두지 않는다. | `user@example.com` |
| 17 | 인증 방식 | `auth_provider` | `varchar(20)` | N | N | - | Y | - | N | Y | N | Y | 이 계정이 로그인하는 방식. SSO=회사 IdP가 본인 확인, LOCAL=플랫폼이 보관한 password_hash로 로그인. 서버가 소속 조직의 sso_enabled에 따라 지정한다: SSO 사용 조직은 SSO(예외: IdP 장애 대비 비상 접근용 SYSTEM_ADMIN 계정만 LOCAL), SSO 미사용 조직은 LOCAL. SYSTEM 계정은 로그인하지 않으므로 값과 무관 | `SSO` |
| 18 | SSO 식별자 | `sso_subject` | `varchar(255)` | N | N | - | N | - | N | Y | Y | Y | IdP가 발급한 사용자 식별자. OIDC는 ID 토큰의 sub, Microsoft Entra ID는 oid(Entra의 sub는 앱마다 달라 앱을 다시 등록하면 바뀌지만 oid는 같은 테넌트 안에서 유지됨), SAML은 NameID를 쓴다. 계정을 연결한 뒤에는 어느 값을 쓸지 바꾸지 않는다. 발급처(sso_issuer) 안에서만 유일하므로 (sso_issuer, sso_subject) 조합으로 계정을 매칭하며 이메일은 보조 확인에만 사용한다. auth_provider=SSO인 HUMAN 계정에서 필수(초대 대기 상태에서는 첫 SSO 로그인 전까지 NULL), LOCAL·SYSTEM 계정은 NULL | `[REDACTED_SSO_SUBJECT]` |
| 19 | SSO 발급처 | `sso_issuer` | `varchar(255)` | N | N | - | N | - | N | Y | N | Y | sso_subject를 발급한 IdP의 식별자(OIDC issuer URL / SAML entityID). 같은 고객사 안에서도 법인·사업장별로 다른 IdP를 쓸 수 있으므로 sso_subject와 함께 저장하여 계정을 구분한다. auth_provider=SSO인 HUMAN 계정에서 필수(초대 대기 상태에서는 첫 SSO 로그인 전까지 NULL), LOCAL·SYSTEM 계정은 NULL | `https://login.example.com/tenant-sample` |
| 20 | 계정 유형 | `account_type` | `varchar(20)` | N | N | - | Y | `'HUMAN'` | N | Y | N | Y | HUMAN=사람 사용자, SYSTEM=배치·자동 처리의 수행 주체 계정. SYSTEM은 DB당 1개이며 로그인·전자서명·결재 담당 배정에 사용하지 않고 시드·배치 처리의 created_by/updated_by/requested_by 등 FK 값으로만 사용한다 | `HUMAN` |
| 21 | 관리 권한등급 | `permission_level` | `varchar(20)` | N | N | - | Y | `'USER'` | N | N | N | Y | SYSTEM_ADMIN=개발사 관리자(전체 고객사·조직·운영 설정 관리), ADMIN=고객사 관리자(자기 조직의 계정·권한·설정 관리, 종전 GLOBAL_ADMIN), USER=일반 사용자. 종전 PROJECT_ADMIN은 화면에 해당 개념이 없어 삭제하며 프로젝트 단위 역할은 project_member로 관리한다. 작성자·검토자 등의 업무 역할(role)과 구분하며 관리자 등급은 role에 두지 않는다 | `USER` |
| 22 | 모든 프로젝트 권한 | `all_projects_access` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 모든 프로젝트 권한 기본 부여 여부. 계정 생성 때 초대하는 사용자가 지정한다(rule_app_user_13). TRUE이면 이후 생성되는 프로젝트마다 이 계정의 access_permission_grant(scope_type=PROJECT) 행을 자동으로 만든다(rule_app_user_14). SYSTEM 계정은 FALSE(ck_app_user_all_projects) | `FALSE` |
| 23 | 부서명 | `department_name` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 소속 부서명. LOCAL 계정은 초대 링크로 최초 진입할 때 본인이 입력하고, SSO 계정은 관리자 등급이 계정 수정에서 입력한다(rule_app_user_13) | `정보전략팀` |
| 24 | 직급/직책 | `position_title` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 직급 정보 | `선임` |
| 25 | 계정 상태 | `status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE \| INACTIVE \| LOCKED \| INVITED. INVITED=초대 후 계정 설정 전(rule_app_user_13) | `ACTIVE` |
| 26 | 최종 로그인 시각 | `last_login_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 최종 시스템 접속 타임스탬프 | `2026-08-26T16:00:00Z` |
| 27 | 로그인 연속 실패 횟수 | `failed_login_count` | `integer` | N | N | - | Y | `0` | N | N | N | Y | LOCAL 로그인 비밀번호 연속 실패 횟수. 성공 시 0으로 초기화하고 5회 연속 실패하면 status=LOCKED로 전환한다(요구사항 1.3). 시간이 지나도 자동으로 해제하지 않으며, 메일 링크로 로그인 비밀번호를 재설정하면 0으로 초기화한다(rule_email_link_token_6). SSO 계정은 IdP가 실패를 관리하므로 사용하지 않는다 | `0` |
| 28 | 비밀번호 변경일 | `password_changed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 로그인 비밀번호(password_hash) 마지막 변경 시각. LOCAL 계정에서만 사용하며 SSO·SYSTEM 계정은 NULL. 서명 비밀번호 변경 시각은 user_signature_credential.changed_at | `2026-08-01T09:00:00Z` |
| 29 | 비밀번호 변경 필요 | `password_change_required` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | LOCAL 계정이 임시 비밀번호 상태인지 여부. 초대와 로그인 비밀번호 재설정은 모두 임시 비밀번호 없이 본인이 메일 링크로 비밀번호를 정하므로(rule_app_user_13, rule_email_link_token_6) 현재 TRUE로 바꾸는 절차가 없으며, 메일 링크로 재설정하면 FALSE로 바꾼다. TRUE이면 로그인 후 계정 설정(로그인 비밀번호 변경) 화면만 사용할 수 있다. SSO·SYSTEM 계정은 FALSE | `FALSE` |
| 30 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-01T00:00:00Z` |
| 31 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T16:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_app_user_1` | 업무 검증 | `email` | 이메일은 앞뒤 공백 제거·소문자로 정규화한 값으로 저장하고(ck_app_user_email) 정규화 값 기준으로 중복을 허용하지 않는다(email UQ). |
| `ck_app_user_2` | CHECK | `permission_level` | CHECK (permission_level IN ('SYSTEM_ADMIN','ADMIN','USER')) |
| `ck_app_user_3` | CHECK | `status` | CHECK (status IN ('ACTIVE','INACTIVE','LOCKED','INVITED')) |
| `ck_app_user_4` | CHECK | `auth_provider` | CHECK (auth_provider IN ('SSO','LOCAL')) |
| `ck_app_user_5` | CHECK | `account_type` | CHECK (account_type IN ('HUMAN','SYSTEM')) |
| `ck_app_user_6` | CHECK | `account_type, auth_provider, sso_issuer, sso_subject, password_hash, status` | CHECK ((account_type='SYSTEM' AND password_hash IS NULL AND sso_issuer IS NULL AND sso_subject IS NULL) OR (account_type='HUMAN' AND auth_provider='SSO' AND password_hash IS NULL AND ((sso_issuer IS NOT NULL AND sso_subject IS NOT NULL) OR (status='INVITED' AND sso_issuer IS NULL AND sso_subject IS NULL))) OR (account_type='HUMAN' AND auth_provider='LOCAL' AND (password_hash IS NOT NULL OR status='INVITED') AND sso_issuer IS NULL AND sso_subject IS NULL)) |
| `uq_app_user_7` | UNIQUE | `sso_issuer, sso_subject` | UNIQUE (sso_issuer, sso_subject) WHERE sso_subject IS NOT NULL |
| `rule_app_user_8` | 업무 검증 | `auth_provider, organization_id, permission_level` | HUMAN 계정의 auth_provider는 소속 조직의 sso_enabled와 일치해야 한다(TRUE면 SSO, FALSE면 LOCAL). 예외로 sso_enabled=TRUE 조직에서는 permission_level=SYSTEM_ADMIN인 비상 접근 계정에 한해 LOCAL을 허용한다. |
| `rule_app_user_9` | 업무 검증 | `account_type` | account_type=SYSTEM 계정은 DB당 1개이며 organization_type=SYSTEM 조직에 소속된다. permission_level=USER, status=ACTIVE를 유지하고 로그인·전자서명·결재 담당 배정·user_signature_credential 생성 대상에서 제외한다. 삭제·비활성화하지 않는다. DB당 1개는 uq_app_user_system_account로 강제한다. |
| `uq_app_user_system_account` | UNIQUE | `account_type` | UNIQUE (account_type) WHERE account_type = 'SYSTEM' |
| `rule_app_user_10` | 업무 검증 | `permission_level` | SYSTEM_ADMIN은 개발사 운영 인력에게만 부여하고 고객사 관리자는 ADMIN을 사용한다. SYSTEM_ADMIN 계정은 organization_type=VENDOR 조직에만 소속되며 VENDOR 조직의 HUMAN 계정은 모두 SYSTEM_ADMIN이다. 관리자 등급도 전자서명 본인 확인·담당 배정·작성/검토/승인자 분리 규칙을 우회하지 않는다. |
| `rule_app_user_11` | 업무 검증 | `auth_provider` | 비상 접근 계정(sso_enabled=TRUE 조직의 LOCAL 계정)은 전자서명과 결재 담당 배정에 사용할 수 없으며 로그인·사용 내역을 Audit Trail에 기록한다. 허용 개수와 보관·사용 절차는 운영 정책(SOP)으로 정한다(결정 대기). SSO 미사용 조직의 LOCAL 계정은 일반 사용자로서 서명·결재할 수 있다. |
| `rule_app_user_12` | 업무 검증 | `password_hash, previous_password_hash, status, failed_login_count` | LOCAL 계정은 로그인 비밀번호를 5회 연속 실패하면 status=LOCKED로 전환하고, 시간이 지나도 자동으로 해제하지 않으며, 로그인 비밀번호 재설정 메일 링크(rule_email_link_token_6, 본인 요청 또는 관리자 발송)로 새 비밀번호를 설정해야 해제된다. 비밀번호를 변경·재설정할 때 직전 비밀번호(previous_password_hash)와 같은 값은 허용하지 않는다(요구사항 1.3). 비밀번호는 10자 이상이며 영문·숫자·특수문자를 각 1자 이상 포함하고, password_changed_at 기준 180일이 지나면 변경해야 한다(요구사항 1.3). 길이·조합·만료 일수는 운영 설정값으로 관리한다. 연속 실패는 failed_login_count로 세며, 잠그면 ACCOUNT_LOCKED를, 비밀번호를 변경하면 PASSWORD_CHANGE를 Audit Trail에 기록한다. |
| `ck_app_user_failed_login` | CHECK | `failed_login_count` | CHECK (failed_login_count >= 0) |
| `ck_app_user_previous_password` | CHECK | `auth_provider, previous_password_hash` | CHECK (previous_password_hash IS NULL OR auth_provider = 'LOCAL') |
| `ck_app_user_email` | CHECK | `email` | CHECK (email = lower(trim(email))) |
| `ck_app_user_full_name` | CHECK | `status, full_name` | CHECK (status = 'INVITED' OR full_name IS NOT NULL) |
| `ck_app_user_password_change` | CHECK | `auth_provider, password_change_required` | CHECK (password_change_required = FALSE OR auth_provider = 'LOCAL') |
| `rule_app_user_13` | 업무 검증 | `status, full_name, department_name, sso_issuer, sso_subject, password_hash` | 계정 초대는 계정 및 권한(ACCOUNTS) 메뉴 편집 권한이 있는 사용자가 이메일·관리 권한등급·역할을 지정해 여러 명을 한 번에 할 수 있으며, SYSTEM_ADMIN·ADMIN은 등급으로 이 권한을 가진다. 초대하면 status=INVITED인 계정 행을 만들고 선택한 역할(VIEWER 포함, rule_user_role_2)과 선택한 관리 권한등급을 즉시 부여한다. 초대할 수 있는 등급은 초대하는 사용자의 등급으로 정한다. 시스템 관리자(SYSTEM_ADMIN)는 시스템 관리자와 고객사 어드민(ADMIN)을, 고객사 어드민(ADMIN)은 고객사 어드민과 일반 사용자(USER)를, ACCOUNTS 메뉴 편집 권한이 있는 일반 사용자(USER)는 일반 사용자만 초대한다. SYSTEM_ADMIN은 개발사(VENDOR) 조직에, 그 밖의 계정은 고객사 조직에 소속된다(rule_app_user_10). 초대 메일에는 비밀번호를 넣지 않고 초대 링크(email_link_token, purpose=INVITATION)를 보내며, 링크는 7일(운영 설정값) 동안 유효하고 재발송하면 이전 링크는 무효가 된다. SSO 사용 조직의 계정은 링크로 진입해 SSO 로그인했을 때 IdP가 확인한 이메일이 초대한 이메일과 일치하면 sso_issuer·sso_subject를 저장하고 이름을 IdP 정보로 채운 뒤 ACTIVE로 전환한다. 소속은 관리자 등급이 계정 수정에서 입력한다. SSO 미사용 조직의 계정은 링크로 최초 진입해 이름·소속 입력과 로그인 비밀번호 설정을 마치면 ACTIVE로 전환한다. 전자서명 비밀번호는 최초 진입 때 설정하거나 나중에 설정할 수 있다. INVITED 계정은 결재 담당 배정과 전자서명에 사용할 수 없다. 초대할 수 있는 사용자는 자기가 관리할 수 있는 등급(SYSTEM_ADMIN은 모든 등급, ADMIN은 SYSTEM_ADMIN을 뺀 등급, USER는 USER)의 최초 진입 전(INVITED) 계정에 초대 메일을 재발송하거나 초대를 취소할 수 있으며, 한 번이라도 진입한 계정은 초대를 취소할 수 없다(계정은 삭제하지 않고 상태값으로 관리한다). 초대(CREATE, 대상 app_user)·재발송(CREATE, 대상 email_link_token)·초대 취소(DELETE, 대상 app_user)는 Audit Trail(menu_code=ACCOUNTS)에 기록한다. 초대를 취소하면 계정 행과 그 계정의 초대 링크(email_link_token)·업무 역할(user_role)·접근권한(access_permission_grant)·인벤토리 업무 역할(inventory_role_grant)·그룹 소속(user_group_member) 행을 같은 트랜잭션에서 삭제하고, Audit Trail의 DELETE 한 건에 사유 "초대 취소"와 이전 값(이메일·조직·관리 권한등급·역할·로그인 방식·상태와 삭제한 행 건수)을 남긴다. 함께 삭제한 역할·권한 행은 행별 PERMISSION_CHANGE로 따로 남기지 않는다. 다른 데이터가 이 계정을 참조하면 삭제하지 않고 전체를 되돌린다. 같은 이메일을 다시 초대하면 새 계정 행으로 만든다. |
| `ck_app_user_all_projects` | CHECK | `account_type, all_projects_access` | CHECK (all_projects_access = FALSE OR account_type = 'HUMAN') |
| `rule_app_user_14` | 업무 검증 | `all_projects_access` | all_projects_access=TRUE인 계정에는 프로젝트를 생성할 때 그 프로젝트의 access_permission_grant(scope_type=PROJECT, 개인) 행을 같은 트랜잭션에서 함께 만든다. 관리자는 프로젝트별로 그 행을 is_active=FALSE로 바꿔 권한을 제거할 수 있으며, 제거한 프로젝트에는 다시 자동 부여하지 않는다. 자동으로 만드는 행의 권한(조회·편집·폐기)과 계정 생성 시점에 이미 있는 프로젝트에도 행을 만드는지는 결정 대기. |

#### 업무 규칙

복수 업무 역할은 user_role, 복수 소속 그룹은 user_group_member에서 관리한다. 화면의 활성/비활성은 ACTIVE/INACTIVE에 대응한다. 계정 잠금 상태, 비밀번호 정보 및 접속 시각을 관리한다.

로그인 방식은 소속 조직의 sso_enabled로 정한다. SSO 사용 조직의 HUMAN 계정은 auth_provider=SSO이며 IdP 인증 결과의 (발급처, 식별자)를 (sso_issuer, sso_subject)와 대조하여 계정을 매칭한다. 플랫폼은 SSO 계정의 로그인 비밀번호를 보유하지 않으며 password_hash는 NULL을 유지한다. SSO 미사용 조직의 HUMAN 계정은 auth_provider=LOCAL이며 이메일과 password_hash로 로그인한다. 화면 표시·초대 식별자는 이메일이고 SSO 매칭에서 이메일은 보조 확인에만 사용한다. 매칭되는 계정이 없거나, 비밀번호가 일치하지 않거나, 계정이 INACTIVE·LOCKED이거나 SYSTEM 계정이면 로그인을 거부하고 audit_trail에 LOGIN_FAILED로 기록한다.

SSO 사용 조직에서 auth_provider=LOCAL은 IdP 장애 등 비상 접근(break-glass)을 위한 SYSTEM_ADMIN 계정에만 허용한다. 비상 접근 계정은 password_hash로 로그인하며 전자서명·결재 담당 배정에 사용할 수 없고, 모든 로그인·사용 내역을 Audit Trail에 남긴다. 평상시에는 사용하지 않으며 존재 여부를 주기적으로 점검한다. SSO 미사용 조직의 LOCAL 계정은 비상 접근 계정이 아니며 일반 업무·서명에 사용한다.

전자서명 재인증은 로그인 방식과 무관하게 user_signature_credential의 서명 전용 비밀번호를 사용한다. 서명 비밀번호는 로그인 비밀번호와 별도로 관리하며, 같은 값이어도 제한하지 않는다.

account_type=SYSTEM은 배치·자동 처리의 수행 주체를 나타내는 계정이다. DB당 1개만 두고 SYSTEM 조직에 소속시키며, 시드·배치 처리의 created_by/updated_by/requested_by 등 FK 값으로 사용한다. Audit Trail에는 actor_type=SYSTEM 또는 BATCH와 함께 이 계정의 user_id를 actor_id로 기록한다.

관리 권한등급(SYSTEM_ADMIN=개발사 관리자, ADMIN=고객사 관리자, USER=일반 사용자)과 메뉴·프로젝트별 접근권한은 별도로 관리한다. 관리자 등급은 role 테이블이 아니라 permission_level에서만 관리한다.

[↑ 맨 위로](#top)

---

<a id="table-role"></a>
### 3. 역할 (`role`)

| 항목 | 정의 |
|---|---|
| 설명 | 작성자·검토자·승인자 등 권한 역할 마스터 |
| Primary Key | `role_id` |
| 주요 참조(FK) | - |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 32 | 역할 ID | `role_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 역할/권한 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 33 | 역할 코드 | `role_code` | `varchar(50)` | N | N | - | Y | - | Y | Y | N | Y | AUTHOR=작성자, REVIEWER=검토자, APPROVER=승인자, VIEWER=뷰어. 관리자 등급(SYSTEM_ADMIN/ADMIN)은 업무 역할이 아니므로 role에 두지 않고 app_user.permission_level에서 관리한다 | `AUTHOR` |
| 34 | 역할명 | `role_name` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 계정 화면의 업무 역할 표시명. 사용자 1명에게 여러 역할을 부여할 수 있다. | `작성자` |
| 35 | 설명 | `description` | `text` | N | N | - | N | - | N | N | N | Y | 역할 상세 권한 범위 설명 | `업무 항목 작성 및 상신 권한` |
| 36 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_role_1` | CHECK | `role_code` | CHECK (role_code IN ('AUTHOR','REVIEWER','APPROVER','VIEWER')) |

#### 업무 규칙

메뉴/프로젝트 조회·편집·폐기는 access_permission_grant, 인벤토리 업무 역할은 inventory_role_grant에 저장한다.

[↑ 맨 위로](#top)

---

<a id="table-user_role"></a>
### 4. 사용자 역할 (`user_role`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자-역할 매핑 정보 |
| Primary Key | `user_role_id` |
| 주요 참조(FK) | `user_id, role_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 예외: 초대를 취소한 INVITED 계정의 행은 삭제한다(rule_app_user_13) |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 37 | 매핑 ID | `user_role_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 사용자-역할 매핑 고유 식별자. 활성(is_active=TRUE) 행에 (user_id, role_id) 중복을 허용하지 않는다. 역할 회수는 is_active=FALSE로 처리하며 행을 삭제하지 않는다(예외: 초대 취소, rule_app_user_13). | `00000000-0000-0000-0000-000000000001` |
| 38 | 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 39 | 역할 ID | `role_id` | `uuid` | N | Y | `role.role_id` | Y | - | N | Y | N | Y | role.role_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 40 | 활성 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 역할 부여 활성 여부. 역할 회수 시 FALSE로 변경하며 행을 삭제하지 않는다(예외: 초대 취소, rule_app_user_13) | `TRUE` |
| 41 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-01T00:00:00Z` |
| 42 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 역할을 부여한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 43 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-01T00:00:00Z` |
| 44 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 역할 부여를 최종 수정하거나 회수한 사용자 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_user_role_1` | UNIQUE | `user_id, role_id, is_active` | UNIQUE (user_id, role_id) WHERE is_active=TRUE |
| `rule_user_role_2` | 업무 검증 | `user_id, role_id, is_active` | account_type=HUMAN 계정은 VIEWER 역할을 항상 활성 상태로 가진다. 계정을 만들 때(초대 포함) VIEWER를 함께 부여하고, 다른 역할을 선택해도 VIEWER는 자동으로 포함되며 회수(is_active=FALSE)할 수 없다. |

[↑ 맨 위로](#top)

---

<a id="table-user_group"></a>
### 5. 사용자 그룹 (`user_group`)

| 항목 | 정의 |
|---|---|
| 설명 | 조직별 사용자 그룹의 기본정보 및 활성 상태 관리 |
| Primary Key | `user_group_id` |
| 주요 참조(FK) | `organization_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 45 | 사용자 그룹 ID | `user_group_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 사용자 그룹 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 46 | 조직 ID | `organization_id` | `uuid` | N | Y | `organization.organization_id` | Y | - | N | Y | N | Y | 사용자 그룹이 소속된 조직 | `00000000-0000-0000-0000-000000000001` |
| 47 | 그룹 코드 | `group_code` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 조직 내 사용자 그룹 식별 코드. deleted_at IS NULL이고 is_active가 TRUE인 행에 (organization_id, group_code) 중복을 허용하지 않는다. | `QA_REVIEWER_GROUP` |
| 48 | 그룹명 | `group_name` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 사용자에게 표시되는 그룹명 | `QA 검토자 그룹` |
| 49 | 그룹 설명 | `description` | `text` | N | N | - | N | - | N | N | N | Y | 그룹의 목적과 권한 범위 설명 | `Validation 문서 QA 검토 담당자 그룹` |
| 50 | 사용 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 사용자 그룹 활성 여부 | `TRUE` |
| 51 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 사용자 그룹 생성 시각(UTC) | `2026-09-14T09:00:00Z` |
| 52 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 사용자 그룹을 생성한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 53 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 사용자 그룹 최종 수정 시각(UTC) | `2026-09-14T09:00:00Z` |
| 54 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 사용자 그룹을 최종 수정한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 55 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 사용자 그룹 소프트 삭제 시각 | `2026-09-15T09:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_user_group_1` | UNIQUE | `organization_id, group_code, deleted_at, is_active` | UNIQUE (organization_id, group_code) WHERE deleted_at IS NULL AND is_active=TRUE |

[↑ 맨 위로](#top)

---

<a id="table-user_group_member"></a>
### 6. 사용자 그룹 구성원 (`user_group_member`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자와 사용자 그룹 간 N:M 관계 및 그룹 참여 상태·기간 관리 |
| Primary Key | `user_group_member_id` |
| 주요 참조(FK) | `user_group_id, user_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 예외: 초대를 취소한 INVITED 계정의 행은 삭제한다(rule_app_user_13) |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 56 | 그룹 구성원 ID | `user_group_member_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 사용자 그룹 구성원 매핑 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 57 | 사용자 그룹 ID | `user_group_id` | `uuid` | N | Y | `user_group.user_group_id` | Y | - | N | Y | N | Y | 구성원이 소속된 사용자 그룹 | `00000000-0000-0000-0000-000000000001` |
| 58 | 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 그룹에 포함되는 사용자. deleted_at IS NULL이고 member_status가 ACTIVE인 행에 (user_group_id, user_id) 중복을 허용하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 59 | 구성원 상태 | `member_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | Y | N | Y | 그룹 구성원 상태. ACTIVE, INACTIVE, WITHDRAWN | `ACTIVE` |
| 60 | 참여 시작 시각 | `joined_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 사용자가 그룹에 포함된 시각 | `2026-09-14T09:00:00Z` |
| 61 | 참여 종료 시각 | `left_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 사용자의 그룹 참여가 종료된 시각. 현재 구성원이면 NULL | `2026-09-15T09:00:00Z` |
| 62 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 그룹 구성원 매핑 생성 시각(UTC) | `2026-09-14T09:00:00Z` |
| 63 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 그룹 구성원을 등록한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 64 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 그룹 구성원 매핑 최종 수정 시각(UTC) | `2026-09-14T09:00:00Z` |
| 65 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 그룹 구성원 매핑을 최종 수정한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 66 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 그룹 구성원 매핑 소프트 삭제 시각 | `2026-09-15T09:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_user_group_member_1` | UNIQUE | `user_group_id, user_id, deleted_at, member_status` | UNIQUE (user_group_id, user_id) WHERE deleted_at IS NULL AND member_status='ACTIVE' |
| `ck_user_group_member_status` | CHECK | `member_status` | CHECK (member_status IN ('ACTIVE','INACTIVE','WITHDRAWN')) |

#### 업무 규칙

한 사용자의 여러 그룹 가입을 허용한다. 그룹별 권한은 활성 소속 그룹에서 합산 조회한다.

[↑ 맨 위로](#top)

---

<a id="table-group_role"></a>
### 7. 사용자 그룹 역할 (`group_role`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자 그룹에 역할을 부여하고 전역 또는 프로젝트별 적용 범위 관리 |
| Primary Key | `group_role_id` |
| 주요 참조(FK) | `user_group_id, role_id, project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 67 | 그룹 역할 ID | `group_role_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 사용자 그룹과 역할 간 권한 매핑 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 68 | 사용자 그룹 ID | `user_group_id` | `uuid` | N | Y | `user_group.user_group_id` | Y | - | N | Y | N | Y | 역할을 부여받는 사용자 그룹 | `00000000-0000-0000-0000-000000000001` |
| 69 | 역할 ID | `role_id` | `uuid` | N | Y | `role.role_id` | Y | - | N | Y | N | Y | 그룹에 부여하는 역할 | `00000000-0000-0000-0000-000000000001` |
| 70 | 권한 범위 유형 | `scope_type` | `varchar(20)` | N | N | - | Y | `'GLOBAL'` | N | Y | N | Y | 그룹 역할 적용 범위. GLOBAL, PROJECT | `PROJECT` |
| 71 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | N | - | N | Y | N | Y | scope_type이 PROJECT인 경우 필수. GLOBAL인 경우 NULL. 범위와 NULL 대응은 CHECK 제약으로 검증한다 | `00000000-0000-0000-0000-000000000001` |
| 72 | 사용 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 그룹 역할 매핑 사용 여부. deleted_at IS NULL이고 is_active가 TRUE인 행에 범위별 중복 금지를 적용한다. GLOBAL은 (user_group_id, role_id), PROJECT는 (user_group_id, role_id, project_id)를 기준으로 한다. | `TRUE` |
| 73 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 그룹 역할 매핑 생성 시각(UTC) | `2026-09-14T09:00:00Z` |
| 74 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 그룹 역할을 부여한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 75 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 그룹 역할 매핑 최종 수정 시각(UTC) | `2026-09-14T09:00:00Z` |
| 76 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 그룹 역할 매핑을 최종 수정한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 77 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 그룹 역할 매핑 소프트 삭제 시각 | `2026-09-15T09:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_group_role_1` | CHECK | `scope_type, project_id` | CHECK ((scope_type='GLOBAL' AND project_id IS NULL) OR (scope_type='PROJECT' AND project_id IS NOT NULL)) |
| `uq_group_role_global` | UNIQUE | `user_group_id, role_id, scope_type, is_active, deleted_at` | UNIQUE (user_group_id, role_id) WHERE scope_type='GLOBAL' AND is_active=TRUE AND deleted_at IS NULL |
| `uq_group_role_project` | UNIQUE | `user_group_id, role_id, project_id, scope_type, is_active, deleted_at` | UNIQUE (user_group_id, role_id, project_id) WHERE scope_type='PROJECT' AND is_active=TRUE AND deleted_at IS NULL |

#### 업무 규칙

그룹의 업무 역할 매핑이다. 화면의 메뉴별·프로젝트별 권한 체크박스는 access_permission_grant에서 관리한다.

[↑ 맨 위로](#top)

---

<a id="table-access_permission_grant"></a>
### 8. 메뉴·프로젝트 접근권한 (`access_permission_grant`)

| 항목 | 정의 |
|---|---|
| 설명 | 개인 또는 그룹에 부여하는 화면의 조회·편집·폐기 권한 |
| Primary Key | `grant_id` |
| 주요 참조(FK) | `user_id, user_group_id, project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 예외: 초대를 취소한 INVITED 계정의 행은 삭제한다(rule_app_user_13) |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 78 | 권한 ID | `grant_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 79 | 개인 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 80 | 사용자 그룹 ID | `user_group_id` | `uuid` | N | Y | `user_group.user_group_id` | N | - | N | Y | N | Y | user_group.user_group_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 81 | 권한 범위 | `scope_type` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | MENU=메뉴, PROJECT=프로젝트 | `MENU` |
| 82 | 메뉴 코드 | `menu_code` | `varchar(40)` | N | N | - | N | - | N | N | N | Y | INVENTORY / PROJECT / LIBRARY / AUDIT_TRAIL / ACCOUNTS. audit_trail.menu_code와 같은 코드 체계의 부분집합이며 화면 메뉴 단위 권한에만 사용한다. 규정 근거 관리는 LIBRARY 메뉴에 포함한다. MENU 범위에서 필수 | `LIBRARY` |
| 83 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | N | - | N | Y | N | Y | PROJECT 범위에서 필수. MENU 범위에서는 NULL | `00000000-0000-0000-0000-000000000001` |
| 84 | 조회 허용 | `can_view` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면의 조회 체크박스 | `FALSE` |
| 85 | 편집 허용 | `can_edit` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면의 편집 체크박스 | `FALSE` |
| 86 | 폐기 허용 | `can_dispose` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 프로젝트 권한 화면의 폐기 체크박스. 메뉴 범위에서는 FALSE | `FALSE` |
| 87 | 활성 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 권한 회수 시 FALSE로 변경 | `TRUE` |
| 88 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 값 | `2026-09-01T00:00:00Z` |
| 89 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 90 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 값 | `2026-09-01T00:00:00Z` |
| 91 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_access_permission_grant_1` | CHECK | `user_id, user_group_id` | CHECK ((user_id IS NOT NULL AND user_group_id IS NULL) OR (user_id IS NULL AND user_group_id IS NOT NULL)) |
| `ck_access_permission_grant_2` | CHECK | `scope_type, menu_code, project_id, can_dispose` | CHECK ((scope_type='MENU' AND menu_code IS NOT NULL AND project_id IS NULL AND can_dispose=FALSE) OR (scope_type='PROJECT' AND project_id IS NOT NULL AND menu_code IS NULL)) |
| `rule_access_permission_grant_3` | 업무 검증 | `can_edit` | can_edit 또는 can_dispose가 TRUE이면 can_view도 TRUE여야 한다. Audit Trail 메뉴(menu_code=AUDIT_TRAIL)의 can_edit는 FALSE이다. |
| `rule_access_permission_grant_4` | 업무 검증 | - | 활성 권한은 개인+메뉴, 그룹+메뉴, 개인+프로젝트, 그룹+프로젝트의 각 조합별로 중복을 허용하지 않는다. |
| `uq_access_user_id_menu` | UNIQUE | `user_id, menu_code, is_active, scope_type` | UNIQUE (user_id, menu_code) WHERE is_active=TRUE AND user_id IS NOT NULL AND scope_type='MENU' |
| `uq_access_user_id_project` | UNIQUE | `user_id, project_id, is_active, scope_type` | UNIQUE (user_id, project_id) WHERE is_active=TRUE AND user_id IS NOT NULL AND scope_type='PROJECT' |
| `uq_access_user_group_id_menu` | UNIQUE | `user_group_id, menu_code, is_active, scope_type` | UNIQUE (user_group_id, menu_code) WHERE is_active=TRUE AND user_group_id IS NOT NULL AND scope_type='MENU' |
| `uq_access_user_group_id_project` | UNIQUE | `user_group_id, project_id, is_active, scope_type` | UNIQUE (user_group_id, project_id) WHERE is_active=TRUE AND user_group_id IS NOT NULL AND scope_type='PROJECT' |
| `ck_access_view_required` | CHECK | `can_edit, can_dispose, can_view` | CHECK ((NOT can_edit AND NOT can_dispose) OR can_view) |
| `ck_access_permission_grant_menu` | CHECK | `menu_code` | CHECK (menu_code IS NULL OR menu_code IN ('INVENTORY','PROJECT','LIBRARY','AUDIT_TRAIL','ACCOUNTS')) |

#### 업무 규칙

개인 직접 부여와 활성 소속 그룹의 부여를 합산하여 화면의 유효 권한을 계산한다. 그룹 상속 결과를 사용자별 직접 권한으로 중복 저장하지 않는다. app_user.all_projects_access=TRUE인 계정은 프로젝트를 생성할 때 그 프로젝트의 개인 PROJECT 행을 자동으로 받으며(rule_app_user_14), 프로젝트별 제거는 그 행을 is_active=FALSE로 바꿔 처리한다.

최종 권한은 활성 계정인지 확인한 뒤 해당 메뉴·프로젝트 범위의 개인 직접 권한과 활성 그룹·구성원에게 부여된 권한을 기능별 OR로 합산한다. 미부여는 허용하지 않는다. 편집·폐기에는 해당 접근권한과 업무 역할을 모두 요구하고, 검토·승인은 현재 Workflow의 담당 또는 유효한 대체 배정까지 확인한다. 접근권한은 승인 역할을 자동 부여하지 않으며 업무 역할도 접근권한을 자동 부여하지 않는다.

관리 권한등급은 관리 기능 범위를 정하고, 전역 역할은 user_role 및 GLOBAL group_role, 프로젝트 역할은 project_member 및 해당 프로젝트의 PROJECT group_role에서 계산한다. 인벤토리 업무는 inventory_role_grant를 적용한다. 관리자도 전자서명의 본인 확인·담당 배정·작성/검토/승인자 분리·승인 원문 잠금 규칙을 우회하지 않는다. 권한 변경과 그룹 탈퇴·비활성화는 다음 요청부터 유효 권한에 반영하며 서버에서 최종 판정한다.

[↑ 맨 위로](#top)

---

<a id="table-inventory_role_grant"></a>
### 9. 인벤토리 업무 역할 (`inventory_role_grant`)

| 항목 | 정의 |
|---|---|
| 설명 | 개인·그룹의 인벤토리 작성자·검토자·승인자·폐기 권한자 선택값 |
| Primary Key | `grant_id` |
| 주요 참조(FK) | `user_id, user_group_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 예외: 초대를 취소한 INVITED 계정의 행은 삭제한다(rule_app_user_13) |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 92 | 인벤토리 역할 ID | `grant_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 93 | 개인 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 94 | 사용자 그룹 ID | `user_group_id` | `uuid` | N | Y | `user_group.user_group_id` | N | - | N | Y | N | Y | user_group.user_group_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 95 | 인벤토리 역할 | `role_code` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | AUTHOR=작성자, REVIEWER=검토자, APPROVER=승인자, DISPOSER=폐기 권한자 | `APPROVER` |
| 96 | 활성 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 활성 여부 값 | `TRUE` |
| 97 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 값 | `2026-09-01T00:00:00Z` |
| 98 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 99 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 값 | `2026-09-01T00:00:00Z` |
| 100 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_inventory_role_grant_1` | CHECK | `user_id, user_group_id` | CHECK ((user_id IS NOT NULL AND user_group_id IS NULL) OR (user_id IS NULL AND user_group_id IS NOT NULL)) |
| `ck_inventory_role_grant_2` | CHECK | `role_code` | CHECK (role_code IN ('AUTHOR','REVIEWER','APPROVER','DISPOSER')) |
| `rule_inventory_role_grant_3` | 업무 검증 | - | 활성 개인+역할, 활성 그룹+역할의 각 조합별로 중복을 허용하지 않는다. |
| `uq_inventory_user_id` | UNIQUE | `user_id, role_code, is_active` | UNIQUE (user_id, role_code) WHERE is_active=TRUE AND user_id IS NOT NULL |
| `uq_inventory_user_group_id` | UNIQUE | `user_group_id, role_code, is_active` | UNIQUE (user_group_id, role_code) WHERE is_active=TRUE AND user_group_id IS NOT NULL |

#### 업무 규칙

계정의 일반 업무 역할과 별도로 화면에서 지정하는 인벤토리 권한이다. 개인 부여와 활성 그룹 상속을 합산한다.

[↑ 맨 위로](#top)

---

<a id="table-user_signature_credential"></a>
### 10. 전자서명 비밀번호 (`user_signature_credential`)

| 항목 | 정의 |
|---|---|
| 설명 | 전자서명 재인증 전용 비밀번호의 해시·상태·만료·잠금 관리. 로그인 비밀번호와 분리하여 SSO 환경에서도 서명 시 본인 확인을 수행 |
| Primary Key | `credential_id` |
| 주요 참조(FK) | `user_id, reset_requested_by, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 계정 비활성화 후에도 행을 삭제하지 않는다. |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 101 | 서명 자격 ID | `credential_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 102 | 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | Y | Y | N | Y | 서명 비밀번호의 소유 사용자. 사용자당 1행(1:1)이며 account_type=HUMAN 계정만 허용 | `00000000-0000-0000-0000-000000000001` |
| 103 | 서명 비밀번호 해시 | `signature_password_hash` | `varchar(255)` | N | N | - | N | - | N | N | Y | N | 전자서명 재인증 전용 비밀번호의 해시값. 로그인 비밀번호(app_user.password_hash)와 별도로 관리하며, 같은 값이어도 제한하지 않는다. NOT_SET 상태에서는 NULL. 응답·내보내기·Audit JSON·signed_payload에 포함하지 않으며 Audit=N을 유지한다 | `[REDACTED_PASSWORD_HASH]` |
| 104 | 직전 서명 비밀번호 해시 | `previous_signature_password_hash` | `varchar(255)` | N | N | - | N | - | N | N | Y | N | 직전 서명 비밀번호의 해시값. 변경·재설정할 때 직전 비밀번호와 같은 값을 거부하는 데 사용한다(요구사항 1.3). 변경·재설정 이력이 없으면 NULL. 응답·내보내기·Audit JSON·signed_payload에 포함하지 않으며 Audit=N을 유지한다 | `[REDACTED_PASSWORD_HASH]` |
| 105 | 자격 상태 | `credential_status` | `varchar(20)` | N | N | - | Y | `'NOT_SET'` | N | Y | N | Y | NOT_SET=미설정(서명 불가), ACTIVE=사용 가능, LOCKED=5회 연속 실패로 잠김(본인 메일 재설정 또는 관리자 초기화로 해제), RESET_REQUIRED=관리자 재설정 요청 후 사용자 재설정 대기 | `ACTIVE` |
| 106 | 최초 설정 시각 | `set_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 사용자가 서명 비밀번호를 처음 설정한 시각 | `2026-09-01T09:00:00Z` |
| 107 | 서명 수단 확인 시각 | `acknowledged_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 서명 비밀번호 설정 화면에서 '전자서명 권한을 받으면 이 비밀번호가 본인의 서명 수단이 된다는 점을 확인했습니다'에 체크한 시각. 체크해야 설정할 수 있으며 NOT_SET이면 NULL | `2026-09-01T09:00:00Z` |
| 108 | 최종 변경 시각 | `changed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 서명 비밀번호를 마지막으로 변경한 시각. 만료 계산 기준 | `2026-09-01T09:00:00Z` |
| 109 | 만료 시각 | `expires_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | changed_at에 만료 주기(180일, 요구사항 1.3, 운영 설정값)를 더한 시각. 경과하면 ACTIVE여도 서명 불가이며 변경 후 재계산 | `2026-12-01T09:00:00Z` |
| 110 | 연속 실패 횟수 | `failed_attempt_count` | `integer` | N | N | - | Y | `0` | N | N | N | Y | 서명 비밀번호 재인증 연속 실패 횟수. 성공 시 0으로 초기화하고 5회 연속 실패하면 LOCKED로 전환한다(요구사항 1.3). 본인 메일 재설정 또는 관리자 초기화로 새 서명 비밀번호를 설정하면 0으로 초기화한다 | `0` |
| 111 | 재설정 요청자 ID | `reset_requested_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | RESET_REQUIRED로 전환한 관리자. 관리자는 재설정을 요청할 수만 있고 비밀번호 값을 지정할 수 없다 | `00000000-0000-0000-0000-000000000001` |
| 112 | 재설정 요청 시각 | `reset_requested_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | RESET_REQUIRED로 전환한 시각 | `2026-09-01T09:00:00Z` |
| 113 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 114 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 115 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 116 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_user_signature_credential_1` | UNIQUE | `user_id` | UNIQUE (user_id) |
| `ck_user_signature_credential_2` | CHECK | `credential_status` | CHECK (credential_status IN ('NOT_SET','ACTIVE','LOCKED','RESET_REQUIRED')) |
| `ck_user_signature_credential_3` | CHECK | `credential_status, signature_password_hash` | CHECK ((credential_status='NOT_SET' AND signature_password_hash IS NULL) OR (credential_status<>'NOT_SET' AND signature_password_hash IS NOT NULL)) |
| `ck_user_signature_credential_4` | CHECK | `failed_attempt_count` | CHECK (failed_attempt_count >= 0) |
| `ck_user_signature_credential_6` | CHECK | `credential_status, reset_requested_by, reset_requested_at` | CHECK (credential_status <> 'RESET_REQUIRED' OR (reset_requested_by IS NOT NULL AND reset_requested_at IS NOT NULL)) |
| `rule_user_signature_credential_7` | 업무 검증 | `user_id` | user_id는 account_type=HUMAN 계정만 허용한다. SYSTEM 계정과 비상 접근 계정(SSO 사용 조직의 LOCAL 계정)에는 행을 만들지 않는다. SSO 미사용 조직의 LOCAL 계정은 행을 만든다. |
| `rule_user_signature_credential_8` | 업무 검증 | `signature_password_hash, previous_signature_password_hash` | 설정·변경은 본인만 수행하며 현재 서명 비밀번호로 본인을 확인한다. 최초 설정(NOT_SET)과 재설정(RESET_REQUIRED)은 현재 서명 비밀번호를 쓸 수 없으므로 로그인 재인증(SSO 계정은 SSO, LOCAL 계정은 로그인 비밀번호)으로 본인을 확인한다. 본인 메일 재설정은 유효한 메일 링크와 같은 계정의 로그인 상태로 본인을 확인한다(email_link_token). 관리자는 RESET_REQUIRED 전환만 가능하며 NOT_SET 상태는 전환하지 않고 유지한다. 관리자는 값을 지정하거나 조회할 수 없다. 새 비밀번호는 직전 비밀번호(previous_signature_password_hash)와 같을 수 없다(요구사항 1.3). 새 비밀번호는 10자 이상이며 영문·숫자·특수문자를 각 1자 이상 포함해야 한다(요구사항 1.3, 로그인 비밀번호 rule_app_user_12와 같은 기준). 길이·조합은 운영 설정값으로 관리한다. |
| `rule_user_signature_credential_9` | 업무 검증 | `credential_status, failed_attempt_count, expires_at` | 재인증 실패 시 failed_attempt_count를 증가시키고 5회 연속 실패하면 LOCKED로 전환한다(요구사항 1.3). 시간이 지나도 자동으로 해제하지 않는다. 사용자가 메일 링크로 직접 재설정하거나(email_link_token), 관리자가 초기화(RESET_REQUIRED 전환)한 뒤 로그인 재인증 후 새 서명 비밀번호를 설정하면 ACTIVE로 돌아가고 failed_attempt_count를 0으로 초기화한다. 성공 시 0으로 초기화한다. expires_at 경과 시 서명을 거부하고 변경을 요구한다. 만료 주기는 180일(요구사항 1.3)이며 운영 설정값으로 관리한다. 만료 7일·3일·1일 전에 사용자에게 변경을 안내한다. |
| `rule_user_signature_credential_10` | 업무 검증 | - | 설정·변경은 SIGNATURE_PASSWORD_SET, 관리자 재설정 요청과 본인 재설정 메일 요청은 SIGNATURE_PASSWORD_RESET, 재인증 실패는 SIGNATURE_FAILED, 잠금·해제는 credential_status 변경 UPDATE로 Audit Trail(menu_code=AUTH)에 기록한다. 해시·원문·입력값은 기록하지 않는다. |
| `ck_user_signature_credential_11` | CHECK | `credential_status, acknowledged_at` | CHECK (credential_status = 'NOT_SET' OR acknowledged_at IS NOT NULL) |

#### 업무 규칙

전자서명 재인증은 이 테이블의 서명 전용 비밀번호로만 수행한다. SSO 사용 조직에서는 플랫폼이 로그인 비밀번호를 보유하지 않으므로, 전자서명의 본인 확인(21 CFR Part 11 §11.200(a)의 식별 코드+비밀번호 두 요소)을 로그인과 분리된 서명 비밀번호로 충족한다. SSO 미사용 조직도 같은 절차를 적용하여 로그인 비밀번호와 서명 비밀번호를 분리한다. 로그인 방식(SSO/LOCAL)과 무관하게 동일한 절차를 적용한다.

credential_status가 NOT_SET·LOCKED·RESET_REQUIRED이거나 expires_at이 경과한 사용자는 전자서명이 필요한 상신·검토·승인·반려·회수·폐기·시험 수행 확인·중단을 수행할 수 없다. 화면은 서명 전에 설정·변경을 먼저 요구한다.

재인증 처리 순서: 서명 요청 시 서명자 user_id의 행을 잠그고 ACTIVE·미만료·미잠금을 확인한 뒤 입력값을 해시와 대조한다. 성공하면 failed_attempt_count를 0으로 초기화하고 같은 트랜잭션에서 electronic_signature 행(authentication_method=SIGNATURE_PASSWORD, authentication_result=SUCCESS)과 대상 상태 전환·감사기록을 확정한다. 실패하면 서명 행을 만들지 않고 실패 횟수 증가와 SIGNATURE_FAILED 감사기록만 저장한다.

비밀번호 원문·해시·입력값은 electronic_signature.signed_payload, audit_trail의 old_values/new_values, API 응답 본문에 포함하지 않는다. 계정이 INACTIVE·LOCKED가 되면 이 행은 유지하되 서명을 거부하고, 계정 재활성화 시 credential_status가 NOT_SET이면 NOT_SET을 유지하고(최초 설정 필요), 그 외 상태는 RESET_REQUIRED로 전환하여 재설정을 요구한다. 이때 reset_requested_by·reset_requested_at에는 재활성화를 수행한 관리자와 시각을 기록한다.

[↑ 맨 위로](#top)

---

<a id="table-login_session"></a>
### 11. 로그인 세션 (`login_session`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자 로그인마다 1행으로 남기는 접속 세션과 종료 이력. 쿠키 토큰은 해시만 저장 |
| Primary Key | `session_id` |
| 주요 참조(FK) | `user_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 로그인 이력을 겸하므로 행을 물리 삭제하지 않고 ended_at으로 종료한다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 117 | 세션 ID | `session_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 세션 식별자. audit_trail.session_id에 같은 값을 기록한다 | `00000000-0000-0000-0000-000000000001` |
| 118 | 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 로그인한 사용자. account_type=HUMAN 계정만 허용 | `00000000-0000-0000-0000-000000000001` |
| 119 | 토큰 해시 | `token_hash` | `varchar(64)` | N | N | - | Y | - | Y | Y | Y | N | 쿠키 세션 토큰의 SHA-256 소문자 64자리. 토큰 원문은 저장하지 않으며 응답·내보내기·Audit JSON에 포함하지 않고 Audit=N을 유지한다 | `[REDACTED_TOKEN_HASH]` |
| 120 | 인증 방식 | `auth_provider` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | 이 세션의 로그인 방식. SSO / LOCAL. 로그인 시점의 app_user.auth_provider 값 | `SSO` |
| 121 | 로그인 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 세션 생성(로그인) 시각 | `2026-10-23T00:00:00Z` |
| 122 | 마지막 활동 시각 | `last_seen_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | N | 이 세션으로 마지막 요청을 처리한 시각. 미사용 시간 초과 판단에 사용한다. 요청마다 갱신되므로 Audit 대상에서 제외한다. 챗봇 답변 확인(polling)·스트림 유지 요청은 갱신하지 않는다(rule_ai_chat_message_9) | `2026-10-23T00:25:00Z` |
| 123 | 만료 시각 | `expires_at` | `timestamptz` | N | N | - | Y | - | N | N | N | N | 세션 만료 시각. 요청마다 갱신될 수 있으므로 Audit 대상에서 제외한다 | `2026-10-23T08:00:00Z` |
| 124 | 종료 시각 | `ended_at` | `timestamptz` | N | N | - | N | - | N | Y | N | Y | 세션 종료 시각. 진행 중이면 NULL | `2026-10-23T00:55:00Z` |
| 125 | 종료 사유 | `end_reason` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | LOGOUT=사용자 로그아웃, IDLE_TIMEOUT=미사용 시간 초과, EXPIRED=최대 유지 시간 만료, FORCED=계정 비활성·잠금 또는 로그인 방식 변경에 따른 강제 종료, PASSWORD_CHANGED=로그인 비밀번호 변경에 따른 종료, DUPLICATE_LOGIN=같은 계정의 새 로그인에 따른 종료. 진행 중이면 NULL | `IDLE_TIMEOUT` |
| 126 | 접속 IP 주소 | `client_ip` | `varchar(45)` | N | N | - | N | - | N | N | Y | Y | 로그인한 클라이언트 IP | `192.0.2.10` |
| 127 | 접속 클라이언트 정보 | `user_agent` | `varchar(500)` | N | N | - | N | - | N | N | Y | Y | 로그인에 사용한 브라우저·운영체제 정보 | `Sample-Client/1.0` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_login_session_token` | UNIQUE | `token_hash` | UNIQUE (token_hash) |
| `ck_login_session_token_hash` | CHECK | `token_hash` | CHECK (token_hash ~ '^[0-9a-f]{64}$') |
| `ck_login_session_auth_provider` | CHECK | `auth_provider` | CHECK (auth_provider IN ('SSO','LOCAL')) |
| `ck_login_session_end_reason` | CHECK | `end_reason` | CHECK (end_reason IS NULL OR end_reason IN ('LOGOUT','IDLE_TIMEOUT','EXPIRED','FORCED','PASSWORD_CHANGED','DUPLICATE_LOGIN')) |
| `ck_login_session_end_state` | CHECK | `ended_at, end_reason` | CHECK ((ended_at IS NULL) = (end_reason IS NULL)) |
| `ck_login_session_time` | CHECK | `created_at, last_seen_at, expires_at, ended_at` | CHECK (last_seen_at >= created_at AND expires_at > created_at AND (ended_at IS NULL OR ended_at >= created_at)) |
| `rule_login_session_1` | 업무 검증 | `user_id, auth_provider` | account_type=HUMAN 계정만 세션을 만든다. SYSTEM 계정과 INACTIVE·LOCKED 계정은 로그인 단계에서 거부되어 세션이 생성되지 않는다. auth_provider에는 로그인 시점의 app_user.auth_provider를 저장한다. |
| `rule_login_session_2` | 업무 검증 | `ended_at, end_reason` | 계정이 INACTIVE·LOCKED로 바뀌거나 auth_provider가 변경되면 그 계정의 진행 중 세션을 FORCED로 종료한다. 로그인 비밀번호 변경으로 종료하는 세션은 PASSWORD_CHANGED로 기록한다. |
| `rule_login_session_3` | 업무 검증 | `expires_at, last_seen_at, ended_at` | ended_at이 NULL이어도 expires_at이 지났거나 미사용 기준 시간을 넘긴 세션은 진행 중으로 보지 않는다. 만료는 다음 요청 시 확인하여 IDLE_TIMEOUT·EXPIRED로 종료한다. |
| `rule_login_session_4` | 업무 검증 | - | 행은 물리 삭제하지 않는다. token_hash는 응답·내보내기·Audit JSON에서 제외하고, last_seen_at·expires_at은 요청마다 갱신되므로 Audit 대상에서 제외한다. |
| `rule_login_session_5` | 업무 검증 | `user_id, end_reason` | 같은 계정은 진행 중 세션을 1개만 가진다. 새로 로그인하면 이전의 진행 중 세션을 DUPLICATE_LOGIN으로 종료한다. 이미 만료되었거나 미사용 기준 시간을 넘긴 세션은 진행 중이 아니므로(rule_login_session_3) DUPLICATE_LOGIN이 아니라 IDLE_TIMEOUT·EXPIRED로 종료한다. |

#### 업무 규칙

로그인에 성공하면 세션 행을 만들고 LOGIN을, 사용자가 로그아웃하면 LOGOUT을 Audit Trail(menu_code=AUTH, session_id=이 행의 session_id)에 기록한다. 다음 요청 시 만료를 확인해 종료하는 IDLE_TIMEOUT·EXPIRED는 별도 감사 기록 없이 이 행의 ended_at·end_reason을 이력으로 사용하며, 이후 정리 배치를 두면 배치가 종료한 세션은 SYSTEM_PROCESS로 기록한다. FORCED 종료는 원인이 된 계정 상태·로그인 방식 변경의 감사 기록으로 추적한다. 같은 계정의 새 로그인으로 이전 세션을 종료(DUPLICATE_LOGIN)한 경우에는 별도 감사 이벤트를 만들지 않고, 새 LOGIN 기록의 new_values에 ended_previous_sessions(종료한 진행 중 세션 수)를 남긴다. 이때 행위자는 로그인한 사용자이다.

진행 중 세션 조회와 강제 종료를 위해 (user_id) WHERE ended_at IS NULL 조건부 인덱스를 둔다. 미사용 기준 시간과 최대 유지 시간은 운영 설정값으로 관리한다.

세션을 종료하는 트랜잭션에서 그 세션으로 연 진행 중 감사대응 챗봇 대화도 LOGIN_ENDED로 함께 종료한다(rule_ai_chat_session_2).

[↑ 맨 위로](#top)

---

<a id="table-email_link_token"></a>
### 12. 메일 링크 토큰 (`email_link_token`)

| 항목 | 정의 |
|---|---|
| 설명 | 본인 확인용으로 메일로 보내는 일회용 링크의 토큰 해시와 만료·사용 상태. 용도는 계정 초대, 로그인 비밀번호 재설정, 전자서명 비밀번호 본인 재설정 |
| Primary Key | `link_token_id` |
| 주요 참조(FK) | `user_id, created_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 물리 삭제하지 않고 used_at·revoked_at으로 종료한다. 예외: 초대를 취소한 INVITED 계정의 링크는 삭제한다(rule_app_user_13) |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 128 | 링크 ID | `link_token_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 129 | 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 링크를 받는 사용자. account_type=HUMAN 계정만 허용 | `00000000-0000-0000-0000-000000000001` |
| 130 | 용도 | `purpose` | `varchar(30)` | N | N | - | Y | - | N | N | N | Y | SIGNATURE_PASSWORD_RESET=전자서명 비밀번호 본인 재설정, INVITATION=계정 초대(rule_app_user_13), LOGIN_PASSWORD_RESET=로그인 비밀번호 재설정(rule_email_link_token_6) | `SIGNATURE_PASSWORD_RESET` |
| 131 | 토큰 해시 | `token_hash` | `varchar(64)` | N | N | - | Y | - | Y | Y | Y | N | 메일 링크 토큰의 SHA-256 소문자 64자리. 토큰 원문은 저장하지 않으며 응답·내보내기·Audit JSON에 포함하지 않고 Audit=N을 유지한다 | `[REDACTED_TOKEN_HASH]` |
| 132 | 발송 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 링크를 만들어 메일을 발송한 시각 | `2026-11-04T00:00:00Z` |
| 133 | 요청자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 링크 발송을 요청한 사용자. 초대는 초대·재발송한 관리자, 서명 비밀번호 재설정은 본인, 로그인 비밀번호 재설정은 본인 요청이면 본인, 관리자가 보내면 보낸 관리자 | `00000000-0000-0000-0000-000000000001` |
| 134 | 만료 시각 | `expires_at` | `timestamptz` | N | N | - | Y | - | N | N | N | Y | created_at에 유효기간을 더한 시각. 유효기간은 초대 7일, 로그인·서명 비밀번호 재설정 1시간이며 운영 설정값이다. 지나면 사용할 수 없다 | `2026-11-04T01:00:00Z` |
| 135 | 사용 시각 | `used_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 링크로 계정 설정(초대), 새 로그인 비밀번호 설정(로그인 비밀번호 재설정) 또는 새 서명 비밀번호 설정(서명 비밀번호 재설정)을 마친 시각. 한 번 사용하면 다시 쓸 수 없으며 미사용이면 NULL | `2026-11-04T00:10:00Z` |
| 136 | 무효 시각 | `revoked_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 재발송 또는 계정 비활성화·잠금으로 링크를 무효로 만든 시각. 유효하면 NULL | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_email_link_token_hash` | UNIQUE | `token_hash` | UNIQUE (token_hash) |
| `uq_email_link_token_active` | UNIQUE | `user_id, purpose, used_at, revoked_at` | UNIQUE (user_id, purpose) WHERE used_at IS NULL AND revoked_at IS NULL |
| `ck_email_link_token_hash` | CHECK | `token_hash` | CHECK (token_hash ~ '^[0-9a-f]{64}$') |
| `ck_email_link_token_purpose` | CHECK | `purpose` | CHECK (purpose IN ('SIGNATURE_PASSWORD_RESET','INVITATION','LOGIN_PASSWORD_RESET')) |
| `ck_email_link_token_state` | CHECK | `used_at, revoked_at` | CHECK (used_at IS NULL OR revoked_at IS NULL) |
| `ck_email_link_token_time` | CHECK | `created_at, expires_at, used_at, revoked_at` | CHECK (expires_at > created_at AND (used_at IS NULL OR (used_at >= created_at AND used_at <= expires_at)) AND (revoked_at IS NULL OR revoked_at >= created_at)) |
| `rule_email_link_token_1` | 업무 검증 | `user_id, purpose, revoked_at` | SIGNATURE_PASSWORD_RESET 링크는 로그인한 본인이 요청하며 app_user.email로 발송한다. credential_status가 ACTIVE·LOCKED일 때(만료 포함)만 요청할 수 있고, NOT_SET·RESET_REQUIRED는 기존 절차(로그인 재인증 후 설정)를 따른다. 새 링크를 발송할 때 같은 사용자·용도에서 사용·무효 처리되지 않은 이전 링크(만료된 링크 포함)를 같은 트랜잭션에서 무효화한다. |
| `rule_email_link_token_2` | 업무 검증 | `purpose, used_at, expires_at` | 링크는 used_at·revoked_at이 NULL이고 expires_at 전일 때만 사용할 수 있다. SIGNATURE_PASSWORD_RESET 링크는 링크를 연 사용자가 같은 user_id로 로그인한 상태여야 하며, 메일 링크만으로는 재설정하지 않는다. 새 서명 비밀번호 저장, user_signature_credential의 ACTIVE 전환과 failed_attempt_count 0 초기화, used_at 기록, SIGNATURE_PASSWORD_SET 감사기록을 같은 트랜잭션으로 확정한다. |
| `rule_email_link_token_3` | 업무 검증 | `revoked_at` | 재설정 메일을 요청해도 credential_status는 바꾸지 않으며, LOCKED는 새 비밀번호를 설정할 때까지 유지한다. 요청은 SIGNATURE_PASSWORD_RESET(행위자=요청한 본인)으로 Audit Trail(menu_code=AUTH)에 기록한다. 계정(app_user.status)이 INACTIVE·LOCKED가 되면 그 계정의 유효한 링크를 같은 트랜잭션에서 무효화한다. |
| `rule_email_link_token_4` | 업무 검증 | - | 행은 물리 삭제하지 않는다(예외: 초대 취소, rule_app_user_13). token_hash는 응답·내보내기·Audit JSON에서 제외한다. |
| `rule_email_link_token_5` | 업무 검증 | `user_id, purpose, used_at, revoked_at` | INVITATION 링크는 계정을 초대하거나 초대 메일을 재발송할 때(권한은 rule_app_user_13) app_user.email로 발송하며, 대상 계정은 status=INVITED여야 한다. 재발송하면 같은 계정의 이전 초대 링크를 같은 트랜잭션에서 무효화한다. 초대 링크는 로그인 없이 사용하며(rule_app_user_13), LOCAL 계정은 이름·소속과 로그인 비밀번호 설정을, SSO 계정은 SSO 로그인과 이메일 일치 확인을 마치면 ACTIVE 전환과 used_at 기록을 같은 트랜잭션으로 확정한다. SSO 계정의 초대 링크는 SSO 로그인을 시작할 때 유효한지 확인하여 sso_login_request.link_token_id에 담는다(rule_sso_login_request_2). 만료된 초대는 초대할 수 있는 사용자가 재발송한다. |
| `rule_email_link_token_6` | 업무 검증 | `user_id, purpose, created_by, used_at, revoked_at` | LOGIN_PASSWORD_RESET 링크는 로그인 비밀번호를 잊었거나 잠긴 LOCAL 계정이 새 비밀번호를 정할 때 쓰며 app_user.email로 발송한다. 본인이 로그인 화면에서 이름과 이메일을 입력해 로그인 없이 요청하거나, 관리자 등급이 보낸다(ADMIN은 SYSTEM_ADMIN 계정에 보낼 수 없다). 본인 요청은 가입 여부가 드러나지 않도록 입력이 맞는지, 메일을 보냈는지 알려 주지 않고 항상 같은 안내를 보여 준다. 대상은 auth_provider=LOCAL이고 status가 ACTIVE 또는 LOCKED인 계정이며, 임시 비밀번호는 발급하지 않는다. 새 링크를 발송할 때 같은 계정의 이전 LOGIN_PASSWORD_RESET 링크를 같은 트랜잭션에서 무효화한다. 같은 계정의 재요청은 1분(운영 설정값) 안에는 새 링크를 만들지 않는다. 링크는 로그인 없이 사용하며, 새 로그인 비밀번호 저장(rule_app_user_12 기준이며 현재·직전 비밀번호와 같은 값은 허용하지 않는다), LOCKED였으면 ACTIVE 전환, failed_login_count 0 초기화, used_at 기록, 그 계정의 진행 중 세션 종료(PASSWORD_CHANGED), PASSWORD_CHANGE 감사기록을 같은 트랜잭션으로 확정한다. 링크 발송은 email_link_token의 CREATE로 기록하며, 본인 요청은 actor_type=ANONYMOUS와 menu_code=AUTH로, 관리자 발송은 USER와 ACCOUNTS로 기록한다. 링크로 재설정한 PASSWORD_CHANGE는 대상 app_user, actor_type=ANONYMOUS, menu_code=AUTH로 기록하며, 잠금이 풀리면 status 변화를 함께 남기고 비밀번호 값은 남기지 않는다. |

#### 업무 규칙

계정 초대 메일의 링크와, 로그인 비밀번호 또는 전자서명 비밀번호를 잊었거나 잠긴 사용자가 메일로 직접 재설정할 때 발송한 링크를 관리한다. 초대 메일에는 비밀번호를 넣지 않는다. 메일 링크에는 토큰 원문을 넣고 DB에는 해시만 저장하며, 유효기간(기본값: 초대 7일, 비밀번호 재설정 1시간)은 운영 설정값으로 관리한다. 전자서명 비밀번호의 관리자 재설정 요청(RESET_REQUIRED 전환)은 user_signature_credential에서 처리하며 이 테이블을 사용하지 않는다. 로그인 비밀번호는 관리자도 이 테이블의 재설정 링크를 보낸다(rule_email_link_token_6).

[↑ 맨 위로](#top)

---

<a id="table-sso_login_request"></a>
### 13. SSO 로그인 진행 정보 (`sso_login_request`)

| 항목 | 정의 |
|---|---|
| 설명 | SSO 로그인을 시작할 때 만들고 IdP에서 돌아온 요청을 확인할 때 한 번 쓰는 임시 값. state·브라우저 확인값의 해시와 nonce·PKCE code_verifier를 둔다. WAS가 여러 대이므로 서버 메모리가 아니라 고객사 DB에 저장한다 |
| Primary Key | `request_id` |
| 주요 참조(FK) | `link_token_id` |
| GxP 중요도 | High |
| Audit 대상 | N |
| 보존/삭제 원칙 | 업무 기록이 아닌 로그인 중 임시 값이므로 만료 1일 후 물리 삭제한다. 로그인 이력은 login_session과 audit_trail에 남긴다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 137 | 요청 ID | `request_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | N | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 138 | state 해시 | `state_hash` | `varchar(64)` | N | N | - | Y | - | Y | Y | Y | N | IdP로 보내는 state 값의 SHA-256 소문자 64자리. IdP에서 돌아온 요청이 이 플랫폼이 시작한 로그인인지 확인한다. 원문은 저장하지 않으며 응답·내보내기에 포함하지 않는다 | `[REDACTED_TOKEN_HASH]` |
| 139 | 브라우저 확인값 해시 | `browser_hash` | `varchar(64)` | N | N | - | Y | - | N | N | Y | N | 로그인을 시작한 브라우저에 쿠키로 준 확인값의 SHA-256 소문자 64자리. 돌아온 요청이 같은 브라우저에서 왔는지 확인하여, 남이 시작한 로그인을 다른 사람의 브라우저에서 끝내지 못하게 한다. 원문은 저장하지 않는다 | `[REDACTED_TOKEN_HASH]` |
| 140 | nonce | `nonce` | `varchar(64)` | N | N | - | Y | - | N | N | Y | N | IdP가 발급한 ID 토큰에 같은 값이 들어 있는지 대조하는 일회용 값. 대조에 원문이 필요하므로 원문으로 저장하며 응답·내보내기에 포함하지 않는다 | `[REDACTED_NONCE]` |
| 141 | PKCE 검증값 | `code_verifier` | `varchar(128)` | N | N | - | Y | - | N | N | Y | N | 인가 코드를 토큰으로 교환할 때 IdP에 보내는 PKCE code_verifier. 교환에 원문이 필요하므로 원문으로 저장하며 응답·내보내기에 포함하지 않는다. 인가 코드와 앱 비밀번호 없이는 쓸 수 없다 | `[REDACTED_CODE_VERIFIER]` |
| 142 | 초대 링크 ID | `link_token_id` | `uuid` | N | Y | `email_link_token.link_token_id` | N | - | N | N | N | N | 초대 링크로 최초 진입해 시작한 SSO 로그인이면 그 초대 링크(purpose=INVITATION, rule_sso_login_request_2). 일반 로그인이면 NULL | `00000000-0000-0000-0000-000000000001` |
| 143 | 시작 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | N | SSO 로그인을 시작해 이 행을 만든 시각 | `2026-12-24T00:00:00Z` |
| 144 | 만료 시각 | `expires_at` | `timestamptz` | N | N | - | Y | - | N | Y | N | N | 시작 시각에 10분을 더한 시각(DB 시각 기준). 지나면 사용할 수 없다 | `2026-12-24T00:10:00Z` |
| 145 | 사용 시각 | `used_at` | `timestamptz` | N | N | - | N | - | N | N | N | N | IdP에서 돌아온 요청을 확인하며 이 행을 사용한 시각. 한 번 사용하면 다시 쓸 수 없으며 미사용이면 NULL | `2026-12-24T00:01:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_sso_login_request_state_hash` | UNIQUE | `state_hash` | UNIQUE (state_hash) |
| `ck_sso_login_request_hash` | CHECK | `state_hash, browser_hash` | CHECK (state_hash ~ '^[0-9a-f]{64}$' AND browser_hash ~ '^[0-9a-f]{64}$') |
| `ck_sso_login_request_time` | CHECK | `created_at, expires_at` | CHECK (expires_at > created_at) |
| `rule_sso_login_request_1` | 업무 검증 | `state_hash, browser_hash, used_at, expires_at` | IdP에서 돌아온 요청은 state와 브라우저 확인값의 해시가 모두 일치하고 used_at이 NULL이며 expires_at 전인 행으로만 처리한다. 확인과 used_at 기록을 분리하지 않아 같은 요청이 동시에 와도 한 번만 성공한다. 일치하는 행이 없으면(시작하지 않은 요청, 다른 브라우저, 이미 사용, 만료) 로그인을 거부하며, 누구나 호출할 수 있는 주소이므로 이 경우는 Audit Trail에 기록하지 않는다. 행을 사용한 뒤의 IdP 오류·취소·응답 검증 실패는 LOGIN_FAILED로 기록한다. |
| `rule_sso_login_request_2` | 업무 검증 | `link_token_id` | 초대 링크로 시작하는 SSO 로그인은 시작할 때 링크가 유효하고 대상이 SSO 계정인지 확인한 뒤 link_token_id에 저장한다. 돌아온 요청에서 IdP가 확인한 이메일이 초대 이메일과 일치할 때만 계정을 연결하며, 계정 연결·초대 링크 used_at 기록·세션 생성·감사기록을 같은 트랜잭션으로 확정한다(rule_email_link_token_5). |
| `rule_sso_login_request_3` | 업무 검증 | `expires_at` | 행은 Audit Trail에 기록하지 않는다. 새 SSO 로그인을 시작할 때 같은 트랜잭션에서 expires_at이 1일 넘게 지난 행을 물리 삭제한다. state·브라우저 확인값은 해시만 저장하고 nonce·code_verifier는 원문으로 저장하되 모두 응답·내보내기에 포함하지 않는다. |

#### 업무 규칙

SSO 로그인을 시작하면 이 행을 만들고 사용자를 IdP로 보낸다. IdP에서 돌아온 요청은 이 행과 대조해 이 플랫폼이 시작한 로그인인지 확인한 뒤 IdP 응답을 검증한다. 시작과 돌아온 요청을 서로 다른 WAS가 처리할 수 있으므로 고객사 DB에 저장한다. 만료된 행을 정리하기 위해 (expires_at) 인덱스를 둔다.

[↑ 맨 위로](#top)

---

## Compliance

<a id="table-electronic_signature"></a>
### 14. 전자서명 (`electronic_signature`)

| 항목 | 정의 |
|---|---|
| 설명 | 상신·검토·승인·반려·회수·폐기·수행 확인·중단·결재선 적용 및 종료 요청의 전자서명 기록 |
| Primary Key | `signature_id` |
| 주요 참조(FK) | `signer_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 146 | 전자서명 ID | `signature_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 전자서명 기록 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 147 | 서명자 ID | `signer_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 148 | 대상 테이블명 | `target_table_name` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 실제 대상 테이블명. 업무 항목 개정, 산출물 개정, 종료 요청을 구분. 인벤토리는 system_asset PK와 revision_number로 식별 | `requirement` |
| 149 | 대상 레코드 ID | `target_record_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | 서명이 적용된 레코드 PK값 | `00000000-0000-0000-0000-000000000001` |
| 150 | 서명 단계 | `signature_action` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | SUBMIT / REVIEW / APPROVE / REJECT / CANCEL / DISPOSE / CONFIG_APPLY / EXECUTE / ABORT. 서명 의미와 대상 업무를 함께 기록. CANCEL은 결재 회수, ABORT는 IQ/OQ/PQ 시험 수행 중단 또는 작성 중 결과 정정 취소 | `APPROVE` |
| 151 | 서명 목적 | `signature_meaning` | `varchar(200)` | N | N | - | Y | - | N | N | N | Y | 상신/검토/승인/폐기/시험 수행 확인/시험 중단·정정 취소의 업무 의미. 종료 요청은 PROJECT_CLOSE_NORMAL 또는 PROJECT_CLOSE_FORCED | `문서 최종 승인` |
| 152 | 서명 타임스탬프 | `signed_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 전자서명 수행 타임스탬프 | `2026-08-26T16:30:00Z` |
| 153 | 대상 버전 | `target_version` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 개정 표시 버전 또는 개정번호. 종료 요청 CLOSE-{request_version}, 일탈 조치 ACTION-{round_number}-{revision_number}, 완료보고 COMPLETE-{조치 회차}-{revision_number}, 미수행 종료 CLOSE-{조치 회차}-{revision_number}(deviation_completion_revision). 시험 수행은 회차·결과 개정을 함께 식별한다. | `v1.0` |
| 154 | 서명 대상 내용 해시 | `content_hash` | `varchar(64)` | N | N | - | Y | - | N | N | N | Y | payload_schema_version을 포함한 signed_payload의 정규화 UTF-8 JSON 전체에 대한 SHA-256 소문자 64자리. 저장한 원문에서 동일하게 재계산 가능해야 한다. | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| 155 | 재인증 방식 | `authentication_method` | `varchar(50)` | N | N | - | Y | `'SIGNATURE_PASSWORD'` | N | N | N | Y | 전자서명 수행 시 서명자 본인 확인에 사용한 재인증 방식. SIGNATURE_PASSWORD(user_signature_credential의 서명 전용 비밀번호)로 고정하며 로그인 방식(SSO/LOCAL)과 무관하다 | `SIGNATURE_PASSWORD` |
| 156 | 재인증 결과 | `authentication_result` | `varchar(20)` | N | N | - | Y | `'SUCCESS'` | N | N | N | Y | 전자서명 수행 시 재인증 처리 결과. 성공한 서명만 이 테이블에 저장하므로 SUCCESS로 고정하며, 실패는 audit_trail(SIGNATURE_FAILED)과 user_signature_credential.failed_attempt_count에만 기록한다 | `SUCCESS` |
| 157 | 서명자 표시명 | `signer_name_snapshot` | `varchar(100)` | N | N | - | Y | - | N | N | Y | Y | 서명 당시 화면에 표시한 사용자명 | `홍길동` |
| 158 | 서명자 역할 | `signer_role_snapshot` | `varchar(100)` | N | N | - | Y | - | N | N | Y | Y | 서명 당시 작성자/검토자/승인자 등 역할 | `승인자` |
| 159 | 서명 원문 형식 버전 | `payload_schema_version` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | 대상 유형·서명 목적별 포함 필드와 정규화 규칙을 식별하는 버전 | `SIGN-1` |
| 160 | 서명 원문 | `signed_payload` | `jsonb` | N | N | - | Y | - | N | N | Y | Y | 서버가 확정한 {schema_version,target,baseline_id,body,children,source_refs,files,context}. 각 대상에 없는 영역은 빈 배열 또는 NULL로 포함한다. 비밀번호·인증 비밀은 제외한다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_electronic_signature_1` | 업무 검증 | - | target_table_name과 target_record_id는 해당 대상의 실제 PK·개정을 함께 가리켜야 한다. 여러 테이블에 대한 다형 참조이며 물리 FK가 아니다. |
| `rule_electronic_signature_2` | 업무 검증 | - | 서명자와 처리자가 일치해야 하며, 서명자의 user_signature_credential이 ACTIVE·미만료·미잠금 상태에서 서명 비밀번호 재인증에 성공한 경우에만 서명 행을 생성한다. 실패한 재인증은 이 테이블에 저장하지 않고 audit_trail에 SIGNATURE_FAILED로 기록한다. |
| `rule_electronic_signature_3` | 업무 검증 | - | 서명 후 내용은 수정하지 않는다. 대상 수정은 새 개정과 새 서명으로 처리한다. |
| `ck_signature_hash` | CHECK | `content_hash` | CHECK (content_hash ~ '^[0-9a-f]{64}$') |
| `ck_signature_auth_method` | CHECK | `authentication_method` | CHECK (authentication_method = 'SIGNATURE_PASSWORD') |
| `ck_signature_auth_result` | CHECK | `authentication_result` | CHECK (authentication_result = 'SUCCESS') |
| `rule_electronic_signature_4` | 업무 검증 | `signer_id` | signer_id는 account_type=HUMAN인 활성 계정이어야 하며 비상 접근 계정(SSO 사용 조직의 LOCAL 계정)이 아니어야 한다. SYSTEM 계정과 비상 접근 계정은 서명할 수 없고, SSO 미사용 조직의 LOCAL 계정은 서명할 수 있다. |
| `ck_signature_action` | CHECK | `signature_action` | CHECK (signature_action IN ('SUBMIT','REVIEW','APPROVE','REJECT','CANCEL','DISPOSE','CONFIG_APPLY','EXECUTE','ABORT')) |

#### 업무 규칙

인벤토리 폐기, 시험 수행 확인·중단, 결재선 적용은 Workflow 없이 해당 업무 기록의 서명 FK로 연결한다. 그 밖의 폐기와 일반 결재 처리는 workflow와 approval_action을 사용하며, 결재의 최종 승인 서명을 업무 기록에 함께 남기는 컬럼(IQ/OQ/PQ 시험 항목의 disposal_signature_id 등)도 그 결재의 서명을 가리킨다.

서명 시 본인 확인은 로그인 세션과 별개로 매번 수행하며, SSO 로그인 여부와 무관하게 user_signature_credential의 서명 전용 비밀번호를 입력받아 재인증한다. 재인증과 서명 행 생성·대상 상태 전환·감사기록은 같은 트랜잭션으로 확정한다.

종료 서명은 project_closure_request PK와 CLOSE-{request_version}으로 식별한다. 과거 서명 원문과 해시는 보존한다.

signed_payload는 서명자가 확인한 본문, 순서가 있는 하위 절차, 근거 대상의 테이블·PK·버전·내용 해시, 서명 시 이미 존재하는 원본 첨부파일의 file_id·content_hash·크기, 프로젝트 검증 대상 baseline_id를 포함한다. 승인 원문에서 나중에 생성한 PDF 출력 파일은 이 원본 첨부 목록에 소급 추가하지 않는다. context에는 서명 목적·처리 사유를 포함하며 완료보고는 시정·예방 조치와 완료보고 원문, 미수행 종료는 종료 사유, 폐기는 폐기 사유와 원래 승인 대상 식별자, 시험 중단·정정 취소(ABORT)는 중단 사유와 대상 수행의 attempt_no·record_revision 및 중단 시점까지 입력된 절차 완료·결과 값을 포함한다. source_refs는 정확한 개정 원문을 보존한 대상만 참조한다. 반려 후 재상신으로 변경된 원문도 각 서명의 signed_payload에 별도로 남긴다.

정규화는 객체 키를 문자 코드 순으로 정렬하고 공백 없는 JSON을 UTF-8로 직렬화한다. 업무 순서가 있는 배열은 순서를 유지하고 집합형 참조·파일 목록은 식별자 순으로 정렬한다. 날짜는 UTC 표준 문자열, UUID는 소문자, NULL은 명시적으로 유지한다. 수치와 문자열 변환 규칙은 payload_schema_version별 정의를 보존한다. 서버가 대상과 하위 데이터·파일 해시를 다시 읽고 검증한 후 서명 원문 저장, 상태 전환, 감사기록을 같은 트랜잭션으로 확정한다.

승인 상태·현재 개정 표시·updated_at·결재 진행 요약·이후의 폐기 여부·invalidated_at 등 관리 필드는 원래 업무 승인 body에서 제외한다. 관리 필드 변경도 감사기록에 남기며 원래 signed_payload와 content_hash는 갱신하지 않는다. 폐기·종료 등의 별도 서명에서는 해당 처리 사유를 context에 포함한다. 동일 대상·목적·버전의 최종 승인 원문은 다시 덮어쓰거나 재승인하지 않으며 업무 원문 변경 시 새 버전 또는 새 조치 개정을 생성한다.

[↑ 맨 위로](#top)

---

<a id="table-audit_trail"></a>
### 15. Audit Trail (`audit_trail`)

| 항목 | 정의 |
|---|---|
| 설명 | 주요 데이터 변경 전후 및 수행자 감사 추적 기록 |
| Primary Key | `audit_id` |
| 주요 참조(FK) | `actor_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 161 | 감사추적 ID | `audit_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 감사추적 레코드 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 162 | 수행자 ID | `actor_id` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | USER 행위자는 필수. SYSTEM/BATCH 행위자는 SYSTEM 계정(account_type=SYSTEM)의 user_id를 저장하며 SYSTEM 계정 생성 전 초기 시드에 한해 NULL 허용. ANONYMOUS는 NULL | `00000000-0000-0000-0000-000000000001` |
| 163 | 작업 유형 | `action_type` | `varchar(40)` | N | N | - | Y | - | N | Y | N | Y | CREATE, UPDATE, DELETE, EXPORT, LOGIN, LOGOUT, LOGIN_FAILED, ACCOUNT_LOCKED, PASSWORD_CHANGE, SIGNATURE_PASSWORD_SET, SIGNATURE_PASSWORD_RESET, SIGNATURE_FAILED, REPORT_GENERATE, REPORT_DOWNLOAD, REPORT_CANCEL, PROJECT_CLOSE, PROJECT_FORCE_CLOSE, SUBMIT, REVIEW, APPROVE, REJECT, CANCEL, DISPOSE, PERMISSION_CHANGE, FILE_DOWNLOAD. 결재·폐기·권한 변경의 기록 기준은 rule_audit_trail_11, 파일 다운로드의 기록 기준은 rule_audit_trail_12 | `REPORT_GENERATE` |
| 164 | 대상 테이블명 | `target_table_name` | `varchar(100)` | N | N | - | N | - | N | Y | N | Y | 대상 실제 테이블명. 대상 행이 없는 이벤트는 NULL | `requirement` |
| 165 | 대상 레코드 ID | `target_record_id` | `uuid` | N | N | - | N | - | N | Y | N | Y | 대상 PK. 로그인·로그아웃 등 대상 행이 없는 이벤트는 NULL | `00000000-0000-0000-0000-000000000001` |
| 166 | 변경 전 데이터 | `old_values` | `jsonb` | N | N | - | N | - | N | N | Y | Y | 변경 전후 업무 값. 비밀번호·토큰·password_hash 제외 | `{"status": "작성중"}` |
| 167 | 변경 후 데이터 | `new_values` | `jsonb` | N | N | - | N | - | N | N | Y | Y | 변경 전후 업무 값. 비밀번호·토큰·password_hash 제외 | `{"status": "승인완료"}` |
| 168 | 변경 사유 | `reason_for_change` | `text` | N | N | - | N | - | N | N | N | Y | 21 CFR Part 11 데이터 변경 사유 | `요구사항 오탈자 수정 및 규정 항목 보완` |
| 169 | 접속 IP 주소 | `client_ip` | `varchar(45)` | N | N | - | N | - | N | N | Y | Y | 사용자 클라이언트 IP | `192.0.2.10` |
| 170 | 발생 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 감사추적 로그 생성 시각 (UTC) | `2026-08-26T16:30:00Z` |
| 171 | 수행 주체 유형 | `actor_type` | `varchar(20)` | N | N | - | Y | `'USER'` | N | Y | N | Y | 변경 수행 주체 유형. USER, SYSTEM, BATCH, ANONYMOUS로 구분하며 USER인 경우 actor_id를 필수로 저장. ANONYMOUS는 IdP 식별자 또는 입력한 이메일이 어떤 계정에도 매칭되지 않는 로그인 실패 등 행위자를 특정할 수 없는 이벤트 | `USER` |
| 172 | 요청 ID | `request_id` | `uuid` | N | N | - | N | - | N | Y | N | Y | 하나의 화면·API 요청에서 발생한 여러 감사추적 기록을 동일 요청으로 묶기 위한 식별자 | `00000000-0000-0000-0000-000000000001` |
| 173 | 세션 ID | `session_id` | `uuid` | N | N | - | N | - | N | Y | N | Y | 변경 작업이 발생한 사용자 로그인 세션 식별자(login_session.session_id). 시스템·배치 처리 또는 세션이 없는 요청은 NULL 허용 | `00000000-0000-0000-0000-000000000001` |
| 174 | 대상 문서 버전 | `target_version` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | Revision 관리 문서인 경우 변경 발생 당시의 표시 버전을 저장하며 일반 테이블은 NULL 허용. 프로젝트 종료 요청·종료 기록에는 전자서명과 동일한 CLOSE-n 버전을 저장한다 | `v1.0` |
| 175 | 대상 개정 순번 | `target_revision_number` | `integer` | N | N | - | N | - | N | N | N | Y | Revision 관리 문서인 경우 변경 발생 당시의 숫자형 개정 순번을 저장하며 일반 테이블은 NULL 허용 | `1` |
| 176 | 요청 경로 | `request_uri` | `varchar(500)` | N | N | - | N | - | N | N | N | Y | 변경을 발생시킨 화면 또는 API 요청 경로. 시스템·배치 처리 등 경로가 없는 경우 NULL 허용 | `/api/fds/approve` |
| 177 | 접속 클라이언트 정보 | `user_agent` | `text` | N | N | - | N | - | N | N | Y | Y | 변경 요청에 사용된 브라우저, 운영체제 또는 클라이언트 애플리케이션 정보 | `Sample-Client/1.0` |
| 178 | 메뉴 구분 | `menu_code` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | INVENTORY / PROJECT / LIBRARY / ACCOUNTS / AUDIT_TRAIL / VP / VA / QIA / URS / FDS_GROUP / FRA / DQ / IQ / OQ / PQ / VSR / DASHBOARD / AUTH / SYSTEM_PROCESS. 메뉴 권한(access_permission_grant.menu_code)과 같은 코드 체계이며 테이블별 기록 코드는 업무 규칙의 영역 매핑을 따른다. AUDIT_TRAIL은 감사기록 조회·내보내기 화면. SYSTEM_PROCESS는 사람이 아닌 행위자(actor_type=SYSTEM·BATCH)의 기록 전용이며 초기 시드·스케줄 배치·파일 검사 Worker·파일 연결 예약 처리·시스템 유지보수를 모두 포함한다. 대상 업무 영역은 target_table_name으로 식별한다 | `URS` |
| 179 | 행위자 역할 | `actor_role_snapshot` | `varchar(100)` | N | N | - | N | - | N | N | Y | Y | 감사 화면의 역할 필터 및 당시 역할 표시 | `작성자` |
| 180 | 행위자 표시명 | `actor_display_snapshot` | `varchar(100)` | N | N | - | N | - | N | N | Y | Y | 감사 화면에 표시하는 당시 사용자명 | `홍길동` |
| 181 | 변경 항목 | `field_path` | `text` | N | N | - | N | - | N | N | N | Y | 필드별 변경 화면에서 표시할 컬럼/항목 경로. 전체 이벤트면 NULL | `requirement_text` |
| 182 | 프로젝트 ID | `project_id` | `uuid` | N | N | - | N | - | N | Y | N | Y | 기록 대상이 속한 프로젝트. 서버가 기록할 때 대상에서 찾아 저장하며 요청 값으로 정하지 않는다. 프로젝트에 속하지 않는 기록은 NULL이며 Audit Trail 화면에 "공통"으로 표시한다. 감사 기록은 target_record_id와 같이 업무 행을 외래 키로 참조하지 않는다. 프로젝트 조건 최신순 조회용 인덱스 (project_id, created_at). 값 기준은 rule_audit_trail_13 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_audit_trail_1` | 업무 검증 | - | 대상 테이블과 ID는 함께 존재하거나 함께 NULL이다. |
| `rule_audit_trail_2` | 업무 검증 | `actor_id, actor_type` | USER 행위자는 actor_id 필수. SYSTEM/BATCH 행위자는 SYSTEM 계정의 user_id를 저장하며 SYSTEM 계정 생성 전의 초기 시드에 한해 NULL을 허용한다. ANONYMOUS는 actor_id NULL이며 LOGIN_FAILED 등 행위자를 특정할 수 없는 이벤트에만 사용한다. |
| `rule_audit_trail_3` | 업무 검증 | - | 감사 기록은 추가 전용이며 화면에서 수정·삭제하지 않는다. |
| `ck_audit_trail_4` | CHECK | `action_type` | CHECK (action_type IN ('CREATE','UPDATE','DELETE','EXPORT','LOGIN','LOGOUT','LOGIN_FAILED','ACCOUNT_LOCKED','PASSWORD_CHANGE','SIGNATURE_PASSWORD_SET','SIGNATURE_PASSWORD_RESET','SIGNATURE_FAILED','REPORT_GENERATE','REPORT_DOWNLOAD','REPORT_CANCEL','PROJECT_CLOSE','PROJECT_FORCE_CLOSE','SUBMIT','REVIEW','APPROVE','REJECT','CANCEL','DISPOSE','PERMISSION_CHANGE','FILE_DOWNLOAD')) |
| `ck_audit_trail_5` | CHECK | `actor_type` | CHECK (actor_type IN ('USER','SYSTEM','BATCH','ANONYMOUS')) |
| `ck_audit_trail_6` | CHECK | `menu_code` | CHECK (menu_code IN ('INVENTORY','PROJECT','LIBRARY','ACCOUNTS','AUDIT_TRAIL','VP','VA','QIA','URS','FDS_GROUP','FRA','DQ','IQ','OQ','PQ','VSR','DASHBOARD','AUTH','SYSTEM_PROCESS')) |
| `ck_audit_trail_7` | CHECK | `actor_type, actor_id` | CHECK ((actor_type='USER' AND actor_id IS NOT NULL) OR (actor_type='ANONYMOUS' AND actor_id IS NULL) OR actor_type IN ('SYSTEM','BATCH')) |
| `rule_audit_trail_8` | 업무 검증 | `action_type, menu_code` | LOGIN/LOGOUT/LOGIN_FAILED/ACCOUNT_LOCKED/PASSWORD_CHANGE/SIGNATURE_PASSWORD_SET/SIGNATURE_PASSWORD_RESET/SIGNATURE_FAILED는 menu_code=AUTH로 기록한다. 단 SYSTEM·BATCH 행위자가 수행한 자동 처리는 SYSTEM_PROCESS로 기록한다(ck_audit_trail_10). LOGIN_FAILED는 시도한 식별자(sso_issuer·sso_subject 또는 이메일)와 거부 사유 코드를 new_values에 저장하고 비밀번호 원문·해시는 저장하지 않는다. |
| `rule_audit_trail_9` | 업무 검증 | `menu_code` | USER·ANONYMOUS 행위의 menu_code는 업무 규칙의 영역 매핑에 따라, SYSTEM·BATCH 행위는 SYSTEM_PROCESS로 서버가 지정하며 요청 값으로 정하지 않는다. 매핑에 없는 테이블을 추가할 때는 매핑을 함께 정의한다. |
| `ck_audit_trail_10` | CHECK | `actor_type, menu_code` | CHECK ((actor_type IN ('SYSTEM','BATCH')) = (menu_code = 'SYSTEM_PROCESS')) |
| `rule_audit_trail_11` | 업무 검증 | `action_type, target_table_name, target_record_id` | 결재 처리(approval_action)가 생기면 결재 대상 업무 행을 target으로 같은 이름의 action_type(SUBMIT·REVIEW·APPROVE·REJECT·CANCEL, 회수는 CANCEL)을 기록한다. 폐기가 완료되면(lifecycle_status=DISPOSED 또는 is_disposed=TRUE 전환) 대상 행에 DISPOSE를 기록한다. 역할·권한의 부여·변경·회수(user_role, group_role, user_group_member, access_permission_grant, inventory_role_grant)는 CREATE·UPDATE 대신 PERMISSION_CHANGE로 기록한다. 초대 취소로 함께 삭제하는 역할·권한 행은 계정의 DELETE 한 건으로 기록한다(rule_app_user_13). |
| `rule_audit_trail_12` | 업무 검증 | `action_type, target_table_name, target_record_id, menu_code` | 사용자가 저장된 파일(첨부·증적·FDS/DDS 파일·VA 첨부·규정 원문 등 file_asset)을 내려받으면 FILE_DOWNLOAD를 target_table_name=file_asset, target_record_id=file_id로 기록한다. menu_code는 영역 매핑(파일은 연결 대상 업무의 코드)을 따른다. PDF를 생성하면 REPORT_GENERATE, 생성 결과(report_generation)를 내려받으면 REPORT_DOWNLOAD를 기록하므로 생성 직후 내려받으면 두 행이 남는다. 데이터 내보내기는 EXPORT로 기록하며 미리보기는 기록하지 않는다. |
| `rule_audit_trail_13` | 업무 검증 | `project_id` | 서버가 기록 대상이 속한 프로젝트를 찾아 project_id에 저장한다. validation_project 자체의 기록은 그 프로젝트 ID를, 프로젝트에 속한 업무 행의 기록은 그 행의 프로젝트를 저장한다. 전자서명은 서명 대상, 연결(traceability_link·evidence_link 등)은 연결 대상, AI 작업·결과는 작업의 프로젝트를 따른다. 권한 부여(access_permission_grant·group_role)는 scope_type=PROJECT이면 그 프로젝트, 메뉴(MENU)·전역(GLOBAL) 권한이면 NULL이다. 계정·조직·그룹·인증·시스템 인벤토리·라이브러리·파일 자산처럼 프로젝트에 속하지 않는 기록은 NULL이다. 단 파일 다운로드(FILE_DOWNLOAD)는 menu_code와 같이 연결 대상 업무의 프로젝트를 저장한다(rule_audit_trail_12). 대상 행을 삭제한 뒤 남기는 삭제 기록도 삭제 전 행의 프로젝트를 저장한다. 컬럼 추가 전의 기존 기록은 채우지 않고 NULL로 둔다. |
| `ck_audit_trail_target_pair` | CHECK | `target_table_name, target_record_id` | CHECK ((target_table_name IS NULL AND target_record_id IS NULL) OR (target_table_name IS NOT NULL AND target_record_id IS NOT NULL)) |

#### 업무 규칙

LOGIN_FAILED는 플랫폼이 로그인을 거부한 이벤트다. SSO는 IdP 인증은 통과했으나 플랫폼이 거부한 경우, LOCAL은 비밀번호 불일치 또는 플랫폼이 거부한 경우다. 매칭되는 계정이 없으면 actor_type=ANONYMOUS·actor_id NULL로, 계정은 있으나 비밀번호 불일치·INACTIVE·LOCKED·SYSTEM 계정이면 actor_type=USER·해당 actor_id로 기록한다. ACCOUNT_LOCKED는 app_user.status가 LOCKED로 바뀔 때, PASSWORD_CHANGE는 LOCAL 계정의 로그인 비밀번호(password_hash)를 변경할 때 기록한다. ACCOUNT_LOCKED는 잠금을 일으킨 로그인 실패와 같은 행위자(actor_type=USER, actor_id=잠긴 계정)로 menu_code=AUTH에 기록한다.

menu_code=SYSTEM_PROCESS는 사람이 아닌 행위자(actor_type=SYSTEM·BATCH)가 남기는 모든 기록에 사용한다. 초기 데이터 시드, 스케줄 배치, 파일 검사 Worker의 검사 상태 전환, 파일 연결 예약(file_link_request)에 따른 자동 연결, 자동 재시도가 모두 해당한다. 이때 업무 영역은 target_table_name·target_record_id로 식별하고, 사용자가 시작한 원래 화면은 같은 대상의 사용자 감사 기록(예: 업로드 완료 기록)으로 이어서 찾는다. 사용자가 화면에서 수행한 변경(USER)과 ANONYMOUS 이벤트에는 SYSTEM_PROCESS를 사용하지 않는다(ck_audit_trail_10).

영역 매핑(USER·ANONYMOUS 행위 기준. SYSTEM·BATCH 행위는 SYSTEM_PROCESS): 계정·그룹·권한(app_user, role, user_role, user_group, user_group_member, group_role, access_permission_grant, inventory_role_grant)과 organization, 초대 메일 링크(email_link_token, purpose=INVITATION), 관리자가 보낸 로그인 비밀번호 재설정 메일 링크(email_link_token, purpose=LOGIN_PASSWORD_RESET), 점검 모드 이력(maintenance_window)은 ACCOUNTS, user_signature_credential·login_session, 서명 비밀번호 재설정 메일 링크(email_link_token, purpose=SIGNATURE_PASSWORD_RESET), 본인이 요청한 로그인 비밀번호 재설정 메일 링크(email_link_token, purpose=LOGIN_PASSWORD_RESET)와 로그인·서명 인증 이벤트는 AUTH, system_asset·system_asset_revision은 INVENTORY, library_item·validation_category·regulatory_source·regulatory_clause·library_item_regulation은 LIBRARY, validation_project·project_system_baseline·project_member·project_activity·project_party·project_activity_assignment·project_closure_request·project_workflow_config와 활동 마스터(validation_activity·activity_dependency)는 PROJECT로 기록한다. 업무 항목·문서는 해당 활동 코드(VP·VA·QIA·URS·FDS_GROUP·FRA·DQ·IQ·OQ·PQ·VSR)를 사용하며 requirement_regulation은 URS, fds_spec·dds_spec은 FDS_GROUP이다. 결재(workflow_instance·workflow_step·workflow_step_assignee·approval_action)는 결재 대상 업무의 영역 코드(인벤토리는 INVENTORY, 프로젝트 종료 요청은 PROJECT)를 따른다. 일탈(deviation·deviation_action_round·deviation_completion_revision)은 원본 수행의 IQ·OQ·PQ, 증적(evidence_link)과 파일(file_asset·file_link_request)은 연결 대상 업무의 코드(프로젝트 외 업로드는 LIBRARY), 업로드 완료 기록(file_scan_job)은 연결 대상이 정해지기 전이므로 file_scan_job.project_id가 있으면 PROJECT, 없으면(규정 원문 등 프로젝트 외 업로드) LIBRARY, traceability_link는 연결을 저장한 화면의 코드(RTM 화면은 DASHBOARD)를 사용한다. deliverable_document·deliverable_revision·deliverable_section은 해당 활동 코드, report_generation은 DELIVERABLE이면 대상 산출물의 활동 코드(VP PDF는 VP), DEVIATION이면 일탈 원본 수행의 단계(IQ·OQ·PQ), AUDIT_TRAIL이면 AUDIT_TRAIL, AI 작업·결과·검출(ai_generation_job·ai_generation_result·ai_result_item·ai_sensitive_detection)는 생성 대상 업무의 활동 코드를 사용하고, 감사대응 챗봇(ai_chat_session·ai_chat_message·ai_chat_citation)과 챗봇 질문의 검출 행(chat_message_id가 있는 ai_sensitive_detection)은 PROJECT를 사용한다. electronic_signature는 서명 대상(target_table_name)의 영역 코드를 따른다(예: 결재선 적용은 PROJECT, 인벤토리는 INVENTORY, 일탈 완료·종료는 원본 수행의 IQ·OQ·PQ). 감사기록 조회·내보내기는 AUDIT_TRAIL이다.

전자서명 비밀번호 관련 이벤트는 대상 테이블을 user_signature_credential로, 대상 레코드를 해당 credential_id로 기록하며 old_values/new_values에 해시·원문을 포함하지 않는다.

[↑ 맨 위로](#top)

---

## File

<a id="table-file_asset"></a>
### 16. 파일 자산 (`file_asset`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자 첨부파일, 증적파일, 생성 리포트 및 데이터 내보내기 파일의 저장 메타데이터 관리 |
| Primary Key | `file_id` |
| 주요 참조(FK) | `uploader_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 파일 유형 및 연결 대상의 보존정책에 따라 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 183 | 파일 ID | `file_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 첨부파일 메타데이터 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 184 | 업로드자 ID | `uploader_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 사용자 업로드 파일은 업로드자, 서버가 생성한 파일은 생성을 요청한 사용자, 정기 배치 생성 파일은 SYSTEM 계정의 user_id를 저장한다 | `00000000-0000-0000-0000-000000000001` |
| 185 | 원본 파일명 | `original_file_name` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 업로드 당시 파일명 | `sample_document.pdf` |
| 186 | 저장 파일경로 | `stored_file_path` | `text` | N | N | - | Y | - | N | N | N | Y | 스토리지 저장 경로/S3 Key | `documents/2026/08/sample_001.pdf` |
| 187 | 파일 구분 | `file_category` | `varchar(30)` | N | N | - | Y | `'ATTACHMENT'` | N | Y | N | Y | 파일 업무 구분. ATTACHMENT, EVIDENCE, REPORT, EXPORT | `REPORT` |
| 188 | 파일 용량 | `file_size_bytes` | `bigint` | N | N | - | Y | `0` | N | N | N | Y | 파일 크기 (Byte) | `1048576` |
| 189 | MIME 타입 | `mime_type` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 첨부 파일 형식. 미확인 시 NULL 허용 | `application/pdf` |
| 190 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T16:30:00Z` |
| 191 | 파일 내용 해시 | `content_hash` | `varchar(64)` | N | N | - | Y | - | N | N | N | Y | 저장 완료한 파일 원본 바이트의 SHA-256 소문자 64자리. 서버가 계산·검증한다. | - |
| 192 | 저장소 객체 버전 | `storage_version_id` | `varchar(255)` | N | N | - | N | - | N | N | N | Y | 버전형 저장소의 정확한 객체 버전 ID. 버전 기능이 없으면 NULL이며 stored_file_path의 덮어쓰기를 금지한다. | - |
| 193 | 파일 생성 출처 | `file_origin` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | UPLOAD / SYSTEM_GENERATED. 서버가 실제 생성 경로로 지정하며 사용자 업로드는 검사 통과 및 검사 작업 연결 필수. file_category와 구분한다 | `UPLOAD` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_file_hash` | CHECK | `content_hash` | CHECK (content_hash ~ '^[0-9a-f]{64}$') |
| `ck_file_size` | CHECK | `file_size_bytes` | CHECK (file_size_bytes >= 0) |
| `ck_file_origin` | CHECK | `file_origin` | CHECK (file_origin IN ('UPLOAD','SYSTEM_GENERATED')) |
| `rule_file_asset_scan` | 업무 검증 | `file_origin, file_id` | UPLOAD는 위협 미검출 완료한 file_scan_job의 result_file_id와 연결하여 등록하고 해시·크기·업로드자·파일명·파일 구분의 일치를 검증한다. |
| `rule_file_asset_origin` | 업무 검증 | `file_origin` | SYSTEM_GENERATED는 서버 내부 생성 경로가 확인된 경우에만 허용하며 사용자 입력의 출처·파일 구분으로 검사 생략을 결정하지 않는다. |
| `ck_file_category` | CHECK | `file_category` | CHECK (file_category IN ('ATTACHMENT','EVIDENCE','REPORT','EXPORT')) |

#### 업무 규칙

VA·FDS·DDS 첨부 및 시험 증적은 파일 ID로 연결한다. 파일 교체 이력은 연결 대상의 개정/수행 회차에 보존한다.

승인 당시 첨부는 다른 파일로 덮어쓰지 않는다.

파일 저장과 서버 해시 검증이 완료된 경우에만 사용 가능한 file_asset을 생성한다. 사용자 업로드는 file_origin=UPLOAD로 기록하며, 추가로 file_scan_job의 최신 회차가 COMPLETED 및 NO_THREATS_FOUND이고 검사한 원본과 저장 파일의 바이트가 같아야 한다. 파일 자산 생성과 검사 작업의 result_file_id 연결은 같은 트랜잭션으로 확정한다. 검사 대기·진행·실패·검사 불가·위협 발견 파일은 이 테이블에 사용 가능한 파일로 등록하지 않는다.

file_origin은 서버가 실제 파일 생성 경로를 확인하여 지정한다. 신뢰된 서버 내부 처리로 생성한 PDF·내보내기 파일은 SYSTEM_GENERATED로 기록하고 사용자 업로드 검사 작업 없이 등록할 수 있다. 생성에 사용하는 외부 업로드 파일은 먼저 검사를 통과해야 한다. 사용자 업로드 파일은 file_category가 REPORT 또는 EXPORT여도 UPLOAD이며 검사 대상이다.

메타데이터만 존재하거나 검사·등록이 완료되지 않은 업로드는 업무 첨부, 다운로드·미리보기, 문서 파싱·AI 입력, 증적·승인·보고서 완료에 사용하지 않는다. VA·FDS·DDS, 규정 원문, 증적 및 문서의 파일 참조는 이 등록 조건을 충족한 file_id만 연결한다.

교체는 새 file_id와 새 저장 객체로 처리한다. 보존 기간에는 원본 바이트와 경로·버전·해시를 유지하고 객체 덮어쓰기·삭제를 차단한다. 저장소 버전이 있으면 조회 시 그 버전을 지정한다. 같은 내용의 서로 다른 첨부는 허용하므로 content_hash는 UNIQUE가 아니다. 파일 다운로드는 연결된 업무 대상의 조회 권한을 검사하며 업로드자라는 이유만으로 다른 업무 자료의 접근권한을 부여하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-file_scan_job"></a>
### 17. 파일 악성코드 검사 작업 (`file_scan_job`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자 업로드 파일의 격리 저장 정보, 악성코드 검사 회차·결과 및 검사 통과 후 파일 자산 등록 연결 |
| Primary Key | `scan_job_id` |
| 주요 참조(FK) | `previous_scan_job_id, project_id, uploaded_by, requested_by, result_file_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 검사 회차·판정·파일 등록 이력은 감사 가능 기간 보존. 격리 원본은 검사 결과와 별도의 격리 파일 보존·삭제 정책에 따라 관리 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 194 | 검사 작업 ID | `scan_job_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 검사 한 회차의 고유 식별자. 큐 전달·결과 수신의 중복 처리 방지 기준 | `00000000-0000-0000-0000-000000000001` |
| 195 | 업로드 ID | `upload_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | 서버가 발급한 한 업로드의 논리 식별자. 같은 원본의 재시도 회차는 동일 값을 유지하며 별도 테이블 FK가 아니다 | `00000000-0000-0000-0000-000000000001` |
| 196 | 검사 회차 | `attempt_no` | `integer` | N | N | - | Y | `1` | N | Y | N | Y | 최초 검사는 1. 재시도·재검사는 같은 upload_id의 다음 회차로 추가하며 메시지 중복 수신만으로 증가시키지 않는다 | `1` |
| 197 | 이전 검사 작업 ID | `previous_scan_job_id` | `uuid` | N | Y | `file_scan_job.scan_job_id` | N | - | Y | Y | N | Y | 재시도·재검사의 직전 회차. 최초 회차는 NULL이며 직전 작업에서 여러 후속 회차가 갈라지지 않는다 | `00000000-0000-0000-0000-000000000001` |
| 198 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | N | - | N | Y | N | Y | 프로젝트 첨부이면 해당 프로젝트. 규정 원문 등 프로젝트 외 업로드는 NULL을 허용하며 별도 메뉴·자료 접근권한을 검증한다 | `00000000-0000-0000-0000-000000000001` |
| 199 | 업로드자 ID | `uploaded_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 원본 업로드를 수행한 사용자. 자동 재시도에서도 최초 업로드자를 유지한다 | `00000000-0000-0000-0000-000000000001` |
| 200 | 원본 파일명 | `original_file_name` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 업로드 당시 파일명. 파일 자산 등록 시 동일 값을 사용한다 | `design_document.pdf` |
| 201 | 격리 저장소명 | `storage_bucket` | `varchar(255)` | N | N | - | Y | - | N | Y | N | Y | 검사 원본이 저장된 버킷 또는 저장소 식별자. 접속 비밀정보와 서명 URL은 저장하지 않는다 | `upload-quarantine-example` |
| 202 | 격리 파일경로 | `stored_file_path` | `text` | N | N | - | Y | - | N | Y | N | Y | 해당 업로드에 고유한 격리 객체 경로. 업무용 다운로드 경로로 노출하지 않는다 | `uploads/sample-upload/design_document.pdf` |
| 203 | 격리 객체 버전 | `storage_version_id` | `varchar(255)` | N | N | - | N | - | N | Y | N | Y | 검사한 정확한 객체 버전. 버전 미지원 저장소는 NULL이며 원본 경로의 덮어쓰기를 금지한다 | - |
| 204 | 원본 내용 해시 | `content_hash` | `varchar(64)` | N | N | - | N | - | N | N | N | Y | 서버 또는 신뢰된 검사 처리에서 확인한 원본 바이트의 SHA-256 소문자 64자리. 확인 전 NULL이며 위협 미검출 완료 시 필수 | - |
| 205 | 파일 용량 | `file_size_bytes` | `bigint` | N | N | - | Y | - | N | N | N | Y | 저장 완료한 원본의 실제 바이트 크기 | `1048576` |
| 206 | MIME 타입 | `mime_type` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 확인한 원본 파일 형식. 사용자 입력값만으로 파일 유형을 신뢰하지 않는다. 검사했지만 형식을 판별하지 못하면 application/octet-stream, 아직 확인 전이면 NULL | `application/pdf` |
| 207 | 파일 구분 | `file_category` | `varchar(30)` | N | N | - | Y | - | N | N | N | Y | ATTACHMENT / EVIDENCE / REPORT / EXPORT. 업무 목적 구분이며 검사 생략 근거로 사용하지 않는다 | `ATTACHMENT` |
| 208 | 작업 상태 | `job_status` | `varchar(20)` | N | N | - | Y | `'PENDING'` | N | Y | N | Y | PENDING / PROCESSING / COMPLETED / FAILED / CANCELLED. COMPLETED는 검사가 종료되었다는 뜻이며 사용 허용 여부는 scan_result로 판단한다 | `PENDING` |
| 209 | 검사 결과 | `scan_result` | `varchar(30)` | N | N | - | N | - | N | Y | N | Y | NO_THREATS_FOUND / THREATS_FOUND / UNSCANNABLE. 위협 미검출·위협 발견·검사 불가를 구분하며 완료 전 또는 기술 실패·취소이면 NULL | `NO_THREATS_FOUND` |
| 210 | 검사 서비스·엔진명 | `scanner_name` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 해당 회차에 지정한 검사 서비스 또는 엔진의 식별자. 특정 제품에 종속하지 않는다 | `MALWARE_SCANNER` |
| 211 | 검사 엔진 버전 | `scanner_version` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 실제 사용한 엔진 버전. 검사 서비스가 제공하지 않으면 NULL을 허용한다 | - |
| 212 | 탐지 정보 버전 | `signature_version` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 검사에 사용한 악성코드 탐지 정보의 버전. 제공되지 않으면 NULL을 허용한다 | - |
| 213 | 검사 서비스 요청 ID | `scanner_request_id` | `varchar(255)` | N | N | - | N | - | N | Y | N | Y | 검사 서비스가 발급한 실행·요청 식별자. 결과를 작업·원본 객체와 대조할 때 사용한다 | - |
| 214 | 검사 상세 결과 | `scan_details` | `jsonb` | N | N | - | N | - | N | N | Y | Y | provider_result(앞의 stream: 표시를 뗀 clamd 응답 원문. 예: OK, <악성코드명> FOUND, ERROR. 플랫폼 판정은 scan_result), reason_code(UNSCANNABLE의 세부 사유: FORMAT_MISMATCH, ENCRYPTED, UNSUPPORTED_EXTENSION, SOURCE_MISMATCH, ENGINE_UNSCANNABLE, SIZE_LIMIT_EXCEEDED, MACRO_FOUND. file_link_request.failure_code의 차단 사유로 이어진다), format_detail(형식 불일치 설명), engine_reason_code(검사 엔진이 준 원래 사유), threat_names, report_reference 등 확인 가능한 검사 근거. 비밀번호·토큰·서명 URL·파일 본문은 제외한다 | `{"provider_result":"OK","threat_names":[]}` |
| 215 | 검사 요청자 ID | `requested_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 검사 회차를 요청한 주체. 업로드 직후 자동 등록하는 최초 회차는 업로드자(uploaded_by), 수동 재검사는 요청 사용자, 자동 재시도는 SYSTEM 계정의 user_id를 저장한다 | `00000000-0000-0000-0000-000000000001` |
| 216 | 검사 요청 시각 | `requested_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | Y | N | Y | 해당 검사 회차를 등록한 시각 | `2026-09-18T01:00:00Z` |
| 217 | 검사 시작 시각 | `started_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 해당 회차의 검사를 시작한 시각. 실행 전 실패·취소이면 NULL 가능 | `2026-09-18T01:00:05Z` |
| 218 | 검사 종료 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 완료·실패·취소를 확정한 시각. 파일 자산 등록 시각과 구분한다 | `2026-09-18T01:00:20Z` |
| 219 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 작업 상태·검사 결과 또는 결과 파일 연결의 최종 변경 시각 | `2026-09-18T01:00:21Z` |
| 220 | 오류 코드 | `error_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | FAILED의 기술 오류 코드. 사용 값(참고 목록이며 CHECK로 제한하지 않음): SOURCE_NOT_FOUND(격리 원본 없음), SOURCE_READ_FAILED(원본 읽기 실패), SCANNER_UNAVAILABLE(검사 엔진 연결 실패), SCAN_TIMEOUT(검사 응답 시간 초과), SCANNER_ERROR(검사 엔진 오류 응답), WORKER_IO_FAILED(Worker 임시 파일 처리 실패), PROCESSING_STALLED(처리 중 상태로 제한 시간(처리 정책)을 넘긴 회차를 점검 작업이 실패로 기록). 자동으로 다시 시도하며 최대 시도 횟수(처리 정책)를 모두 실패하면 연결 예약은 file_link_request.failure_code=SCAN_FAILED로 차단한다. 위협 발견은 기술 오류가 아니며 scan_result로 기록한다 | `SCAN_TIMEOUT` |
| 221 | 오류 메시지 | `error_message` | `text` | N | N | - | N | - | N | N | Y | Y | 기술 실패 상세 사유. 비밀정보·서명 URL·파일 본문을 포함하지 않는다 | `검사 응답시간 초과` |
| 222 | 등록 파일 ID | `result_file_id` | `uuid` | N | Y | `file_asset.file_id` | N | - | Y | Y | N | Y | 위협 미검출 후 원본 동일성을 확인하여 등록한 파일 자산. 등록 전에는 NULL이며 같은 업로드에서 한 회차만 연결한다 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_file_scan_attempt` | UNIQUE | `upload_id, attempt_no` | UNIQUE (upload_id, attempt_no) |
| `uq_file_scan_active` | UNIQUE | `upload_id` | UNIQUE (upload_id) WHERE job_status IN ('PENDING','PROCESSING') |
| `uq_file_scan_published` | UNIQUE | `upload_id` | UNIQUE (upload_id) WHERE result_file_id IS NOT NULL |
| `uq_file_scan_source` | UNIQUE | `storage_bucket, stored_file_path, storage_version_id` | UNIQUE (storage_bucket, stored_file_path, COALESCE(storage_version_id, '')) WHERE attempt_no=1 |
| `ck_file_scan_attempt` | CHECK | `attempt_no, previous_scan_job_id, scan_job_id` | CHECK ((attempt_no=1 AND previous_scan_job_id IS NULL) OR (attempt_no>1 AND previous_scan_job_id IS NOT NULL AND previous_scan_job_id<>scan_job_id)) |
| `ck_file_scan_status` | CHECK | `job_status` | CHECK (job_status IN ('PENDING','PROCESSING','COMPLETED','FAILED','CANCELLED')) |
| `ck_file_scan_result` | CHECK | `scan_result` | CHECK (scan_result IS NULL OR scan_result IN ('NO_THREATS_FOUND','THREATS_FOUND','UNSCANNABLE')) |
| `ck_file_scan_result_state` | CHECK | `job_status, scan_result, completed_at` | CHECK ((job_status IN ('PENDING','PROCESSING') AND scan_result IS NULL AND completed_at IS NULL) OR (job_status='COMPLETED' AND scan_result IS NOT NULL AND completed_at IS NOT NULL) OR (job_status IN ('FAILED','CANCELLED') AND scan_result IS NULL AND completed_at IS NOT NULL)) |
| `ck_file_scan_started` | CHECK | `job_status, started_at` | CHECK (job_status NOT IN ('PROCESSING','COMPLETED') OR started_at IS NOT NULL) |
| `ck_file_scan_time` | CHECK | `requested_at, started_at, completed_at` | CHECK ((started_at IS NULL OR started_at>=requested_at) AND (completed_at IS NULL OR completed_at>=requested_at) AND (started_at IS NULL OR completed_at IS NULL OR completed_at>=started_at)) |
| `ck_file_scan_size` | CHECK | `file_size_bytes` | CHECK (file_size_bytes>=0) |
| `ck_file_scan_hash` | CHECK | `content_hash` | CHECK (content_hash IS NULL OR content_hash ~ '^[0-9a-f]{64}$') |
| `ck_file_scan_clean_hash` | CHECK | `scan_result, content_hash` | CHECK (scan_result IS NULL OR scan_result<>'NO_THREATS_FOUND' OR content_hash IS NOT NULL) |
| `ck_file_scan_version` | CHECK | `storage_version_id` | CHECK (storage_version_id IS NULL OR length(storage_version_id)>0) |
| `ck_file_scan_category` | CHECK | `file_category` | CHECK (file_category IN ('ATTACHMENT','EVIDENCE','REPORT','EXPORT')) |
| `ck_file_scan_failed` | CHECK | `job_status, error_code` | CHECK (job_status<>'FAILED' OR error_code IS NOT NULL) |
| `ck_file_scan_publish` | CHECK | `result_file_id, job_status, scan_result, content_hash` | CHECK (result_file_id IS NULL OR (job_status='COMPLETED' AND scan_result IS NOT NULL AND scan_result='NO_THREATS_FOUND' AND content_hash IS NOT NULL)) |
| `rule_file_scan_chain` | 업무 검증 | `upload_id, attempt_no, previous_scan_job_id` | 이전 회차는 같은 upload_id의 attempt_no-1인 종료 행이어야 한다. 같은 업로드의 저장소·경로·버전·용량·업로드자·프로젝트·파일 구분을 유지하고 확인된 해시는 바꾸지 않는다. |
| `rule_file_scan_registration` | 업무 검증 | `result_file_id, content_hash` | 해당 업로드의 최신 회차가 위협 미검출이고 아직 등록되지 않은 경우에만 등록한다. file_asset의 file_origin=UPLOAD, 업로드자·파일명·구분·크기·해시가 검사 원본과 일치해야 한다. |
| `rule_file_scan_access` | 업무 검증 | `project_id, uploaded_by, requested_by` | 인증된 고객사에 속한 DB·저장소·사용자·프로젝트의 연결과 해당 업무의 파일 등록 권한을 검증한다. 요청에서 전달한 조직 ID·저장 경로만으로 고객사 DB나 접근권한을 결정하지 않는다. |

#### 업무 규칙

**검사 대상과 격리.** 사용자 업로드 파일은 저장 완료 후 이 테이블에 최초 검사 회차를 등록한다. 파일 유형·크기와 업로드 권한을 확인하고, 격리 원본은 검사 처리 주체에만 읽기를 허용한다. 검사 통과 및 파일 자산 등록 전에는 일반 사용자의 다운로드·미리보기, 업무 첨부, 문서 파싱·AI 입력, 승인·증적·보고서 완료에 사용할 수 없다. 사용자 업로드 파일의 file_category가 REPORT 또는 EXPORT여도 검사를 생략하지 않는다.

**작업과 판정.** 한 행은 한 검사 회차이며 PENDING에서 PROCESSING으로 전환한 뒤 COMPLETED 또는 FAILED로 종료한다. 시작 전 실패와 취소도 기록할 수 있다. COMPLETED의 NO_THREATS_FOUND만 파일 등록 후보이며, THREATS_FOUND와 UNSCANNABLE은 차단을 유지한다. 암호화·지원하지 않는 형식·검사 범위 제한 등으로 원본 전체를 검사하지 못하면 UNSCANNABLE로 기록하고 사유를 scan_details에 남긴다. 접근 오류·시간 초과·검사 서비스 장애는 FAILED로 기록한다. 알 수 없는 서비스 응답이나 결과 누락을 위협 미검출로 변환하지 않는다.

**재시도와 동시 처리.** 큐와 검사 서비스의 요청·결과에는 scan_job_id 및 검증된 고객사 연결 정보를 사용하고 원본 저장소·경로·객체 버전을 대조한다. 상태 전환은 현재 상태를 조건으로 갱신하며 중복 전달·중복 결과로 검사를 반복하거나 파일 자산을 중복 등록하지 않는다. 종료한 회차의 상태·원본·판정·검사 근거는 덮어쓰지 않는다. 기술 실패 후 다시 실행할 때는 같은 upload_id의 다음 회차를 생성한다. 검사 불가·위협 발견의 재검사는 권한 있는 요청과 사유를 기록하며 파일 내용이 바뀌면 새 upload_id로 등록한다. 이전 회차의 지연 응답으로 실패·취소를 성공으로 되돌리거나 최신 회차의 판정을 대체하지 않는다.

**작업 전달과 복구.** DB에 등록된 대기 작업은 큐 전송 실패 후에도 다시 전달할 수 있어야 한다. 제한 시간 내 결과가 없는 진행 작업은 실제 검사 실행을 확인한 후 실패 확정·다음 회차 등록으로 복구한다. 최대 시도 횟수와 실패 작업의 운영 확인 절차는 처리 정책으로 관리하며 무제한 재시도를 허용하지 않는다. 서비스 내부 재시도가 개별 회차로 제공되지 않는 경우에는 확인 가능한 요청 식별자·최종 결과만 기록하고 수신하지 않은 실행 이력을 생성하지 않는다.

**검사 원본과 등록 파일.** 검사 결과는 지정한 객체 버전 또는 덮어쓰기를 금지한 원본에만 유효하다. 위협 미검출 완료 후 업무 저장소로 복사하는 경우 최종 저장 객체의 해시·크기가 검사 원본과 같은지 확인하고 최종 경로·버전을 file_asset에 기록한다. 검사 이후 변환·편집한 파일을 같은 검사 원본으로 등록하지 않는다. 최초 검사 대상의 위치·버전은 이 테이블에서 유지한다.

**파일 등록의 일관성.** file_asset 생성, 이 회차의 result_file_id 연결, 감사기록을 같은 DB 트랜잭션으로 확정한다. 외부 저장소 작업은 DB 트랜잭션과 별개이므로 최종 저장 확인 전에는 파일을 사용 가능하게 노출하지 않는다. 같은 업로드의 최초 회차를 잠그거나 동등한 동시 처리 제어를 적용해 다음 회차 생성과 파일 등록이 동시에 확정되지 않도록 한다. 위협 미검출이어도 파일 등록이 끝나지 않았다면 result_file_id는 NULL이며 사용을 허용하지 않는다. 저장·등록 실패 시 원본 동일성을 다시 확인하여 같은 회차의 등록을 재개할 수 있고, 이때 종료된 검사 결과는 바꾸지 않는다. 등록 완료한 업로드는 이 테이블에서 추가 검사 회차를 생성하지 않는다.

**권한과 결과 신뢰.** Worker나 결과 수신 처리는 서버가 관리하는 고객사 접속 정보로 해당 DB와 저장소를 선택한다. 검사 결과의 송신 주체·실행 식별·원본 객체를 검증하고 사용자 입력으로 판정을 확정하지 않는다. 검사 통과는 파일 접근권한이나 업무 승인 완료를 의미하지 않으며 실제 연결·다운로드 시 기존 업무 권한을 다시 검사한다.

**이력과 보존.** 검사 요청·상태 전환·최종 판정·파일 등록은 Audit Trail에 기록한다. 보존 대상 파일에 연결한 검사 결과는 해당 파일의 감사 가능 기간 동안 유지한다. 미등록·악성·검사 불가 원본의 삭제 여부와 기간은 격리 파일 정책으로 관리하고, 원본을 정리하더라도 검사 결과와 처리 사유를 보존한다. 격리 원본에 승인 증적의 장기 잠금 정책을 일괄 적용하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-evidence_link"></a>
### 18. 증적 파일 연결 (`evidence_link`)

| 항목 | 정의 |
|---|---|
| 설명 | 문서·시험 항목과 증적 파일 간 N:M 연결 관리 |
| Primary Key | `evidence_link_id` |
| 주요 참조(FK) | `project_id, file_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 223 | 증적 연결 ID | `evidence_link_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 문서·시험 항목과 증적 파일 간 연결 고유 식별자. deleted_at IS NULL인 행에 (project_id, file_id, target_entity_type, target_entity_id, evidence_type) 중복을 허용하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 224 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 증적 연결이 속한 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 225 | 파일 ID | `file_id` | `uuid` | N | Y | `file_asset.file_id` | Y | - | N | Y | N | Y | 연결되는 증적 파일 ID | `00000000-0000-0000-0000-000000000001` |
| 226 | 대상 엔터티 유형 | `target_entity_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | REQUIREMENT / FDS_SPEC / DDS_SPEC / VP_PLAN / QIA_MODULE_ITEM / VENDOR_AUDIT / DQ_ITEM / FRA_ITEM / IQ_ITEM / OQ_ITEM / PQ_ITEM / IQ_EXECUTION / OQ_EXECUTION / PQ_EXECUTION / IQ_STEP_EXECUTION / OQ_STEP_EXECUTION / PQ_STEP_EXECUTION / VSR_ASSESSMENT / DEVIATION / DELIVERABLE_REVISION | `IQ_STEP_EXECUTION` |
| 227 | 대상 엔터티 ID | `target_entity_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | target_entity_type에 해당하는 테이블의 PK값. 다형 참조이므로 물리 FK는 설정하지 않음 | `00000000-0000-0000-0000-000000000001` |
| 228 | 증적 유형 | `evidence_type` | `varchar(50)` | N | N | - | Y | `'TEST_RESULT'` | N | Y | N | Y | TEST_RESULT, SCREENSHOT, LOG, REPORT, APPROVAL_DOCUMENT | `TEST_RESULT` |
| 229 | 증적 설명 | `description` | `text` | N | N | - | N | - | N | N | N | Y | 증적 파일의 내용 및 연결 목적 | `IQ 수행 결과 화면 캡처` |
| 230 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 증적 연결 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 231 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 증적 연결을 생성한 사용자 ID | `00000000-0000-0000-0000-000000000001` |
| 232 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 증적 연결 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 233 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 증적 연결을 최종 수정한 사용자 ID | `00000000-0000-0000-0000-000000000001` |
| 234 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 증적 연결 소프트 삭제 시각 | `2026-09-02T10:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_evidence_link_1` | UNIQUE | `project_id, file_id, target_entity_type, target_entity_id, evidence_type, deleted_at` | UNIQUE (project_id,file_id,target_entity_type,target_entity_id,evidence_type) WHERE deleted_at IS NULL |
| `rule_evidence_link_2` | 업무 검증 | - | 대상 유형별 실제 PK·동일 프로젝트·정확한 개정을 검사한다. 다형 참조를 물리 FK로 표시하지 않는다. |
| `rule_evidence_link_3` | 업무 검증 | - | 절차별 첨부는 각 IQ/OQ/PQ_STEP_EXECUTION에, 회차 전체 첨부는 각 EXECUTION에 연결한다. VA 첨부는 vendor_audit 개정 행(audit_id)에 VENDOR_AUDIT로 여러 개 연결하고 evidence_type은 REPORT로 한다. VA를 새로 개정하면 이전 개정의 연결을 같은 file_id로 새 개정에 복사하고 이전 개정의 연결은 그대로 둔다. 승인된 대상의 첨부는 덮어쓰지 않는다. |
| `rule_evidence_link_4` | 업무 검증 | `file_id` | file_asset의 등록 조건을 충족한 파일만 연결한다. UPLOAD이면 위협 미검출 검사와 등록 파일의 원본 동일성을 확인하며 격리 경로·검사 작업 ID를 file_id 대신 사용하지 않는다. |
| `ck_evidence_link_target_type` | CHECK | `target_entity_type` | CHECK (target_entity_type IN ('REQUIREMENT','FDS_SPEC','DDS_SPEC','VP_PLAN','QIA_MODULE_ITEM','VENDOR_AUDIT','DQ_ITEM','FRA_ITEM','IQ_ITEM','OQ_ITEM','PQ_ITEM','IQ_EXECUTION','OQ_EXECUTION','PQ_EXECUTION','IQ_STEP_EXECUTION','OQ_STEP_EXECUTION','PQ_STEP_EXECUTION','VSR_ASSESSMENT','DEVIATION','DELIVERABLE_REVISION')) |
| `ck_evidence_link_type` | CHECK | `evidence_type` | CHECK (evidence_type IN ('TEST_RESULT','SCREENSHOT','LOG','REPORT','APPROVAL_DOCUMENT')) |

#### 업무 규칙

FDS/DDS의 대표 첨부는 해당 테이블의 file_id가 원본이다. 동일 대표 첨부를 여기서 별도 원본으로 중복 편집하지 않는다.

IQ/OQ/PQ 절차 증적과 VA 첨부를 새로 업로드하면 file_link_request(EVIDENCE)로 먼저 예약하고, 파일 검사를 통과하면 그 예약에 따라 이 테이블의 행을 만든다. 개정 시 기존 증적을 새 개정에 이어 붙이거나 이미 등록된 파일을 다른 대상에 붙이는 경우는 기존 file_id로 직접 연결한다.

[↑ 맨 위로](#top)

---

<a id="table-file_link_request"></a>
### 19. 파일 연결 예약 (`file_link_request`)

| 항목 | 정의 |
|---|---|
| 설명 | 업로드한 파일을 검사 통과 후 어느 업무 대상에 연결할지 먼저 기록하는 예약. 파일 검사 Worker가 통과 시 자동으로 연결 |
| Primary Key | `link_request_id` |
| 주요 참조(FK) | `project_id, file_id, evidence_link_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 235 | 예약 ID | `link_request_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 파일 연결 예약 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 236 | 업로드 ID | `upload_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | file_scan_job.upload_id. 재검사하면 scan_job_id가 바뀌므로 검사 회차가 아닌 업로드 기준으로 예약한다. 테이블 키가 아니므로 물리 FK를 두지 않는다 | `00000000-0000-0000-0000-000000000001` |
| 237 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연결 대상이 속한 프로젝트 | `00000000-0000-0000-0000-000000000001` |
| 238 | 연결 방식 | `link_kind` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | EVIDENCE=evidence_link 행 생성, PRIMARY_FILE=대상 행의 file_id 채움 | `EVIDENCE` |
| 239 | 대상 엔터티 유형 | `target_entity_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | EVIDENCE: IQ_STEP_EXECUTION / OQ_STEP_EXECUTION / PQ_STEP_EXECUTION / VENDOR_AUDIT. PRIMARY_FILE: FDS_SPEC / DDS_SPEC | `IQ_STEP_EXECUTION` |
| 240 | 대상 엔터티 ID | `target_entity_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | 대상 행 PK. 다형 참조이므로 물리 FK를 두지 않는다(evidence_link와 같은 방식) | `00000000-0000-0000-0000-000000000001` |
| 241 | 증적 유형 | `evidence_type` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | EVIDENCE일 때 필수이며 evidence_link.evidence_type과 같은 값(VA 첨부는 REPORT). PRIMARY_FILE은 NULL | `TEST_RESULT` |
| 242 | 증적 설명 | `description` | `text` | N | N | - | N | - | N | N | N | Y | EVIDENCE일 때만 사용하며 연결 시 evidence_link.description으로 옮긴다. PRIMARY_FILE은 NULL | `IQ 절차 3 결과 화면 캡처` |
| 243 | 예약 상태 | `request_status` | `varchar(20)` | N | N | - | Y | `'WAITING'` | N | Y | N | Y | WAITING=검사 대기, LINKED=연결 완료, BLOCKED=검사에서 차단(file_asset 없음), FAILED=파일은 통과했으나 연결 실패(대상 잠김 등), CANCELLED=사용자 취소 또는 대상 초안 삭제 | `WAITING` |
| 244 | 연결 파일 ID | `file_id` | `uuid` | N | Y | `file_asset.file_id` | N | - | N | Y | N | Y | 검사를 통과해 연결한 파일. LINKED에서 필수 | `00000000-0000-0000-0000-000000000001` |
| 245 | 생성 증적 연결 ID | `evidence_link_id` | `uuid` | N | Y | `evidence_link.evidence_link_id` | N | - | N | Y | N | Y | EVIDENCE로 연결해 만든 evidence_link 행. EVIDENCE이고 LINKED이면 필수 | `00000000-0000-0000-0000-000000000001` |
| 246 | 연결 완료 시각 | `linked_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 업무 대상에 연결을 완료한 시각. LINKED에서 필수 | `2026-09-01T10:05:00Z` |
| 247 | 실패 사유 코드 | `failure_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 차단·실패 사유 코드. BLOCKED(파일 검사를 통과하지 못해 다시 업로드해야 함): THREATS_FOUND, ENCRYPTED, FORMAT_MISMATCH, UNSUPPORTED_EXTENSION, SOURCE_MISMATCH, ENGINE_UNSCANNABLE, SIZE_LIMIT_EXCEEDED, MACRO_FOUND, SCAN_FAILED, SCAN_CANCELLED. FAILED(파일은 정상이지만 업무에 연결하지 못함): TARGET_NOT_FOUND, TARGET_LOCKED, FILE_NOT_FOUND, FILE_PROJECT_MISMATCH, FILE_CATEGORY_MISMATCH. BLOCKED·FAILED에서 필수이며 화면에 사용자에게 보여 줄 사유로 사용한다(ck_file_link_failure_code) | - |
| 248 | 실패 사유 | `failure_message` | `text` | N | N | - | N | - | N | N | N | Y | 차단·실패 사유 설명 | - |
| 249 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 예약 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 250 | 예약자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 예약한 사용자. 해당 파일을 업로드한 사용자와 같아야 한다 | `00000000-0000-0000-0000-000000000001` |
| 251 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 예약 최종 수정 시각(UTC) | `2026-09-01T10:05:00Z` |
| 252 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 예약 상태를 마지막으로 바꾼 주체. Worker가 바꾸면 SYSTEM 계정의 user_id | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_file_link_request_upload` | UNIQUE | `upload_id, request_status` | UNIQUE (upload_id) WHERE request_status <> 'CANCELLED' |
| `ck_file_link_kind` | CHECK | `link_kind` | CHECK (link_kind IN ('EVIDENCE','PRIMARY_FILE')) |
| `ck_file_link_target` | CHECK | `link_kind, target_entity_type` | CHECK ((link_kind='EVIDENCE' AND target_entity_type IN ('IQ_STEP_EXECUTION','OQ_STEP_EXECUTION','PQ_STEP_EXECUTION','VENDOR_AUDIT')) OR (link_kind='PRIMARY_FILE' AND target_entity_type IN ('FDS_SPEC','DDS_SPEC'))) |
| `ck_file_link_evidence_type` | CHECK | `link_kind, evidence_type, description` | CHECK ((link_kind='EVIDENCE' AND evidence_type IS NOT NULL AND evidence_type IN ('TEST_RESULT','SCREENSHOT','LOG','REPORT','APPROVAL_DOCUMENT')) OR (link_kind='PRIMARY_FILE' AND evidence_type IS NULL AND description IS NULL)) |
| `ck_file_link_status` | CHECK | `request_status` | CHECK (request_status IN ('WAITING','LINKED','BLOCKED','FAILED','CANCELLED')) |
| `ck_file_link_status_state` | CHECK | `request_status, link_kind, file_id, evidence_link_id, linked_at, failure_code` | CHECK ((request_status='WAITING' AND file_id IS NULL AND linked_at IS NULL AND failure_code IS NULL) OR (request_status='LINKED' AND file_id IS NOT NULL AND linked_at IS NOT NULL AND (link_kind<>'EVIDENCE' OR evidence_link_id IS NOT NULL)) OR (request_status='BLOCKED' AND file_id IS NULL AND failure_code IS NOT NULL) OR (request_status='FAILED' AND failure_code IS NOT NULL) OR (request_status='CANCELLED' AND linked_at IS NULL)) |
| `ck_file_link_evidence_link` | CHECK | `link_kind, evidence_link_id` | CHECK (evidence_link_id IS NULL OR link_kind='EVIDENCE') |
| `ck_file_link_failure_code` | CHECK | `request_status, failure_code` | CHECK ((failure_code IS NULL OR failure_code IN ('THREATS_FOUND','ENCRYPTED','FORMAT_MISMATCH','UNSUPPORTED_EXTENSION','SOURCE_MISMATCH','ENGINE_UNSCANNABLE','SIZE_LIMIT_EXCEEDED','MACRO_FOUND','SCAN_FAILED','SCAN_CANCELLED','TARGET_NOT_FOUND','TARGET_LOCKED','FILE_NOT_FOUND','FILE_PROJECT_MISMATCH','FILE_CATEGORY_MISMATCH')) AND (request_status <> 'BLOCKED' OR failure_code IN ('THREATS_FOUND','ENCRYPTED','FORMAT_MISMATCH','UNSUPPORTED_EXTENSION','SOURCE_MISMATCH','ENGINE_UNSCANNABLE','SIZE_LIMIT_EXCEEDED','MACRO_FOUND','SCAN_FAILED','SCAN_CANCELLED')) AND (request_status <> 'FAILED' OR failure_code IN ('TARGET_NOT_FOUND','TARGET_LOCKED','FILE_NOT_FOUND','FILE_PROJECT_MISMATCH','FILE_CATEGORY_MISMATCH'))) |
| `rule_file_link_request_1` | 업무 검증 | `created_by, upload_id, target_entity_type, target_entity_id` | 예약자는 해당 업로드를 올린 사용자(file_scan_job.uploaded_by)와 같아야 한다. 연결 대상은 존재하고 같은 프로젝트에 속하며 수정 가능한 상태여야 하고 예약자에게 대상 편집 권한이 있어야 한다. 수정 가능한 상태는 FDS·DDS·VA는 상신(REVIEW) 전, IQ/OQ/PQ 절차 수행은 상위 수행(*_execution)의 execution_status가 IN_PROGRESS일 때(결과 등록 전)이다. |
| `rule_file_link_request_2` | 업무 검증 | `request_status` | 연결 처리는 예약 행을 잠근 뒤 상태를 바꾼다. 예약 시점에 이미 검사를 통과했으면 즉시 연결하고, 아니면 Worker가 검사 통과 후 연결한다. 파일 등록(file_asset)과 업무 연결은 트랜잭션을 나눠, 연결이 실패해도 검사를 통과한 파일은 유지하고 FAILED와 사유를 남긴다. |
| `rule_file_link_request_3` | 업무 검증 | `request_status` | 사용자가 취소하면 WAITING·BLOCKED·FAILED 예약을 CANCELLED로 바꾼다. FDS·DDS 초안을 삭제(deleted_at)하거나 IQ/OQ/PQ 절차 수행의 상위 수행이 중단(ABORTED)되면 그 대상의 미연결(WAITING·BLOCKED·FAILED) 예약을 같은 트랜잭션에서 CANCELLED로 바꾼다. 사용자가 BLOCKED·FAILED 예약의 파일을 다시 업로드하면 새 예약을 만들고 이전 예약을 같은 트랜잭션에서 CANCELLED로 바꾼다. LINKED 예약은 취소하지 않는다. |
| `rule_file_link_request_4` | 업무 검증 | `target_entity_type, target_entity_id, request_status` | 대상의 상신·결과 등록 전에 WAITING·BLOCKED·FAILED 예약이 있는지 확인하고, 있으면 진행을 허용하지 않는다. BLOCKED·FAILED는 사용자가 취소하거나 다시 업로드해 해소한다. |

#### 업무 규칙

사용자는 파일 업로드 완료까지만 기다리고 악성코드·형식 검사는 Worker가 별도로 처리한다. 검사를 통과한 파일만 file_asset으로 등록한다는 원칙(rule_file_asset_scan)을 유지하기 위해 업로드와 연결 대상을 이 테이블에 먼저 기록하고, 검사를 통과하면 Worker가 EVIDENCE는 evidence_link 행을 만들고(created_by는 예약자) PRIMARY_FILE은 fds_spec·dds_spec의 file_id를 채운다.

예약 등록·취소의 감사 기록은 화면의 menu_code(USER)로, Worker의 상태 전환과 연결은 SYSTEM_PROCESS(SYSTEM·BATCH)로 남긴다. VA 첨부 중 아직 연결되지 않은 업로드의 '검사 중'·차단·실패 표시는 이 테이블의 예약 상태로 구분한다.

개정 시 기존 증적을 새 개정에 이어 붙이거나 이미 등록된 파일을 다른 대상(일탈 등)에 붙이는 경우는 업로드가 없으므로 이 테이블을 쓰지 않고 기존 file_id로 직접 연결한다. 업로드만 하고 예약하지 않은 파일의 정리 방식은 별도로 정한다.

[↑ 맨 위로](#top)

---

## System

<a id="table-system_asset"></a>
### 20. 시스템/장비 식별 정보 (`system_asset`)

| 항목 | 정의 |
|---|---|
| 설명 | 밸리데이션 대상 시스템/장비 기준 정보 (관리번호, GAMP 범주) |
| Primary Key | `system_id` |
| 주요 참조(FK) | `organization_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 253 | 시스템 ID | `system_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 시스템 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 254 | 조직 ID | `organization_id` | `uuid` | N | Y | `organization.organization_id` | Y | - | N | Y | N | Y | 시스템/장비가 소속된 고객사 또는 운영 조직 | `00000000-0000-0000-0000-000000000001` |
| 255 | 관리번호 | `management_number` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 자산/설비 관리번호 | `EQ-MES-2024-001` |
| 256 | 시스템명 | `system_name` | `varchar(200)` | N | N | - | Y | - | N | N | N | Y | 시스템/장비명 | `Sample System` |
| 257 | 대분류 | `major_category` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | validation_category의 대분류 이름. 분류표와 연결하지 않고 이름을 저장한다 | `컴퓨터시스템` |
| 258 | 중분류 | `middle_category` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 선택한 대분류에 속하는 validation_category의 중분류 이름 | `시험실분석관리` |
| 259 | 소분류 | `target_type` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 선택한 중분류에 속하는 validation_category의 소분류 이름 | `LIMS` |
| 260 | 정식 명칭 | `formal_name` | `varchar(300)` | N | N | - | N | - | N | N | N | Y | 소분류에 해당하는 시스템의 전체 명칭. 소분류를 고른 뒤 입력하는 선택 항목이며, 입력하지 않으면 NULL | `Laboratory Information Management System` |
| 261 | 담당부서 | `department_name` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 관리/운용 담당부서 | `생산기술팀` |
| 262 | 설치위치 | `location` | `varchar(200)` | N | N | - | Y | - | N | N | N | Y | 물리적/논리적 설치 장소 | `서버실 A동 3F` |
| 263 | 공급업체 | `vendor` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 장비/시스템 공급업체명 | `Sample Vendor` |
| 264 | 모델명 | `model_name` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 장비/시스템 모델명 | `FillMaster 500` |
| 265 | 비고 | `remarks` | `text` | N | N | - | N | - | N | N | N | Y | 생성 화면 1단계(기본 정보)에서 입력하는 기타 참고 사항. 선택 입력 | - |
| 266 | 용도 | `description` | `text` | N | N | - | Y | - | N | N | N | Y | 어떤 시스템인지 설명하는 용도(예: 시험실 시료·원자료를 통합 관리하는 시스템). 생성 화면 필수 입력 | `생산 공정 데이터 수집 및 제어` |
| 267 | 도입 방식 | `introduction_type` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | 시스템 도입 방식. COMMERCIAL_PACKAGE=상용 패키지, SAAS_SUBSCRIPTION=SaaS 구독, IN_HOUSE_DEVELOPMENT=자체 개발, EXISTING_SYSTEM_EXTENSION=기존 시스템 확장 | `COMMERCIAL_PACKAGE` |
| 268 | 구축 구조 | `build_structure` | `text` | N | N | - | N | - | N | N | N | Y | 솔루션 제공사와 구축사가 다른 경우 등 구축 형태 | - |
| 269 | 기존 시스템 현황 | `existing_system_status` | `text` | N | N | - | N | - | N | N | N | Y | 기존 검증 완료 여부와 이번에 추가·변경되는 구성 | - |
| 270 | 구성요소 | `components` | `text` | N | N | - | N | - | N | N | N | Y | 서버·PC·장비·소프트웨어와 사양·식별번호 | - |
| 271 | 기능 모듈 | `functional_modules` | `text` | N | N | - | N | - | N | N | N | Y | 시스템이 제공하는 업무 기능(예: 시료 접수, 시험 결과, 원자료 관리) | - |
| 272 | 연동 시스템 | `interfaces` | `text` | N | N | - | N | - | N | N | N | Y | 연결되는 시스템·장비와 주고받는 확정 데이터(예: ERP 자재 마스터 수신, 시험 결과 전송) | - |
| 273 | CS 포함 여부 | `is_cs_included` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | Computerized System 포함 여부 | `TRUE` |
| 274 | 소프트웨어 버전 | `software_version` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 컴퓨터화 시스템의 소프트웨어 버전. 인벤토리 개정번호와 구분한다. | `4.8.2` |
| 275 | 인벤토리 개정번호 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 개정 기능으로 증가하는 정수 버전. 소프트웨어 버전과 별도 | `2` |
| 276 | GAMP 범주 | `gamp_category` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 화면 선택값 CATEGORY_1/CATEGORY_3/CATEGORY_4/CATEGORY_5 (GAMP 5 소프트웨어 범주: 1=인프라 소프트웨어, 3=비구성 제품, 4=구성 제품, 5=맞춤 개발). Category 2는 GAMP 5에서 폐지되어 사용하지 않는다. 미선택은 NULL | `CATEGORY_4` |
| 277 | GxP 대상 여부 | `gxp_applicability` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | APPLICABLE=대상, NOT_APPLICABLE=비대상. 미선택은 NULL | `APPLICABLE` |
| 278 | Part 11 대상 여부 | `part11_applicability` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | APPLICABLE=대상, NOT_APPLICABLE=비대상. 미선택은 NULL | `APPLICABLE` |
| 279 | 승인 상태 | `approval_status` | `varchar(30)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT=작성중, REVIEW=검토중, APPROVAL=승인중, APPROVED=승인 완료, REAPPROVAL_REQUIRED=재승인 필요, REJECTED=반려, CANCELLED=취소. REJECTED·CANCELLED 후 수정은 revision_number를 증가시킨 새 개정으로 처리 | `DRAFT` |
| 280 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-25T00:00:00Z` |
| 281 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-25T00:00:00Z` |
| 282 | 사용·폐기 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE=사용, DISPOSED=폐기. 승인 상태와 별도 | `ACTIVE` |
| 283 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 전자서명 완료 시각 | `2026-09-01T00:00:00Z` |
| 284 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 화면에서 입력하는 사유 | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_system_asset_1` | UNIQUE | `organization_id, management_number` | UNIQUE (organization_id, management_number) |
| `ck_system_asset_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `ck_system_asset_3` | CHECK | `gxp_applicability` | CHECK (gxp_applicability IS NULL OR gxp_applicability IN ('APPLICABLE','NOT_APPLICABLE')) |
| `ck_system_asset_4` | CHECK | `part11_applicability` | CHECK (part11_applicability IS NULL OR part11_applicability IN ('APPLICABLE','NOT_APPLICABLE')) |
| `ck_system_asset_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_system_asset_6` | CHECK | `gamp_category` | CHECK (gamp_category IS NULL OR gamp_category IN ('CATEGORY_1','CATEGORY_3','CATEGORY_4','CATEGORY_5')) |
| `ck_system_asset_7` | CHECK | `approval_status` | CHECK (approval_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REAPPROVAL_REQUIRED','REJECTED','CANCELLED')) |
| `ck_system_asset_8` | CHECK | `lifecycle_status, disposed_at, disposal_reason` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0)) |
| `rule_system_asset_9` | 업무 검증 | `lifecycle_status` | DISPOSED 전환은 system_asset_revision의 DISPOSE 이벤트(폐기 전자서명 필수, rule_system_asset_revision_4)와 같은 트랜잭션으로 저장하며 disposed_at은 그 서명 시각과 같다. |
| `ck_system_asset_10` | CHECK | `introduction_type` | CHECK (introduction_type IN ('COMMERCIAL_PACKAGE','SAAS_SUBSCRIPTION','IN_HOUSE_DEVELOPMENT','EXISTING_SYSTEM_EXTENSION')) |
| `ck_system_asset_cs_fields` | CHECK | `is_cs_included, software_version, gamp_category, gxp_applicability, part11_applicability` | CHECK (is_cs_included = FALSE OR (software_version IS NOT NULL AND gamp_category IS NOT NULL AND gxp_applicability IS NOT NULL AND part11_applicability IS NOT NULL)) |

#### 업무 규칙

CS 포함(is_cs_included=TRUE)이면 소프트웨어 버전·GAMP·GxP·Part 11이 필수이다(ck_system_asset_cs_fields). 대·중·소분류에는 validation_category의 분류 이름을 저장하며 분류표와 FK로 연결하지 않는다. 분류 3단계는 선택 가능한 조합만 허용하며, 분류표에 있는 조합인지는 저장할 때 서버가 검사한다.

연결 프로젝트 목록은 validation_project.system_id로 조회한다. 개정·승인·폐기 이력은 system_asset_revision 및 전자서명/감사기록으로 연결한다.

승인 완료된 정보를 변경할 때 개정번호를 증가시키고 approval_status를 REAPPROVAL_REQUIRED(재승인 필요)로 둔다. 이 상태에서는 작성 중(DRAFT)처럼 수정할 수 있고 상신하면 REVIEW로 전환한다. 소프트웨어 버전 자체의 변경과 인벤토리 문서 개정을 혼동하지 않는다.

승인되었거나 반려·취소된 업무 필드의 수정은 새 revision_number와 재승인으로 처리한다. 최신 시스템 정보의 변경은 과거 system_asset_revision 원문이나 프로젝트가 채택한 승인 개정을 바꾸지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-system_asset_revision"></a>
### 21. 시스템 인벤토리 개정 이력 (`system_asset_revision`)

| 항목 | 정의 |
|---|---|
| 설명 | 인벤토리의 개정번호별 등록·수정·승인·폐기 처리 이력 |
| Primary Key | `system_revision_id` |
| 주요 참조(FK) | `system_id, processed_by, signature_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 285 | 인벤토리 이력 ID | `system_revision_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 286 | 시스템 ID | `system_id` | `uuid` | N | Y | `system_asset.system_id` | Y | - | N | Y | N | Y | system_asset.system_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 287 | 개정번호 | `revision_number` | `integer` | N | N | - | Y | - | N | N | N | Y | 처리 당시 인벤토리 개정번호 | `2` |
| 288 | 처리 구분 | `action_type` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | REGISTER=등록, SAVE=저장, REVISE=개정, APPROVE=승인, DISPOSE=폐기 | `REVISE` |
| 289 | 변경·처리 사유 | `change_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 또는 폐기 시 필수인 사유 | - |
| 290 | 처리 후 승인 상태 | `approval_status` | `varchar(30)` | N | N | - | Y | - | N | N | N | Y | system_asset.approval_status와 같은 코드 | `REVIEW` |
| 291 | 처리자 ID | `processed_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 292 | 처리 시각 | `processed_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 이력 화면의 일시 | `2026-09-01T00:00:00Z` |
| 293 | 처리 전자서명 ID | `signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 승인·폐기에 연결된 전자서명. 복수 서명은 동일 대상의 서명 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 294 | 원문 형식 버전 | `snapshot_schema_version` | `varchar(50)` | N | N | - | Y | `'ASSET-2'` | N | N | N | Y | asset_snapshot의 필드 구성·자료형 버전. 과거 형식 정의를 보존한다. ASSET-2는 정식 명칭·비고·도입 방식·구축 구조·기존 시스템 현황·구성요소·기능 모듈·연동 시스템을 추가하고 용도(description)를 필수로 바꾼 형식이며, 이전에 저장한 행은 ASSET-1을 유지한다. | `ASSET-2` |
| 295 | 처리 당시 인벤토리 원문 | `asset_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | 처리 후 system_asset의 모든 컬럼 값을 필드명·NULL을 포함하여 저장한다. 승인 이벤트는 최종 승인한 업무 원문과 일치해야 한다. | - |
| 296 | 원문 해시 | `snapshot_hash` | `varchar(64)` | N | N | - | Y | - | N | N | N | Y | {schema_version:snapshot_schema_version,body:asset_snapshot}을 전자서명과 같은 정규화 규칙으로 직렬화한 SHA-256 소문자 64자리. 전자서명의 전체 서명 묶음 해시와 구분한다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_system_asset_revision_1` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `rule_system_asset_revision_2` | 업무 검증 | - | 동일 시스템·개정번호에 등록/저장/승인 등 여러 처리 이력이 존재할 수 있으므로 해당 두 컬럼만의 UNIQUE는 두지 않는다. |
| `rule_system_asset_revision_3` | 업무 검증 | - | action_type이 REVISE 또는 DISPOSE이면 change_reason은 비어 있을 수 없다. |
| `rule_system_asset_revision_4` | 업무 검증 | - | DISPOSE 처리는 signature_id가 필수이며 signature_action=DISPOSE, 서명 대상은 system_asset의 system_id와 해당 revision_number이다. |
| `uq_asset_approved_revision` | UNIQUE | `system_id, revision_number, action_type` | UNIQUE (system_id, revision_number) WHERE action_type='APPROVE' |
| `ck_asset_event_kind` | CHECK | `action_type` | CHECK (action_type IN ('REGISTER','SAVE','REVISE','APPROVE','DISPOSE')) |
| `ck_asset_approval_signature` | CHECK | `action_type, approval_status, signature_id` | CHECK (action_type <> 'APPROVE' OR (approval_status='APPROVED' AND signature_id IS NOT NULL)) |
| `ck_asset_revision_status` | CHECK | `approval_status` | CHECK (approval_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REAPPROVAL_REQUIRED','REJECTED','CANCELLED')) |

#### 업무 규칙

각 처리 이벤트와 당시 전체 원문을 함께 추가 저장한다. 이벤트 행과 원문은 수정·삭제하지 않는다. 변경 전후 비교는 audit_trail에서 조회하고, 과거 승인 원문은 APPROVE 이벤트의 asset_snapshot에서 직접 조회한다. 승인 대상은 system_asset의 system_id와 해당 revision_number로 식별한다.

APPROVE 이벤트는 검토 단계별 이벤트가 아닌 최종 승인 완료 기록이다. 서명 대상 system_id·개정번호와 승인 원문의 업무 필드가 일치해야 한다. 승인 상태·처리 시각 등 관리 메타데이터를 제외한 비교 범위는 전자서명 원문 형식에 따른다. 동일 개정의 최종 승인 원문은 한 건이며 승인 후 업무 내용 변경에는 새 개정번호를 부여한다. 저장·개정·서명·최종 승인 이벤트는 원본 변경과 같은 트랜잭션에서 기록한다.

[↑ 맨 위로](#top)

---

## Library

<a id="table-library_item"></a>
### 22. 라이브러리 항목 마스터 (`library_item`)

| 항목 | 정의 |
|---|---|
| 설명 | URS, FRA, IQ, OQ, PQ 재사용 가능 표준 라이브러리 항목 마스터 |
| Primary Key | `library_id` |
| 주요 참조(FK) | `category_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 297 | 라이브러리 ID | `library_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 라이브러리 항목 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 298 | 모듈 구분 | `module_type` | `varchar(20)` | N | N | - | Y | - | N | Y | N | Y | URS/FRA/IQ/OQ/PQ 5개 라이브러리 탭 구분 | `URS` |
| 299 | 코드 | `code` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 라이브러리 종류 내 항목 코드. (module_type, code) 복합 UNIQUE 적용. 서버가 부여하며 형식은 rule_library_item_6 | `URS-C7-14-1-U001` |
| 300 | 분류 | `category` | `varchar(100)` | N | N | - | N | - | N | Y | N | Y | 이전에 FRA/IQ/OQ/PQ의 분류를 적던 칸. 분류는 다섯 종류 모두 category_id로 관리하므로 새로 입력하지 않으며 다음 변경 때 삭제한다 | - |
| 301 | 항목명/기능명 | `title` | `varchar(200)` | N | N | - | Y | - | N | N | N | Y | URS에서는 기능명, FRA에서는 위험 항목명, IQ/OQ/PQ에서는 시험 항목명. URS와 FRA는 화면에서 입력받지 않고 등록할 때 소분류명으로 채운다 | `전자기록공통` |
| 302 | 요구사항 / 절차 | `requirement_text` | `text` | N | N | - | N | - | N | N | N | Y | URS 요구사항 본문. URS 종류에서 필수이며 다른 종류는 NULL 허용 | `모든 데이터 생성·수정·삭제 시...` |
| 303 | 기대 결과 | `expected_result` | `text` | N | N | - | N | - | N | N | N | Y | IQ/OQ/PQ 예상 결과. 이전 기록 보존용이며 새로 입력받지 않는다 | - |
| 304 | 수용 기준 | `acceptance_criteria` | `text` | N | N | - | N | - | N | N | N | Y | IQ/OQ/PQ의 수용 기준. URS·FRA는 쓰지 않는다(NULL) | `승인된 사양과 일치` |
| 305 | 근거 규정 | `regulation` | `text` | N | N | - | N | - | N | N | N | Y | 화면의 규정 근거 표시·수기 입력. 구조화한 조항은 library_item_regulation에 연결하며 같은 근거를 함께 편집하지 않는다. | `21 CFR 11.10(e)` |
| 306 | 사용 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 활성 여부 (TRUE/FALSE). 항목을 삭제하면 행을 지우지 않고 FALSE로 바꾼다 | `TRUE` |
| 307 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-25T00:00:00Z` |
| 308 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-25T00:00:00Z` |
| 309 | 제공 유형 | `provision_type` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | BUILTIN=기본 제공, CUSTOM=사용자 지정. 다섯 종류 모두 필수이며 수정·삭제 기준은 rule_library_item_7 | `CUSTOM` |
| 310 | 분류 ID | `category_id` | `uuid` | N | Y | `validation_category.category_id` | Y | - | N | Y | N | Y | validation_category의 소분류(category_level=3)이며 대·중분류는 상위 분류로 조회한다. 다섯 종류 모두 필수이며 등록 후 변경하지 않는다 | `00000000-0000-0000-0000-000000000001` |
| 311 | 시험 내용 | `test_content` | `text` | N | N | - | N | - | N | N | N | Y | IQ/OQ/PQ 전용 시험 내용. 단계별 세부 절차는 test_steps에 담는다 | - |
| 312 | 시험 세부 절차 | `test_steps` | `jsonb` | N | N | - | N | - | N | N | N | Y | IQ/OQ/PQ 전용. 단계 문구를 순서대로 담은 문자열 배열. 선택 입력이며 형식·한도는 rule_library_item_9 | `["프린터 구성 정보를 출력한다.", "출력물을 시험 기록에 첨부한다."]` |
| 313 | 위험 시나리오 | `risk_scenario` | `text` | N | N | - | N | - | N | N | N | Y | FRA 전용 위험 시나리오 | - |
| 314 | 원인 | `potential_cause` | `text` | N | N | - | N | - | N | N | N | Y | FRA 전용. 위험 시나리오가 일어나게 하는 잠재적 원인. 선택 입력 | `계정 권한 설정 오류` |
| 315 | 영향 | `effects` | `text` | N | N | - | N | - | N | N | N | Y | FRA 전용. 위험이 발생했을 때 미치는 영향. 선택 입력 | `GMP 기록이 무단으로 변경될 수 있음` |
| 316 | 현재 통제 | `current_process_control` | `text` | N | N | - | N | - | N | N | N | Y | FRA 전용. 위험을 막거나 발견하기 위해 현재 운영 중인 관리 조치. 선택 입력 | `로그인 인증` |
| 317 | 심각도(SEV) | `severity` | `smallint` | N | N | - | N | - | N | N | N | Y | FRA 전용. 1~5 | - |
| 318 | 발생도(OCC) | `occurrence` | `smallint` | N | N | - | N | - | N | N | N | Y | FRA 전용. 1~5 | - |
| 319 | 검출도(DET) | `detectability` | `char(1)` | N | N | - | N | - | N | N | N | Y | FRA 전용. H/M/L | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_library_item_1` | UNIQUE | `module_type, code` | UNIQUE (module_type, code) |
| `ck_library_item_2` | CHECK | `module_type` | CHECK (module_type IN ('URS','FRA','IQ','OQ','PQ')) |
| `rule_library_item_3` | 업무 검증 | - | 다섯 종류 모두 제공 유형·분류(소분류)·항목명(title) 필수. 추가로 URS는 요구사항, FRA는 시나리오·SEV·OCC·DET, IQ/OQ/PQ는 시험 내용·수용 기준 필수. FRA의 원인·영향·현재 통제와 IQ/OQ/PQ의 시험 세부 절차는 선택이다. |
| `rule_library_item_4` | 업무 검증 | `severity, occurrence, detectability` | FRA의 severity/occurrence는 1~5, detectability는 H/M/L 중 하나이다. |
| `ck_library_item_provision_type` | CHECK | `provision_type` | CHECK (provision_type IN ('BUILTIN','CUSTOM')) |
| `ck_library_item_category` | CHECK | `category_id` | CHECK (category_id IS NOT NULL) |
| `rule_library_item_5` | 업무 검증 | `category_id` | 소분류(category_level=3)만 지정할 수 있으며, 등록할 때 자신과 상위 분류가 모두 사용 중(is_active=TRUE)인 분류만 허용한다. |
| `rule_library_item_6` | 업무 검증 | `module_type, code` | 코드는 서버가 부여한다. 다섯 종류 모두 기본 제공은 {라이브러리 종류}-{소분류 코드}-{순번 3자리}(예: URS-C1-1-1-001, FRA-C1-1-1-001), 사용자 지정은 {라이브러리 종류}-{소분류 코드}-U{순번 3자리}(예: URS-C1-1-1-U001, FRA-C1-1-1-U001)이며, 순번은 라이브러리 종류와 소분류마다 기본 제공과 사용자 지정을 따로 센다. 삭제한 항목의 코드는 다시 쓰지 않는다. |
| `rule_library_item_7` | 업무 검증 | `provision_type, category_id, is_active` | 다섯 종류 모두 사용자 지정(CUSTOM) 항목만 수정·삭제할 수 있고 기본 제공(BUILTIN) 항목은 수정·삭제할 수 없다. 등록 후 category_id는 바꾸지 않으며, URS 항목은 요구사항 본문(requirement_text)만 수정한다. 업무 항목이 source_library_id로 참조하므로 삭제는 행을 지우지 않고 is_active=FALSE로 처리한다. |
| `rule_library_item_8` | 업무 검증 | - | 사용자의 추가·수정·삭제를 Audit Trail(menu_code=LIBRARY)에 각각 CREATE·UPDATE·DELETE로 기록하며, 변경 사유(reason_for_change)는 입력받지 않는다. |
| `rule_library_item_9` | 업무 검증 | `test_steps` | IQ·OQ·PQ만 쓰고 URS·FRA는 NULL이다. 단계 문구를 순서대로 담은 문자열 배열이며 최대 100단계, 단계당 최대 4,000자를 서버에서 검사한다. 프로젝트로 불러올 때 배열 순서대로 iq_step·oq_step·pq_step의 행(step_order, instruction)으로 복사한다. |

#### 업무 규칙

분류는 다섯 종류 모두 category_id(소분류)로 관리하며 category는 쓰지 않는다. URS의 기능명은 title에서 관리하며 acceptance_criteria는 쓰지 않는다. URS로 가져갈 때는 category_id의 대·중·소분류 이름을 복사하며, title(기능명)은 라이브러리 표시용이라 복사하지 않는다.

템플릿을 요구사항·위험·시험에 적용할 때 본문과 입력값을 복사한다. 이후 라이브러리 수정이 이미 작성·승인한 항목을 자동 변경하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-validation_category"></a>
### 23. 검증 분류 (`validation_category`)

| 항목 | 정의 |
|---|---|
| 설명 | URS·FRA·IQ·OQ·PQ가 같이 쓰는 대분류·중분류·소분류 목록. 화면 선택 목록, AI 항목 생성, 라이브러리 분류의 기준으로 쓴다. 한 행이 분류 하나이며 상위 분류를 가리켜 3단계 트리를 이룬다 |
| Primary Key | `category_id` |
| 주요 참조(FK) | `parent_category_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 320 | 분류 ID | `category_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 분류 고유 식별자. library_item.category_id가 참조한다 | `00000000-0000-0000-0000-000000000001` |
| 321 | 분류 코드 | `category_code` | `varchar(20)` | N | N | - | Y | - | Y | Y | N | Y | 대분류 C{n}, 중분류 C{n}-{n}, 소분류 C{n}-{n}-{n} 형식. 등록 후 변경하지 않으며 화면·AI와 분류를 주고받을 때 사용한다 | `C1-1-1` |
| 322 | 분류 단계 | `category_level` | `smallint` | N | N | - | Y | - | N | N | N | Y | 1=대분류, 2=중분류, 3=소분류. 등록 후 변경하지 않는다 | `3` |
| 323 | 상위 분류 ID | `parent_category_id` | `uuid` | N | Y | `validation_category.category_id` | N | - | N | Y | N | Y | 바로 위 단계의 분류. 대분류는 NULL이며 등록 후 변경하지 않는다 | `00000000-0000-0000-0000-000000000001` |
| 324 | 분류명 | `category_name` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 화면 표시 이름. 상위 분류가 다르면 같은 이름을 허용한다(예: 칭량분주와 일반계측의 저울) | `저울` |
| 325 | 분류 설명 | `description` | `text` | N | N | - | N | - | N | N | N | Y | 분류에 속하는 요구사항 범위. 화면·AI의 분류 선택 안내에 사용한다 | `대상 유형: 전자저울, 플랫폼저울. 다루는 기능: 용량처리량, 측정성능, 교정관리...` |
| 326 | 표시 순서 | `display_order` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 같은 상위 분류 안의 표시 순서 | `1` |
| 327 | 사용 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | FALSE이면 새로 선택하는 목록에서 숨긴다. 이미 지정된 라이브러리의 값은 유지한다 | `TRUE` |
| 328 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 분류 생성 시각(UTC) | `2026-11-23T00:00:00Z` |
| 329 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 분류를 등록한 사용자. 기본 분류는 SYSTEM 계정 | `00000000-0000-0000-0000-000000000001` |
| 330 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 분류 최종 수정 시각(UTC) | `2026-11-23T00:00:00Z` |
| 331 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 분류를 최종 수정한 사용자 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_validation_category_level` | CHECK | `category_level` | CHECK (category_level IN (1,2,3)) |
| `ck_validation_category_parent` | CHECK | `category_level, parent_category_id` | CHECK ((category_level = 1 AND parent_category_id IS NULL) OR (category_level IN (2,3) AND parent_category_id IS NOT NULL)) |
| `uq_validation_category_name` | UNIQUE | `parent_category_id, category_name, is_active` | UNIQUE (parent_category_id, category_name) WHERE is_active = TRUE AND parent_category_id IS NOT NULL |
| `uq_validation_category_root_name` | UNIQUE | `category_name, is_active, parent_category_id` | UNIQUE (category_name) WHERE is_active = TRUE AND parent_category_id IS NULL |
| `rule_validation_category_1` | 업무 검증 | `parent_category_id, category_code` | 상위 분류는 바로 한 단계 위(category_level - 1)의 분류여야 한다. 코드는 상위 분류 코드에 '-'와 순번을 붙인 형식이다(예: C1 → C1-1 → C1-1-1). |
| `rule_validation_category_2` | 업무 검증 | `category_code, category_level, parent_category_id` | 코드·단계·상위 분류는 등록 후 변경하지 않는다. 분류명·설명을 고치면 변경 전후 값을 Audit Trail(menu_code=LIBRARY)에 기록하고, 의미가 바뀌는 변경은 기존 분류를 사용 중지하고 새 분류를 만든다. 라이브러리가 지정한 분류는 삭제하지 않는다. |
| `rule_validation_category_3` | 업무 검증 | `is_active` | 새로 선택하는 목록에는 자신과 상위 분류가 모두 사용 중(is_active=TRUE)인 소분류만 표시한다. |

#### 업무 규칙

고객사 DB마다 기본 분류 체계(대분류 9·중분류 51·소분류 120개)를 초기 데이터로 등록한다. 대분류는 생산장비(C1), 바이오생산장비(C2), 지원설비유틸리티(C3), 보관운송설비(C4), 시험실장비(C5), 의료기기제조장비(C6), 컴퓨터시스템(C7), IT인프라(C8), 공통(C9)이다. 여러 시스템에 공통인 전자기록 요구사항(전자서명·감사추적·계정 권한·백업 복구 등)은 컴퓨터시스템의 전자기록공통(C7-14-1)에, 여러 장비에 공통인 요구사항은 공통의 장비공통(C9-1-1)에 둔다.

library_item은 다섯 종류 모두 소분류 하나를 category_id로 가리키고 대·중분류는 상위 분류를 따라 조회하므로, 분류명을 고쳐도 라이브러리와 목록이 어긋나지 않는다. requirement는 분류 이름을 저장하며 이 표와 연결하지 않는다(목록 선택 또는 직접 입력). system_asset도 분류 이름을 저장하고 이 표와 연결하지 않으며, 저장할 때 이 표에 있는 조합인지 검사한다. 화면·AI는 코드·이름·설명·순서·사용 여부를 대→중→소 트리로 조회하며, 분류를 주고받을 때는 category_code를 쓸 수 있다.

[↑ 맨 위로](#top)

---

## Validation

<a id="table-validation_project"></a>
### 24. Validation 프로젝트 (`validation_project`)

| 항목 | 정의 |
|---|---|
| 설명 | 시스템별 밸리데이션 수행 단위 및 범위 (VP) |
| Primary Key | `project_id` |
| 주요 참조(FK) | `system_id, created_by, updated_by, closure_requested_by, current_closure_request_id, current_system_baseline_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 332 | 프로젝트 ID | `project_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 프로젝트 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 333 | 프로젝트 코드 | `project_code` | `varchar(100)` | N | N | - | Y | - | Y | Y | N | Y | 프로젝트 식별 코드. 프로젝트 생성 시 서버가 자동 생성한다(rule_validation_project_code) | `VP-SYS-008-20260422` |
| 334 | 프로젝트명 | `project_name` | `varchar(200)` | N | N | - | Y | - | N | Y | N | Y | 프로젝트명 | `테스트 장비3 CSV 프로젝트` |
| 335 | 시스템 ID | `system_id` | `uuid` | N | Y | `system_asset.system_id` | Y | - | N | Y | N | Y | system_asset.system_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 336 | 상태 | `status` | `varchar(20)` | N | N | - | Y | `'IN_PROGRESS'` | N | N | N | Y | IN_PROGRESS=진행중, CLOSED_NORMAL=정상종료, CLOSED_FORCED=강제종료 | `IN_PROGRESS` |
| 337 | 검증 방식 | `validation_type` | `varchar(50)` | N | N | - | Y | `'NEW'` | N | N | N | Y | NEW=신규, CHANGE=변경, REVALIDATION=재검증 | `NEW` |
| 338 | 밸리데이션 레벨 | `validation_level` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | LEVEL_1/LEVEL_2/LEVEL_3/CUSTOM. CUSTOM=사용자 지정이며 수행 활동은 project_activity로 저장 | `LEVEL_2` |
| 339 | 프로젝트 설명 | `remarks` | `text` | N | N | - | N | - | N | N | N | Y | 프로젝트 설명. 생성 화면 1단계(기본 정보)에서 입력하는 선택 항목 | - |
| 340 | 배경 | `background` | `text` | N | N | - | Y | - | N | N | N | Y | 프로젝트 추진 배경. 생성 화면 필수 입력이며 VP 등 산출물 서두에 사용한다 | `수동으로 운영하던 백업을 자동 수행하도록 개선하기 위해 추진` |
| 341 | 목적 | `purpose` | `text` | N | N | - | Y | - | N | N | N | Y | 프로젝트 목적. 생성 화면 필수 입력이며 VP 등 산출물 서두에 사용한다 | `시험 데이터 관리의 효율성과 무결성 확보` |
| 342 | 변경 내역 | `change_description` | `text` | N | N | - | N | - | N | N | N | Y | 이번 변경의 내용. 여러 줄로 입력하며 최대 4,000자. 검증 방식(validation_type)이 CHANGE이면 필수, NEW·REVALIDATION이면 NULL(ck_validation_project_change). VP 범위 표의 '프로젝트 변경사항'에 사용하고 그 밖의 산출물은 AI 작성 시 참고한다 | `백업 자동 수행 기능 추가, 보고서 양식 변경` |
| 343 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-25T00:00:00Z` |
| 344 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트 생성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 345 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 346 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 347 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각 | `2026-09-01T00:00:00Z` |
| 348 | 종료 유형 | `closure_type` | `varchar(20)` | N | N | - | N | - | N | Y | N | Y | 현재/최종 project_closure_request의 종료 유형 요약. 요청 원본에서 동기화하며 독립 편집하지 않는다. | `FORCED` |
| 349 | 강제종료 사유 | `closure_reason` | `text` | N | N | - | N | - | N | N | N | Y | 현재/최종 project_closure_request의 강제종료 사유 요약. 요청 원본에서 동기화하며 독립 편집하지 않는다. | `사업 우선순위 변경으로 Validation 중단` |
| 350 | 종료 요청자 ID | `closure_requested_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | 현재/최종 project_closure_request의 종료 요청자 ID 요약. 요청 원본에서 동기화하며 독립 편집하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 351 | 종료 요청 시각 | `closure_requested_at` | `timestamptz` | N | N | - | N | - | N | Y | N | Y | 현재/최종 project_closure_request의 종료 요청 시각 요약. 요청 원본에서 동기화하며 독립 편집하지 않는다. | `2026-09-14T09:00:00Z` |
| 352 | 종료 완료 시각 | `closed_at` | `timestamptz` | N | N | - | N | - | N | Y | N | Y | 현재/최종 project_closure_request의 종료 완료 시각 요약. 요청 원본에서 동기화하며 독립 편집하지 않는다. | `2026-09-14T09:05:00Z` |
| 353 | 현재 종료 요청 ID | `current_closure_request_id` | `uuid` | N | Y | `project_closure_request.closure_request_id` | N | - | N | Y | N | Y | 종료 진행 상태 및 사유를 표시할 종료 요청 | `00000000-0000-0000-0000-000000000001` |
| 354 | 현재 검증 대상 기준 | `current_system_baseline_id` | `uuid` | N | Y | `project_system_baseline.baseline_id` | N | - | N | Y | N | Y | 현재 is_current=TRUE인 동일 프로젝트의 기준. 최초 업무 상신 또는 시험 수행 전에 필수 | - |
| 355 | 적용 선후행 조건 버전 | `dependency_set_version` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | 프로젝트 생성 시 채택한 선후행 규칙 묶음 버전(activity_dependency.dependency_set_version) | `DEPENDENCY-1` |
| 356 | 적용 선후행 조건 원문 | `dependency_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | 생성 당시 활성 조건 전체와 판정 의미를 보존. {schema_version,version,definitions,conditions:[{activity_dependency_id,successor_activity_id,predecessor_activity_id,dependency_type,required_status,condition_type,condition_value,evaluation_order}]} | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_validation_project_1` | CHECK | `status` | CHECK (status IN ('IN_PROGRESS','CLOSED_NORMAL','CLOSED_FORCED')) |
| `ck_validation_project_2` | CHECK | `validation_type` | CHECK (validation_type IN ('NEW','CHANGE','REVALIDATION')) |
| `ck_validation_project_3` | CHECK | `validation_level` | CHECK (validation_level IN ('LEVEL_1','LEVEL_2','LEVEL_3','CUSTOM')) |
| `ck_validation_project_change` | CHECK | `validation_type, change_description` | CHECK ((validation_type = 'CHANGE' AND change_description IS NOT NULL AND length(trim(change_description)) > 0 AND char_length(change_description) <= 4000) OR (validation_type <> 'CHANGE' AND change_description IS NULL)) |
| `rule_project_current_refs` | 업무 검증 | `current_closure_request_id, current_system_baseline_id` | 현재 종료 요청과 검증 대상 기준은 모두 이 프로젝트에 속해야 한다. 기준이 존재하면 현재 기준 참조는 is_current=TRUE인 유일한 행과 일치해야 한다. |
| `ck_validation_project_closure_type` | CHECK | `closure_type` | CHECK (closure_type IS NULL OR closure_type IN ('NORMAL','FORCED')) |
| `rule_validation_project_code` | 업무 검증 | `project_code` | 프로젝트를 생성할 때 서버가 VP-{시스템 관리번호}-{생성일 yyyyMMdd} 형식으로 자동 생성하며, 생성일은 한국 시간(KST) 기준 날짜다. 같은 시스템으로 같은 날 두 번째 프로젝트부터 끝에 -2, -3을 차례로 붙인다. 생성 후에는 시스템 관리번호가 바뀌어도 변경하지 않으며, 사용자가 직접 입력하거나 수정할 수 없다. |

#### 업무 규칙

화면의 프로젝트명·대상 시스템·검증 유형·수준·프로젝트 설명·배경·목적·변경 내역은 이 테이블에서 관리하고, 수행 조직은 project_party, 단계별 역할 배분은 project_activity_assignment에서 관리한다. 배경·목적·수행 조직·단계별 역할 배분은 VP 등 산출물을 작성할 때 본문에 복사해 사용한다. 변경 내역은 VP 범위 표의 '프로젝트 변경사항'에 그대로 복사하고, FRA·URS·OQ 등 그 밖의 산출물은 AI로 작성할 때 입력으로 참고한다. 이후 프로젝트 값을 수정해도 이미 작성·승인된 산출물 본문은 바뀌지 않는다. 진행률은 선택 수행 활동의 완료 상태로 계산하고 RTM은 분모에서 제외한다.

프로젝트의 검증 대상 GAMP·GxP·소프트웨어 버전은 current_system_baseline_id가 가리키는 승인 원문에서 조회한다. 시스템 최신 정보와 검증 대상 기준을 구분하여 표시한다.

종료 요청의 검토/승인 진행은 project_closure_request 및 workflow_instance에 저장한다. 최종 승인 후에만 프로젝트를 정상종료 또는 강제종료로 변경한다.

프로젝트 생성 시 dependency_set_version과 dependency_snapshot을 함께 고정하며, 전역 activity_dependency 변경을 진행 중·종료 프로젝트에 자동 전파하지 않는다. 조건의 정의에는 상태별 완료 판정, AND/OR 결합, 미선택 활동 처리 및 위험 커버리지 판정 기준을 포함한다. 프로젝트 평가에는 이 사본을 사용하고 생성 후 직접 교체하지 않는다. 최초 업무 상신·시험 수행 전에 유효한 current_system_baseline_id를 지정하며, 최초 기준 등록과 현재 참조 설정은 한 트랜잭션으로 처리한다.

[↑ 맨 위로](#top)

---

<a id="table-project_system_baseline"></a>
### 25. 프로젝트 검증 대상 개정 (`project_system_baseline`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트가 검증 대상으로 채택한 인벤토리 승인 개정과 변경 이력 |
| Primary Key | `baseline_id` |
| 주요 참조(FK) | `project_id, system_revision_id, adopted_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 승인 원문 및 과거 연결 이력은 삭제하지 않는다. |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 357 | 검증 대상 기준 ID | `baseline_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 프로젝트가 채택한 한 번의 검증 대상 기준 식별자 | - |
| 358 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 검증 대상 기준이 속하는 프로젝트 | - |
| 359 | 인벤토리 승인 이력 ID | `system_revision_id` | `uuid` | N | Y | `system_asset_revision.system_revision_id` | Y | - | N | Y | N | Y | action_type=APPROVE인 변경 불가능한 원문 이벤트 | - |
| 360 | 기준 순번 | `baseline_number` | `integer` | N | N | - | Y | - | N | N | N | Y | 프로젝트별 1부터 증가하며 변경 시 새 행을 생성한다. | `1` |
| 361 | 채택·변경 사유 | `change_reason` | `text` | N | N | - | Y | - | N | N | N | Y | 최초 대상 선정 또는 승인 개정 변경의 사유. 공백 불가 | - |
| 362 | 현재 적용 여부 | `is_current` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 현재 프로젝트 기준 여부. 과거 행은 FALSE로 변경하고 원문 연결은 유지한다. | - |
| 363 | 채택 시각 | `adopted_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 서버에서 기록한 적용 시각 | - |
| 364 | 채택자 | `adopted_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트 대상 설정 권한이 있는 처리자 | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_project_baseline_number` | UNIQUE | `project_id, baseline_number` | UNIQUE (project_id, baseline_number) |
| `uq_project_baseline_current` | UNIQUE | `project_id, is_current` | UNIQUE (project_id) WHERE is_current=TRUE |
| `ck_project_baseline_number` | CHECK | `baseline_number` | CHECK (baseline_number >= 1) |
| `ck_project_baseline_reason` | CHECK | `change_reason` | CHECK (length(trim(change_reason)) > 0) |
| `rule_project_baseline_asset` | 업무 검증 | `project_id, system_revision_id` | 승인 이벤트의 system_id는 프로젝트의 system_id와 같아야 한다. 채택 시 시스템이 사용 중이며 해당 개정이 현재 유효한 승인본인지 검증한다. 이전 기준의 과거 승인 이벤트가 존재한다는 이유만으로 이를 최신 기준으로 채택하지 않는다. |

#### 업무 규칙

채택한 system_revision_id·순번·사유·처리자·시각은 덮어쓰지 않는다. 변경 시 프로젝트를 잠그고 이전 is_current를 FALSE로 전환한 후 새 행과 현재 참조를 같은 트랜잭션으로 저장한다. 종료 프로젝트의 기준은 변경하지 않는다.

대상 개정 변경은 영향받는 활동·문서의 재검토 및 재승인 상태를 갱신하며, 이미 승인한 기록의 기준 연결은 유지한다. 과거 시험 수행과 문서는 각자의 system_baseline_id를 통해 당시 소프트웨어 버전·분류·GxP 여부를 조회한다.

[↑ 맨 위로](#top)

---

<a id="table-project_member"></a>
### 26. 프로젝트 참여자 (`project_member`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트별 참여 사용자와 수행 역할 관리 |
| Primary Key | `project_member_id` |
| 주요 참조(FK) | `project_id, user_id, role_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 365 | 프로젝트 참여자 ID | `project_member_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 프로젝트 참여자 역할 매핑 고유 식별자. deleted_at IS NULL이고 member_status가 ACTIVE인 행에 (project_id, user_id, role_id) 중복을 허용하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 366 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 참여자가 소속된 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 367 | 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트에 참여하는 사용자 ID | `00000000-0000-0000-0000-000000000001` |
| 368 | 역할 ID | `role_id` | `uuid` | N | Y | `role.role_id` | Y | - | N | Y | N | Y | 프로젝트 내에서 사용자가 수행하는 역할 ID | `00000000-0000-0000-0000-000000000001` |
| 369 | 참여 상태 | `member_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | Y | N | Y | 프로젝트 참여 상태. ACTIVE, INACTIVE, WITHDRAWN | `ACTIVE` |
| 370 | 참여 시작 시각 | `joined_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 프로젝트 참여가 시작된 시각 | `2026-09-01T10:00:00Z` |
| 371 | 참여 종료 시각 | `left_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 프로젝트 참여가 종료된 시각. 현재 참여 중이면 NULL | `2026-09-02T10:00:00Z` |
| 372 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 프로젝트 참여 정보 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 373 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트 참여 정보를 등록한 사용자 ID | `00000000-0000-0000-0000-000000000001` |
| 374 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 프로젝트 참여 정보 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 375 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트 참여 정보를 최종 수정한 사용자 ID | `00000000-0000-0000-0000-000000000001` |
| 376 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 프로젝트 참여 정보 소프트 삭제 시각 | `2026-09-02T10:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_project_member_1` | UNIQUE | `project_id, user_id, role_id, deleted_at, member_status` | UNIQUE (project_id, user_id, role_id) WHERE deleted_at IS NULL AND member_status='ACTIVE' |
| `ck_project_member_status` | CHECK | `member_status` | CHECK (member_status IN ('ACTIVE','INACTIVE','WITHDRAWN')) |

#### 업무 규칙

프로젝트별 참여자와 역할을 관리한다. 화면의 조회/편집/폐기 권한은 access_permission_grant에서 별도로 관리한다.

[↑ 맨 위로](#top)

---

<a id="table-validation_activity"></a>
### 27. 밸리데이션 활동 마스터 (`validation_activity`)

| 항목 | 정의 |
|---|---|
| 설명 | VP, VA, QIA, URS, FDS_GROUP, FRA, DQ, IQ, OQ, PQ, VSR 수행 활동 기준정보 관리 |
| Primary Key | `activity_id` |
| 주요 참조(FK) | `created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 377 | 활동 ID | `activity_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 밸리데이션 활동 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 378 | 활동 코드 | `activity_code` | `varchar(50)` | N | N | - | Y | - | Y | Y | N | Y | VP, VA, QIA, URS, FDS_GROUP, FRA, DQ, IQ, OQ, PQ, VSR. FDS_GROUP은 화면의 F&DS 표시명에 대응 | `FDS_GROUP` |
| 379 | 활동명 | `activity_name` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 화면 표시용 활동명 | `기능 및 상세 설계 명세` |
| 380 | 활동 순서 | `display_order` | `integer` | N | N | - | Y | `1` | N | Y | N | Y | 기본 표시 순서: VP→VA→QIA→URS→F&DS→FRA→DQ→IQ→OQ→PQ→VSR. F&DS 내부 문서는 FDS 다음 DDS | `5` |
| 381 | 사용 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 활동 마스터 사용 여부 | `TRUE` |
| 382 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 활동 마스터 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 383 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 활동 마스터를 등록한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 384 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 활동 마스터 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 385 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 활동 마스터를 최종 수정한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 386 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 활동 마스터 소프트 삭제 시각 | `2026-09-02T10:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_validation_activity_code` | CHECK | `activity_code` | CHECK (activity_code IN ('VP','VA','QIA','URS','FDS_GROUP','FRA','DQ','IQ','OQ','PQ','VSR')) |

#### 업무 규칙

RTM은 요구사항·설계·위험·시험의 추적 관계를 조회하는 대시보드 기능이다. 시스템 인벤토리는 프로젝트의 선행 기준 정보로 관리한다.

FDS와 DDS는 F&DS 한 활동에 속하는 문서 종류다. 두 종류를 각각 별도의 수행 단계로 중복 생성하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-project_activity"></a>
### 28. 프로젝트 수행 활동 (`project_activity`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트별 수행 대상 활동, 활성화 및 진행 상태 관리 |
| Primary Key | `project_activity_id` |
| 주요 참조(FK) | `project_id, activity_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 387 | 프로젝트 활동 ID | `project_activity_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 프로젝트 수행 활동 고유 식별자. deleted_at IS NULL인 행에 (project_id, activity_id) 중복을 허용하지 않는다. 수행 대상 선택 여부와 무관하게 적용한다. | `00000000-0000-0000-0000-000000000001` |
| 388 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 활동이 속한 Validation 프로젝트 | `00000000-0000-0000-0000-000000000001` |
| 389 | 활동 ID | `activity_id` | `uuid` | N | Y | `validation_activity.activity_id` | Y | - | N | Y | N | Y | 프로젝트에서 수행할 활동 | `00000000-0000-0000-0000-000000000001` |
| 390 | 수행 대상 여부 | `is_selected` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 프로젝트 설정에서 선택한 실제 수행 활동인지 여부. RTM 선택행을 만들지 않는다. | `TRUE` |
| 391 | 필수 활동 여부 | `is_required` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 해당 프로젝트에서 생략할 수 없는 활동인지 여부 | `TRUE` |
| 392 | 활동 상태 | `activity_status` | `varchar(20)` | N | N | - | Y | `'LOCKED'` | N | Y | N | Y | 활동 상태. LOCKED, READY, IN_PROGRESS, COMPLETED, APPROVED, SKIPPED. 현재 Revision 기준으로 집계하며 산출물 변경·개정 시 재평가한다. COMPLETED/APPROVED는 단순 화면 입력값으로 변경하지 않는다 | `READY` |
| 393 | 활성화 시각 | `activated_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 선행 조건 충족으로 활동이 READY가 된 시각 | `2026-09-01T10:00:00Z` |
| 394 | 시작 시각 | `started_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 활동 수행 시작 시각 | `2026-09-01T11:00:00Z` |
| 395 | 완료 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 활동 수행 완료 시각 | `2026-09-02T15:00:00Z` |
| 396 | 승인 시각 | `approved_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 활동의 최종 승인 완료 시각 | `2026-09-02T17:00:00Z` |
| 397 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 프로젝트 활동 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 398 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트 활동 등록 사용자 | `00000000-0000-0000-0000-000000000001` |
| 399 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 프로젝트 활동 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 400 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 프로젝트 활동 최종 수정 사용자 | `00000000-0000-0000-0000-000000000001` |
| 401 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 프로젝트 활동 소프트 삭제 시각 | `2026-09-02T10:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_project_activity_1` | UNIQUE | `project_id, activity_id, deleted_at` | UNIQUE (project_id, activity_id) WHERE deleted_at IS NULL |
| `ck_project_activity_status` | CHECK | `activity_status` | CHECK (activity_status IN ('LOCKED','READY','IN_PROGRESS','COMPLETED','APPROVED','SKIPPED')) |

#### 업무 규칙

진행률·완료 활동 수·정상종료 조건은 선택된 실제 수행 활동을 대상으로 한다. RTM 자체 승인·산출물은 요구하지 않는다. FDS/DDS의 진행은 하나의 F&DS 활동에 집계한다.

[↑ 맨 위로](#top)

---

<a id="table-project_party"></a>
### 29. 프로젝트 수행 조직 (`project_party`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트의 사용자 조직·공급자 조직·CSV 컨설턴트와 각 조직이 맡는 책임 |
| Primary Key | `party_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 물리 삭제하지 않고 deleted_at으로 삭제 처리한다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 402 | 수행 조직 ID | `party_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 403 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 수행 조직이 속한 프로젝트 | `00000000-0000-0000-0000-000000000001` |
| 404 | 조직 구분 | `party_type` | `varchar(30)` | N | N | - | Y | - | N | Y | N | Y | USER_ORG=사용자 조직, SUPPLIER=공급자 조직, CSV_CONSULTANT=CSV 컨설턴트 | `SUPPLIER` |
| 405 | 조직명 | `organization_name` | `varchar(200)` | N | N | - | Y | - | N | N | N | Y | 사업장·부서를 포함한 조직명. 문서 표시용 자유 입력이며 organization 테이블과 연결하지 않는다 | `BioSync` |
| 406 | 맡는 책임 | `responsibility` | `text` | N | N | - | N | - | N | N | N | Y | 이 조직이 프로젝트에서 맡는 책임 | `시스템 구성·설치, 교육, 기술 지원` |
| 407 | 표시 순서 | `sort_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 같은 조직 구분 안의 표시 순서 | `1` |
| 408 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-10-29T00:00:00Z` |
| 409 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 수행 조직을 등록한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 410 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-10-29T00:00:00Z` |
| 411 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 수행 조직을 최종 수정한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 412 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 삭제 처리 시각. 삭제 전 NULL | `2026-10-30T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_project_party_type` | CHECK | `party_type` | CHECK (party_type IN ('USER_ORG','SUPPLIER','CSV_CONSULTANT')) |
| `ck_project_party_sort_order` | CHECK | `sort_order` | CHECK (sort_order >= 1) |
| `uq_project_party_order` | UNIQUE | `project_id, party_type, sort_order, deleted_at` | UNIQUE (project_id, party_type, sort_order) WHERE deleted_at IS NULL |
| `rule_project_party_1` | 업무 검증 | `project_id, party_type` | 프로젝트마다 삭제되지 않은 사용자 조직(USER_ORG)과 공급자 조직(SUPPLIER)이 각각 1개 이상 있어야 한다. CSV 컨설턴트(CSV_CONSULTANT)는 없어도 된다. |
| `rule_project_party_2` | 업무 검증 | `deleted_at` | 조직을 삭제하면 이 조직을 가리키는 단계별 역할 배분(project_activity_assignment)도 같은 트랜잭션에서 삭제 처리한다. |

#### 업무 규칙

프로젝트 생성 3단계(수행 조직)에서 조직명과 맡는 책임을 구분별로 여러 개 입력한다. VP 등 산출물에 표시하기 위한 정보이며 접근권한·결재 담당자 지정과 무관하다. 산출물을 작성할 때 본문에 복사해 사용하므로 이후 수정해도 이미 작성·승인된 산출물은 바뀌지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-project_activity_assignment"></a>
### 30. 단계별 역할 배분 (`project_activity_assignment`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트 단계별로 작성·수행·지원·검토·승인을 맡는 수행 조직 |
| Primary Key | `activity_assignment_id` |
| 주요 참조(FK) | `project_activity_id, party_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 물리 삭제하지 않고 deleted_at으로 삭제 처리한다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 413 | 배분 ID | `activity_assignment_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 414 | 프로젝트 활동 ID | `project_activity_id` | `uuid` | N | Y | `project_activity.project_activity_id` | Y | - | N | Y | N | Y | 배분 대상 단계 | `00000000-0000-0000-0000-000000000001` |
| 415 | 역할 구분 | `responsibility_type` | `varchar(20)` | N | N | - | Y | - | N | Y | N | Y | AUTHOR=작성, EXECUTE=수행, SUPPORT=지원, REVIEW=검토, APPROVE=승인 | `REVIEW` |
| 416 | 수행 조직 ID | `party_id` | `uuid` | N | Y | `project_party.party_id` | Y | - | N | Y | N | Y | 이 역할을 맡는 수행 조직. 한 단계·역할에 여러 조직을 지정할 수 있다 | `00000000-0000-0000-0000-000000000001` |
| 417 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-10-29T00:00:00Z` |
| 418 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 배분을 등록한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 419 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-10-29T00:00:00Z` |
| 420 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 배분을 최종 수정한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 421 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 삭제 처리 시각. 삭제 전 NULL | `2026-10-30T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_project_activity_assignment_type` | CHECK | `responsibility_type` | CHECK (responsibility_type IN ('AUTHOR','EXECUTE','SUPPORT','REVIEW','APPROVE')) |
| `uq_project_activity_assignment_1` | UNIQUE | `project_activity_id, responsibility_type, party_id, deleted_at` | UNIQUE (project_activity_id, responsibility_type, party_id) WHERE deleted_at IS NULL |
| `rule_project_activity_assignment_2` | 업무 검증 | `project_activity_id, party_id` | 단계(project_activity)와 수행 조직(project_party)은 같은 프로젝트에 속해야 하며, 삭제되지 않은 조직과 수행 대상으로 선택한 활동(is_selected=TRUE)에만 지정한다. |
| `rule_project_activity_assignment_3` | 업무 검증 | - | 배분 표의 모든 칸은 사용자가 직접 입력하며 시스템 기본값은 없다. 입력한 단계·역할·조직마다 한 행을 만들고, 행이 없는 칸은 미지정이다. 배분 표에는 수행 대상으로 선택한 단계(is_selected=TRUE)만 표시한다. |
| `rule_project_activity_assignment_4` | 업무 검증 | `project_activity_id` | 단계의 수행 대상 선택을 해제하거나(is_selected=FALSE) 단계를 삭제하면 그 단계의 배분도 같은 트랜잭션에서 삭제 처리한다. |

#### 업무 규칙

프로젝트 생성 3단계의 '단계별 작성·수행·지원·검토·승인 배분' 표에 대응한다. VP 등 산출물에 표시하기 위한 정보이며 실제 결재 담당자 지정(workflow_step_assignee)과 무관하다.

[↑ 맨 위로](#top)

---

<a id="table-activity_dependency"></a>
### 31. 활동 선후행 조건 (`activity_dependency`)

| 항목 | 정의 |
|---|---|
| 설명 | 후행 활동의 활성화를 위한 선행 활동, 관계 구분 및 판정 조건 관리 |
| Primary Key | `activity_dependency_id` |
| 주요 참조(FK) | `successor_activity_id, predecessor_activity_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 422 | 활동 선후행 조건 ID | `activity_dependency_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 활동 선후행 조건 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 423 | 조건 묶음 버전 | `dependency_set_version` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 이 조건이 속한 선후행 조건 묶음의 버전. 같은 버전의 행 전체가 하나의 묶음이며, 프로젝트가 채택한 버전의 행은 수정·비활성화·삭제하지 않는다. 변경은 새 버전으로 전체 조건 행을 생성한다. validation_project.dependency_set_version이 이 값을 가리킨다 | `DEPENDENCY-1` |
| 424 | 후행 활동 ID | `successor_activity_id` | `uuid` | N | Y | `validation_activity.activity_id` | Y | - | N | Y | N | Y | 조건 충족 후 활성화되는 활동 | `00000000-0000-0000-0000-000000000001` |
| 425 | 선행 활동 ID | `predecessor_activity_id` | `uuid` | N | Y | `validation_activity.activity_id` | N | - | N | Y | N | Y | 후행 활동 활성화 전에 확인할 활동. 전체 활동 조건이면 NULL 허용. STATUS 조건이면 필수이다 | `00000000-0000-0000-0000-000000000001` |
| 426 | 관계 구분 | `dependency_type` | `varchar(20)` | N | N | - | Y | `'REQUIRED'` | N | Y | N | Y | 선후행 관계 구분. REQUIRED, RECOMMENDED | `REQUIRED` |
| 427 | 요구 상태 | `required_status` | `varchar(20)` | N | N | - | N | - | N | Y | N | Y | STATUS 조건의 판정 기준. CREATED는 유효한 현재 산출물 존재, COMPLETED는 수행 완료, APPROVED는 현재 산출물 최종 승인을 뜻한다. project_activity.activity_status에 CREATED를 저장하지 않는다. STATUS 조건에서만 필수이며 상세 판정은 dependency_set_version별 판정 정의(definitions)를 따른다. | `APPROVED` |
| 428 | 조건 유형 | `condition_type` | `varchar(50)` | N | N | - | Y | `'STATUS'` | N | Y | N | Y | STATUS, ACTIVITY_SELECTED, TRACEABILITY_EXISTS, HIGH_RISK_COVERED, OPEN_DEVIATION_ZERO, ALL_SELECTED_APPROVED. 화면의 선행 단계 및 완료 조건을 판정하는 구분 | `STATUS` |
| 429 | 조건 값 | `condition_value` | `varchar(200)` | N | N | - | N | - | N | N | N | Y | 조건 판정 인자. STATUS + CREATED에서는 허용된 대상 산출물 테이블명(예: requirement)을 저장한다. 다른 조건의 인자는 해당 조건 구현에서 검증하며 불필요하면 NULL로 둔다. | - |
| 430 | 조건 설명 | `condition_description` | `text` | N | N | - | Y | - | N | N | N | Y | 활동 활성화에 필요한 선행 활동과 승인 상태의 설명 | `URS 승인완료` |
| 431 | 평가 순서 | `evaluation_order` | `integer` | N | N | - | Y | `1` | N | Y | N | Y | 동일 후행 활동의 조건 평가 순서. 평가 순서는 조건 간 AND/OR 관계를 바꾸지 않는다 | `1` |
| 432 | 사용 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 활성화 조건 사용 여부 | `TRUE` |
| 433 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 조건 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 434 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 조건 등록 사용자 | `00000000-0000-0000-0000-000000000001` |
| 435 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 조건 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 436 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 조건 최종 수정 사용자 | `00000000-0000-0000-0000-000000000001` |
| 437 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 조건 소프트 삭제 시각 | `2026-09-02T10:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_activity_dependency_type` | CHECK | `dependency_type` | CHECK (dependency_type IN ('REQUIRED','RECOMMENDED')) |
| `ck_activity_dependency_required_status` | CHECK | `required_status` | CHECK (required_status IS NULL OR required_status IN ('CREATED','COMPLETED','APPROVED')) |
| `ck_activity_dependency_condition_type` | CHECK | `condition_type` | CHECK (condition_type IN ('STATUS','ACTIVITY_SELECTED','TRACEABILITY_EXISTS','HIGH_RISK_COVERED','OPEN_DEVIATION_ZERO','ALL_SELECTED_APPROVED')) |
| `ck_activity_dependency_status_condition` | CHECK | `condition_type, predecessor_activity_id, required_status` | CHECK ((condition_type='STATUS' AND predecessor_activity_id IS NOT NULL AND required_status IS NOT NULL) OR (condition_type<>'STATUS' AND required_status IS NULL)) |
| `ck_activity_dependency_not_self` | CHECK | `successor_activity_id, predecessor_activity_id` | CHECK (predecessor_activity_id IS NULL OR predecessor_activity_id <> successor_activity_id) |
| `uq_activity_dependency_condition` | UNIQUE | `dependency_set_version, successor_activity_id, predecessor_activity_id, condition_type, condition_value, is_active, deleted_at` | UNIQUE (dependency_set_version, successor_activity_id, COALESCE(predecessor_activity_id, '00000000-0000-0000-0000-000000000000'::uuid), condition_type, COALESCE(condition_value, '')) WHERE is_active=TRUE AND deleted_at IS NULL |
| `rule_activity_dependency_cycle` | 업무 검증 | `successor_activity_id, predecessor_activity_id` | 같은 dependency_set_version의 활성 조건으로 선후행 순환이 생기면 저장하지 않는다. |
| `rule_activity_dependency_version_lock` | 업무 검증 | `dependency_set_version` | validation_project.dependency_set_version으로 채택된 버전의 행은 수정·비활성화·삭제하지 않는다. |

#### 업무 규칙

전체 활동 승인 조건은 선택된 실제 수행 활동만 평가한다. RTM은 선행·후행 활동 또는 독립 승인 조건으로 등록하지 않는다.

STATUS 조건에서는 predecessor_activity_id와 required_status가 필수이며 required_status는 CREATED/COMPLETED/APPROVED이다. 다른 조건에서는 필요하지 않은 선행 활동·상태 값은 NULL로 둔다. 활성 선후행 관계에 순환을 허용하지 않는다.

이 테이블은 신규 프로젝트에 적용할 전역 조건 템플릿이다. 변경 시 새 dependency_set_version으로 전체 조건 행을 생성하여 발행하며, 프로젝트가 채택한 버전의 행은 수정·비활성화·삭제하지 않는다. 조건 유형별 판정 의미(definitions)는 버전 이름으로 식별하는 고정 정의이며 같은 버전 이름에 다른 정의를 등록하지 않는다(QIA·FRA 판정 규칙 버전과 같은 방식). 프로젝트 생성 시 선택한 버전의 전체 내용을 validation_project.dependency_snapshot에 복사하며, 이후 조건의 수정·비활성화·삭제는 기존 프로젝트의 조건을 변경하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-project_closure_request"></a>
### 32. 프로젝트 종료 요청 (`project_closure_request`)

| 항목 | 정의 |
|---|---|
| 설명 | 정상종료·강제종료 사유와 요청별 검토·승인 진행 |
| Primary Key | `closure_request_id` |
| 주요 참조(FK) | `project_id, requested_by, workflow_instance_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 438 | 종료 요청 ID | `closure_request_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 439 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | validation_project.project_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 440 | 요청 순번 | `request_version` | `integer` | N | N | - | Y | - | N | N | N | Y | 같은 프로젝트의 종료 재요청 구분 | `1` |
| 441 | 종료 유형 | `closure_type` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | NORMAL=정상종료, FORCED=강제종료 | `NORMAL` |
| 442 | 요청 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT=작성중, REVIEW=검토중, APPROVAL=승인중, APPROVED=완료, REJECTED=반려, CANCELLED=취소 | `REVIEW` |
| 443 | 종료 사유 | `reason` | `text` | N | N | - | N | - | N | N | N | Y | 강제종료일 때 필수 | - |
| 444 | 요청 시 진행률 | `progress_snapshot` | `numeric(5,2)` | N | N | - | Y | - | N | N | N | Y | 종료 확인 화면에 표시한 요청 당시 진행률. RTM 제외 | `100.00` |
| 445 | 요청자 ID | `requested_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 446 | 요청 시각 | `requested_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 요청 시각 값 | `2026-09-01T00:00:00Z` |
| 447 | 종료 결재 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 448 | 종료 처리 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 종료 처리 시각 값 | `2026-09-01T00:00:00Z` |
| 449 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 값 | `2026-09-01T00:00:00Z` |
| 450 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 451 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 값 | `2026-09-01T00:00:00Z` |
| 452 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_project_closure_request_1` | UNIQUE | `project_id, request_version` | UNIQUE (project_id, request_version) |
| `ck_project_closure_request_2` | CHECK | `request_version` | CHECK (request_version >= 1) |
| `ck_project_closure_request_3` | CHECK | `progress_snapshot` | CHECK (progress_snapshot BETWEEN 0 AND 100) |
| `rule_project_closure_request_4` | 업무 검증 | `closure_type` | closure_type='FORCED'이면 reason은 비어 있을 수 없다. |
| `rule_project_closure_request_5` | 업무 검증 | - | 동일 프로젝트의 DRAFT/REVIEW/APPROVAL 상태 종료 요청은 최대 한 건이다. |
| `uq_project_closure_active` | UNIQUE | `project_id` | UNIQUE (project_id) WHERE status IN ('DRAFT','REVIEW','APPROVAL') |
| `ck_project_closure_request_status` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_project_closure_request_type` | CHECK | `closure_type` | CHECK (closure_type IN ('NORMAL','FORCED')) |

#### 업무 규칙

정상종료는 선택된 수행 활동과 필요한 산출물의 완료·승인 상태를 확인한다. RTM 독립 승인과 RTM 산출물은 종료 조건에서 제외한다.

서명자는 전자서명 및 결재 처리 이력으로 연결한다. workflow_instance의 대상은 project_closure_request/closure_request_id/CLOSE-{request_version}이고 프로젝트가 일치해야 한다. 최종 승인 후 validation_project.status와 종료 요약을 함께 반영하며 검토중/승인중은 프로젝트 종료 상태로 처리하지 않는다.

[↑ 맨 위로](#top)

---

## VP

<a id="table-vp_plan"></a>
### 33. 검증 계획 (`vp_plan`)

| 항목 | 정의 |
|---|---|
| 설명 | VP의 목차·본문 편집 및 업무 승인 개정 관리. |
| Primary Key | `vp_id` |
| 주요 참조(FK) | `project_id, workflow_instance_id, created_by, updated_by, disposal_workflow_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 453 | VP 개정 ID | `vp_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 454 | 개정 간 논리 ID | `vp_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 455 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | validation_project.project_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 456 | 계획 제목 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 프로젝트 검증 계획의 표시 제목 | `시스템 검증 계획` |
| 457 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 458 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 459 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 460 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 461 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 462 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 463 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 464 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 465 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 466 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 467 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 468 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-01T00:00:00Z` |
| 469 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 470 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_vp_plan_1` | UNIQUE | `vp_key, revision_number` | UNIQUE (vp_key, revision_number) |
| `ck_vp_plan_1_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_vp_plan_2` | UNIQUE | `vp_key, is_current_version` | UNIQUE (vp_key) WHERE is_current_version = TRUE |
| `ck_vp_plan_3` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_vp_plan_4` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_vp_plan_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `rule_vp_plan_5` | 업무 검증 | `workflow_instance_id` | 프로젝트당 VP 논리키는 하나이며 개정은 여러 건이다. APPROVED에는 workflow_instance_id 필수. |
| `ck_vp_plan_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

목차 추가·삭제·정렬·포함 여부·본문을 vp_section에 저장한다. VP는 vp_plan·vp_section 자체가 문서이며 별도 산출물 문서(deliverable_document)를 만들지 않는다. VP PDF는 report_generation.vp_id로 연결한다.

같은 vp_key의 모든 개정은 동일 프로젝트에 속한다. 개정 생성과 최신 개정 전환은 프로젝트 및 논리 항목을 잠그고 같은 트랜잭션에서 처리한다.

[↑ 맨 위로](#top)

---

<a id="table-vp_section"></a>
### 34. 검증 계획 목차 (`vp_section`)

| 항목 | 정의 |
|---|---|
| 설명 | VP 개정별 목차 제목·내용·표시 순서·포함 여부. |
| Primary Key | `vp_section_id` |
| 주요 참조(FK) | `vp_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 471 | 목차 ID | `vp_section_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 472 | VP 개정 ID | `vp_id` | `uuid` | N | Y | `vp_plan.vp_id` | Y | - | N | Y | N | Y | vp_plan.vp_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 473 | 목차 논리 키 | `section_key` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 개정 간 유지하는 목차 식별 키 | `purpose` |
| 474 | 목차 제목 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 목차 제목 | `목적` |
| 475 | 목차 내용 | `content` | `text` | N | N | - | Y | - | N | N | N | Y | 목차 내용 | `본 계획의 검증 목적` |
| 476 | 번역 제목 | `translated_title` | `varchar(255)` | N | N | - | N | - | N | N | N | Y | 목차 제목의 영문 번역. '영어 버전 보기'에서 원문 아래에 표시하며 번역 전 NULL | `Purpose` |
| 477 | 번역 본문 | `translated_content` | `text` | N | N | - | N | - | N | N | N | Y | 목차 내용의 영문 번역. 직접 입력하거나 AI 번역을 적용해 채우며, 다시 적용하면 이전 번역을 덮어쓴다. 원문(title·content)은 바꾸지 않는다. 번역 칸(translated_title·translated_content)은 원문과 같은 VP 문서로 함께 전자서명하므로 서명 원문(signed_payload)에 포함하며, 승인 후 번역 수정은 원문과 같이 새 개정에서 다시 승인받는다 | `Validation purpose of this plan` |
| 478 | 표시 순서 | `sort_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 표시 순서 | `1` |
| 479 | 산출물 포함 여부 | `is_enabled` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 산출물 포함 여부 | `TRUE` |
| 480 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 481 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 482 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 483 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_vp_section_1` | UNIQUE | `vp_id, section_key` | UNIQUE (vp_id, section_key) |
| `uq_vp_section_1_2` | UNIQUE | `vp_id, sort_order` | UNIQUE (vp_id, sort_order) |
| `ck_vp_section_1_3` | CHECK | `sort_order` | CHECK (sort_order >= 1) |

#### 업무 규칙

상신(REVIEW) 이후 VP의 하위 목차는 직접 수정하지 않으며, 수정이 필요하면 새 VP 개정에 복사하여 편집한다. AI 초안 생성 후 사용자가 저장한 내용도 content에 기록하며, 반영한 AI 결과 항목은 ai_result_item.target_entity_type=VP_SECTION으로 이 행을 가리킨다.

목차 추가는 입력 팝업 없이 바로 새 목차 행을 만든다. 제목은 '새 목차', 본문(content)은 빈 문자열('')로 시작하며, section_key는 서버가 생성하고 sort_order는 현재 마지막 순서의 다음 값으로 한다. 번역 칸(translated_title·translated_content)은 산출물 목차(deliverable_section)와 같은 방식으로 관리하며 상신(REVIEW) 이후에는 수정하지 않는다.

[↑ 맨 위로](#top)

---

## QIA

<a id="table-qia_assessment"></a>
### 35. 품질 영향 평가 헤더 (`qia_assessment`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트별 QIA 모듈 목록과 Part 11 공통 질문 응답을 관리하는 평가 헤더. |
| Primary Key | `qia_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 484 | QIA ID | `qia_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | QIA 평가 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 485 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | Y | Y | N | Y | validation_project.project_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 486 | Part 11 Q1 전자기록의 종이기록 대체 여부 | `p11_q1` | `varchar(3)` | N | N | - | N | - | N | N | N | Y | 전자 기록이 종이 기록을 대체합니까? 응답 Yes / No. 작성 중 미응답은 NULL이며 QIA 문서 상신 시 필수 | `No` |
| 487 | Part 11 Q2 전자서명 사용 여부 | `p11_q2` | `varchar(3)` | N | N | - | N | - | N | N | N | Y | 전자 서명을 사용합니까? 응답 Yes / No. 작성 중 미응답은 NULL이며 QIA 문서 상신 시 필수 | `No` |
| 488 | Part 11 Q3 기록 이력의 규제 증빙 여부 | `p11_q3` | `varchar(3)` | N | N | - | N | - | N | N | N | Y | 기록 생성·변경 이력이 규제 증빙입니까? 응답 Yes / No. 작성 중 미응답은 NULL이며 QIA 문서 상신 시 필수 | `No` |
| 489 | Part 11 Q4 접근 통제·사용자 식별 필요 여부 | `p11_q4` | `varchar(3)` | N | N | - | N | - | N | N | N | Y | 접근 통제와 사용자 식별이 필요합니까? 응답 Yes / No. 작성 중 미응답은 NULL이며 QIA 문서 상신 시 필수 | `No` |
| 490 | Part 11 Q5 장기 보관·검색 필요 여부 | `p11_q5` | `varchar(3)` | N | N | - | N | - | N | N | N | Y | 기록의 장기 보관과 검색이 필요합니까? 응답 Yes / No. 작성 중 미응답은 NULL이며 QIA 문서 상신 시 필수 | `No` |
| 491 | Part 11 Q6 시스템 간 전자기록 전송 여부 | `p11_q6` | `varchar(3)` | N | N | - | N | - | N | N | N | Y | 시스템 간 전자 기록 전송이 있습니까? 응답 Yes / No. 작성 중 미응답은 NULL이며 QIA 문서 상신 시 필수 | `No` |
| 492 | Part11 평가 결론 | `part11_result` | `text` | N | N | - | N | - | N | N | N | N | 6개 응답에서 자동 계산한 표시값. 미응답 문항이 있으면 NULL(미평가), 모두 응답한 경우 하나라도 Yes이면 적용, 모두 No이면 비적용. 직접 입력하지 않음 | `Part 11 비적용` |
| 493 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 494 | 질문 세트 버전 | `question_set_version` | `varchar(50)` | N | N | - | Y | `'UI-P11-1'` | N | N | N | Y | 6개 질문 문구·순서를 고정하는 버전 | `UI-P11-1` |
| 495 | 판정 규칙 버전 | `rule_version` | `varchar(50)` | N | N | - | Y | `'UI-P11-1'` | N | N | N | Y | 응답 중 하나 이상이 Yes이면 적용으로 판정하는 규칙의 버전 | `UI-P11-1` |
| 496 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 497 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 498 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 499 | 적용 질문 원문 | `question_set_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | {version,questions:[{question_id,field_name,text,sort_order,answer_options}]}. 선택한 버전의 모든 질문·문구·순서·응답 선택값을 저장한다. | - |
| 500 | 적용 판정 규칙 원문 | `rule_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | {version,input_fields,normalization,expression,result_mapping}. 논리식·응답 해석·판정값 매핑을 포함한 전체 정의 | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_qia_assessment_1` | UNIQUE | `project_id` | UNIQUE (project_id) |
| `rule_qia_assessment_2` | 업무 검증 | `part11_result` | part11_result는 응답과 같은 트랜잭션에서 재계산하는 캐시이며 독립 수정 금지. 미응답 문항이 있으면 NULL(미평가)이다. |
| `ck_qia_assessment_3` | CHECK | `p11_q1, p11_q2, p11_q3, p11_q4, p11_q5, p11_q6` | CHECK ((p11_q1 IS NULL OR p11_q1 IN ('Yes','No')) AND (p11_q2 IS NULL OR p11_q2 IN ('Yes','No')) AND (p11_q3 IS NULL OR p11_q3 IN ('Yes','No')) AND (p11_q4 IS NULL OR p11_q4 IN ('Yes','No')) AND (p11_q5 IS NULL OR p11_q5 IN ('Yes','No')) AND (p11_q6 IS NULL OR p11_q6 IN ('Yes','No'))) |
| `rule_qia_assessment_4` | 업무 검증 | `p11_q1, p11_q2, p11_q3, p11_q4, p11_q5, p11_q6` | QIA 문서(deliverable_revision) 상신 시 p11_q1~p11_q6이 응답되어 있고, 문서에 포함된 모든 모듈은 프로세스가 1건 이상이며 모든 프로세스의 q1_val~q10_val가 응답되어 있어야 한다. 미응답 문항이 있으면 상신을 거부한다. |

#### 업무 규칙

Part 11 질문은 모듈별이 아닌 QIA 공통 응답이다. QIA 문서 상신 시 질문 버전·응답·규칙 버전·결과를 deliverable_revision의 원본/표 스냅샷에 고정한다. 현재 응답 변경으로 과거 승인 문서가 바뀌지 않는다.

문서의 승인 상태와 버전은 deliverable_document 및 deliverable_revision에서 관리한다. 모듈별 GxP 판정은 하위 프로세스에서 조회한다.

평가 작성 시 버전별 질문·규칙 정의를 복사하고 version 값이 question_set_version 및 rule_version과 일치하는지 서버에서 검증한다. 동일 버전 이름에 다른 정의를 등록하지 않는다. 새 전역 버전을 기존 평가에 자동 적용하지 않는다. 계산에는 저장한 정의를 사용하며 단순한 함수명이나 버전 문자열만으로 원문을 대체하지 않는다.

Part 11 공통 응답 또는 적용 정의를 변경해도 이미 상신·승인한 문서의 evaluation_definition_snapshot은 변경하지 않는다. QIA 문서 상신 시 공통 평가와 포함된 모든 프로세스의 전체 질문·규칙·응답·판정을 evaluation_definition_snapshot에 함께 고정한다.

[↑ 맨 위로](#top)

---

<a id="table-qia_module_item"></a>
### 36. QIA 모듈 상세 평가 (`qia_module_item`)

| 항목 | 정의 |
|---|---|
| 설명 | QIA 모듈 이름·설명과 모듈별 승인·폐기·개정 관리. |
| Primary Key | `qia_module_item_id` |
| 주요 참조(FK) | `qia_id, workflow_instance_id, created_by, updated_by, disposal_workflow_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 501 | QIA 모듈 항목 ID | `qia_module_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | QIA 모듈 평가 항목 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 502 | 개정 간 논리 ID | `module_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 503 | QIA ID | `qia_id` | `uuid` | N | Y | `qia_assessment.qia_id` | Y | - | N | Y | N | Y | 상위 QIA 평가 식별자 | `00000000-0000-0000-0000-000000000001` |
| 504 | 모듈 코드 | `module_code` | `varchar(20)` | N | N | - | N | - | N | Y | N | Y | 선택 내부 모듈 코드. 화면 승인번호 item_number와 구분 | `MOD-001` |
| 505 | 모듈명 | `module_name` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 상위 모듈명 | `품질관리` |
| 506 | 모듈 설명 | `module_description` | `text` | N | N | - | N | - | N | N | N | Y | 모듈의 범위 및 목적 설명 | `품질관리 관련 종합 평가` |
| 507 | 평가 결과 | `result_type` | `varchar(20)` | N | N | - | N | - | N | N | N | N | 프로세스 판정의 집계 캐시. 프로세스가 없거나 미응답 문항이 있는 프로세스가 있으면 NULL(미평가), 그 외 한 프로세스라도 GXP이면 GXP, 아니면 NON_GXP. 직접 편집하지 않음 | `GXP` |
| 508 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각(UTC) | `2026-08-26T10:00:00Z` |
| 509 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각(UTC) | `2026-08-26T10:00:00Z` |
| 510 | 모듈 표시 순서 | `sort_order` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 모듈 표시 순서 | `1` |
| 511 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 512 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 513 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 514 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 515 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 516 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 517 | 항목 승인 번호 | `item_number` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 최초 승인 시 부여. 초안은 NULL, 개정 간 같은 번호 유지 | `QIA-001` |
| 518 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 519 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 520 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 521 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-01T00:00:00Z` |
| 522 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 523 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_qia_module_item_1` | 업무 검증 | `workflow_instance_id` | APPROVED에는 item_number와 workflow_instance_id 필수. 같은 프로젝트 안의 서로 다른 논리키에 동일 승인 번호를 배정하지 않는다. |
| `uq_qia_module_item_2` | UNIQUE | `module_key, revision_number` | UNIQUE (module_key, revision_number) |
| `ck_qia_module_item_2_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_qia_module_item_3` | UNIQUE | `module_key, is_current_version` | UNIQUE (module_key) WHERE is_current_version = TRUE |
| `ck_qia_module_item_4` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_qia_module_item_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_qia_module_item_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `ck_qia_module_item_6` | CHECK | `sort_order` | CHECK (sort_order >= 1) |
| `rule_qia_module_item_6` | 업무 검증 | - | 모듈 먼저 등록 후 프로세스를 추가할 수 있으므로 하위 프로세스 0건 초안을 허용한다. 상신 조건은 rule_qia_module_item_7을 따른다. |
| `rule_qia_module_item_7` | 업무 검증 | `status` | 모듈 개정 상신(REVIEW) 시 하위 프로세스가 1건 이상 있고 모든 프로세스의 q1_val~q10_val가 응답되어 있어야 한다. 미응답 문항이 있으면 상신을 거부한다. |
| `ck_qia_module_item_result_type` | CHECK | `result_type` | CHECK (result_type IS NULL OR result_type IN ('GXP','NON_GXP')) |
| `ck_qia_module_item_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

프로세스가 없는 모듈은 판정하지 않으며(result_type NULL, 미평가) 상신할 수 없다. 평가하지 않은 모듈이 NON_GXP로 승인되지 않도록 한다.

모듈과 프로세스는 1:N 관계이며 프로세스명과 10개 질문 응답은 qia_process에 저장한다. 개정 시 프로세스도 새 모듈 개정 아래 복제하며 승인 모듈의 프로세스 원문·응답은 불변이다.

같은 module_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 item_number는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

<a id="table-qia_process"></a>
### 37. QIA 프로세스 평가 (`qia_process`)

| 항목 | 정의 |
|---|---|
| 설명 | 모듈 개정 아래 프로세스명·설명과 GxP 10개 질문 응답. |
| Primary Key | `qia_process_id` |
| 주요 참조(FK) | `qia_module_item_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 524 | 프로세스 ID | `qia_process_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 525 | 모듈 개정 ID | `qia_module_item_id` | `uuid` | N | Y | `qia_module_item.qia_module_item_id` | Y | - | N | Y | N | Y | qia_module_item.qia_module_item_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 526 | 프로세스 논리 ID | `process_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | N | N | Y | 모듈 개정 간 유지하는 프로세스 식별자 | `00000000-0000-0000-0000-000000000001` |
| 527 | 내부 프로세스 코드 | `process_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 내부 프로세스 코드 | - |
| 528 | 프로세스명 | `process_name` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 프로세스명 | `시험 결과 입력` |
| 529 | 프로세스 설명 | `process_description` | `text` | N | N | - | N | - | N | N | N | Y | 프로세스 설명 | - |
| 530 | 표시 순서 | `sort_order` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 표시 순서 | `1` |
| 531 | 질문 세트 버전 | `question_set_version` | `varchar(50)` | N | N | - | Y | `'UI-GXP-1'` | N | N | N | Y | 질문 세트 버전 | `UI-GXP-1` |
| 532 | 판정 규칙 버전 | `rule_version` | `varchar(50)` | N | N | - | Y | `'UI-GXP-1'` | N | N | N | Y | 판정 규칙 버전 | `UI-GXP-1` |
| 533 | GxP Q1 | `q1_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 제품 품질, 환자 안전 또는 데이터 무결성에 직접 영향을 주는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 534 | GxP Q2 | `q2_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | GxP 의사결정에 사용되는 데이터를 생성하거나 처리하는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 535 | GxP Q3 | `q3_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 배치 출하 또는 품질 승인 절차를 지원하는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 536 | GxP Q4 | `q4_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 규제기관 제출 또는 검사 증빙에 사용되는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 537 | GxP Q5 | `q5_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 전자 기록의 생성·수정·보관을 수행하는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 538 | GxP Q6 | `q6_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 장비 또는 공정의 중요 파라미터를 제어하는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 539 | GxP Q7 | `q7_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 일탈, CAPA, 변경 관리 프로세스를 지원하는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 540 | GxP Q8 | `q8_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 사용자 권한이 품질 관련 기능 접근을 통제하는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 541 | GxP Q9 | `q9_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 외부 GxP 시스템과 중요 데이터를 교환하는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 542 | GxP Q10 | `q10_val` | `varchar(5)` | N | N | - | N | - | N | N | N | Y | 백업·복구 실패가 GxP 기록에 영향을 주는가? 응답 O / X. 작성 중 미응답은 NULL이며 모듈 상신 시 필수 | `X` |
| 543 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 544 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 545 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 546 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 547 | 적용 질문 원문 | `question_set_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | {version,questions:[{question_id,field_name,text,sort_order,answer_options}]}. 선택한 버전의 모든 질문·문구·순서·응답 선택값을 저장한다. | - |
| 548 | 적용 판정 규칙 원문 | `rule_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | {version,input_fields,normalization,expression,result_mapping}. 논리식·응답 해석·판정값 매핑을 포함한 전체 정의 | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_qia_process_1` | UNIQUE | `qia_module_item_id, process_key` | UNIQUE (qia_module_item_id, process_key) |
| `uq_qia_process_1_2` | UNIQUE | `qia_module_item_id, sort_order` | UNIQUE (qia_module_item_id, sort_order) |
| `ck_qia_process_1_3` | CHECK | `sort_order` | CHECK (sort_order >= 1) |
| `rule_qia_process_2` | 업무 검증 | `q1_val` | q1_val~q10_val는 작성 중 NULL(미응답)을 허용하며 모듈 상신 시 모두 응답해야 한다(rule_qia_module_item_7). |
| `ck_qia_process_3` | CHECK | `q1_val, q2_val, q3_val, q4_val, q5_val, q6_val, q7_val, q8_val, q9_val, q10_val` | CHECK ((q1_val IS NULL OR q1_val IN ('O','X')) AND (q2_val IS NULL OR q2_val IN ('O','X')) AND (q3_val IS NULL OR q3_val IN ('O','X')) AND (q4_val IS NULL OR q4_val IN ('O','X')) AND (q5_val IS NULL OR q5_val IN ('O','X')) AND (q6_val IS NULL OR q6_val IN ('O','X')) AND (q7_val IS NULL OR q7_val IN ('O','X')) AND (q8_val IS NULL OR q8_val IN ('O','X')) AND (q9_val IS NULL OR q9_val IN ('O','X')) AND (q10_val IS NULL OR q10_val IN ('O','X'))) |

#### 업무 규칙

GxP 판정 규칙: Q1=O이면서 Q2~Q10 중 O가 하나 이상이면 GXP, 그 외 NON_GXP. 판정은 응답에서 조회 계산한다. 미응답(NULL) 문항이 있으면 판정하지 않고 미평가(NULL)로 둔다.

상신(REVIEW) 이후 모듈에 종속된 질문 버전·응답은 직접 덮어쓰지 않는다. AI 자동 평가(ai_generation_job.job_type=EVALUATION)는 문항별 제안 응답과 판단 점수를 ai_result_item(QIA_ANSWER)에 저장하고, 사용자가 확인한 뒤 적용하면 q1_val~q10_val에 반영한다. AI 평가 결과도 작성 중인 모듈에만 적용한다.

평가 작성 시 버전별 질문·규칙 정의를 복사하고 version 값이 question_set_version 및 rule_version과 일치하는지 서버에서 검증한다. 동일 버전 이름에 다른 정의를 등록하지 않는다. 새 전역 버전을 기존 평가에 자동 적용하지 않는다. 계산에는 저장한 정의를 사용하며 단순한 함수명이나 버전 문자열만으로 원문을 대체하지 않는다.

승인 모듈의 질문·규칙·응답을 변경하려면 모듈을 새 개정하고 프로세스 및 적용 정의를 복사한다. 과거 모듈에 속한 원문은 그대로 보존한다.

[↑ 맨 위로](#top)

---

## VA

<a id="table-vendor_audit"></a>
### 38. 공급업체 감사 평가 (`vendor_audit`)

| 항목 | 정의 |
|---|---|
| 설명 | 공급업체명·감사일·감사자·첨부파일과 평가별 승인·개정 관리. |
| Primary Key | `audit_id` |
| 주요 참조(FK) | `project_id, auditor_user_id, workflow_instance_id, created_by, updated_by, disposal_workflow_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 549 | 감사 ID | `audit_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 공급업체 감사 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 550 | 개정 간 논리 ID | `audit_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 551 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | validation_project.project_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 552 | 문서 번호 | `document_number` | `varchar(100)` | N | N | - | N | - | N | Y | N | Y | 최초 승인 시 부여. 초안은 NULL, 같은 논리키의 개정은 번호 유지 | `VA-001` |
| 553 | 공급업체명 | `vendor_name` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | 감사 대상 공급업체명 | `Sample Vendor` |
| 554 | 감사 일자 | `audit_date` | `date` | N | N | - | Y | - | N | N | N | Y | 실제 감사 수행일. 작성자가 입력하며 개정 시 이전 개정 값을 복사한다 | `2026-09-16` |
| 555 | 감사자 | `auditor_name` | `varchar(100)` | N | N | - | Y | - | N | N | Y | Y | 감사를 수행한 감사자의 입력 당시 표시명. 사용자 이름이 바뀌어도 이력을 보존하며 개정 시 이전 개정 값을 복사한다 | `홍길동 · reviewer@example.test` |
| 556 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 557 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 558 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 559 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 560 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 561 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 562 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 563 | 감사자 계정 ID | `auditor_user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 감사를 수행한 감사자 계정. 작성자가 선택하며 개정 시 이전 개정 값을 복사한다 | `00000000-0000-0000-0000-000000000001` |
| 564 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 565 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 566 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 567 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 568 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-01T00:00:00Z` |
| 569 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 570 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_vendor_audit_1` | 업무 검증 | `workflow_instance_id` | APPROVED에는 document_number와 workflow_instance_id 필수. 같은 프로젝트 안의 서로 다른 논리키에 동일 승인 번호를 배정하지 않는다. |
| `uq_vendor_audit_2` | UNIQUE | `audit_key, revision_number` | UNIQUE (audit_key, revision_number) |
| `ck_vendor_audit_2_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_vendor_audit_3` | UNIQUE | `audit_key, is_current_version` | UNIQUE (audit_key) WHERE is_current_version = TRUE |
| `ck_vendor_audit_4` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_vendor_audit_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_vendor_audit_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `ck_vendor_audit_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

시스템명은 프로젝트가 연결한 시스템에서 조회한다. 첨부파일은 선택 항목이며 evidence_link(VENDOR_AUDIT)로 여러 개 연결한다(rule_evidence_link_3).

같은 audit_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 document_number는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

## URS

<a id="table-requirement"></a>
### 39. 사용자 요구사항 명세 (`requirement`)

| 항목 | 정의 |
|---|---|
| 설명 | 화면 요구사항의 분류·내용·규정 근거·등록 출처 및 승인 개정 관리. |
| Primary Key | `requirement_id` |
| 주요 참조(FK) | `project_id, created_by, workflow_instance_id, updated_by, disposal_workflow_id, source_library_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 571 | 요구사항 ID | `requirement_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 요구사항 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 572 | 개정 간 논리 ID | `requirement_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 573 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | validation_project.project_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 574 | 항목 번호 | `item_number` | `varchar(50)` | N | N | - | N | - | N | Y | N | Y | 최초 승인 시 부여. 초안은 NULL, 같은 논리키의 개정은 번호 유지 | `URS-001` |
| 575 | 대분류 | `category` | `varchar(100)` | N | N | - | Y | - | N | Y | N | Y | URS 대분류명. validation_category 목록에서 고르거나 직접 입력하며 분류표와 연결하지 않는다. 라이브러리·시스템 패키지에서 등록하면 원본의 분류 이름을 복사한다 | `컴퓨터시스템` |
| 576 | 중분류 | `middle_category` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | URS 중분류명. 입력 방식은 category와 같다 | `공통통제` |
| 577 | 소분류 | `sub_category` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | URS 소분류명. 입력 방식은 category와 같으며, 기능명 칸이 없으므로 화면의 항목명으로도 쓴다 | `전자기록공통` |
| 578 | 요구사항 상세 | `requirement_text` | `text` | N | N | - | Y | - | N | N | N | Y | 요구사항 상세 명세 내용 | `전자서명 시 서명자 ID, 서명 일시...` |
| 579 | 근거 규정 | `regulation` | `text` | N | N | - | N | - | N | N | N | Y | 수기 규정 근거 또는 마스터 미연결 원문. 정규 조항 연결은 requirement_regulation에서 관리 | `CSV 규정 근거 검토 메모` |
| 580 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 581 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 582 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 583 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 584 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 585 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 요구사항 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 586 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 587 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 588 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 589 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 590 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 591 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-01T00:00:00Z` |
| 592 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 593 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 594 | 등록 출처 | `source_type` | `varchar(30)` | N | N | - | Y | `'MANUAL'` | N | N | N | Y | MANUAL / LIBRARY / SYSTEM_PACKAGE / AI_DRAFT | `MANUAL` |
| 595 | 원본 라이브러리 ID | `source_library_id` | `uuid` | N | Y | `library_item.library_id` | N | - | N | Y | N | Y | library_item.library_id 참조. 라이브러리 또는 시스템 패키지에서 등록하면 원본 라이브러리 항목을 저장한다 | `00000000-0000-0000-0000-000000000001` |
| 596 | 기타 출처 식별값 | `source_reference` | `varchar(200)` | N | N | - | N | - | N | N | N | Y | 시스템 패키지 또는 AI 초안의 식별값. 시스템 패키지는 시스템의 소분류 코드를 저장한다. 외부/다형 출처이므로 DB FK 아님 | `C7-2-1` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_requirement_1` | 업무 검증 | `workflow_instance_id` | APPROVED에는 item_number와 workflow_instance_id 필수. 같은 프로젝트 안의 서로 다른 논리키에 동일 승인 번호를 배정하지 않는다. |
| `uq_requirement_2` | UNIQUE | `requirement_key, revision_number` | UNIQUE (requirement_key, revision_number) |
| `ck_requirement_2_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_requirement_3` | UNIQUE | `requirement_key, is_current_version` | UNIQUE (requirement_key) WHERE is_current_version = TRUE |
| `ck_requirement_4` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_requirement_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_requirement_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `ck_requirement_6` | CHECK | `source_type` | CHECK (source_type IN ('MANUAL','LIBRARY','SYSTEM_PACKAGE','AI_DRAFT')) |
| `rule_requirement_6` | 업무 검증 | `source_type, source_library_id` | LIBRARY이면 source_library_id 필수 |
| `rule_requirement_7` | 업무 검증 | `category, middle_category, sub_category` | 대·중·소분류는 저장 때부터 모두 필수이며(NOT NULL) 공백만 있는 값은 허용하지 않는다. 분류는 validation_category 목록에서 고르거나 직접 입력할 수 있다. |
| `ck_requirement_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

라이브러리/시스템 패키지/AI에서 가져온 내용은 이 항목의 초안으로 복사하여 편집한다. 출처 변경이 승인된 업무 항목에 자동 반영되지 않는다.

URS 분류는 대분류(category)·중분류(middle_category)·소분류(sub_category) 이름으로 저장한다. 화면에서 validation_category 목록을 고르거나 직접 입력할 수 있으며, 저장한 분류는 분류표나 라이브러리의 분류와 연결하지 않는다. 기능명 칸은 두지 않으며 화면의 항목명은 소분류명을 쓴다. 라이브러리 또는 시스템 패키지에서 등록하면 원본의 대·중·소분류 이름만 복사하고, 시스템 패키지 그룹핑은 대·중·소분류를 기준으로 한다.

requirement_id는 특정 개정행 PK이다. DQ/FRA/시험/규정은 해당 개정행에 연결한다. requirement_key별 최신 초안과 최신 승인 개정을 구분한다.

규정 조항은 requirement_regulation으로 연결하고 개정 복제 시 인용도 복사한다. RTM의 연결 상태는 업무 관계와 판정 결과에서 조회한다.

같은 requirement_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 item_number는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

## FDS

<a id="table-fds_spec"></a>
### 40. 기능 설계 명세서 (`fds_spec`)

| 항목 | 정의 |
|---|---|
| 설명 | F&DS 그룹의 FDS 업로드 문서와 파일 개정·승인 이력. 프로젝트당 여러 문서를 허용. |
| Primary Key | `fds_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by, workflow_instance_id, disposal_workflow_id, file_id, uploaded_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 597 | FDS ID | `fds_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | FDS 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 598 | 개정 간 논리 ID | `fds_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 599 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연관 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 600 | FDS 번호 | `fds_no` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 최초 승인 시 부여. 초안은 NULL, 같은 논리키의 개정은 번호 유지 | `FDS-001` |
| 601 | FDS 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 설계 문서의 표시 제목으로 업로드 파일명을 사용 | `FDS_ver1.pdf` |
| 602 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 603 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 604 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 605 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 606 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 607 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 608 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | FDS 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 609 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 610 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | FDS 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 611 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 미승인 초안 삭제 시각. 승인 이력 있는 항목은 삭제 대신 폐기 승인 처리 | `2026-09-01T00:00:00Z` |
| 612 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 613 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 614 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-01T00:00:00Z` |
| 615 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 616 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 617 | 업로드 파일 ID | `file_id` | `uuid` | N | Y | `file_asset.file_id` | N | - | N | Y | N | Y | 해당 설계 개정에 업로드한 파일. 교체하면 새 개정행과 새 파일 ID 생성. 파일 검사 전에 만든 초안(DRAFT)은 NULL일 수 있으며 검사 통과 시 file_link_request(PRIMARY_FILE)에 따라 채운다. DRAFT가 아니면 필수(ck_fds_spec_file_required) | `00000000-0000-0000-0000-000000000001` |
| 618 | 업로드 시각 | `uploaded_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 이 파일 개정을 업로드한 시각 | `2026-09-01T00:00:00Z` |
| 619 | 업로더 ID | `uploaded_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_fds_spec_1` | 업무 검증 | `workflow_instance_id` | APPROVED에는 fds_no와 workflow_instance_id 필수. 같은 프로젝트 안의 서로 다른 논리키에 동일 승인 번호를 배정하지 않는다. |
| `uq_fds_spec_2` | UNIQUE | `fds_key, revision_number` | UNIQUE (fds_key, revision_number) |
| `ck_fds_spec_2_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_fds_spec_3` | UNIQUE | `fds_key, is_current_version` | UNIQUE (fds_key) WHERE is_current_version = TRUE |
| `ck_fds_spec_4` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_fds_spec_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_fds_spec_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `ck_fds_spec_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |
| `ck_fds_spec_file_required` | CHECK | `status, file_id` | CHECK (status = 'DRAFT' OR file_id IS NOT NULL) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

F&DS는 하나의 수행 활동이며 문서 종류의 표시 순서는 FDS 다음 DDS이다. DDS에 FDS 선행 승인 또는 단일 부모 FDS를 필수로 강제하지 않는다.

파일 교체 이력은 같은 논리키의 이전 개정행에서 조회한다. DQ는 이 테이블 PK를 정확한 승인 파일 개정으로 참조한다.

업로드 직후 파일 검사가 끝나기 전에도 초안을 만들 수 있으며, 검사를 통과하면 Worker가 file_link_request에 따라 file_id를 채운다. 초안을 삭제(deleted_at)하면 그 초안을 대상으로 하는 미연결 예약을 같은 트랜잭션에서 CANCELLED로 바꾼다(rule_file_link_request_3).

같은 fds_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 fds_no는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

## DDS

<a id="table-dds_spec"></a>
### 41. 상세 설계 명세서 (`dds_spec`)

| 항목 | 정의 |
|---|---|
| 설명 | F&DS 그룹의 DDS 업로드 문서와 파일 개정·승인 이력. 프로젝트당 여러 문서를 허용. |
| Primary Key | `dds_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by, workflow_instance_id, disposal_workflow_id, file_id, uploaded_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 620 | DDS ID | `dds_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | DDS 문서 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 621 | 개정 간 논리 ID | `dds_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 622 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | DDS가 속한 Validation 프로젝트 | `00000000-0000-0000-0000-000000000001` |
| 623 | DDS 번호 | `dds_no` | `varchar(50)` | N | N | - | N | - | N | Y | N | Y | 최초 승인 시 부여. 초안은 NULL, 같은 논리키의 개정은 번호 유지 | `DDS-001` |
| 624 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 설계 문서의 표시 제목으로 업로드 파일명을 사용 | `DDS_ver1.pdf` |
| 625 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 626 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 627 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 628 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 629 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 630 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | DDS 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 631 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | DDS 작성 사용자 | `00000000-0000-0000-0000-000000000001` |
| 632 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | DDS 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 633 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | DDS 최종 수정 사용자 | `00000000-0000-0000-0000-000000000001` |
| 634 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 미승인 초안 삭제 시각. 승인 이력 있는 항목은 삭제 대신 폐기 승인 처리 | `2026-09-02T10:00:00Z` |
| 635 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 636 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 637 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-02T10:00:00Z` |
| 638 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 639 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 640 | 업로드 파일 ID | `file_id` | `uuid` | N | Y | `file_asset.file_id` | N | - | N | Y | N | Y | 해당 설계 개정에 업로드한 파일. 교체하면 새 개정행과 새 파일 ID 생성. 파일 검사 전에 만든 초안(DRAFT)은 NULL일 수 있으며 검사 통과 시 file_link_request(PRIMARY_FILE)에 따라 채운다. DRAFT가 아니면 필수(ck_dds_spec_file_required) | `00000000-0000-0000-0000-000000000001` |
| 641 | 업로드 시각 | `uploaded_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 이 파일 개정을 업로드한 시각 | `2026-09-01T00:00:00Z` |
| 642 | 업로더 ID | `uploaded_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_dds_spec_1` | 업무 검증 | `workflow_instance_id` | APPROVED에는 dds_no와 workflow_instance_id 필수. 같은 프로젝트 안의 서로 다른 논리키에 동일 승인 번호를 배정하지 않는다. |
| `uq_dds_spec_2` | UNIQUE | `dds_key, revision_number` | UNIQUE (dds_key, revision_number) |
| `ck_dds_spec_2_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_dds_spec_3` | UNIQUE | `dds_key, is_current_version` | UNIQUE (dds_key) WHERE is_current_version = TRUE |
| `ck_dds_spec_4` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_dds_spec_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_dds_spec_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `ck_dds_spec_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |
| `ck_dds_spec_file_required` | CHECK | `status, file_id` | CHECK (status = 'DRAFT' OR file_id IS NOT NULL) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

F&DS는 하나의 수행 활동이며 문서 종류의 표시 순서는 FDS 다음 DDS이다. DDS에 FDS 선행 승인 또는 단일 부모 FDS를 필수로 강제하지 않는다.

파일 교체 이력은 같은 논리키의 이전 개정행에서 조회한다. DQ는 이 테이블 PK를 정확한 승인 파일 개정으로 참조한다.

업로드 직후 파일 검사가 끝나기 전에도 초안을 만들 수 있으며, 검사를 통과하면 Worker가 file_link_request에 따라 file_id를 채운다. 초안을 삭제(deleted_at)하면 그 초안을 대상으로 하는 미연결 예약을 같은 트랜잭션에서 CANCELLED로 바꾼다(rule_file_link_request_3).

같은 dds_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 dds_no는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

## DQ

<a id="table-dq_assessment"></a>
### 42. 설계 적격성 평가 (`dq_assessment`)

| 항목 | 정의 |
|---|---|
| 설명 | DQ 평가 항목을 묶는 프로젝트별 헤더. |
| Primary Key | `dq_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 643 | DQ ID | `dq_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | DQ 평가 문서 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 644 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연관 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 645 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 설계 적격성 평가 문서 제목 | `설계 적격성 평가 (URS → FDS/DDS 매핑)` |
| 646 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 647 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | DQ 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 648 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 649 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | DQ 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 650 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각 | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_dq_assessment_1` | UNIQUE | `project_id, deleted_at` | UNIQUE (project_id) WHERE deleted_at IS NULL |

#### 업무 규칙

항목별 업무 승인/개정은 자식 테이블에서 관리하고 생성 문서의 번호·버전·승인 상태는 deliverable_document/deliverable_revision에서 관리한다. 헤더의 승인 상태를 하위 항목 전체에 일괄 복사하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-dq_item"></a>
### 43. DQ 상세 평가 항목 (`dq_item`)

| 항목 | 정의 |
|---|---|
| 설명 | 승인 URS와 FDS/DDS 파일 개정을 대조한 코멘트·판정·Fail 사유·수행 및 항목 승인 개정 관리. |
| Primary Key | `dq_item_id` |
| 주요 참조(FK) | `dq_id, requirement_id, created_by, updated_by, fds_revision_id, dds_revision_id, executed_by, workflow_instance_id, disposal_workflow_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 651 | DQ 항목 ID | `dq_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | DQ 세부 항목 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 652 | 개정 간 논리 ID | `dq_item_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 653 | DQ ID | `dq_id` | `uuid` | N | Y | `dq_assessment.dq_id` | Y | - | N | Y | N | Y | 상위 DQ 문서 식별자 | `00000000-0000-0000-0000-000000000001` |
| 654 | URS 항목 ID | `requirement_id` | `uuid` | N | Y | `requirement.requirement_id` | Y | - | N | Y | N | Y | 매핑 대상 URS 식별자 (FK) | `00000000-0000-0000-0000-000000000001` |
| 655 | URS 번호 | `urs_no` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | requirement_id가 가리키는 승인 개정의 번호 스냅샷. 직접 입력하지 않음 | `URS-001` |
| 656 | URS 요구사항 | `urs_description` | `text` | N | N | - | Y | - | N | N | N | Y | requirement_id가 가리키는 승인 개정의 요구사항 내용 스냅샷. 직접 입력하지 않음 | `사용자 로그인 및 전자서명 기능` |
| 657 | 판정 | `result_status` | `varchar(10)` | N | N | - | N | - | N | N | N | Y | PASS / FAIL / NA. NA=해당 없음, 미판정은 NULL | `PASS` |
| 658 | 비고 | `remarks` | `text` | N | N | - | N | - | N | N | N | Y | 검토 관련 특이사항 및 비고 | `FDS 및 DDS 설계 반영 완료 확인` |
| 659 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 660 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 661 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 662 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 663 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 미승인 초안 삭제 시각. 승인 이력 있는 항목은 삭제 대신 폐기 승인 처리 | `2026-09-01T00:00:00Z` |
| 664 | FDS 승인 개정 ID | `fds_revision_id` | `uuid` | N | Y | `fds_spec.fds_id` | N | - | N | Y | N | Y | fds_spec.fds_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 665 | FDS 검토 코멘트 | `fds_comment` | `text` | N | N | - | N | - | N | N | N | Y | FDS 검토 코멘트 | - |
| 666 | DDS 승인 개정 ID | `dds_revision_id` | `uuid` | N | Y | `dds_spec.dds_id` | N | - | N | Y | N | Y | dds_spec.dds_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 667 | DDS 검토 코멘트 | `dds_comment` | `text` | N | N | - | N | - | N | N | N | Y | DDS 검토 코멘트 | - |
| 668 | Fail 사유 | `fail_reason` | `text` | N | N | - | N | - | N | N | N | Y | Fail 사유 | - |
| 669 | 판정 수행자 ID | `executed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 670 | 판정 수행 시각 | `executed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 판정 수행 시각 | `2026-09-01T00:00:00Z` |
| 671 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 672 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 673 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 674 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 675 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 676 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 677 | 항목 승인 번호 | `item_number` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 최초 승인 시 부여. 초안은 NULL, 개정 간 같은 번호 유지 | `DQ-001` |
| 678 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 679 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-01T00:00:00Z` |
| 680 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 681 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_dq_item_1` | 업무 검증 | `workflow_instance_id` | APPROVED에는 item_number와 workflow_instance_id 필수. 같은 프로젝트 안의 서로 다른 논리키에 동일 승인 번호를 배정하지 않는다. |
| `uq_dq_item_2` | UNIQUE | `dq_item_key, revision_number` | UNIQUE (dq_item_key, revision_number) |
| `ck_dq_item_2_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_dq_item_3` | UNIQUE | `dq_item_key, is_current_version` | UNIQUE (dq_item_key) WHERE is_current_version = TRUE |
| `ck_dq_item_4` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_dq_item_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_dq_item_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `ck_dq_item_6` | CHECK | `result_status` | CHECK (result_status IS NULL OR result_status IN ('PASS','FAIL','NA')) |
| `ck_dq_item_fail_reason` | CHECK | `result_status, fail_reason` | CHECK (result_status <> 'FAIL' OR (fail_reason IS NOT NULL AND length(trim(fail_reason)) > 0)) |
| `rule_dq_item_7` | 업무 검증 | `result_status, executed_by, executed_at` | 승인 요청 시 result_status·executed_by·executed_at 필수이며 FDS/DDS 중 하나 이상 같은 프로젝트의 유효 승인 개정이어야 한다. requirement_id도 같은 프로젝트의 승인 개정이어야 한다. |
| `ck_dq_item_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

fds_revision_id와 dds_revision_id는 승인된 설계 문서의 정확한 개정행을 참조한다. 파일명·문서번호·버전은 연결한 fds_spec/dds_spec에서 조회한다.

수행자는 executed_by로 저장하며 검토·승인자는 workflow_instance와 approval_action에서 조회한다. NA(해당 없음) 판정도 미판정과 구분하고 설계 연결을 확인한다. DQ FAIL은 시험 일탈을 자동 생성하지 않는다.

같은 dq_item_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 item_number는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

## FRA

<a id="table-fra_assessment"></a>
### 44. 기능 위험평가 (`fra_assessment`)

| 항목 | 정의 |
|---|---|
| 설명 | FRA 평가 항목을 묶는 프로젝트별 헤더. |
| Primary Key | `fra_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 682 | FRA ID | `fra_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | FRA 평가 문서 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 683 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연관 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 684 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | FMEA 기반 기능 위험평가 문서 제목 | `FMEA 기반 기능 위험평가` |
| 685 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 686 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | FRA 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 687 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 688 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | FRA 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 689 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각 | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_fra_assessment_1` | UNIQUE | `project_id, deleted_at` | UNIQUE (project_id) WHERE deleted_at IS NULL |

#### 업무 규칙

항목별 업무 승인/개정은 자식 테이블에서 관리하고 생성 문서의 번호·버전·승인 상태는 deliverable_document/deliverable_revision에서 관리한다. 헤더의 승인 상태를 하위 항목 전체에 일괄 복사하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-fra_item"></a>
### 45. FRA 위험 상세 항목 (`fra_item`)

| 항목 | 정의 |
|---|---|
| 설명 | 승인 URS와 연결한 기능·위험 시나리오·원인·영향·현재 통제·위험 점수·등록 출처 및 항목 승인 개정 관리. |
| Primary Key | `fra_item_id` |
| 주요 참조(FK) | `fra_id, requirement_id, created_by, updated_by, sop_clause_id, workflow_instance_id, disposal_workflow_id, source_library_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 690 | 위험 항목 ID | `fra_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | FRA 위험 세부 항목 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 691 | 개정 간 논리 ID | `fra_item_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 개정 간 유지하는 식별자. 개정행 PK와 구분 | `00000000-0000-0000-0000-000000000001` |
| 692 | FRA ID | `fra_id` | `uuid` | N | Y | `fra_assessment.fra_id` | Y | - | N | Y | N | Y | 상위 FRA 문서 식별자 | `00000000-0000-0000-0000-000000000001` |
| 693 | URS 항목 ID | `requirement_id` | `uuid` | N | Y | `requirement.requirement_id` | N | - | N | Y | N | Y | 동일 프로젝트의 승인된 URS 개정. 초안 NULL 허용, 승인 요청 전 필수 | `00000000-0000-0000-0000-000000000001` |
| 694 | URS 참조번호 | `urs_no` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 연결한 요구사항 개정의 승인번호 표시 스냅샷. requirement_id와 일치하며 독립 입력하지 않음 | `URS-001` |
| 695 | 기능명 | `feature_name` | `varchar(200)` | N | N | - | Y | - | N | N | N | Y | 위험 평가 대상 기능명 | `전자서명` |
| 696 | 위험 시나리오 | `risk_scenario` | `text` | N | N | - | Y | - | N | N | N | Y | FMEA 위험 발생 시나리오 설명 | `전자서명 시 비밀번호 검증 미수행` |
| 697 | 원인 | `potential_cause` | `text` | N | N | - | N | - | N | N | N | Y | 위험 시나리오가 일어나게 하는 잠재적 원인. 선택 입력, 화면 입력 최대 4000자 | `계정 권한 설정 오류` |
| 698 | 영향 | `effects` | `text` | N | N | - | N | - | N | N | N | Y | 위험이 발생했을 때 미치는 영향. 선택 입력, 화면 입력 최대 4000자 | `GMP 기록이 무단으로 변경될 수 있음` |
| 699 | 현재 통제 | `current_process_control` | `text` | N | N | - | N | - | N | N | N | Y | 위험을 막거나 발견하기 위해 현재 운영 중인 관리 조치. 선택 입력, 화면 입력 최대 4000자 | `로그인 인증` |
| 700 | 승인 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중) / REVIEW(검토중) / APPROVAL(승인중) / APPROVED(승인완료) / REJECTED(반려) / CANCELLED(취소). REJECTED·CANCELLED는 이 개정의 종결 상태이며 이후 수정은 새 개정으로 처리 | `DRAFT` |
| 701 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 702 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 703 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 704 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 705 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 미승인 초안 삭제 시각. 승인 이력 있는 항목은 삭제 대신 폐기 승인 처리 | `2026-09-01T00:00:00Z` |
| 706 | 심각도 SEV | `severity` | `smallint` | N | N | - | N | - | N | N | N | Y | 화면 입력 1~5. 미입력은 NULL이며 FRA 항목 상신 시 필수 | `5` |
| 707 | 발생가능성 OCC | `occurrence` | `smallint` | N | N | - | N | - | N | N | N | Y | 화면 입력 1~5. 미입력은 NULL이며 FRA 항목 상신 시 필수 | `2` |
| 708 | 검출도 DET | `detectability` | `varchar(1)` | N | N | - | N | - | N | N | N | Y | H / M / L. 미입력은 NULL이며 FRA 항목 상신 시 필수 | `M` |
| 709 | 판정 규칙 버전 | `rule_version` | `varchar(50)` | N | N | - | Y | `'UI-FRA-1'` | N | N | N | Y | 판정 규칙 버전 | `UI-FRA-1` |
| 710 | 승인 시 계산 결과 | `risk_result_snapshot` | `jsonb` | N | N | - | N | - | N | N | N | Y | 승인 당시 RP·RC·RPG·NT·Action Plan 자동 결과. 직접 입력하지 않음 | `{"RP":10,"RC":1,"RPG":"H","NT":"N","actionPlan":"Test 수행"}` |
| 711 | SOP 근거 조항 ID | `sop_clause_id` | `uuid` | N | Y | `regulatory_clause.regulatory_clause_id` | N | - | N | Y | N | Y | RTM 화면의 SOP 연결을 원본 위험 항목에 저장 | `00000000-0000-0000-0000-000000000001` |
| 712 | 수기 SOP 참조 | `sop_reference_note` | `text` | N | N | - | N | - | N | N | N | Y | 조항 마스터에 아직 없는 SOP 참조 원문 | - |
| 713 | 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 해당 개정의 화면 표시 버전 | `ver1` |
| 714 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 논리키별 1부터 증가 | `1` |
| 715 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 시 입력하는 변경 사유. revision_number ≥ 2이면 필수 | `요구사항 변경` |
| 716 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 논리키의 최신 개정. 최신 승인본 여부와 구분 | `TRUE` |
| 717 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정의 업무 승인 절차. 검토·승인자와 서명은 연결된 절차/처리 이력에서 조회 | `00000000-0000-0000-0000-000000000001` |
| 718 | 항목 승인 번호 | `item_number` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 최초 승인 시 부여. 초안은 NULL, 개정 간 같은 번호 유지 | `FRA-001` |
| 719 | 사용 상태 | `lifecycle_status` | `varchar(20)` | N | N | - | Y | `'ACTIVE'` | N | N | N | Y | ACTIVE / DISPOSED. 승인 상태와 별개 | `ACTIVE` |
| 720 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 승인 완료 시각 | `2026-09-01T00:00:00Z` |
| 721 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 폐기 사유 | - |
| 722 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 723 | 등록 출처 | `source_type` | `varchar(30)` | N | N | - | Y | `'MANUAL'` | N | N | N | Y | MANUAL / LIBRARY / SYSTEM_PACKAGE / AI_DRAFT | `MANUAL` |
| 724 | 원본 라이브러리 ID | `source_library_id` | `uuid` | N | Y | `library_item.library_id` | N | - | N | Y | N | Y | library_item.library_id 참조. 라이브러리 또는 시스템 패키지에서 등록하면 원본 라이브러리 항목을 저장한다 | `00000000-0000-0000-0000-000000000001` |
| 725 | 기타 출처 식별값 | `source_reference` | `varchar(200)` | N | N | - | N | - | N | N | N | Y | 시스템 패키지 또는 AI 초안의 식별값. 시스템 패키지는 시스템의 소분류 코드를 저장한다. 외부/다형 출처이므로 DB FK 아님 | `C7-2-1` |
| 726 | 적용 위험 판정 규칙 원문 | `rule_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | {version,input_ranges,formulas,thresholds,matrix,action_mapping}. SEV/OCC/DET 허용값, RP·RC 계산식, RPG·NT 판정표와 Action Plan 매핑 전체 | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_fra_item_1` | 업무 검증 | `workflow_instance_id` | APPROVED에는 item_number와 workflow_instance_id 필수. 같은 프로젝트 안의 서로 다른 논리키에 동일 승인 번호를 배정하지 않는다. |
| `uq_fra_item_2` | UNIQUE | `fra_item_key, revision_number` | UNIQUE (fra_item_key, revision_number) |
| `ck_fra_item_2_2` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `uq_fra_item_3` | UNIQUE | `fra_item_key, is_current_version` | UNIQUE (fra_item_key) WHERE is_current_version = TRUE |
| `ck_fra_item_4` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_fra_item_5` | CHECK | `lifecycle_status` | CHECK (lifecycle_status IN ('ACTIVE','DISPOSED')) |
| `ck_fra_item_disposal` | CHECK | `lifecycle_status, disposed_at, disposal_reason, disposal_workflow_id` | CHECK (lifecycle_status <> 'DISPOSED' OR (disposed_at IS NOT NULL AND disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL)) |
| `ck_fra_item_6` | CHECK | `source_type` | CHECK (source_type IN ('MANUAL','LIBRARY','SYSTEM_PACKAGE','AI_DRAFT')) |
| `rule_fra_item_6` | 업무 검증 | `source_type, source_library_id` | LIBRARY이면 source_library_id 필수 |
| `ck_fra_item_7` | CHECK | `severity` | CHECK (severity IS NULL OR severity BETWEEN 1 AND 5) |
| `ck_fra_item_7_2` | CHECK | `occurrence` | CHECK (occurrence IS NULL OR occurrence BETWEEN 1 AND 5) |
| `ck_fra_item_7_3` | CHECK | `detectability` | CHECK (detectability IS NULL OR detectability IN ('H','M','L')) |
| `rule_fra_item_8` | 업무 검증 | `requirement_id, risk_result_snapshot` | 승인 요청 전 requirement_id 필수이고 해당 개정이 같은 프로젝트의 유효 승인본인지 검증한다. APPROVED에는 workflow_instance_id와 risk_result_snapshot 필수. |
| `rule_fra_item_9` | 업무 검증 | - | sop_clause_id는 INTERNAL_SOP 유형의 조항이어야 한다. |
| `rule_fra_item_10` | 업무 검증 | `severity, occurrence, detectability` | 작성 중(DRAFT)에는 미입력(NULL)을 허용하고 상신(REVIEW) 시 severity·occurrence·detectability가 모두 입력되어 있어야 한다. 미입력 값이 있으면 RP·RC·RPG·NT·Action Plan을 계산하지 않고 미평가로 표시하며 상신을 거부한다. |
| `ck_fra_item_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

각 행은 특정 개정이다. 수정 전 승인행은 보존하고 새 PK를 발급하여 개정하며 논리키를 유지한다. is_current_version은 최신 개정 여부이고 최신 승인본 여부와 다르다. 참조 FK와 전자서명은 정확한 개정행 PK 및 version을 가리킨다.

라이브러리/시스템 패키지/AI에서 가져온 내용은 이 항목의 초안으로 복사하여 편집한다. 출처 변경이 승인된 업무 항목에 자동 반영되지 않는다.

위험 평가 계산 규칙: RP=SEV×OCC; RC는 RP<5→3, RP<10→2, 나머지→1. RPG는 RC1의 DET H/M/L→M/H/H, RC2→L/M/H, RC3→L/L/M. NT는 RP>24→Y, 그 외 N. Action Plan은 RPG L→No Action, M→SOP 수정/삭제, H→Test 수행.

초안 결과는 조회 계산하고 승인 당시 결과만 스냅샷으로 보존한다. 위험 점수와 자동 조치계획은 판정 규칙으로 산출하며 독립 입력값으로 저장하지 않는다. 시험은 실제 시험/FRA 연결 관계로 추적한다.

작성 시 rule_version의 실제 정의를 rule_snapshot에 복사하고 해당 정의로 결과를 계산한다. 승인 후 규칙·입력·결과를 변경하지 않으며 변경 시 새 항목 개정을 생성한다. 같은 버전 이름의 정의는 변경하지 않는다. FRA 문서 상신 시 근거 항목별 정의와 입력·risk_result_snapshot을 evaluation_definition_snapshot에 고정한다.

같은 fra_item_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 item_number는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

## IQ

<a id="table-iq_assessment"></a>
### 46. 설치 적격성 평가 (`iq_assessment`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트별 IQ 시험 묶음 및 문서 개정 정보. 프로토콜과 수행 결과의 승인 상태를 구분한다. |
| Primary Key | `iq_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 727 | IQ ID | `iq_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | IQ 평가 문서 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 728 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연관 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 729 | IQ 번호 | `iq_no` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | IQ 문서 번호. 같은 문서의 개정 행에서는 동일 번호를 유지한다. | `IQ-VP-SYS-010-20260529` |
| 730 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 설치 적격성 평가 문서 제목 | `Installation Qualification` |
| 731 | 문서 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | IQ 평가 문서 표시 버전. 평가 개정을 만들 때의 결과서(RECORD) 버전을 따르며 본문만 개정하면 바뀌지 않는다 (예: v1.0, v1.1) | `v1.0` |
| 732 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | - | N | N | N | Y | IQ 평가 문서 개정 순번 (예: 1, 2, 3...) | `1` |
| 733 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | IQ 평가 문서 신규 생성 및 개정 사유 | `최초 작성` |
| 734 | 현재 최신 버전 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 현재 활성화된 최신 IQ 평가 문서 버전 여부 (TRUE/FALSE) | `TRUE` |
| 735 | 프로토콜 상태 | `protocol_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | Y | N | Y | IQ 프로토콜 승인 요약. DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려). 구성에 속한 하위 상태를 업무 규칙의 집계 규칙으로 산출한 표시값이며 하위 행에 일괄 덮어쓰지 않음. 헤더는 결재 대상이 아니므로 CANCELLED를 두지 않는다. | `DRAFT` |
| 736 | 레코드 상태 | `record_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | Y | N | Y | IQ 수행 결과 승인 요약. DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려). 구성에 속한 하위 상태를 업무 규칙의 집계 규칙으로 산출한 표시값이며 하위 행에 일괄 덮어쓰지 않음. 헤더는 결재 대상이 아니므로 CANCELLED를 두지 않는다. | `DRAFT` |
| 737 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 738 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | IQ 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 739 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 740 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | IQ 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 741 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각. 구성(item_revision_refs)에 상신 이력이 있는 시험 개정이 있거나 상신된 문서·전자서명이 참조하는 평가 개정은 삭제할 수 없다(rule_iq_assessment_3) | `2026-09-01T00:00:00Z` |
| 742 | 평가 개정별 시험 구성 | `item_revision_refs` | `jsonb` | N | N | - | Y | `'[]'::jsonb` | N | N | N | Y | [{table_name:"iq_item",record_id,version,sort_order}] 배열. 이 평가 개정의 전체 시험 구성과 순서를 식별하며 이전 평가 개정의 변경 없는 시험 PK를 재사용할 수 있다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_iq_assessment_1` | UNIQUE | `project_id, iq_no, revision_number` | UNIQUE(project_id, iq_no, revision_number) |
| `rule_iq_assessment_1` | 업무 검증 | `project_id, iq_no, revision_number, is_current_version` | 문서별 is_current_version = TRUE 행은 최대 1개 |
| `rule_iq_assessment_2` | 업무 검증 | - | 문서 개정과 시험 항목의 개정은 구분한다. 문서 화면의 승인 요약은 하위 프로토콜·수행 결과에서 산출한다. |
| `uq_iq_assessment_current` | UNIQUE | `project_id, iq_no` | UNIQUE (project_id, iq_no) WHERE is_current_version=TRUE |
| `rule_iq_assessment_3` | 업무 검증 | `deleted_at` | 평가 개정의 구성(item_revision_refs)에 상신 이력이 있는 시험 개정이 있거나, 상신된 deliverable_revision의 source_refs 또는 전자서명이 이 평가 개정을 참조하면 deleted_at을 설정할 수 없다. |
| `ck_iq_assessment_protocol_status` | CHECK | `protocol_status` | CHECK (protocol_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED')) |
| `ck_iq_assessment_record_status` | CHECK | `record_status` | CHECK (record_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED')) |
| `ck_iq_assessment_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 목록, 프로토콜 승인, 결과 승인 및 문서 생성 정보를 관리한다. 문서 본문은 deliverable_document / deliverable_revision / deliverable_section에서 관리한다.

산출물 제목·본문·출력 형식만 변경할 때는 deliverable_revision만 새로 생성하고 평가 행과 시험 항목은 유지한다. 평가 범위·상위 업무 정보 또는 시험 구성이 변경되면 새 평가 개정 행을 만들고 item_revision_refs에 그 시점의 전체 구성을 고정한다. 변경 없는 시험 항목은 동일한 PK·버전을 다시 참조하며 복제하거나 상위 FK를 옮기지 않는다. 시험 프로토콜 내용이 바뀐 항목만 동일 item_key를 유지하는 새 개정행을 생성하여 새 구성에 포함한다.

구성의 대상은 iq_item의 실제 개정이며 같은 프로젝트·IQ 단계에 속해야 한다. 항목의 원본 상위 평가와 이 평가의 iq_no가 같아야 한다. 한 구성에 같은 item_key의 서로 다른 개정을 중복 포함하지 않고 record_id·sort_order도 중복을 금지한다. 구성은 정렬 순서를 포함한 전체 목록이며 특정 문서가 처음 상신될 때 잠근다. 상신된 문서 또는 과거 서명이 참조하는 평가 구성은 수정·삭제하지 않는다. 구성에 없는 행을 원본 상위 FK만으로 자동 포함하지 않는다. 프로토콜·결과 승인 요약은 해당 구성에 속한 항목과 수행에서 산출한다. 집계 대상은 구성(item_revision_refs)이 가리키는 시험 개정 중 그 item_key가 폐기되지 않은 것이다(같은 item_key의 개정 중 is_disposed=TRUE인 행이 있으면 폐기). protocol_status는 각 시험 개정의 protocol_status를, record_status는 각 시험 개정에서 최초 수행 행(record_revision=1)이 중단(ABORTED)되지 않은 마지막 attempt_no의 유효 결과(is_current_revision=TRUE) record_status를 사용하며 수행이 없으면 DRAFT로 본다. 하나라도 REJECTED이면 REJECTED를 표시하고, 그렇지 않으면 CANCELLED를 DRAFT로 간주하여 DRAFT < REVIEW < APPROVAL < APPROVED 중 가장 덜 진행된 상태를 표시한다. 집계 대상이 없으면 DRAFT이다.

[↑ 맨 위로](#top)

---

<a id="table-iq_item"></a>
### 47. IQ 상세 테스트 항목 (`iq_item`)

| 항목 | 정의 |
|---|---|
| 설명 | IQ 시험 항목의 프로토콜 개정, 내용, 허용 기준 및 등록 출처 관리 |
| Primary Key | `iq_item_id` |
| 주요 참조(FK) | `iq_id, created_by, updated_by, source_library_id, protocol_workflow_id, disposal_workflow_id, disposal_signature_id, disposed_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 743 | IQ 항목 ID | `iq_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | IQ 시험 항목의 특정 프로토콜 개정 행 PK. item_key는 개정 간 동일하게 유지한다. | `00000000-0000-0000-0000-000000000001` |
| 744 | IQ ID | `iq_id` | `uuid` | N | Y | `iq_assessment.iq_id` | Y | - | N | Y | N | Y | 이 논리 시험을 최초 등록한 상위 평가 개정. 후속 항목 개정에서도 동일한 원본 상위를 유지한다. 평가 개정별 실제 구성은 item_revision_refs에서 조회한다. | `00000000-0000-0000-0000-000000000001` |
| 745 | 시험 항목 논리 ID | `item_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 동일 시험 항목의 여러 개정을 묶는 식별자. 신규 항목에 한 번 발급하고 개정 시 유지. | `00000000-0000-0000-0000-000000000001` |
| 746 | 테스트 ID | `test_id` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | 등록 때 IQ-T-{순번} 형식(예: IQ-T-001)으로 발급하는 화면 시험 표시 ID. 동일 항목의 개정에서 같은 값을 유지하며, 다른 item_key 간 프로젝트 내 중복 금지. | `IQ-T-001` |
| 747 | 테스트 케이스 | `test_case` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 화면의 테스트 항목 제목. 별도 분류값이 아님. | `하드웨어 설치` |
| 748 | 테스트 내용 | `test_description` | `text` | N | N | - | Y | - | N | N | N | Y | 테스트 검증 수행 상세 절차 | `설치될 서버의 하드웨어 사양이 URS를 충족하는지 확인` |
| 749 | 기대 결과 | `expected_result` | `text` | N | N | - | N | - | N | N | N | Y | 이전 기록 보존용. 기대 결과는 더 입력받지 않으며 새 시험은 NULL | `하드웨어 사양이 URS에 명시된 요구사항과 일치해야 함` |
| 750 | 프로토콜 상태 | `protocol_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 이 시험 개정의 독립적인 승인 상태이며 상위 문서 상태로 덮어쓰지 않음. | `DRAFT` |
| 751 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 752 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 753 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 754 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 755 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 미승인 초안 삭제 시각. 상신 이력이 없는 DRAFT 개정만 삭제할 수 있으며, 승인 이력이 있는 항목(같은 item_key에 APPROVED 개정 존재)은 삭제 대신 폐기(is_disposed, rule_iq_item_7)로 처리한다 | `2026-09-01T00:00:00Z` |
| 756 | 프로토콜 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 화면에 표시하는 프로토콜 개정 버전. | `ver1` |
| 757 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | item_key 내 개정 순번. 1 이상. | `1` |
| 758 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 승인된 프로토콜을 개정할 때 입력하는 변경 사유. 앞 단계 개정으로 시험 계획이 자동 개정되면 서버가 시스템 문구로 기록한다. | - |
| 759 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 동일 item_key의 최신 작업 개정 여부. 승인본 여부와 별개. | `TRUE` |
| 760 | 허용 기준 | `acceptance_criteria` | `text` | N | N | - | Y | - | N | N | N | Y | 화면의 허용 기준. expected_result(기대 결과)와 구분. | `승인된 사양과 일치` |
| 761 | 등록 출처 | `source_type` | `varchar(30)` | N | N | - | Y | `'MANUAL'` | N | N | N | Y | MANUAL(직접 등록), LIBRARY(라이브러리), SYSTEM_PACKAGE(시스템 패키지), AI_DRAFT(AI 초안). requirement·fra_item.source_type과 같은 코드 | `MANUAL` |
| 762 | 원본 라이브러리 ID | `source_library_id` | `uuid` | N | Y | `library_item.library_id` | N | - | N | Y | N | Y | 라이브러리 또는 시스템 패키지에서 등록한 경우의 원본 라이브러리 항목. 시험 내용은 등록 시 복사되어 이후 독립적으로 관리. | `00000000-0000-0000-0000-000000000001` |
| 763 | 원본 패키지 코드 | `source_package_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 시스템 패키지에서 등록한 경우의 패키지 코드. 시스템의 소분류 코드를 저장한다. | `C7-2-1` |
| 764 | 원본 패키지 버전 | `source_package_version` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 등록 시 선택한 패키지 버전. 시스템 패키지에 버전이 없어 현재는 비워 둔다. | - |
| 765 | 원본 템플릿 코드 | `source_template_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 패키지 내부에서 선택한 시험 템플릿 코드. | `IQ-PKG-001` |
| 766 | 항목 승인번호 | `approval_number` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 시험의 최종 결과 승인 때 발급해 화면 항목 번호로 표시. 개정 시 같은 논리 항목 번호를 유지. | `IQ-001` |
| 767 | 프로토콜 승인 워크플로우 | `protocol_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 해당 프로토콜 개정에 대한 작성·검토·승인 경로 및 이력. | `00000000-0000-0000-0000-000000000001` |
| 768 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 화면 폐기 승인에서 입력하는 사유. 폐기 완료 시 필수. | - |
| 769 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 폐기 결재(approval_scope=DISPOSAL). 폐기는 이 결재의 최종 승인으로 완료한다 | `00000000-0000-0000-0000-000000000001` |
| 770 | 폐기 승인 서명 | `disposal_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 폐기 결재(disposal_workflow_id)의 최종 승인 전자서명. | `00000000-0000-0000-0000-000000000001` |
| 771 | 폐기 여부 | `is_disposed` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면의 폐기 상태. 폐기 항목은 신규 수행·집계 대상에서 제외하며 기존 기록은 보존. | `FALSE` |
| 772 | 폐기 처리자 | `disposed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | 폐기 결재의 최종 승인자 | `00000000-0000-0000-0000-000000000001` |
| 773 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 결재의 최종 승인 시각. | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_iq_item_1` | UNIQUE | `item_key, revision_number` | UNIQUE(item_key, revision_number) |
| `ck_iq_item_revision_number` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `rule_iq_item_1` | 업무 검증 | `item_key, revision_number, is_current_version` | 같은 item_key는 동일 프로젝트와 IQ 단계에 속한다. is_current_version = TRUE 행은 item_key별 최대 1개 |
| `rule_iq_item_2` | 업무 검증 | - | protocol_status는 DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 상신(REVIEW) 이후의 프로토콜과 절차는 직접 수정하지 않으며, 반려·취소 후 수정과 승인 후 변경은 새 개정 행으로 처리한다. |
| `rule_iq_item_3` | 업무 검증 | - | approval_number는 논리 항목의 최종 결과 승인 때 발급하는 번호이며, 개정이 바뀌어도 유지한다. 승인·폐기 서명은 해당 항목 개정을 대상으로 한 workflow_instance / approval_action / electronic_signature에서 보존한다. 같은 프로젝트 안의 서로 다른 논리 항목에 동일 승인 번호를 배정하지 않는다. |
| `rule_iq_item_4` | 업무 검증 | `source_library_id, source_package_code, source_template_code` | LIBRARY 등록이면 source_library_id 필수. SYSTEM_PACKAGE 등록이면 source_package_code / source_template_code 필수. |
| `rule_iq_item_5` | 업무 검증 | - | 복수 URS 연결은 traceability_link의 REQUIREMENT → IQ_ITEM / VERIFIED_BY로 관리한다. |
| `rule_iq_item_6` | 업무 검증 | - | 등록 출처가 LIBRARY·SYSTEM_PACKAGE인 시험은 연결된 URS 개정이 최소 1개 필요하고, 직접 등록(MANUAL)·AI 초안(AI_DRAFT) 시험은 URS 없이 등록·승인할 수 있다. URS 연결(필요한 경우)과 내용이 비어 있지 않은 세부 절차 최소 1개는 등록 때가 아니라 프로토콜(PROTOCOL) 상신 때 검사한다. |
| `rule_iq_item_7` | 업무 검증 | `disposal_reason, disposal_workflow_id, disposal_signature_id, is_disposed, disposed_by, disposed_at` | 폐기는 폐기 권한자가 사유를 입력해 폐기 결재(approval_scope=DISPOSAL)를 상신하고 최종 승인으로 완료한다. is_disposed = TRUE이면 disposal_reason, disposal_workflow_id, disposal_signature_id, disposed_by, disposed_at 필수이며 disposal_signature_id·disposed_by·disposed_at은 그 결재의 최종 승인 서명·승인자·시각과 일치해야 한다. |
| `ck_iq_item_disposal` | CHECK | `is_disposed, disposal_reason, disposal_workflow_id, disposal_signature_id, disposed_by, disposed_at` | CHECK (is_disposed = FALSE OR (disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL AND disposal_signature_id IS NOT NULL AND disposed_by IS NOT NULL AND disposed_at IS NOT NULL)) |
| `rule_iq_item_8` | 업무 검증 | - | 폐기는 폐기 결재 대상 개정에 is_disposed=TRUE로 기록하고 동일 item_key 전체의 활성 여부에 적용하며, 과거 승인 기록은 보존한다. 폐기 상태·사유·서명 메타데이터의 추가는 승인된 시험 본문·절차를 수정하는 개정과 구분하며, 원래 승인 내용은 변경하지 않는다. |
| `uq_iq_item_current` | UNIQUE | `item_key` | UNIQUE (item_key) WHERE is_current_version=TRUE |
| `rule_iq_item_9` | 업무 검증 | `deleted_at` | deleted_at은 상신 이력이 없는 DRAFT 개정에만 설정할 수 있다. 같은 item_key에 APPROVED 개정이 있으면 삭제할 수 없으며 사용 중지는 폐기(is_disposed, rule_iq_item_7)로 처리한다. |
| `ck_iq_item_source` | CHECK | `source_type` | CHECK (source_type IN ('MANUAL','LIBRARY','SYSTEM_PACKAGE','AI_DRAFT')) |
| `ck_iq_item_protocol_status` | CHECK | `protocol_status` | CHECK (protocol_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_iq_item_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 내용은 test_description, 허용 기준은 acceptance_criteria에 저장한다. expected_result는 이전 기록 보존용이다. 반복 절차는 iq_step, 실제 결과·서명·재수행 이력은 iq_execution에서 관리한다.

같은 item_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 approval_number·test_id는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

<a id="table-iq_step"></a>
### 48. IQ 시험 절차 (`iq_step`)

| 항목 | 정의 |
|---|---|
| 설명 | IQ 프로토콜 개정에 포함된 순서 있는 세부 절차 |
| Primary Key | `step_id` |
| 주요 참조(FK) | `iq_item_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 774 | 절차 ID | `step_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 775 | 시험 개정 ID | `iq_item_id` | `uuid` | N | Y | `iq_item.iq_item_id` | Y | - | N | Y | N | Y | iq_item.iq_item_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 776 | 절차 순서 | `step_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 화면의 세부 절차 표시 순서. 1 이상. | `1` |
| 777 | 절차 내용 | `instruction` | `text` | N | N | - | Y | - | N | N | N | Y | 화면에서 추가·수정·삭제하는 절차 본문. | - |
| 778 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 779 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 780 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 781 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_iq_step_1` | UNIQUE | `iq_item_id, step_order` | UNIQUE(iq_item_id, step_order) |
| `rule_iq_step_1` | 업무 검증 | `iq_item_id, step_order` | step_order >= 1 |
| `rule_iq_step_2` | 업무 검증 | - | 상위 프로토콜이 상신(REVIEW)된 이후에는 절차 구조·본문을 변경하지 않는다. 반려·취소 후 수정과 승인 후 변경은 새로운 시험 개정과 그 하위 절차로 기록한다. |

#### 업무 규칙

절차 완료 여부와 첨부 증적은 이 표의 설계값이 아니라 iq_step_execution의 수행 회차별 기록이다.

[↑ 맨 위로](#top)

---

<a id="table-iq_execution"></a>
### 49. IQ 시험 수행 (`iq_execution`)

| 항목 | 정의 |
|---|---|
| 설명 | IQ 시험 개정의 수행 회차별 실제 결과·판정·수행 서명·결과 승인 관리 |
| Primary Key | `execution_id` |
| 주요 참조(FK) | `iq_item_id, executed_by, execution_signature_id, abort_signature_id, result_workflow_id, created_by, updated_by, system_baseline_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 782 | 수행 ID | `execution_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 783 | 수행 프로토콜 개정 ID | `iq_item_id` | `uuid` | N | Y | `iq_item.iq_item_id` | Y | - | N | Y | N | Y | iq_item.iq_item_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 784 | 수행 회차 | `attempt_no` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 최초 수행 1, 재수행 2 이상. 화면 재수행 횟수는 attempt_no - 1. | `1` |
| 785 | 결과 정정 순번 | `record_revision` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 같은 회차 결과를 정정한 이력의 순번. 재수행과 구분. | `1` |
| 786 | 최신 결과 정정 여부 | `is_current_revision` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 같은 시험 개정·회차에서 현재 유효한 결과 기록 여부. 작성 중이거나 취소된 결과 정정 행은 FALSE이며 정정을 RECORDED로 확정할 때 전환한다. | `TRUE` |
| 787 | 실제 결과 | `actual_result` | `text` | N | N | - | N | - | N | N | N | Y | 화면 실제 결과 입력. 판정 결과 등록 시 필수. | - |
| 788 | 수행 판정 | `qualification_result` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | PASS, FAIL, NA(해당 없음). 미실행은 NULL로 표시하며 승인 상태와 구분. | `PASS` |
| 789 | 수행일 | `performed_on` | `date` | N | N | - | N | - | N | N | N | Y | 결과에 전자서명한 날짜(한국 날짜). 서버가 executed_at으로 정하며 사용자가 입력하지 않는다. 절차별 완료 시각은 iq_step_execution.confirmed_at에 남는다. | `2026-09-16` |
| 790 | 수행자 | `executed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 791 | 결과 등록 시각 | `executed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 전자서명을 통해 판정 결과를 등록한 시각. | `2026-09-01T00:00:00Z` |
| 792 | 수행 서명 ID | `execution_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 수행 결과 등록 시 입력한 전자서명. 비밀번호는 저장하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 793 | 수행 진행 상태 | `execution_status` | `varchar(20)` | N | N | - | Y | `'IN_PROGRESS'` | N | N | N | Y | IN_PROGRESS(절차 수행·결과 입력 중), RECORDED(판정 결과 등록), ABORTED(결과 미등록 중단. 결과 정정 행에서는 작성 중 정정 취소). 일탈과 최종 승인은 별도 관리. | `IN_PROGRESS` |
| 794 | 결과 승인 상태 | `record_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 프로토콜 승인 상태와 독립적으로 관리. 반려·취소 후 정정은 같은 attempt_no의 새 record_revision으로 처리. | `DRAFT` |
| 795 | 결과 승인 워크플로우 | `result_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 해당 회차·결과 정정의 최종 결과 검토·승인 경로. | `00000000-0000-0000-0000-000000000001` |
| 796 | 결과 승인 버전 | `approval_version` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 최종 승인한 시험 결과의 표시 버전. 최종 승인될 때마다 ver1, ver2 순으로 올린다. 프로토콜 version과 구분. | `ver1` |
| 797 | 일탈 사유 | `deviation_reason` | `text` | N | N | - | N | - | N | N | N | Y | FAIL 결과를 등록할 때 입력한 일탈 사유의 당시 값. | - |
| 798 | 즉시 조치 | `immediate_action` | `text` | N | N | - | N | - | N | N | N | Y | FAIL 결과를 등록할 때 입력한 즉시 조치의 당시 값. | - |
| 799 | 결과 정정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | record_revision이 증가할 때 결과를 정정한 이유. | - |
| 800 | 중단 사유 | `abort_reason` | `text` | N | N | - | N | - | N | N | N | Y | 결과를 등록하지 않고 수행을 중단하거나 작성 중인 결과 정정을 취소(ABORTED)한 사유. ABORTED에서 필수 | - |
| 801 | 중단 서명 ID | `abort_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 수행 중단 또는 결과 정정 취소 시 담당자가 중단 사유를 확인하고 입력한 전자서명(signature_action=ABORT, 서명 대상은 이 execution_id). 결과 등록 서명(execution_signature_id)과 구분하며 ABORTED에서 필수 | `00000000-0000-0000-0000-000000000001` |
| 802 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 803 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 804 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 805 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 806 | 수행 당시 검증 대상 기준 | `system_baseline_id` | `uuid` | N | Y | `project_system_baseline.baseline_id` | N | - | N | Y | N | Y | 수행 시작 시 프로젝트의 현재 기준을 고정한다. 결과 등록·서명 전 필수이며 이후 프로젝트 기준 변경으로 덮어쓰지 않는다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_iq_execution_1` | UNIQUE | `iq_item_id, attempt_no, record_revision` | UNIQUE(iq_item_id, attempt_no, record_revision) |
| `rule_iq_execution_1` | 업무 검증 | `iq_item_id, attempt_no, record_revision, is_current_revision` | attempt_no / record_revision >= 1. 같은 시험 개정·회차의 is_current_revision = TRUE 행은 최대 1개(uq_iq_execution_current로 강제) |
| `rule_iq_execution_2` | 업무 검증 | `actual_result, qualification_result, performed_on, executed_by, executed_at, execution_signature_id` | 승인된 프로토콜에서만 수행 가능. RECORDED 전환 시 모든 절차 완료, actual_result / qualification_result / performed_on / executed_by / executed_at / execution_signature_id 필수. |
| `rule_iq_execution_3` | 업무 검증 | `qualification_result, deviation_reason, immediate_action` | qualification_result = FAIL이면 deviation_reason, immediate_action 필수. 같은 논리 시험(item_key)에 종료되지 않은 deviation(deviation_status<>'CLOSED')이 없으면 새 deviation을 만들고 source_entity_id = 이 execution_id로 한다. 진행 중인 deviation이 있으면(승인된 조치에 따른 재수행의 FAIL) 새 deviation을 만들지 않고 그 일탈에 다음 round_number의 deviation_action_round를 만들며 failed_execution_id = 이 execution_id로 한다. 일탈 상태 전환은 rule_deviation_9를 따른다. |
| `rule_iq_execution_4` | 업무 검증 | - | 재수행은 기존 결과·절차 완료·증적을 보존하고 새 attempt_no로 시작한다. 같은 논리 시험에 종료되지 않은 deviation이 있으면 새 attempt_no는 그 일탈의 재수행으로만 시작할 수 있으며, deviation_status=RERUN_ALLOWED이고 현재 조치 회차(current_action_round_id)의 rerun_execution_id가 비어 있어야 한다. 미수행 종료(closure_kind=CLOSE) 개정이 상신(REVIEW·APPROVAL)된 동안에는 재수행을 시작하지 않으며, 재수행을 시작하면 상신 전(DRAFT) 미수행 종료 개정은 CANCELLED로 종결한다. 동일 회차 결과 정정은 record_revision을 증가시키며 이전 승인 기록을 덮어쓰지 않는다. |
| `rule_iq_execution_5` | 업무 검증 | - | 결과 결재는 프로토콜 승인과 수행 결과 등록(RECORDED) 후에 상신하며, 그 시험에 종료되지 않은 일탈이 있으면 상신할 수 없다. 일탈이 모두 종료된 뒤 그 시험의 마지막 유효 결과 하나만 결재·승인하고, 이전 회차의 FAIL 결과는 따로 승인하지 않는다. 결과 결재가 진행 중(REVIEW·APPROVAL)인 동안에는 그 시험의 결과 정정과 새 수행을 시작하지 않는다. 일탈 쪽의 선행 조건은 rule_deviation_4를 따른다. |
| `ck_iq_execution_baseline` | CHECK | `execution_status, system_baseline_id` | CHECK (execution_status <> 'RECORDED' OR system_baseline_id IS NOT NULL) |
| `rule_iq_execution_6` | 업무 검증 | `qualification_result, record_revision` | 같은 attempt_no의 결과 정정(record_revision 증가): 정정 전 결과가 이미 일탈 또는 조치 회차에 연결된 FAIL이면 정정 결과가 FAIL이어도 새 일탈·새 회차를 만들지 않고 기존 연결을 유지하며 판정은 최신 유효 정정본으로 조회한다. 정정 전 PASS·NA였던 결과가 정정으로 FAIL이 되면 rule_iq_execution_3에 따라 처리한다. FAIL을 PASS로 정정해도 연결된 일탈과 이미 생성된 조치 회차는 그대로 두고, 그 회차 승인 후 재수행 없이 종료(rule_deviation_5)하는 등 일탈 절차로 종결한다. 완료보고 결재가 진행 중이면 재수행 결과를 정정하지 않는다. |
| `ck_iq_execution_result` | CHECK | `qualification_result` | CHECK (qualification_result IS NULL OR qualification_result IN ('PASS','FAIL','NA')) |
| `ck_iq_execution_record_status` | CHECK | `record_status` | CHECK (record_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `rule_iq_execution_7` | 업무 검증 | `qualification_result` | 종료되지 않은 일탈의 재수행 결과는 PASS 또는 FAIL만 등록한다(NA 불가). 재수행 중 시험이 해당 없다고 판단되면 재수행을 중단(rule_iq_execution_8)한 뒤 재수행 없이 종료(rule_deviation_5)하고 종료 사유에 근거를 기록한다. |
| `rule_iq_execution_8` | 업무 검증 | `execution_status, abort_reason` | 최초 수행 행(record_revision=1)이 IN_PROGRESS이면 결과를 등록하지 않고 중단(ABORTED)할 수 있다. 결과 정정 행(record_revision≥2)의 취소는 rule_iq_execution_9를 따른다. abort_reason과 중단 전자서명(abort_signature_id, signature_action=ABORT)이 필수이며 중단 처리자·시각은 그 서명의 signer_id·signed_at이다. 중단 후 이 행과 절차 수행·증적은 수정하지 않는다. ABORTED 수행은 결과 승인 대상이 아니며 다음 수행은 새 attempt_no로 시작한다. 중단한 수행이 일탈의 재수행이면 현재 조치 회차와 deviation의 rerun_execution_id 연결을 같은 트랜잭션에서 해제하고 deviation_status는 RERUN_ALLOWED를 유지한다. |
| `rule_iq_execution_9` | 업무 검증 | `record_revision, is_current_revision, execution_status` | 결과 정정 행(record_revision≥2)은 같은 attempt_no의 현재 유효 결과가 RECORDED일 때만 만들 수 있고, 같은 attempt_no에 작성 중인 정정 행은 최대 1개다. 같은 논리 시험에 종료되지 않은 일탈이 있으면 그 일탈의 최초 실패 회차와 재수행 회차의 결과만 정정할 수 있다. 정정 행은 IN_PROGRESS·is_current_revision=FALSE로 생성하며 그동안 이전 행이 현재 유효 결과로 남는다. 정정 행을 RECORDED로 확정(정정 서명)하는 트랜잭션에서 정정 행을 TRUE, 이전 행을 FALSE로 바꾸고 rule_iq_execution_6의 일탈 처리를 함께 수행하고, 정정한 결과가 종료되지 않은 일탈의 최근 재수행(같은 attempt_no)이면 deviation.rerun_execution_id도 정정 행으로 갱신한다. 연결된 일탈이 이미 종료(CLOSED)되었으면 rerun_execution_id를 바꾸지 않고 종료 당시 결과 참조를 보존하며, 정정 전 PASS·NA였던 결과가 정정으로 FAIL이 되면 rule_iq_execution_3에 따라 새 일탈로 처리한다. 작성 중인 정정을 취소하면 정정 행을 ABORTED(abort_reason과 중단 전자서명 abort_signature_id 필수)로 종결하고 is_current_revision=FALSE를 유지하며, 이전 행·재수행 연결·deviation 상태는 바꾸지 않는다. 다시 정정하려면 다음 record_revision으로 만든다. |
| `ck_iq_execution_status` | CHECK | `execution_status` | CHECK (execution_status IN ('IN_PROGRESS','RECORDED','ABORTED')) |
| `ck_iq_execution_abort` | CHECK | `execution_status, abort_reason, abort_signature_id, execution_signature_id` | CHECK (execution_status <> 'ABORTED' OR (abort_reason IS NOT NULL AND abort_signature_id IS NOT NULL AND execution_signature_id IS NULL)) |
| `uq_iq_execution_current` | UNIQUE | `iq_item_id, attempt_no, is_current_revision` | UNIQUE (iq_item_id, attempt_no) WHERE is_current_revision=TRUE |
| `ck_iq_execution_revision_reason` | CHECK | `record_revision, revision_reason` | CHECK (record_revision = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 전체 증적은 evidence_link의 IQ_EXECUTION 대상으로 연결한다. 전자서명은 이 execution_id를 대상으로 하며 결과 정정 후 새 서명을 받는다. 결과 등록·정정 확정 서명은 execution_signature_id(EXECUTE), 수행 중단·정정 취소 서명은 abort_signature_id(ABORT)에 연결한다.

system_baseline_id는 해당 시험과 같은 프로젝트에 속해야 한다. 수행 시작 시 채택한 기준으로 프로토콜 승인과 선행 조건이 유효한지 검증한다. 재수행은 새 수행 기록에 당시 기준을 연결하며 과거 수행 기준은 유지한다. 결과 정정은 같은 논리 시험·attempt_no의 새 record_revision으로 기록하고 최초 수행의 기준을 유지한다.

[↑ 맨 위로](#top)

---

<a id="table-iq_step_execution"></a>
### 50. IQ 절차 수행 (`iq_step_execution`)

| 항목 | 정의 |
|---|---|
| 설명 | IQ 수행 회차의 절차 완료 여부 및 절차 증적 연결 단위 |
| Primary Key | `step_execution_id` |
| 주요 참조(FK) | `execution_id, step_id, confirmed_by, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 807 | 절차 수행 ID | `step_execution_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 808 | 수행 ID | `execution_id` | `uuid` | N | Y | `iq_execution.execution_id` | Y | - | N | Y | N | Y | iq_execution.execution_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 809 | 절차 ID | `step_id` | `uuid` | N | Y | `iq_step.step_id` | Y | - | N | Y | N | Y | iq_step.step_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 810 | 절차 완료 여부 | `is_confirmed` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면 세부 절차의 완료/취소 값. | `FALSE` |
| 811 | 완료 처리자 | `confirmed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 812 | 완료 처리 시각 | `confirmed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 절차를 완료 처리한 시각. | `2026-09-01T00:00:00Z` |
| 813 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 814 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 815 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 816 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_iq_step_execution_1` | UNIQUE | `execution_id, step_id` | UNIQUE(execution_id, step_id) |
| `rule_iq_step_execution_1` | 업무 검증 | `execution_id, step_id` | 절차와 수행은 반드시 같은 프로토콜 개정에 속해야 한다 |
| `rule_iq_step_execution_2` | 업무 검증 | `is_confirmed, confirmed_by, confirmed_at` | is_confirmed = TRUE이면 confirmed_by, confirmed_at 필수. 결과 등록 후 완료/취소와 증적 변경을 잠그고 과거 기록을 보존한다. |

#### 업무 규칙

절차 첨부 파일은 evidence_link의 IQ_STEP_EXECUTION / step_execution_id로 연결한다. 재수행 시 새 절차 수행 행을 생성한다. 결과 정정 행을 만들 때는 이전 유효 결과의 절차 완료 값을 정정 행의 새 절차 수행 행으로 복사하고 증적은 기존 file_id로 다시 연결하며, 원래 행의 절차 기록은 바꾸지 않는다.

[↑ 맨 위로](#top)

---

## OQ

<a id="table-oq_assessment"></a>
### 51. 운전 적격성 평가 (`oq_assessment`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트별 OQ 시험 묶음 및 문서 개정 정보. 프로토콜과 수행 결과의 승인 상태를 구분한다. |
| Primary Key | `oq_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 817 | OQ ID | `oq_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | OQ 평가 문서 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 818 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연관 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 819 | OQ 번호 | `oq_no` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | OQ 문서 번호. 같은 문서의 개정 행에서는 동일 번호를 유지한다. | `OQ-VP-SYS-010-20260529` |
| 820 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 운전 적격성 평가 문서 제목 | `Operational Qualification` |
| 821 | 문서 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | OQ 평가 문서 표시 버전. 평가 개정을 만들 때의 결과서(RECORD) 버전을 따르며 본문만 개정하면 바뀌지 않는다 (예: v1.0, v1.1) | `v1.0` |
| 822 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | - | N | N | N | Y | OQ 평가 문서 개정 순번 (예: 1, 2, 3...) | `1` |
| 823 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | OQ 평가 문서 신규 생성 및 개정 사유 | `최초 작성` |
| 824 | 현재 최신 버전 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 현재 활성화된 최신 OQ 평가 문서 버전 여부 (TRUE/FALSE) | `TRUE` |
| 825 | 프로토콜 상태 | `protocol_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | Y | N | Y | OQ 프로토콜 승인 요약. DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려). 구성에 속한 하위 상태를 업무 규칙의 집계 규칙으로 산출한 표시값이며 하위 행에 일괄 덮어쓰지 않음. 헤더는 결재 대상이 아니므로 CANCELLED를 두지 않는다. | `DRAFT` |
| 826 | 레코드 상태 | `record_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | Y | N | Y | OQ 수행 결과 승인 요약. DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려). 구성에 속한 하위 상태를 업무 규칙의 집계 규칙으로 산출한 표시값이며 하위 행에 일괄 덮어쓰지 않음. 헤더는 결재 대상이 아니므로 CANCELLED를 두지 않는다. | `DRAFT` |
| 827 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 828 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | OQ 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 829 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 830 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | OQ 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 831 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각. 구성(item_revision_refs)에 상신 이력이 있는 시험 개정이 있거나 상신된 문서·전자서명이 참조하는 평가 개정은 삭제할 수 없다(rule_oq_assessment_3) | `2026-09-01T00:00:00Z` |
| 832 | 평가 개정별 시험 구성 | `item_revision_refs` | `jsonb` | N | N | - | Y | `'[]'::jsonb` | N | N | N | Y | [{table_name:"oq_item",record_id,version,sort_order}] 배열. 이 평가 개정의 전체 시험 구성과 순서를 식별하며 이전 평가 개정의 변경 없는 시험 PK를 재사용할 수 있다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_oq_assessment_1` | UNIQUE | `project_id, oq_no, revision_number` | UNIQUE(project_id, oq_no, revision_number) |
| `rule_oq_assessment_1` | 업무 검증 | `project_id, oq_no, revision_number, is_current_version` | 문서별 is_current_version = TRUE 행은 최대 1개 |
| `rule_oq_assessment_2` | 업무 검증 | - | 문서 개정과 시험 항목의 개정은 구분한다. 문서 화면의 승인 요약은 하위 프로토콜·수행 결과에서 산출한다. |
| `uq_oq_assessment_current` | UNIQUE | `project_id, oq_no` | UNIQUE (project_id, oq_no) WHERE is_current_version=TRUE |
| `rule_oq_assessment_3` | 업무 검증 | `deleted_at` | 평가 개정의 구성(item_revision_refs)에 상신 이력이 있는 시험 개정이 있거나, 상신된 deliverable_revision의 source_refs 또는 전자서명이 이 평가 개정을 참조하면 deleted_at을 설정할 수 없다. |
| `ck_oq_assessment_protocol_status` | CHECK | `protocol_status` | CHECK (protocol_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED')) |
| `ck_oq_assessment_record_status` | CHECK | `record_status` | CHECK (record_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED')) |
| `ck_oq_assessment_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 목록, 프로토콜 승인, 결과 승인 및 문서 생성 정보를 관리한다. 문서 본문은 deliverable_document / deliverable_revision / deliverable_section에서 관리한다.

산출물 제목·본문·출력 형식만 변경할 때는 deliverable_revision만 새로 생성하고 평가 행과 시험 항목은 유지한다. 평가 범위·상위 업무 정보 또는 시험 구성이 변경되면 새 평가 개정 행을 만들고 item_revision_refs에 그 시점의 전체 구성을 고정한다. 변경 없는 시험 항목은 동일한 PK·버전을 다시 참조하며 복제하거나 상위 FK를 옮기지 않는다. 시험 프로토콜 내용이 바뀐 항목만 동일 item_key를 유지하는 새 개정행을 생성하여 새 구성에 포함한다.

구성의 대상은 oq_item의 실제 개정이며 같은 프로젝트·OQ 단계에 속해야 한다. 항목의 원본 상위 평가와 이 평가의 oq_no가 같아야 한다. 한 구성에 같은 item_key의 서로 다른 개정을 중복 포함하지 않고 record_id·sort_order도 중복을 금지한다. 구성은 정렬 순서를 포함한 전체 목록이며 특정 문서가 처음 상신될 때 잠근다. 상신된 문서 또는 과거 서명이 참조하는 평가 구성은 수정·삭제하지 않는다. 구성에 없는 행을 원본 상위 FK만으로 자동 포함하지 않는다. 프로토콜·결과 승인 요약은 해당 구성에 속한 항목과 수행에서 산출한다. 집계 대상은 구성(item_revision_refs)이 가리키는 시험 개정 중 그 item_key가 폐기되지 않은 것이다(같은 item_key의 개정 중 is_disposed=TRUE인 행이 있으면 폐기). protocol_status는 각 시험 개정의 protocol_status를, record_status는 각 시험 개정에서 최초 수행 행(record_revision=1)이 중단(ABORTED)되지 않은 마지막 attempt_no의 유효 결과(is_current_revision=TRUE) record_status를 사용하며 수행이 없으면 DRAFT로 본다. 하나라도 REJECTED이면 REJECTED를 표시하고, 그렇지 않으면 CANCELLED를 DRAFT로 간주하여 DRAFT < REVIEW < APPROVAL < APPROVED 중 가장 덜 진행된 상태를 표시한다. 집계 대상이 없으면 DRAFT이다.

[↑ 맨 위로](#top)

---

<a id="table-oq_item"></a>
### 52. OQ 상세 테스트 항목 (`oq_item`)

| 항목 | 정의 |
|---|---|
| 설명 | OQ 시험 항목의 프로토콜 개정, 내용, 허용 기준 및 등록 출처 관리 |
| Primary Key | `oq_item_id` |
| 주요 참조(FK) | `oq_id, created_by, updated_by, source_library_id, protocol_workflow_id, disposal_workflow_id, disposal_signature_id, disposed_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 833 | OQ 항목 ID | `oq_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | OQ 시험 항목의 특정 프로토콜 개정 행 PK. item_key는 개정 간 동일하게 유지한다. | `00000000-0000-0000-0000-000000000001` |
| 834 | OQ ID | `oq_id` | `uuid` | N | Y | `oq_assessment.oq_id` | Y | - | N | Y | N | Y | 이 논리 시험을 최초 등록한 상위 평가 개정. 후속 항목 개정에서도 동일한 원본 상위를 유지한다. 평가 개정별 실제 구성은 item_revision_refs에서 조회한다. | `00000000-0000-0000-0000-000000000001` |
| 835 | 시험 항목 논리 ID | `item_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 동일 시험 항목의 여러 개정을 묶는 식별자. 신규 항목에 한 번 발급하고 개정 시 유지. | `00000000-0000-0000-0000-000000000001` |
| 836 | 테스트 ID | `test_id` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | 등록 때 OQ-T-{순번} 형식(예: OQ-T-001)으로 발급하는 화면 시험 표시 ID. 동일 항목의 개정에서 같은 값을 유지하며, 다른 item_key 간 프로젝트 내 중복 금지. | `OQ-T-001` |
| 837 | 테스트 케이스 | `test_case` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 화면의 테스트 항목 제목. 별도 분류값이 아님. | `Audit Trail` |
| 838 | 테스트 내용 | `test_description` | `text` | N | N | - | Y | - | N | N | N | Y | 테스트 검증 수행 상세 절차 | `사용자 데이터 변경 시 감사추적 자동 생성` |
| 839 | 기대 결과 | `expected_result` | `text` | N | N | - | N | - | N | N | N | Y | 이전 기록 보존용. 기대 결과는 더 입력받지 않으며 새 시험은 NULL | `변경 전/후 값, 사용자, 날짜/시간, IP 기록` |
| 840 | 프로토콜 상태 | `protocol_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 이 시험 개정의 독립적인 승인 상태이며 상위 문서 상태로 덮어쓰지 않음. | `DRAFT` |
| 841 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 842 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 843 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 844 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 845 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 미승인 초안 삭제 시각. 상신 이력이 없는 DRAFT 개정만 삭제할 수 있으며, 승인 이력이 있는 항목(같은 item_key에 APPROVED 개정 존재)은 삭제 대신 폐기(is_disposed, rule_oq_item_7)로 처리한다 | `2026-09-01T00:00:00Z` |
| 846 | 프로토콜 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 화면에 표시하는 프로토콜 개정 버전. | `ver1` |
| 847 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | item_key 내 개정 순번. 1 이상. | `1` |
| 848 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 승인된 프로토콜을 개정할 때 입력하는 변경 사유. 앞 단계 개정으로 시험 계획이 자동 개정되면 서버가 시스템 문구로 기록한다. | - |
| 849 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 동일 item_key의 최신 작업 개정 여부. 승인본 여부와 별개. | `TRUE` |
| 850 | 허용 기준 | `acceptance_criteria` | `text` | N | N | - | Y | - | N | N | N | Y | 화면의 허용 기준. expected_result(기대 결과)와 구분. | `승인된 사양과 일치` |
| 851 | 등록 출처 | `source_type` | `varchar(30)` | N | N | - | Y | `'MANUAL'` | N | N | N | Y | MANUAL(직접 등록), LIBRARY(라이브러리), SYSTEM_PACKAGE(시스템 패키지), AI_DRAFT(AI 초안). requirement·fra_item.source_type과 같은 코드 | `MANUAL` |
| 852 | 원본 라이브러리 ID | `source_library_id` | `uuid` | N | Y | `library_item.library_id` | N | - | N | Y | N | Y | 라이브러리 또는 시스템 패키지에서 등록한 경우의 원본 라이브러리 항목. 시험 내용은 등록 시 복사되어 이후 독립적으로 관리. | `00000000-0000-0000-0000-000000000001` |
| 853 | 원본 패키지 코드 | `source_package_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 시스템 패키지에서 등록한 경우의 패키지 코드. 시스템의 소분류 코드를 저장한다. | `C7-2-1` |
| 854 | 원본 패키지 버전 | `source_package_version` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 등록 시 선택한 패키지 버전. 시스템 패키지에 버전이 없어 현재는 비워 둔다. | - |
| 855 | 원본 템플릿 코드 | `source_template_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 패키지 내부에서 선택한 시험 템플릿 코드. | `OQ-PKG-001` |
| 856 | 항목 승인번호 | `approval_number` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 시험의 최종 결과 승인 때 발급해 화면 항목 번호로 표시. 개정 시 같은 논리 항목 번호를 유지. | `OQ-001` |
| 857 | 프로토콜 승인 워크플로우 | `protocol_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 해당 프로토콜 개정에 대한 작성·검토·승인 경로 및 이력. | `00000000-0000-0000-0000-000000000001` |
| 858 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 화면 폐기 승인에서 입력하는 사유. 폐기 완료 시 필수. | - |
| 859 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 폐기 결재(approval_scope=DISPOSAL). 폐기는 이 결재의 최종 승인으로 완료한다 | `00000000-0000-0000-0000-000000000001` |
| 860 | 폐기 승인 서명 | `disposal_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 폐기 결재(disposal_workflow_id)의 최종 승인 전자서명. | `00000000-0000-0000-0000-000000000001` |
| 861 | 폐기 여부 | `is_disposed` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면의 폐기 상태. 폐기 항목은 신규 수행·집계 대상에서 제외하며 기존 기록은 보존. | `FALSE` |
| 862 | 폐기 처리자 | `disposed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | 폐기 결재의 최종 승인자 | `00000000-0000-0000-0000-000000000001` |
| 863 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 결재의 최종 승인 시각. | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_oq_item_1` | UNIQUE | `item_key, revision_number` | UNIQUE(item_key, revision_number) |
| `ck_oq_item_revision_number` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `rule_oq_item_1` | 업무 검증 | `item_key, revision_number, is_current_version` | 같은 item_key는 동일 프로젝트와 OQ 단계에 속한다. is_current_version = TRUE 행은 item_key별 최대 1개 |
| `rule_oq_item_2` | 업무 검증 | - | protocol_status는 DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 상신(REVIEW) 이후의 프로토콜과 절차는 직접 수정하지 않으며, 반려·취소 후 수정과 승인 후 변경은 새 개정 행으로 처리한다. |
| `rule_oq_item_3` | 업무 검증 | - | approval_number는 논리 항목의 최종 결과 승인 때 발급하는 번호이며, 개정이 바뀌어도 유지한다. 승인·폐기 서명은 해당 항목 개정을 대상으로 한 workflow_instance / approval_action / electronic_signature에서 보존한다. 같은 프로젝트 안의 서로 다른 논리 항목에 동일 승인 번호를 배정하지 않는다. |
| `rule_oq_item_4` | 업무 검증 | `source_library_id, source_package_code, source_template_code` | LIBRARY 등록이면 source_library_id 필수. SYSTEM_PACKAGE 등록이면 source_package_code / source_template_code 필수. |
| `rule_oq_item_5` | 업무 검증 | - | 복수 URS 연결은 traceability_link의 REQUIREMENT → OQ_ITEM / VERIFIED_BY로 관리한다. |
| `rule_oq_item_6` | 업무 검증 | - | 등록 출처가 LIBRARY·SYSTEM_PACKAGE인 시험은 연결된 URS 개정이 최소 1개 필요하고, 직접 등록(MANUAL)·AI 초안(AI_DRAFT) 시험은 URS 없이 등록·승인할 수 있다. URS 연결(필요한 경우)과 내용이 비어 있지 않은 세부 절차 최소 1개는 등록 때가 아니라 프로토콜(PROTOCOL) 상신 때 검사한다. |
| `rule_oq_item_7` | 업무 검증 | `disposal_reason, disposal_workflow_id, disposal_signature_id, is_disposed, disposed_by, disposed_at` | 폐기는 폐기 권한자가 사유를 입력해 폐기 결재(approval_scope=DISPOSAL)를 상신하고 최종 승인으로 완료한다. is_disposed = TRUE이면 disposal_reason, disposal_workflow_id, disposal_signature_id, disposed_by, disposed_at 필수이며 disposal_signature_id·disposed_by·disposed_at은 그 결재의 최종 승인 서명·승인자·시각과 일치해야 한다. |
| `ck_oq_item_disposal` | CHECK | `is_disposed, disposal_reason, disposal_workflow_id, disposal_signature_id, disposed_by, disposed_at` | CHECK (is_disposed = FALSE OR (disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL AND disposal_signature_id IS NOT NULL AND disposed_by IS NOT NULL AND disposed_at IS NOT NULL)) |
| `rule_oq_item_8` | 업무 검증 | - | 폐기는 폐기 결재 대상 개정에 is_disposed=TRUE로 기록하고 동일 item_key 전체의 활성 여부에 적용하며, 과거 승인 기록은 보존한다. 폐기 상태·사유·서명 메타데이터의 추가는 승인된 시험 본문·절차를 수정하는 개정과 구분하며, 원래 승인 내용은 변경하지 않는다. |
| `uq_oq_item_current` | UNIQUE | `item_key` | UNIQUE (item_key) WHERE is_current_version=TRUE |
| `rule_oq_item_9` | 업무 검증 | `deleted_at` | deleted_at은 상신 이력이 없는 DRAFT 개정에만 설정할 수 있다. 같은 item_key에 APPROVED 개정이 있으면 삭제할 수 없으며 사용 중지는 폐기(is_disposed, rule_oq_item_7)로 처리한다. |
| `ck_oq_item_source` | CHECK | `source_type` | CHECK (source_type IN ('MANUAL','LIBRARY','SYSTEM_PACKAGE','AI_DRAFT')) |
| `ck_oq_item_protocol_status` | CHECK | `protocol_status` | CHECK (protocol_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_oq_item_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 내용은 test_description, 허용 기준은 acceptance_criteria에 저장한다. expected_result는 이전 기록 보존용이다. 반복 절차는 oq_step, 실제 결과·서명·재수행 이력은 oq_execution에서 관리한다.

같은 item_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 approval_number·test_id는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

<a id="table-oq_step"></a>
### 53. OQ 시험 절차 (`oq_step`)

| 항목 | 정의 |
|---|---|
| 설명 | OQ 프로토콜 개정에 포함된 순서 있는 세부 절차 |
| Primary Key | `step_id` |
| 주요 참조(FK) | `oq_item_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 864 | 절차 ID | `step_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 865 | 시험 개정 ID | `oq_item_id` | `uuid` | N | Y | `oq_item.oq_item_id` | Y | - | N | Y | N | Y | oq_item.oq_item_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 866 | 절차 순서 | `step_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 화면의 세부 절차 표시 순서. 1 이상. | `1` |
| 867 | 절차 내용 | `instruction` | `text` | N | N | - | Y | - | N | N | N | Y | 화면에서 추가·수정·삭제하는 절차 본문. | - |
| 868 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 869 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 870 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 871 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_oq_step_1` | UNIQUE | `oq_item_id, step_order` | UNIQUE(oq_item_id, step_order) |
| `rule_oq_step_1` | 업무 검증 | `oq_item_id, step_order` | step_order >= 1 |
| `rule_oq_step_2` | 업무 검증 | - | 상위 프로토콜이 상신(REVIEW)된 이후에는 절차 구조·본문을 변경하지 않는다. 반려·취소 후 수정과 승인 후 변경은 새로운 시험 개정과 그 하위 절차로 기록한다. |

#### 업무 규칙

절차 완료 여부와 첨부 증적은 이 표의 설계값이 아니라 oq_step_execution의 수행 회차별 기록이다.

[↑ 맨 위로](#top)

---

<a id="table-oq_execution"></a>
### 54. OQ 시험 수행 (`oq_execution`)

| 항목 | 정의 |
|---|---|
| 설명 | OQ 시험 개정의 수행 회차별 실제 결과·판정·수행 서명·결과 승인 관리 |
| Primary Key | `execution_id` |
| 주요 참조(FK) | `oq_item_id, executed_by, execution_signature_id, abort_signature_id, result_workflow_id, created_by, updated_by, system_baseline_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 872 | 수행 ID | `execution_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 873 | 수행 프로토콜 개정 ID | `oq_item_id` | `uuid` | N | Y | `oq_item.oq_item_id` | Y | - | N | Y | N | Y | oq_item.oq_item_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 874 | 수행 회차 | `attempt_no` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 최초 수행 1, 재수행 2 이상. 화면 재수행 횟수는 attempt_no - 1. | `1` |
| 875 | 결과 정정 순번 | `record_revision` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 같은 회차 결과를 정정한 이력의 순번. 재수행과 구분. | `1` |
| 876 | 최신 결과 정정 여부 | `is_current_revision` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 같은 시험 개정·회차에서 현재 유효한 결과 기록 여부. 작성 중이거나 취소된 결과 정정 행은 FALSE이며 정정을 RECORDED로 확정할 때 전환한다. | `TRUE` |
| 877 | 실제 결과 | `actual_result` | `text` | N | N | - | N | - | N | N | N | Y | 화면 실제 결과 입력. 판정 결과 등록 시 필수. | - |
| 878 | 수행 판정 | `qualification_result` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | PASS, FAIL, NA(해당 없음). 미실행은 NULL로 표시하며 승인 상태와 구분. | `PASS` |
| 879 | 수행일 | `performed_on` | `date` | N | N | - | N | - | N | N | N | Y | 결과에 전자서명한 날짜(한국 날짜). 서버가 executed_at으로 정하며 사용자가 입력하지 않는다. 절차별 완료 시각은 oq_step_execution.confirmed_at에 남는다. | `2026-09-16` |
| 880 | 수행자 | `executed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 881 | 결과 등록 시각 | `executed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 전자서명을 통해 판정 결과를 등록한 시각. | `2026-09-01T00:00:00Z` |
| 882 | 수행 서명 ID | `execution_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 수행 결과 등록 시 입력한 전자서명. 비밀번호는 저장하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 883 | 수행 진행 상태 | `execution_status` | `varchar(20)` | N | N | - | Y | `'IN_PROGRESS'` | N | N | N | Y | IN_PROGRESS(절차 수행·결과 입력 중), RECORDED(판정 결과 등록), ABORTED(결과 미등록 중단. 결과 정정 행에서는 작성 중 정정 취소). 일탈과 최종 승인은 별도 관리. | `IN_PROGRESS` |
| 884 | 결과 승인 상태 | `record_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 프로토콜 승인 상태와 독립적으로 관리. 반려·취소 후 정정은 같은 attempt_no의 새 record_revision으로 처리. | `DRAFT` |
| 885 | 결과 승인 워크플로우 | `result_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 해당 회차·결과 정정의 최종 결과 검토·승인 경로. | `00000000-0000-0000-0000-000000000001` |
| 886 | 결과 승인 버전 | `approval_version` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 최종 승인한 시험 결과의 표시 버전. 최종 승인될 때마다 ver1, ver2 순으로 올린다. 프로토콜 version과 구분. | `ver1` |
| 887 | 일탈 사유 | `deviation_reason` | `text` | N | N | - | N | - | N | N | N | Y | FAIL 결과를 등록할 때 입력한 일탈 사유의 당시 값. | - |
| 888 | 즉시 조치 | `immediate_action` | `text` | N | N | - | N | - | N | N | N | Y | FAIL 결과를 등록할 때 입력한 즉시 조치의 당시 값. | - |
| 889 | 결과 정정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | record_revision이 증가할 때 결과를 정정한 이유. | - |
| 890 | 중단 사유 | `abort_reason` | `text` | N | N | - | N | - | N | N | N | Y | 결과를 등록하지 않고 수행을 중단하거나 작성 중인 결과 정정을 취소(ABORTED)한 사유. ABORTED에서 필수 | - |
| 891 | 중단 서명 ID | `abort_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 수행 중단 또는 결과 정정 취소 시 담당자가 중단 사유를 확인하고 입력한 전자서명(signature_action=ABORT, 서명 대상은 이 execution_id). 결과 등록 서명(execution_signature_id)과 구분하며 ABORTED에서 필수 | `00000000-0000-0000-0000-000000000001` |
| 892 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 893 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 894 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 895 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 896 | 수행 당시 검증 대상 기준 | `system_baseline_id` | `uuid` | N | Y | `project_system_baseline.baseline_id` | N | - | N | Y | N | Y | 수행 시작 시 프로젝트의 현재 기준을 고정한다. 결과 등록·서명 전 필수이며 이후 프로젝트 기준 변경으로 덮어쓰지 않는다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_oq_execution_1` | UNIQUE | `oq_item_id, attempt_no, record_revision` | UNIQUE(oq_item_id, attempt_no, record_revision) |
| `rule_oq_execution_1` | 업무 검증 | `oq_item_id, attempt_no, record_revision, is_current_revision` | attempt_no / record_revision >= 1. 같은 시험 개정·회차의 is_current_revision = TRUE 행은 최대 1개(uq_oq_execution_current로 강제) |
| `rule_oq_execution_2` | 업무 검증 | `actual_result, qualification_result, performed_on, executed_by, executed_at, execution_signature_id` | 승인된 프로토콜에서만 수행 가능. RECORDED 전환 시 모든 절차 완료, actual_result / qualification_result / performed_on / executed_by / executed_at / execution_signature_id 필수. |
| `rule_oq_execution_3` | 업무 검증 | `qualification_result, deviation_reason, immediate_action` | qualification_result = FAIL이면 deviation_reason, immediate_action 필수. 같은 논리 시험(item_key)에 종료되지 않은 deviation(deviation_status<>'CLOSED')이 없으면 새 deviation을 만들고 source_entity_id = 이 execution_id로 한다. 진행 중인 deviation이 있으면(승인된 조치에 따른 재수행의 FAIL) 새 deviation을 만들지 않고 그 일탈에 다음 round_number의 deviation_action_round를 만들며 failed_execution_id = 이 execution_id로 한다. 일탈 상태 전환은 rule_deviation_9를 따른다. |
| `rule_oq_execution_4` | 업무 검증 | - | 재수행은 기존 결과·절차 완료·증적을 보존하고 새 attempt_no로 시작한다. 같은 논리 시험에 종료되지 않은 deviation이 있으면 새 attempt_no는 그 일탈의 재수행으로만 시작할 수 있으며, deviation_status=RERUN_ALLOWED이고 현재 조치 회차(current_action_round_id)의 rerun_execution_id가 비어 있어야 한다. 미수행 종료(closure_kind=CLOSE) 개정이 상신(REVIEW·APPROVAL)된 동안에는 재수행을 시작하지 않으며, 재수행을 시작하면 상신 전(DRAFT) 미수행 종료 개정은 CANCELLED로 종결한다. 동일 회차 결과 정정은 record_revision을 증가시키며 이전 승인 기록을 덮어쓰지 않는다. |
| `rule_oq_execution_5` | 업무 검증 | - | 결과 결재는 프로토콜 승인과 수행 결과 등록(RECORDED) 후에 상신하며, 그 시험에 종료되지 않은 일탈이 있으면 상신할 수 없다. 일탈이 모두 종료된 뒤 그 시험의 마지막 유효 결과 하나만 결재·승인하고, 이전 회차의 FAIL 결과는 따로 승인하지 않는다. 결과 결재가 진행 중(REVIEW·APPROVAL)인 동안에는 그 시험의 결과 정정과 새 수행을 시작하지 않는다. 일탈 쪽의 선행 조건은 rule_deviation_4를 따른다. |
| `ck_oq_execution_baseline` | CHECK | `execution_status, system_baseline_id` | CHECK (execution_status <> 'RECORDED' OR system_baseline_id IS NOT NULL) |
| `rule_oq_execution_6` | 업무 검증 | `qualification_result, record_revision` | 같은 attempt_no의 결과 정정(record_revision 증가): 정정 전 결과가 이미 일탈 또는 조치 회차에 연결된 FAIL이면 정정 결과가 FAIL이어도 새 일탈·새 회차를 만들지 않고 기존 연결을 유지하며 판정은 최신 유효 정정본으로 조회한다. 정정 전 PASS·NA였던 결과가 정정으로 FAIL이 되면 rule_oq_execution_3에 따라 처리한다. FAIL을 PASS로 정정해도 연결된 일탈과 이미 생성된 조치 회차는 그대로 두고, 그 회차 승인 후 재수행 없이 종료(rule_deviation_5)하는 등 일탈 절차로 종결한다. 완료보고 결재가 진행 중이면 재수행 결과를 정정하지 않는다. |
| `ck_oq_execution_result` | CHECK | `qualification_result` | CHECK (qualification_result IS NULL OR qualification_result IN ('PASS','FAIL','NA')) |
| `ck_oq_execution_record_status` | CHECK | `record_status` | CHECK (record_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `rule_oq_execution_7` | 업무 검증 | `qualification_result` | 종료되지 않은 일탈의 재수행 결과는 PASS 또는 FAIL만 등록한다(NA 불가). 재수행 중 시험이 해당 없다고 판단되면 재수행을 중단(rule_oq_execution_8)한 뒤 재수행 없이 종료(rule_deviation_5)하고 종료 사유에 근거를 기록한다. |
| `rule_oq_execution_8` | 업무 검증 | `execution_status, abort_reason` | 최초 수행 행(record_revision=1)이 IN_PROGRESS이면 결과를 등록하지 않고 중단(ABORTED)할 수 있다. 결과 정정 행(record_revision≥2)의 취소는 rule_oq_execution_9를 따른다. abort_reason과 중단 전자서명(abort_signature_id, signature_action=ABORT)이 필수이며 중단 처리자·시각은 그 서명의 signer_id·signed_at이다. 중단 후 이 행과 절차 수행·증적은 수정하지 않는다. ABORTED 수행은 결과 승인 대상이 아니며 다음 수행은 새 attempt_no로 시작한다. 중단한 수행이 일탈의 재수행이면 현재 조치 회차와 deviation의 rerun_execution_id 연결을 같은 트랜잭션에서 해제하고 deviation_status는 RERUN_ALLOWED를 유지한다. |
| `rule_oq_execution_9` | 업무 검증 | `record_revision, is_current_revision, execution_status` | 결과 정정 행(record_revision≥2)은 같은 attempt_no의 현재 유효 결과가 RECORDED일 때만 만들 수 있고, 같은 attempt_no에 작성 중인 정정 행은 최대 1개다. 같은 논리 시험에 종료되지 않은 일탈이 있으면 그 일탈의 최초 실패 회차와 재수행 회차의 결과만 정정할 수 있다. 정정 행은 IN_PROGRESS·is_current_revision=FALSE로 생성하며 그동안 이전 행이 현재 유효 결과로 남는다. 정정 행을 RECORDED로 확정(정정 서명)하는 트랜잭션에서 정정 행을 TRUE, 이전 행을 FALSE로 바꾸고 rule_oq_execution_6의 일탈 처리를 함께 수행하고, 정정한 결과가 종료되지 않은 일탈의 최근 재수행(같은 attempt_no)이면 deviation.rerun_execution_id도 정정 행으로 갱신한다. 연결된 일탈이 이미 종료(CLOSED)되었으면 rerun_execution_id를 바꾸지 않고 종료 당시 결과 참조를 보존하며, 정정 전 PASS·NA였던 결과가 정정으로 FAIL이 되면 rule_oq_execution_3에 따라 새 일탈로 처리한다. 작성 중인 정정을 취소하면 정정 행을 ABORTED(abort_reason과 중단 전자서명 abort_signature_id 필수)로 종결하고 is_current_revision=FALSE를 유지하며, 이전 행·재수행 연결·deviation 상태는 바꾸지 않는다. 다시 정정하려면 다음 record_revision으로 만든다. |
| `ck_oq_execution_status` | CHECK | `execution_status` | CHECK (execution_status IN ('IN_PROGRESS','RECORDED','ABORTED')) |
| `ck_oq_execution_abort` | CHECK | `execution_status, abort_reason, abort_signature_id, execution_signature_id` | CHECK (execution_status <> 'ABORTED' OR (abort_reason IS NOT NULL AND abort_signature_id IS NOT NULL AND execution_signature_id IS NULL)) |
| `uq_oq_execution_current` | UNIQUE | `oq_item_id, attempt_no, is_current_revision` | UNIQUE (oq_item_id, attempt_no) WHERE is_current_revision=TRUE |
| `ck_oq_execution_revision_reason` | CHECK | `record_revision, revision_reason` | CHECK (record_revision = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 전체 증적은 evidence_link의 OQ_EXECUTION 대상으로 연결한다. 전자서명은 이 execution_id를 대상으로 하며 결과 정정 후 새 서명을 받는다. 결과 등록·정정 확정 서명은 execution_signature_id(EXECUTE), 수행 중단·정정 취소 서명은 abort_signature_id(ABORT)에 연결한다.

system_baseline_id는 해당 시험과 같은 프로젝트에 속해야 한다. 수행 시작 시 채택한 기준으로 프로토콜 승인과 선행 조건이 유효한지 검증한다. 재수행은 새 수행 기록에 당시 기준을 연결하며 과거 수행 기준은 유지한다. 결과 정정은 같은 논리 시험·attempt_no의 새 record_revision으로 기록하고 최초 수행의 기준을 유지한다.

[↑ 맨 위로](#top)

---

<a id="table-oq_step_execution"></a>
### 55. OQ 절차 수행 (`oq_step_execution`)

| 항목 | 정의 |
|---|---|
| 설명 | OQ 수행 회차의 절차 완료 여부 및 절차 증적 연결 단위 |
| Primary Key | `step_execution_id` |
| 주요 참조(FK) | `execution_id, step_id, confirmed_by, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 897 | 절차 수행 ID | `step_execution_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 898 | 수행 ID | `execution_id` | `uuid` | N | Y | `oq_execution.execution_id` | Y | - | N | Y | N | Y | oq_execution.execution_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 899 | 절차 ID | `step_id` | `uuid` | N | Y | `oq_step.step_id` | Y | - | N | Y | N | Y | oq_step.step_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 900 | 절차 완료 여부 | `is_confirmed` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면 세부 절차의 완료/취소 값. | `FALSE` |
| 901 | 완료 처리자 | `confirmed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 902 | 완료 처리 시각 | `confirmed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 절차를 완료 처리한 시각. | `2026-09-01T00:00:00Z` |
| 903 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 904 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 905 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 906 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_oq_step_execution_1` | UNIQUE | `execution_id, step_id` | UNIQUE(execution_id, step_id) |
| `rule_oq_step_execution_1` | 업무 검증 | `execution_id, step_id` | 절차와 수행은 반드시 같은 프로토콜 개정에 속해야 한다 |
| `rule_oq_step_execution_2` | 업무 검증 | `is_confirmed, confirmed_by, confirmed_at` | is_confirmed = TRUE이면 confirmed_by, confirmed_at 필수. 결과 등록 후 완료/취소와 증적 변경을 잠그고 과거 기록을 보존한다. |

#### 업무 규칙

절차 첨부 파일은 evidence_link의 OQ_STEP_EXECUTION / step_execution_id로 연결한다. 재수행 시 새 절차 수행 행을 생성한다. 결과 정정 행을 만들 때는 이전 유효 결과의 절차 완료 값을 정정 행의 새 절차 수행 행으로 복사하고 증적은 기존 file_id로 다시 연결하며, 원래 행의 절차 기록은 바꾸지 않는다.

[↑ 맨 위로](#top)

---

## PQ

<a id="table-pq_assessment"></a>
### 56. 성능 적격성 평가 (`pq_assessment`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트별 PQ 시험 묶음 및 문서 개정 정보. 프로토콜과 수행 결과의 승인 상태를 구분한다. |
| Primary Key | `pq_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 907 | PQ ID | `pq_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | PQ 평가 문서 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 908 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연관 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 909 | PQ 번호 | `pq_no` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | PQ 문서 번호. 같은 문서의 개정 행에서는 동일 번호를 유지한다. | `PQ-VP-SYS-008-20260422` |
| 910 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 성능 적격성 평가 문서 제목 | `Performance Qualification` |
| 911 | 문서 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | PQ 평가 문서 표시 버전. 평가 개정을 만들 때의 결과서(RECORD) 버전을 따르며 본문만 개정하면 바뀌지 않는다 (예: v1.0, v1.1) | `v1.0` |
| 912 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | - | N | N | N | Y | PQ 평가 문서 개정 순번 (예: 1, 2, 3...) | `1` |
| 913 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | PQ 평가 문서 신규 생성 및 개정 사유 | `최초 작성` |
| 914 | 현재 최신 버전 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 현재 활성화된 최신 PQ 평가 문서 버전 여부 (TRUE/FALSE) | `TRUE` |
| 915 | 프로토콜 상태 | `protocol_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | Y | N | Y | PQ 프로토콜 승인 요약. DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려). 구성에 속한 하위 상태를 업무 규칙의 집계 규칙으로 산출한 표시값이며 하위 행에 일괄 덮어쓰지 않음. 헤더는 결재 대상이 아니므로 CANCELLED를 두지 않는다. | `DRAFT` |
| 916 | 레코드 상태 | `record_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | Y | N | Y | PQ 수행 결과 승인 요약. DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려). 구성에 속한 하위 상태를 업무 규칙의 집계 규칙으로 산출한 표시값이며 하위 행에 일괄 덮어쓰지 않음. 헤더는 결재 대상이 아니므로 CANCELLED를 두지 않는다. | `DRAFT` |
| 917 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 918 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | PQ 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 919 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 920 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | PQ 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 921 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각. 구성(item_revision_refs)에 상신 이력이 있는 시험 개정이 있거나 상신된 문서·전자서명이 참조하는 평가 개정은 삭제할 수 없다(rule_pq_assessment_3) | `2026-09-01T00:00:00Z` |
| 922 | 평가 개정별 시험 구성 | `item_revision_refs` | `jsonb` | N | N | - | Y | `'[]'::jsonb` | N | N | N | Y | [{table_name:"pq_item",record_id,version,sort_order}] 배열. 이 평가 개정의 전체 시험 구성과 순서를 식별하며 이전 평가 개정의 변경 없는 시험 PK를 재사용할 수 있다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_pq_assessment_1` | UNIQUE | `project_id, pq_no, revision_number` | UNIQUE(project_id, pq_no, revision_number) |
| `rule_pq_assessment_1` | 업무 검증 | `project_id, pq_no, revision_number, is_current_version` | 문서별 is_current_version = TRUE 행은 최대 1개 |
| `rule_pq_assessment_2` | 업무 검증 | - | 문서 개정과 시험 항목의 개정은 구분한다. 문서 화면의 승인 요약은 하위 프로토콜·수행 결과에서 산출한다. |
| `uq_pq_assessment_current` | UNIQUE | `project_id, pq_no` | UNIQUE (project_id, pq_no) WHERE is_current_version=TRUE |
| `rule_pq_assessment_3` | 업무 검증 | `deleted_at` | 평가 개정의 구성(item_revision_refs)에 상신 이력이 있는 시험 개정이 있거나, 상신된 deliverable_revision의 source_refs 또는 전자서명이 이 평가 개정을 참조하면 deleted_at을 설정할 수 없다. |
| `ck_pq_assessment_protocol_status` | CHECK | `protocol_status` | CHECK (protocol_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED')) |
| `ck_pq_assessment_record_status` | CHECK | `record_status` | CHECK (record_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED')) |
| `ck_pq_assessment_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 목록, 프로토콜 승인, 결과 승인 및 문서 생성 정보를 관리한다. 문서 본문은 deliverable_document / deliverable_revision / deliverable_section에서 관리한다.

산출물 제목·본문·출력 형식만 변경할 때는 deliverable_revision만 새로 생성하고 평가 행과 시험 항목은 유지한다. 평가 범위·상위 업무 정보 또는 시험 구성이 변경되면 새 평가 개정 행을 만들고 item_revision_refs에 그 시점의 전체 구성을 고정한다. 변경 없는 시험 항목은 동일한 PK·버전을 다시 참조하며 복제하거나 상위 FK를 옮기지 않는다. 시험 프로토콜 내용이 바뀐 항목만 동일 item_key를 유지하는 새 개정행을 생성하여 새 구성에 포함한다.

구성의 대상은 pq_item의 실제 개정이며 같은 프로젝트·PQ 단계에 속해야 한다. 항목의 원본 상위 평가와 이 평가의 pq_no가 같아야 한다. 한 구성에 같은 item_key의 서로 다른 개정을 중복 포함하지 않고 record_id·sort_order도 중복을 금지한다. 구성은 정렬 순서를 포함한 전체 목록이며 특정 문서가 처음 상신될 때 잠근다. 상신된 문서 또는 과거 서명이 참조하는 평가 구성은 수정·삭제하지 않는다. 구성에 없는 행을 원본 상위 FK만으로 자동 포함하지 않는다. 프로토콜·결과 승인 요약은 해당 구성에 속한 항목과 수행에서 산출한다. 집계 대상은 구성(item_revision_refs)이 가리키는 시험 개정 중 그 item_key가 폐기되지 않은 것이다(같은 item_key의 개정 중 is_disposed=TRUE인 행이 있으면 폐기). protocol_status는 각 시험 개정의 protocol_status를, record_status는 각 시험 개정에서 최초 수행 행(record_revision=1)이 중단(ABORTED)되지 않은 마지막 attempt_no의 유효 결과(is_current_revision=TRUE) record_status를 사용하며 수행이 없으면 DRAFT로 본다. 하나라도 REJECTED이면 REJECTED를 표시하고, 그렇지 않으면 CANCELLED를 DRAFT로 간주하여 DRAFT < REVIEW < APPROVAL < APPROVED 중 가장 덜 진행된 상태를 표시한다. 집계 대상이 없으면 DRAFT이다.

[↑ 맨 위로](#top)

---

<a id="table-pq_item"></a>
### 57. PQ 상세 테스트 항목 (`pq_item`)

| 항목 | 정의 |
|---|---|
| 설명 | PQ 시험 항목의 프로토콜 개정, 내용, 허용 기준 및 등록 출처 관리 |
| Primary Key | `pq_item_id` |
| 주요 참조(FK) | `pq_id, created_by, updated_by, source_library_id, protocol_workflow_id, disposal_workflow_id, disposal_signature_id, disposed_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 923 | PQ 항목 ID | `pq_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | PQ 시험 항목의 특정 프로토콜 개정 행 PK. item_key는 개정 간 동일하게 유지한다. | `00000000-0000-0000-0000-000000000001` |
| 924 | PQ ID | `pq_id` | `uuid` | N | Y | `pq_assessment.pq_id` | Y | - | N | Y | N | Y | 이 논리 시험을 최초 등록한 상위 평가 개정. 후속 항목 개정에서도 동일한 원본 상위를 유지한다. 평가 개정별 실제 구성은 item_revision_refs에서 조회한다. | `00000000-0000-0000-0000-000000000001` |
| 925 | 테스트 ID | `test_id` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | 등록 때 PQ-T-{순번} 형식(예: PQ-T-001)으로 발급하는 화면 시험 표시 ID. 동일 항목의 개정에서 같은 값을 유지하며, 다른 item_key 간 프로젝트 내 중복 금지. | `PQ-T-001` |
| 926 | 테스트 케이스 | `test_case` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 화면의 테스트 항목 제목. 별도 분류값이 아님. | `업무 시나리오 검증` |
| 927 | 시험 항목 논리 ID | `item_key` | `uuid` | N | N | - | Y | `gen_random_uuid()` | N | Y | N | Y | 동일 시험 항목의 여러 개정을 묶는 식별자. 신규 항목에 한 번 발급하고 개정 시 유지. | `00000000-0000-0000-0000-000000000001` |
| 928 | 테스트 내용 | `test_description` | `text` | N | N | - | Y | - | N | N | N | Y | PQ 테스트 검증 수행 상세 절차 | `연속 3배치 이상 생산 공정 정상 완료 검증` |
| 929 | 기대 결과 | `expected_result` | `text` | N | N | - | N | - | N | N | N | Y | 이전 기록 보존용. 기대 결과는 더 입력받지 않으며 새 시험은 NULL | `모든 배치가 사양에 맞게 정상 생산 완료되어야 함` |
| 930 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 931 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 932 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 933 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 934 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 미승인 초안 삭제 시각. 상신 이력이 없는 DRAFT 개정만 삭제할 수 있으며, 승인 이력이 있는 항목(같은 item_key에 APPROVED 개정 존재)은 삭제 대신 폐기(is_disposed, rule_pq_item_7)로 처리한다 | `2026-09-01T00:00:00Z` |
| 935 | 프로토콜 버전 | `version` | `varchar(20)` | N | N | - | Y | `'ver1'` | N | N | N | Y | 화면에 표시하는 프로토콜 개정 버전. | `ver1` |
| 936 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | item_key 내 개정 순번. 1 이상. | `1` |
| 937 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 승인된 프로토콜을 개정할 때 입력하는 변경 사유. 앞 단계 개정으로 시험 계획이 자동 개정되면 서버가 시스템 문구로 기록한다. | - |
| 938 | 최신 개정 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 동일 item_key의 최신 작업 개정 여부. 승인본 여부와 별개. | `TRUE` |
| 939 | 프로토콜 상태 | `protocol_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 이 시험 개정의 독립적인 승인 상태이며 상위 문서 상태로 덮어쓰지 않음. | `DRAFT` |
| 940 | 허용 기준 | `acceptance_criteria` | `text` | N | N | - | Y | - | N | N | N | Y | 화면의 허용 기준. expected_result(기대 결과)와 구분. | `승인된 사양과 일치` |
| 941 | 등록 출처 | `source_type` | `varchar(30)` | N | N | - | Y | `'MANUAL'` | N | N | N | Y | MANUAL(직접 등록), LIBRARY(라이브러리), SYSTEM_PACKAGE(시스템 패키지), AI_DRAFT(AI 초안). requirement·fra_item.source_type과 같은 코드 | `MANUAL` |
| 942 | 원본 라이브러리 ID | `source_library_id` | `uuid` | N | Y | `library_item.library_id` | N | - | N | Y | N | Y | 라이브러리 또는 시스템 패키지에서 등록한 경우의 원본 라이브러리 항목. 시험 내용은 등록 시 복사되어 이후 독립적으로 관리. | `00000000-0000-0000-0000-000000000001` |
| 943 | 원본 패키지 코드 | `source_package_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 시스템 패키지에서 등록한 경우의 패키지 코드. 시스템의 소분류 코드를 저장한다. | `C7-2-1` |
| 944 | 원본 패키지 버전 | `source_package_version` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 등록 시 선택한 패키지 버전. 시스템 패키지에 버전이 없어 현재는 비워 둔다. | - |
| 945 | 원본 템플릿 코드 | `source_template_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 패키지 내부에서 선택한 시험 템플릿 코드. | `PQ-PKG-001` |
| 946 | 항목 승인번호 | `approval_number` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | 시험의 최종 결과 승인 때 발급해 화면 항목 번호로 표시. 개정 시 같은 논리 항목 번호를 유지. | `PQ-001` |
| 947 | 프로토콜 승인 워크플로우 | `protocol_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 해당 프로토콜 개정에 대한 작성·검토·승인 경로 및 이력. | `00000000-0000-0000-0000-000000000001` |
| 948 | 폐기 사유 | `disposal_reason` | `text` | N | N | - | N | - | N | N | N | Y | 화면 폐기 승인에서 입력하는 사유. 폐기 완료 시 필수. | - |
| 949 | 폐기 승인 절차 ID | `disposal_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 폐기 결재(approval_scope=DISPOSAL). 폐기는 이 결재의 최종 승인으로 완료한다 | `00000000-0000-0000-0000-000000000001` |
| 950 | 폐기 승인 서명 | `disposal_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 폐기 결재(disposal_workflow_id)의 최종 승인 전자서명. | `00000000-0000-0000-0000-000000000001` |
| 951 | 폐기 여부 | `is_disposed` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면의 폐기 상태. 폐기 항목은 신규 수행·집계 대상에서 제외하며 기존 기록은 보존. | `FALSE` |
| 952 | 폐기 처리자 | `disposed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | 폐기 결재의 최종 승인자 | `00000000-0000-0000-0000-000000000001` |
| 953 | 폐기 시각 | `disposed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 폐기 결재의 최종 승인 시각. | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_pq_item_1` | UNIQUE | `item_key, revision_number` | UNIQUE(item_key, revision_number) |
| `ck_pq_item_revision_number` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `rule_pq_item_1` | 업무 검증 | `item_key, revision_number, is_current_version` | 같은 item_key는 동일 프로젝트와 PQ 단계에 속한다. is_current_version = TRUE 행은 item_key별 최대 1개 |
| `rule_pq_item_2` | 업무 검증 | - | protocol_status는 DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 상신(REVIEW) 이후의 프로토콜과 절차는 직접 수정하지 않으며, 반려·취소 후 수정과 승인 후 변경은 새 개정 행으로 처리한다. |
| `rule_pq_item_3` | 업무 검증 | - | approval_number는 논리 항목의 최종 결과 승인 때 발급하는 번호이며, 개정이 바뀌어도 유지한다. 승인·폐기 서명은 해당 항목 개정을 대상으로 한 workflow_instance / approval_action / electronic_signature에서 보존한다. 같은 프로젝트 안의 서로 다른 논리 항목에 동일 승인 번호를 배정하지 않는다. |
| `rule_pq_item_4` | 업무 검증 | `source_library_id, source_package_code, source_template_code` | LIBRARY 등록이면 source_library_id 필수. SYSTEM_PACKAGE 등록이면 source_package_code / source_template_code 필수. |
| `rule_pq_item_5` | 업무 검증 | - | 복수 URS 연결은 traceability_link의 REQUIREMENT → PQ_ITEM / VERIFIED_BY로 관리한다. |
| `rule_pq_item_6` | 업무 검증 | - | 등록 출처가 LIBRARY·SYSTEM_PACKAGE인 시험은 연결된 URS 개정이 최소 1개 필요하고, 직접 등록(MANUAL)·AI 초안(AI_DRAFT) 시험은 URS 없이 등록·승인할 수 있다. URS 연결(필요한 경우)과 내용이 비어 있지 않은 세부 절차 최소 1개는 등록 때가 아니라 프로토콜(PROTOCOL) 상신 때 검사한다. |
| `rule_pq_item_7` | 업무 검증 | `disposal_reason, disposal_workflow_id, disposal_signature_id, is_disposed, disposed_by, disposed_at` | 폐기는 폐기 권한자가 사유를 입력해 폐기 결재(approval_scope=DISPOSAL)를 상신하고 최종 승인으로 완료한다. is_disposed = TRUE이면 disposal_reason, disposal_workflow_id, disposal_signature_id, disposed_by, disposed_at 필수이며 disposal_signature_id·disposed_by·disposed_at은 그 결재의 최종 승인 서명·승인자·시각과 일치해야 한다. |
| `ck_pq_item_disposal` | CHECK | `is_disposed, disposal_reason, disposal_workflow_id, disposal_signature_id, disposed_by, disposed_at` | CHECK (is_disposed = FALSE OR (disposal_reason IS NOT NULL AND length(trim(disposal_reason)) > 0 AND disposal_workflow_id IS NOT NULL AND disposal_signature_id IS NOT NULL AND disposed_by IS NOT NULL AND disposed_at IS NOT NULL)) |
| `rule_pq_item_8` | 업무 검증 | - | 폐기는 폐기 결재 대상 개정에 is_disposed=TRUE로 기록하고 동일 item_key 전체의 활성 여부에 적용하며, 과거 승인 기록은 보존한다. 폐기 상태·사유·서명 메타데이터의 추가는 승인된 시험 본문·절차를 수정하는 개정과 구분하며, 원래 승인 내용은 변경하지 않는다. |
| `uq_pq_item_current` | UNIQUE | `item_key` | UNIQUE (item_key) WHERE is_current_version=TRUE |
| `rule_pq_item_9` | 업무 검증 | `deleted_at` | deleted_at은 상신 이력이 없는 DRAFT 개정에만 설정할 수 있다. 같은 item_key에 APPROVED 개정이 있으면 삭제할 수 없으며 사용 중지는 폐기(is_disposed, rule_pq_item_7)로 처리한다. |
| `ck_pq_item_source` | CHECK | `source_type` | CHECK (source_type IN ('MANUAL','LIBRARY','SYSTEM_PACKAGE','AI_DRAFT')) |
| `ck_pq_item_protocol_status` | CHECK | `protocol_status` | CHECK (protocol_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_pq_item_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 내용은 test_description, 허용 기준은 acceptance_criteria에 저장한다. expected_result는 이전 기록 보존용이다. 반복 절차는 pq_step, 실제 결과·서명·재수행 이력은 pq_execution에서 관리한다.

같은 item_key의 모든 개정은 동일 프로젝트에 속한다. 항목 번호 approval_number·test_id는 최초 부여 후 후속 개정에서 유지한다. 승인 시 번호가 부여되는 항목의 미승인 초안은 NULL을 허용한다. 같은 프로젝트·같은 테이블의 다른 논리키에 해당 번호를 재사용하지 않으며 폐기 후에도 다른 항목에 재배정하지 않는다. 번호 발급과 개정 생성은 프로젝트 및 논리 항목에 대한 동시 처리 잠금으로 직렬화하고 같은 트랜잭션에서 중복·소속·번호 유지 조건을 검증한다.

[↑ 맨 위로](#top)

---

<a id="table-pq_step"></a>
### 58. PQ 시험 절차 (`pq_step`)

| 항목 | 정의 |
|---|---|
| 설명 | PQ 프로토콜 개정에 포함된 순서 있는 세부 절차 |
| Primary Key | `step_id` |
| 주요 참조(FK) | `pq_item_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 954 | 절차 ID | `step_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 955 | 시험 개정 ID | `pq_item_id` | `uuid` | N | Y | `pq_item.pq_item_id` | Y | - | N | Y | N | Y | pq_item.pq_item_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 956 | 절차 순서 | `step_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 화면의 세부 절차 표시 순서. 1 이상. | `1` |
| 957 | 절차 내용 | `instruction` | `text` | N | N | - | Y | - | N | N | N | Y | 화면에서 추가·수정·삭제하는 절차 본문. | - |
| 958 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 959 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 960 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 961 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_pq_step_1` | UNIQUE | `pq_item_id, step_order` | UNIQUE(pq_item_id, step_order) |
| `rule_pq_step_1` | 업무 검증 | `pq_item_id, step_order` | step_order >= 1 |
| `rule_pq_step_2` | 업무 검증 | - | 상위 프로토콜이 상신(REVIEW)된 이후에는 절차 구조·본문을 변경하지 않는다. 반려·취소 후 수정과 승인 후 변경은 새로운 시험 개정과 그 하위 절차로 기록한다. |

#### 업무 규칙

절차 완료 여부와 첨부 증적은 이 표의 설계값이 아니라 pq_step_execution의 수행 회차별 기록이다.

[↑ 맨 위로](#top)

---

<a id="table-pq_execution"></a>
### 59. PQ 시험 수행 (`pq_execution`)

| 항목 | 정의 |
|---|---|
| 설명 | PQ 시험 개정의 수행 회차별 실제 결과·판정·수행 서명·결과 승인 관리 |
| Primary Key | `execution_id` |
| 주요 참조(FK) | `pq_item_id, executed_by, execution_signature_id, abort_signature_id, result_workflow_id, created_by, updated_by, system_baseline_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 962 | 수행 ID | `execution_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 963 | 수행 프로토콜 개정 ID | `pq_item_id` | `uuid` | N | Y | `pq_item.pq_item_id` | Y | - | N | Y | N | Y | pq_item.pq_item_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 964 | 수행 회차 | `attempt_no` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 최초 수행 1, 재수행 2 이상. 화면 재수행 횟수는 attempt_no - 1. | `1` |
| 965 | 결과 정정 순번 | `record_revision` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 같은 회차 결과를 정정한 이력의 순번. 재수행과 구분. | `1` |
| 966 | 최신 결과 정정 여부 | `is_current_revision` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 같은 시험 개정·회차에서 현재 유효한 결과 기록 여부. 작성 중이거나 취소된 결과 정정 행은 FALSE이며 정정을 RECORDED로 확정할 때 전환한다. | `TRUE` |
| 967 | 실제 결과 | `actual_result` | `text` | N | N | - | N | - | N | N | N | Y | 화면 실제 결과 입력. 판정 결과 등록 시 필수. | - |
| 968 | 수행 판정 | `qualification_result` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | PASS, FAIL, NA(해당 없음). 미실행은 NULL로 표시하며 승인 상태와 구분. | `PASS` |
| 969 | 수행일 | `performed_on` | `date` | N | N | - | N | - | N | N | N | Y | 결과에 전자서명한 날짜(한국 날짜). 서버가 executed_at으로 정하며 사용자가 입력하지 않는다. 절차별 완료 시각은 pq_step_execution.confirmed_at에 남는다. | `2026-09-16` |
| 970 | 수행자 | `executed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 971 | 결과 등록 시각 | `executed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 전자서명을 통해 판정 결과를 등록한 시각. | `2026-09-01T00:00:00Z` |
| 972 | 수행 서명 ID | `execution_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 수행 결과 등록 시 입력한 전자서명. 비밀번호는 저장하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 973 | 수행 진행 상태 | `execution_status` | `varchar(20)` | N | N | - | Y | `'IN_PROGRESS'` | N | N | N | Y | IN_PROGRESS(절차 수행·결과 입력 중), RECORDED(판정 결과 등록), ABORTED(결과 미등록 중단. 결과 정정 행에서는 작성 중 정정 취소). 일탈과 최종 승인은 별도 관리. | `IN_PROGRESS` |
| 974 | 결과 승인 상태 | `record_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 프로토콜 승인 상태와 독립적으로 관리. 반려·취소 후 정정은 같은 attempt_no의 새 record_revision으로 처리. | `DRAFT` |
| 975 | 결과 승인 워크플로우 | `result_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 해당 회차·결과 정정의 최종 결과 검토·승인 경로. | `00000000-0000-0000-0000-000000000001` |
| 976 | 결과 승인 버전 | `approval_version` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 최종 승인한 시험 결과의 표시 버전. 최종 승인될 때마다 ver1, ver2 순으로 올린다. 프로토콜 version과 구분. | `ver1` |
| 977 | 일탈 사유 | `deviation_reason` | `text` | N | N | - | N | - | N | N | N | Y | FAIL 결과를 등록할 때 입력한 일탈 사유의 당시 값. | - |
| 978 | 즉시 조치 | `immediate_action` | `text` | N | N | - | N | - | N | N | N | Y | FAIL 결과를 등록할 때 입력한 즉시 조치의 당시 값. | - |
| 979 | 결과 정정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | record_revision이 증가할 때 결과를 정정한 이유. | - |
| 980 | 중단 사유 | `abort_reason` | `text` | N | N | - | N | - | N | N | N | Y | 결과를 등록하지 않고 수행을 중단하거나 작성 중인 결과 정정을 취소(ABORTED)한 사유. ABORTED에서 필수 | - |
| 981 | 중단 서명 ID | `abort_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 수행 중단 또는 결과 정정 취소 시 담당자가 중단 사유를 확인하고 입력한 전자서명(signature_action=ABORT, 서명 대상은 이 execution_id). 결과 등록 서명(execution_signature_id)과 구분하며 ABORTED에서 필수 | `00000000-0000-0000-0000-000000000001` |
| 982 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 983 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 984 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 985 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 986 | 수행 당시 검증 대상 기준 | `system_baseline_id` | `uuid` | N | Y | `project_system_baseline.baseline_id` | N | - | N | Y | N | Y | 수행 시작 시 프로젝트의 현재 기준을 고정한다. 결과 등록·서명 전 필수이며 이후 프로젝트 기준 변경으로 덮어쓰지 않는다. | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_pq_execution_1` | UNIQUE | `pq_item_id, attempt_no, record_revision` | UNIQUE(pq_item_id, attempt_no, record_revision) |
| `rule_pq_execution_1` | 업무 검증 | `pq_item_id, attempt_no, record_revision, is_current_revision` | attempt_no / record_revision >= 1. 같은 시험 개정·회차의 is_current_revision = TRUE 행은 최대 1개(uq_pq_execution_current로 강제) |
| `rule_pq_execution_2` | 업무 검증 | `actual_result, qualification_result, performed_on, executed_by, executed_at, execution_signature_id` | 승인된 프로토콜에서만 수행 가능. RECORDED 전환 시 모든 절차 완료, actual_result / qualification_result / performed_on / executed_by / executed_at / execution_signature_id 필수. |
| `rule_pq_execution_3` | 업무 검증 | `qualification_result, deviation_reason, immediate_action` | qualification_result = FAIL이면 deviation_reason, immediate_action 필수. 같은 논리 시험(item_key)에 종료되지 않은 deviation(deviation_status<>'CLOSED')이 없으면 새 deviation을 만들고 source_entity_id = 이 execution_id로 한다. 진행 중인 deviation이 있으면(승인된 조치에 따른 재수행의 FAIL) 새 deviation을 만들지 않고 그 일탈에 다음 round_number의 deviation_action_round를 만들며 failed_execution_id = 이 execution_id로 한다. 일탈 상태 전환은 rule_deviation_9를 따른다. |
| `rule_pq_execution_4` | 업무 검증 | - | 재수행은 기존 결과·절차 완료·증적을 보존하고 새 attempt_no로 시작한다. 같은 논리 시험에 종료되지 않은 deviation이 있으면 새 attempt_no는 그 일탈의 재수행으로만 시작할 수 있으며, deviation_status=RERUN_ALLOWED이고 현재 조치 회차(current_action_round_id)의 rerun_execution_id가 비어 있어야 한다. 미수행 종료(closure_kind=CLOSE) 개정이 상신(REVIEW·APPROVAL)된 동안에는 재수행을 시작하지 않으며, 재수행을 시작하면 상신 전(DRAFT) 미수행 종료 개정은 CANCELLED로 종결한다. 동일 회차 결과 정정은 record_revision을 증가시키며 이전 승인 기록을 덮어쓰지 않는다. |
| `rule_pq_execution_5` | 업무 검증 | - | 결과 결재는 프로토콜 승인과 수행 결과 등록(RECORDED) 후에 상신하며, 그 시험에 종료되지 않은 일탈이 있으면 상신할 수 없다. 일탈이 모두 종료된 뒤 그 시험의 마지막 유효 결과 하나만 결재·승인하고, 이전 회차의 FAIL 결과는 따로 승인하지 않는다. 결과 결재가 진행 중(REVIEW·APPROVAL)인 동안에는 그 시험의 결과 정정과 새 수행을 시작하지 않는다. 일탈 쪽의 선행 조건은 rule_deviation_4를 따른다. |
| `ck_pq_execution_baseline` | CHECK | `execution_status, system_baseline_id` | CHECK (execution_status <> 'RECORDED' OR system_baseline_id IS NOT NULL) |
| `rule_pq_execution_6` | 업무 검증 | `qualification_result, record_revision` | 같은 attempt_no의 결과 정정(record_revision 증가): 정정 전 결과가 이미 일탈 또는 조치 회차에 연결된 FAIL이면 정정 결과가 FAIL이어도 새 일탈·새 회차를 만들지 않고 기존 연결을 유지하며 판정은 최신 유효 정정본으로 조회한다. 정정 전 PASS·NA였던 결과가 정정으로 FAIL이 되면 rule_pq_execution_3에 따라 처리한다. FAIL을 PASS로 정정해도 연결된 일탈과 이미 생성된 조치 회차는 그대로 두고, 그 회차 승인 후 재수행 없이 종료(rule_deviation_5)하는 등 일탈 절차로 종결한다. 완료보고 결재가 진행 중이면 재수행 결과를 정정하지 않는다. |
| `ck_pq_execution_result` | CHECK | `qualification_result` | CHECK (qualification_result IS NULL OR qualification_result IN ('PASS','FAIL','NA')) |
| `ck_pq_execution_record_status` | CHECK | `record_status` | CHECK (record_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `rule_pq_execution_7` | 업무 검증 | `qualification_result` | 종료되지 않은 일탈의 재수행 결과는 PASS 또는 FAIL만 등록한다(NA 불가). 재수행 중 시험이 해당 없다고 판단되면 재수행을 중단(rule_pq_execution_8)한 뒤 재수행 없이 종료(rule_deviation_5)하고 종료 사유에 근거를 기록한다. |
| `rule_pq_execution_8` | 업무 검증 | `execution_status, abort_reason` | 최초 수행 행(record_revision=1)이 IN_PROGRESS이면 결과를 등록하지 않고 중단(ABORTED)할 수 있다. 결과 정정 행(record_revision≥2)의 취소는 rule_pq_execution_9를 따른다. abort_reason과 중단 전자서명(abort_signature_id, signature_action=ABORT)이 필수이며 중단 처리자·시각은 그 서명의 signer_id·signed_at이다. 중단 후 이 행과 절차 수행·증적은 수정하지 않는다. ABORTED 수행은 결과 승인 대상이 아니며 다음 수행은 새 attempt_no로 시작한다. 중단한 수행이 일탈의 재수행이면 현재 조치 회차와 deviation의 rerun_execution_id 연결을 같은 트랜잭션에서 해제하고 deviation_status는 RERUN_ALLOWED를 유지한다. |
| `rule_pq_execution_9` | 업무 검증 | `record_revision, is_current_revision, execution_status` | 결과 정정 행(record_revision≥2)은 같은 attempt_no의 현재 유효 결과가 RECORDED일 때만 만들 수 있고, 같은 attempt_no에 작성 중인 정정 행은 최대 1개다. 같은 논리 시험에 종료되지 않은 일탈이 있으면 그 일탈의 최초 실패 회차와 재수행 회차의 결과만 정정할 수 있다. 정정 행은 IN_PROGRESS·is_current_revision=FALSE로 생성하며 그동안 이전 행이 현재 유효 결과로 남는다. 정정 행을 RECORDED로 확정(정정 서명)하는 트랜잭션에서 정정 행을 TRUE, 이전 행을 FALSE로 바꾸고 rule_pq_execution_6의 일탈 처리를 함께 수행하고, 정정한 결과가 종료되지 않은 일탈의 최근 재수행(같은 attempt_no)이면 deviation.rerun_execution_id도 정정 행으로 갱신한다. 연결된 일탈이 이미 종료(CLOSED)되었으면 rerun_execution_id를 바꾸지 않고 종료 당시 결과 참조를 보존하며, 정정 전 PASS·NA였던 결과가 정정으로 FAIL이 되면 rule_pq_execution_3에 따라 새 일탈로 처리한다. 작성 중인 정정을 취소하면 정정 행을 ABORTED(abort_reason과 중단 전자서명 abort_signature_id 필수)로 종결하고 is_current_revision=FALSE를 유지하며, 이전 행·재수행 연결·deviation 상태는 바꾸지 않는다. 다시 정정하려면 다음 record_revision으로 만든다. |
| `ck_pq_execution_status` | CHECK | `execution_status` | CHECK (execution_status IN ('IN_PROGRESS','RECORDED','ABORTED')) |
| `ck_pq_execution_abort` | CHECK | `execution_status, abort_reason, abort_signature_id, execution_signature_id` | CHECK (execution_status <> 'ABORTED' OR (abort_reason IS NOT NULL AND abort_signature_id IS NOT NULL AND execution_signature_id IS NULL)) |
| `uq_pq_execution_current` | UNIQUE | `pq_item_id, attempt_no, is_current_revision` | UNIQUE (pq_item_id, attempt_no) WHERE is_current_revision=TRUE |
| `ck_pq_execution_revision_reason` | CHECK | `record_revision, revision_reason` | CHECK (record_revision = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

시험 전체 증적은 evidence_link의 PQ_EXECUTION 대상으로 연결한다. 전자서명은 이 execution_id를 대상으로 하며 결과 정정 후 새 서명을 받는다. 결과 등록·정정 확정 서명은 execution_signature_id(EXECUTE), 수행 중단·정정 취소 서명은 abort_signature_id(ABORT)에 연결한다.

system_baseline_id는 해당 시험과 같은 프로젝트에 속해야 한다. 수행 시작 시 채택한 기준으로 프로토콜 승인과 선행 조건이 유효한지 검증한다. 재수행은 새 수행 기록에 당시 기준을 연결하며 과거 수행 기준은 유지한다. 결과 정정은 같은 논리 시험·attempt_no의 새 record_revision으로 기록하고 최초 수행의 기준을 유지한다.

[↑ 맨 위로](#top)

---

<a id="table-pq_step_execution"></a>
### 60. PQ 절차 수행 (`pq_step_execution`)

| 항목 | 정의 |
|---|---|
| 설명 | PQ 수행 회차의 절차 완료 여부 및 절차 증적 연결 단위 |
| Primary Key | `step_execution_id` |
| 주요 참조(FK) | `execution_id, step_id, confirmed_by, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 987 | 절차 수행 ID | `step_execution_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 988 | 수행 ID | `execution_id` | `uuid` | N | Y | `pq_execution.execution_id` | Y | - | N | Y | N | Y | pq_execution.execution_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 989 | 절차 ID | `step_id` | `uuid` | N | Y | `pq_step.step_id` | Y | - | N | Y | N | Y | pq_step.step_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 990 | 절차 완료 여부 | `is_confirmed` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 화면 세부 절차의 완료/취소 값. | `FALSE` |
| 991 | 완료 처리자 | `confirmed_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 992 | 완료 처리 시각 | `confirmed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 절차를 완료 처리한 시각. | `2026-09-01T00:00:00Z` |
| 993 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 994 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 995 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 996 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_pq_step_execution_1` | UNIQUE | `execution_id, step_id` | UNIQUE(execution_id, step_id) |
| `rule_pq_step_execution_1` | 업무 검증 | `execution_id, step_id` | 절차와 수행은 반드시 같은 프로토콜 개정에 속해야 한다 |
| `rule_pq_step_execution_2` | 업무 검증 | `is_confirmed, confirmed_by, confirmed_at` | is_confirmed = TRUE이면 confirmed_by, confirmed_at 필수. 결과 등록 후 완료/취소와 증적 변경을 잠그고 과거 기록을 보존한다. |

#### 업무 규칙

절차 첨부 파일은 evidence_link의 PQ_STEP_EXECUTION / step_execution_id로 연결한다. 재수행 시 새 절차 수행 행을 생성한다. 결과 정정 행을 만들 때는 이전 유효 결과의 절차 완료 값을 정정 행의 새 절차 수행 행으로 복사하고 증적은 기존 file_id로 다시 연결하며, 원래 행의 절차 기록은 바꾸지 않는다.

[↑ 맨 위로](#top)

---

## VSR

<a id="table-vsr_assessment"></a>
### 61. 밸리데이션 종합 보고서 (`vsr_assessment`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트별 최종 밸리데이션 결론과 종합 보고서 관리 |
| Primary Key | `vsr_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by, workflow_instance_id, approval_signature_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 997 | VSR ID | `vsr_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | VSR 평가 문서 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 998 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 연관 Validation 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 999 | VSR 번호 | `vsr_no` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | VSR 문서 번호. 개정 간 동일 번호를 유지. | `VSR-VP-SYS-008-20260422` |
| 1000 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 밸리데이션 종합 보고서 제목 | `Validation Summary Report` |
| 1001 | 밸리데이션 결론 | `overall_conclusion` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 밸리데이션 종합 결론. 선택 항목이며 업무 승인 상태와 구분한다. | - |
| 1002 | 결론 상세 설명 | `conclusion_remarks` | `text` | N | N | - | N | - | N | N | N | Y | 밸리데이션 결론의 상세 설명과 조건사항. NULL을 허용한다. | `OQ-GMP-02 일탈 해결 완료 후 최종 승인 가능` |
| 1003 | 문서 표시 버전 | `version` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | VSR 평가 문서 표시 버전 (예: v1.0, v1.1) | `v1.0` |
| 1004 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | - | N | N | N | Y | VSR 평가 문서 개정 순번 (예: 1, 2, 3...) | `1` |
| 1005 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | VSR 평가 문서 신규 생성 및 개정 사유 | `최초 작성` |
| 1006 | 현재 최신 버전 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 현재 활성화된 최신 VSR 평가 문서 버전 여부 (TRUE/FALSE) | `TRUE` |
| 1007 | 문서 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | VSR 업무 확인 상태. DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). REJECTED·CANCELLED 후 수정은 새 VSR 개정으로 처리. 별도 생성 산출물의 승인 상태와 구분. | `DRAFT` |
| 1008 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 1009 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | VSR 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1010 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 1011 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | VSR 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1012 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각 | `2026-09-01T00:00:00Z` |
| 1013 | 원본 기준값 | `source_fingerprint` | `varchar(64)` | N | N | - | Y | - | N | N | N | Y | 프로젝트 선택 활동과 원본 개정 참조·요약값으로 계산한 SHA-256. 변경 시 재확인 대상 판별. | - |
| 1014 | 집계 시각 | `captured_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 현재 VSR 활동 요약을 생성한 시각. | `2026-09-01T00:00:00Z` |
| 1015 | VSR 확인 워크플로우 | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | VSR 업무 확인 요청·검토·승인 경로. | `00000000-0000-0000-0000-000000000001` |
| 1016 | VSR 확인 서명 | `approval_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | VSR 최종 확인 완료 시 전자서명. | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_vsr_assessment_1` | UNIQUE | `project_id, vsr_no, revision_number` | UNIQUE(project_id, vsr_no, revision_number) |
| `rule_vsr_assessment_1` | 업무 검증 | `project_id, vsr_no, revision_number` | 같은 문서의 최신 개정은 최대 1개(uq_vsr_assessment_current로 강제) |
| `rule_vsr_assessment_2` | 업무 검증 | - | 승인 완료된 VSR 헤더와 하위 요약값은 보존한다. 원본 변경 시 새 VSR 개정에 DRAFT로 재집계하여 확인을 받는다. |
| `rule_vsr_assessment_3` | 업무 검증 | - | VSR에는 프로젝트에서 선택한 수행 단계만 집계하며 RTM은 제외한다. VSR 자체 확인은 헤더에 표시하고 상세 요약에 재귀적으로 저장하지 않는다. |
| `ck_vsr_assessment_status` | CHECK | `status` | CHECK (status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `uq_vsr_assessment_current` | UNIQUE | `project_id, vsr_no, is_current_version` | UNIQUE (project_id, vsr_no) WHERE is_current_version=TRUE |
| `ck_vsr_assessment_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

화면 활동 요약의 원본 상태 확인용 기록이다. 보고서 본문·PDF 생성 및 해당 문서 승인은 deliverable_document / deliverable_revision에서 별도로 관리한다.

[↑ 맨 위로](#top)

---

<a id="table-vsr_item"></a>
### 62. VSR 활동 요약 항목 (`vsr_item`)

| 항목 | 정의 |
|---|---|
| 설명 | 밸리데이션 활동별 문서, 결과, 일탈 및 승인 정보 요약 관리 |
| Primary Key | `vsr_item_id` |
| 주요 참조(FK) | `vsr_id, created_by, updated_by, project_activity_id, document_revision_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1017 | VSR 항목 ID | `vsr_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | VSR 활동 요약 항목 식별자 (PK) | `00000000-0000-0000-0000-000000000001` |
| 1018 | VSR ID | `vsr_id` | `uuid` | N | Y | `vsr_assessment.vsr_id` | Y | - | N | Y | N | Y | 상위 VSR 문서 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1019 | 활동 구분 | `activity_code` | `varchar(50)` | N | N | - | Y | - | N | N | N | Y | 집계 활동 코드: VP, VA, QIA, URS, FDS_GROUP(화면 F&DS), FRA, DQ, IQ, OQ, PQ. RTM 제외; VSR 자기 상태는 헤더에서 표시. | `IQ` |
| 1020 | 문서 번호 | `doc_no` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 집계 당시 표시한 해당 활동 문서 번호. 미승인·미생성 시 NULL. | `VP-SYS-008-20260422 · URS` |
| 1021 | 개정 차수 | `revision_no` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 집계 당시 표시한 원본 승인 버전. 미승인·미생성 시 NULL. 특정 개정 식별은 source_revision_refs에 보존. | `ver1` |
| 1022 | 일탈 건수 | `deviation_info` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 집계 당시 일탈 건수·미결 현황 표시 스냅샷. 독립적으로 수동 편집하지 않음. | - |
| 1023 | 결론/상태 | `item_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | 집계 당시 활동 승인 상태: DRAFT(작성중), REVIEW(검토중), APPROVAL(승인중), APPROVED(승인완료), REJECTED(반려), CANCELLED(취소). 원본 업무 상태를 자동 조회한 스냅샷. | `APPROVED` |
| 1024 | 승인자명 | `approver_name` | `varchar(50)` | N | N | - | N | - | N | N | Y | Y | 원본 승인 당시 승인자 표시명 스냅샷. | `홍길동` |
| 1025 | 승인일 | `approval_date` | `date` | N | N | - | N | - | N | N | N | Y | 원본 승인 당시 화면 표시용 승인일 스냅샷. 정확한 서명 시각은 원본 기록에서 조회. | `2024-02-20` |
| 1026 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 1027 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 작성자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1028 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각 (UTC) | `2026-08-26T00:00:00Z` |
| 1029 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 항목 수정자 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1030 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각 | `2026-09-01T00:00:00Z` |
| 1031 | 프로젝트 활동 ID | `project_activity_id` | `uuid` | N | Y | `project_activity.project_activity_id` | Y | - | N | Y | N | Y | 해당 VSR과 같은 프로젝트의 선택된 수행 활동. | `00000000-0000-0000-0000-000000000001` |
| 1032 | 산출물 개정 ID | `document_revision_id` | `uuid` | N | Y | `deliverable_revision.document_revision_id` | N | - | N | Y | N | Y | 산출물 문서가 생성된 경우 참조하는 개정. IQ/OQ/PQ는 document_type=RECORD, 그 외 활동은 STAGE_DELIVERABLE 문서의 개정이며 문서의 project_activity_id가 이 행과 같아야 한다. 업무 항목 승인만 있는 단계에서는 NULL 가능. | `00000000-0000-0000-0000-000000000001` |
| 1033 | 원본 개정 참조 목록 | `source_revision_refs` | `jsonb` | N | N | - | Y | `'[]'::jsonb` | N | N | N | Y | 집계 근거인 정확한 업무 개정 목록: [{table_name, record_id, version}]. table_name은 실제 테이블명이며 IQ/OQ/PQ 결과는 iq_execution / oq_execution / pq_execution의 execution_id, FDS/DDS는 fds_spec.fds_id / dds_spec.dds_id 개정 PK 사용. 미승인 단계는 빈 배열. | `[]` |
| 1034 | 원본 요약 스냅샷 | `source_snapshot` | `jsonb` | N | N | - | Y | `'{}'::jsonb` | N | N | Y | Y | 집계 당시 승인 표의 columns / rows와 승인정보. 원본 개정 참조와 함께 표시값을 고정하며 미승인 단계는 빈 객체. | `{}` |
| 1035 | 활동 원본 기준값 | `source_fingerprint` | `varchar(64)` | N | N | - | N | - | N | N | N | Y | 해당 단계의 원본 참조와 스냅샷을 해시한 값. 승인 원본이 없으면 NULL. | - |
| 1036 | 활동 표시 순서 | `sort_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 프로젝트의 선택 활동 순서. | `1` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_vsr_item_1` | UNIQUE | `vsr_id, project_activity_id` | UNIQUE(vsr_id, project_activity_id) |
| `rule_vsr_item_1` | 업무 검증 | `vsr_id, project_activity_id` | activity_code와 project_activity의 활동 코드는 일치해야 한다 |
| `rule_vsr_item_2` | 업무 검증 | `project_activity_id, document_revision_id` | project_activity_id / document_revision_id / source_revision_refs는 같은 프로젝트를 가리켜야 한다. 참조 원본의 존재·유형·개정과 승인 여부를 검증한다. |
| `rule_vsr_item_3` | 업무 검증 | `item_status` | item_status = APPROVED이면 source_revision_refs가 비어 있지 않아야 하며 승인 시점의 source_snapshot과 표시값을 보존한다. |
| `rule_vsr_item_4` | 업무 검증 | - | 일탈 표시값은 해당 활동의 일탈 기록에서 집계한다. |
| `rule_vsr_item_5` | 업무 검증 | - | 상위 VSR 승인 후 상세행은 수정하지 않는다. 새 집계는 새 VSR 개정의 상세행으로 기록한다. |
| `ck_vsr_item_status` | CHECK | `item_status` | CHECK (item_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `rule_vsr_item_6` | 업무 검증 | `document_revision_id, project_activity_id` | document_revision_id의 deliverable_document.project_activity_id는 이 행의 project_activity_id와 같아야 하며, IQ/OQ/PQ 활동은 document_type=RECORD, 그 외 활동은 STAGE_DELIVERABLE 문서의 개정만 참조한다. |

#### 업무 규칙

source_revision_refs는 실제 테이블명·개정 PK·버전의 다형 참조 목록으로 물리 FK가 아니다. deliverable_revision.source_refs와 동일한 객체 구조를 사용한다. 문서 파일 개정과 업무 확인 상태를 같은 것으로 취급하지 않는다.

[↑ 맨 위로](#top)

---

## Workflow

<a id="table-workflow_instance"></a>
### 63. Workflow 인스턴스 (`workflow_instance`)

| 항목 | 정의 |
|---|---|
| 설명 | 문서별 검토·승인 Workflow 진행 정보 관리 |
| Primary Key | `workflow_instance_id` |
| 주요 참조(FK) | `requested_by, created_by, updated_by, project_id, workflow_config_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1037 | Workflow 인스턴스 ID | `workflow_instance_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 문서별 검토·승인 Workflow 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1038 | 대상 테이블명 | `target_table_name` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 검토·승인 대상 테이블명. approval_scope별 허용 테이블(업무 규칙의 표)만 허용한다. | `fds_spec` |
| 1039 | 대상 레코드 ID | `target_record_id` | `uuid` | N | N | - | Y | - | N | N | N | Y | 대상 테이블 행 PK. 다형 참조이므로 실제 FK가 아니며 대상 존재·프로젝트·버전을 함께 검증한다. | `00000000-0000-0000-0000-000000000001` |
| 1040 | 대상 문서 버전 | `target_version` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 승인 대상의 표시 버전 또는 개정번호. 인벤토리는 system_asset.revision_number, 종료 요청은 CLOSE-{request_version}에 대응 | `v1.0` |
| 1041 | 상신자 ID | `requested_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 문서를 검토·승인 절차에 상신한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 1042 | 상신 시각 | `requested_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 문서가 검토·승인 절차에 상신된 시각 | `2026-08-31T15:00:00Z` |
| 1043 | Workflow 상태 | `workflow_status` | `varchar(20)` | N | N | - | Y | `'IN_PROGRESS'` | N | N | N | Y | 전체 Workflow 상태. IN_PROGRESS, APPROVED, REJECTED, CANCELLED. 인스턴스는 상신 시점에 IN_PROGRESS로 생성하며 작성중(DRAFT) 상태를 두지 않는다 | `IN_PROGRESS` |
| 1044 | 현재 단계 순서 | `current_step_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 현재 처리 중인 검토·승인 단계 순서. 상신 시 최초 비삭제 단계의 step_order를 저장하며 1로 고정하지 않는다 | `1` |
| 1045 | 완료 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 최종 승인·반려 또는 취소로 Workflow가 종료된 시각 | `2026-08-31T17:00:00Z` |
| 1046 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각(UTC) | `2026-08-31T15:00:00Z` |
| 1047 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | Workflow 레코드 생성자 | `00000000-0000-0000-0000-000000000001` |
| 1048 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각(UTC) | `2026-08-31T16:00:00Z` |
| 1049 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | Workflow 레코드 최종 수정자 | `00000000-0000-0000-0000-000000000001` |
| 1050 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각 | `2026-09-01T00:00:00Z` |
| 1051 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | N | - | N | Y | N | Y | 프로젝트 업무에 대한 결재이면 필수. 인벤토리 등 프로젝트 외 결재는 NULL | `00000000-0000-0000-0000-000000000001` |
| 1052 | 승인 구분 | `approval_scope` | `varchar(30)` | N | N | - | Y | - | N | N | N | Y | ITEM/PROTOCOL/RESULT/DOCUMENT/INVENTORY/CLOSURE/DISPOSAL/DEVIATION_ACTION/DEVIATION_COMPLETION/DEVIATION_CLOSE | `DOCUMENT` |
| 1053 | 적용 결재선 설정 ID | `workflow_config_id` | `uuid` | N | Y | `project_workflow_config.config_id` | N | - | N | Y | N | Y | 상신 때 사용한 프로젝트 결재선 설정. 인벤토리 자체 경로 등은 NULL | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_workflow_instance_1` | UNIQUE | `target_table_name, target_record_id, target_version, approval_scope, workflow_status` | UNIQUE (target_table_name, target_record_id, target_version, approval_scope) WHERE workflow_status = 'IN_PROGRESS' |
| `ck_workflow_instance_2` | CHECK | `workflow_status` | CHECK (workflow_status IN ('IN_PROGRESS','APPROVED','REJECTED','CANCELLED')) |
| `ck_workflow_instance_scope` | CHECK | `approval_scope` | CHECK (approval_scope IN ('ITEM','PROTOCOL','RESULT','DOCUMENT','INVENTORY','CLOSURE','DISPOSAL','DEVIATION_ACTION','DEVIATION_COMPLETION','DEVIATION_CLOSE')) |
| `rule_workflow_instance_3` | 업무 검증 | `approval_scope, target_table_name, target_version` | approval_scope와 target_table_name·target_version 형식은 업무 규칙의 범위별 대상 표와 일치해야 한다. |

#### 업무 규칙

상신할 때 설정의 단계·모드·주/대체 담당자를 workflow_step 및 workflow_step_assignee로 복사한다. 이후 기본 설정 변경이 이미 진행 중인 결재선을 바꾸지 않는다. 작성자·검토자·승인자와 대체자는 서로 다른 활성 계정으로 지정하고, 인벤토리도 작성·검토·승인자가 서로 다른지 검사한다.

approval_scope별 대상:

| approval_scope | target_table_name | target_version 형식 |
|---|---|---|
| ITEM | vp_plan, qia_module_item, vendor_audit, requirement, fds_spec, dds_spec, dq_item, fra_item, vsr_assessment | 대상 개정의 version |
| PROTOCOL | iq_item, oq_item, pq_item | 대상 시험 개정의 version |
| RESULT | iq_execution, oq_execution, pq_execution | {attempt_no}-{record_revision} |
| DOCUMENT | deliverable_revision | 대상 문서 개정의 version |
| INVENTORY | system_asset | system_asset.revision_number |
| CLOSURE | project_closure_request | CLOSE-{request_version} |
| DISPOSAL | vp_plan, qia_module_item, vendor_audit, requirement, fds_spec, dds_spec, dq_item, fra_item, iq_item, oq_item, pq_item | 폐기 대상 개정의 version |
| DEVIATION_ACTION | deviation_action_round | ACTION-{round_number}-{revision_number} |
| DEVIATION_COMPLETION | deviation_completion_revision (closure_kind=COMPLETION) | COMPLETE-{조치 회차}-{revision_number} |
| DEVIATION_CLOSE | deviation_completion_revision (closure_kind=CLOSE) | CLOSE-{조치 회차}-{revision_number} |

system_asset의 폐기와 결재선 적용(CONFIG_APPLY)은 Workflow 없이 해당 테이블의 전자서명으로 처리한다.

Workflow가 REJECTED 또는 CANCELLED로 종료되면 같은 트랜잭션에서 대상 개정의 승인 상태를 같은 값(REJECTED/CANCELLED)으로 전환한다. 처리하지 않은 단계와 담당 배정(PENDING·IN_PROGRESS)은 같은 트랜잭션에서 SKIPPED로 종결한다. 폐기 결재(DISPOSAL)가 반려·취소되면 대상의 승인 상태는 바꾸지 않고 lifecycle_status를 ACTIVE로(IQ/OQ/PQ 시험 항목은 is_disposed=FALSE로) 유지한다. 종료 요청(CLOSURE)은 project_closure_request.status를 같은 값으로 전환한다. 일탈 조치(DEVIATION_ACTION)는 deviation_action_round.approval_status에, 일탈 완료보고(DEVIATION_COMPLETION)·미수행 종료(DEVIATION_CLOSE)는 deviation_completion_revision.approval_status에 위 일반 규칙을 적용한다. 두 종결 결재가 반려·취소되어도 deviation_status는 직전 상태(COMPLETION_PENDING 또는 RERUN_ALLOWED)를 유지하고 deviation의 서명·승인자 컬럼은 채우지 않는다. 앞 단계 항목의 새 개정이 승인되어 결재 중인 뒷단계 항목을 시스템이 자동으로 회수할 때는 approval_action을 만들지 않고 Workflow를 CANCELLED로 종료하며, 감사기록에 SYSTEM_PROCESS·CANCEL과 원인(앞 단계 개정)을 남긴다.

하나의 시험 항목이라도 PROTOCOL 승인과 수행 RESULT 승인을 분리한다. 승인 범위·대상 테이블·PK·버전을 함께 식별한다. 작성자는 requested_by 및 SUBMIT 처리 이력으로 기록한다.

DEVIATION_ACTION은 deviation_action_round의 PK와 ACTION-{round_number}-{revision_number}를 대상으로 한다. DEVIATION_COMPLETION과 DEVIATION_CLOSE는 deviation_completion_revision의 PK와 COMPLETE-·CLOSE- 버전을 대상으로 한다. 반려·취소된 조치·종결 보고를 수정하여 재상신할 때 새 개정과 Workflow를 생성한다.

[↑ 맨 위로](#top)

---

<a id="table-workflow_step"></a>
### 64. Workflow 단계 (`workflow_step`)

| 항목 | 정의 |
|---|---|
| 설명 | Workflow 내 단계별 처리 상태 및 담당자 관리 |
| Primary Key | `workflow_step_id` |
| 주요 참조(FK) | `workflow_instance_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1054 | Workflow 단계 ID | `workflow_step_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | Workflow 검토·승인 단계 고유 식별자. deleted_at IS NULL인 행에 (workflow_instance_id, step_order) 중복을 허용하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 1055 | Workflow 인스턴스 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | Y | - | N | Y | N | Y | 단계가 소속된 Workflow 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1056 | 단계 순서 | `step_order` | `integer` | N | N | - | Y | - | N | Y | N | Y | 동일 Workflow 내 검토·승인 처리 순서 | `1` |
| 1057 | 단계 유형 | `step_type` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | 처리 단계 유형. REVIEW 또는 APPROVE. SUBMIT/CANCEL은 단계 유형이 아닌 처리 이력의 action_type으로 기록한다 | `REVIEW` |
| 1058 | 단계명 | `step_name` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 화면에 표시할 검토·승인 단계명 | `품질 검토` |
| 1059 | 처리 모드 | `execution_mode` | `varchar(20)` | N | N | - | Y | `'SERIAL'` | N | N | N | Y | SERIAL=직렬, PARALLEL=병렬. 동일 단계의 여러 담당자 처리 순서 | `SERIAL` |
| 1060 | 단계 상태 | `step_status` | `varchar(20)` | N | N | - | Y | `'PENDING'` | N | Y | N | Y | 단계 상태. PENDING, IN_PROGRESS, APPROVED, REJECTED, SKIPPED | `PENDING` |
| 1061 | 처리 기한 | `due_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 해당 단계의 검토·승인 처리 예정 기한 | `2026-09-02T18:00:00Z` |
| 1062 | 처리 완료 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 해당 단계가 승인·반려 등으로 완료된 시각 | `2026-09-01T10:00:00Z` |
| 1063 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각(UTC) | `2026-08-31T15:00:00Z` |
| 1064 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | Workflow 단계 생성자 | `00000000-0000-0000-0000-000000000001` |
| 1065 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 최종 수정 시각(UTC) | `2026-08-31T16:00:00Z` |
| 1066 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | Workflow 단계 최종 수정자 | `00000000-0000-0000-0000-000000000001` |
| 1067 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 소프트 삭제 시각 | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_workflow_step_1` | UNIQUE | `workflow_instance_id, step_order, deleted_at` | UNIQUE (workflow_instance_id, step_order) WHERE deleted_at IS NULL |
| `ck_workflow_step_2` | CHECK | `execution_mode` | CHECK (execution_mode IN ('SERIAL','PARALLEL')) |
| `ck_workflow_step_3` | CHECK | `step_order` | CHECK (step_order >= 1) |
| `ck_workflow_step_type` | CHECK | `step_type` | CHECK (step_type IN ('REVIEW','APPROVE')) |
| `ck_workflow_step_status` | CHECK | `step_status` | CHECK (step_status IN ('PENDING','IN_PROGRESS','APPROVED','REJECTED','SKIPPED')) |

#### 업무 규칙

주 담당자·대체자 및 담당자 순서는 workflow_step_assignee에 저장한다. step_order는 단계 순서이며 execution_mode는 같은 단계 안의 담당자 처리 방식을 구분한다.

병렬 단계도 지정된 담당자들의 처리가 모두 완료되어야 다음 단계로 진행한다. 검토 단계는 REVIEW, 승인 단계는 APPROVE 처리 이력을 남긴다.

[↑ 맨 위로](#top)

---

<a id="table-workflow_step_assignee"></a>
### 65. 결재 단계 담당자 (`workflow_step_assignee`)

| 항목 | 정의 |
|---|---|
| 설명 | 검토·승인 단계의 복수 주 담당자와 대체 담당자 |
| Primary Key | `assignment_id` |
| 주요 참조(FK) | `workflow_step_id, assignee_id, substitute_user_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1068 | 담당 배정 ID | `assignment_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1069 | 결재 단계 ID | `workflow_step_id` | `uuid` | N | Y | `workflow_step.workflow_step_id` | Y | - | N | Y | N | Y | workflow_step.workflow_step_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1070 | 주 담당자 ID | `assignee_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1071 | 대체 담당자 ID | `substitute_user_id` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1072 | 담당자 순서 | `assignee_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 직렬 단계에서 처리할 순서 | `1` |
| 1073 | 처리 상태 | `assignment_status` | `varchar(20)` | N | N | - | Y | `'PENDING'` | N | N | N | Y | PENDING/IN_PROGRESS/APPROVED/REJECTED/SKIPPED | `PENDING` |
| 1074 | 처리 완료 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 처리 완료 시각 값 | `2026-09-01T00:00:00Z` |
| 1075 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 값 | `2026-09-01T00:00:00Z` |
| 1076 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1077 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 값 | `2026-09-01T00:00:00Z` |
| 1078 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_workflow_step_assignee_1` | UNIQUE | `workflow_step_id, assignee_order` | UNIQUE (workflow_step_id, assignee_order) |
| `uq_workflow_step_assignee_2` | UNIQUE | `workflow_step_id, assignee_id` | UNIQUE (workflow_step_id, assignee_id) |
| `ck_workflow_step_assignee_3` | CHECK | `assignee_order` | CHECK (assignee_order >= 1) |
| `rule_workflow_step_assignee_4` | 업무 검증 | - | 주 담당자와 대체 담당자는 같을 수 없다. |
| `ck_workflow_step_assignee_status` | CHECK | `assignment_status` | CHECK (assignment_status IN ('PENDING','IN_PROGRESS','APPROVED','REJECTED','SKIPPED')) |

#### 업무 규칙

실제 처리자는 approval_action.actor_id로 기록한다. 주 담당자 또는 권한이 있는 대체 담당자 중 한 명이 같은 배정을 처리한다.

직렬은 앞선 배정 완료 후, 병렬은 현재 단계의 미완료 배정이 처리 가능하다.

[↑ 맨 위로](#top)

---

<a id="table-approval_action"></a>
### 66. 승인 처리 이력 (`approval_action`)

| 항목 | 정의 |
|---|---|
| 설명 | 검토·승인·반려 등 단계별 실제 처리 이력 관리 |
| Primary Key | `approval_action_id` |
| 주요 참조(FK) | `workflow_step_id, workflow_step_assignee_id, actor_id, signature_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1079 | 승인 처리 이력 ID | `approval_action_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 검토·승인 처리 이력 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1080 | Workflow 단계 ID | `workflow_step_id` | `uuid` | N | Y | `workflow_step.workflow_step_id` | Y | - | N | Y | N | Y | 처리 이력이 귀속되는 Workflow 단계. SUBMIT은 최초 비삭제 단계, CANCEL은 진행 중인 현재 단계(시작 전이면 최초 단계), REVIEW/APPROVE/REJECT는 실제 처리 단계에 연결한다. 귀속 단계가 없으면 이력을 생성하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 1081 | 처리 담당 배정 ID | `workflow_step_assignee_id` | `uuid` | N | Y | `workflow_step_assignee.assignment_id` | N | - | N | Y | N | Y | REVIEW/APPROVE/REJECT 처리 배정. SUBMIT/CANCEL은 NULL | `00000000-0000-0000-0000-000000000001` |
| 1082 | 처리 유형 | `action_type` | `varchar(20)` | N | N | - | Y | - | N | Y | N | Y | 수행한 처리 유형. SUBMIT, REVIEW, APPROVE, REJECT, CANCEL | `APPROVE` |
| 1083 | 처리자 ID | `actor_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 실제 상신·검토·승인·반려·회수 처리를 수행한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 1084 | 처리 의견 | `action_comment` | `text` | N | N | - | N | - | N | N | N | Y | 검토·승인 처리 시 입력한 의견. CANCEL이면 취소 사유를 저장하며 필수 | `검토 결과 이상 없음` |
| 1085 | 반려 사유 | `rejection_reason` | `text` | N | N | - | N | - | N | N | N | Y | REJECT 처리 시 입력하는 반려 사유. REJECT에서 필수 | `증적 파일 보완 필요` |
| 1086 | 전자서명 ID | `signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | Y | - | N | Y | N | Y | 처리에 연결된 전자서명 기록. 모든 처리에 필수이며(rule_approval_action_3) signer_id는 actor_id와 같고 대상 테이블·레코드·버전은 Workflow 대상과 일치해야 한다. SUBMIT/REVIEW/APPROVE/REJECT/CANCEL의 서명 동작은 action_type과 같아야 한다. | `00000000-0000-0000-0000-000000000001` |
| 1087 | 처리 시각 | `acted_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | Y | N | Y | 상신·검토·승인·반려·회수가 실제 처리된 시각 | `2026-09-01T10:00:00Z` |
| 1088 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 레코드 생성 시각(UTC) | `2026-09-01T10:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_approval_action_1` | 업무 검증 | - | REVIEW/APPROVE/REJECT일 때 workflow_step_assignee_id는 필수이다. SUBMIT/CANCEL에서는 NULL이다. |
| `rule_approval_action_2` | 업무 검증 | - | 한 담당 배정에 유효한 REVIEW/APPROVE/REJECT 처리 이력은 한 건만 존재한다. |
| `rule_approval_action_3` | 업무 검증 | - | SUBMIT/REVIEW/APPROVE/REJECT/CANCEL은 전자서명이 필수이다. CANCEL(회수)은 해당 대상의 작성 권한자가 회수 사유(action_comment)와 본인 전자서명을 입력한다. 시스템 자동 회수는 이 이력을 만들지 않는다(workflow_instance 업무 규칙). |
| `uq_approval_assignee_action` | UNIQUE | `workflow_step_assignee_id, action_type` | UNIQUE (workflow_step_assignee_id) WHERE action_type IN ('REVIEW','APPROVE','REJECT') |
| `ck_approval_action_type` | CHECK | `action_type` | CHECK (action_type IN ('SUBMIT','REVIEW','APPROVE','REJECT','CANCEL')) |
| `ck_approval_action_reject_reason` | CHECK | `action_type, rejection_reason` | CHECK (action_type <> 'REJECT' OR (rejection_reason IS NOT NULL AND length(trim(rejection_reason)) > 0)) |
| `ck_approval_action_cancel_reason` | CHECK | `action_type, action_comment` | CHECK (action_type <> 'CANCEL' OR (action_comment IS NOT NULL AND length(trim(action_comment)) > 0)) |

#### 업무 규칙

담당 배정의 workflow_step_id와 이력의 workflow_step_id는 같아야 한다. REVIEW/APPROVE/REJECT의 실제 처리자는 주 담당자 또는 대체 담당자이고, SUBMIT·CANCEL의 처리자는 대상의 작성 권한자이며, 처리자는 전자서명 signer_id와 일치한다.

SUBMIT은 최초 단계, CANCEL은 현재 단계(시작 전이면 최초 단계)에 기록한다. 서명 대상 테이블·PK·버전 및 동작은 workflow_instance와 action_type에 일치해야 한다.

동일 배정의 반려를 승인으로 덮어쓰지 않는다. 재상신 시 대상의 새 개정 또는 새 요청과 새 Workflow를 생성하며, 종료된 Workflow를 다시 쓰지 않는다. 처리 대상 단계와 배정을 잠근 뒤 현재 진행 상태·미처리 여부·대체자 자격을 다시 검사하고 서명·처리 이력·단계 및 전체 상태 전환을 원자적으로 저장한다.

[↑ 맨 위로](#top)

---

<a id="table-project_workflow_config"></a>
### 67. 프로젝트 결재선 설정 (`project_workflow_config`)

| 항목 | 정의 |
|---|---|
| 설명 | 프로젝트 기본 및 활동별 작성·검토·승인 결재선 설정 |
| Primary Key | `config_id` |
| 주요 참조(FK) | `project_id, project_activity_id, applied_signature_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1089 | 결재선 설정 ID | `config_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1090 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | validation_project.project_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1091 | 수행 활동 ID | `project_activity_id` | `uuid` | N | Y | `project_activity.project_activity_id` | N | - | N | Y | N | Y | 활동별 설정일 때 지정. 프로젝트 기본 설정은 NULL | `00000000-0000-0000-0000-000000000001` |
| 1092 | 설정 버전 | `config_version` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 적용 후 변경할 때 증가하는 설정판 | `1` |
| 1093 | 결재선 구성 | `route_definition` | `jsonb` | N | N | - | Y | - | N | N | N | Y | 작성자 단계(author_stage), 검토 단계 배열(review_stages), 승인 단계 배열(approval_stages). 각 단계에 순서·SERIAL/PARALLEL·주/대체 담당자 배열 저장 | - |
| 1094 | 적용 여부 | `is_applied` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 현재 적용 중인 설정 여부. 새 설정 적용 시 이전 행은 FALSE로 전환하고 이전 적용 서명·시각·원문은 보존한다. | `FALSE` |
| 1095 | 적용 서명 ID | `applied_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | electronic_signature.signature_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1096 | 적용 시각 | `applied_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 적용 시각 값 | `2026-09-01T00:00:00Z` |
| 1097 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 값 | `2026-09-01T00:00:00Z` |
| 1098 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1099 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 값 | `2026-09-01T00:00:00Z` |
| 1100 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_project_workflow_config_1` | 업무 검증 | - | 활동별 설정의 project_activity_id는 동일 project_id에 속해야 한다. |
| `rule_project_workflow_config_2` | 업무 검증 | `project_id, project_activity_id, config_version` | 프로젝트 기본 설정은 (project_id, config_version), 활동별 설정은 (project_activity_id, config_version)가 유일하다. 동일 프로젝트/활동의 현재 적용 설정은 각각 최대 한 건이다. |
| `rule_project_workflow_config_3` | 업무 검증 | `is_applied` | is_applied=TRUE일 때 applied_signature_id와 applied_at은 필수이다. |
| `uq_workflow_config_project_version` | UNIQUE | `project_id, config_version, project_activity_id` | UNIQUE (project_id, config_version) WHERE project_activity_id IS NULL |
| `uq_workflow_config_activity_version` | UNIQUE | `project_activity_id, config_version` | UNIQUE (project_activity_id, config_version) WHERE project_activity_id IS NOT NULL |
| `uq_workflow_config_project_applied` | UNIQUE | `project_id, project_activity_id, is_applied` | UNIQUE (project_id) WHERE project_activity_id IS NULL AND is_applied=TRUE |
| `uq_workflow_config_activity_applied` | UNIQUE | `project_activity_id, is_applied` | UNIQUE (project_activity_id) WHERE project_activity_id IS NOT NULL AND is_applied=TRUE |

#### 업무 규칙

활동별 결재선이 있으면 사용하고 없으면 프로젝트 기본 결재선을 사용한다. RTM에 대한 수행 단계 설정은 만들지 않는다.

route_definition의 단계는 {step_order, execution_mode, assignees:[{user_id, substitute_user_id, assignee_order}]} 구조다. JSON 내부 사용자 식별자는 물리 FK가 아니므로 저장 시 존재·권한·중복을 검사한다. 작성자·검토자·승인자·대체 담당자는 프로젝트 권한이 있는 서로 다른 활성 개인 계정이어야 한다.

작성자 단계는 작성자 후보 지정이다. 실제 상신자는 workflow_instance.requested_by로 기록한다. 실행 결재는 workflow_step 및 workflow_step_assignee에 복사한다.

적용 설정 전환은 프로젝트를 잠그고 수행한다. 이전 is_applied 해제와 새 설정 적용은 같은 트랜잭션으로 저장한다. is_applied는 관리 상태로서 원래 CONFIG_APPLY 서명 원문에 포함하지 않는다. 이미 적용한 route_definition·config_version·서명·적용 시각은 변경하지 않으며, 활동별 설정은 같은 프로젝트의 project_activity를 참조해야 한다.

[↑ 맨 위로](#top)

---

## Traceability

<a id="table-traceability_link"></a>
### 68. 공통 추적 관계 (`traceability_link`)

| 항목 | 정의 |
|---|---|
| 설명 | 화면에서 선택한 URS·설계 문서·DQ·FRA·시험 항목 간 연결과 대시보드 RTM의 원본 관계 관리 |
| Primary Key | `traceability_link_id` |
| 주요 참조(FK) | `project_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1101 | 추적 관계 ID | `traceability_link_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | URS, FDS, DDS, DQ, FRA, IQ, OQ, PQ 항목 간 추적 관계 고유 식별자. 삭제되지 않은 데이터는 (project_id, source_entity_type, source_entity_id, target_entity_type, target_entity_id, link_type) 조합의 중복을 허용하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 1102 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 추적 관계가 속한 프로젝트 ID | `00000000-0000-0000-0000-000000000001` |
| 1103 | 출발 엔터티 유형 | `source_entity_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 연결 대상 유형: REQUIREMENT, FDS_SPEC, DDS_SPEC, DQ_ITEM, FRA_ITEM, IQ_ITEM, OQ_ITEM, PQ_ITEM. 각 유형의 특정 개정 행 PK를 연결한다. | `REQUIREMENT` |
| 1104 | 출발 엔터티 ID | `source_entity_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | 대상 유형에 해당하는 테이블의 특정 개정 행 PK. 물리 FK가 아닌 다형 참조; 논리 key나 표시 번호로 대체하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 1105 | 연결 엔터티 유형 | `target_entity_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 연결 대상 유형: REQUIREMENT, FDS_SPEC, DDS_SPEC, DQ_ITEM, FRA_ITEM, IQ_ITEM, OQ_ITEM, PQ_ITEM. 각 유형의 특정 개정 행 PK를 연결한다. | `OQ_ITEM` |
| 1106 | 연결 엔터티 ID | `target_entity_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | 대상 유형에 해당하는 테이블의 특정 개정 행 PK. 물리 FK가 아닌 다형 참조; 논리 key나 표시 번호로 대체하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 1107 | 관계 유형 | `link_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | IMPLEMENTED_BY, ASSESSED_BY, VERIFIED_BY, MITIGATED_BY | `VERIFIED_BY` |
| 1108 | 연결 근거 | `link_reason` | `text` | N | N | - | N | - | N | N | N | Y | 두 산출물 항목을 연결한 업무적 근거 | `URS 요구사항을 IQ 시험으로 검증` |
| 1109 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 추적 관계 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 1110 | 작성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 추적 관계를 생성한 사용자 ID | `00000000-0000-0000-0000-000000000001` |
| 1111 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 추적 관계 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 1112 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 추적 관계를 최종 수정한 사용자 ID | `00000000-0000-0000-0000-000000000001` |
| 1113 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 추적 관계 소프트 삭제 시각 | `2026-09-02T10:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_traceability_link_1` | UNIQUE | `project_id, source_entity_type, source_entity_id, target_entity_type, target_entity_id, link_type` | UNIQUE(project_id, source_entity_type, source_entity_id, target_entity_type, target_entity_id, link_type) WHERE deleted_at IS NULL |
| `rule_traceability_link_2` | 업무 검증 | - | 연결 양 끝은 동일 프로젝트에 속하고 등록된 대상 유형 및 실제 개정 행으로 존재해야 한다. |
| `rule_traceability_link_3` | 업무 검증 | - | REQUIREMENT → IQ_ITEM / OQ_ITEM / PQ_ITEM의 VERIFIED_BY는 하나의 시험에 복수 URS를 연결하는 화면 관계다. |
| `rule_traceability_link_4` | 업무 검증 | - | FDS_SPEC / DDS_SPEC는 fds_spec.fds_id / dds_spec.dds_id를 의미한다. |
| `rule_traceability_link_5` | 업무 검증 | - | 대시보드 RTM은 연결 관계와 현재 유효한 원본·수행 상태를 조회한다. RTM 전용 문서·시험·승인 상태를 추가로 생성하지 않는다. |
| `rule_traceability_link_6` | 업무 검증 | - | 연결을 개정할 때 과거 승인 대상의 원본 관계를 삭제·덮어쓰지 않는다. 새 개정에 새 관계를 만들고 과거 링크를 보존한다. |
| `ck_traceability_link_source_type` | CHECK | `source_entity_type` | CHECK (source_entity_type IN ('REQUIREMENT','FDS_SPEC','DDS_SPEC','DQ_ITEM','FRA_ITEM','IQ_ITEM','OQ_ITEM','PQ_ITEM')) |
| `ck_traceability_link_target_type` | CHECK | `target_entity_type` | CHECK (target_entity_type IN ('REQUIREMENT','FDS_SPEC','DDS_SPEC','DQ_ITEM','FRA_ITEM','IQ_ITEM','OQ_ITEM','PQ_ITEM')) |
| `ck_traceability_link_type` | CHECK | `link_type` | CHECK (link_type IN ('IMPLEMENTED_BY','ASSESSED_BY','VERIFIED_BY','MITIGATED_BY')) |

#### 업무 규칙

커버리지는 URS와 시험의 연결 여부로 집계하며 시험 PASS 또는 승인완료 비율과 구분한다. FDS·DDS 문서의 직접 URS 연결은 파일 승인 화면의 선택 관계에 한해 저장한다.

[↑ 맨 위로](#top)

---

## Deviation

<a id="table-deviation"></a>
### 69. 일탈 관리 (`deviation`)

| 항목 | 정의 |
|---|---|
| 설명 | 시험 FAIL에 따른 사유·즉시 조치, 재수행, 시정·예방 조치, 완료보고 및 종료 처리 관리 |
| Primary Key | `deviation_id` |
| 주요 참조(FK) | `project_id, approved_by, created_by, updated_by, action_workflow_id, action_signature_id, completion_signature_id, closure_signature_id, current_action_round_id, current_completion_revision_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1114 | 일탈 ID | `deviation_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 일탈 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1115 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 일탈이 발생한 Validation 프로젝트 | `00000000-0000-0000-0000-000000000001` |
| 1116 | 발생 대상 유형 | `source_entity_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 실패한 원본 수행의 종류: IQ_EXECUTION, OQ_EXECUTION, PQ_EXECUTION. | `OQ_EXECUTION` |
| 1117 | 발생 대상 ID | `source_entity_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | 해당 수행 테이블의 execution_id. 특정 회차·정정 결과를 가리키는 다형 참조이며 물리 FK가 아님. | `00000000-0000-0000-0000-000000000001` |
| 1118 | 일탈 번호 | `deviation_no` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 프로젝트 내 일탈 관리 번호. 단계별로 {단계}-DEV-{순번} 형식으로 발급한다(예: IQ-DEV-001) | `IQ-DEV-001` |
| 1119 | 일탈 제목 | `title` | `varchar(200)` | N | N | - | N | - | N | N | N | Y | 시험 항목명과 일탈 번호를 이용한 보고서 표시 제목. 별도 필수 입력값이 아님. | `예상 결과 불일치` |
| 1120 | 일탈 사유 | `description` | `text` | N | N | - | Y | - | N | N | N | Y | 현재 조치 개정의 일탈 사유 표시 요약. 원본 실패 사유는 source_entity_id의 수행 기록에서 조회한다. | `OQ 수행 중 예상 결과와 실제 결과 불일치` |
| 1121 | 일탈 상태 | `deviation_status` | `varchar(30)` | N | N | - | Y | `'ACTION_PENDING'` | N | Y | N | Y | ACTION_PENDING(사유·조치 승인 대기), RERUN_ALLOWED(재수행 가능), COMPLETION_PENDING(완료보고 대기), CLOSED(종료). | `ACTION_PENDING` |
| 1122 | 승인 시각 | `approved_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 완료보고 승인 또는 사유를 입력한 종료 처리의 최종 서명 시각. | `2026-09-03T17:00:00Z` |
| 1123 | 승인자 ID | `approved_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | 완료보고 승인 또는 종료 처리의 최종 서명 사용자. | `00000000-0000-0000-0000-000000000001` |
| 1124 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 일탈 생성 시각(UTC) | `2026-09-01T10:00:00Z` |
| 1125 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 일탈 등록 사용자 | `00000000-0000-0000-0000-000000000001` |
| 1126 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 일탈 최종 수정 시각(UTC) | `2026-09-01T10:00:00Z` |
| 1127 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 일탈 최종 수정 사용자 | `00000000-0000-0000-0000-000000000001` |
| 1128 | 삭제시각 | `deleted_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 일탈 소프트 삭제 시각 | `2026-09-02T10:00:00Z` |
| 1129 | 즉시 조치 | `immediate_action` | `text` | N | N | - | Y | - | N | N | N | Y | 현재 조치 개정의 즉시 조치 표시 요약. 회차별 승인 원문은 deviation_action_round에 보존한다. | - |
| 1130 | 사유·조치 승인 상태 | `action_approval_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | 현재 조치 개정의 승인 상태 요약. DRAFT / REVIEW / APPROVAL / APPROVED / REJECTED / CANCELLED. 독립 편집하지 않는다. | `DRAFT` |
| 1131 | 사유·조치 승인 워크플로우 | `action_workflow_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | current_action_round_id의 workflow_instance_id에서 동기화한 현재 승인 절차. 이전 회차는 deviation_action_round에서 조회하며 독립 편집하지 않는다. | `00000000-0000-0000-0000-000000000001` |
| 1132 | 사유·조치 최종 서명 | `action_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 현재 조치 회차의 signature_id에서 동기화한 최종 승인 서명. 과거 서명은 회차별로 보존한다. | `00000000-0000-0000-0000-000000000001` |
| 1133 | 최근 재수행 ID | `rerun_execution_id` | `uuid` | N | N | - | N | - | N | N | N | Y | 최근 재수행의 유효한 결과 개정 PK. 회차의 최초 재수행과 같은 논리 시험·attempt_no에 속해야 한다. 재수행의 최초 수행 행이 중단(ABORTED)되면 연결을 해제하고, 결과 정정이 RECORDED로 확정되면 정정 행으로 갱신하되, 일탈이 종료(CLOSED)된 뒤에는 갱신하지 않는다. 작성 중 정정의 취소는 영향을 주지 않는다. source_entity_type으로 테이블을 식별한다. | `00000000-0000-0000-0000-000000000001` |
| 1134 | 시정·예방 조치 | `corrective_action` | `text` | N | N | - | N | - | N | N | N | Y | 승인된 완료보고 개정(deviation_completion_revision)에서 동기화한 시정·예방 조치. 작성·수정은 개정 테이블에서 하며 독립 편집하지 않는다. | - |
| 1135 | 완료 보고 | `completion_report` | `text` | N | N | - | N | - | N | N | N | Y | 승인된 완료보고 개정에서 동기화한 완료 보고. 작성·수정은 개정 테이블에서 하며 독립 편집하지 않는다. | - |
| 1136 | 완료보고 승인 서명 | `completion_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 승인된 완료보고 개정의 최종 승인 서명(signature_id)에서 동기화. | `00000000-0000-0000-0000-000000000001` |
| 1137 | 종료 처리 사유 | `closure_reason` | `text` | N | N | - | N | - | N | N | N | Y | 승인된 미수행 종료 개정(closure_kind=CLOSE)에서 동기화한 종료 사유. 작성·수정은 개정 테이블에서 하며 독립 편집하지 않는다. | - |
| 1138 | 종료 처리 서명 | `closure_signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 승인된 미수행 종료 개정의 최종 승인 서명에서 동기화. 완료보고 승인과 구분. | `00000000-0000-0000-0000-000000000001` |
| 1139 | 현재 일탈 조치 개정 | `current_action_round_id` | `uuid` | N | Y | `deviation_action_round.action_round_id` | N | - | N | Y | N | Y | 이 일탈의 마지막 조치 회차에서 최신 원문 개정. 최초 실패와 첫 조치 초안을 생성하는 트랜잭션 종료 시 필수 | - |
| 1140 | 현재 종결 보고 개정 | `current_completion_revision_id` | `uuid` | N | Y | `deviation_completion_revision.completion_revision_id` | N | - | N | Y | N | Y | 이 일탈의 최신 종결 보고 개정(is_current_revision=TRUE). 종결 보고를 작성하기 전에는 NULL | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_deviation_1` | UNIQUE | `project_id, deviation_no` | UNIQUE(project_id, deviation_no) |
| `uq_deviation_source` | UNIQUE | `source_entity_type, source_entity_id` | UNIQUE (source_entity_type, source_entity_id) WHERE deleted_at IS NULL |
| `rule_deviation_8` | 업무 검증 | `source_entity_type, source_entity_id, deviation_status` | 같은 논리 시험(item_key)에 종료되지 않은(deviation_status<>'CLOSED') deviation은 최대 1건이다. 생성 시 논리 시험 단위로 잠근 뒤 검사한다. |
| `ck_deviation_action_approval_status` | CHECK | `action_approval_status` | CHECK (action_approval_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `rule_deviation_1` | 업무 검증 | `project_id, source_entity_id, rerun_execution_id` | source_entity_id 및 rerun_execution_id는 동일 프로젝트·동일 논리 시험에 속해야 한다 |
| `rule_deviation_2` | 업무 검증 | - | RERUN_ALLOWED 전환에는 사유·조치 APPROVED와 action_signature_id가 필요하다. |
| `rule_deviation_3` | 업무 검증 | `source_entity_id, rerun_execution_id, current_action_round_id` | 일탈 원본 source_entity_id는 최초 실패 기록을 유지한다. 승인된 조치에 따른 재수행이 FAIL이면 새 일탈을 만들지 않고 deviation.rerun_execution_id에 그 재수행의 유효 결과 개정을 기록하며, 다음 round_number의 deviation_action_round(failed_execution_id = 그 재수행 execution_id)를 생성하고 current_action_round_id를 새 회차로 갱신한다. |
| `rule_deviation_4` | 업무 검증 | `corrective_action, completion_report, completion_signature_id` | COMPLETION_PENDING 이후 완료보고 개정(closure_kind=COMPLETION)의 최종 승인으로 종료하며, 승인본에서 동기화한 corrective_action / completion_report / completion_signature_id가 필수. 완료보고 승인 직전 최근 재수행의 유효 결과가 PASS이고 결과 등록(execution_status=RECORDED, 결과 전자서명 완료)이 끝났는지 검사한다. 결과 결재는 일탈 종료 뒤에 진행한다(각 수행 테이블의 rule_*_execution_5). |
| `rule_deviation_5` | 업무 검증 | `closure_reason, closure_signature_id` | 재수행 없이 종료할 때 RERUN_ALLOWED 상태이고 현재 조치 회차에 연결된 재수행(rerun_execution_id)이 없어야 하며, 미수행 종료 개정(closure_kind=CLOSE)의 최종 승인으로 종료하고 승인본에서 동기화한 closure_reason / closure_signature_id가 필수. 두 종료 경로는 구분하고 과거 서명·결과는 삭제하지 않는다. |
| `rule_deviation_6` | 업무 검증 | `approved_by, completion_signature_id, closure_signature_id` | CLOSED이면 completion_signature_id / closure_signature_id 중 정확히 하나와 approved_by / approved_at이 필수이며, 최종 서명자·서명 시각과 일치해야 한다. |
| `rule_deviation_7` | 업무 검증 | - | 재수행 판정은 rerun_execution_id의 qualification_result에서 조회한다. 원본 실패 사유·즉시 조치는 수행 기록에서 당시 값을 재현할 수 있다. |
| `rule_deviation_9` | 업무 검증 | `deviation_status` | deviation_status는 다음 전이만 허용한다. ACTION_PENDING→RERUN_ALLOWED: 현재 조치 회차 최종 승인. RERUN_ALLOWED→ACTION_PENDING: 재수행 결과 FAIL 등록(다음 조치 회차 생성과 같은 트랜잭션). RERUN_ALLOWED→COMPLETION_PENDING: 재수행 결과 PASS 등록. RERUN_ALLOWED→CLOSED: 재수행 없이 종료 승인(rule_deviation_5). COMPLETION_PENDING→CLOSED: 완료보고 승인(rule_deviation_4). COMPLETION_PENDING→ACTION_PENDING: 완료보고 결재가 진행 중이 아닐 때 재수행 결과를 FAIL로 정정(다음 조치 회차 생성과 같은 트랜잭션). 재수행 중단(최초 수행 행 ABORTED)은 상태를 바꾸지 않으며(RERUN_ALLOWED 유지), 작성 중인 결과 정정의 취소도 상태를 바꾸지 않는다. CLOSED 이후와 그 외 전이는 허용하지 않는다. |
| `rule_deviation_10` | 업무 검증 | `corrective_action, completion_report, closure_reason, current_completion_revision_id` | 완료보고·미수행 종료 원문은 deviation_completion_revision에서 작성·개정하며 이 테이블의 해당 컬럼은 승인본에서 동기화한 요약으로 직접 편집하지 않는다. 반려·취소 후 수정은 새 종결 보고 개정으로 처리한다. |
| `ck_deviation_source_type` | CHECK | `source_entity_type` | CHECK (source_entity_type IN ('IQ_EXECUTION','OQ_EXECUTION','PQ_EXECUTION')) |
| `ck_deviation_status` | CHECK | `deviation_status` | CHECK (deviation_status IN ('ACTION_PENDING','RERUN_ALLOWED','COMPLETION_PENDING','CLOSED')) |

#### 업무 규칙

종결 처리자·시각은 최종 전자서명 값과 일치시킨다.

최초 FAIL 등록과 첫 조치 회차 생성은 한 트랜잭션으로 처리한다. current_action_round_id는 이 일탈에 속하며 마지막 round_number의 is_current_revision=TRUE인 행이어야 한다. 현재 사유·조치·승인 상태·Workflow·서명은 해당 행에서 동기화하고 과거 원문은 회차 행에서 조회한다. 최근 재수행이 FAIL이면 기존 일탈을 유지하면서 다음 조치 회차를 생성하고 deviation_status를 ACTION_PENDING으로 되돌린다. 재수행이 PASS이면 COMPLETION_PENDING으로 전환한다.

완료보고·미수행 종료의 결재와 서명은 deviation_completion_revision의 PK를 대상으로 하며 전자서명의 버전 규칙을 따른다. signed_payload에는 기준 조치 회차, 최초 실패 PK, 최근 재수행의 정확한 결과 개정 PK, 완료보고 또는 종료 사유를 고정한다. 완료보고 종료에는 최근 재수행이 PASS이어야 한다. CLOSED 이후 사유·조치·완료보고·서명·결과 참조를 수정하지 않는다.

[↑ 맨 위로](#top)

---

<a id="table-deviation_action_round"></a>
### 70. 일탈 조치 회차 (`deviation_action_round`)

| 항목 | 정의 |
|---|---|
| 설명 | 실패 수행별 조치 원문 개정·승인과 허용된 재수행의 연결 |
| Primary Key | `action_round_id` |
| 주요 참조(FK) | `deviation_id, workflow_instance_id, signature_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 승인 원문 및 과거 연결 이력은 삭제하지 않는다. |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1141 | 일탈 조치 개정 ID | `action_round_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 하나의 조치 회차에서 작성한 특정 원문 개정 식별자 | - |
| 1142 | 일탈 ID | `deviation_id` | `uuid` | N | Y | `deviation.deviation_id` | Y | - | N | Y | N | Y | 일탈 원본 | - |
| 1143 | 조치 회차 | `round_number` | `integer` | N | N | - | Y | - | N | N | N | Y | 최초 실패는 1. 승인 후 재수행이 실패하면 다음 회차를 생성한다. | `1` |
| 1144 | 회차 내 원문 개정 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 같은 실패에 대한 반려 후 수정·재상신 시 증가한다. | `1` |
| 1145 | 회차 최신 개정 여부 | `is_current_revision` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 같은 일탈·조치 회차에서 최신 작성 개정은 한 건 | - |
| 1146 | 해당 회차 실패 수행 ID | `failed_execution_id` | `uuid` | N | N | - | Y | - | N | N | N | Y | deviation.source_entity_type에 해당하는 수행 PK. 첫 회차는 최초 실패, 다음 회차는 직전 회차의 실패한 재수행. 다형 참조이며 물리 FK 아님 | - |
| 1147 | 회차별 일탈 사유 | `description` | `text` | N | N | - | Y | - | N | N | N | Y | 해당 실패에 대한 승인 대상 사유 원문 | - |
| 1148 | 회차별 즉시 조치 | `immediate_action` | `text` | N | N | - | Y | - | N | N | N | Y | 해당 실패에 대해 수행한 조치 원문 | - |
| 1149 | 조치 승인 상태 | `approval_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT / REVIEW / APPROVAL / APPROVED / REJECTED / CANCELLED. REJECTED·CANCELLED는 이 원문 개정의 종결 상태 | - |
| 1150 | 조치 승인 절차 | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 action_round_id와 ACTION-{round_number}-{revision_number}를 대상으로 하는 DEVIATION_ACTION 결재 | - |
| 1151 | 조치 최종 승인 서명 | `signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 해당 조치 원문 개정의 최종 승인 서명 | - |
| 1152 | 승인으로 허용한 재수행 ID | `rerun_execution_id` | `uuid` | N | N | - | N | - | N | N | N | Y | 이 승인으로 시작한 재수행 PK. source_entity_type으로 테이블을 식별한다. 재수행하지 않고 종료하거나 재수행을 중단(ABORTED)해 연결을 해제한 경우 NULL | - |
| 1153 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 원문 개정 생성 시각 | - |
| 1154 | 작성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 조치 원문 작성자 | - |
| 1155 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 초안 편집 또는 관리 상태 변경 시각 | - |
| 1156 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 처리자 | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_deviation_action_revision` | UNIQUE | `deviation_id, round_number, revision_number` | UNIQUE (deviation_id, round_number, revision_number) |
| `uq_deviation_action_current` | UNIQUE | `deviation_id, round_number, is_current_revision` | UNIQUE (deviation_id, round_number) WHERE is_current_revision=TRUE |
| `uq_deviation_action_approved` | UNIQUE | `deviation_id, round_number, approval_status` | UNIQUE (deviation_id, round_number) WHERE approval_status='APPROVED' |
| `ck_deviation_action_sequence` | CHECK | `round_number, revision_number` | CHECK (round_number >= 1 AND revision_number >= 1) |
| `ck_deviation_action_status` | CHECK | `approval_status` | CHECK (approval_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_deviation_action_approval` | CHECK | `approval_status, workflow_instance_id, signature_id` | CHECK (approval_status <> 'APPROVED' OR (workflow_instance_id IS NOT NULL AND signature_id IS NOT NULL)) |
| `ck_deviation_action_rerun` | CHECK | `rerun_execution_id, approval_status` | CHECK (rerun_execution_id IS NULL OR approval_status='APPROVED') |
| `rule_deviation_action_chain` | 업무 검증 | `failed_execution_id, rerun_execution_id` | 실패·재수행은 일탈과 같은 프로젝트·단계·논리 시험에 속한다. 첫 실패는 일탈 source_entity_id, 다음 회차 실패는 직전 승인 회차의 재수행 또는 그 재수행과 동일 프로토콜·attempt_no에 속하는 정정 결과 개정이며 FAIL이어야 한다. 같은 회차의 개정은 failed_execution_id를 유지한다. |

#### 업무 규칙

상신 후 조치 원문을 잠근다. 반려·취소 후 내용을 바꿀 때는 같은 round_number의 새 revision_number와 PK를 생성하고 이전 행·Workflow·서명은 보존한다. 승인된 회차는 새 원문 개정을 만들지 않는다. 재수행 FAIL은 다음 round_number로 연결한다.

승인 Workflow와 서명은 deviation이 아닌 이 테이블의 정확한 action_round_id·ACTION-{round_number}-{revision_number}를 가리킨다. 사유·조치 원문과 failed_execution_id는 서명 원문에 포함한다. 승인 이후 조치 원문·실패 참조·승인 상태·최종 서명은 변경하지 않는다. 이후 최초 재수행 연결과 수정자·수정 시각 등 관리 메타데이터만 갱신할 수 있다. rerun_execution_id는 최초 연결 후 다른 회차로 덮어쓰지 않는다. 단, 연결된 재수행의 최초 수행 행(record_revision=1)이 ABORTED이면 연결을 해제(NULL)하고 새 재수행을 연결할 수 있으며(결과 정정 행의 취소는 연결에 영향을 주지 않는다), 해제 전 값과 중단된 수행 행은 Audit Trail과 해당 수행 테이블에 보존한다.

REVIEW·APPROVAL·APPROVED에는 workflow_instance_id가 필수이며 승인 Workflow의 대상·범위·버전, 최종 서명과 서명 원문은 이 조치 개정과 일치해야 한다.

재수행 생성은 일탈과 승인 회차를 잠그고 deviation_status=RERUN_ALLOWED·승인 상태·현재 회차·기존 재수행 부재·상신된 미수행 종료 개정 부재를 검사한 뒤 시험 수행 생성, 회차 연결, 상신 전(DRAFT) 미수행 종료 개정의 취소(CANCELLED), 일탈 요약 갱신을 한 트랜잭션으로 처리한다. 수행 정정은 새 수행 PK를 사용하되 원래 재수행 연결을 유지하고 동일 attempt_no의 record_revision으로 정정 계보를 조회한다. 다음 실패의 판단과 완료보고는 해당 시점의 유효한 결과 개정을 명시적으로 식별한다.

[↑ 맨 위로](#top)

---

<a id="table-deviation_completion_revision"></a>
### 71. 일탈 종결 보고 개정 (`deviation_completion_revision`)

| 항목 | 정의 |
|---|---|
| 설명 | 일탈 완료보고(시정·예방 조치, 완료 보고)와 재수행 없는 종료 사유의 원문 개정·승인 |
| Primary Key | `completion_revision_id` |
| 주요 참조(FK) | `deviation_id, action_round_id, workflow_instance_id, signature_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 상신·승인한 원문과 반려·취소된 개정은 삭제하지 않는다. |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1157 | 종결 보고 개정 ID | `completion_revision_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 종결 보고의 특정 원문 개정 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1158 | 일탈 ID | `deviation_id` | `uuid` | N | Y | `deviation.deviation_id` | Y | - | N | Y | N | Y | 종결 대상 일탈 | `00000000-0000-0000-0000-000000000001` |
| 1159 | 종결 구분 | `closure_kind` | `varchar(20)` | N | N | - | Y | - | N | Y | N | Y | COMPLETION=재수행 성공 후 완료보고, CLOSE=재수행 없이 종료 | `COMPLETION` |
| 1160 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | `1` | N | N | N | Y | 일탈별 1부터 증가. 반려·취소 후 수정하면 다음 순번의 새 행을 만든다 | `1` |
| 1161 | 최신 개정 여부 | `is_current_revision` | `boolean` | N | N | - | Y | `TRUE` | N | Y | N | Y | 같은 일탈의 최신 종결 보고 개정 여부 | `TRUE` |
| 1162 | 기준 조치 회차 | `action_round_id` | `uuid` | N | Y | `deviation_action_round.action_round_id` | Y | - | N | Y | N | Y | 작성 시점의 현재 조치 회차(deviation.current_action_round_id) | `00000000-0000-0000-0000-000000000001` |
| 1163 | 근거 재수행 결과 ID | `rerun_execution_id` | `uuid` | N | N | - | N | - | N | Y | N | Y | COMPLETION의 근거인 재수행 유효 결과 개정 PK. deviation.source_entity_type으로 테이블을 식별하는 다형 참조이며 물리 FK가 아니다. CLOSE는 NULL | `00000000-0000-0000-0000-000000000001` |
| 1164 | 시정·예방 조치 | `corrective_action` | `text` | N | N | - | N | - | N | N | N | Y | COMPLETION의 시정·예방 조치 원문. 상신 시 필수 | `같은 모델 장비 3대 점검, 설치 체크리스트에 경보 기준값 항목 추가` |
| 1165 | 완료 보고 | `completion_report` | `text` | N | N | - | N | - | N | N | N | Y | COMPLETION의 완료 보고 원문. 상신 시 필수 | `경보 기준값 설정 오류. 8도로 수정 후 재시험 성공` |
| 1166 | 종료 사유 | `closure_reason` | `text` | N | N | - | N | - | N | N | N | Y | CLOSE의 재수행 없이 종료하는 사유 원문. 상신 시 필수 | - |
| 1167 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 반려·취소 후 다시 작성한 사유. revision_number ≥ 2이면 필수 | `QA 반려 의견 반영` |
| 1168 | 승인 상태 | `approval_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | Y | N | Y | DRAFT / REVIEW / APPROVAL / APPROVED / REJECTED / CANCELLED. REJECTED·CANCELLED는 이 개정의 종결 상태 | `DRAFT` |
| 1169 | 승인 절차 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | 이 개정을 대상으로 하는 DEVIATION_COMPLETION 또는 DEVIATION_CLOSE 결재 | `00000000-0000-0000-0000-000000000001` |
| 1170 | 최종 승인 서명 ID | `signature_id` | `uuid` | N | Y | `electronic_signature.signature_id` | N | - | N | Y | N | Y | 이 개정의 최종 승인 전자서명 | `00000000-0000-0000-0000-000000000001` |
| 1171 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 원문 개정 생성 시각 | `2026-09-03T10:00:00Z` |
| 1172 | 작성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 종결 보고 작성자 | `00000000-0000-0000-0000-000000000001` |
| 1173 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 초안 편집 또는 관리 상태 변경 시각 | `2026-09-03T10:00:00Z` |
| 1174 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 처리자 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_deviation_completion_revision` | UNIQUE | `deviation_id, revision_number` | UNIQUE (deviation_id, revision_number) |
| `uq_deviation_completion_current` | UNIQUE | `deviation_id, is_current_revision` | UNIQUE (deviation_id) WHERE is_current_revision=TRUE |
| `uq_deviation_completion_approved` | UNIQUE | `deviation_id, approval_status` | UNIQUE (deviation_id) WHERE approval_status='APPROVED' |
| `ck_deviation_completion_sequence` | CHECK | `revision_number` | CHECK (revision_number >= 1) |
| `ck_deviation_completion_kind` | CHECK | `closure_kind` | CHECK (closure_kind IN ('COMPLETION','CLOSE')) |
| `ck_deviation_completion_status` | CHECK | `approval_status` | CHECK (approval_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_deviation_completion_content` | CHECK | `closure_kind, corrective_action, completion_report, rerun_execution_id, closure_reason` | CHECK ((closure_kind='COMPLETION' AND closure_reason IS NULL) OR (closure_kind='CLOSE' AND corrective_action IS NULL AND completion_report IS NULL AND rerun_execution_id IS NULL)) |
| `ck_deviation_completion_approval` | CHECK | `approval_status, workflow_instance_id, signature_id` | CHECK (approval_status <> 'APPROVED' OR (workflow_instance_id IS NOT NULL AND signature_id IS NOT NULL)) |
| `ck_deviation_completion_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |
| `rule_deviation_completion_submit` | 업무 검증 | `closure_kind, approval_status` | 상신 시 action_round_id는 deviation.current_action_round_id와 같아야 한다. COMPLETION은 deviation_status=COMPLETION_PENDING이고 corrective_action·completion_report·rerun_execution_id가 필수이며 rerun_execution_id는 최근 재수행의 유효 결과 개정이어야 한다. CLOSE는 deviation_status=RERUN_ALLOWED이고 현재 조치 회차에 연결된 재수행이 없어야 하며 closure_reason이 필수다. CLOSE 개정을 새로 만들 때도 같은 상태·재수행 조건을 검사한다. |
| `rule_deviation_completion_lock` | 업무 검증 | `approval_status` | 상신(REVIEW) 이후 원문을 잠근다. 반려·취소 후 수정은 같은 일탈의 다음 revision_number로 새 행을 만들고 이전 행·Workflow·서명은 보존한다. 같은 일탈에 진행 중(DRAFT·REVIEW·APPROVAL)인 개정은 최대 1개다. |
| `rule_deviation_completion_sync` | 업무 검증 | `approval_status` | 최종 승인 트랜잭션에서 deviation의 corrective_action·completion_report 또는 closure_reason, completion_signature_id 또는 closure_signature_id, approved_by·approved_at을 이 개정에서 동기화하고 deviation_status를 CLOSED로 전환한다(rule_deviation_9). |
| `rule_deviation_completion_reopen` | 업무 검증 | `approval_status` | deviation_status가 ACTION_PENDING으로 돌아가면(rule_deviation_9) 상신 전 DRAFT 개정은 CANCELLED로 종결한다. 재수행 결과 PASS 등록으로 COMPLETION_PENDING이 될 때 상신 전 DRAFT인 CLOSE 개정이 있으면 같은 트랜잭션에서 CANCELLED로 종결한다. |

#### 업무 규칙

완료보고와 재수행 없는 종료는 일탈 조치(deviation_action_round)와 같은 방식으로 원문 개정을 관리한다. 화면에서는 반려된 보고를 "수정"하는 것으로 보이지만 DB에는 새 개정 행이 생성되며, 1차·2차 원문을 이 테이블에서 바로 비교할 수 있다.

결재와 전자서명은 deviation이 아닌 이 테이블의 completion_revision_id를 대상으로 하며 target_version은 COMPLETE-{조치 회차}-{revision_number} 또는 CLOSE-{조치 회차}-{revision_number}이다. signed_payload에는 기준 조치 회차, 최초 실패 PK, 근거 재수행 결과 개정 PK, 시정·예방 조치와 완료 보고 또는 종료 사유를 고정한다.

[↑ 맨 위로](#top)

---

## Document

<a id="table-deliverable_document"></a>
### 72. 산출물 문서 (`deliverable_document`)

| 항목 | 정의 |
|---|---|
| 설명 | 활동별 산출물의 문서 번호와 지속 식별 |
| Primary Key | `document_id` |
| 주요 참조(FK) | `project_id, project_activity_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1175 | 문서 ID | `document_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1176 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | validation_project.project_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1177 | 수행 활동 ID | `project_activity_id` | `uuid` | N | Y | `project_activity.project_activity_id` | Y | - | N | Y | N | Y | project_activity.project_activity_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1178 | 문서 구분 | `document_type` | `varchar(30)` | N | N | - | Y | - | N | N | N | Y | STAGE_DELIVERABLE / RECORD / SUMMARY. IQ/OQ/PQ는 시험별로 계획(프로토콜)을 결재하며 별도 실시계획서 문서를 만들지 않는다 | `RECORD` |
| 1179 | 문서 번호 | `document_number` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 산출물 화면의 문서 번호. 승인 전 NULL 허용. IQ/OQ/PQ 결과서는 {단계}-R-{순번} 형식(예: IQ-R-001) | `OQ-R-001` |
| 1180 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1181 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1182 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 1183 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_deliverable_document_1` | 업무 검증 | - | 문서의 project_activity_id는 동일 project_id에 속해야 한다. RTM은 독립 수행 활동/필수 산출물에 포함하지 않는다. |
| `rule_deliverable_document_2` | 업무 검증 | - | 문서번호가 있는 경우 프로젝트 안에서 유일하게 관리한다. |
| `ck_deliverable_document_type` | CHECK | `document_type` | CHECK (document_type IN ('STAGE_DELIVERABLE','RECORD','SUMMARY')) |

[↑ 맨 위로](#top)

---

<a id="table-deliverable_revision"></a>
### 73. 산출물 개정 (`deliverable_revision`)

| 항목 | 정의 |
|---|---|
| 설명 | 목차·본문 편집, 버전별 보기, 작성자 서명과 문서 승인 대상 |
| Primary Key | `document_revision_id` |
| 주요 참조(FK) | `document_id, workflow_instance_id, approved_by, file_id, created_by, updated_by, system_baseline_id` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1184 | 문서 개정 ID | `document_revision_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1185 | 문서 ID | `document_id` | `uuid` | N | Y | `deliverable_document.document_id` | Y | - | N | Y | N | Y | deliverable_document.document_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1186 | 문서 제목 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 문서 제목 | `운전 적격성 평가 결과서` |
| 1187 | 문서 표시 버전 | `version` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 문서 표시 버전. 최종 승인 때만 올리며(2장 개정 규칙) 승인본끼리만 유일하다(uq_deliverable_revision_1_2) | `v1.0` |
| 1188 | 개정 순번 | `revision_number` | `integer` | N | N | - | Y | - | N | N | N | Y | 개정 순번 | `1` |
| 1189 | 개정 사유 | `revision_reason` | `text` | N | N | - | N | - | N | N | N | Y | 개정 사유 | `시험 결과 반영` |
| 1190 | 최신 작성본 여부 | `is_current_version` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 최신 작성본 여부 | `TRUE` |
| 1191 | 문서 승인 상태 | `approval_status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT / REVIEW / APPROVAL / APPROVED / REJECTED / CANCELLED. REJECTED·CANCELLED 후 수정은 새 문서 개정으로 처리 | `DRAFT` |
| 1192 | 문서 결재 ID | `workflow_instance_id` | `uuid` | N | Y | `workflow_instance.workflow_instance_id` | N | - | N | Y | N | Y | workflow_instance.workflow_instance_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1193 | 근거 업무 승인 버전 | `source_version` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 화면의 승인 데이터 버전. 문서 자체 버전과 구분 | `v1.0` |
| 1194 | 근거 업무 개정 목록 | `source_refs` | `jsonb` | N | N | - | Y | - | N | N | N | Y | [{table_name,record_id,version}] 배열. 여러 업무 항목의 정확한 개정과 승인된 수행 회차를 고정 | `[{"table_name":"oq_execution","record_id":"00000000-0000-0000-0000-000000000001","version":"1-1"}]` |
| 1195 | 승인 데이터 표 | `approved_table_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | 화면의 승인 데이터 열/행. {columns:string[],rows:string[][]} | `{"columns":["항목","결과"],"rows":[["OQ-001","Pass"]]}` |
| 1196 | Part 11 표 | `part11_table_snapshot` | `jsonb` | N | N | - | N | - | N | N | N | Y | QIA 산출물의 Part 11 문항·응답·판정 표. 다른 활동은 NULL | - |
| 1197 | 개정 이력 표 | `revision_table_snapshot` | `jsonb` | N | N | - | Y | - | N | N | N | Y | 작성 당시 개정 이력 열/행 | `{"columns":["버전","사유"],"rows":[["v1.0","최초 작성"]]}` |
| 1198 | 재승인 원인 활동 | `reapproval_source_stage` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | 상위 활동 변경으로 재승인이 필요한 경우의 활동 코드. RTM 제외 | `URS` |
| 1199 | 재승인 사유 | `reapproval_reason` | `text` | N | N | - | N | - | N | N | N | Y | 재승인 사유 | `URS 개정으로 내용 재검토` |
| 1200 | 승인 유효성 상실 시각 | `invalidated_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 승인 유효성 상실 시각 | `2026-09-01T00:00:00Z` |
| 1201 | 최종 승인자 ID | `approved_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1202 | 최종 승인 시각 | `approved_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 최종 승인 시각 | `2026-09-01T00:00:00Z` |
| 1203 | PDF 파일 ID | `file_id` | `uuid` | N | Y | `file_asset.file_id` | N | - | N | Y | N | Y | 생성 PDF를 보관한 경우 연결 | `00000000-0000-0000-0000-000000000001` |
| 1204 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1205 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1206 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 1207 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1208 | 문서 검증 대상 기준 | `system_baseline_id` | `uuid` | N | Y | `project_system_baseline.baseline_id` | N | - | N | Y | N | Y | 문서 상신 시 고정한 동일 프로젝트의 기준. 상신·승인 시 필수. 이전 수행은 각 수행의 기준을 함께 표시한다. | - |
| 1209 | 평가 질문·판정 규칙 원문 | `evaluation_definition_snapshot` | `jsonb` | N | N | - | N | - | N | N | N | Y | QIA/FRA 문서의 근거 평가별 질문·규칙 버전과 실제 정의, 입력·결과를 고정한 배열. 평가와 무관한 문서는 NULL | - |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_deliverable_revision_1` | UNIQUE | `document_id, revision_number` | UNIQUE(document_id,revision_number) |
| `uq_deliverable_revision_1_2` | UNIQUE | `document_id, version, approval_status` | UNIQUE (document_id, version) WHERE approval_status = 'APPROVED' |
| `rule_deliverable_revision_1` | 업무 검증 | `document_id, version, revision_number, is_current_version` | 문서별 is_current_version=TRUE는 최대 1개 |
| `rule_deliverable_revision_2` | 업무 검증 | - | 문서 승인과 근거 업무 항목 승인은 별도이다. source_refs는 여러 원본 항목의 정확한 개정·프로젝트·승인 여부를 검증하고 당시 표와 함께 보존한다. |
| `rule_deliverable_revision_3` | 업무 검증 | - | APPROVED이면 문서 결재 이력·최종 승인자·시각이 필요하다. 승인된 본문/표/근거 연결은 변경하지 않고 새 개정을 작성한다. |
| `rule_deliverable_revision_4` | 업무 검증 | - | 이후 원본이 바뀌어도 과거 승인본을 삭제하지 않는다. 현재 유효성은 invalidated_at과 재승인 사유로 별도 판단한다. |
| `uq_document_current_revision` | UNIQUE | `document_id` | UNIQUE (document_id) WHERE is_current_version=TRUE |
| `ck_deliverable_revision_status` | CHECK | `approval_status` | CHECK (approval_status IN ('DRAFT','REVIEW','APPROVAL','APPROVED','REJECTED','CANCELLED')) |
| `ck_deliverable_revision_revision_reason` | CHECK | `revision_number, revision_reason` | CHECK (revision_number = 1 OR (revision_reason IS NOT NULL AND length(trim(revision_reason)) > 0)) |

#### 업무 규칙

PDF 생성 상태는 문서 승인 상태를 대신하지 않는다. VP는 산출물 문서를 만들지 않으며 본문·목차는 vp_section에서만 관리한다.

IQ/OQ/PQ의 source_refs에는 해당 평가 개정과 문서에 포함된 시험 항목·수행의 정확한 PK·버전을 모두 기록한다. 결과 문서(RECORD)는 상신 때 평가 item_revision_refs의 전체 구성을 고정하고, 그 구성에 속한 수행의 정확한 회차·결과 개정을 연결한다. 문서만 개정할 때 같은 평가·시험 참조를 그대로 재사용할 수 있다. system_baseline_id와 참조 대상은 같은 프로젝트여야 한다. 다른 기준에서 수행한 결과를 포함하면 해당 수행의 기준과 재사용 판단 근거를 본문에 명시한다.

문서 상신·승인 시 system_baseline_id는 필수이며, QIA/FRA 문서는 evaluation_definition_snapshot도 필수이다. 해당 사본은 입력과 버전별 실제 정의로 결과를 재계산할 수 있어야 하며 단순 결과 표만 저장하지 않는다. 상신 후 본문·구성·질문 및 규칙 사본은 잠그고 반려·취소 후 수정은 새 문서 개정으로 처리한다. 생성 PDF는 파일 생성 이후 연결하되 이미 서명한 업무 원문을 바꾸지 않으며, PDF 파일의 원본 동일성은 file_asset의 해시로 별도 검증한다.

[↑ 맨 위로](#top)

---

<a id="table-deliverable_section"></a>
### 74. 산출물 목차/본문 (`deliverable_section`)

| 항목 | 정의 |
|---|---|
| 설명 | 문서 편집 화면에서 추가·수정·삭제·순서 변경하는 섹션 |
| Primary Key | `section_id` |
| 주요 참조(FK) | `document_revision_id, created_by, updated_by` |
| GxP 중요도 | Critical |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1210 | 섹션 ID | `section_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1211 | 문서 개정 ID | `document_revision_id` | `uuid` | N | Y | `deliverable_revision.document_revision_id` | Y | - | N | Y | N | Y | deliverable_revision.document_revision_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1212 | 섹션 키 | `section_key` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 섹션 키 | `purpose` |
| 1213 | 목차 제목 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 목차 제목 | `목적` |
| 1214 | 본문 | `content` | `text` | N | N | - | Y | - | N | N | N | Y | 본문 | `본 시험의 목적을 기술한다.` |
| 1215 | 번역 제목 | `translated_title` | `varchar(255)` | N | N | - | N | - | N | N | N | Y | 목차 제목의 영문 번역. '영어 버전 보기'에서 원문 아래에 표시하며 번역 전 NULL | `Purpose` |
| 1216 | 번역 본문 | `translated_content` | `text` | N | N | - | N | - | N | N | N | Y | 본문의 영문 번역. 직접 입력하거나 AI 번역을 적용해 채우며, 다시 적용하면 이전 번역을 덮어쓴다. 원문(title·content)은 바꾸지 않는다. 번역 칸(translated_title·translated_content)은 원문과 같은 산출물로 함께 전자서명하므로 서명 원문(signed_payload)에 포함하며, 승인 후 번역 수정은 원문과 같이 새 개정에서 다시 승인받는다 | `Describes the purpose of this test.` |
| 1217 | 표시 순서 | `sort_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 표시 순서 | `1` |
| 1218 | 작성 출처 | `source_type` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | MANUAL / AI / APPROVED / HISTORY / PART11 | `MANUAL` |
| 1219 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1220 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1221 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 1222 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_deliverable_section_1` | UNIQUE | `document_revision_id, section_key` | UNIQUE(document_revision_id,section_key) |
| `uq_deliverable_section_1_2` | UNIQUE | `document_revision_id, sort_order` | UNIQUE(document_revision_id,sort_order) |
| `ck_deliverable_section_sort_order` | CHECK | `sort_order` | CHECK (sort_order >= 1) |
| `rule_deliverable_section_2` | 업무 검증 | - | MANUAL/AI 본문은 상위 문서 개정이 DRAFT일 때만 편집 가능하며 상신(REVIEW) 이후에는 잠근다. 반려·취소 후 수정은 새 문서 개정에서 한다. APPROVED/HISTORY/PART11 섹션은 해당 스냅샷에서 표시한다. 승인된 문서 섹션은 직접 수정·삭제하지 않는다. 번역 칸(translated_title·translated_content)도 같은 기준으로 DRAFT일 때만 편집한다. |
| `ck_deliverable_section_source_type` | CHECK | `source_type` | CHECK (source_type IN ('MANUAL','AI','APPROVED','HISTORY','PART11')) |

[↑ 맨 위로](#top)

---

## Report

<a id="table-report_generation"></a>
### 75. 리포트 생성 작업 (`report_generation`)

| 항목 | 정의 |
|---|---|
| 설명 | 화면에서 요청한 산출물·일탈 보고서·감사 PDF 생성과 다운로드 결과 |
| Primary Key | `report_generation_id` |
| 주요 참조(FK) | `project_id, requested_by, result_file_id, created_by, updated_by, document_revision_id, vp_id, deviation_id` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 리포트 생성 결과 및 실행이력을 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1223 | 리포트 생성 ID | `report_generation_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 리포트 생성 작업 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1224 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | N | - | N | Y | N | Y | 프로젝트 단위 리포트인 경우 연결하며 전체 시스템 또는 조직 단위 리포트는 NULL 허용 | `00000000-0000-0000-0000-000000000001` |
| 1225 | 리포트 유형 | `report_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | DELIVERABLE(산출물·VP) / DEVIATION(일탈 보고서) / AUDIT_TRAIL(감사 내보내기) | `AUDIT_TRAIL` |
| 1226 | 리포트명 | `report_name` | `varchar(200)` | N | N | - | Y | - | N | N | N | Y | 사용자에게 표시되는 생성 리포트명 | `2026년 8월 Audit Trail 리포트` |
| 1227 | 조회 시작일시 | `period_from` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 리포트 원천 데이터 조회 시작일시. 조회기간이 없는 리포트는 NULL 허용 | `2026-08-01T00:00:00Z` |
| 1228 | 조회 종료일시 | `period_to` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 리포트 원천 데이터 조회 종료일시. period_from보다 빠를 수 없음 | `2026-08-31T23:59:59Z` |
| 1229 | 조회 조건 | `report_parameters` | `jsonb` | N | N | - | N | - | N | N | Y | Y | 화면에서 선택한 기간·사용자·역할·메뉴 등 내보내기 필터 | `{"action_types":["CREATE","UPDATE"]}` |
| 1230 | 출력 형식 | `output_format` | `varchar(20)` | N | N | - | Y | `'PDF'` | N | Y | N | Y | 출력 형식 PDF | `PDF` |
| 1231 | 생성 상태 | `generation_status` | `varchar(20)` | N | N | - | Y | `'PENDING'` | N | Y | N | Y | PENDING / PROCESSING / COMPLETED / FAILED / CANCELLED | `PENDING` |
| 1232 | 요청자 ID | `requested_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | PDF/내보내기를 요청한 사용자 | `00000000-0000-0000-0000-000000000001` |
| 1233 | 요청 시각 | `requested_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | Y | N | Y | 사용자가 내보내기를 요청한 시각 | `2026-09-02T15:00:00Z` |
| 1234 | 실행 시작 시각 | `started_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 생성이 시작된 시각 | `2026-09-02T15:00:05Z` |
| 1235 | 실행 완료 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 생성 성공 또는 실패가 확정된 시각 | `2026-09-02T15:01:30Z` |
| 1236 | 결과 파일 ID | `result_file_id` | `uuid` | N | Y | `file_asset.file_id` | N | - | N | Y | N | Y | 결과를 파일 자산으로 보관한 경우 연결. 다운로드만 수행하면 NULL 가능 | `00000000-0000-0000-0000-000000000001` |
| 1237 | 오류 코드 | `error_code` | `varchar(50)` | N | N | - | N | - | N | Y | N | Y | 실패 원인을 분류하는 시스템 오류 코드 | `REPORT_FILE_CREATE_FAILED` |
| 1238 | 오류 메시지 | `error_message` | `text` | N | N | - | N | - | N | N | N | Y | 리포트 생성 실패 상세 내용. 비밀번호, 토큰 등 민감정보는 저장하지 않음 | `결과 파일 저장 중 오류 발생` |
| 1239 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 리포트 생성 작업 레코드 생성 시각(UTC) | `2026-09-02T15:00:00Z` |
| 1240 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 내보내기를 요청한 사용자. 자동·배치 생성은 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |
| 1241 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 리포트 생성 작업 최종 수정 시각(UTC) | `2026-09-02T15:01:30Z` |
| 1242 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 내보내기 처리 결과의 수정 사용자. 자동 상태 반영은 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |
| 1243 | 산출물 개정 ID | `document_revision_id` | `uuid` | N | Y | `deliverable_revision.document_revision_id` | N | - | N | Y | N | Y | deliverable_revision.document_revision_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1244 | VP 개정 ID | `vp_id` | `uuid` | N | Y | `vp_plan.vp_id` | N | - | N | Y | N | Y | VP PDF인 경우 대상 VP 개정. document_revision_id와 함께 쓰지 않는다(rule_report_generation_1) | `00000000-0000-0000-0000-000000000001` |
| 1245 | 일탈 ID | `deviation_id` | `uuid` | N | Y | `deviation.deviation_id` | N | - | N | Y | N | Y | 일탈 보고서 PDF인 경우 대상 일탈. document_revision_id·vp_id와 함께 쓰지 않는다(rule_report_generation_1) | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_report_generation_1` | 업무 검증 | `report_type, document_revision_id, vp_id, deviation_id` | DELIVERABLE이면 document_revision_id(산출물 문서)와 vp_id(VP) 중 정확히 하나가 필수이며 해당 프로젝트와 일치해야 하고 deviation_id는 NULL이다. DEVIATION이면 deviation_id가 필수이고 document_revision_id·vp_id는 NULL이며, 같은 프로젝트의 종료된(deviation_status=CLOSED) 일탈만 허용한다. AUDIT_TRAIL이면 셋 다 NULL이고 기간/필터로 조회 범위를 고정한다. |
| `rule_report_generation_2` | 업무 검증 | `period_from, period_to` | period_from과 period_to가 모두 있으면 period_from<=period_to. generation_status에는 자동 재시도 대기 상태를 두지 않는다. |
| `ck_report_generation_type` | CHECK | `report_type` | CHECK (report_type IN ('DELIVERABLE','DEVIATION','AUDIT_TRAIL')) |
| `ck_report_generation_status` | CHECK | `generation_status` | CHECK (generation_status IN ('PENDING','PROCESSING','COMPLETED','FAILED','CANCELLED')) |

#### 업무 규칙

본문·목차·버전·문서 승인 상태는 deliverable_revision과 deliverable_section(VP는 vp_plan과 vp_section)에 저장한다. 이 테이블은 내보내기 결과만 관리한다. 일탈 보고서는 여러 건을 한 파일로 내려받아도 일탈마다 한 행씩 남기고, Audit Trail의 REPORT_GENERATE와 REPORT_DOWNLOAD도 행마다 기록한다.

[↑ 맨 위로](#top)

---

## AI

<a id="table-ai_generation_job"></a>
### 76. AI 생성 작업 (`ai_generation_job`)

| 항목 | 정의 |
|---|---|
| 설명 | 화면의 AI 초안 생성·번역·자동 평가 요청, 입력 조건 및 진행 결과 |
| Primary Key | `ai_job_id` |
| 주요 참조(FK) | `project_id, requested_by, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1246 | AI 작업 ID | `ai_job_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | AI 생성 작업 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1247 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | N | - | N | Y | N | Y | 프로젝트 연결 | `00000000-0000-0000-0000-000000000001` |
| 1248 | 작업 유형 | `job_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | ITEM_GENERATION=항목 생성, DOCUMENT_GENERATION=문서 생성, TRANSLATION=문서 목차 영문 번역, EVALUATION=QIA 프로세스 GxP 자동 평가 | `ITEM_GENERATION` |
| 1249 | 대상 엔터티 유형 | `target_entity_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | REQUIREMENT / FRA_ITEM / IQ_ITEM / OQ_ITEM / PQ_ITEM / DELIVERABLE_REVISION / VP_PLAN / QIA_PROCESS. VP_PLAN은 요청 시점의 VP 개정(vp_plan.vp_id), QIA_PROCESS는 평가할 QIA 프로세스(qia_process.qia_process_id) | `IQ_ITEM` |
| 1250 | 대상 엔터티 ID | `target_entity_id` | `uuid` | N | N | - | N | - | N | Y | N | Y | 기존 대상이면 해당 개정 PK. 새 항목을 생성하는 미리보기는 NULL 허용 | `00000000-0000-0000-0000-000000000001` |
| 1251 | AI 모델명 | `model_name` | `varchar(100)` | N | N | - | N | - | N | Y | N | Y | 생성에 사용한 모델 식별자. 날짜가 포함된 고정 버전명으로 저장하며 최신 버전을 가리키는 별칭은 저장하지 않는다. 확인한 경우 기록하며 미확인 시 NULL을 허용한다. | - |
| 1252 | 프롬프트 버전 | `prompt_version` | `varchar(100)` | N | N | - | N | - | N | Y | N | Y | AI 서비스가 사용한 프롬프트 템플릿 버전(WAS↔AI 규약 항목). COMPLETED이면 필수. 같은 버전 이름에 다른 프롬프트를 배포하지 않는다 | `IQ_ITEM_v2` |
| 1253 | 마스킹 응답 원문 | `masked_response` | `text` | N | N | - | N | - | N | N | Y | Y | AI 서비스가 반환한 응답 원문을 마스킹된 상태 그대로 작업 단위로 보관한다. 마스킹 복원용 대응표는 저장하지 않으므로 이후 다시 만들 수 없다. COMPLETED이면 필수. 검출 규칙에 없는 정보가 남을 수 있어 민감 정보로 분류한다. 감사 시 원본으로 볼 기준(이 값 또는 ai_result_item.content)은 결정 대기 | - |
| 1254 | 입력 파라미터 | `input_parameters` | `jsonb` | N | N | - | Y | - | N | N | Y | Y | 화면 입력 목적·범위·기준 URS·생성 개수, 생성·번역할 문서 목차 또는 평가할 프로세스 | `{"purpose":"접근권한 검증","scope":"로그인","count":3}` |
| 1255 | 생성 상태 | `generation_status` | `varchar(20)` | N | N | - | Y | `'PENDING'` | N | Y | N | Y | PENDING / PROCESSING / COMPLETED / FAILED / CANCELLED | `PENDING` |
| 1256 | 요청자 ID | `requested_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 생성 요청 사용자. 자동·배치 요청은 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |
| 1257 | 요청 시각 | `requested_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | Y | N | Y | 요청 접수 시각 | `2026-09-02T00:00:00Z` |
| 1258 | 실행 시작 시각 | `started_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | AI 처리 시작 시각 | `2026-09-02T00:00:00Z` |
| 1259 | 실행 완료 시각 | `completed_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | AI 처리 완료 시각 | `2026-09-02T00:00:00Z` |
| 1260 | 오류 코드 | `error_code` | `varchar(50)` | N | N | - | N | - | N | Y | N | Y | 실패 원인 코드 | `LLM_TIMEOUT` |
| 1261 | 오류 메시지 | `error_message` | `text` | N | N | - | N | - | N | N | N | Y | 실패 상세 메시지 | `모델 응답시간 초과` |
| 1262 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-02T00:00:00Z` |
| 1263 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 생성 사용자. 자동·배치 처리는 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |
| 1264 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-02T00:00:00Z` |
| 1265 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 수정 사용자. 자동·배치 처리는 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `rule_ai_generation_job_1` | 업무 검증 | `target_entity_id` | ITEM_GENERATION의 신규 항목은 적용 전 target_entity_id NULL을 허용한다. DOCUMENT_GENERATION은 해당 문서 개정에 연결한다. VP는 원본 목차를 vp_section에 두므로 VP 개정(VP_PLAN, vp_plan.vp_id)에 연결한다. TRANSLATION은 번역할 문서 개정(DELIVERABLE_REVISION 또는 VP_PLAN)에, EVALUATION은 평가할 QIA 프로세스(QIA_PROCESS)에 연결한다. |
| `rule_ai_generation_job_2` | 업무 검증 | - | 생성 완료가 업무 항목 승인이나 문서 승인을 의미하지 않는다. 선택·적용 후 일반 편집/승인 절차를 따른다. |
| `rule_ai_generation_job_3` | 업무 검증 | `project_id, requested_by` | 작업 생성 시 판정 기준 조직의 organization.ai_enabled가 TRUE여야 한다. 기준 조직은 project_id가 있으면 프로젝트의 시스템이 속한 조직, 없으면 요청자의 소속 조직이다. SYSTEM 계정은 SYSTEM 조직 소속(ai_enabled=FALSE)이므로 project_id 없는 AI 작업을 요청할 수 없다. FALSE이면 PENDING 행을 만들지 않고 생성을 거부한다. 감사대응 봇 질의도 같은 설정을 따르며, 질문을 저장하지 않고 서버에서 거부하고 진행 중 대화는 AI_DISABLED로 종료한다(rule_ai_chat_session_1). ai_enabled를 FALSE로 전환할 때 이미 PENDING/PROCESSING인 작업은 완료까지 허용한다. |
| `rule_ai_generation_job_4` | 업무 검증 | `generation_status, prompt_version, masked_response` | AI 서비스로 보내기 전에 전송 데이터의 민감정보 검출 결과(ai_sensitive_detection)를 저장해야 하며, 저장하지 못하면 전송하지 않는다. WAS→AI 전송은 작업당 한 번이며 목차·항목별 생성과 재시도는 AI 서비스 내부에서 처리하고 최종 결과 또는 실패만 기록한다. COMPLETED이면 prompt_version과 masked_response를 저장한다. |
| `ck_ai_generation_job_type` | CHECK | `job_type` | CHECK (job_type IN ('ITEM_GENERATION','DOCUMENT_GENERATION','TRANSLATION','EVALUATION')) |
| `ck_ai_generation_job_target_type` | CHECK | `target_entity_type` | CHECK (target_entity_type IN ('REQUIREMENT','FRA_ITEM','IQ_ITEM','OQ_ITEM','PQ_ITEM','DELIVERABLE_REVISION','VP_PLAN','QIA_PROCESS')) |
| `ck_ai_generation_job_status` | CHECK | `generation_status` | CHECK (generation_status IN ('PENDING','PROCESSING','COMPLETED','FAILED','CANCELLED')) |

[↑ 맨 위로](#top)

---

<a id="table-ai_generation_result"></a>
### 77. AI 생성 결과 (`ai_generation_result`)

| 항목 | 정의 |
|---|---|
| 설명 | AI 생성 결과 집합 및 채택 상태 관리 |
| Primary Key | `ai_result_id` |
| 주요 참조(FK) | `ai_job_id, selected_by, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1266 | AI 결과 ID | `ai_result_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | AI 결과 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1267 | AI 작업 ID | `ai_job_id` | `uuid` | N | Y | `ai_generation_job.ai_job_id` | Y | - | N | Y | N | Y | 상위 AI 작업 | `00000000-0000-0000-0000-000000000001` |
| 1268 | 결과 제목 | `result_title` | `varchar(300)` | N | N | - | N | - | N | N | N | Y | 결과 제목 | `OQ 테스트 초안` |
| 1269 | 선택 여부 | `is_selected` | `boolean` | N | N | - | Y | `FALSE` | N | Y | N | Y | 사용자 채택 여부 | `TRUE` |
| 1270 | 반영 여부 | `is_applied` | `boolean` | N | N | - | Y | `FALSE` | N | Y | N | Y | 실제 산출물 반영 여부 | `TRUE` |
| 1271 | 선택 사용자 ID | `selected_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | 채택 사용자 | `00000000-0000-0000-0000-000000000001` |
| 1272 | 선택 시각 | `selected_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 채택 시각 | `2026-09-02T00:00:00Z` |
| 1273 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-02T00:00:00Z` |
| 1274 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 생성 사용자. 자동·배치 처리는 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |
| 1275 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-02T00:00:00Z` |
| 1276 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 수정 사용자. 자동·배치 처리는 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_ai_generation_result_selected` | CHECK | `is_selected, selected_by, selected_at` | CHECK (is_selected = FALSE OR (selected_by IS NOT NULL AND selected_at IS NOT NULL)) |

#### 업무 규칙

AI 결과 묶음이다. 항목별 선택·적용은 ai_result_item을 기준으로 하고 is_selected/is_applied는 해당 묶음의 요약이다.

[↑ 맨 위로](#top)

---

<a id="table-ai_result_item"></a>
### 78. AI 생성 결과 항목 (`ai_result_item`)

| 항목 | 정의 |
|---|---|
| 설명 | AI가 생성한 URS/FRA/IQ/OQ/PQ 항목, 문서 섹션, 목차 번역 및 QIA 문항 응답 상세 관리 |
| Primary Key | `ai_result_item_id` |
| 주요 참조(FK) | `ai_result_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1277 | AI 결과 항목 ID | `ai_result_item_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 결과 항목 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1278 | AI 결과 ID | `ai_result_id` | `uuid` | N | Y | `ai_generation_result.ai_result_id` | Y | - | N | Y | N | Y | 상위 결과 참조 | `00000000-0000-0000-0000-000000000001` |
| 1279 | 항목 순번 | `item_order` | `integer` | N | N | - | Y | `1` | N | Y | N | Y | 결과 표시 순서 | `1` |
| 1280 | 항목 유형 | `item_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | REQUIREMENT, FRA_SCENARIO, IQ_TEST, OQ_TEST, PQ_TEST, DOCUMENT_SECTION, SECTION_TRANSLATION=목차 번역(title=번역 제목, content=번역 본문), QIA_ANSWER=QIA 문항 응답(title=문항 번호 Q1~Q10, content=O 또는 X) | `REQUIREMENT` |
| 1281 | 제목 | `title` | `varchar(500)` | N | N | - | N | - | N | N | N | Y | 생성 항목 제목 | `전자서명 기록` |
| 1282 | 본문 내용 | `content` | `text` | N | N | - | Y | - | N | N | N | Y | AI가 생성한 시험/요구사항/위험평가/목차별 초안 내용. 마스킹을 복원한 값으로 저장하며 사용자가 처음 본 제안이자 수정 이력의 기준이다(마스킹된 원문은 ai_generation_job.masked_response) | `내용` |
| 1283 | 판단 점수 | `judgment_score` | `numeric(5,2)` | N | N | - | N | - | N | N | N | Y | AI 자동 평가에서 문항별 제안 응답과 함께 AI가 반환한 판단 점수(0~100, %). QIA_ANSWER에서 필수이며 그 외 유형은 NULL | `87.00` |
| 1284 | 적용 대상 유형 | `target_entity_type` | `varchar(50)` | N | N | - | N | - | N | Y | N | Y | 적용한 업무 테이블 유형: REQUIREMENT / FRA_ITEM / IQ_ITEM / OQ_ITEM / PQ_ITEM / DELIVERABLE_SECTION / VP_SECTION / QIA_PROCESS. VP_SECTION은 VP 목차(vp_section.vp_section_id), QIA_PROCESS는 응답을 적용한 QIA 프로세스(qia_process.qia_process_id) | `IQ_ITEM` |
| 1285 | 적용 대상 ID | `target_entity_id` | `uuid` | N | N | - | N | - | N | Y | N | Y | 실제로 적용하여 생성/수정한 개정 PK. 적용 전 NULL | `00000000-0000-0000-0000-000000000001` |
| 1286 | 채택 여부 | `is_selected` | `boolean` | N | N | - | Y | `FALSE` | N | Y | N | Y | 사용자 채택 여부 | `TRUE` |
| 1287 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-02T00:00:00Z` |
| 1288 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 생성 사용자. 자동·배치 처리는 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |
| 1289 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-02T00:00:00Z` |
| 1290 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 수정 사용자. 자동·배치 처리는 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |
| 1291 | 적용 여부 | `is_applied` | `boolean` | N | N | - | Y | `FALSE` | N | N | N | Y | 적용 여부 | `FALSE` |
| 1292 | 적용 시각 | `applied_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 적용 시각 | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_ai_result_item_1` | UNIQUE | `ai_result_id, item_order` | UNIQUE(ai_result_id,item_order) |
| `rule_ai_result_item_1` | 업무 검증 | `ai_result_id, item_order, is_applied` | is_applied=TRUE이면 실제 적용 대상 유형·PK와 applied_at이 필요하다 |
| `rule_ai_result_item_2` | 업무 검증 | - | 문서 목차별 결과는 DELIVERABLE_SECTION으로, VP 목차별 결과는 VP_SECTION으로 연결한다. 상신(REVIEW) 이후의 항목·문서에는 적용하지 않으며 DRAFT 개정 또는 새 개정에만 적용한다. 목차 번역(SECTION_TRANSLATION)은 같은 목차의 번역 칸(translated_title·translated_content)에 적용하며 다시 적용하면 이전 번역을 덮어쓴다. QIA 문항 응답(QIA_ANSWER)은 사용자가 적용하면 해당 프로세스의 q1_val~q10_val에 반영한다. |
| `ck_ai_result_item_type` | CHECK | `item_type` | CHECK (item_type IN ('REQUIREMENT','FRA_SCENARIO','IQ_TEST','OQ_TEST','PQ_TEST','DOCUMENT_SECTION','SECTION_TRANSLATION','QIA_ANSWER')) |
| `ck_ai_result_item_target_type` | CHECK | `target_entity_type` | CHECK (target_entity_type IS NULL OR target_entity_type IN ('REQUIREMENT','FRA_ITEM','IQ_ITEM','OQ_ITEM','PQ_ITEM','DELIVERABLE_SECTION','VP_SECTION','QIA_PROCESS')) |
| `ck_ai_result_item_score` | CHECK | `item_type, judgment_score` | CHECK ((judgment_score IS NULL OR (judgment_score >= 0 AND judgment_score <= 100)) AND (item_type <> 'QIA_ANSWER' OR judgment_score IS NOT NULL)) |

[↑ 맨 위로](#top)

---

<a id="table-ai_sensitive_detection"></a>
### 79. AI 전송 데이터 민감정보 검출 결과 (`ai_sensitive_detection`)

| 항목 | 정의 |
|---|---|
| 설명 | AI 생성 작업 또는 감사대응 챗봇 질문에서 AI 서비스로 보내기 전에 마스킹한 민감정보의 유형별 검출 건수 |
| Primary Key | `detection_id` |
| 주요 참조(FK) | `ai_job_id, chat_message_id, created_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1293 | 검출 ID | `detection_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 검출 결과 행 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1294 | AI 작업 ID | `ai_job_id` | `uuid` | N | Y | `ai_generation_job.ai_job_id` | N | - | N | Y | N | Y | 검출한 데이터를 보낸 AI 생성 작업. 챗봇 질문이면 NULL(ck_ai_sensitive_detection_source) | `00000000-0000-0000-0000-000000000001` |
| 1295 | 챗봇 질문 메시지 ID | `chat_message_id` | `uuid` | N | Y | `ai_chat_message.chat_message_id` | N | - | N | Y | N | Y | 검출한 데이터를 보낸 감사대응 챗봇 질문(sender_type=USER 행). AI 생성 작업이면 NULL(ck_ai_sensitive_detection_source) | - |
| 1296 | 검출 유형 | `detection_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 사용 값(참고 목록이며 CHECK로 제한하지 않음): EMAIL(이메일), PHONE(전화번호), RRN(주민등록번호), ORGANIZATION(고객사·공장·연구소 등 조직명), PERSON(이름). 검출 항목이 늘면 목록에 추가한다 | `EMAIL` |
| 1297 | 검출 건수 | `detected_count` | `integer` | N | N | - | Y | - | N | N | N | Y | 해당 유형의 검출 건수. 검사한 유형은 0건이어도 기록한다 | `2` |
| 1298 | 검출 규칙 버전 | `detector_version` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 검출·마스킹에 사용한 규칙 버전. 같은 버전 이름에 다른 규칙을 배포하지 않는다 | `MASK_RULE_v1` |
| 1299 | 검출 시각 | `detected_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | Y | N | Y | 검출을 수행한 시각 | `2026-10-16T01:00:00Z` |
| 1300 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-10-16T01:00:00Z` |
| 1301 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 생성 사용자. 자동·배치 처리는 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_ai_sensitive_detection_type` | UNIQUE | `ai_job_id, detection_type` | UNIQUE (ai_job_id, detection_type) |
| `uq_ai_sensitive_detection_chat_type` | UNIQUE | `chat_message_id, detection_type` | UNIQUE (chat_message_id, detection_type) |
| `ck_ai_sensitive_detection_source` | CHECK | `ai_job_id, chat_message_id` | CHECK ((ai_job_id IS NOT NULL AND chat_message_id IS NULL) OR (ai_job_id IS NULL AND chat_message_id IS NOT NULL)) |
| `ck_ai_sensitive_detection_count` | CHECK | `detected_count` | CHECK (detected_count >= 0) |
| `rule_ai_sensitive_detection_1` | 업무 검증 | - | 검출된 원래 값(이메일 주소·이름 등)과 마스킹 복원용 대응표는 저장하지 않고 유형별 건수만 저장한다. |
| `rule_ai_sensitive_detection_2` | 업무 검증 | `ai_job_id, chat_message_id, detection_type, detected_count` | 검사한 유형은 0건이어도 1행씩 기록한다. AI 생성 작업은 AI 서비스로 보내기 전에 저장을 마치며, 저장하지 못하면 전송하지 않는다(rule_ai_generation_job_4). 감사대응 챗봇은 질문 1건 동안 AI로 보낸 데이터의 유형별 건수를 모아, 그 질문의 답변 행을 저장하거나 마감할 때 같은 트랜잭션에서 저장한다(rule_ai_chat_message_3). chat_message_id는 sender_type=USER 행이어야 한다. |
| `rule_ai_sensitive_detection_3` | 업무 검증 | - | 행은 추가만 하고 수정·삭제하지 않는다. |

#### 업무 규칙

AI 생성 작업에서 AI 서비스로 보내는 데이터(시스템·프로젝트 정보, 이전 단계 산출물)는 보내기 전에 민감정보를 마스킹하고, 그 결과를 작업 × 유형 1행으로 기록한다. WAS→AI 전송은 작업당 한 번이므로 (ai_job_id, detection_type)은 유일하다. 목차·항목별 생성과 재시도는 AI 서비스 내부에서 처리하며 별도 검출 행을 만들지 않는다. 전송 구조가 바뀌어 작업당 여러 번 보내게 되면 전송 회차 컬럼을 추가한다. 업로드 파일은 현재 범위에서 AI 입력에 사용하지 않는다.

감사대응 챗봇은 같은 대화의 이전 답변과, AI 서비스가 그 질문의 조회 토큰으로 받아 간 조회 응답을 보내기 전에 마스킹한다. 사용자 질문은 마스킹하지 않는다(rule_ai_chat_message_3). 질문 1건 동안 가린 건수를 유형별로 합쳐 질문(sender_type=USER 메시지) × 유형 1행으로 기록하므로 (chat_message_id, detection_type)은 유일하다. AI로 보내지 않은 질문(서버가 먼저 차단한 질문 등)은 검출 행이 없다.

[↑ 맨 위로](#top)

---

<a id="table-ai_chat_session"></a>
### 80. AI 감사대응 챗봇 대화 (`ai_chat_session`)

| 항목 | 정의 |
|---|---|
| 설명 | 사용자가 한 프로젝트에서 연 AI 감사대응 챗봇 대화 1건과 종료 이력 |
| Primary Key | `chat_session_id` |
| 주요 참조(FK) | `project_id, user_id, login_session_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 물리 삭제하지 않고 ended_at으로 종료한다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1302 | 대화 ID | `chat_session_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 챗봇 대화 식별자. AI 서비스로는 같은 대화의 이전 메시지만 보낸다(rule_ai_chat_message_3) | `00000000-0000-0000-0000-000000000001` |
| 1303 | 프로젝트 ID | `project_id` | `uuid` | N | Y | `validation_project.project_id` | Y | - | N | Y | N | Y | 대화를 연 프로젝트. 조회·답변 범위는 이 프로젝트와 그 시스템(validation_project.system_id)으로 제한한다 | `00000000-0000-0000-0000-000000000001` |
| 1304 | 사용자 ID | `user_id` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 대화를 연 사용자. 대화와 그 기록은 이 사용자에게만 보여준다 | `00000000-0000-0000-0000-000000000001` |
| 1305 | 로그인 세션 ID | `login_session_id` | `uuid` | N | Y | `login_session.session_id` | Y | - | N | Y | N | Y | 대화를 연 로그인 세션. 그 세션의 user_id는 이 행의 user_id와 같아야 한다. 이 로그인이 끝나면 대화도 끝난다(rule_ai_chat_session_2) | `00000000-0000-0000-0000-000000000001` |
| 1306 | 종료 시각 | `ended_at` | `timestamptz` | N | N | - | N | - | N | Y | N | Y | 대화 종료 시각. 진행 중이면 NULL | `2026-11-12T01:30:00Z` |
| 1307 | 종료 사유 | `end_reason` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | USER_CLOSED=사용자가 채팅 종료, LOGIN_ENDED=로그인 세션 종료(로그아웃·미사용 시간 초과·최대 유지 시간 만료·강제 종료·비밀번호 변경·중복 로그인), ACCESS_REVOKED=프로젝트 조회 권한 상실 또는 프로젝트 삭제, AI_DISABLED=조직의 AI 기능 OFF. 진행 중이면 NULL | `USER_CLOSED` |
| 1308 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 대화 시작 시각 | `2026-11-12T01:00:00Z` |
| 1309 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 대화를 연 사용자. user_id와 같다(ck_ai_chat_session_creator) | `00000000-0000-0000-0000-000000000001` |
| 1310 | 수정시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-11-12T01:30:00Z` |
| 1311 | 수정자 ID | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 대화를 종료 처리한 요청의 사용자(채팅을 닫거나 로그아웃한 본인, 계정을 비활성화한 관리자 등). 정리 배치가 종료하면 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_ai_chat_session_open` | UNIQUE | `user_id, project_id, ended_at` | UNIQUE (user_id, project_id) WHERE ended_at IS NULL |
| `ck_ai_chat_session_end_state` | CHECK | `ended_at, end_reason` | CHECK ((ended_at IS NULL) = (end_reason IS NULL)) |
| `ck_ai_chat_session_end_reason` | CHECK | `end_reason` | CHECK (end_reason IS NULL OR end_reason IN ('USER_CLOSED','LOGIN_ENDED','ACCESS_REVOKED','AI_DISABLED')) |
| `ck_ai_chat_session_time` | CHECK | `created_at, ended_at` | CHECK (ended_at IS NULL OR ended_at >= created_at) |
| `ck_ai_chat_session_creator` | CHECK | `user_id, created_by` | CHECK (created_by = user_id) |
| `rule_ai_chat_session_1` | 업무 검증 | `user_id, login_session_id, project_id, ended_at, end_reason` | 서버는 요청마다 아래 항목을 순서대로 검사한다. 기존 대화에 대한 요청(질문·답변 확인·종료)은 ①~⑤를, 대화 열기(이어 보기 포함)는 ③~⑤를 검사한 뒤 rule_ai_chat_session_3으로 처리한다. ① 요청 사용자가 user_id와 같아야 하며, 다르면 요청만 거부하고 대화는 바꾸지 않는다. ② 대화가 진행 중(ended_at IS NULL)이고 login_session_id가 요청의 로그인 세션, project_id가 요청한 프로젝트와 같아야 한다. ③ 로그인 세션이 진행 중이어야 한다(rule_login_session_3). ④ 프로젝트가 삭제되지 않았고(deleted_at IS NULL) 사용자가 그 프로젝트의 조회 권한을 가져야 한다(access_permission_grant의 유효 권한). ⑤ 판정 기준 조직(rule_ai_generation_job_3과 같은 기준)의 ai_enabled가 TRUE여야 한다. ④·⑤를 통과하지 못하면 요청을 거부하고, 그 사용자가 그 프로젝트에서 연 진행 중 대화를 ACCESS_REVOKED·AI_DISABLED로 종료하며, 질문 요청이었으면 질문을 저장하지 않는다. 프로젝트의 진행·종료 상태는 제한하지 않는다. |
| `rule_ai_chat_session_2` | 업무 검증 | `login_session_id, ended_at, end_reason` | login_session을 종료하는 트랜잭션(LOGOUT·IDLE_TIMEOUT·EXPIRED·FORCED·PASSWORD_CHANGED·DUPLICATE_LOGIN)에서 그 로그인으로 연 진행 중 대화를 LOGIN_ENDED로 함께 종료하며 ended_at은 login_session.ended_at과 같다. |
| `rule_ai_chat_session_3` | 업무 검증 | `user_id, project_id, login_session_id` | 대화 열기는 요청의 login_session 행을 잠근 뒤 처리한다. 로그인 세션은 진행 중이고 그 user_id가 요청 사용자와 같아야 한다. 같은 사용자·프로젝트의 진행 중 대화가 현재 로그인의 것이면 그 대화와 기록을 이어서 보여준다. 이전 로그인의 대화가 남아 있으면(정상적으로는 rule_ai_chat_session_2로 이미 종료됨) 그 로그인의 ended_at(없으면 현재 시각)으로 LOGIN_ENDED 종료한 뒤 새 대화를 만든다. 동시에 들어온 열기 요청은 잠금으로 직렬화해 대화를 하나만 만든다. |
| `rule_ai_chat_session_4` | 업무 검증 | `ended_at` | 종료된 대화는 다시 열지 않으며 새 질문을 저장하지 않는다. 화면에는 요청 사용자의 진행 중 대화만 보여주고, 다른 사용자의 대화와 종료된 대화의 기록은 보여주지 않는다. 지난 대화를 보는 화면은 현재 범위에 없다. |
| `rule_ai_chat_session_5` | 업무 검증 | - | 대화 시작은 CREATE, 대화 종료는 종료 사유와 관계없이 UPDATE로 Audit Trail(menu_code=PROJECT)에 기록한다. 행위자는 종료를 처리한 요청의 사용자이며, 정리 배치가 종료하면 SYSTEM_PROCESS로 기록한다. |

#### 업무 규칙

사용자·프로젝트별 진행 중 대화는 하나다. 대화는 로그인 세션에 묶이며, 채팅 종료나 로그인 종료 후 다시 접속하면 새 대화로 시작하고 이전 기록은 보여주지 않는다. 로그인 종료 시 대화를 함께 종료하기 위해 (login_session_id) WHERE ended_at IS NULL 조건부 인덱스를 둔다.

[↑ 맨 위로](#top)

---

<a id="table-ai_chat_message"></a>
### 81. AI 감사대응 챗봇 메시지 (`ai_chat_message`)

| 항목 | 정의 |
|---|---|
| 설명 | 챗봇 대화의 사용자 질문 1건 또는 챗봇 답변 1건 |
| Primary Key | `chat_message_id` |
| 주요 참조(FK) | `chat_session_id, question_message_id, created_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 수정·삭제하지 않는다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1312 | 메시지 ID | `chat_message_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 메시지 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1313 | 대화 ID | `chat_session_id` | `uuid` | N | Y | `ai_chat_session.chat_session_id` | Y | - | N | Y | N | Y | 메시지가 속한 대화 | `00000000-0000-0000-0000-000000000001` |
| 1314 | 메시지 순번 | `message_number` | `integer` | N | N | - | Y | - | N | N | N | Y | 대화 안에서 1부터 증가한다. 대화 행을 잠근 뒤 발급한다 | `1` |
| 1315 | 발신 구분 | `sender_type` | `varchar(10)` | N | N | - | Y | - | N | N | N | Y | USER=사용자 질문, BOT=챗봇 답변 | `USER` |
| 1316 | 질문 메시지 ID | `question_message_id` | `uuid` | N | Y | `ai_chat_message.chat_message_id` | N | - | Y | Y | N | Y | BOT 행에서 필수: 이 답변이 답한 같은 대화의 USER 행. 질문 1건에 답변은 1건이다. USER 행은 NULL | `00000000-0000-0000-0000-000000000001` |
| 1317 | 내용 | `content` | `text` | N | N | - | Y | - | N | N | Y | N | USER: 사용자가 입력한 원문. BOT: 화면에 표시한 답변 또는 안내 문구이며 AI 답변은 고객사명·사람 이름 토큰을 원래 값으로 되돌린 값이다(이메일·전화번호·주민번호 토큰은 되돌리지 않으며, 마스킹된 원문은 masked_response). 개인정보가 들어갈 수 있어 민감 정보로 분류하며 Audit JSON에 넣지 않는다 | `OQ-003 시험 결과를 알려줘` |
| 1318 | 응답 유형 | `response_type` | `varchar(20)` | N | N | - | N | - | N | N | N | Y | BOT만: ANSWER=근거가 있는 답변, REFUSED=부적절한 요청 안내(비속어, 차별·혐오 표현, 민감정보 조회, 권한 우회 등), OUT_OF_SCOPE=지원하는 질문 범위 안내, NEED_MORE_INFO=근거 부족·불명확한 질문에 대한 추가 정보 요청, FAILED=처리 실패. USER 행은 NULL | `ANSWER` |
| 1319 | 응답 결정 주체 | `response_source` | `varchar(10)` | N | N | - | N | - | N | N | N | Y | BOT만: AI=AI 서비스의 응답 결과로 답한 것, SERVER=AI 응답 결과를 쓰지 않고 서버가 정한 것(AI 호출 전 차단, 호출 실패, 근거 검사 실패에 따른 대체). USER 행은 NULL | `AI` |
| 1320 | AI 모델명 | `model_name` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | AI 서비스가 응답한 경우 사용한 모델 식별자. ai_generation_job.model_name과 같은 규칙(날짜가 포함된 고정 버전명, 미확인 시 NULL) | - |
| 1321 | 프롬프트 버전 | `prompt_version` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | AI 서비스가 응답한 경우 사용한 프롬프트 템플릿 버전(WAS↔AI 규약 항목). AI 응답을 받았으면 필수. 같은 버전 이름에 다른 프롬프트를 배포하지 않는다 | `AUDIT_CHAT_v1` |
| 1322 | 마스킹 응답 원문 | `masked_response` | `text` | N | N | - | N | - | N | N | Y | N | AI 서비스가 반환한 응답 원문(근거 목록 포함)을 마스킹된 상태 그대로 보관한다. AI 응답을 받았으면 필수이며, 서버가 다른 문구로 대체한 답변(rule_ai_chat_message_5)도 보관한다. 마스킹 복원용 대응표는 저장하지 않는다. 감사 시 원본으로 볼 기준(이 값 또는 content)은 ai_generation_job.masked_response와 같이 결정 대기 | - |
| 1323 | 전송 근거 목록 | `sent_source_refs` | `jsonb` | N | N | - | N | - | N | N | N | Y | BOT만: 이 질문의 조회 토큰으로 WAS 조회 API가 AI에 돌려준 업무 행. [{entity_type,entity_id,version,revision_number}] 배열이며 값은 ai_chat_citation의 cited_entity_type·cited_entity_id·cited_version·cited_revision_number와 같은 형식이다. 질문을 AI로 보냈으면 필수이고 AI가 조회하지 않았거나 조회 결과가 없으면 빈 배열이다. 질문을 AI로 보내지 않았으면 NULL이며, AI로 보낸 뒤 서버 장애로 NO_RESPONSE 마감한 행은 NULL일 수 있다. 근거 검사(rule_ai_chat_citation_2)의 기준이다 | `[{"entity_type":"OQ_EXECUTION","entity_id":"00000000-0000-0000-0000-000000000001","version":"1-1","revision_number":1}]` |
| 1324 | 오류 코드 | `error_code` | `varchar(50)` | N | N | - | N | - | N | N | N | Y | FAILED이면 필수, 그 외 NULL. 예: AI_ERROR=AI 호출 오류, LLM_TIMEOUT=응답시간 초과, STREAM_INTERRUPTED=답변 수신 중 끊김, NO_RESPONSE=답변 없이 응답 제한 시간 초과, CITATION_INVALID=근거 검사 실패, MASKING_FAILED=마스킹 실패로 질문을 보내지 않음 | `LLM_TIMEOUT` |
| 1325 | 오류 메시지 | `error_message` | `text` | N | N | - | N | - | N | N | N | Y | FAILED 상세 메시지. 비밀정보·민감정보를 넣지 않는다 | `모델 응답시간 초과` |
| 1326 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 저장 시각 | `2026-11-12T01:00:00Z` |
| 1327 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 대화 사용자(BOT 행도 같다). 정리 배치가 마감한 FAILED 행은 SYSTEM 계정의 user_id를 저장 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_ai_chat_message_number` | UNIQUE | `chat_session_id, message_number` | UNIQUE (chat_session_id, message_number) |
| `uq_ai_chat_message_answer` | UNIQUE | `question_message_id` | UNIQUE (question_message_id) |
| `ck_ai_chat_message_number` | CHECK | `message_number` | CHECK (message_number >= 1) |
| `ck_ai_chat_message_sender` | CHECK | `sender_type` | CHECK (sender_type IN ('USER','BOT')) |
| `ck_ai_chat_message_response_type` | CHECK | `response_type` | CHECK (response_type IS NULL OR response_type IN ('ANSWER','REFUSED','OUT_OF_SCOPE','NEED_MORE_INFO','FAILED')) |
| `ck_ai_chat_message_source` | CHECK | `response_source` | CHECK (response_source IS NULL OR response_source IN ('AI','SERVER')) |
| `ck_ai_chat_message_fields` | CHECK | `sender_type, question_message_id, response_type, response_source, model_name, prompt_version, masked_response, sent_source_refs, error_code, error_message` | CHECK ((sender_type = 'USER' AND question_message_id IS NULL AND response_type IS NULL AND response_source IS NULL AND model_name IS NULL AND prompt_version IS NULL AND masked_response IS NULL AND sent_source_refs IS NULL AND error_code IS NULL AND error_message IS NULL) OR (sender_type = 'BOT' AND question_message_id IS NOT NULL AND response_type IS NOT NULL AND response_source IS NOT NULL)) |
| `ck_ai_chat_message_failed` | CHECK | `response_type, error_code, error_message` | CHECK (response_type IS NULL OR ((response_type = 'FAILED') = (error_code IS NOT NULL) AND (response_type = 'FAILED' OR error_message IS NULL))) |
| `ck_ai_chat_message_ai_response` | CHECK | `response_source, model_name, prompt_version, masked_response, sent_source_refs` | CHECK ((prompt_version IS NULL) = (masked_response IS NULL) AND (model_name IS NULL OR prompt_version IS NOT NULL) AND (prompt_version IS NULL OR sent_source_refs IS NOT NULL) AND (response_source IS NULL OR response_source <> 'AI' OR prompt_version IS NOT NULL)) |
| `ck_ai_chat_message_answer_source` | CHECK | `response_type, response_source` | CHECK (response_type IS NULL OR ((response_type <> 'ANSWER' OR response_source = 'AI') AND (response_type <> 'FAILED' OR response_source = 'SERVER'))) |
| `rule_ai_chat_message_1` | 업무 검증 | `question_message_id` | question_message_id는 같은 대화(chat_session_id)의 USER 행이어야 한다. |
| `rule_ai_chat_message_2` | 업무 검증 | `chat_session_id, message_number, sender_type` | 질문은 대화 행을 잠근 트랜잭션에서 rule_ai_chat_session_1을 검사한 뒤 저장한다. 답변 없이 응답 제한 시간을 넘긴 질문이 있으면 먼저 rule_ai_chat_message_6에 따라 마감하고, 그래도 답변을 기다리는 질문이 있으면 새 질문을 거부한다. 통과하면 message_number를 발급해 USER 행을 저장한다. AI 호출 동안에는 잠금을 잡고 있지 않는다. |
| `rule_ai_chat_message_3` | 업무 검증 | `response_type, response_source` | 질문 1건당 WAS→AI 질문 전송은 한 번이며 재시도는 AI 서비스 내부에서 처리하고 최종 결과 또는 실패만 기록한다. WAS는 질문과 같은 대화의 이전 메시지를 그 질문에만 유효한 조회 토큰과 함께 보내고, AI 서비스는 답변에 필요한 근거 데이터를 이 토큰으로 WAS 조회 API를 불러 가져간다(rule_ai_chat_message_7). 조회 API는 조회마다 질문한 사용자의 로그인 세션과 메뉴·프로젝트 권한을 다시 확인하고 대화 프로젝트와 그 시스템의 데이터만 돌려준다. 삭제된 행은 주지 않고 폐기 항목은 사용 상태와 함께 주며, 개정 관리 대상은 최신 작성본(is_current_version)을 승인 상태와 함께 준다(승인 전 개정 포함). 근거로 저장할 수 있는 행은 rule_ai_chat_citation_3을 만족하는 행뿐이다. 다른 대화의 메시지는 보내지 않는다. 업로드 파일(FDS·DDS 원본, VA 첨부, 증적 등)의 내용은 현재 범위에서 보내지 않고 해당 업무 행의 등록 정보만 보낸다. 조회 API가 AI에 돌려준 행은 답변 행의 sent_source_refs에 남긴다. 사용자 질문은 마스킹하지 않고 입력한 그대로 보내므로 질문에 적은 개인정보도 그대로 전달된다. 같은 대화의 이전 답변은 고객사명·사람 이름을 다시 마스킹해 보내고, 조회 응답은 고객사명·사람 이름·이메일·전화번호·주민번호를 마스킹해 보낸다(ID·일시 값 제외). 마스킹하지 못하면 그 데이터를 보내지 않으며, 질문을 보내지 못했으면 FAILED(SERVER, error_code=MASKING_FAILED)로 마감한다. 질문 1건 동안 가린 건수는 ai_sensitive_detection(chat_message_id=이 질문)에 기록한다(rule_ai_sensitive_detection_2). 서버가 AI 호출 전에 부적절한 요청으로 판단한 질문은 AI로 보내지 않고 REFUSED(SERVER) 답변을 저장한다. |
| `rule_ai_chat_message_4` | 업무 검증 | `question_message_id, sender_type` | 답변은 대화 행을 다시 잠근 트랜잭션에서 BOT 행과 근거(ai_chat_citation)를 함께 저장한다. 질문이 대화 종료 전에 저장되었으면 그 뒤 대화가 종료되어도 답변 행을 저장한다. 조직 AI 기능이 OFF로 바뀌어도 이미 처리 중인 답변은 완료까지 허용한다(rule_ai_generation_job_3). |
| `rule_ai_chat_message_5` | 업무 검증 | `response_type, response_source, masked_response` | ANSWER는 근거가 1건 이상이어야 한다. AI가 근거 없이 답하면 AI 문구를 보여주지 않고 NEED_MORE_INFO(SERVER)로 저장한다. 근거 중 하나라도 rule_ai_chat_citation_2·3 검사를 통과하지 못하면 AI 문구를 보여주지 않고 FAILED(SERVER, error_code=CITATION_INVALID)로 저장한다. 두 경우 모두 AI 응답은 masked_response에 보관한다. |
| `rule_ai_chat_message_6` | 업무 검증 | `response_type, error_code, created_by` | AI 호출 오류·응답시간 초과는 FAILED 답변 행으로 마감한다. 서버 장애 등으로 답변 없이 응답 제한 시간을 넘긴 질문은 그 대화의 다음 요청(created_by=대화 사용자) 또는 정리 배치(created_by=SYSTEM 계정)가 FAILED(SERVER, error_code=NO_RESPONSE)로 마감하며, 마감한 뒤 도착한 AI 응답은 저장하지 않는다(uq_ai_chat_message_answer). 답변을 나누어 받는 경우(스트리밍) 완성된 최종 답변만 저장하고 수신이 끊기면 FAILED(error_code=STREAM_INTERRUPTED)로 저장한다. |
| `rule_ai_chat_message_7` | 업무 검증 | `chat_session_id` | 조회 토큰은 질문 1건에만 유효하며 다른 사용자·대화와 공유하지 않는다. 답변 스트림이 끝나거나 끊기거나 실패하면 폐기하고, 조회 중 질문한 사용자의 세션이 무효(로그아웃·만료·잠금 등)가 되면 즉시 폐기한다. 질문 1건의 동시·누적 조회 횟수에는 상한(운영 설정값)이 있다. AI 서비스는 대화 내용을 저장하지 않으며 같은 대화의 이전 메시지를 질문마다 다시 받는다. 질문별로 AI에 돌려준 근거 목록·검출 건수·마스킹 복원 정보는 그 질문의 답변 행을 저장하거나 마감할 때까지 유지하며, 마스킹 복원 정보는 DB에 저장하지 않는다. DB의 메시지 행은 감사 기록으로 보존한다. |
| `rule_ai_chat_message_8` | 업무 검증 | `content, masked_response` | 행은 추가만 하고 수정·삭제하지 않는다. 행을 저장할 때 CREATE를 Audit Trail(menu_code=PROJECT, 정리 배치가 저장하면 SYSTEM_PROCESS)에 기록하며, 대화 내용(content·masked_response)은 Audit JSON에 넣지 않는다(Audit=N). |
| `rule_ai_chat_message_9` | 업무 검증 | - | 답변 확인(polling)·스트림 유지 요청은 login_session.last_seen_at을 갱신하지 않는다. 사용자가 직접 한 대화 열기·질문·종료 요청만 사용 활동으로 본다. |

#### 업무 규칙

질문 1건에 답변 1건을 저장하며, 답변을 기다리는 질문이 있으면 새 질문을 받지 않는다. REFUSED·OUT_OF_SCOPE와 서버가 정한 NEED_MORE_INFO·FAILED는 서버 설정으로 관리하는 안내 문구를 표시하고, 표시한 문구를 content에 저장한다. 응답 제한 시간은 운영 설정값으로 관리한다.

[↑ 맨 위로](#top)

---

<a id="table-ai_chat_citation"></a>
### 82. AI 감사대응 챗봇 답변 근거 (`ai_chat_citation`)

| 항목 | 정의 |
|---|---|
| 설명 | 챗봇 답변이 근거로 인용한 업무 기록의 개정·버전·위치 |
| Primary Key | `chat_citation_id` |
| 주요 참조(FK) | `chat_message_id, created_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존. 행을 수정·삭제하지 않는다 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1328 | 근거 ID | `chat_citation_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 답변 근거 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1329 | 답변 메시지 ID | `chat_message_id` | `uuid` | N | Y | `ai_chat_message.chat_message_id` | Y | - | N | Y | N | Y | 근거를 단 답변(sender_type=BOT, response_type=ANSWER 행) | `00000000-0000-0000-0000-000000000001` |
| 1330 | 표시 순서 | `citation_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 답변 안 근거 표시 순서. 1부터 | `1` |
| 1331 | 근거 대상 유형 | `cited_entity_type` | `varchar(50)` | N | N | - | Y | - | N | Y | N | Y | 근거로 인용한 업무 기록의 유형. 허용 유형과 근거로 쓸 수 있는 행은 업무 규칙의 표를 따른다 | `DELIVERABLE_REVISION` |
| 1332 | 근거 대상 ID | `cited_entity_id` | `uuid` | N | N | - | Y | - | N | Y | N | Y | 대상 유형 테이블의 특정 행 PK(개정 관리 대상은 개정 행 PK). 다형 참조이므로 실제 FK가 아니다 | `00000000-0000-0000-0000-000000000001` |
| 1333 | 인용 버전 | `cited_version` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 인용 당시 대상의 버전. 결재 대상 버전과 같은 형식(workflow_instance 업무 규칙의 범위별 target_version 형식)이며 유형별 값은 업무 규칙의 표를 따른다. VALIDATION_PROJECT만 NULL(ck_ai_chat_citation_version) | `v1.0` |
| 1334 | 인용 개정 순번 | `cited_revision_number` | `integer` | N | N | - | N | - | N | N | N | Y | 인용 당시 대상의 개정 순번. 유형별 값은 업무 규칙의 표를 따르며 VALIDATION_PROJECT만 NULL(ck_ai_chat_citation_version) | `2` |
| 1335 | 인용 위치 | `cited_location` | `varchar(500)` | N | N | - | N | - | N | N | N | Y | 대상 안의 위치를 화면 표시 문자열로 저장한다(예: 문서 목차 '3.2 접근 권한', 시험 절차 'Step 3'). 대상 화면으로의 이동은 cited_entity_type·cited_entity_id로 한다 | `3.2 접근 권한` |
| 1336 | 생성시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 저장 시각 | `2026-11-12T01:00:00Z` |
| 1337 | 생성자 ID | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | 답변 행의 created_by와 같다 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_ai_chat_citation_order` | UNIQUE | `chat_message_id, citation_order` | UNIQUE (chat_message_id, citation_order) |
| `ck_ai_chat_citation_order` | CHECK | `citation_order` | CHECK (citation_order >= 1) |
| `ck_ai_chat_citation_type` | CHECK | `cited_entity_type` | CHECK (cited_entity_type IN ('VALIDATION_PROJECT','SYSTEM_ASSET_REVISION','VP_PLAN','QIA_MODULE_ITEM','VENDOR_AUDIT','REQUIREMENT','FDS_SPEC','DDS_SPEC','DQ_ITEM','FRA_ITEM','IQ_ITEM','OQ_ITEM','PQ_ITEM','IQ_EXECUTION','OQ_EXECUTION','PQ_EXECUTION','VSR_ASSESSMENT','DEVIATION_ACTION_ROUND','DEVIATION_COMPLETION_REVISION','DELIVERABLE_REVISION')) |
| `ck_ai_chat_citation_version` | CHECK | `cited_entity_type, cited_version, cited_revision_number` | CHECK ((cited_entity_type = 'VALIDATION_PROJECT') = (cited_version IS NULL) AND (cited_version IS NULL) = (cited_revision_number IS NULL)) |
| `ck_ai_chat_citation_revision` | CHECK | `cited_revision_number` | CHECK (cited_revision_number IS NULL OR cited_revision_number >= 1) |
| `rule_ai_chat_citation_1` | 업무 검증 | `chat_message_id` | chat_message_id는 sender_type=BOT, response_type=ANSWER 행이어야 하며 그 답변 행과 같은 트랜잭션에서 저장한다(rule_ai_chat_message_4). |
| `rule_ai_chat_citation_2` | 업무 검증 | `cited_entity_type, cited_entity_id, cited_version, cited_revision_number` | 대상은 허용 유형의 실제 행이며, 대화 project_id의 업무 기록이거나 그 프로젝트가 현재 기준으로 채택한 시스템 승인 이력이어야 한다. 삭제된 대상과 다른 프로젝트의 기록은 허용하지 않으며, 답변 행의 sent_source_refs(이번 질문에서 조회 API가 AI에 돌려준 행)에 같은 대상·버전으로 들어 있어야 한다. cited_version·cited_revision_number는 저장 시점 대상 행의 값과 같아야 한다. |
| `rule_ai_chat_citation_3` | 업무 검증 | `cited_entity_type, cited_entity_id` | 승인 완료되고 현재 유효한 기록만 근거로 쓰며 유형별 기준은 업무 규칙의 표를 따르고 저장 시점에 다시 검사한다. 개정 관리 대상은 같은 논리 항목의 승인 완료 개정 중 개정 순번이 가장 큰 개정을 쓰고 is_current_version(최신 작성본)으로 판단하지 않는다. 작성중·검토중·승인중·반려·취소 개정, 폐기된 항목, 승인 유효성을 상실한 문서 개정은 쓰지 않는다. 예외: VALIDATION_PROJECT는 승인·개정 대상이 아니므로 승인 조건을 적용하지 않는다. SYSTEM_ASSET_REVISION은 시스템의 더 최신 승인 개정이 있어도 프로젝트가 현재 기준으로 채택한 승인 이벤트만 쓴다. 시험 수행은 회차별 현재 유효 결과(is_current_revision=TRUE)가 승인 완료일 때만 쓴다. |
| `rule_ai_chat_citation_4` | 업무 검증 | - | 저장 후 대상에 새 개정이 승인되거나 폐기되어도 이 행은 바꾸지 않는다(당시 근거 보존). VALIDATION_PROJECT의 인용 당시 값은 그 프로젝트 행의 Audit Trail 변경 이력으로 확인한다. 행은 추가만 하며 저장할 때 CREATE를 Audit Trail(menu_code=PROJECT)에 기록한다. |

#### 업무 규칙

근거 대상 유형별 기준:

| cited_entity_type | 대상 행 | 근거로 쓸 수 있는 행 | cited_version | cited_revision_number |
|---|---|---|---|---|
| VALIDATION_PROJECT | validation_project.project_id | 대화의 project_id와 같은 행. 승인·개정 대상이 아니다 | NULL | NULL |
| SYSTEM_ASSET_REVISION | system_asset_revision.system_revision_id | 프로젝트 현재 기준의 승인 이벤트(validation_project.current_system_baseline_id → project_system_baseline.system_revision_id, action_type=APPROVE). 시스템이 폐기(lifecycle_status=DISPOSED)되었으면 쓰지 않는다. 시스템 정보는 system_asset이 아니라 이 행의 asset_snapshot에서 조회한다. 프로젝트가 채택한 기준이므로 인벤토리 메뉴 권한은 따로 요구하지 않는다 | revision_number(문자열) | revision_number |
| VP_PLAN · QIA_MODULE_ITEM · VENDOR_AUDIT · REQUIREMENT · FDS_SPEC · DDS_SPEC · DQ_ITEM · FRA_ITEM | 각 테이블의 개정 행 PK | 같은 논리키(vp_key·module_key·audit_key·requirement_key·fds_key·dds_key·dq_item_key·fra_item_key)의 status=APPROVED 개정 중 revision_number가 가장 큰 행. 같은 논리키의 어느 개정도 lifecycle_status=DISPOSED가 아니어야 한다 | version | revision_number |
| IQ_ITEM · OQ_ITEM · PQ_ITEM | 각 시험 항목의 프로토콜 개정 행 PK | 같은 item_key의 protocol_status=APPROVED 개정 중 revision_number가 가장 큰 행. 같은 item_key의 어느 개정도 is_disposed=TRUE가 아니어야 한다 | version | revision_number |
| IQ_EXECUTION · OQ_EXECUTION · PQ_EXECUTION | 각 수행 테이블의 execution_id | 시험 항목이 위 IQ_ITEM·OQ_ITEM·PQ_ITEM 기준을 만족하는 개정이고, is_current_revision=TRUE이며 record_status=APPROVED인 행. 과거 회차의 승인된 결과도 쓸 수 있다 | {attempt_no}-{record_revision} | record_revision |
| VSR_ASSESSMENT | vsr_assessment.vsr_id | 같은 (project_id, vsr_no)의 status=APPROVED 개정 중 revision_number가 가장 큰 행이며 deleted_at IS NULL | version | revision_number |
| DEVIATION_ACTION_ROUND | deviation_action_round.action_round_id | approval_status=APPROVED인 조치 회차 개정(회차별 1건, uq_deviation_action_approved). 일탈이 삭제되지 않아야 한다 | ACTION-{round_number}-{revision_number} | revision_number |
| DEVIATION_COMPLETION_REVISION | deviation_completion_revision.completion_revision_id | approval_status=APPROVED인 종결 보고 개정(일탈별 1건, uq_deviation_completion_approved). 일탈이 삭제되지 않아야 한다 | COMPLETE-{조치 회차}-{revision_number} 또는 CLOSE-{조치 회차}-{revision_number} | revision_number |
| DELIVERABLE_REVISION | deliverable_revision.document_revision_id | 같은 document_id의 approval_status=APPROVED 개정 중 revision_number가 가장 큰 행이며 invalidated_at IS NULL이고 rule_deliverable_revision_4의 현재 유효성 판단(invalidated_at·재승인 사유)에서 유효한 행 | version | revision_number |

목차·시험 절차·QIA 프로세스 등 하위 항목은 상위 개정을 근거 대상으로 하고 위치를 cited_location에 적는다. 공용 규정·라이브러리는 대화 프로젝트와 그 시스템의 범위 밖이므로 근거 대상이 아니다.

[↑ 맨 위로](#top)

---

## Regulation

<a id="table-regulatory_source"></a>
### 83. 규정 근거 문서 (`regulatory_source`)

| 항목 | 정의 |
|---|---|
| 설명 | URS·FRA·라이브러리에서 참조하는 규정·지침·SOP의 문서판 |
| Primary Key | `regulatory_source_id` |
| 주요 참조(FK) | `file_id, verified_by, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1338 | 규정 문서 ID | `regulatory_source_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1339 | 문서 코드 | `source_code` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 문서 코드 | `REF-001` |
| 1340 | 문서 유형 | `source_type` | `varchar(30)` | N | N | - | Y | - | N | N | N | Y | REGULATION / GUIDELINE / INTERNAL_SOP | `GUIDELINE` |
| 1341 | 문서명 | `title` | `varchar(255)` | N | N | - | Y | - | N | N | N | Y | 문서명 | `검토용 기준 문서` |
| 1342 | 판본/개정 | `edition` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 판본/개정 | `Rev.1` |
| 1343 | 발행기관/부서 | `issuing_body` | `varchar(200)` | N | N | - | N | - | N | N | N | Y | 발행기관/부서 | `품질보증팀` |
| 1344 | 발행일 | `published_date` | `date` | N | N | - | N | - | N | Y | N | Y | 발행기관이 이 판본을 발행한 날짜. 같은 문서의 최신 판본을 판단하는 기준(rule_regulatory_source_4) | `2022-07-01` |
| 1345 | 출처 URL | `source_url` | `text` | N | N | - | N | - | N | N | N | Y | 출처 URL | `https://example.com/reference` |
| 1346 | 원본 첨부 ID | `file_id` | `uuid` | N | Y | `file_asset.file_id` | N | - | N | Y | N | Y | file_asset.file_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1347 | 적용 시작일 | `effective_from` | `date` | N | N | - | N | - | N | N | N | Y | 적용 시작일 | `2026-09-01` |
| 1348 | 적용 종료일 | `effective_to` | `date` | N | N | - | N | - | N | N | N | Y | 적용 종료일 | `2026-09-01` |
| 1349 | 검토 상태 | `status` | `varchar(20)` | N | N | - | Y | `'DRAFT'` | N | N | N | Y | DRAFT / VERIFIED / RETIRED | `DRAFT` |
| 1350 | 확인자 ID | `verified_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1351 | 확인 시각 | `verified_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 확인 시각 | `2026-09-01T00:00:00Z` |
| 1352 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1353 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1354 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 1355 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_regulatory_source_1` | UNIQUE | `source_code, edition` | UNIQUE(source_code,edition) |
| `rule_regulatory_source_1` | 업무 검증 | `source_code, edition` | 다른 언어판은 별도 source_code로 식별한다 |
| `rule_regulatory_source_2` | 업무 검증 | - | VERIFIED이면 확인자·시각 및 URL/원본 첨부 중 하나가 필요하다. 적용 종료일은 시작일 이전일 수 없다. |
| `rule_regulatory_source_3` | 업무 검증 | - | 새 판본은 새 행으로 등록한다. 승인된 업무가 참조한 문서판은 삭제하거나 새 내용으로 덮어쓰지 않는다. |
| `rule_regulatory_source_4` | 업무 검증 | `source_code, published_date` | 같은 source_code의 판본 중 발행일이 가장 늦은 행을 최신 판본으로 본다. 판본 이름(edition)의 문자 순서로 최신을 판단하지 않는다. 규정·가이드라인(REGULATION·GUIDELINE)은 발행일을 입력해야 한다. |
| `ck_regulatory_source_type` | CHECK | `source_type` | CHECK (source_type IN ('REGULATION','GUIDELINE','INTERNAL_SOP')) |
| `ck_regulatory_source_status` | CHECK | `status` | CHECK (status IN ('DRAFT','VERIFIED','RETIRED')) |

#### 업무 규칙

규정 근거는 재사용 기준 데이터로 관리한다. 수기 근거는 문서판과 조항을 확인한 후 연결하며, 검증 완료 상태는 확인자와 확인 시각을 기록한 경우에만 부여한다.

[↑ 맨 위로](#top)

---

<a id="table-regulatory_clause"></a>
### 84. 규정 조항 (`regulatory_clause`)

| 항목 | 정의 |
|---|---|
| 설명 | 규정 근거 문서판에 속한 조항의 원문과 표시용 요약 |
| Primary Key | `regulatory_clause_id` |
| 주요 참조(FK) | `regulatory_source_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1356 | 조항 ID | `regulatory_clause_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1357 | 규정 문서 ID | `regulatory_source_id` | `uuid` | N | Y | `regulatory_source.regulatory_source_id` | Y | - | N | Y | N | Y | regulatory_source.regulatory_source_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1358 | 조항 코드 | `clause_code` | `varchar(100)` | N | N | - | Y | - | N | N | N | Y | 조항 코드 | `4.1` |
| 1359 | 조항 제목 | `title` | `varchar(255)` | N | N | - | N | - | N | N | N | Y | 조항 제목 | `접근 관리` |
| 1360 | 조항 요약 | `summary` | `text` | N | N | - | N | - | N | N | N | Y | 조항 내용을 한두 줄로 설명한 글. 사용자가 요구사항의 근거 조항을 고르거나 볼 때 원문을 열지 않아도 내용을 알 수 있게 화면에 표시한다. AI 문서 생성에는 사용하지 않는다. 선택 입력이며 원문과 요약 중 하나는 있어야 한다(ck_regulatory_clause_text) | `해당 업무에 적용할 요구사항 요약` |
| 1361 | 조항 원문 | `clause_text` | `text` | N | N | - | N | - | N | N | N | Y | 조항 전체 원문 글. 조(예: 11.10) 단위로 저장하며 AI가 문서를 생성할 때 참고한다. 저작권 때문에 원문을 제공할 수 없는 자료는 비워 두고 요약만 둘 수 있다(ck_regulatory_clause_text) | `Persons who use closed systems to create, modify, maintain, or transmit electronic records shall employ procedures and controls ...` |
| 1362 | 원문 위치 | `source_locator` | `text` | N | N | - | N | - | N | N | N | Y | 원문 위치 | `제4장 1절` |
| 1363 | 표시 순서 | `sort_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 표시 순서 | `1` |
| 1364 | 사용 여부 | `is_active` | `boolean` | N | N | - | Y | `TRUE` | N | N | N | Y | 사용 여부 | `TRUE` |
| 1365 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1366 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1367 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 1368 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_regulatory_clause_1` | UNIQUE | `regulatory_source_id, clause_code` | UNIQUE(regulatory_source_id,clause_code) |
| `ck_regulatory_clause_sort_order` | CHECK | `sort_order` | CHECK (sort_order >= 1) |
| `ck_regulatory_clause_text` | CHECK | `clause_text, summary` | CHECK ((clause_text IS NOT NULL AND length(trim(clause_text)) > 0) OR (summary IS NOT NULL AND length(trim(summary)) > 0)) |
| `rule_regulatory_clause_2` | 업무 검증 | - | 신규 선택은 VERIFIED 문서판의 활성 조항을 사용한다. 이미 승인에 사용한 조항이 비활성화되어도 과거 참조를 유지한다. |

[↑ 맨 위로](#top)

---

<a id="table-requirement_regulation"></a>
### 85. 요구사항 규정 근거 (`requirement_regulation`)

| 항목 | 정의 |
|---|---|
| 설명 | 업무 항목과 적용 규정 조항의 복수 연결 |
| Primary Key | `requirement_regulation_id` |
| 주요 참조(FK) | `requirement_id, regulatory_clause_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1369 | 근거 연결 ID | `requirement_regulation_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1370 | 업무 항목 ID | `requirement_id` | `uuid` | N | Y | `requirement.requirement_id` | Y | - | N | Y | N | Y | requirement.requirement_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1371 | 규정 조항 ID | `regulatory_clause_id` | `uuid` | N | Y | `regulatory_clause.regulatory_clause_id` | Y | - | N | Y | N | Y | regulatory_clause.regulatory_clause_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1372 | 적용 근거 | `application_note` | `text` | N | N | - | N | - | N | N | N | Y | 적용 근거 | `접근권한 요구사항에 적용` |
| 1373 | 인용 문구 | `citation_snapshot` | `text` | N | N | - | Y | - | N | N | N | Y | 적용 당시 문서명·판본·조항 표시를 보존 | `검토용 기준 문서 Rev.1 / 4.1` |
| 1374 | 표시 순서 | `sort_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 표시 순서 | `1` |
| 1375 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1376 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1377 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 1378 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_requirement_regulation_1` | UNIQUE | `requirement_id, regulatory_clause_id` | UNIQUE(requirement_id,regulatory_clause_id) |
| `ck_requirement_regulation_sort_order` | CHECK | `sort_order` | CHECK (sort_order >= 1) |
| `rule_requirement_regulation_2` | 업무 검증 | - | 업무 승인 시 당시 조항과 인용 문구를 보존한다. 라이브러리에서 URS로 적용할 때 근거 관계도 복사하며 이후 템플릿 변경을 기존 URS에 자동 전파하지 않는다. |

[↑ 맨 위로](#top)

---

<a id="table-library_item_regulation"></a>
### 86. 라이브러리 규정 근거 (`library_item_regulation`)

| 항목 | 정의 |
|---|---|
| 설명 | 라이브러리 항목과 적용 규정 조항의 복수 연결 |
| Primary Key | `library_item_regulation_id` |
| 주요 참조(FK) | `library_id, regulatory_clause_id, created_by, updated_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1379 | 근거 연결 ID | `library_item_regulation_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1380 | 라이브러리 항목 ID | `library_id` | `uuid` | N | Y | `library_item.library_id` | Y | - | N | Y | N | Y | library_item.library_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1381 | 규정 조항 ID | `regulatory_clause_id` | `uuid` | N | Y | `regulatory_clause.regulatory_clause_id` | Y | - | N | Y | N | Y | regulatory_clause.regulatory_clause_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1382 | 적용 근거 | `application_note` | `text` | N | N | - | N | - | N | N | N | Y | 적용 근거 | `접근권한 요구사항에 적용` |
| 1383 | 인용 문구 | `citation_snapshot` | `text` | N | N | - | Y | - | N | N | N | Y | 적용 당시 문서명·판본·조항 표시를 보존 | `검토용 기준 문서 Rev.1 / 4.1` |
| 1384 | 표시 순서 | `sort_order` | `integer` | N | N | - | Y | - | N | N | N | Y | 표시 순서 | `1` |
| 1385 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1386 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1387 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |
| 1388 | 수정자 | `updated_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | Y | N | Y | app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `uq_library_item_regulation_1` | UNIQUE | `library_id, regulatory_clause_id` | UNIQUE(library_id,regulatory_clause_id) |
| `ck_library_item_regulation_sort_order` | CHECK | `sort_order` | CHECK (sort_order >= 1) |
| `rule_library_item_regulation_2` | 업무 검증 | - | 라이브러리 항목을 URS에 적용할 때 조항 연결과 인용 문구를 requirement_regulation으로 복사하며, 이후 라이브러리 근거 변경을 이미 적용한 URS에 자동 전파하지 않는다. |

[↑ 맨 위로](#top)

---

## Operation

<a id="table-maintenance_window"></a>
### 87. 점검 모드 이력 (`maintenance_window`)

| 항목 | 정의 |
|---|---|
| 설명 | 배포·인프라 작업 전에 쓰기 요청을 막는 점검 모드의 예고·시작·종료·취소 이력 |
| Primary Key | `maintenance_window_id` |
| 주요 참조(FK) | `created_by, started_by, ended_by` |
| GxP 중요도 | High |
| Audit 대상 | Y |
| 보존/삭제 원칙 | 감사 가능 기간 보존 |

#### 컬럼 정의

> `NN`: Not Null · `UQ`: Unique · `IDX`: Index · `민감`: 개인/민감정보

| No | 논리 컬럼명 | 물리 컬럼명 | 타입 | PK | FK | 참조 | NN | Default | UQ | IDX | 민감 | Audit | 설명/업무 규칙 | 예시값 |
|---:|---|---|---|:---:|:---:|---|:---:|---|:---:|:---:|:---:|:---:|---|---|
| 1389 | 점검 ID | `maintenance_window_id` | `uuid` | Y | N | - | Y | `gen_random_uuid()` | Y | Y | N | Y | 이 행의 고유 식별자 | `00000000-0000-0000-0000-000000000001` |
| 1390 | 상태 | `status` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | SCHEDULED=예고, ACTIVE=점검 중, ENDED=종료, CANCELLED=취소. 진행 중(SCHEDULED·ACTIVE)인 점검은 DB당 1건(uq_maintenance_window_open) | `SCHEDULED` |
| 1391 | 점검 유형 | `maintenance_type` | `varchar(20)` | N | N | - | Y | - | N | N | N | Y | DEPLOYMENT=배포, INFRASTRUCTURE=인프라 작업, EMERGENCY=긴급 | `DEPLOYMENT` |
| 1392 | 시작 예정 시각 | `planned_start_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 예고한 점검 시작 예정 시각 | `2026-09-01T13:00:00Z` |
| 1393 | 종료 예상 시각 | `expected_end_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 점검 종료 예상 시각. 시작 예정 시각과 함께 입력하면 시작 예정 시각보다 늦어야 한다(ck_maintenance_window_period) | `2026-09-01T15:00:00Z` |
| 1394 | 시작 시각 | `started_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 점검을 시작한 시각. ACTIVE·ENDED에서 필수, SCHEDULED·CANCELLED에서는 NULL(ck_maintenance_window_progress) | `2026-09-01T13:00:00Z` |
| 1395 | 종료 시각 | `ended_at` | `timestamptz` | N | N | - | N | - | N | N | N | Y | 점검을 종료하거나 예고를 취소한 시각. ENDED·CANCELLED에서 필수, SCHEDULED·ACTIVE에서는 NULL(ck_maintenance_window_progress) | `2026-09-01T14:30:00Z` |
| 1396 | 점검 사유 | `reason` | `varchar(500)` | N | N | - | Y | - | N | N | N | Y | 점검 사유 | `정기 배포` |
| 1397 | 변경 번호 | `change_reference` | `varchar(100)` | N | N | - | N | - | N | N | N | Y | 점검과 연결된 변경 번호. ACTIVE·ENDED에서 필수(ck_maintenance_window_change_reference) | `CHG-2026-001` |
| 1398 | 생성자 | `created_by` | `uuid` | N | Y | `app_user.user_id` | Y | - | N | N | N | Y | 점검을 등록한 사용자. app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1399 | 시작자 | `started_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | N | N | Y | 점검을 시작한 사용자. ACTIVE에서 필수(ck_maintenance_window_progress). app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1400 | 종료자 | `ended_by` | `uuid` | N | Y | `app_user.user_id` | N | - | N | N | N | Y | 점검을 종료하거나 예고를 취소한 사용자. ENDED·CANCELLED에서 필수(ck_maintenance_window_progress). app_user.user_id 참조 | `00000000-0000-0000-0000-000000000001` |
| 1401 | 생성 시각 | `created_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | Y | N | Y | 생성 시각 | `2026-09-01T00:00:00Z` |
| 1402 | 수정 시각 | `updated_at` | `timestamptz` | N | N | - | Y | `CURRENT_TIMESTAMP` | N | N | N | Y | 수정 시각 | `2026-09-01T00:00:00Z` |

#### 제약조건

| 제약명 | 유형 | 적용 컬럼 | 조건 / 규칙 |
|---|---|---|---|
| `ck_maintenance_window_status` | CHECK | `status` | CHECK (status IN ('SCHEDULED','ACTIVE','ENDED','CANCELLED')) |
| `ck_maintenance_window_type` | CHECK | `maintenance_type` | CHECK (maintenance_type IN ('DEPLOYMENT','INFRASTRUCTURE','EMERGENCY')) |
| `ck_maintenance_window_period` | CHECK | `planned_start_at, expected_end_at` | CHECK (planned_start_at IS NULL OR expected_end_at IS NULL OR expected_end_at > planned_start_at) |
| `ck_maintenance_window_progress` | CHECK | `status, started_at, started_by, ended_at, ended_by` | CHECK ((status = 'SCHEDULED' AND started_at IS NULL AND ended_at IS NULL) OR (status = 'ACTIVE' AND started_at IS NOT NULL AND started_by IS NOT NULL AND ended_at IS NULL) OR (status = 'ENDED' AND started_at IS NOT NULL AND ended_at IS NOT NULL AND ended_by IS NOT NULL) OR (status = 'CANCELLED' AND started_at IS NULL AND ended_at IS NOT NULL AND ended_by IS NOT NULL)) |
| `ck_maintenance_window_change_reference` | CHECK | `status, change_reference` | CHECK (status IN ('SCHEDULED','CANCELLED') OR change_reference IS NOT NULL) |
| `uq_maintenance_window_open` | UNIQUE | `status` | UNIQUE ((TRUE)) WHERE status IN ('SCHEDULED','ACTIVE') |

#### 업무 규칙

점검 모드의 예고·시작·종료·취소 이력을 고객사 DB마다 관리한다. 진행 중(SCHEDULED·ACTIVE)인 점검은 DB당 1건만 둘 수 있다(uq_maintenance_window_open).

점검을 시작하면 started_at·started_by를, 종료하거나 예고를 취소하면 ended_at·ended_by를 기록한다. 취소(CANCELLED)는 시작 전에만 할 수 있다(ck_maintenance_window_progress). 변경 번호(change_reference)는 ACTIVE·ENDED에서 필수다(ck_maintenance_window_change_reference).

예고·시작·종료·취소는 모두 Audit Trail에 기록한다. 사용자가 처리하면 menu_code=ACCOUNTS, SYSTEM·BATCH 행위자가 처리하면 SYSTEM_PROCESS로 기록한다(rule_audit_trail_9, ck_audit_trail_10).

[↑ 맨 위로](#top)

---