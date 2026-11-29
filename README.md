# Property Graph Observer

응급실, 약국, 의료 질의응답을 각자의 속성 그래프(Property Graph)로 관리하면, 지역과 증상이 함께 들어온 질문에는 어떤 그래프를 연결해야 할까? 이 프로젝트는 **질의에 필요한 도메인만 선택하고 연결하는 검색 증강 생성(RAG) 구조**를 제안한다.

![의료 지식 책, 병원, 약국을 세 개의 섬으로 표현하고 관측기가 선택한 두 섬에만 빛의 다리를 놓는 개념도](docs/assets/domain-bridges.webp)

## 질문 하나가 지나가는 경로

“이 지역에서 늦게까지 문을 여는 약국은 어디인가?”라는 질문이라면 위치와 영업시간이 필요하다. 설계에서 Kanana는 질문이 요구하는 도메인을 정하고, Observer는 이미 가진 정보로 답할 수 있는지 판단한다. 새 정보가 필요하면 도메인 에이전트가 외부 자료를 읽어 해당 그래프를 확장한다. 서로 다른 그래프의 정보가 함께 필요할 때 Linking Graph가 관련 노드를 잇는다.

공개 코드에서 직접 살펴볼 수 있는 부분은 **공공데이터 조회 서버**와 **모델·도구 클라이언트 예제**다. Observer의 트리거, Neo4j에 저장하는 그래프 빌더, 그래프 간 연결의 전체 설계는 제안서에 정리했다. [최종 제안서](PG_Observer%20최종%20제안서.docx) · [PG-RAG 구조도](PG-RAG.png) · [설계 메모](feedback.md)

## 로컬에서 도구 목록 보기

응급의료 서버는 FastAPI로 구현한 HTTP 인터페이스다. 저장소 루트에서 아래 명령으로 서버를 시작한다.

```sh
python3 -m pip install fastapi uvicorn requests xmltodict
python3 -m uvicorn emergency_mcp:app --host 127.0.0.1 --port 8001
```

다른 터미널에서 목록을 요청한다. 이 조회는 공공데이터 API를 호출하지 않으며 응급의료기관 목록, 기관 상세, 가용 병상에 대응하는 세 도구의 이름과 설명을 돌려준다.

```sh
curl http://127.0.0.1:8001/tools
```

- **응급의료** · `GET /tools`로 도구를 찾고 `POST /invoke/{tool_name}`로 호출한다. 실제 기관 정보를 조회할 때는 공공데이터포털 서비스 키가 필요하다. 서버 파일은 `emergency_mcp.py`다.
- **약국** · `medical_mcp:app`의 `GET /capabilities`는 약국 목록, 위치, 상세, 전체 정보 조회 도구와 인자를 설명한다. 서버 파일은 `medical_mcp.py`다.
- **클라이언트** · 모델을 로드하고 대화하는 코드와 원격 도구를 호출하는 예제가 있다. [Kanana 클라이언트](kanana_client.py) · [MCP 클라이언트](mcp_client.py)
