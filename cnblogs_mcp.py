"""
博客园 MCP 服务
通过博客园 Open API 发布博文
"""

import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from fastmcp import FastMCP

# 加载 .env 配置
load_dotenv()

# 创建 MCP 服务
mcp = FastMCP("cnblogs-mcp")

# 博客园 API 配置
CNBLOGS_API_URL = "https://i.cnblogs.com/openapi/v1/posts"
CNBLOGS_TOKEN = os.getenv("CNBLOGS_TOKEN", "")


@mcp.tool()
def create_post(title: str, body: str, tags: list[str] = None) -> dict:
    """发布博文到博客园
    
    Args:
        title: 博文标题
        body: 博文内容（Markdown 格式）
        tags: 博文标签（可选，1-5个）

    Returns:
        dict: 包含 success、postId、postUrl 或 error
    """
    # 检查 token
    if not CNBLOGS_TOKEN:
        return {
            "success": False,
            "error": "未配置 CNBLOGS_TOKEN。请在 .env 文件中设置。"
        }

    # API 地址
    url = "https://i.cnblogs.com/openapi/v1/posts"

    # 验证输入
    if not title or not title.strip():
        return {
            "success": False,
            "error": "标题不能为空"
        }

    if not body or not body.strip():
        return {
            "success": False,
            "error": "内容不能为空"
        }

    # 发送请求
    headers = {
        "Authorization": f"Bearer {CNBLOGS_TOKEN}",
        "Authorization-Type": "pat",
        "Content-Type": "application/json"
    }

    # 请求体
    payload = {
        "Title": title.strip(),
        "Body": body.strip(),
        "PostType": 0, # BlogPost
        "PostFormat": 1, # Markdown
        "IsPublished": True,
        "IsAllowComments": True,
        "Categories": ["AI随笔"]
    }
    
    if tags:
        # 限制最多5个标签
        payload["Tags"] = tags[:5]
    else:
        # 如果没有提供标签，给一个默认的
        payload["Tags"] = ["AI随笔"]

    try:
        response = requests.post(
            CNBLOGS_API_URL,
            json=payload,
            headers=headers,
            timeout=30
        )

        if response.status_code == 200 or response.status_code == 201:
            data = response.json()
            return {
                "success": True,
                "postId": data.get("id", data.get("postId", data.get("value", {}).get("postId"))),
                "postUrl": data.get("url", data.get("postUrl", data.get("value", {}).get("postUrl"))),
                "raw_response": data
            }
        else:
            return {
                "success": False,
                "error": f"API 错误: {response.status_code} - {response.text}"
            }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "请求超时，请稍后重试"
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"网络错误: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"未知错误: {str(e)}"
        }


if __name__ == "__main__":
    mcp.run(show_banner=False)
