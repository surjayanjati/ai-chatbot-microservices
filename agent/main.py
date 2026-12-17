from src.registry.agent_registry import agent_websocket_controller
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import os
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.sse import sse_client
from src.routes.general_route import general_route
from src.routes.admin_route import admin_route
from src.routes.prompt_route import prompt_route
from contextlib import asynccontextmanager, AsyncExitStack
from langchain_mcp_adapters.tools import load_mcp_tools
from src.registry.common_registry import agent_utils,memory_saver, mongo_config,embedding_utils, pinecone_config, pg_vector_config, skills_utils, redis_config, storage_config, json_utils
from src.models.user_conversation_model import UserConversationModel
from src.models.message_model import Message
from src.models.user_conversation_model import UserConversationModel
from src.models.message_model import Message
from langfuse import get_client
load_dotenv()

mcp_url = os.getenv("MCP_URL", "http://127.0.0.1:8001/sse")
mcp_api_key = os.getenv("MCP_API_KEY")

@asynccontextmanager
async def lifespan(app: FastAPI):
    stack = AsyncExitStack()
    mcp_tools = []

    results = await asyncio.gather(
        mongo_config.init([UserConversationModel]),
        embedding_utils.init(),
        pinecone_config.init(),
        redis_config.init(),
        return_exceptions=True,
    )
    if isinstance(results[0], Exception):
        raise Exception(f"Mongodb connection failed: {results[0]}")
    if isinstance(results[1], Exception):
        print(f"Error in establishing connection with grpc: {results[1]}")
    if isinstance(results[2], Exception):
        print(f"Warning: could not initialize Pinecone: {results[2]}")
    if isinstance(results[3], Exception):
        print(f"Warning: could not initialize Redis: {results[3]}")

    try:
        mcp_headers = {"Authorization": f"Bearer {mcp_api_key}"} if mcp_api_key else None
        read, write = await stack.enter_async_context(sse_client(mcp_url, headers=mcp_headers))
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()
        app.state.mcp_client = session

        mcp_tools = await load_mcp_tools(session)
    except Exception as e:
        print(f"Warning: could not connect to MCP server at {mcp_url}: {e}")

        app.state.mcp_client = None

    checkpointer = None
    try:
        checkpointer = await memory_saver.init()
        app.state.checkpointer = checkpointer
        await pg_vector_config.init(memory_saver.pool)
    except Exception as e:
        print(f"Warning: could not initialize Postgres checkpointer: {e}")

    agent_utils.set_strategy("gemini")
    tools_dict = await json_utils.load_from_s3_or_local(
        "config/tools_dict.json", "tools_dict.json", storage_config
    )
    app.state.agents = agent_utils.create_agents(
        mcp_tools=mcp_tools,
        skills_tool=skills_utils.get_tool(),
        tools_dict=tools_dict,
        checkpointer=checkpointer,
    )
    app.state.agent = app.state.agents["general"]
    port = os.getenv("PORT", "8000")
    print(f"Agents up ({len(app.state.agents)}): {', '.join(app.state.agents.keys())}")
    print(f"Swagger Docs available at http://127.0.0.1:{port}/docs")
    print(f"WebSocket available at ws://127.0.0.1:{port}/api/v1/ws/chat/{{user_id}}")

    try:
        yield
    finally:
        await stack.aclose()
        await memory_saver.close();
        await mongo_config.close();
        get_client().flush()
        await embedding_utils.close()
        await redis_config.close()
    print("after server done")

app = FastAPI(
    title="Agent API",
    description="LangGraph + MCP + Hybrid Pinecone Memory Agent API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
);

app.include_router(general_route, prefix="/api/v1")
app.include_router(admin_route, prefix="/api/v1/admin")
app.include_router(prompt_route, prefix="/api/v1/prompts")


