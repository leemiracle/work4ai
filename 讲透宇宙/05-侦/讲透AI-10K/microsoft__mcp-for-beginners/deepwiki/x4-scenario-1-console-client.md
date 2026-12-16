<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · extra page Scenario 1: Console Client · fetched 2026-11-19 -->

# Scenario 1: Console Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [09-CaseStudy/README.md](09-CaseStudy/README.md)
- [09-CaseStudy/docs-mcp/README.md](09-CaseStudy/docs-mcp/README.md)
- [09-CaseStudy/docs-mcp/assets/scenario2.png](09-CaseStudy/docs-mcp/assets/scenario2.png)
- [09-CaseStudy/docs-mcp/solution/README.md](09-CaseStudy/docs-mcp/solution/README.md)
- [09-CaseStudy/docs-mcp/solution/python/README.md](09-CaseStudy/docs-mcp/solution/python/README.md)
- [09-CaseStudy/docs-mcp/solution/python/requirements.txt](09-CaseStudy/docs-mcp/solution/python/requirements.txt)
- [09-CaseStudy/docs-mcp/solution/python/scenario1.py](09-CaseStudy/docs-mcp/solution/python/scenario1.py)
- [09-CaseStudy/docs-mcp/solution/python/scenario2.py](09-CaseStudy/docs-mcp/solution/python/scenario2.py)
- [09-CaseStudy/docs-mcp/solution/scenario3/mcp.json](09-CaseStudy/docs-mcp/solution/scenario3/mcp.json)
- [09-CaseStudy/travelagentsample.md](09-CaseStudy/travelagentsample.md)

</details>



## Purpose and Scope

This document describes **Scenario 1** of the Microsoft Learn Documentation MCP Server case study: a command-line Python client that demonstrates direct, real-time connection to an MCP server for documentation retrieval. This scenario illustrates the fundamental client-server interaction pattern in MCP using HTTP streaming transport. For the web-based interface using Chainlit and Semantic Kernel, see [Scenario 2: Chainlit Web Application](#7.1.2). For IDE integration, see [Scenario 3: VS Code In-Editor Integration](#7.1.3). For the broader case study context and all three scenarios, see [Microsoft Learn Documentation MCP Server](#7.1).

**Sources:** [09-CaseStudy/docs-mcp/README.md:1-185](), [09-CaseStudy/README.md:48-58]()

## Overview

Scenario 1 implements a minimal, interactive console application that connects to the Microsoft Learn Docs MCP server at `https://learn.microsoft.com/api/mcp`. The client uses the official Python MCP SDK to establish an HTTP streaming connection, invoke the `microsoft_docs_search` tool, and display structured documentation results in the terminal. This scenario demonstrates the core MCP primitives without additional frameworks or UI layers.

The implementation showcases:
- HTTP streaming transport for remote MCP servers (as opposed to stdio for local servers)
- Asynchronous session management using `ClientSession`
- Tool invocation with structured parameters
- Result parsing from JSON-encoded content
- Interactive user input loop with error handling

**Sources:** [09-CaseStudy/docs-mcp/README.md:22-72](), [09-CaseStudy/docs-mcp/solution/python/README.md:20-28]()

## Architecture

The following diagram illustrates the client-server architecture and component relationships in Scenario 1:

```mermaid
graph TB
    User["User<br/>(Console Input)"]
    MainLoop["main()<br/>scenario1.py:33-80"]
    PromptFunc["prompt_user()<br/>scenario1.py:24-31"]
    StreamClient["streamablehttp_client<br/>mcp.client.streamable_http"]
    Session["ClientSession<br/>mcp.ClientSession"]
    
    MCPServer["Microsoft Learn Docs MCP Server<br/>https://learn.microsoft.com/api/mcp"]
    SearchTool["microsoft_docs_search<br/>Tool"]
    
    User -->|"Enter query"| PromptFunc
    PromptFunc -->|"Returns query string"| MainLoop
    MainLoop -->|"async with"| StreamClient
    StreamClient -->|"read_stream, write_stream"| Session
    Session -->|"call_tool('microsoft_docs_search', args)"| MCPServer
    MCPServer -->|"Invokes"| SearchTool
    SearchTool -->|"CallToolResult with content"| Session
    Session -->|"Result object"| MainLoop
    MainLoop -->|"Display formatted output"| User
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:1-88]()

## Transport and Session Lifecycle

The following diagram maps the session lifecycle to specific code constructs:

```mermaid
sequenceDiagram
    participant scenario1.py
    participant streamablehttp_client
    participant ClientSession
    participant MCP_Server
    
    scenario1.py->>streamablehttp_client: async with streamablehttp_client(MCP_SERVER_URL)
    activate streamablehttp_client
    streamablehttp_client-->>scenario1.py: (read_stream, write_stream, _)
    
    scenario1.py->>ClientSession: async with ClientSession(read_stream, write_stream)
    activate ClientSession
    
    scenario1.py->>ClientSession: await session.initialize()
    ClientSession->>MCP_Server: Initialize protocol handshake
    MCP_Server-->>ClientSession: Server capabilities
    ClientSession-->>scenario1.py: Session ready
    
    loop Interactive Query Loop
        scenario1.py->>scenario1.py: user_query = prompt_user()
        alt Valid query
            scenario1.py->>ClientSession: await session.call_tool("microsoft_docs_search", {"question": user_query})
            ClientSession->>MCP_Server: JSON-RPC tool call
            MCP_Server-->>ClientSession: CallToolResult
            ClientSession-->>scenario1.py: result object
            scenario1.py->>scenario1.py: Parse and display result.content
        else Exit command
            scenario1.py->>scenario1.py: break
        end
    end
    
    deactivate ClientSession
    deactivate streamablehttp_client
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:33-80]()

## Implementation Details

### MCP Server Endpoint

The client connects to the production Microsoft Learn Docs MCP server:

```python
MCP_SERVER_URL = "https://learn.microsoft.com/api/mcp"
```

This server exposes the `microsoft_docs_search` tool for querying Microsoft Learn documentation. The use of HTTP streaming transport (via `streamablehttp_client`) enables remote server connections, in contrast to local stdio transport used for process-based servers.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:14](), [09-CaseStudy/docs-mcp/README.md:56-67]()

### Connection Establishment

The connection uses nested async context managers to ensure proper resource cleanup:

[09-CaseStudy/docs-mcp/solution/python/scenario1.py:36-40]()

The `streamablehttp_client` returns three values:
1. `read_stream` - for receiving messages from the server
2. `write_stream` - for sending messages to the server  
3. An unused third parameter (conventionally `_`)

These streams are passed to `ClientSession` for protocol-level message handling. The `session.initialize()` call performs the MCP handshake, negotiating protocol version and capabilities.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:36-40]()

### Interactive Query Loop

The main loop implements an interactive REPL (Read-Eval-Print Loop) pattern:

[09-CaseStudy/docs-mcp/solution/python/scenario1.py:46-74]()

Key loop components:
- **`prompt_user()`** [scenario1.py:24-31]() - handles user input with signal handling for graceful exit
- **Validation** - checks for empty queries and exit commands
- **Tool invocation** - calls `session.call_tool("microsoft_docs_search", {"question": user_query})`
- **Error handling** - catches exceptions and logs errors without terminating the session

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:24-74]()

### Result Parsing and Display

The tool result contains structured JSON data that must be parsed:

[09-CaseStudy/docs-mcp/solution/python/scenario1.py:60-70]()

The parsing logic:
1. Checks if `result.content` exists (the MCP standard structure)
2. Iterates over content items (typically one item for this tool)
3. Parses `item.text` as JSON to extract a list of documents
4. Extracts `title` and `content` fields from each document
5. Formats and prints to console

Each result typically contains multiple documentation articles matching the query, with truncated content snippets.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:60-70]()

## Data Flow Diagram

The following diagram illustrates how data flows through the system from user input to console output:

```mermaid
graph LR
    Input["User Input<br/>String Query"]
    ValidatedQuery["Validated Query<br/>Non-empty String"]
    ToolParams["Tool Parameters<br/>{'question': query}"]
    JSONRPCRequest["JSON-RPC Request<br/>method: call_tool<br/>tool: microsoft_docs_search"]
    
    ServerResponse["Server Response<br/>JSON-RPC Result"]
    CallToolResult["CallToolResult Object<br/>result.content: List[ContentItem]"]
    ParsedDocs["Parsed Documents<br/>List[dict] with title/content"]
    FormattedOutput["Formatted Console Output<br/>Title + Content per doc"]
    
    Input -->|"prompt_user()"| ValidatedQuery
    ValidatedQuery -->|"Construct args"| ToolParams
    ToolParams -->|"session.call_tool()"| JSONRPCRequest
    JSONRPCRequest -->|"HTTP streaming"| ServerResponse
    ServerResponse -->|"SDK deserialization"| CallToolResult
    CallToolResult -->|"json.loads(item.text)"| ParsedDocs
    ParsedDocs -->|"Format and print"| FormattedOutput
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:46-70]()

## Logging Configuration

The implementation includes structured logging for debugging and monitoring:

[09-CaseStudy/docs-mcp/solution/python/scenario1.py:16-22]()

Logging captures:
- Connection establishment at INFO level [line 34]
- Session initialization success [line 40]
- Query execution with the user's question [line 56]
- Query failures at ERROR level [line 73]
- Connection errors at ERROR level [line 77]

The logger name `mcp_client` distinguishes application logs from SDK logs.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:16-22]()

## Code-to-Concept Mapping

This table maps high-level concepts to specific code entities:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| MCP Client Application | `scenario1.py` main module | [scenario1.py:1-88]() |
| HTTP Streaming Transport | `streamablehttp_client` | [scenario1.py:8](), [line 36]() |
| Session Management | `ClientSession` | [scenario1.py:9](), [line 38]() |
| Protocol Handshake | `session.initialize()` | [line 39]() |
| Tool Invocation | `session.call_tool()` | [line 57]() |
| Tool Name | `"microsoft_docs_search"` | [line 57]() |
| Tool Parameters | `{"question": user_query}` | [line 57]() |
| Result Container | `CallToolResult` object | Returned from [line 57]() |
| Result Content | `result.content` list | [line 60]() |
| Document Extraction | `json.loads(item.text)` | [line 63]() |
| User Input Handler | `prompt_user()` function | [line 24-31]() |
| Main Event Loop | `main()` async function | [line 33-80]() |
| Entry Point | `asyncio.run(main())` | [line 85]() |

**Sources:** [09-CaseStudy/docs-mcp/solution/python/scenario1.py:1-88]()

## Dependencies

The implementation requires the following Python packages:

[09-CaseStudy/docs-mcp/solution/python/requirements.txt:1-3]()

- **`mcp`** - Official MCP SDK providing `ClientSession` and `streamablehttp_client`
- **`chainlit`** - Not used in Scenario 1 (required for Scenario 2)
- **`semantic-kernel`** - Not used in Scenario 1 (required for Scenario 2)

Python 3.8 or higher is required for async/await syntax support.

**Sources:** [09-CaseStudy/docs-mcp/solution/python/requirements.txt:1-3](), [09-CaseStudy/docs-mcp/solution/python/README.md:3-6]()

## Running the Client

To execute Scenario 1:

```bash
pip install -r requirements.txt
python scenario1.py
```

The client displays a prompt and waits for user input. Example interaction:

```
=== Microsoft Docs MCP Client ===
Tool: microsoft_docs_search
Enter documentation queries to search Microsoft Learn docs.
Type 'exit' or 'quit' to end the session.

Type your Microsoft Docs search query (or 'exit' to quit):
> What is Azure Key Vault?

--- Search Result ---
[Title]: About Azure Key Vault
[Content]: Azure Key Vault is a cloud service for securely storing and accessing secrets. A secret is anything that you want to tightly control access to...
---
```

**Sources:** [09-CaseStudy/docs-mcp/solution/python/README.md:20-28](), [09-CaseStudy/docs-mcp/README.md:42-47]()

## Key Takeaways

Scenario 1 demonstrates:

1. **HTTP Streaming Transport** - Remote MCP server connections using `streamablehttp_client`, suitable for cloud-hosted servers
2. **Minimal Client Implementation** - ~88 lines of code for a fully functional MCP client
3. **Asynchronous Patterns** - Use of `async/await` with context managers for resource management
4. **Tool Invocation** - Direct use of `session.call_tool()` without higher-level frameworks
5. **Result Handling** - Parsing of MCP's standard `CallToolResult` structure with JSON content
6. **Interactive REPL** - Console-based user interaction suitable for CLI tools and scripts
7. **Production Server** - Connection to a real, publicly accessible MCP server at Microsoft

This scenario serves as the foundation for understanding MCP client implementation before adding web frameworks (Scenario 2) or IDE integration (Scenario 3).

**Sources:** [09-CaseStudy/docs-mcp/README.md:22-72](), [09-CaseStudy/docs-mcp/solution/python/scenario1.py:1-88]()

---

