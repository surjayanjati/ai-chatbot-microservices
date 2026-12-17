from src.registry.agent_registry import agent_websocket_controller
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import os
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.sse import sse_client
from src.routes.agent_route import agent_route
from contextlib import asynccontextmanager, AsyncExitStack
from langchain_mcp_adapters.tools import load_mcp_tools
from src.registry.common_registry import agent_utils,memory_saver, mongo_config,embedding_utils, pinecone_config, pg_vector_config, skills_utils, redis_config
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
    print("before starting")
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
    print("Mongodb connection successfull")
    if isinstance(results[1], Exception):
        print(f"Error in establishing connection with grpc: {results[1]}")
    else:
        print("grpc client setup successfull")
    if isinstance(results[2], Exception):
        print(f"Warning: could not initialize Pinecone: {results[2]}")
    else:
        print("Pinecone initialized successfully!")
    if isinstance(results[3], Exception):
        print(f"Warning: could not initialize Redis: {results[3]}")
    else:
        print("Redis initialized successfully!")

    try:
        mcp_headers = {"Authorization": f"Bearer {mcp_api_key}"} if mcp_api_key else None
        read, write = await stack.enter_async_context(sse_client(mcp_url, headers=mcp_headers))
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()
        app.state.mcp_client = session
        print("mcp client established")

        mcp_tools = await load_mcp_tools(session)
        print(f"Loaded {len(mcp_tools)} tools from MCP server")
    except Exception as e:
        print(f"Warning: could not connect to MCP server at {mcp_url}: {e}")

        app.state.mcp_client = None

    checkpointer = None
    try:
        checkpointer = await memory_saver.init()
        app.state.checkpointer = checkpointer
        print("Postgres checkpointer initialized!")
        await pg_vector_config.init(memory_saver.pool)
    except Exception as e:
        print(f"Warning: could not initialize Postgres checkpointer: {e}")

    agent_utils.set_strategy("gemini")
    app.state.agent = agent_utils.create_agent(
        [*mcp_tools, skills_utils.get_tool()], checkpointer=checkpointer
    )
    port = os.getenv("PORT", "8000")
    print("Agent compiled and ready!")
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

# setting up the websocket ------------------------------------/
@agent_route.websocket("/ws/chat/{user_id}")
async def chat_ws(websocket:WebSocket,user_id:str):
    await websocket.accept();
    try:
        await agent_websocket_controller.handleMessage(websocket,user_id)
    except WebSocketDisconnect:
        print(f'Client {user_id} disconnected')

app.include_router(agent_route, prefix="/api/v1")


