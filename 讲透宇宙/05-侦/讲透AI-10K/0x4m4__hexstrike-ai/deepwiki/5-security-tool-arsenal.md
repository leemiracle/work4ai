<!-- source: DeepWiki mcp.deepwiki.com · repo 0x4m4/hexstrike-ai · page 5 Security Tool Arsenal · fetched 2026-11-19 -->

# Security Tool Arsenal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike_mcp.py](hexstrike_mcp.py)

</details>



This document provides a comprehensive overview of the 150+ integrated security tools that form the core arsenal of the HexStrike AI MCP Agents v6.0 platform. It covers the tool categorization, integration architecture, and execution mechanisms that enable AI agents to perform automated security testing across all major cybersecurity domains.

For information about the MCP client interface and tool orchestration mechanisms, see [MCP Client and Tool Orchestration](#4). For details about AI-powered workflows that utilize these tools, see [AI-Powered Workflows](#6).

## Tool Integration Architecture

The security tools are integrated through a sophisticated MCP (Model Context Protocol) interface that provides AI agents with seamless access to professional security testing capabilities. Each tool is wrapped with intelligent parameter optimization, error recovery, and enhanced logging.

### MCP Tool Integration Flow

The following diagram bridges the **Natural Language Space** (AI Agent requests) to the **Code Entity Space** (specific Python functions and classes).

```mermaid
graph TB
    subgraph "AI Agent Layer"
        Claude["Claude Desktop"]
        GPT["GPT/OpenAI"] 
        Copilot["VS Code Copilot"]
    end
    
    subgraph "MCP Interface Layer [hexstrike_mcp.py]"
        FastMCP["FastMCP Server Instance"]
        ToolDecorators["@mcp.tool() decorators<br/>150+ Tool Wrappers"]
    end
    
    subgraph "HexStrike Server Layer [hexstrike_server.py]"
        APIServer["Flask API Server"]
        IntelligentEngine["IntelligentDecisionEngine<br/>Tool Selection & Optimization"]
    end
    
    subgraph "Security Tool Categories"
        NetworkTools["Network Tools<br/>nmap_scan()<br/>rustscan_fast_scan()"]
        WebTools["Web App Tools<br/>gobuster_scan()<br/>nuclei_scan()"]
        CloudTools["Cloud Security<br/>prowler_scan()<br/>trivy_scan()"]
        BinaryTools["Binary Analysis<br/>gdb_analyze()<br/>ghidra_analysis()"]
        CTFTools["CTF & Forensics<br/>volatility3_analyze()<br/>steghide_analysis()"]
        AuthTools["Authentication<br/>hydra_attack()<br/>john_crack()"]
    end
    
    Claude --> FastMCP
    GPT --> FastMCP
    Copilot --> FastMCP
    
    FastMCP --> ToolDecorators
    ToolDecorators --> APIServer
    APIServer --> IntelligentEngine
    
    IntelligentEngine --> NetworkTools
    IntelligentEngine --> WebTools
    IntelligentEngine --> CloudTools
    IntelligentEngine --> BinaryTools
    IntelligentEngine --> CTFTools
    IntelligentEngine --> AuthTools
```

Sources: [hexstrike_mcp.py:267-276](), [hexstrike_mcp.py:283-325](), [README.md:45-99]()

### Tool Execution and Enhancement Pipeline

The `HexStrikeClient` class in `hexstrike_mcp.py` manages the lifecycle of a tool request, ensuring results are formatted using the `HexStrikeColors` engine.

```mermaid
graph LR
    subgraph "AI Agent Request"
        AgentCall["AI Agent Tool Call<br/>e.g., nmap_scan(target='127.0.0.1')"]
    end
    
    subgraph "MCP Processing [hexstrike_mcp.py]"
        MCPFunction["@mcp.tool function"]
        HexStrikeClient["HexStrikeClient.post_request()"]
        RecoverySetup["FailureRecoverySystem"]
    end
    
    subgraph "Server-Side Intelligence [hexstrike_server.py]" 
        ParameterOpt["Parameter Optimization"]
        ToolExecution["Subprocess Execution"]
        ErrorHandling["Error Recovery Logic"]
    end
    
    subgraph "Response Enhancement"
        TelemetryData["Execution Telemetry"]
        VisualFormatting["HexStrikeColors Output"]
    end
    
    AgentCall --> MCPFunction
    MCPFunction --> HexStrikeClient
    HexStrikeClient --> RecoverySetup
    RecoverySetup --> ParameterOpt
    ParameterOpt --> ToolExecution
    ToolExecution --> ErrorHandling
    ErrorHandling --> TelemetryData
    TelemetryData --> VisualFormatting
```

Sources: [hexstrike_mcp.py:148-160](), [hexstrike_mcp.py:304-324](), [hexstrike_mcp.py:346-368](), [hexstrike_mcp.py:392-415]()

## Tool Categories and Implementation

### Network & Reconnaissance Tools (25+ Tools)

The network reconnaissance category provides comprehensive scanning and discovery capabilities. The AI optimizes execution by selecting between high-speed scanners like `rustscan` and deep analysis tools like `nmap`.

| Tool Function | Purpose | Implementation File |
|---------------|---------|---------------------|
| `nmap_scan()` | Advanced port scanning with NSE scripts | [hexstrike_mcp.py:284-325]() |
| `rustscan_fast_scan()` | Ultra-fast port scanning | [hexstrike_mcp.py:1408-1441]() |
| `masscan_high_speed()` | Internet-scale port scanning | [hexstrike_mcp.py:1444-1479]() |
| `amass_scan()` | Subdomain enumeration | [hexstrike_mcp.py:1288-1311]() |

For details, see [Network and Reconnaissance Tools](#5.1).

### Web Application Security Tools (40+ Tools)

Web security tools include directory fuzzers, vulnerability scanners, and specialized injection testers. These are often orchestrated by the `BugBountyWorkflowManager`.

| Tool Function | Purpose | Implementation File |
|---------------|---------|---------------------|
| `gobuster_scan()` | Directory and DNS enumeration | [hexstrike_mcp.py:327-368]() |
| `nuclei_scan()` | Template-based vulnerability scanning | [hexstrike_mcp.py:371-415]() |
| `sqlmap_scan()` | SQL injection testing | [hexstrike_mcp.py:1051-1074]() |
| `feroxbuster_scan()` | Recursive content discovery | [hexstrike_mcp.py:2265-2290]() |

For details, see [Web Application Security Tools](#5.2).

### Binary Analysis & Reverse Engineering Tools (25+ Tools)

Binary analysis tools support reverse engineering, symbolic execution (via `angr`), and memory forensics (via `volatility3`).

| Tool Function | Purpose | Implementation File |
|---------------|---------|---------------------|
| `ghidra_analysis()` | Reverse engineering framework | [hexstrike_mcp.py:2012-2043]() |
| `gdb_analyze()` | Dynamic debugging | [hexstrike_mcp.py:1800-1825]() |
| `pwntools_exploit()` | Exploit development | [hexstrike_mcp.py:2046-2077]() |
| `angr_symbolic_execution()` | Symbolic analysis | [hexstrike_mcp.py:2166-2197]() |

For details, see [Binary Analysis and Reverse Engineering](#5.3).

### Cloud & Container Security Tools (20+ Tools)

Cloud tools assess AWS/Azure/GCP configurations and scan container images for vulnerabilities using tools like `trivy` and `prowler`.

| Tool Function | Purpose | Implementation File |
|---------------|---------|---------------------|
| `prowler_scan()` | Multi-cloud security auditing | [hexstrike_mcp.py:422-453]() |
| `trivy_scan()` | Container image scanning | [hexstrike_mcp.py:456-485]() |
| `kube_hunter_scan()` | Kubernetes security testing | [hexstrike_mcp.py:587-620]() |

For details, see [Cloud and Container Security](#5.4).

### CTF & Forensics Tools (20+ Tools)

The `CTFWorkflowManager` utilizes these tools for automated challenge solving, including steganography and memory analysis.

| Tool Function | Purpose | Implementation File |
|---------------|---------|---------------------|
| `volatility3_analyze()` | Memory forensics | [hexstrike_mcp.py:3201-3226]() |
| `steghide_analysis()` | Steganography | [hexstrike_mcp.py:3168-3198]() |
| `foremost_carving()` | File recovery | [hexstrike_mcp.py:3138-3165]() |

For details, see [CTF and Forensics Tools](#5.5).

## Advanced AI-Powered Tool Features

### Intelligent Parameter Optimization
The system uses the `IntelligentDecisionEngine` in the backend to refine tool arguments based on previous scan results [hexstrike_server.py]().

### Enhanced Error Handling and Recovery
The `FailureRecoverySystem` provides:
- **Retry Logic**: Automatic retries for transient network failures [hexstrike_mcp.py:314-323]().
- **Alternative Tools**: Suggesting `feroxbuster` if `gobuster` fails [hexstrike_mcp.py:356-367]().
- **Visual Feedback**: Real-time status updates using `HexStrikeColors` [hexstrike_mcp.py:31-93]().

Sources: [hexstrike_mcp.py:31-93](), [hexstrike_mcp.py:304-415](), [README.md:151-176]()

---

