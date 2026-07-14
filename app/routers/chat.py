"""对话管理 API 路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import json
from pathlib import Path

from app.rag_chain import rag_query
from app.web_search import web_search
from app.vector_store import get_stats
from app.logger import logger

router = APIRouter(prefix="/api/chat", tags=["对话"])

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
CONV_FILE = DATA_DIR / "conversations.json"


def _load_convs() -> dict:
    if CONV_FILE.exists():
        try:
            return json.loads(CONV_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_convs(data: dict):
    CONV_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class SendMsgReq(BaseModel):
    chat_id: str
    message: str
    web_search: bool = False


class CreateConvReq(BaseModel):
    title: Optional[str] = None


@router.get("/list")
async def list_conversations():
    """获取对话列表"""
    convs = _load_convs()
    result = []
    for cid, c in convs.items():
        result.append({
            "id": cid,
            "title": c.get("title", "未命名对话"),
            "created_at": c.get("created_at", ""),
            "message_count": len(c.get("messages", [])),
        })
    # 按创建时间倒序
    result.sort(key=lambda x: x["created_at"], reverse=True)
    return {"conversations": result}


@router.post("/create")
async def create_conversation(req: CreateConvReq):
    """新建对话"""
    convs = _load_convs()
    cid = f"chat_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    convs[cid] = {
        "title": req.title or "未命名对话",
        "created_at": datetime.now().isoformat(),
        "messages": [],
    }
    _save_convs(convs)
    return {"chat_id": cid, "title": req.title or "未命名对话"}


@router.get("/history/{chat_id}")
async def get_history(chat_id: str):
    """获取对话历史"""
    convs = _load_convs()
    conv = convs.get(chat_id)
    if not conv:
        raise HTTPException(404, "对话不存在")
    return {
        "chat_id": chat_id,
        "title": conv["title"],
        "messages": conv["messages"],
    }


@router.post("/send")
async def send_message(req: SendMsgReq):
    """发送消息（核心 RAG 链路）"""
    convs = _load_convs()
    conv = convs.get(req.chat_id)
    if not conv:
        raise HTTPException(404, "对话不存在")

    # 检查知识库是否为空
    stats = get_stats()
    if stats["chunk_count"] == 0 and not req.web_search:
        return {
            "role": "ai",
            "content": "知识库中暂无内容，请先导入资料文件后再提问。",
            "source_type": "no_match",
            "source_detail": "",
        }

    # 添加用户消息
    user_msg = {"role": "user", "content": req.message, "source_type": "user", "source_detail": ""}
    conv["messages"].append(user_msg)

    # 自动命名对话（首次提问）
    if conv["title"] == "未命名对话":
        files = stats.get("files", [])
        if files:
            # 取第一个文件名（去掉扩展名）作为对话标题
            title = files[0]
            for ext in [".pdf", ".docx", ".txt"]:
                if title.endswith(ext):
                    title = title[:-len(ext)]
                    break
            conv["title"] = title
        else:
            conv["title"] = req.message[:20]

    # 构建历史消息（只传 user/ai 类型的消息）
    chat_history = []
    for m in conv["messages"]:
        if m["role"] in ("user", "ai"):
            chat_history.append({"role": m["role"], "content": m.get("content", "")})

    try:
        # 联网搜索（如果开启）
        web_results = None
        if req.web_search:
            web_results = await web_search(req.message)

        # 执行 RAG 查询
        result = await rag_query(
            question=req.message,
            chat_history=chat_history[:-1],  # 最后一条是当前问题，不重复
            web_search_results=web_results,
            web_search_enabled=req.web_search,
        )

        ai_msg = {
            "role": "ai",
            "content": result["answer"],
            "source_type": result["source_type"],
            "source_detail": result["source_detail"],
        }
        conv["messages"].append(ai_msg)
        _save_convs(convs)

        logger.info(f"问答 [{conv['title']}]: {req.message[:30]}...")

        return ai_msg

    except ValueError as e:
        error_msg = {
            "role": "ai",
            "content": f"API 调用失败：{str(e)}。请检查设置中的 API 配置。",
            "source_type": "error",
            "source_detail": str(e),
        }
        conv["messages"].append(error_msg)
        _save_convs(convs)
        return error_msg

    except Exception as e:
        logger.error(f"问答异常: {e}")
        error_msg = {
            "role": "ai",
            "content": f"系统处理出错：{str(e)}",
            "source_type": "error",
            "source_detail": str(e),
        }
        conv["messages"].append(error_msg)
        _save_convs(convs)
        return error_msg


@router.delete("/{chat_id}")
async def delete_conversation(chat_id: str):
    """删除对话"""
    convs = _load_convs()
    if chat_id not in convs:
        raise HTTPException(404, "对话不存在")
    if len(convs) <= 1:
        raise HTTPException(400, "至少保留一个对话")
    del convs[chat_id]
    _save_convs(convs)
    return {"status": "deleted"}
