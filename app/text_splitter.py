"""递归字符文本分块"""
import re


class RecursiveTextSplitter:
    """递归字符文本分割器，按中文标点优先级分割"""

    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = ["\n\n", "\n", "。", "！", "？", "；", "，", " "]

    def split_text(self, text: str) -> list[str]:
        if not text:
            return []
        return self._split(text, self.separators)

    def _split(self, text: str, separators: list[str]) -> list[str]:
        if not separators or len(text) <= self.chunk_size:
            return self._merge_chunks([text])

        sep = separators[0]
        if sep == "":
            return self._merge_chunks(list(text))

        parts = text.split(sep) if sep != " " else text.split()
        chunks = []
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if len(part) > self.chunk_size:
                chunks.extend(self._split(part, separators[1:]))
            else:
                chunks.append(part + (sep if sep != " " else " "))

        return self._merge_chunks(chunks)

    def _merge_chunks(self, chunks: list[str]) -> list[str]:
        merged = []
        current = ""
        for chunk in chunks:
            if not chunk:
                continue
            if len(current) + len(chunk) <= self.chunk_size:
                current += chunk
            else:
                if current:
                    merged.append(current)
                current = chunk
        if current:
            merged.append(current)

        # 添加 overlap
        if self.chunk_overlap > 0 and len(merged) > 1:
            result = [merged[0]]
            for i in range(1, len(merged)):
                prev = merged[i - 1]
                overlap = prev[-self.chunk_overlap:] if len(prev) > self.chunk_overlap else prev
                result.append(overlap + merged[i])
            return result
        return merged

    def split_with_meta(self, text: str, page_map: dict, source_file: str) -> list[dict]:
        """
        分块并附加元数据
        page_map: {page_num: page_text}
        返回: [{"text": ..., "metadata": {"source": ..., "page": ..., "chunk_id": ...}}, ...]
        """
        raw_chunks = self.split_text(text)
        chunks = []
        char_offset = 0
        for ci, chunk_text in enumerate(raw_chunks):
            # 查找该 chunk 起始位置对应的页码
            page = self._find_page(char_offset, page_map)
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    "source": source_file,
                    "page": page,
                    "chunk_id": f"{source_file}#{ci}",
                }
            })
            char_offset += len(chunk_text)
        return chunks

    def _find_page(self, char_offset: int, page_map: dict) -> int:
        """根据字符偏移量找对应页码"""
        cumulative = 0
        for page_num in sorted(page_map.keys()):
            page_text = page_map.get(page_num, "")
            cumulative += len(page_text)
            if char_offset < cumulative:
                return page_num
        return max(page_map.keys()) if page_map else 1
