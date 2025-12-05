#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Medical Domain MCP Server — Pharmacy API 기반
-----------------------------------------------
- 공공데이터포털 '전국 약국 정보 조회 서비스' 기반
- XML → JSON 변환
- MCP 규약에 맞춘 capabilities + invoke 구조
- provenance, reliability(신뢰성 정보) 포함
"""

import requests
import xmltodict
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import os

# ==========================================
# 🔑 공공데이터 약국 API KEY
# ==========================================
PHARMACY_API_KEY = "b165c03335f43983ad93bb5a3039044f56e5fada08e75bc83d25c04bb1494089"

BASE_URL = "https://apis.data.go.kr/B552657/ErmctInsttInfoInqireService"


# ==========================================
# 📌 MCP 서버 초기화
# ==========================================
app = FastAPI(
    title="Medical-MCP (Pharmacy Domain)",
    description="Government Pharmacy API 기반 MCP Server",
    version="1.0.0",
)


# ==========================================
# 📌 MCP 규약 - Capabilities
# ==========================================
@app.get("/capabilities")
def capabilities():
    return {
        "mcp_version": "1.0",
        "domain": "medical_pharmacy",
        "tools": [
            {
                "name": "pharmacy_list",
                "description": "시도/시군구/진료일자 기준 약국 목록 조회",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "sido": {"type": "string"},
                        "gungu": {"type": "string"},
                        "dutyTime": {"type": "string"},
                    },
                    "required": ["sido"],
                },
            },
            {
                "name": "pharmacy_location",
                "description": "경도/위도 반경 내 약국 조회",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "lat": {"type": "string"},
                        "lon": {"type": "string"},
                        "radius": {"type": "string"},
                    },
                    "required": ["lat", "lon"],
                },
            },
            {
                "name": "pharmacy_detail",
                "description": "약국 ID로 상세정보 조회",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "hpid": {"type": "string"},
                    },
                    "required": ["hpid"],
                },
            },
            {
                "name": "pharmacy_full",
                "description": "전국 약국 FullData 조회",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                },
            },
        ],
    }


# ==========================================
# 📌 유틸: XML → JSON
# ==========================================
def call_api(endpoint: str, params: dict):
    params["serviceKey"] = PHARMACY_API_KEY

    url = f"{BASE_URL}/{endpoint}"
    res = requests.get(url, params=params)

    data = xmltodict.parse(res.text)
    return data


# ==========================================
# 📌 MCP Invoke Schema
# ==========================================
class InvokeArgs(BaseModel):
    arguments: dict


# ==========================================
# 📌 MCP Invoke Handler
# ==========================================
@app.post("/invoke/{tool_name}")
def invoke(tool_name: str, payload: InvokeArgs):
    args = payload.arguments

    if tool_name == "pharmacy_list":
        data = call_api("getParmacyListInfoInqire", {
            "Q0": args.get("sido"),
            "Q1": args.get("gungu", ""),
            "QT": args.get("dutyTime", "1"),
        })

    elif tool_name == "pharmacy_location":
        data = call_api("getParmacyLcinfoInqire", {
            "WGS84_LON": args.get("lon"),
            "WGS84_LAT": args.get("lat"),
            "radius": args.get("radius", "2000")
        })

    elif tool_name == "pharmacy_detail":
        data = call_api("getParmacyBasisList", {
            "HPID": args.get("hpid"),
        })

    elif tool_name == "pharmacy_full":
        data = call_api("getParmacyFullDown", {})

    else:
        return {"error": "Unknown tool name"}

    # MCP 표준: provenance + reliability 포함
    response = {
        "type": "result",
        "tool": tool_name,
        "retrieved_at": datetime.utcnow().isoformat(),
        "source": {
            "dataset": "국립중앙의료원_전국 약국 정보 조회 서비스",
            "authority": "행정안전부 / 국립중앙의료원",
            "url": BASE_URL,
            "license": "이용허락범위 제한 없음",
        },
        "reliability": {
            "confidence": 1.0,         # 정부 공식 API → 신뢰도 100%
            "freshness": "realtime",
            "provider_type": "government_official"
        },
        "raw": data,  # 원문 전체
    }

    return response
