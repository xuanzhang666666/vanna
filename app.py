"""
Vanna FastAPI Server Example
使用Docker部署的示例应用
"""
import os
from pathlib import Path
from typing import Optional

from vanna import Agent, AgentConfig
from vanna.core.registry import ToolRegistry
from vanna.integrations.anthropic import AnthropicLlmService
from vanna.integrations.sqlite import SqliteRunner
from vanna.tools import RunSqlTool, VisualizeDataTool
from vanna.tools.file_system import LocalFileSystem
from vanna.servers.fastapi import VannaFastAPIServer
from vanna.core.user import UserResolver, RequestContext, User
from vanna.capabilities.agent_memory import AgentMemory
from vanna.integrations.local.agent_memory.in_memory import DemoAgentMemory


class CookieEmailUserResolver(UserResolver):
    """从cookie中提取用户邮箱的简单resolver"""

    def __init__(self, cookie_name: str = "vanna_email"):
        self.cookie_name = cookie_name

    async def resolve_user(self, request_context: RequestContext) -> User:
        # 从cookie中获取邮箱
        email = request_context.cookies.get(self.cookie_name)
        if email:
            return User(
                id=email,
                username=email.split("@")[0] if "@" in email else email,
                email=email,
            )
        # 返回匿名用户
        return User(
            id="anonymous",
            username="anonymous",
            email=None,
        )


def create_agent() -> Agent:
    """创建Vanna Agent"""
    # 使用Anthropic LLM服务（支持MiniMax代理）
    api_key = os.getenv("ANTHROPIC_AUTH_TOKEN")
    if not api_key:
        raise ValueError("ANTHROPIC_AUTH_TOKEN environment variable is required")

    base_url = os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

    llm = AnthropicLlmService(
        api_key=api_key,
        base_url=base_url,
        model=model,
    )

    # 文件系统用于存储数据
    file_system = LocalFileSystem("./vanna_data")

    # 数据库路径 - Chinook示例数据库
    db_path = os.getenv("DATABASE_PATH", "/app/data/Chinook.sqlite")

    # 创建ToolRegistry并注册工具
    tool_registry = ToolRegistry()

    # 注册SQL运行工具
    sql_tool = RunSqlTool(
        sql_runner=SqliteRunner(database_path=db_path),
        file_system=file_system,
    )
    tool_registry.register_local_tool(sql_tool, access_groups=[])

    # 注册可视化工具
    viz_tool = VisualizeDataTool(file_system=file_system)
    tool_registry.register_local_tool(viz_tool, access_groups=[])

    # 使用CookieEmailUserResolver - 从cookie中获取用户邮箱
    user_resolver = CookieEmailUserResolver(cookie_name="vanna_email")

    # 创建内存
    agent_memory = DemoAgentMemory()

    return Agent(
        llm_service=llm,
        tool_registry=tool_registry,
        user_resolver=user_resolver,
        agent_memory=agent_memory,
        config=AgentConfig(
            stream_responses=True,
            include_thinking_indicators=False,
        ),
    )


def main():
    """启动FastAPI服务器"""
    agent = create_agent()

    config = {
        "dev_mode": False,  # 使用CDN加载前端组件
        "cors": {
            "enabled": True,
            "allow_origins": ["*"],
        },
    }

    server = VannaFastAPIServer(agent=agent, config=config)
    server.run(host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
