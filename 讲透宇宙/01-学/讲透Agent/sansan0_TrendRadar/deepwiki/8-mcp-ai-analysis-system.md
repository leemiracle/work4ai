<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 8 MCP AI Analysis System · fetched 2026-11-13 -->

# MCP AI Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-MCP-FAQ-EN.md](README-MCP-FAQ-EN.md)
- [README-MCP-FAQ.md](README-MCP-FAQ.md)
- [mcp_server/__init__.py](mcp_server/__init__.py)
- [mcp_server/server.py](mcp_server/server.py)
- [mcp_server/tools/system.py](mcp_server/tools/system.py)
- [trendradar/core/loader.py](trendradar/core/loader.py)
- [version_mcp](version_mcp)

</details>



The MCP AI Analysis System provides conversational access to TrendRadar news data through the Model Context Protocol (MCP), enabling natural language queries, trend analysis, and data insights using AI clients. This system operates independently from the core crawling and notification pipeline, serving as an optional analytical layer that transforms stored news data into AI-accessible insights.

For a comprehensive guide, the system is organized into the following child topics:
- [MCP Server Overview and Setup](#8.1) — Introduce MCP protocol, server architecture, deployment modes (HTTP vs STDIO), services layer, and data access patterns
- [Analysis Tools Reference](#8.2) — Document all MCP tools including date resolution, news queries, trend analysis, storage sync, notifications, and system management
- [Client Integration Guide](#8.3) — Configure MCP clients (Cherry Studio, Claude Desktop, Cursor, Cline) to connect to TrendRadar MCP server

Sources: [mcp_server/__init__.py:1-8](), [version_mcp:1](), [mcp_server/server.py:1-27](), [README-MCP-FAQ.md:7-43]()

## System Architecture & Components

The MCP server is built using the **FastMCP 2.0** framework [mcp_server/server.py:27](). It acts as a bridge between AI clients and the underlying TrendRadar data services, supporting 21 specialized tools across multiple functional categories [mcp_server/__init__.py:8](), [README-MCP-FAQ.md:13-42]().

```mermaid
graph TB
    subgraph AIClients["AI Clients"]
        Claude["Claude Desktop<br/>(STDIO)"]
        Cherry["Cherry Studio<br/>(HTTP)"]
        Cursor["Cursor IDE<br/>(HTTP)"]
    end
    
    subgraph MCPServer["mcp_server/"]
        ServerPy["server.py<br/>FastMCP('trendradar-news')<br/>Resource & Tool Handlers"]
        DataService["services/data_service.py<br/>DataService Class<br/>Unified Query Logic"]
        ParserService["services/parser_service.py<br/>ParserService Class<br/>DB/Config Parsing"]
        
        ServerPy --> DataService
        DataService --> ParserService
    end
    
    subgraph StorageLayer["Data Layer"]
        SQLite["SQLite DBs<br/>output/news/*.db<br/>output/rss/*.db"]
        Config["config.yaml<br/>frequency_words.txt"]
        
        ParserService --> SQLite
        ParserService --> Config
    end
    
    AIClients <--> ServerPy
```

For detailed deployment modes, transport configurations, and server architecture internals, see [MCP Server Overview and Setup](#8.1).

Sources: [mcp_server/server.py:26-44](), [mcp_server/services/data_service.py:17-45]()

## Analysis Tools Overview

The server exposes a wide range of tools designed to let AI models query historical data, inspect system health, parse natural language dates, and execute targeted searches without directly parsing raw files.

For the full specification of all available tools, parameters, and invocation patterns, see [Analysis Tools Reference](#8.2).

Sources: [README-MCP-FAQ.md:13-42](), [mcp_server/server.py:118-240]()

## Client Integration

Connecting AI assistants to TrendRadar is supported via multiple popular desktop environments and editors using either STDIO or HTTP transport configurations.

For step-by-step setup guides for clients like Cherry Studio, Claude Desktop, Cursor, and Cline, see [Client Integration Guide](#8.3).

Sources: [mcp_server/server.py:1-12](), [README-MCP-FAQ.md:86-93]()

---

