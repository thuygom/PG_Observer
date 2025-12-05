import uvicorn
import requests
import xmltodict
from fastapi import FastAPI, Request

app = FastAPI()

SERVICE_KEY = "b165c03335f43983ad93bb5a3039044f56e5fada08e75bc83d25c04bb1494089"  # 반드시 너의 key로 교체

BASE = "https://apis.data.go.kr/B552657/ErmctInfoInqireService"

# ---------------------------------------------------------
# 유틸: XML → dict, cred 붙이기
# ---------------------------------------------------------
def call_api(endpoint, params):
    params["serviceKey"] = SERVICE_KEY
    try:
        res = requests.get(f"{BASE}/{endpoint}", params=params, timeout=5)
        res.raise_for_status()
        data = xmltodict.parse(res.text)
        return {
            "data": data,
            "cred": {
                "source": "국립중앙의료원 응급의료정보 조회서비스",
                "provider": "data.go.kr",
                "timestamp": res.headers.get("Date", None),
                "query_params": params
            }
        }
    except Exception as e:
        return {
            "error": str(e),
            "cred": {"provider": "data.go.kr", "error": True}
        }

# ---------------------------------------------------------
# MCP Tools 정의
# ---------------------------------------------------------

TOOLS = {
    "get_er_list": {
        "func": lambda args: call_api(
            "getEgytBassInfoInqire",
            {
                "STAGE1": args.get("sido"),
                "STAGE2": args.get("sigungu", ""),
                "pageNo": args.get("page", 1),
                "numOfRows": args.get("rows", 10),
            }
        ),
        "desc": "응급의료기관 목록 조회"
    },

    "get_er_detail": {
        "func": lambda args: call_api(
            "getEgytBassInfoInqire",   # 같은 endpoint 내부에서 hpid 필터
            {
                "HPID": args.get("hpid"),
                "pageNo": 1,
                "numOfRows": 1,
            }
        ),
        "desc": "응급의료기관 기본 정보 조회"
    },

    "get_er_realtime_beds": {
        "func": lambda args: call_api(
            "getStrmBassInfoInqire",
            {
                "STAGE1": args.get("sido"),
                "STAGE2": args.get("sigungu", ""),
                "pageNo": args.get("page", 1),
                "numOfRows": args.get("rows", 10),
            }
        ),
        "desc": "실시간 가용 병상 정보 조회"
    }
}

# ---------------------------------------------------------
# MCP 엔드포인트: /tools  /invoke/{tool}
# ---------------------------------------------------------

@app.get("/tools")
def list_tools():
    return {
        "tools": [
            {"name": name, "description": t["desc"]}
            for name, t in TOOLS.items()
        ]
    }

@app.post("/invoke/{tool_name}")
async def invoke(tool_name: str, request: Request):
    if tool_name not in TOOLS:
        return {"error": "Unknown tool name"}

    body = await request.json()
    args = body.get("arguments", {})
    result = TOOLS[tool_name]["func"](args)
    return result


# ---------------------------------------------------------
# 실행
# ---------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
