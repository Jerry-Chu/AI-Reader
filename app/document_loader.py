"""文档解析：PDF / Word / TXT 纯文本提取（兼容 Python 3.14）"""
import re
from pypdf import PdfReader
from docx import Document as DocxDocument
from pathlib import Path


def _is_chinese_char(ch: str) -> bool:
    """判断是否为中文字符"""
    return '\u4e00' <= ch <= '\u9fff' or '\u3000' <= ch <= '\u303f' or '\uff00' <= ch <= '\uffef'


def _chinese_ratio(text: str) -> float:
    """计算中文字符占比"""
    if not text:
        return 0.0
    chinese_count = sum(1 for ch in text if _is_chinese_char(ch))
    return chinese_count / max(len(text), 1)


def extract_pdf(filepath: str) -> tuple[str, dict, int]:
    """提取PDF纯文本，返回 (全文, {页码: 该页文本}, 有效字符数)
    自动过滤目录页、封面页等无实际内容的页面"""
    doc = PdfReader(filepath)
    full_text = []
    page_map = {}
    total_chars = 0
    for page_num in range(len(doc.pages)):
        page = doc.pages[page_num]
        text = page.extract_text() or ""
        text = text.strip()
        # 过滤：字符太少 或 中文字符占比太低（目录/封面）
        if len(text) < 50 or _chinese_ratio(text) < 0.1:
            text = ""
        page_map[page_num + 1] = text
        full_text.append(text)
        total_chars += len(text)
    return "\n".join(full_text), page_map, total_chars


def extract_docx(filepath: str) -> tuple[str, dict, int]:
    """提取Word纯文本，返回 (全文, {段落序号: 文本}, 有效字符数)"""
    doc = DocxDocument(filepath)
    texts = []
    para_map = {}
    for i, para in enumerate(doc.paragraphs):
        t = para.text.strip()
        if t:
            texts.append(t)
            para_map[i + 1] = t
    return "\n".join(texts), para_map, sum(len(t) for t in texts)


def extract_txt(filepath: str) -> tuple[str, dict, int]:
    """提取TXT纯文本"""
    text = Path(filepath).read_text(encoding="utf-8", errors="replace")
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    return text, {i + 1: l for i, l in enumerate(lines) if l}, len(text)


def extract_text(filepath: str) -> tuple[str, dict, int]:
    """统一入口，返回 (全文, 位置映射, 有效字符数)"""
    ext = Path(filepath).suffix.lower()
    if ext == ".pdf":
        return extract_pdf(filepath)
    elif ext == ".docx":
        return extract_docx(filepath)
    elif ext == ".txt":
        return extract_txt(filepath)
    else:
        raise ValueError(f"不支持的文件格式: {ext}")
