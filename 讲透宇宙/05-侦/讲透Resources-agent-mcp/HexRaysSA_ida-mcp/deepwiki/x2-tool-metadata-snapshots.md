<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · extra page Tool Metadata & Snapshots · fetched 2026-11-16 -->

# Tool Metadata & Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_mcp/mcp.py](ida_mcp/mcp.py)
- [tests/snapshots/mcp_metadata.json](tests/snapshots/mcp_metadata.json)
- [tests/test_tool_metadata.py](tests/test_tool_metadata.py)

</details>



## Purpose and Scope

This page covers the technical implementation of tool metadata annotations, read-only and destructive behavior hints, and the golden snapshot verification pipeline in the `ida-mcp` server. It explains how tool decorators translate Python signatures and docstrings into Model Context Protocol (MCP) `tools/list` schemas, and how `tests/test_tool_metadata.py` uses `tests/snapshots/mcp_metadata.json` to prevent unintended protocol regressions.

---

## Tool Decorator & Metadata Annotations

The `ida-mcp` server builds its tool registry on top of the `zeromcp` package (`[ida_mcp/mcp.py:88]`). Tools are exposed to LLM clients via standard JSON-RPC `tools/list` requests. The tool decorator supports custom metadata extensions such as `title`, `read_only` (mapping to `annotations.readOnlyHint`), and other capability hints.

During server initialization, `McpServer` (`[ida_mcp/mcp.py:127]`) negotiates protocol capabilities and populates server instructions (`[ida_mcp/mcp.py:121-126]`). When clients query the tool manifest, each tool's argument schemas, output structures, titles, and hint flags are serialized into the MCP-compliant format tested by the test suite (`[tests/test_tool_metadata.py:99-129]`).

```mermaid
graph TD
    A["Natural Language Spec"] --> B["@mcp_api.tool(title='...', read_only=True)"]
    B --> C["McpServer.tools registry"]
    C --> D["tools/list JSON-RPC payload"]
    D --> E["tests/snapshots/mcp_metadata.json"]

    sub5["Sources: ida_mcp/mcp.py, tests/test_tool_metadata.py"]
    style sub5 fill:none,stroke:none
```
*Sources: [ida_mcp/mcp.py:88-128](), [tests/test_tool_metadata.py:99-128]()*

---

## Golden Snapshot Architecture (`tests/snapshots/mcp_metadata.json`)

The golden snapshot file `tests/snapshots/mcp_metadata.json` records the exact wire protocol output for both the `initialize` handshake and the `tools/list` method (`[tests/snapshots/mcp_metadata.json:1-174]`). 

The snapshot includes:
- **Server Information**: The server name (`"ida"`) and package version placeholder (`[tests/snapshots/mcp_metadata.json:13-16]()`).
- **Server Instructions**: Global behavioral instructions guiding LLM agents on when to use IDA Pro instead of CLI utilities like `objdump` or `readelf` (`[tests/snapshots/mcp_metadata.json:17]()`).
- **Tool Definitions**: Comprehensive JSON schemas for tools such as `open_database` (`[tests/snapshots/mcp_metadata.json:22-120]()`) and `execute_python` (`[tests/snapshots/mcp_metadata.json:122-172]()`), specifying parameter types, defaults, required keys, and output structures.

```mermaid
graph TD
    Init["initialize Request"] --> Snap["tests/snapshots/mcp_metadata.json"]
    ToolsList["tools/list Request"] --> Snap
    Snap --> Val["test_mcp_metadata_matches_snapshot()"]

    sub6["Sources: tests/snapshots/mcp_metadata.json"]
    style sub6 fill:none,stroke:none
```
*Sources: [tests/snapshots/mcp_metadata.json:1-174]()*

---

## Snapshot Testing & Verification (`tests/test_tool_metadata.py`)

The test module `tests/test_tool_metadata.py` ensures that protocol definitions remain stable across code refactors. 

The test harness uses `_served_metadata()` to simulate a live stdio session via in-memory buffers (`[tests/test_tool_metadata.py:29-73]()`):
1. Initializes a mock transport using `BytesIO` (`[tests/test_tool_metadata.py:53-56]`).
2. Dispatches an `initialize` JSON-RPC request targeting protocol version `2025-11-25` (`[tests/test_tool_metadata.py:41-49]`).
3. Sends the `notifications/initialized` handshake notification (`[tests/test_tool_metadata.py:50]`).
4. Requests `tools/list` and captures the structured output (`[tests/test_tool_metadata.py:51]`).

If metadata changes are intentional (e.g., adding a parameter or updating a tool description), developers can regenerate the golden file by setting an environment variable (`[tests/test_tool_metadata.py:85-88]`):
```bash
IDA_MCP_UPDATE_SNAPSHOTS=1 uv run pytest tests/test_tool_metadata.py
```

Additionally, `test_tool_decorator_forwards_title_and_annotations()` verifies that tool decorators correctly inject titles and read-only annotations into the served metadata registry (`[tests/test_tool_metadata.py:99-129]`).

```mermaid
graph TD
    Test["test_tool_metadata.py:test_mcp_metadata_matches_snapshot"] --> SF["_served_metadata()"]
    SF --> IO["BytesIO transport stream"]
    IO --> Srv["mcp_api.mcp.stdio()"]
    Srv --> Snap["tests/snapshots/mcp_metadata.json"]
    Snap --> Assert["Assert actual == expected"]

    sub7["Sources: tests/test_tool_metadata.py"]
    style sub7 fill:none,stroke:none
```
*Sources: [tests/test_tool_metadata.py:29-128]()*

---

