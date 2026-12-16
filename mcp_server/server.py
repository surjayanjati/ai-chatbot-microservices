import os
import secrets
import uvicorn
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.routing import Mount
from mcp.server.mcpserver import MCPServer
from src.registry.common_registry import mongo_config, postgres_config,embedding_grpc_config
from src.models.user_model import UserModel
from src.models.user_conversation_model import UserConversationModel
from src.models.message_model import Message
from src.models.user_target_model import UserTargetsModel
from src.models.user_details_model import UserDetailsModel
from register_tools import register_user_tools
import asyncio

load_dotenv()

MCP_API_KEY = os.getenv("MCP_API_KEY")


class AuthMiddleware(BaseHTTPMiddleware):
    """Require a valid Bearer token on all incoming MCP requests."""

    async def dispatch(self, request, call_next):
        auth = request.headers.get("Authorization", "")
        expected = f"Bearer {MCP_API_KEY}"
        if not MCP_API_KEY or not secrets.compare_digest(auth, expected):
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
        return await call_next(request)


mcp = MCPServer("mystandalonemcpserver")
register_user_tools(mcp)


@mcp.tool()
def add(a: int, b: int) -> int:
    """This function is used for adding."""
    return a + b


# defining the contextmanager -----------------------------/
@asynccontextmanager
async def lifespan(app: Starlette):
    print("Server pre work started")

    await asyncio.gather(
     embedding_grpc_config.init()  ,
     mongo_config.init([UserModel, UserConversationModel, Message, UserTargetsModel, UserDetailsModel]),
postgres_config.init()     
    )
    try:
        yield
    finally:
        await mongo_config.close();
        await postgres_config.close()
        await embedding_grpc_config.close()
        print("Mcp server shutdown completed")


app = Starlette(
    lifespan=lifespan,
    middleware=[Middleware(AuthMiddleware)],
    routes=[Mount("/", app=mcp.sse_app())],
)

if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    uvicorn.run(app, host="127.0.0.1", port=8001, loop="asyncio")
