"""LLM API 封装 — 支持 DeepSeek / OpenAI / 智谱等"""
import httpx
from app.config import load_settings


API_PROVIDERS = {
    "deepseek": {
        "url": "https://api.deepseek.com",
        "model": "deepseek-chat",
    },
    "openai": {
        "url": "https://api.openai.com",
        "model": "gpt-4o-mini",
    },
    "zhipu": {
        "url": "https://open.bigmodel.cn/api/paas/v4",
        "model": "glm-4-flash",
    },
}

SYSTEM_PROMPT = """你是一个专业的阅读助手。请根据提供的参考资料回答用户问题。

规则：
1. 优先使用知识库参考资料中的内容回答问题
2. 回答必须基于参考资料，不要编造不存在的内容
3. 如果参考资料不足以回答，请如实告知
4. 标注信息来源（文件名和页码）
5. 使用中文回答，保持专业、简洁"""


def _get_api_config():
    """获取当前API配置"""
    settings = load_settings()
    provider = settings.get("api_provider", "deepseek")
    provider_info = API_PROVIDERS.get(provider, API_PROVIDERS["deepseek"])

    api_url = settings.get("api_url") or provider_info["url"]
    api_key = settings.get("api_key", "")
    model = settings.get("model_name") or provider_info["model"]

    # 确保 URL 以 /v1 结尾（兼容不同格式）
    api_url = api_url.rstrip("/")
    if not api_url.endswith("/v1"):
        api_url += "/v1"

    return api_url, api_key, model


async def chat_completion(messages: list[dict]) -> str:
    """调用 LLM API 生成回答 (非流式)"""
    api_url, api_key, model = _get_api_config()

    if not api_key:
        raise ValueError("API Key 未配置，请在设置中填写")

    url = f"{api_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages,
        ],
        "temperature": 0.3,
        "max_tokens": 2048,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(url, json=payload, headers=headers)
        if resp.status_code == 401:
            raise ValueError("API Key 无效，请检查设置中的 API Key")
        elif resp.status_code == 429:
            raise ValueError("API 配额不足，请检查账户余额")
        elif resp.status_code != 200:
            raise ValueError(f"API 调用异常 (HTTP {resp.status_code}): {resp.text[:200]}")

        data = resp.json()
        return data["choices"][0]["message"]["content"]
