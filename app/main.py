"""FastAPI 主入口"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.routers import knowledge, chat, settings
from app.logger import logger

app = FastAPI(title="AI 阅读助手", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== API 路由 =====
app.include_router(knowledge.router)
app.include_router(chat.router)
app.include_router(settings.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/debug/search")
async def debug_search(q: str = "test"):
    """调试：测试联网搜索是否正常"""
    from app.web_search import web_search
    results = await web_search(q)
    return {"query": q, "count": len(results), "results": results[:3]}


# ===== 静态文件（挂载到 /static 路径下）=====
STATIC_DIR = Path(__file__).resolve().parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ===== 前端页面（兜底路由，所有非 API 请求返回 index.html）=====
INDEX_HTML = STATIC_DIR / "index.html"


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """非 API 请求返回 index.html，支持前端路由"""
    full_path = full_path.lstrip("/")
    # 排除 API 路径
    if full_path.startswith("api/") or full_path.startswith("static/"):
        return FileResponse(INDEX_HTML, status_code=404) if INDEX_HTML.exists() else {"error": "not found"}
    if INDEX_HTML.exists():
        return FileResponse(INDEX_HTML)
    return {"error": "index.html not found"}


@app.on_event("startup")
async def startup():
    logger.info("AI 阅读助手服务启动")
