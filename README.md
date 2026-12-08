# Validation Management Platform & Hybrid Knowledge Base Design
> **AI-Powered Validation Management Platform for Regulated Environments**

**Status:** Active / In Progress (Start: Aug 2026)  
**Role:** Data Architect (Relational Data Modeling, Document De-identification & AI Knowledge Base Data Design)  
**Current Progress:** Phase 1 - Relational Data Modeling (Completed) / Phase 2 - AI Knowledge Base & Retrieval Design (In Progress)

> **Notice & Disclaimer:**  
> - **WIP Project Notice:** 본 리포지토리는 현재 개발이 진행 중인(Work-in-Progress) 기업 프로젝트 문서입니다. 시스템 아키텍처 및 상세 모듈 구현이 지속적으로 업데이트되고 있으며, 일부 문서나 섹션은 계속 보완 중(under construction)일 수 있습니다.  
> - **Security & Dummy Data Disclaimer:** 본 리포지토리 및 기술 문서에 포함된 모든 예시 데이터, 수치, 식별자, 소스 코드 샘플 등은 정보 보안 및 기밀 유지를 위해 가공·대체된 **가상 데이터(Dummy Data)** 입니다. 실제 기업 내부의 영업 비밀, 보안 데이터, 실사용 고객 정보는 일절 포함되어 있지 않습니다.  
> - **Source Code Availability:** 플랫폼 서비스(Backend·AI) 소스코드는 회사 자산으로 공개하지 않습니다. 본 리포지토리에는 제가 설계한 데이터 모델 문서([테이블 정의서](docs/data-dictionary.md)·[ERD 명세서](docs/erd-specifications.md)·[전체 데이터 구조도](docs/erd-overview.md))와, 구축을 주도한 [문서 비식별화 파이프라인 코드](document-deidentification/)만 공개합니다. 비공개 영역의 구조와 설계 내용은 요청 시 설명드릴 수 있습니다.

---

## Project Executive Summary

본 프로젝트는 제약·바이오 분야의 GMP 및 CSV (Computerized System Validation) 규정을 준수하며, 파편화되어 있던 Validation 업무 전 과정을 디지털화하는 **AI 기반 Validation Management Platform** 구축 프로젝트입니다.

검증 계획과 사전 평가부터 URS, 설계(FDS/DDS)·설계 적격성 평가(DQ), 위험평가(FRA), 적격성 시험(IQ/OQ/PQ), 일탈 관리, 종합 보고(VSR)에 이르는 **Validation End-to-End 라이프사이클**을 단일 플랫폼에서 통합 관리하도록 설계되었습니다.

외부 AI 엔지니어들이 LLM(OpenAI)과 LangGraph로 AI 기능을 개발하고, 저는 플랫폼 전체의 데이터와 AI가 읽고 쓰는 데이터의 설계를 담당합니다. 본 포트폴리오는 그중 제가 맡은 세 가지 축에 초점을 맞추고 있습니다:
- **규제 준수용 관계형 데이터 모델링 (RDBMS ERD)** `[완료]`
- **AI 지식 기반용 산출물 문서 비식별화 파이프라인 (12만 개 파일)** `[완료]`
- **AI 감사 대응 및 End-to-End 추적성을 위한 하이브리드 검색 구조와 지식 기반의 데이터 설계** `[진행 중]`

---

## Tech Stack

| Category | Technologies |
| :--- | :--- |
| **Relational Database** | Amazon RDS (PostgreSQL) |
| **Backend** | Java, Spring Boot |
| **AI Service** | Python, FastAPI, LangGraph, OpenAI API |
| **Object Storage** | Amazon S3 |
| **Document Processing** | Python, PyMuPDF, lxml, OpenCV, RapidOCR (ONNX Runtime GPU), Office COM |
| **Languages** | Java, Python, SQL |

---

[![System Overview & Architecture](images/system-overview.png)](images/system-overview.png)

> 위 그림은 플랫폼의 목표(To-Be) 아키텍처입니다. 구성 요소별 구현 현황은 아래 Architecture Summary와 각 섹션의 상태 표시(Completed / In Progress / Planned)를 따릅니다.  
> 이미지를 클릭하면 원본 해상도로 볼 수 있습니다.

## Architecture Summary
- **Validation Lifecycle** : 검증 계획부터 URS, 설계, DQ, FRA, IQ/OQ/PQ, 일탈 관리, VSR까지 규제 환경 (CSV) 전 과정을 종단간 (End-to-End) 지원
- **Core AI Audit & Traceability** : 규제 감사관 (Auditor)의 질의에 대해 AI가 플랫폼 데이터(요구사항·위험평가·시험·승인 이력)를 조회해 관련 근거를 제공하는 감사대응 챗봇과, AI 기반 산출물·항목 초안 생성
- **Compliance & Governance** : 21 CFR Part 11 및 ALCOA++ 원칙을 준수하는 데이터베이스 제약조건과 서버 검증 기반의 Audit Trail 및 이력 관리
- **Data Architecture** : 
  - **RDBMS (PostgreSQL)** : Core Data, Audit Trail, Source of Truth 관리
  - **Object Storage (S3)** : Document Repository & Evidence Storage
  - **Vector DB · Graph DB (계획)** : Semantic Search, End-to-End Lineage 및 Impact/Dependency Analysis

---

## Key Technical Contributions & Engineering Design

### 1. End-to-End Relational Data Modeling & ERD Design (Completed)
규제가 엄격한 도메인 (Highly Regulated Domain)의 복잡성을 반영하여, 개념적 모델링부터 논리/물리 ERD 설계까지 14개 업무 영역, 86개 테이블의 PostgreSQL 스키마를 직접 설계했습니다. 요구사항이 바뀔 때마다 설계안을 프로젝트 구성원과 PM에게 보고하고 피드백을 반영하며 여러 차례 개정했습니다.

- **Regulatory Compliance Schema Design:** 21 CFR Part 11 (전자서명 및 감사추적) 규정과 ALCOA++ 원칙을 데이터베이스 제약조건(PK·FK·CHECK·UNIQUE)과 서버 검증 규칙으로 함께 강제하도록 설계했습니다. 전자서명은 서명한 원문과 대상 개정을 함께 보존하고, 감사기록은 기존 내용을 수정하지 않고 새 기록만 추가합니다.
- **Revision-Pinned Traceability:** 요구사항(URS)과 설계, 위험평가(FRA), 시험 항목(IQ/OQ/PQ) 사이의 추적 관계가 연결 당시의 정확한 개정을 가리키도록 설계했습니다. 새 개정이 생겨도 과거 승인 근거는 바뀌지 않으며, 요구사항은 근거가 된 규정 조항과 그 판본까지 함께 연결됩니다.
- **AI Output Provenance:** AI가 생성한 초안은 곧바로 공식 산출물이 되지 않습니다. 생성, 사용자 선택, 업무 적용을 별도의 상태로 관리하고, 각 항목이 직접 작성된 것인지 AI 초안에서 온 것인지 출처를 기록합니다.
- **Design Trade-off:** 여러 종류의 산출물 개정을 서로 연결하기 위해 다형성 참조(polymorphic reference)를 사용했습니다. 이로 인해 참조 무결성 검증을 데이터베이스 FK가 아닌 애플리케이션 레이어에서 수행해야 합니다. 이를 보완하기 위해 저장·상신·승인 시점마다 대상 테이블·PK·개정을 서버에서 검사하는 규칙을 정의했습니다.

#### Data Model Documents
- [데이터 테이블 정의서](docs/data-dictionary.md) — 86개 테이블의 컬럼·제약조건·업무 규칙
- [ERD 명세서](docs/erd-specifications.md) — 14개 업무 영역별 테이블 연결
- [전체 데이터 구조도](docs/erd-overview.md) — 영역 간 전체 구조

---

### 2. AI Knowledge Base Preparation (In Progress)
AI가 검색하고 문서 초안을 생성하는 데 사용할 지식 기반을 준비하고 있습니다. 첫 단계인 산출물 문서 비식별화는 완료했습니다.

- **Document De-identification (Completed):** 사내 GMP·CSV 팀이 CSV 프로젝트 119개에서 작성한 산출물(Office·PDF·이미지·압축 파일 121,586개, 466GB)을 외부 AI 엔지니어가 활용할 수 있도록, 식별정보를 가명으로 바꾸거나 가리는 로컬 자동화 파이프라인을 구축했습니다. 중복과 이전 버전을 제외한 87,948개 파일이 검증을 통과해 결과로 남았습니다.
  - **Consistent Pseudonymization:** 같은 대상의 여러 표기(한글·영문·약칭)를 하나의 가명으로 묶어, 비식별화 뒤에도 "담당자A가 작성하고 담당자B가 검토했다" 같은 문서 속 관계가 남도록 했습니다.
  - **Format-Preserving Processing:** Office XML 직접 편집, PDF 가림(redaction), 그림 속 글자 OCR 가림으로 원래 형식과 서식을 유지했습니다.
  - **Render-Level Verification:** 글자 검사에 더해 Office로 렌더링한 화면을 OCR하고 원본과 대조했습니다. 통과한 파일만 결과로 남기고, 끝내 통과하지 못한 파일은 사유와 함께 미처리로 기록했습니다.
  - **On-Premise, AI-Assisted Engineering:** 모든 문서 처리는 PC 안에서만 했습니다. AI 코딩 에이전트는 규칙과 코드 작성, 파이프라인 운영, 프로젝트별 치환표 검토, 검증 실패 원인 분석을 맡았고, 문서를 하나씩 읽지는 않았습니다. 12만 개 파일의 처리와 전수 검증은 코드가 PC 자원으로 수행했습니다.
  - 상세 문서: [비식별화 파이프라인 (설계·기법·검증·한계)](document-deidentification/)
- **Vector Indexing (Planned, with AI engineers):** 비식별화된 문서를 청크 단위로 파싱·임베딩하여 pgvector에 적재할 예정입니다. 이를 통해 단순 키워드 검색을 넘어 문맥 (Semantic) 기반의 컨텍스트 검색이 가능하도록 합니다.

---

### 3. Validity-Aware Hybrid Retrieval for Regulatory Audit (In Progress)
규제 감사에서 AI가 제시하는 근거는 "질문과 비슷한 문서"가 아니라 "지금 유효하고 승인된 문서"여야 합니다. 감사관의 질의에 AI가 관련 서류를 찾아내고 승인 이력을 추적할 수 있도록, AI 엔지니어들과 함께 검색 구조를 설계하고 있습니다.

- **Problem:** 폐기된 구버전, 미승인 초안, 대체된 위험평가도 질문과 의미적으로 매우 가깝습니다. 의미 유사도만으로 근거를 고르면 감사에서 쓸 수 없는 근거가 상위에 올라옵니다.
- **Current Baseline:** 현재 감사대응 챗봇은 LLM이 사전 정의된 조회 API(URS·FRA·단계별 문서 등)를 골라 호출하는 방식입니다. 구조화된 질문에는 정확하지만, 비정형 문서 내용이나 여러 단계를 거치는 질문 ("이 요구사항은 어떤 위험평가와 시험을 거쳐 승인되었는가")에는 한계가 있습니다.
- **Approach (설계 중):** 1번에서 설계한 관계형 스키마의 개정 고정 추적 링크와 승인 상태를 검색 단계의 제약으로 사용합니다. 의미 검색으로 후보를 찾은 뒤, 유효하지 않은 근거는 AI에 전달하기 전에 걸러냅니다.
- **Next Step (계획):** 요구사항 → 위험평가 → 시험 → 승인 경로를 직접 따라갈 수 있는 승인 계보 그래프 모델 (Graph DB)을 추가합니다.
- **Evaluation Plan:** 실제 감사 질의 시나리오를 기준으로 현재 방식 (API 호출), 의미 검색 단독, 유효성 제약을 결합한 방식을 비교합니다. 측정 지표는 근거 정확도와 "무효 근거 인용률"입니다.
