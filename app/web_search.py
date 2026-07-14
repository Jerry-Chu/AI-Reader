"""联网搜索模块 — DuckDuckGo（免费，无需 API Key）"""
from ddgs import DDGS
from app.logger import logger


async def web_search(query: str, max_results: int = 5) -> list[dict]:
    """搜索网络，返回 [{title, url, content}, ...]"""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            output = []
            for r in results:
                output.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "content": r.get("body", ""),
                })
            logger.info(f"联网搜索 [{query[:20]}]: {len(output)} 条结果")
            return output
    except Exception as e:
        logger.error(f"联网搜索失败 [{query[:20]}]: {e}")
        return []
