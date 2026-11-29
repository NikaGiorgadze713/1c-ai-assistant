from mcp.server.mcpserver import MCPServer      # if your version is 1.x: from mcp.server.fastmcp import FastMCP as MCPServer
from onec.client import OneCClient
from tools.debt import get_contragent_debt

mcp = MCPServer("1c-assistant")
client = OneCClient()


@mcp.tool()
def contragent_debt(name: str, code: str = "1410") -> float | None:
    """How much a contragent owes on an account.
    Default account 1410 = what a customer owes us.
    Returns None if the contragent does not exist.
    A negative number means we owe them."""
    return get_contragent_debt(client, name, code)


if __name__ == "__main__":
    mcp.run()