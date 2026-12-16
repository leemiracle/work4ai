<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 9 MCP Integration · fetched 2026-11-12 -->

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/akshare_analysis.py](fincept-qt/scripts/akshare_analysis.py)
- [fincept-qt/src/app/WindowFrame_Layout.cpp](fincept-qt/src/app/WindowFrame_Layout.cpp)
- [fincept-qt/src/mcp/McpManager.cpp](fincept-qt/src/mcp/McpManager.cpp)
- [fincept-qt/src/mcp/ToolRetriever.cpp](fincept-qt/src/mcp/ToolRetriever.cpp)
- [fincept-qt/src/mcp/ToolRetriever.h](fincept-qt/src/mcp/ToolRetriever.h)
- [fincept-qt/src/mcp/tools/DataSourcesTools.cpp](fincept-qt/src/mcp/tools/DataSourcesTools.cpp)
- [fincept-qt/src/mcp/tools/EquityResearchTools.cpp](fincept-qt/src/mcp/tools/EquityResearchTools.cpp)

</details>



The Model Context Protocol (MCP) integration layer is a cornerstone of Fincept Terminal's extensibility, allowing AI agents to interact with external tools, local services, and financial data providers through a standardized JSON-RPC 2.0 interface. This system enables the terminal to bridge the gap between "Natural Language Space" (LLM reasoning) and "Code Entity Space" (terminal functions and external APIs).

For architectural details, see [MCP Architecture & Server Management](#9.1). For a complete list of available tools, see [MCP Tool Reference](#9.2).

---

## Overview

Fincept Terminal implements a native C++ MCP client that manages the lifecycle of external MCP servers. These servers can be written in Python, Node.js, or Bun and are executed as child processes.

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Manager** | Singleton managing server configurations and lifecycle | `fincept::mcp::McpManager` [fincept-qt/src/mcp/McpManager.cpp:17-26]() |
| **Client** | Handles JSON-RPC 2.0 over stdio for a single process | `fincept::mcp::McpClient` [fincept-qt/src/mcp/McpClient.cpp:18-19]() |
| **Repository** | SQLite persistence for server configurations | `fincept::storage::McpServerRepository` [fincept-qt/src/mcp/McpManager.cpp:36]() |
| **Retriever** | BM25 semantic search over the tool catalog | `fincept::mcp::ToolRetriever` [fincept-qt/src/mcp/ToolRetriever.cpp:21-24]() |
| **UI** | Marketplace for discovering and managing servers | `McpServersScreen` [fincept-qt/src/mcp/McpManager.cpp:96]() |

---

## MCP Integration Architecture

The following diagram illustrates how the `McpManager` orchestrates the flow from the user interface to external processes and back to the AI agents.

### MCP System Flow

```mermaid
graph TB
    subgraph "UI & Management Layer"
        UI["McpServersScreen<br/>(Marketplace UI)"]
        Mgr["McpManager (Singleton)<br/>mcp/McpManager.cpp"]
        Repo["McpServerRepository<br/>(SQLite Storage)"]
        TR["ToolRetriever (BM25 Search)<br/>mcp/ToolRetriever.cpp"]
    end

    subgraph "Process Management"
        Client["McpClient<br/>mcp/McpClient.cpp"]
        Worker["QThread<br/>(Dedicated Event Loop)"]
        Proc["QProcess<br/>(Child Process)"]
    end

    subgraph "External MCP Servers"
        PyServer["Python Server<br/>(e.g., akshare_analysis.py)"]
        NodeServer["Node.js Server<br/>(npx @modelcontextprotocol/...)"]
        UvServer["uv tool run<br/>(Sandboxed Python)"]
    end

    UI -->|"save_server()"| Mgr
    Mgr -->|"persist"| Repo
    Mgr -->|"start_server()"| Client
    Client -->|"moveToThread()"| Worker
    Worker -->|"process->start()"| Proc
    
    Proc -->|"stdio"| PyServer
    Proc -->|"stdio"| NodeServer
    Proc -->|"stdio"| UvServer

    Mgr -.->|"emit servers_changed()"| UI
    TR -.->|"list_all_tools()"| Mgr
```

**Sources:**
- [fincept-qt/src/mcp/McpManager.cpp:17-109]()
- [fincept-qt/src/mcp/McpClient.cpp:28-109]()
- [fincept-qt/src/mcp/ToolRetriever.cpp:21-29]()

---

## Server Lifecycle & Communication

The `McpClient` class manages individual server processes using `QProcess`. It handles the `initialize` handshake and provides a thread-safe `send_request` mechanism for AI agents to call tools.

### JSON-RPC Communication Bridge

```mermaid
sequenceDiagram
    participant Agent as AI Agent (Python)
    participant TR as ToolRetriever (C++)
    participant Mgr as McpManager (C++)
    participant Client as McpClient (C++)
    participant Proc as External Process (Stdio)

    Note over Agent,TR: "Find tools for 'valuation'"
    Agent->>TR: search("valuation", top_k=5)
    TR-->>Agent: Returns ranked ToolMatch list

    Agent->>Mgr: call_tool("akshare", "get_valuation", params)
    Mgr->>Client: send_request("tools/call", ...)
    Client->>Client: Assign JSON-RPC ID
    Client->>Proc: Write to stdin (JSON line)
    Note over Client,Proc: {"jsonrpc":"2.0","id":123,"method":"tools/call",...}
    
    Proc-->>Client: Read from stdout
    Client->>Client: Match ID 123
    Client-->>Mgr: Return Result<QJsonObject>
    Mgr-->>Agent: JSON Response
```

**Key Implementation Details:**
- **Semantic Retrieval**: The `ToolRetriever` uses an Okapi BM25 algorithm to allow agents to find relevant tools from a catalog of hundreds without saturating context windows [fincept-qt/src/mcp/ToolRetriever.h:4-16]().
- **Handshake**: The client sends an `initialize` request upon startup to negotiate protocol versions (currently `2024-11-05`) [fincept-qt/src/mcp/McpClient.cpp:165-178]().
- **Concurrency**: Each client runs in its own `QThread` to ensure that slow stdio operations do not block the UI or other servers [fincept-qt/src/mcp/McpClient.cpp:35-38]().

**Sources:**
- [fincept-qt/src/mcp/McpClient.cpp:28-109]()
- [fincept-qt/src/mcp/ToolRetriever.h:38-45]()
- [fincept-qt/src/mcp/ToolRetriever.cpp:155-173]()

---

## MCP Tool Categories

The integration layer exposes over 30 categories of tools. These are partitioned into local C++ toolsets (internal terminal functions) and external Python/Node servers.

| Category | Description | Primary Implementation |
|----------|-------------|------------------------|
| **MarketData** | Quotes, historical data, and order books | `MarketDataTools` |
| **EquityResearch** | Combined quote, financials, and technicals | `EquityResearchTools.cpp` [fincept-qt/src/mcp/tools/EquityResearchTools.cpp:3-15]() |
| **DataSources** | Connection CRUD and connector discovery | `DataSourcesTools.cpp` [fincept-qt/src/mcp/tools/DataSourcesTools.cpp:105-122]() |
| **Financial Analysis** | PE/PB ratios and valuation models | `akshare_analysis.py` [fincept-qt/scripts/akshare_analysis.py:66-75]() |
| **Portfolio** | Risk metrics (Sharpe, VaR) and allocation | `PortfolioTools` |

The `StockAnalysisWrapper` in `akshare_analysis.py` provides fault-tolerant access to fundamental and technical data without requiring API keys, making it a critical "Free" data tier for the MCP ecosystem [fincept-qt/scripts/akshare_analysis.py:6-34]().

**Sources:**
- [fincept-qt/scripts/akshare_analysis.py:66-160]()
- [fincept-qt/src/mcp/tools/EquityResearchTools.cpp:3-15]()
- [fincept-qt/src/mcp/tools/DataSourcesTools.cpp:105-164]()

---

## Child Pages

*   **[MCP Architecture & Server Management](#9.1)**: Deep dive into the `McpManager` lifecycle, JSON-RPC protocol implementation, and the `McpServersScreen` marketplace.
*   **[MCP Tool Reference](#9.2)**: Exhaustive documentation of all 30+ tool categories and their schemas, including `EquityResearchTools` and `DataSourcesTools`.
*   **[Monitoring, Alerts & Auto-Update](#9.3)**: Details on the background services that monitor MCP health and manage application updates.

---

