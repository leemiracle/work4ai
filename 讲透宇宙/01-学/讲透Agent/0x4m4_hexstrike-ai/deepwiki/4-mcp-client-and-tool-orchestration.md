<!-- source: DeepWiki mcp.deepwiki.com · repo 0x4m4/hexstrike-ai · page 4 MCP Client and Tool Orchestration · fetched 2026-11-13 -->

# MCP Client and Tool Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike-ai-mcp.json](hexstrike-ai-mcp.json)
- [hexstrike_mcp.py](hexstrike_mcp.py)

</details>



This document covers the MCP (Model Context Protocol) client implementation and tool orchestration system within HexStrike AI. The MCP client serves as the primary interface layer between external AI agents (Claude, GPT, VS Code Copilot) and the HexStrike server's security tool arsenal. It handles protocol communication, tool registration, error recovery, and intelligent logging.

For information about the underlying HexStrike server and its intelligence engines, see [HexStrike Server](#3). For details about the specific security tools and their capabilities, see [Security Tool Arsenal](#5).

## Architecture Overview

The MCP client orchestration system operates as a translator and coordinator between AI agents using the FastMCP protocol and the HexStrike server's HTTP API endpoints.

```mermaid
graph TB
    subgraph "External AI Agents"
        Claude["Claude Desktop"]
        GPT["GPT/OpenAI"] 
        VSCode["VS Code Copilot"]
    end
    
    subgraph "hexstrike_mcp.py - MCP Client Layer"
        FastMCP["FastMCP Server Instance"]
        HexStrikeClient["HexStrikeClient Class"]
        ToolDecorators["@mcp.tool() Decorators"]
        ColoredFormatter["ColoredFormatter"]
    end
    
    subgraph "Tool Categories"
        NetworkTools["Network Tools (25+)"]
        WebAppTools["Web App Tools (40+)"] 
        CloudTools["Cloud Tools (20+)"]
        BinaryTools["Binary Tools (25+)"]
        CTFTools["CTF Tools (20+)"]
        OSINTTools["OSINT Tools (20+)"]
    end
    
    subgraph "hexstrike_server.py - Backend"
        FlaskAPI["Flask API Server :8888"]
        IntelligenceEngine["IntelligentDecisionEngine"]
        SecurityTools["150+ Security Tools"]
    end
    
    Claude --> FastMCP
    GPT --> FastMCP
    VSCode --> FastMCP
    
    FastMCP --> ToolDecorators
    ToolDecorators --> HexStrikeClient
    HexStrikeClient --> FlaskAPI
    
    ToolDecorators --> NetworkTools
    ToolDecorators --> WebAppTools
    ToolDecorators --> CloudTools
    ToolDecorators --> BinaryTools
    ToolDecorators --> CTFTools
    ToolDecorators --> OSINTTools
    
    FlaskAPI --> IntelligenceEngine
    FlaskAPI --> SecurityTools
    
    HexStrikeClient --> ColoredFormatter
```

**Sources**: [hexstrike_mcp.py:1-18](), [hexstrike_mcp.py:147-191](), [hexstrike_mcp.py:267-277]()

## Core Components

### HexStrikeClient Class

The `HexStrikeClient` class manages all HTTP communication between the MCP layer and the HexStrike server, providing connection management, request handling, and error recovery. For details, see [Security Tool Integration](#4.1).

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `HexStrikeClient.__init__` | Connection establishment with retry logic | [hexstrike_mcp.py:150-186]() |
| `safe_get()` | GET request wrapper with error handling | [hexstrike_mcp.py:192-218]() |
| `safe_post()` | POST request wrapper with JSON payload | [hexstrike_mcp.py:220-244]() |
| `execute_command()` | Generic command execution fallback | [hexstrike_mcp.py:245-256]() |

```python
# Connection establishment with retry logic in hexstrike_mcp.py:164-186
for i in range(MAX_RETRIES):
    try:
        test_response = self.session.get(f"{self.server_url}/health", timeout=5)
        # ... connection handling
    except requests.exceptions.ConnectionError:
        logger.warning(f"Connection refused to {server_url}")
```

**Sources**: [hexstrike_mcp.py:147-191](), [hexstrike_mcp.py:192-244](), [hexstrike_mcp.py:245-256]()

### FastMCP Server Setup

The `setup_mcp_server()` function initializes the FastMCP instance and registers all security tool functions using the `@mcp.tool()` decorator pattern. For details, see [AI Agent Interface](#4.2).

```mermaid
graph LR
    setup_mcp_server["setup_mcp_server()"] --> FastMCP_Instance["mcp = FastMCP('hexstrike-ai-mcp')"]
    FastMCP_Instance --> Tool_Registration["@mcp.tool() Decorators"]
    
    Tool_Registration --> nmap_scan["nmap_scan()"]
    Tool_Registration --> gobuster_scan["gobuster_scan()"]
    Tool_Registration --> nuclei_scan["nuclei_scan()"]
    Tool_Registration --> prowler_scan["prowler_scan()"]
    Tool_Registration --> trivy_scan["trivy_scan()"]
    Tool_Registration --> More_Tools["... 150+ more tools"]
    
    nmap_scan --> HexStrikeClient_safe_post["hexstrike_client.safe_post()"]
    gobuster_scan --> HexStrikeClient_safe_post
    nuclei_scan --> HexStrikeClient_safe_post
```

**Sources**: [hexstrike_mcp.py:29-30](), [hexstrike_mcp.py:267-277](), [hexstrike_mcp.py:283-324]()

## Tool Orchestration System

The MCP client organizes 150+ security tools into functional categories, each implemented as decorated functions that map to specific API endpoints on the HexStrike server.

### Tool Category Mapping

```mermaid
graph TB
    subgraph "Core Network Scanning"
        nmap_scan["nmap_scan()"] --> nmap_api["/api/tools/nmap"]
        rustscan_fast_scan["rustscan_fast_scan()"] --> rustscan_api["/api/tools/rustscan"] 
        masscan_high_speed["masscan_high_speed()"] --> masscan_api["/api/tools/masscan"]
        autorecon_comprehensive["autorecon_comprehensive()"] --> autorecon_api["/api/tools/autorecon"]
    end
    
    subgraph "Web Application Security"
        gobuster_scan["gobuster_scan()"] --> gobuster_api["/api/tools/gobuster"]
        nuclei_scan["nuclei_scan()"] --> nuclei_api["/api/tools/nuclei"]
        sqlmap_scan["sqlmap_scan()"] --> sqlmap_api["/api/tools/sqlmap"]
        feroxbuster_scan["feroxbuster_scan()"] --> feroxbuster_api["/api/tools/feroxbuster"]
    end
    
    subgraph "Cloud Security"
        prowler_scan["prowler_scan()"] --> prowler_api["/api/tools/prowler"]
        trivy_scan["trivy_scan()"] --> trivy_api["/api/tools/trivy"]
        kube_hunter_scan["kube_hunter_scan()"] --> kube_hunter_api["/api/tools/kube-hunter"]
        scout_suite_assessment["scout_suite_assessment()"] --> scout_suite_api["/api/tools/scout-suite"]
    end
    
    subgraph "Binary Analysis"
        ghidra_analysis["ghidra_analysis()"] --> ghidra_api["/api/tools/ghidra"]
        radare2_analyze["radare2_analyze()"] --> radare2_api["/api/tools/radare2"]
        pwntools_exploit["pwntools_exploit()"] --> pwntools_api["/api/tools/pwntools"]
        volatility3_analyze["volatility3_analyze()"] --> volatility3_api["/api/tools/volatility3"]
    end
```

**Sources**: [hexstrike_mcp.py:283-325](), [hexstrike_mcp.py:370-415](), [hexstrike_mcp.py:421-485]()

### Tool Decorator Pattern

Each security tool follows a consistent implementation pattern using FastMCP decorators defined in `hexstrike_mcp.py`.

```python
@mcp.tool()
def tool_name(param1: str, param2: str = "default") -> Dict[str, Any]:
    """
    Tool description for AI agents
    """
    data = {"param1": param1, "param2": param2}
    logger.info(f"Starting tool_name")
    result = hexstrike_client.safe_post("api/tools/endpoint", data)
    return result
```

**Sources**: [hexstrike_mcp.py:283-324](), [hexstrike_mcp.py:326-368](), [hexstrike_mcp.py:370-415]()

## Communication Protocol Flow

The MCP client implements a sophisticated communication flow with enhanced error handling and recovery mechanisms.

```mermaid
sequenceDiagram
    participant AI as "AI Agent (Claude/GPT)"
    participant MCP as "hexstrike_mcp.py"
    participant Client as "HexStrikeClient"
    participant Server as "hexstrike_server.py"
    participant Tools as "Security Tools"
    
    AI->>MCP: Tool call via FastMCP
    MCP->>MCP: @mcp.tool() decorator processing
    MCP->>Client: safe_post(endpoint, data)
    
    Client->>Client: Enhanced logging with HexStrikeColors
    Client->>Server: HTTP POST to /api/tools/{tool}
    
    Server->>Tools: Execute security tool with parameters
    Tools-->>Server: Tool output + telemetry
    
    Server->>Server: IntelligentErrorHandler processing
    Server-->>Client: JSON response with results
    
    Client->>Client: Recovery info logging
    Client->>MCP: Formatted results with enhanced output
    MCP-->>AI: Tool execution results with visual formatting
```

**Sources**: [hexstrike_mcp.py:220-243](), [hexstrike_mcp.py:97-138](), [hexstrike_mcp.py:303-324]()

## Enhanced Error Handling and Recovery

The MCP client implements multiple layers of error handling and recovery mechanisms to ensure reliable operation.

### Connection Management

| Feature | Implementation | Location |
|---------|----------------|----------|
| Retry Logic | `MAX_RETRIES = 3` with delay | [hexstrike_mcp.py:145](), [hexstrike_mcp.py:164-186]() |
| Health Monitoring | `/health` endpoint checks | [hexstrike_mcp.py:168-176]() |
| Session Management | `requests.Session()` | [hexstrike_mcp.py:160]() |

### Recovery Information Processing

The MCP client processes recovery information from the HexStrike server to provide enhanced user feedback:

```python
# Recovery information logging in hexstrike_mcp.py:313-323
if result.get("recovery_info", {}).get("recovery_applied"):
    recovery_info = result["recovery_info"]
    attempts = recovery_info.get("attempts_made", 1)
    logger.info(f"Recovery applied: {attempts} attempts made")
```

**Sources**: [hexstrike_mcp.py:313-323](), [hexstrike_mcp.py:355-367](), [hexstrike_mcp.py:407-411]()

## Visual Enhancement System

The MCP client provides enhanced visual output through the `HexStrikeColors` class and `ColoredFormatter`, offering consistent styling that matches the server's visual engine. For details, see [AI Agent Interface](#4.2).

### Color Palette System

| Color Category | Usage | Examples |
|----------------|-------|----------|
| Vulnerability Severity | `VULN_CRITICAL`, `VULN_HIGH` | [hexstrike_mcp.py:81-86]() |
| Tool Status | `TOOL_RUNNING`, `TOOL_SUCCESS` | [hexstrike_mcp.py:88-93]() |
| Highlighting | `HIGHLIGHT_RED`, `HIGHLIGHT_YELLOW` | [hexstrike_mcp.py:66-71]() |
| Status Messages | `SUCCESS`, `WARNING`, `ERROR` | [hexstrike_mcp.py:73-78]() |

**Sources**: [hexstrike_mcp.py:31-95](), [hexstrike_mcp.py:97-138](), [hexstrike_mcp.py:124-131]()

## System Monitoring and Telemetry

The MCP client provides comprehensive monitoring capabilities through dedicated tool functions that interface with the server's telemetry systems.

| Monitoring Function | Purpose | API Endpoint |
|-------------------|---------|--------------|
| `server_health()` | Server status and availability | `/health` |
| `get_cache_stats()` | Cache performance metrics | `/api/cache/stats` |
| `get_telemetry()` | System performance data | `/api/telemetry` |
| `list_active_processes()` | Process monitoring | `/api/processes/list` |

**Sources**: [hexstrike_mcp.py:3789-3804](), [hexstrike_mcp.py:3805-3817](), [hexstrike_mcp.py:3835-3847](), [hexstrike_mcp.py:3945-3966]()

---

