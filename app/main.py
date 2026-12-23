from __future__ import annotations

import asyncio
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

APP_DIR = Path(__file__).resolve().parent
PROFILE_PATH = APP_DIR / "profile.json"

PROJECTS: list[dict[str, Any]] = [
    {
        "id": "da1",
        "code": "DA1",
        "number": "01",
        "category": "classification",
        "category_label": "Phân loại đa lớp",
        "title": "Iris Species Classification API",
        "subtitle": "Phân loại 3 loài hoa Diên Vĩ trên FastAPI",
        "url": os.getenv("DA1_URL", "https://iris-fastapi-1-ihz8.onrender.com").rstrip("/"),
        "health_paths": ["/health", "/"],
        "algorithm": "Scikit-Learn Classification Pipeline",
        "dataset": "Iris Dataset (150 mẫu, 4 đặc trưng hình thái)",
        "input_desc": "Sepal Length/Width & Petal Length/Width (cm)",
        "output_desc": "Tên loài (Setosa, Versicolor, Virginica) kèm xác suất",
        "summary": (
            "Ứng dụng dự đoán loài hoa Iris tức thì thông qua giao diện nhập liệu trực quan "
            "và REST API chuẩn hóa Pydantic, đóng gói mô hình độc lập trên FastAPI."
        ),
        "highlights": [
            "Đóng gói mô hình độc lập và nạp một lần khi khởi động dịch vụ.",
            "Kiểm tra dữ liệu đầu vào tự động bằng Pydantic Schema.",
            "Hỗ trợ kiểm thử trực tiếp qua Swagger UI (/docs) và giao diện web."
        ],
        "tags": ["FastAPI", "Classification", "Scikit-Learn"],
    },
    {
        "id": "da2",
        "code": "DA2",
        "number": "02",
        "category": "classification",
        "category_label": "Phân loại y khoa",
        "title": "Breast Cancer Diagnostic SVM",
        "subtitle": "Hỗ trợ sàng lọc khối u tuyến vú bằng SVM",
        "url": os.getenv("DA2_URL", "https://breast-cancer-1-wcxr.onrender.com").rstrip("/"),
        "health_paths": ["/health", "/"],
        "algorithm": "StandardScaler + RBF Support Vector Machine",
        "dataset": "Wisconsin Breast Cancer (569 mẫu, 30 đặc trưng tế bào)",
        "input_desc": "30 chỉ số hình thái nhân tế bào FNA (mean, SE, worst)",
        "output_desc": "Kết luận Lành tính / Ác tính kèm xác suất nguy cơ",
        "summary": (
            "Hệ thống phân loại khối u tuyến vú sử dụng đường ống chuẩn hóa StandardScaler "
            "kết hợp SVM nhân RBF, tối ưu hóa khả năng phát hiện ca nguy cơ cao."
        ),
        "highlights": [
            "Pipeline tiền xử lý và huấn luyện khép kín ngăn ngừa rò rỉ dữ liệu.",
            "Tách bạch rõ lớp suy luận mô hình, siêu dữ liệu (/metadata) và giao diện.",
            "Triển khai độc lập dưới dạng dịch vụ web phản hồi nhanh trên Render."
        ],
        "tags": ["SVM", "Medical ML", "FastAPI"],
    },
    {
        "id": "da3",
        "code": "DA3",
        "number": "03",
        "category": "timeseries",
        "category_label": "Chuỗi thời gian thực",
        "title": "Air Quality Realtime Forecast",
        "subtitle": "Dự báo nồng độ bụi mịn PM2.5 đa trạm thời gian thực",
        "url": os.getenv("DA3_URL", "https://air-forecast.onrender.com").rstrip("/"),
        "health_paths": ["/health", "/api/v1/model", "/"],
        "algorithm": "Random Forest & Ensemble Learning",
        "dataset": "Beijing Multi-Site Air-Quality (12 trạm, chuỗi giờ)",
        "input_desc": "Luồng quan trắc khí tượng & ô nhiễm đa biến theo giờ",
        "output_desc": "Dự báo PM2.5 chân trời +1 giờ & trực quan hóa sai số",
        "summary": (
            "Nền tảng dự báo chất lượng không khí thời gian thực áp dụng đặc trưng tuần hoàn sin/cos, "
            "độ trễ (lag) và thống kê trượt nhân quả kết hợp tiêu thụ luồng liên tục."
        ),
        "highlights": [
            "Phân chia tập theo trục thời gian và tạo đặc trưng shift-before-roll chống data leakage.",
            "Tiêu thụ luồng quan trắc thời gian thực kèm bộ đệm lịch sử trong RAM.",
            "Hợp nhất Forecast API và Dashboard giám sát trong một dịch vụ Render."
        ],
        "tags": ["Time-Series", "Ensemble ML", "Realtime"],
    },
    {
        "id": "da4",
        "code": "DA4",
        "number": "04",
        "category": "recsys",
        "category_label": "Hệ thống gợi ý",
        "title": "MovieMatch Recommender",
        "subtitle": "Gợi ý phim thông minh theo Lọc cộng tác",
        "url": os.getenv("DA4_URL", "https://movie-match-w4o0.onrender.com").rstrip("/"),
        "health_paths": ["/health", "/"],
        "algorithm": "Item-Based Collaborative Filtering (Cosine Similarity)",
        "dataset": "MovieLens Dataset (~9.742 phim, ma trận tương tác thưa)",
        "input_desc": "Tên phim, mã phim hoặc thể loại yêu thích",
        "output_desc": "Top phim tương đồng nhất kèm điểm độ tương tự",
        "summary": (
            "Ứng dụng gợi ý phim xây dựng trên ma trận thưa MovieLens, tiền tính toán độ tương đồng "
            "giữa các bộ phim giúp tra cứu danh sách gợi ý với độ trễ cực thấp."
        ),
        "highlights": [
            "Tối ưu lưu trữ ma trận thưa và chỉ mục tương đồng cho tốc độ phản hồi nhanh.",
            "Tìm kiếm linh hoạt theo tên phim, thể loại và hiển thị điểm tương thích.",
            "Triển khai độc lập, dễ dàng nâng cấp dữ liệu phim và mô hình gợi ý."
        ],
        "tags": ["RecSys", "Cosine Similarity", "MovieLens"],
    },
]


def load_profile() -> dict[str, Any]:
    with PROFILE_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_initials(full_name: str) -> str:
    parts = [p for p in (full_name or "ML").strip().split() if p]
    if not parts:
        return "ML"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


async def probe_project(project: dict[str, Any], timeout_s: float = 10.0) -> dict[str, Any]:
    start = time.perf_counter()
    base = project["url"]
    last_error = ""
    async with httpx.AsyncClient(follow_redirects=True, timeout=timeout_s) as client:
        for path in project["health_paths"]:
            try:
                resp = await client.get(f"{base}{path}")
                latency_ms = round((time.perf_counter() - start) * 1000)
                if resp.status_code < 500:
                    return {
                        "id": project["id"],
                        "url": base,
                        "status": "online",
                        "http_status": resp.status_code,
                        "latency_ms": latency_ms,
                        "checked_path": path,
                    }
                last_error = f"HTTP {resp.status_code}"
            except httpx.TimeoutException:
                last_error = "Đang đánh thức (Render Free cold start)"
                break
            except Exception as exc:
                last_error = type(exc).__name__
    latency_ms = round((time.perf_counter() - start) * 1000)
    return {
        "id": project["id"],
        "url": base,
        "status": "waking",
        "http_status": None,
        "latency_ms": latency_ms,
        "detail": last_error or "Dịch vụ đang khởi động",
    }


app = FastAPI(
    title="Central ML Applications Hub",
    description="Ứng dụng web trung tâm giới thiệu bản thân và kết nối 4 dự án Học Máy độc lập (DA1–DA4).",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home(request: Request):
    profile = load_profile()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "profile": profile,
            "initials": compute_initials(profile.get("full_name", "ML")),
            "projects": PROJECTS,
            "projects_json": json.dumps(PROJECTS, ensure_ascii=False),
            "profile_json": json.dumps(profile, ensure_ascii=False),
        },
    )


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "central-ml-hub",
        "projects_count": len(PROJECTS),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/overview")
async def api_overview():
    return {
        "profile": load_profile(),
        "projects": PROJECTS,
    }


@app.get("/api/status")
async def api_status():
    results = await asyncio.gather(*(probe_project(p, timeout_s=8.0) for p in PROJECTS))
    online_count = sum(1 for r in results if r["status"] == "online")
    return {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "online_count": online_count,
        "total": len(PROJECTS),
        "services": results,
    }


@app.post("/api/wake/{project_id}")
async def api_wake(project_id: str):
    if project_id == "all":
        results = await asyncio.gather(*(probe_project(p, timeout_s=18.0) for p in PROJECTS))
        return {
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "online_count": sum(1 for r in results if r["status"] == "online"),
            "total": len(PROJECTS),
            "services": results,
        }
    target = next((p for p in PROJECTS if p["id"] == project_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Không tìm thấy dự án yêu cầu.")
    result = await probe_project(target, timeout_s=20.0)
    return result
