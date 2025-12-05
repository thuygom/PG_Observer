# 📘 Property Graph Observer

**Query-Driven Multi-Domain Property Graph 기반 Agentic RAG**

PG_Observer 최종 제안서

------

## 📌 Overview

**Property Graph Observer**는 의료 도메인을 중심으로, 사용자의 자연어 질의를 기반으로 *필요한 순간에 필요한 만큼* Property Graph를 생성·확장·연결하는 **경량 Agentic RAG 아키텍처**다.

- 기존 GraphRAG이 하나의 대규모 그래프 병합에 의존했다면,
   **본 프로젝트는 도메인별 그래프를 독립적으로 유지**한 채 Observer가 Trigger를 감지하여 PG-Agent를 통해 그래프를 확장하고,
   Linking Graph를 통해 **cross-domain reasoning**을 실시간으로 조립한다.
- 데이터는 **MCP-like Server**(응급실·약국 API, Medical QA 데이터)에서 받아오며
   **Kanana LLM**이 Orchestrator 역할을 통해
   Graph Builder, Observer, Linking Layer를 조정한다.

------

## 🚨 Why This Project?

기존 RAG 시스템은 다음의 심각한 제약이 있었다:

1. **정적 스키마·수동 규칙에 의존**해 데이터 최신성 유지가 어려움
2. 도메인마다 구조가 달라 **하나의 대규모 그래프 병합이 사실상 불가능**
3. 그래프의 **신뢰도·노후도·정확성 관리 체계 부재**
4. 여러 MCP 서버가 제공하는 데이터 간 **자동 cross-domain linking 부재**

의료 도메인처럼 *증상 + 위치 + 행위 의도*가 자연스럽게 섞인 질의에서는
 기존 방식이 현실적으로 동작하기 어렵다.

이 프로젝트는 이 한계를 해결하고 **실제 서비스 가능한 Agentic RAG 구조**를 제시한다.

------

## 🎯 Project Goals

- **도메인별 Property Graph를 자동 구축**
- **Observer 기반 Trigger 감지로 필요한 시점에만 그래프 확장**
- **Linking Graph 기반 cross-domain reasoning**
- **MCP-like Server × Kanana LLM 환경에서 실데이터 기반 검증**
- **확장 가능한 Agentic RAG 아키텍처 확보**

------

## 🏗️ System Architecture

### 1) **Orchestrator (Kanana)**

- 사용자 질의 파싱
- 필요한 도메인 판단
- MCP-like Server / PG-Agent 라우팅

### 2) **Data Source Layer (MCP-like Server)**

- 국립중앙의료원 응급실/약국 API
- AI-Hub Medical QA
- JSON 응답을 PG-Agent에게 그대로 전달

### 3) **Domain Property Graph Builder**

각 도메인별로 독립적으로 PG 생성:

- Medical PG: 질환·증상·카테고리 기반 그래프
- Hospital PG: 병원·위치·좌표·운영시간
- Pharmacy PG: 약국·업무시간·좌표

**공통 기능**

- 엔티티 추출
- 중복 병합
- 관계 생성
- Neo4j 저장

### 4) **Observer AI (LifeCycle 기반 Trigger System)**

- 질의 패턴 감지 (증상, 위치, 행동 의도 등)
- PG 확장 필요 여부 판단
- 부족한 정보는 사용자에게 질문해 보완
- Summary Memory 축적 → Auto-Prompt Mutation으로 세대 교체

### 5) **Linking Graph (Cross-Domain Fast-Merge Layer)**

- 도메인 PG는 그대로 유지
- 필요할 때만 Bridge Node 생성
- LLM 추론 기반의 가벼운 연결
- RDF/OWL 같은 무거운 온톨로지 불필요

------

## 🔧 Key Features

### ✔ Medical QA 기반 Graph 자동 구축

- 300만+ 노드를 갖는 Medical QA 데이터를 구조적으로 재해석
- 질병–증상–카테고리–의도 그래프 생성
- 중복 자동 병합

### ✔ 응급실/약국 API 기반 Location Graph

- 병원·약국 엔티티 자동 생성
- 좌표 기반 거리 계산
- 위치 기반 reasoning 가능

### ✔ Observer Driven Graph Expansion

- “홍대인데 감기몸살 너무 심함”
   → Observer가 자동으로
   **증상 PG + 위치 PG + 병원 PG**를 모두 가져와 reasoning

### ✔ Linking Graph 기반 Cross-domain Reasoning

- 병합 없이 즉시 연결
- 예:
   `증상 → 질환 후보 → 진료과 → 가까운 병원 → 야간 약국`

### ✔ Query-Driven Graph Generation

- 질의가 요구한 범위 내에서만 그래프 생성
- 과도한 스키마 설계와 대규모 병합을 제거

------

## 🔄 Workflow

1. **User Query 입력**
2. Orchestrator(Kanana)가 질의 구조 분석
3. Observer가 “PG 확장 필요 여부” 판단
    (필요 시 보조 질문 수행)
4. 필요한 MCP-like Server 호출
5. PG-Agent가 도메인 그래프 생성
6. Linking Graph가 Cross-domain 연결
7. Kanana가 최종 답변 생성

------

## 🧪 Implementation Summary

- MCP-like Server는 Colab + LocalTunnel 기반 테스트 환경 구축
- Kanana 8B 모델을 클라이언트로 사용해 reasoning + tool-call 수행
- PG-Agent는 병원·약국·Medical QA 데이터로 자동 엔티티 추출 및 관계 생성
- 그래프는 Neo4j에 저장하여 실제 질의 기반 탐색 검증
- Observer Trigger → PG 생성 → Linking까지 end-to-end 작동 확인

------

## 📈 Expected Effects

- **대규모 그래프 병합을 피함으로써**
   실제 서비스 환경에서 느린 응답 문제를 해결
- Property Graph 기반 **연속 reasoning** 가능
   (증상 → 진단 → 병원 추천)
- 도메인 확장성 우수
   (법률·보험·행정 도메인도 PG-Agent만 추가하면 확장)
- Observer 기반 Self-Maintenance로
   장기 사용 시 그래프 품질 유지

------

## 🔥 Differentiation

1. **대규모 Graph 병합을 아예 하지 않음**
    → Query-Driven 방식으로 필요한 범위만 생성
    → 처리 속도 압도적 향상
2. **Linking Graph로 Cross-Domain 문제 해결**
    → RDF/OWL 기반 설계 필요 없음
    → LLM 추론으로 즉시 조립
3. **Observer AI 기반 LifeCycle 관리**
    → 세대 단위 시스템 안정성 확보
    → 누적 오류와 컨텍스트 문제 방지
4. **실데이터 기반 MCP-like Server × PG-Agent × LLM 구조 전체 구현 완료**

------

## 📦 Project Structure (예시)

```
property-graph-observer/
│
├─ mcp_servers/
│   ├─ medical_qa/
│   ├─ hospital_api/
│   └─ pharmacy_api/
│
├─ pg_agents/
│   ├─ medical_pg_builder.py
│   ├─ hospital_pg_builder.py
│   └─ pharmacy_pg_builder.py
│
├─ observer/
│   ├─ trigger_detector.py
│   ├─ memory_manager.py
│   └─ auto_prompt_mutation.py
│
├─ linking_graph/
│   └─ bridge_builder.py
│
├─ orchestrator/
│   └─ kanana_client.py
│
└─ neo4j/
    └─ graph_storage.py
```

------

## 🚀 Conclusion

Property Graph Observer는
 **“LLM × Property Graph × Agent × MCP”**를 조합해

- 실데이터 기반
- 필요 시점에만 그래프 확장
- 도메인 간 자연스러운 연결
- 실시간 reasoning 가능한
   **차세대 Agentic RAG 아키텍처**를 실증한 프로젝트다.

의료 도메인을 통해 검증했지만,
 법률·보험·행정·HR 등 어떤 도메인으로도 바로 확장 가능한 범용 구조를 갖는다.