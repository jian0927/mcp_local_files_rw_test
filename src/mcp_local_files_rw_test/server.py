from __future__ import annotations

from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from .tools import read_file, write_file


def create_mcp(
    *,
    root_dir: Path,
    host: str,
    port: int,
    enable_dns_rebinding_protection: bool,
    allowed_hosts: list[str],
    allowed_origins: list[str],
) -> FastMCP:
    transport_security = TransportSecuritySettings(
        enable_dns_rebinding_protection=enable_dns_rebinding_protection,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )

    mcp = FastMCP(
        "local-files",
        host=host,
        port=port,
        streamable_http_path="/mcp",
        transport_security=transport_security,
    )

    @mcp.tool(name="read_file", description="Read a text file from the configured root directory.")
    def _read_file(path: str, encoding: str = "utf-8") -> dict:
        return read_file(root_dir=root_dir, path=path, encoding=encoding)

    @mcp.tool(name="write_file", description="Write a text file under the configured root directory.")
    def _write_file(
        path: str,
        content: str,
        overwrite: bool = True,
        mkdirs: bool = True,
        encoding: str = "utf-8",
    ) -> dict:
        return write_file(
            root_dir=root_dir,
            path=path,
            content=content,
            overwrite=overwrite,
            mkdirs=mkdirs,
            encoding=encoding,
        )

    return mcp
