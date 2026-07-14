"""RAG 检索链 — 整合检索 + LLM 生成"""
from app.embedding import embed_query
from app.vector_store import search as vector_search
from app.llm_api import chat_completion
from app.config import load_settings


async def rag_query(
    question: str,
    chat_history: list[dict] = None,
    web_search_results: list[dict] = None,
    web_search_enabled: bool = False,
) -> dict:
    """
    执行 RAG 查询
    返回: {"answer": str, "source_type": "kb"|"web"|"no_match"|"hybrid", "source_detail": str, "sources": list}
    """
    settings = load_settings()
    top_k = settings.get("top_k", 5)
    threshold = settings.get("similarity_threshold", 0.4)

    # 1. 向量检索
    query_vec = embed_query(question)
    kb_results = vector_search(query_vec, top_k=top_k, threshold=threshold)

    # 2. 构建消息列表（将 ai -> assistant 以兼容 OpenAI API）
    messages = []
    if chat_history:
        for m in chat_history:
            role = "assistant" if m["role"] == "ai" else m["role"]
            messages.append({"role": role, "content": m["content"]})

    # 3. 构建上下文
    kb_context = ""
    sources = []
    if kb_results:
        for r in kb_results:
            src = r["metadata"].get("source", "未知来源")
            page = r["metadata"].get("page", "")
            page_str = f"P.{page}" if page else ""
            kb_context += f"[来源: {src} {page_str}]\n{r['text']}\n\n"
            sources.append(f"《{src}》{page_str}")

    context_parts = []

    if kb_context:
        context_parts.append(f"【知识库参考资料】\n{kb_context}")

    has_web_results = web_search_results and len(web_search_results) > 0
    if has_web_results:
        web_context = ""
        for r in web_search_results:
            web_context += f"[来源: {r.get('title', '网络')}]({r.get('url', '')})\n{r.get('content', '')}\n\n"
        if web_context:
            context_parts.append(f"【网络检索资料】\n{web_context}\n注意：网络资料仅供参考，其可靠性需要用户自行判断。")

    # 4. 分情况处理
    if not context_parts:
        if web_search_enabled and not has_web_results:
            answer = f"联网搜索暂未返回有效结果，同时知识库中也未找到与「{question}」直接相关的内容。建议换一种关键词重新搜索。"
            return {
                "answer": answer,
                "source_type": "no_match",
                "source_detail": "联网搜索无返回结果 + 知识库无匹配",
                "sources": [],
            }

        # 完全无匹配
        user_msg = f"""用户问题：{question}

注意：当前知识库中未找到与问题直接相关的信息，请如实告知用户，不要编造答案。建议用户尝试换一种问法或开启联网搜索功能获取更多信息。"""
        messages.append({"role": "user", "content": user_msg})
        answer = await chat_completion(messages)
        return {
            "answer": answer,
            "source_type": "no_match",
            "source_detail": "知识库中未找到相关信息",
            "sources": [],
        }

    # 有上下文（知识库 和/或 联网结果），正常 RAG 回答
    full_context = "\n".join(context_parts)
    user_msg = f"""请根据以下参考资料回答用户的问题。

{full_context}

用户问题：{question}

请给出专业、准确的回答，并在回答末尾列出引用的具体来源。"""
    messages.append({"role": "user", "content": user_msg})
    answer = await chat_completion(messages)

    # 判断回答类型
    if kb_context and has_web_results:
        source_type = "hybrid"
        source_detail = "知识库 + 网络检索"
    elif has_web_results:
        source_type = "web"
        source_detail = "来源：网络检索（仅供参考）"
    else:
        source_type = "kb"
        source_detail = sources[0] if sources else "知识库"

    return {
        "answer": answer,
        "source_type": source_type,
        "source_detail": source_detail,
        "sources": sources,
    }
