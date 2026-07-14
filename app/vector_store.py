"""ChromaDB 向量数据库封装"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "chroma_db"
COLLECTION_NAME = "knowledge_base"

_client = None
_collection = None


def _get_client():
    global _client
    if _client is None:
        DB_PATH.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(
            path=str(DB_PATH),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _client


def get_collection():
    global _collection
    if _collection is None:
        client = _get_client()
        try:
            _collection = client.get_collection(COLLECTION_NAME)
        except Exception:
            _collection = client.create_collection(COLLECTION_NAME)
    return _collection


def reset_collection():
    """清空整个集合"""
    global _collection
    client = _get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    _collection = None
    return get_collection()


def add_documents(chunks: list[dict], embeddings: list[list[float]]):
    """添加文档块到向量库"""
    collection = get_collection()
    ids = [c["metadata"]["chunk_id"] for c in chunks]
    texts = [c["text"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )


def search(query_embedding: list[float], top_k: int = 5, threshold: float = 0.6) -> list[dict]:
    """语义检索，返回低于阈值的为空列表"""
    collection = get_collection()
    if collection.count() == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    if not results["ids"][0]:
        return []

    output = []
    for i in range(len(results["ids"][0])):
        # Chroma 返回的 distance 是余弦距离，转换为相似度（1 - distance）
        similarity = 1 - results["distances"][0][i]
        if similarity < threshold:
            continue
        output.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "similarity": round(similarity, 4),
        })
    return output


def delete_by_source(source_file: str):
    """按源文件名删除对应向量"""
    collection = get_collection()
    try:
        results = collection.get(where={"source": source_file})
        if results["ids"]:
            collection.delete(ids=results["ids"])
    except Exception:
        pass


def get_all_sources() -> list[str]:
    """获取所有已入库的源文件名"""
    collection = get_collection()
    try:
        results = collection.get(include=["metadatas"])
        seen = set()
        for m in results["metadatas"]:
            if m and "source" in m:
                seen.add(m["source"])
        return list(seen)
    except Exception:
        return []


def get_stats() -> dict:
    """获取知识库统计信息"""
    collection = get_collection()
    count = collection.count()
    sources = get_all_sources()
    return {"file_count": len(sources), "chunk_count": count, "files": sources}
