from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from app.mcp.tools import list_tools, invoke_tool

router = APIRouter()


@router.get("/tools")
def get_mcp_tools():
    return {"protocol": "mcp-bridge-v1", "tools": list_tools()}


class MCPInvokeRequest(BaseModel):
    tool: str
    arguments: dict = {}


@router.post("/invoke")
def invoke_mcp_tool(body: MCPInvokeRequest):
    try:
        result = invoke_tool(body.tool, body.arguments)
        return {"tool": body.tool, "result": result}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Tool invocation failed: {e}")

