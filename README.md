# mcp_local_files_rw_test

这是一个本地 MCP（Model Context Protocol）文件读写服务测试项目。

它通过 `streamable-http` 暴露两个工具（tools）：

- **read_file**：读取指定根目录下的文本文件
- **write_file**：在指定根目录下写入文本文件

服务端会强制把所有文件操作限制在一个“允许的根目录”内，避免越权访问。

## 安装

在本目录下执行：

```powershell
uv venv
.venv\Scripts\activate
uv pip install -e .
```

## 启动服务（Streamable HTTP，推荐用于 Dify）

```powershell
uv run mcp_local_files_rw_test streamable-http --host 0.0.0.0 --port 8000
```

默认允许读写的根目录为：

```text
C:\Users\92917\myPC\file\工作\工作智能体\dify_script\mcp_local_files_rw_test\my_files
```

你也可以通过环境变量覆盖：

```powershell
$env:MCP_FILES_ROOT_DIR = "C:\\path\\to\\allowed\\dir"
```

## Dify（Windows + Docker Compose）插件配置

你使用的插件是 `junjiem/mcp_sse`。

在插件配置中按 `streamable_http` 方式填写（示例）：

```json
{
  "mcpServers": {
    "local-files": {
      "transport": "streamable_http",
      "url": "http://host.docker.internal:8000/mcp",
      "timeout": 60
    }
  }
}
```

如果你的 Dify 容器访问 `host.docker.internal` 不通，可以改成你 Windows 主机的内网 IP（例如 `192.168.1.7`）：

```text
http://192.168.1.7:8000/mcp
```

## 常见问题（421 Invalid Host header）

如果从 Dify 容器或内网 IP 访问时遇到 `421 Invalid Host header`，这是 MCP SDK 的 DNS Rebinding 防护在校验请求头 `Host`。

你可以用环境变量放行对应的 Host（逗号分隔）：

```powershell
$env:MCP_ALLOWED_HOSTS = "127.0.0.1:*,localhost:*,[::1]:*,192.168.1.7:*,host.docker.internal:*"
```

然后重启服务即可生效。
