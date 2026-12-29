# Validation Management Platform: Regulated Data Architecture and AI Services
> **AI-Powered Validation Management Platform for Regulated Environments**

**Period:** Aug 2026 – Dec 2026  
**Role:** Data Architect & AI Workstream Lead (Relational Data Modeling, Document De-identification, AI Service Direction and Data Design)  

> **Notice & Disclaimer:**  
> - **Security & Dummy Data Disclaimer:** 본 리포지토리 및 기술 문서에 포함된 모든 예시 데이터, 수치, 식별자, 소스 코드 샘플 등은 정보 보안 및 기밀 유지를 위해 가공·대체된 **가상 데이터(Dummy Data)** 입니다. 실제 기업 내부의 영업 비밀, 보안 데이터, 실사용 고객 정보는 일절 포함되어 있지 않습니다.  
> - **Source Code Availability:** 플랫폼 서비스(Backend·AI)의 소스코드는 회사 자산이라 공개하지 않으며, 요청하시면 자세히 설명드리겠습니다. 이 리포지토리에서 공개하는 자료는 다음 세 가지입니다.
>   - **데이터 모델 문서:** [테이블 정의서](docs/data-dictionary.md). ERD 명세서와 전체 데이터 구조도는 정의서에서 이어집니다.
>   - **문서 비식별화 파이프라인:** [파이프라인 코드](document-deidentification/). 산출물 문서 12만 개에서 식별 정보를 찾아 가명으로 바꾸거나 가린 코드로, 설계·검증 문서도 함께 공개합니다.
>   - **AI 서비스 설계 문서:** [AI 서비스](docs/ai-services.md). 소스코드 없이 구조와 설계만 설명합니다.

---

## Project Executive Summary

본 프로젝트는 제약·바이오 분야의 GMP 및 CSV (Computerized System Validation) 규정을 준수하며, 파편화되어 있던 Validation 업무 전 과정을 디지털화하는 **AI 기반 Validation Management Platform** 구축 프로젝트입니다.

검증 계획과 사전 평가부터 URS, 설계(FDS/DDS)·설계 적격성 평가(DQ), 위험평가(FRA), 적격성 시험(IQ/OQ/PQ), 일탈 관리, 종합 보고(VSR)에 이르는 **Validation End-to-End 라이프사이클**을 단일 플랫폼에서 통합 관리합니다.

저는 AI 서비스가 읽고 쓰는 데이터를 포함해 플랫폼 전체의 데이터 모델을 설계했고, 외부 AI 엔지니어 2명과 함께하는 AI 업무(OpenAI API, LangGraph)를 이끌었습니다. 본 포트폴리오는 다음 네 가지에 초점을 맞추고 있습니다:
- **규제 준수용 관계형 데이터 모델링 (RDBMS ERD, 84개 테이블)**
- **AI 지식 기반용 산출물 문서 비식별화 파이프라인 (12만 개 파일)**
- **Validation 문서 생성과 감사 대응을 위한 AI 서비스, 그리고 그 데이터 설계**
- **연구 방향: 규제 감사를 위한 유효성 기반 하이브리드 검색**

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

> 위 그림은 플랫폼 아키텍처입니다. 점선 영역(유효성 기반 하이브리드 검색)은 이번 프로젝트에서 구축하지 않았으며, 4번의 연구 방향에 해당합니다.  
> 이미지를 클릭하면 원본 해상도로 볼 수 있습니다.

## Architecture Summary
- **Validation Lifecycle** : 검증 계획부터 URS, 설계, DQ, FRA, IQ/OQ/PQ, 일탈 관리, VSR까지 규제 환경 (CSV) 전 과정을 종단간 (End-to-End) 지원
- **Core AI Audit & Traceability** : 산출물 문서 10종과 항목 6종의 AI 초안 생성, 목차 번역, 그리고 규제 감사관 (Auditor)의 질의에 대해 AI가 플랫폼 데이터(요구사항·위험평가·시험·승인 이력)를 조회하고 사용한 기록을 근거로 제시하는 감사대응 챗봇
- **Compliance & Governance** : 21 CFR Part 11 및 ALCOA++ 원칙을 준수하는 데이터베이스 제약조건과 서버 검증 기반의 Audit Trail 및 이력 관리
- **Data Architecture** : 
  - **RDBMS (PostgreSQL)** : Core Data, Audit Trail, Source of Truth 관리
  - **Object Storage (S3)** : Document Repository & Evidence Storage
  - **Validity-Aware Hybrid Retrieval (연구 방향, 4번)** : 같은 PostgreSQL 위의 Semantic Search (pgvector)와 유효성 필터, 추적 링크 기반 Lineage Graph Model

---

## Key Technical Contributions & Engineering Design

### 1. End-to-End Relational Data Modeling & ERD Design
규제가 엄격한 도메인 (Highly Regulated Domain)의 복잡성을 반영하여, 개념적 모델링부터 논리/물리 ERD 설계까지 14개 업무 영역, 84개 테이블(1,366개 컬럼, 제약조건·업무 검증 규칙 630개)의 PostgreSQL 스키마를 직접 설계했습니다. 요구사항이 바뀔 때마다 설계안을 프로젝트 구성원과 PM에게 보고하고 피드백을 반영하며 여러 차례 개정했습니다.

- **Single Source of Truth for Development:** 개발팀은 이 테이블 정의서를 기준으로 버전 관리되는 스키마 마이그레이션을 작성해 데이터베이스를 구현했습니다. 개발 중에는 개발팀의 변경 요청(예: SSO 로그인 요청 테이블 추가)을 업무 규칙과 대조해 정의서와 ERD에 반영하고 공유했으며, 이렇게 문서와 구현된 스키마를 계속 일치시켰습니다.
- **Regulatory Compliance Schema Design:** 21 CFR Part 11 (전자서명 및 감사추적) 규정과 ALCOA++ 원칙을 데이터베이스 제약조건(PK·FK·CHECK·UNIQUE)과 서버 검증 규칙으로 함께 강제하도록 설계했습니다. 전자서명은 서명한 원문과 대상 개정을 함께 보존하고, 감사기록은 기존 내용을 수정하지 않고 새 기록만 추가합니다.
- **Revision-Pinned Traceability:** 요구사항(URS)과 설계, 위험평가(FRA), 시험 항목(IQ/OQ/PQ) 사이의 추적 관계가 연결 당시의 정확한 개정을 가리키도록 설계했습니다. 새 개정이 생겨도 과거 승인 근거는 바뀌지 않으며, 요구사항은 근거가 된 규정 조항과 그 판본까지 함께 연결됩니다.
- **AI Output Provenance:** AI가 생성한 초안은 곧바로 공식 산출물이 되지 않습니다. 생성, 사용자 채택, 업무 적용을 따로 기록하고 초안이 적용된 업무 개정까지 남기며, 요구사항·위험 시나리오·시험 항목마다 출처(직접 입력, 라이브러리, 시스템 패키지, AI 초안)를 기록합니다.
- **Design Trade-off:** 여러 종류의 산출물 개정을 서로 연결하기 위해 다형성 참조(polymorphic reference)를 사용했습니다. 이로 인해 참조 무결성 검증을 데이터베이스 FK가 아닌 애플리케이션 레이어에서 수행해야 합니다. 이를 보완하기 위해 저장·상신·승인 시점마다 대상 테이블·PK·개정을 서버에서 검사하는 규칙을 정의했습니다.

#### Data Model Documents
- [데이터 테이블 정의서](docs/data-dictionary.md) — 84개 테이블의 컬럼·제약조건·업무 규칙. 14개 업무 영역별 테이블 연결(ERD 명세서)과 영역 간 전체 구조(전체 데이터 구조도)도 정의서에서 이어집니다.

---

### 2. Document De-identification for the AI Knowledge Base
사내 GMP·CSV 팀이 CSV 프로젝트 119개에서 작성한 산출물(Office·PDF·이미지·압축 파일 121,586개, 466GB)을 외부 AI 엔지니어가 활용할 수 있도록, 식별정보를 가명으로 바꾸거나 가리는 로컬 자동화 파이프라인을 구축했습니다. 중복과 이전 버전을 제외한 87,948개 파일이 검증을 통과해 결과로 남았습니다.

- **Consistent Pseudonymization:** 같은 대상의 여러 표기(한글·영문·약칭)를 하나의 가명으로 묶어, 비식별화 뒤에도 "담당자A가 작성하고 담당자B가 검토했다" 같은 문서 속 관계가 남도록 했습니다.
- **Format-Preserving Processing:** Office XML 직접 편집, PDF 가림(redaction), 그림 속 글자 OCR 가림으로 원래 형식과 서식을 유지했습니다.
- **Render-Level Verification:** 글자 검사에 더해 Office로 렌더링한 화면을 OCR하고 원본과 대조했습니다. 통과한 파일만 결과로 남기고, 끝내 통과하지 못한 파일은 사유와 함께 미처리로 기록했습니다.
- **On-Premise, AI-Assisted Engineering:** 모든 문서 처리는 PC 안에서만 했습니다. AI 코딩 에이전트는 규칙과 코드 작성, 파이프라인 운영, 프로젝트별 치환표 검토, 검증 실패 원인 분석을 맡았고, 문서를 하나씩 읽지는 않았습니다. 12만 개 파일의 처리와 전수 검증은 코드가 PC 자원으로 수행했습니다.
- 상세 문서: [비식별화 파이프라인 (설계·기법·검증·한계)](document-deidentification/)

---

### 3. AI Services for Validation Documents and Audit Response
외부 AI 엔지니어 2명과 함께 플랫폼의 AI 서비스 개발을 이끌었습니다. 방향과 업무를 정하고, 결과를 검토해 피드백하고, AI 서비스가 읽고 쓰는 데이터를 설계했으며, 엔지니어들이 떠난 뒤에도 운영·유지보수할 수 있도록 결과를 정리했습니다. AI 서비스는 백엔드가 호출하는 별도의 Python 서비스(FastAPI, LangGraph)로 동작하며, 네 가지로 구성됩니다:

- **Document Generation (10 types):** 프로젝트·시스템 정보, 규정 조항, 그리고 항목이 있는 단계는 그 단계의 확정 항목으로 산출물(VP, VA, QIA, URS, FDS, FRA, DQ, IQ, OQ, PQ)의 목차별 본문을 작성합니다. 확정 항목은 문서의 표에 그대로 들어가고, 모델은 그 주변의 글만 씁니다.
- **Item Generation (6 types):** URS 요구사항, 심각도·발생도·검출도 점수가 붙은 FRA 위험 시나리오, IQ/OQ/PQ 시험 절차, QIA 10개 문항의 답변 초안을 제안합니다. 위험 등급과 우선순위는 모델에게 묻지 않고, 테이블 정의서에 정의한 위험 평가 계산 규칙에 따라 코드가 점수에서 계산합니다.
- **Translation:** 문서 목차를 번역하며, 마스킹 토큰 개수가 원문과 다른 번역은 받아들이지 않습니다.
- **Audit Response Chatbot:** 플랫폼 데이터베이스를 조회하는 도구 14개 중에서 골라 쓰는 에이전트로, 답변을 스트리밍하고 실제로 조회한 기록만 근거로 인용합니다.

[![AI 서비스 개요](images/ai/ai-overview.png)](images/ai/ai-overview.png)

> AI 서비스를 부르는 것은 백엔드뿐입니다. 백엔드는 생성·번역 작업을 맡기고 콜백으로 결과를 받으며, 챗봇 질문과 스트리밍 답변을 중계합니다.

생성형 AI를 규제 업무에 쓸 수 있게 하는 설계:
- **Human in the loop:** AI 결과는 초안으로 저장됩니다. 사용자가 채택하고 적용해야 업무 기록이 되며, 그 기록은 AI 출처를 유지하고 어떤 작업·모델·프롬프트 버전에서 나왔는지 거슬러 확인할 수 있습니다.
- **Checked structured output:** 모든 모델 응답은 코드가 검사하는 JSON 형식 계약을 따라야 합니다. 검사에 실패하면 실패 이유를 붙여 모델에 다시 요청하며, 호출 한 건당 최대 3번 시도합니다.
- **Grounded citations:** 챗봇의 근거는 도구 조회 결과에서 모은 기록에서만 가져옵니다. 모델은 그중에서 고르기만 하므로 식별자를 지어낼 수 없습니다.
- **Privacy:** 생성·번역 작업에서는 실명과 회사명을 마스킹 토큰으로 바꾼 뒤 모델에 보내고, 결과가 돌아오면 원래 값으로 되돌립니다. 챗봇 답변에서는 이메일 주소·전화번호·주민등록번호를 가리며, Responses API 요청은 제공사 쪽 저장을 끈 상태로 보냅니다.
- 상세 문서: [AI 서비스 (구조·데이터 흐름·신뢰성·데이터 모델)](docs/ai-services.md)

---

### 4. Research Direction: Validity-Aware Hybrid Retrieval for Regulatory Audit
규제 감사에서 AI가 제시하는 근거는 "질문과 비슷한 문서"가 아니라 "지금 유효하고 승인된 문서"여야 합니다. 이 절은 1번의 데이터 모델, 2번의 비식별화 문서, 3번의 챗봇에서 이어지는 연구 방향이며, 이번 프로젝트에서는 구축하지 않았습니다.

- **Problem:** 폐기된 구버전, 미승인 초안, 대체된 위험평가도 질문과 의미적으로 매우 가깝습니다. 의미 유사도만으로 근거를 고르면 감사에서 쓸 수 없는 근거가 상위에 올라옵니다.
- **Current Baseline:** 이번 프로젝트의 감사대응 챗봇은 LLM이 관계형 데이터베이스를 조회하는 사전 정의 도구 14개 중에서 골라 호출합니다. 요구사항에 연결된 설계·시험 조회처럼 구조화된 질문에는 정확하지만, 두 가지 한계가 있습니다.
  - **검색 범위:** 키워드 포함 검색은 요구사항·위험평가·시험 항목에만 있고, 문서 본문은 목차를 하나씩 열어 읽어야 합니다. 조회 범위는 해당 프로젝트의 플랫폼 기록이며, 2번의 비식별화 문서는 검색 대상이 아닙니다.
  - **유효성:** 조회 결과는 최신 개정을 승인 상태와 함께 돌려주고, 연결된 설계·시험도 연결 당시 개정이 아니라 최신 개정으로 보여 줍니다. 승인된 개정만 근거로 쓰도록 강제하는 단계는 없습니다.
- **Approach:** 비식별화된 문서를 청크 단위로 임베딩해 같은 PostgreSQL에 두고(pgvector), 의미 검색으로 후보를 찾은 뒤 관계형 스키마의 개정 고정 추적 링크와 승인 상태로 유효하지 않은 근거를 AI에 전달하기 전에 걸러냅니다. 별도 저장소를 두지 않으므로 근거의 원본은 계속 하나입니다.
- **Lineage Model:** 요구사항 → 위험평가 → 시험 → 승인 경로는 이미 관계형 데이터(추적 링크, 승인 기록)로 저장되어 있습니다. 이 경로를 그래프로 탐색하는 계보 모델이 SQL 조회보다 다단계 질문과 영향 분석에서 나은지 비교하고, 별도 그래프 저장소는 그 이점이 확인될 때만 검토합니다.
- **Evaluation Plan:** 실제 감사 질의 시나리오를 기준으로 현재 방식 (조회 도구), 의미 검색 단독, 유효성 제약을 결합한 방식을 비교합니다. 측정 지표는 근거 정확도와 "무효 근거 인용률"입니다.
