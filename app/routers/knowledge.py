"""知识库管理 API 路由"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import time
from app.document_loader import extract_text
from app.text_splitter import RecursiveTextSplitter
from app.embedding import embed_texts
from app.vector_store import add_documents, get_stats, delete_by_source, reset_collection
from app.config import load_settings
from app.logger import logger

router = APIRouter(prefix="/api/knowledge", tags=["知识库"])

UPLOADS_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传并导入文件"""
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"不支持的文件格式: {ext}，仅支持 PDF / Word / TXT")

    # 保存文件
    safe_name = f"{int(time.time())}_{file.filename}"
    filepath = UPLOADS_DIR / safe_name
    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)

    # 解析
    try:
        full_text, page_map, total_chars = extract_text(str(filepath))
    except Exception as e:
        logger.error(f"解析失败 [{file.filename}]: {e}")
        return {"filename": file.filename, "status": "failed", "error": str(e)}

    # 纯图片 PDF 检测
    if total_chars < 50:
        return {"filename": file.filename, "status": "unsupported", "error": "该 PDF 为扫描件或图片格式，无法提取文字内容"}

    # 分块
    settings = load_settings()
    splitter = RecursiveTextSplitter(
        chunk_size=settings.get("chunk_size", 512),
        chunk_overlap=settings.get("chunk_overlap", 50),
    )
    chunks = splitter.split_with_meta(full_text, page_map, file.filename)

    if not chunks:
        return {"filename": file.filename, "status": "failed", "error": "解析后无有效文本内容"}

    # 向量化 + 入库
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)
    add_documents(chunks, embeddings)

    logger.info(f"导入完成 [{file.filename}]: {len(chunks)} 个分块")

    return {
        "filename": file.filename,
        "status": "ready",
        "chunk_count": len(chunks),
        "total_chars": total_chars,
        "file_size_kb": round(len(content) / 1024, 1),
    }


@router.get("/files")
async def list_files():
    """获取文件列表"""
    stats = get_stats()
    return {"files": stats.get("files", [])}


@router.get("/stats")
async def knowledge_stats():
    """获取知识库统计"""
    stats = get_stats()
    return stats


@router.delete("/files/{filename:path}")
async def delete_file(filename: str):
    """删除指定文件"""
    delete_by_source(filename)
    # 同时删除上传的文件
    for f in UPLOADS_DIR.iterdir():
        if f.name.endswith(filename):
            f.unlink(missing_ok=True)
    logger.info(f"删除文件: {filename}")
    return {"status": "deleted", "filename": filename}


@router.post("/clear")
async def clear_all():
    """清空知识库"""
    reset_collection()
    # 清空上传目录
    for f in UPLOADS_DIR.iterdir():
        if f.is_file():
            f.unlink()
    logger.info("知识库已清空")
    return {"status": "cleared"}
