"""
Vanna FastAPI Server Example - MySQL版本
"""
import os

from vanna import Agent, AgentConfig
from vanna.core.registry import ToolRegistry
from vanna.integrations.anthropic import AnthropicLlmService
from vanna.integrations.mysql import MySQLRunner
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
        email = request_context.cookies.get(self.cookie_name)
        if email:
            return User(
                id=email,
                username=email.split("@")[0] if "@" in email else email,
                email=email,
            )
        return User(id="anonymous", username="anonymous", email=None)


def create_agent() -> Agent:
    """创建Vanna Agent - MySQL版本"""
    # LLM配置
    api_key = os.getenv("ANTHROPIC_AUTH_TOKEN")
    if not api_key:
        raise ValueError("ANTHROPIC_AUTH_TOKEN environment variable is required")

    base_url = os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
    model = os.getenv("ANTHROPIC_MODEL", "MiniMax-M2.5")

    llm = AnthropicLlmService(
        api_key=api_key,
        base_url=base_url,
        model=model,
    )

    # 文件系统
    file_system = LocalFileSystem("./vanna_data")

    # MySQL数据库配置
    mysql_host = os.getenv("MYSQL_HOST", "host.docker.internal")
    mysql_port = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user = os.getenv("MYSQL_USER", "root")
    mysql_password = os.getenv("MYSQL_PASSWORD", "")
    mysql_database = os.getenv("MYSQL_DATABASE", "test")

    # 创建MySQL Runner
    sql_runner = MySQLRunner(
        host=mysql_host,
        port=mysql_port,
        user=mysql_user,
        password=mysql_password,
        database=mysql_database,
    )

    # 注册工具
    tool_registry = ToolRegistry()
    sql_tool = RunSqlTool(sql_runner=sql_runner, file_system=file_system)
    tool_registry.register_local_tool(sql_tool, access_groups=[])

    viz_tool = VisualizeDataTool(file_system=file_system)
    tool_registry.register_local_tool(viz_tool, access_groups=[])

    # User Resolver
    user_resolver = CookieEmailUserResolver(cookie_name="vanna_email")

    # Agent Memory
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
    agent = create_agent()

    config = {
        "dev_mode": False,
        "cors": {
            "enabled": True,
            "allow_origins": ["*"],
        },
    }

    server = VannaFastAPIServer(agent=agent, config=config)
    server.run(host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
