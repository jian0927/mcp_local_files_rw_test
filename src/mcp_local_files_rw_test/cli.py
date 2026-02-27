import argparse
import os
import inspect
from pathlib import Path

from .server import create_mcp

DEFAULT_ROOT_DIR = r"C:\Users\92917\myPC\file\工作\工作智能体\dify_script\mcp_local_files_rw_test\my_files"


def _run_streamable_http(mcp, *, host: str, port: int) -> None:
    try:
        import uvicorn
    except Exception as e:  # pragma: no cover
        raise RuntimeError("Missing dependency 'uvicorn'. Please install it.") from e

    app = getattr(mcp, "streamable_http_app", None)
    if app is None:
        raise RuntimeError("This MCP SDK does not expose 'streamable_http_app'. Please upgrade 'mcp'.")

    # Some MCP SDK versions expose streamable_http_app as an ASGI app factory.
    # If it's a callable with no required parameters, call it to get the real ASGI app.
    if callable(app):
        try:
            sig = inspect.signature(app)
            required = [
                p
                for p in sig.parameters.values()
                if p.default is inspect._empty
                and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
            ]
            if len(required) == 0:
                app = app()
        except (TypeError, ValueError):
            # If signature inspection fails, assume it's already an ASGI app.
            pass

    uvicorn.run(app, host=host, port=port, log_level="info")


def main() -> None:
    parser = argparse.ArgumentParser(description="Local filesystem MCP server")
    parser.add_argument(
        "transport",
        nargs="?",
        default=os.getenv("MCP_TRANSPORT", "streamable-http"),
        choices=["stdio", "sse", "streamable-http"],
    )
    parser.add_argument("--host", default=os.getenv("MCP_HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MCP_PORT", "8000")))
    parser.add_argument(
        "--root-dir",
        default=os.getenv("MCP_FILES_ROOT_DIR", DEFAULT_ROOT_DIR),
        help="Root directory allowed for file operations",
    )

    args = parser.parse_args()

    root_dir = Path(args.root_dir).expanduser().resolve()
    root_dir.mkdir(parents=True, exist_ok=True)

    default_allowed_hosts = "127.0.0.1:*,localhost:*,[::1]:*,192.168.1.7:*,host.docker.internal:*"
    allowed_hosts_env = os.getenv("MCP_ALLOWED_HOSTS", default_allowed_hosts)
    allowed_origins_env = os.getenv(
        "MCP_ALLOWED_ORIGINS",
        "http://127.0.0.1:*,http://localhost:*,http://[::1]:*",
    )

    allowed_hosts = [h.strip() for h in allowed_hosts_env.split(",") if h.strip()]
    allowed_origins = [o.strip() for o in allowed_origins_env.split(",") if o.strip()]

    mcp = create_mcp(
        root_dir=root_dir,
        host=args.host,
        port=args.port,
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )

    if args.transport == "streamable-http":
        _run_streamable_http(mcp, host=args.host, port=args.port)
    else:
        mcp.run(transport=args.transport)
