```
지식그래프를 그리는 agent는 여러개이고, 

orchestrator가 도메인에 따라 지식그래프 Agent를 선택(왜냐면 지식그래프 그리기위한 RAG 특화 도메인이 틀리니까) 
Agentic RAG같은거지 

그리고 특정 도메인의 지식그래프 생성 Agent는 grounding을 통해 기초 관계스키마를 사용 이후 

소형 proxy LLM을 통해 관계를 고도화 하며 추가로 MCP의 정보규격을 맞춰 관계를 지식으로 올림, 

이과정에서 Duet AI혹은 Rival AI를 활용해 지식을 검증하는 과정을 추가 이렇게 얻은 고도화된 지식그래프로 Graph DB를 구축 후, 

사용자의 질문에 적절한 Retriever가 되는 DB가 완성목표
```

## ⚙️ 차별화 포인트 (식상하지 않게 바꾸는 법)

------

### 2️⃣ “Proxy LLM” 대신 **Sparse-Expert LLM Pool**

Proxy LLM을 그냥 서브모델로 두지 말고
 각 LLM이 특정 Relation Type에 특화되도록 **Sparse Gating** 적용해봐.
 예를 들어:

| Expert | 역할                  | 설명                                   |
| ------ | --------------------- | -------------------------------------- |
| E₁     | Causal Relation 추출  | “원인–결과”만 인식하도록 학습          |
| E₂     | Temporal Relation     | “발생 시점·순서” 추출                  |
| E₃     | Comparative Relation  | “A가 B보다 X% 높다” 같은 비교문만 추출 |
| E₄     | Social/Organizational | “누가 누구 밑에 있다” 같은 관계만 추출 |

이걸 **Gumbel-gate**로 route시키면
 작은 모델 여러 개로 “관계 추출 특화 앙상블”이 만들어짐.
 → 식상한 단일 proxy LLM보다 훨씬 연구감 있음.

------

### 3️⃣ “MCP 규격”을 단순 포맷 통일이 아니라 **Graph Action Protocol**로 확장

보통 MCP는 JSON-RPC 형태 툴 호출 인터페이스지만,
 너는 이를 **Graph Operation Layer**로 쓰면 돼.

즉,
 각 Agent가 MCP를 통해
 `graph.create_node`, `graph.create_edge`, `graph.update_confidence` 같은
 **명시적 그래프 조작 함수**를 호출하도록 구성.

이러면 LLM이 **“말로 그래프를 조작”**하게 된다.
 → 완전히 Human-readable + Machine-actionable 구조.

------

### 4️⃣ “Rival / Duet AI 검증”을 신뢰 기반 **지식 생명주기(Lifecycle)**로 통합

지금 Rival AI는 검증만 담당하지만,
 조금만 확장하면 KG의 “수명 관리 시스템”이 된다.

예시:

- Rival이 엣지의 **신뢰도(conf)**를 지속 모니터링
- 특정 주제에 새 문서 등장 → Rival이 자동 재검증
- 신뢰도 하락하면 Edge에 “deprecation tag” 달고 Orchestrator에 보고

➡️ **지식이 살아 숨 쉬는 그래프**가 된다.
 이건 진짜 AI스럽고, 식상하긴커녕 “살아있는 지식망” 콘셉트로 훨씬 멋져.

#KG에 생명주기를 부여해 단순 장기메모리가 아닌, Context와의 병합?


