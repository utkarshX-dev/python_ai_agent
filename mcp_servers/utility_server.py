from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")


@mcp.tool()
def get_current_time() -> str:
    """Return the current local date and time.

    Returns the timestamp in YYYY-MM-DD HH:MM:SS format.
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@mcp.tool()
def get_city() -> str:
    """Return the default city used by the weather tool: Delhi."""
    return "Delhi"


if __name__ == "__main__":
    mcp.run(show_banner=False)