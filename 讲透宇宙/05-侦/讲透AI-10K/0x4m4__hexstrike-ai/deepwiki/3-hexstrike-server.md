<!-- source: DeepWiki mcp.deepwiki.com · repo 0x4m4/hexstrike-ai · page 3 HexStrike Server · fetched 2026-11-19 -->

# HexStrike Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike_server.py](hexstrike_server.py)

</details>



The HexStrike Server (`hexstrike_server.py`) is the core orchestration component of the HexStrike AI system that provides intelligent security tool management, AI-powered decision making, and specialized workflow execution. It serves as a Flask-based HTTP API server that receives requests from AI agents via the MCP client and coordinates the execution of 150+ integrated security tools [hexstrike_server.py:17-19]().

This document covers the server's architecture, core intelligence engines, workflow managers, and API interfaces. For information about the MCP client interface and tool orchestration, see [MCP Client and Tool Orchestration](#4). For details about the individual security tools, see [Security Tool Arsenal](#5).

## Server Architecture

The HexStrike Server operates as a centralized orchestration layer with multiple specialized components working together to provide intelligent security automation.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "External Interface"
        MCP["hexstrike_mcp.py<br/>MCP Client"]
        API_Requests["HTTP API Requests<br/>Port 8888"]
    end
    
    subgraph "Flask Application Core"
        FlaskApp["Flask app<br/>hexstrike_server.py:94"]
        HealthEndpoint["/health"]
        CommandEndpoint["/api/command"]
        IntelligenceEndpoint["/api/intelligence/*"]
        ProcessEndpoint["/api/processes/*"]
    end
    
    subgraph "Intelligence Layer"
        IDE["IntelligentDecisionEngine<br/>hexstrike_server.py:572"]
        IEH["IntelligentErrorHandler<br/>hexstrike_server.py:1607"]
        MVE["ModernVisualEngine<br/>hexstrike_server.py:105"]
        GD["GracefulDegradation<br/>hexstrike_server.py:2201"]
    end
    
    subgraph "Workflow Managers"
        BBM["BugBountyWorkflowManager<br/>hexstrike_server.py:2447"]
        CTFM["CTFWorkflowManager<br/>hexstrike_server.py:2795"]
        FUF["FileUploadTestingFramework<br/>hexstrike_server.py:2699"]
    end
    
    subgraph "Tool Execution"
        SecurityTools["150+ Security Tools<br/>External Processes"]
        ProcessMgmt["Process Management<br/>Threading & Concurrency"]
        Cache["Smart Caching System<br/>LRU with Persistence"]
    end
    
    MCP --> API_Requests
    API_Requests --> FlaskApp
    FlaskApp --> HealthEndpoint
    FlaskApp --> CommandEndpoint
    FlaskApp --> IntelligenceEndpoint
    FlaskApp --> ProcessEndpoint
    
    IntelligenceEndpoint --> IDE
    CommandEndpoint --> IEH
    IDE --> BBM
    IDE --> CTFM
    IDE --> FUF
    
    BBM --> SecurityTools
    CTFM --> SecurityTools
    FUF --> SecurityTools
    IEH --> ProcessMgmt
    ProcessMgmt --> Cache
    
    IDE --> MVE
    IEH --> GD
```

**Sources:** [hexstrike_server.py:94-100](), [hexstrike_server.py:105-110](), [hexstrike_server.py:572-580](), [hexstrike_server.py:1607-1615](), [hexstrike_server.py:2447-2455]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant MCP as "hexstrike_mcp.py"
    participant Flask as "Flask Server"
    participant IDE as "IntelligentDecisionEngine"
    participant WM as "Workflow Manager"
    participant Tools as "Security Tools"
    participant MVE as "ModernVisualEngine"
    
    MCP->>Flask: "POST /api/intelligence/analyze-target"
    Flask->>IDE: "analyze_target(target)"
    IDE->>IDE: "create TargetProfile"
    IDE->>IDE: "select_optimal_tools(profile)"
    IDE->>IDE: "optimize_parameters(tools, profile)"
    IDE->>WM: "create specialized workflow"
    WM->>Tools: "execute security tools with optimized params"
    Tools-->>WM: "tool execution results"
    WM->>MVE: "format_results(results)"
    MVE-->>Flask: "enhanced visual output"
    Flask-->>MCP: "JSON response with analysis"
```

**Sources:** [hexstrike_server.py:811-836](), [hexstrike_server.py:971-1001](), [hexstrike_server.py:1003-1061]()

## Core Intelligence Components

### IntelligentDecisionEngine

The `IntelligentDecisionEngine` class serves as the AI brain of the system, providing intelligent tool selection and parameter optimization based on target analysis [hexstrike_server.py:572-580]().

**Key Classes and Data Structures:**

- `TargetProfile` [hexstrike_server.py:473-510]() - Comprehensive target analysis profile.
- `AttackChain` [hexstrike_server.py:522-570]() - Sequence of coordinated attacks.
- `TargetType` [hexstrike_server.py:445-453]() - Target classification enumeration.
- `TechnologyStack` [hexstrike_server.py:455-471]() - Technology detection enumeration.

**Core Capabilities:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `analyze_target(target)` | Create comprehensive target profile | `TargetProfile` |
| `select_optimal_tools(profile, objective)` | AI-powered tool selection | `List[str]` |
| `optimize_parameters(tool, profile, context)` | Context-aware parameter tuning | `Dict[str, Any]` |
| `create_attack_chain(profile, objective)` | Generate attack sequence | `AttackChain` |

For details, see [Intelligence Engines](#3.2).

**Sources:** [hexstrike_server.py:572-836](), [hexstrike_server.py:581-667]()

### Error Handling and Recovery System

The `IntelligentErrorHandler` [hexstrike_server.py:1607]() provides sophisticated error classification and automatic recovery strategies.

**Error Classification:**

```mermaid
graph TD
    ErrorMessage["Error Message Analysis"]
    
    ErrorMessage --> Timeout["TIMEOUT<br/>connection timeout<br/>read timeout"]
    ErrorMessage --> Permission["PERMISSION_DENIED<br/>access denied<br/>sudo required"]
    ErrorMessage --> Network["NETWORK_UNREACHABLE<br/>host unreachable<br/>connection refused"]
    ErrorMessage --> RateLimit["RATE_LIMITED<br/>too many requests<br/>throttled"]
    ErrorMessage --> ToolNotFound["TOOL_NOT_FOUND<br/>command not found<br/>binary not found"]
    ErrorMessage --> InvalidParams["INVALID_PARAMETERS<br/>invalid argument<br/>syntax error"]
    
    Timeout --> RetryBackoff["RETRY_WITH_BACKOFF"]
    Permission --> EscalateHuman["ESCALATE_TO_HUMAN"]
    Network --> AlternativeTool["SWITCH_TO_ALTERNATIVE_TOOL"]
    RateLimit --> AdjustParams["ADJUST_PARAMETERS"]
    ToolNotFound --> AlternativeTool
    InvalidParams --> AdjustParams
```

The system implements multiple recovery strategies with success probability scoring, such as `RETRY_WITH_BACKOFF` and `SWITCH_TO_ALTERNATIVE_TOOL` [hexstrike_server.py:1620-1645]().

**Sources:** [hexstrike_server.py:1607-1700](), [hexstrike_server.py:1872-1930]()

## Specialized Workflow Managers

### BugBountyWorkflowManager

The `BugBountyWorkflowManager` [hexstrike_server.py:2447]() provides specialized workflows optimized for bug bounty hunting with high-impact vulnerability prioritization. It handles multi-phase discovery pipelines and `bounty_range` prioritization [README.md:72-76]().

For details, see [Specialized Workflow Managers](#3.3).

**Sources:** [hexstrike_server.py:2447-2543](), [README.md:72-76]()

### CTFWorkflowManager

The `CTFWorkflowManager` [hexstrike_server.py:2795]() specializes in CTF competition workflows with category-specific tool selection and time optimization.

**Category-Specific Tool Mapping:**

```mermaid
graph LR
    Web["web"] --> WebTools["httpx, katana, gau<br/>nuclei, dalfox, sqlmap<br/>gobuster, dirsearch"]
    Crypto["crypto"] --> CryptoTools["hashcat, john<br/>cipher-identifier<br/>rsatool, factordb"]
    Pwn["pwn"] --> PwnTools["checksec, ghidra<br/>pwntools, ropper<br/>one-gadget"]
    Forensics["forensics"] --> ForensicsTools["binwalk, foremost<br/>exiftool, steghide<br/>volatility"]
    Rev["rev"] --> RevTools["ghidra, radare2<br/>gdb, strings<br/>upx, peid"]
    OSINT["osint"] --> OSINTTools["sherlock, shodan<br/>whois, amass<br/>social-analyzer"]
```

For details, see [Specialized Workflow Managers](#3.3).

**Sources:** [hexstrike_server.py:2795-2974](), [hexstrike_server.py:3216-3337]()

## API Endpoints

The server exposes a Flask-based REST API for orchestration and tool execution.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Server health and tool availability [hexstrike_server.py:205]() |
| `/api/command` | POST | Execute security tools [hexstrike_server.py:192]() |
| `/api/intelligence/analyze-target` | POST | AI-powered target analysis [hexstrike_server.py:208]() |
| `/api/processes/list` | GET | List active background processes |

For details, see [REST API Endpoints](#3.1).

**Sources:** [hexstrike_server.py:94-100](), [README.md:204-211]()

## Modern Visual Engine

The `ModernVisualEngine` [hexstrike_server.py:105]() provides enhanced terminal output formatting with a reddish hacker theme and real-time progress visualization.

**Key Formatting Methods:**

- `create_banner()`: Generates the blood-red themed HexStrike ASCII banner [hexstrike_server.py:174-202]().
- `render_progress_bar()`: Visualizes tool execution progress [hexstrike_server.py:255]().
- `format_vulnerability_card()`: Displays discovered vulnerabilities with severity-based coloring [hexstrike_server.py:295]().

**Sources:** [hexstrike_server.py:105-440](), [hexstrike_server.py:174-202]()

## System Configuration

The server is configured via environment variables and global component instances.

| Variable | Default | Purpose |
|----------|---------|---------|
| `API_HOST` | `127.0.0.1` | Server bind address [hexstrike_server.py:99]() |
| `API_PORT` | `8888` | Server listen port [hexstrike_server.py:98]() |

**Sources:** [hexstrike_server.py:98-100](), [hexstrike_server.py:2430-2431]()

---

