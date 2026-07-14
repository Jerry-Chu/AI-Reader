"""数据模型"""
from pydantic import BaseModel
from typing import Optional, List


# === 知识库 ===
class FileInfo(BaseModel):
    filename: str
    size_kb: float
    chunk_count: int
    status: str  # pending / processing / ready / unsupported / failed
    error: str = ""


class FileListResponse(BaseModel):
    files: List[FileInfo]


# === 聊天 ===
class ChatItem(BaseModel):
    id: str
    title: str
    created_at: str


class SendMessageRequest(BaseModel):
    chat_id: str
    message: str
    web_search: bool = False


class MessageResponse(BaseModel):
    role: str  # user / ai
    content: str
    source_type: str = "kb"  # kb / web / no_match
    source_detail: str = ""


class ChatHistoryResponse(BaseModel):
    chat_id: str
    title: str
    messages: List[MessageResponse]


# === 设置 ===
class SettingsUpdate(BaseModel):
    api_provider: Optional[str] = None
    api_key: Optional[str] = None
    model_name: Optional[str] = None
    api_url: Optional[str] = None
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None
    top_k: Optional[int] = None
    similarity_threshold: Optional[float] = None
    search_provider: Optional[str] = None
    search_api_key: Optional[str] = None
