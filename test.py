import os
import requests
import json

# 配置 OpenRouter
api_key = os.getenv("OPENROUTER_API_KEY", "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")

# OpenRouter API 端点
url = "https://openrouter.ai/api/v1/chat/completions"

# 定义 Google Search 工具（OpenRouter 支持的工具格式）
tools = [
    {
        "type": "function",
        "function": {
            "name": "google_search",
            "description": "使用 Google 搜索获取最新信息。可以搜索当前日期、天气、新闻等实时信息。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "要搜索的查询内容"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    # "HTTP-Referer": "https://github.com/your-repo",  # 可选，用于追踪
    # "X-Title": "Test Script"  # 可选
}

payload = {
    "model": "google/gemini-2.5-flash:online",
    "messages": [
        {
            "role": "user",
            "content": "你知道什么是geo吗？"
        }
    ],
    "tools": tools,
    "tool_choice": "auto",  # 让模型决定是否使用工具
    "temperature": 0.7,
    "max_tokens": 2000
}

try:
    print("发送请求到 OpenRouter...")
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    
    result = response.json()
    print("\n=== API 响应 ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 解析响应
    if "choices" in result and len(result["choices"]) > 0:
        choice = result["choices"][0]
        message = choice.get("message", {})
        
        print("\n=== 模型回答 ===")
        print("内容:", message.get("content", "无内容"))
    else:
        print("❌ 响应格式异常")
        
except requests.exceptions.RequestException as e:
    print(f"❌ 请求错误：{e}")
    if hasattr(e, 'response') and e.response is not None:
        print(f"响应内容：{e.response.text}")
except Exception as e:
    print(f"❌ 错误：{e}")
    import traceback
    traceback.print_exc()