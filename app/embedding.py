"""Embedding 模型封装 — BGE-small-zh 本地运行"""
from sentence_transformers import SentenceTransformer
import numpy as np
from pathlib import Path

_model = None
_MODEL_NAME = "BAAI/bge-small-zh-v1.5"
_CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "models"


def get_embedding_model():
    global _model
    if _model is None:
        _CACHE_DIR.mkdir(parents=True, exist_ok=True)
        _model = SentenceTransformer(_MODEL_NAME, cache_folder=str(_CACHE_DIR))
    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """批量向量化文本"""
    model = get_embedding_model()
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return embeddings.tolist()


def embed_query(text: str) -> list[float]:
    """单个查询向量化"""
    model = get_embedding_model()
    emb = model.encode(text, normalize_embeddings=True, show_progress_bar=False)
    return emb.tolist()
