# Page: HexStrike AI Overview

# HexStrike AI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/hexstrike-logo.png](assets/hexstrike-logo.png)

</details>



This document provides a comprehensive overview of the HexStrike AI MCP Agents v6.0 system, covering its architecture, core components, and operational flow. HexStrike AI is an advanced cybersecurity automation platform that enables AI agents to conduct autonomous penetration testing, vulnerability assessment, and security research through the Model Context Protocol (MCP).

The system integrates 150+ professional security tools with 12+ specialized AI agents to provide intelligent decision-making, autonomous execution, and real-time adaptation during security assessments. For detailed installation procedures, see [Installation and Setup](#2). For specific tool documentation, see [Security Tool Arsenal](#5). For workflow automation details, see [AI-Powered Workflows](#6).

## System Purpose and Architecture

HexStrike AI serves as an intelligent orchestration layer that connects external AI agents (Claude, GPT, VS Code Copilot) with professional cybersecurity tools through the MCP protocol. The system transforms natural language security requests into comprehensive automated testing workflows.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "External AI Clients"
        [Claude_Desktop] --> [hexstrike-ai-mcp.json]
        [VS_Code_Copilot] --> [hexstrike-ai-mcp.json]
        [Cursor_IDE] --> [hexstrike-ai-mcp.json]
    end
    
    subgraph "MCP Protocol Layer"
        [hexstrike-ai-mcp.json] --> [hexstrike_mcp.py]
    end
    
    subgraph "Core Server Infrastructure"
        [hexstrike_mcp.py] --> [hexstrike_server.py]
        [hexstrike_server.py] -- "Flask API" --> [REST_Endpoints]
    end
    
    subgraph "AI Decision Layer"
        [hexstrike_server.py] --> [IntelligentDecisionEngine]
        [hexstrike_server.py] --> [IntelligentErrorHandler]
        [hexstrike_server.py] --> [ModernVisualEngine]
    end
    
    subgraph "Specialized Workflow Managers"
        [IntelligentDecisionEngine] --> [BugBountyWorkflowManager]
        [IntelligentDecisionEngine] --> [CTFWorkflowManager]
        [IntelligentDecisionEngine] --> [FileUploadTestingFramework]
    end
    
    subgraph "Security Tool Execution Layer"
        [BugBountyWorkflowManager] --> [Network_Tools]
        [BugBountyWorkflowManager] --> [Web_App_Tools]
        [CTFWorkflowManager] --> [CTF_Tools]
        [CTFWorkflowManager] --> [Binary_Tools]
    end
```

Sources: [README.md:45-99](), [README.md:215-257]()

### MCP Protocol Communication Flow

The interaction between the AI client and the HexStrike backend follows a structured pipeline where natural language intent is translated into tool executions.

```mermaid
sequenceDiagram
    participant AI as "AI Agent (Claude/GPT)"
    participant MCP as "hexstrike_mcp.py (FastMCP)"
    participant Flask as "hexstrike_server.py (Flask)"
    participant Engine as "IntelligentDecisionEngine"
    participant Tools as "Security Tools (Subprocess)"
    
    AI->>MCP: Call tool (e.g., intelligent_smart_scan)
    MCP->>Flask: POST /api/intelligence/analyze-target
    Flask->>Engine: analyze_target()
    Engine-->>Flask: TargetProfile & Tool Strategy
    Flask->>Tools: subprocess.run(optimized_params)
    Tools-->>Flask: Tool Output (stdout/stderr)
    Flask->>Flask: format_results() via ModernVisualEngine
    Flask-->>MCP: JSON Response + Telemetry
    MCP-->>AI: Formatted Markdown/Visual Output
```

Sources: [README.md:101-108](), [README.md:501-514]()

## Core System Components

### Server Infrastructure

The `hexstrike_server.py` serves as the central orchestration point, implementing a Flask-based REST API that coordinates all system operations. For details, see [Core Components](#1.2).

| Component | Function | Code Entity |
|-----------|----------|-------------|
| **REST API** | Handles incoming requests from MCP clients | `hexstrike_server.py` |
| **Intelligence** | Target profiling and tool selection | `IntelligentDecisionEngine` |
| **Error Recovery** | Graceful degradation and retry logic | `FailureRecoverySystem` |
| **Visualization** | Generates vulnerability cards and dashboards | `ModernVisualEngine` |

Sources: [README.md:501-514](), [README.md:490-498]()

### MCP Client Interface

The `hexstrike_mcp.py` implements the FastMCP client with `@mcp.tool` decorated functions that expose security capabilities to AI agents. For details, see [System Architecture](#1.1).

**Key Tool Capabilities Exposed:**
- **Reconnaissance**: `nmap_scan()`, `amass_enum()`, `subfinder`
- **Web Security**: `nuclei_scan()`, `sqlmap_scan()`, `gobuster_scan()`
- **Binary/Forensics**: `ghidra_analyze()`, `volatility3`, `binwalk`
- **Cloud**: `prowler_assess()`, `trivy_scan()`

Sources: [README.md:515-545](), [README.md:151-176]()

## AI Agent Ecosystem

The system employs multiple specialized AI agents for autonomous decision-making and workflow management. These agents are coordinated by the `IntelligentDecisionEngine`.

| Agent / Manager | Purpose |
|-----------------|---------|
| `BugBountyWorkflowManager` | Automates reconnaissance and vulnerability hunting for bug bounty programs. |
| `CTFWorkflowManager` | Analyzes challenges and chains tools to solve CTF tasks automatically. |
| `CVEIntelligenceManager` | Correlates discovered services with known vulnerabilities (CVEs). |
| `AIExploitGenerator` | Generates and optimizes exploit payloads based on target context. |

Sources: [README.md:473-489](), [README.md:72-75]()

## Security Tool Integration

HexStrike integrates over 150 security tools across several domains. The system uses advanced process management to monitor these tools in real-time.

- **Network & Recon**: 25+ tools (nmap, masscan, rustscan) [README.md:82]()
- **Web App Security**: 40+ tools (nuclei, gobuster, sqlmap) [README.md:83]()
- **Cloud Security**: 20+ tools (prowler, trivy, kube-hunter) [README.md:84]()
- **Binary & Reverse**: 25+ tools (ghidra, radare2, gdb) [README.md:85]()
- **CTF & Forensics**: 20+ tools (volatility, steghide) [README.md:86]()

### Performance Metrics

The AI-driven automation significantly reduces the time required for standard security operations compared to manual testing.

| Operation | Traditional Manual | HexStrike AI |
|-----------|-------------------|--------------|
| Subdomain Enumeration | 2-4 hours | 5-10 minutes |
| Vulnerability Scanning | 4-8 hours | 15-30 minutes |
| Report Generation | 4-12 hours | 2-5 minutes |

Sources: [README.md:566-583]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike-ai-mcp.json](hexstrike-ai-mcp.json)

</details>



## Purpose and Scope

This document describes the multi-agent architecture of HexStrike AI MCP Agents v6.0, detailing how external AI agents communicate through the Model Context Protocol (MCP) to orchestrate 150+ cybersecurity tools via intelligent decision-making engines. This covers the core system components, communication flows, and integration patterns between the MCP client, Flask server, and autonomous AI agents.

## High-Level System Overview

HexStrike AI follows a three-tier topology where external AI agents connect through the MCP protocol to a centralized orchestration server. This server manages autonomous AI agents and security tool execution through a dedicated intelligence layer.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "AI_Client_Tier" ["AI Client Tier"]
        Claude["Claude Desktop"]
        GPT["GPT/OpenAI"] 
        VSCode["VS Code Copilot"]
        Cursor["Cursor"]
    end
    
    subgraph "MCP_Adapter_Tier" ["MCP Adapter Tier"]
        MCP_Config["hexstrike-ai-mcp.json"]
        MCP_Client["hexstrike_mcp.py<br/>FastMCP Client"]
    end
    
    subgraph "Core_Backend_Tier" ["Core Backend Tier (Port 8888)"]
        Flask_Server["hexstrike_server.py<br/>Flask API Server"]
        Health_Endpoint["/health"]
        API_Endpoints["/api/intelligence/*<br/>/api/command<br/>/api/processes/*"]
    end
    
    subgraph "Intelligence_Layer" ["Intelligence Layer"] 
        IDE["IntelligentDecisionEngine"]
        IEH["IntelligentErrorHandler"]
        MVE["ModernVisualEngine"]
    end
    
    subgraph "Specialized_Managers" ["Specialized Workflow Managers"]
        BBM["BugBountyWorkflowManager"]
        CTF["CTFWorkflowManager"] 
        FUF["FileUploadTestingFramework"]
    end
    
    subgraph "Security_Arsenal" ["Security Tools Arsenal (150+)"]
        Network_Tools["Network Tools<br/>nmap, rustscan, masscan"]
        WebApp_Tools["Web App Tools<br/>gobuster, nuclei, sqlmap"]
        Binary_Tools["Binary Tools<br/>ghidra, radare2, binwalk"]
        Cloud_Tools["Cloud Tools<br/>prowler, trivy, kube-hunter"]
    end
    
    Claude --> MCP_Config
    GPT --> MCP_Config
    VSCode --> MCP_Config
    Cursor --> MCP_Config
    
    MCP_Config --> MCP_Client
    MCP_Client -->|"HTTP POST/GET"| Flask_Server
    
    Flask_Server --> Health_Endpoint
    Flask_Server --> API_Endpoints
    Flask_Server --> IDE
    Flask_Server --> IEH
    Flask_Server --> MVE
    
    IDE --> BBM
    IDE --> CTF
    IDE --> FUF
    
    BBM --> Network_Tools
    CTF --> WebApp_Tools
    FUF --> Binary_Tools
    IDE --> Cloud_Tools
```

**Sources:** [README.md:45-99](), [hexstrike-ai-mcp.json:1-14]()

## MCP Protocol Communication Flow

The system uses the Model Context Protocol for AI agent communication, with `hexstrike_mcp.py` serving as the FastMCP client bridge. The communication lifecycle involves transforming natural language requests into structured tool executions.

### MCP Communication Sequence

```mermaid
sequenceDiagram
    participant AI_Agent as "External AI Agent"
    participant MCP_Client as "hexstrike_mcp.py"
    participant Flask_Server as "hexstrike_server.py:8888"
    participant IDE as "IntelligentDecisionEngine"
    participant Security_Tools as "Security Tools"
    participant MVE as "ModernVisualEngine"
    
    AI_Agent->>MCP_Client: "@mcp.tool function call"
    MCP_Client->>MCP_Client: "Enhanced logging with HexStrikeColors"
    MCP_Client->>Flask_Server: "HTTP POST /api/intelligence/analyze-target"
    
    Flask_Server->>IDE: "analyze_target(target)"
    IDE->>IDE: "Generate TargetProfile<br/>Technology detection"
    IDE-->>Flask_Server: "TargetProfile with analysis"
    
    Flask_Server->>IDE: "select_optimal_tools(profile)"
    IDE->>IDE: "AI-powered tool selection<br/>Effectiveness mapping"
    IDE-->>Flask_Server: "Recommended tool list"
    
    Flask_Server->>IDE: "optimize_parameters(tools, profile)"
    IDE->>IDE: "Context-aware parameter tuning"
    IDE-->>Flask_Server: "Optimized parameters"
    
    Flask_Server->>Security_Tools: "Execute tools with parameters"
    Security_Tools-->>Flask_Server: "Execution results + telemetry"
    
    Flask_Server->>MVE: "format_results(results)"
    MVE->>MVE: "Generate vulnerability cards<br/>Real-time dashboards"
    MVE-->>Flask_Server: "Enhanced visual output"
    
    Flask_Server-->>MCP_Client: "JSON response with formatted results"
    MCP_Client->>MCP_Client: "Recovery info logging"
    MCP_Client-->>AI_Agent: "Enhanced results with AI analysis"
```

**Sources:** [README.md:101-108](), [hexstrike-ai-mcp.json:1-14]()

## Core System Components

The architecture consists of four primary layers that handle different aspects of the cybersecurity automation pipeline.

### Component Architecture Map

```mermaid
graph TB
    subgraph "hexstrike_server_py" ["hexstrike_server.py Core Components"]
        Flask_App["Flask Application<br/>Port 8888"]
        Health_Route["@app.route('/health')"]
        Command_Route["@app.route('/api/command')"]
        Intelligence_Routes["@app.route('/api/intelligence/*')"]
        Process_Routes["@app.route('/api/processes/*')"]
        Telemetry_Route["@app.route('/api/telemetry')"]
        Cache_Route["@app.route('/api/cache/stats')"]
    end
    
    subgraph "Intelligence_Engines" ["Intelligence Engines"]
        IDE_analyze_target["analyze_target()"]
        IDE_select_tools["select_optimal_tools()"]
        IDE_optimize_params["optimize_parameters()"]
        IDE_create_chain["create_attack_chain()"]
        IEH_handle_errors["IntelligentErrorHandler"]
        MVE_format_results["ModernVisualEngine.format_results()"]
    end
    
    subgraph "Workflow_Managers" ["Specialized Workflow Managers"]
        BBM_workflows["BugBountyWorkflowManager"]
        CTF_workflows["CTFWorkflowManager"]  
        FUF_testing["FileUploadTestingFramework"]
        CVE_intel["CVEIntelligenceManager"]
        Exploit_gen["AIExploitGenerator"]
        Vuln_correlator["VulnerabilityCorrelator"]
    end
    
    subgraph "Process_Management" ["Advanced Process Management"]
        Smart_Cache["Smart Caching System<br/>LRU Eviction"]
        Resource_Opt["Resource Optimization"]
        Error_Recovery["FailureRecoverySystem"]
        Performance_Monitor["PerformanceMonitor"]
    end
    
    Flask_App --> Health_Route
    Flask_App --> Command_Route
    Flask_App --> Intelligence_Routes
    Flask_App --> Process_Routes
    Flask_App --> Telemetry_Route
    Flask_App --> Cache_Route
    
    Intelligence_Routes --> IDE_analyze_target
    Intelligence_Routes --> IDE_select_tools
    Intelligence_Routes --> IDE_optimize_params
    Intelligence_Routes --> IDE_create_chain
    Flask_App --> IEH_handle_errors
    Flask_App --> MVE_format_results
    
    IDE_analyze_target --> BBM_workflows
    IDE_select_tools --> CTF_workflows
    IDE_optimize_params --> FUF_testing
    IDE_create_chain --> CVE_intel
    BBM_workflows --> Exploit_gen
    CTF_workflows --> Vuln_correlator
    
    Flask_App --> Smart_Cache
    Flask_App --> Resource_Opt
    Flask_App --> Error_Recovery
    Flask_App --> Performance_Monitor
```

**Sources:** [README.md:474-488](), [README.md:490-498]()

### API Endpoint Structure

The Flask server exposes multiple REST API endpoints for different operational aspects:

| Endpoint Category | Route Pattern | Purpose |
|-------------------|---------------|---------|
| **Health Check** | `/health` | Server health and tool availability status |
| **Command Execution** | `/api/command` | Execute arbitrary commands with caching |
| **Intelligence** | `/api/intelligence/analyze-target` | AI-powered target analysis |
| **Intelligence** | `/api/intelligence/select-tools` | Intelligent tool selection |
| **Intelligence** | `/api/intelligence/optimize-parameters` | Parameter optimization |
| **Process Management** | `/api/processes/list` | List active processes |
| **Process Management** | `/api/processes/status/<pid>` | Process status information |
| **Process Management** | `/api/processes/terminate/<pid>` | Terminate specific process |
| **System Metrics** | `/api/telemetry` | System performance metrics |
| **Cache Management** | `/api/cache/stats` | Cache performance statistics |

**Sources:** [README.md:503-553]()

## Multi-Agent Intelligence Architecture

The system implements 12+ specialized AI agents that operate autonomously under the coordination of the `IntelligentDecisionEngine`.

### AI Agent Coordination Model

```mermaid
graph TD
    subgraph "hexstrike_mcp_py" ["hexstrike_mcp.py MCP Tools"]
        MCP_Tool_Registry["@mcp.tool decorators<br/>100+ Security Functions"]
        nmap_scan_tool["@mcp.tool nmap_scan()"]
        gobuster_scan_tool["@mcp.tool gobuster_scan()"]
        nuclei_scan_tool["@mcp.tool nuclei_scan()"]
        sqlmap_scan_tool["@mcp.tool sqlmap_scan()"]
        ghidra_analyze_tool["@mcp.tool ghidra_analyze()"]
    end
    
    subgraph "IntelligentDecisionEngine" ["IntelligentDecisionEngine Core Functions"]
        analyze_target_func["analyze_target(target, analysis_type)"]
        select_optimal_tools_func["select_optimal_tools(target_profile)"]
        optimize_parameters_func["optimize_parameters(tools, context)"]
        create_attack_chain_func["create_attack_chain(vulnerabilities)"]
    end
    
    subgraph "Autonomous_AI_Agents" ["12+ Autonomous AI Agents"]
        BugBountyAgent["BugBountyWorkflowManager<br/>Reconnaissance workflows"]
        CTFSolverAgent["CTFWorkflowManager<br/>Challenge automation"]
        CVEIntelAgent["CVEIntelligenceManager<br/>Vulnerability research"]
        ExploitGenAgent["AIExploitGenerator<br/>Automated exploit development"]
        VulnCorrelator["VulnerabilityCorrelator<br/>Attack chain discovery"]
        TechDetector["TechnologyDetector<br/>Stack identification"]
        RateLimitDetector["RateLimitDetector<br/>Limit detection"]
        FailureRecovery["FailureRecoverySystem<br/>Error handling"]
        PerformanceMonitor["PerformanceMonitor<br/>System optimization"]
        ParameterOptimizer["ParameterOptimizer<br/>Context-aware tuning"]
        GracefulDegradation["GracefulDegradation<br/>Fault tolerance"]
        ResourceOptimizer["ResourceOptimizer<br/>System management"]
    end
    
    MCP_Tool_Registry --> analyze_target_func
    nmap_scan_tool --> select_optimal_tools_func
    gobuster_scan_tool --> optimize_parameters_func
    nuclei_scan_tool --> create_attack_chain_func
    sqlmap_scan_tool --> create_attack_chain_func
    ghidra_analyze_tool --> create_attack_chain_func
    
    analyze_target_func --> BugBountyAgent
    select_optimal_tools_func --> CTFSolverAgent
    optimize_parameters_func --> CVEIntelAgent
    create_attack_chain_func --> ExploitGenAgent
    
    analyze_target_func --> VulnCorrelator
    select_optimal_tools_func --> TechDetector
    optimize_parameters_func --> RateLimitDetector
    create_attack_chain_func --> FailureRecovery
    
    BugBountyAgent --> PerformanceMonitor
    CTFSolverAgent --> ParameterOptimizer
    CVEIntelAgent --> GracefulDegradation
    ExploitGenAgent --> ResourceOptimizer
```

**Sources:** [README.md:515-544](), [README.md:474-488]()

## Security Tool Integration Framework

The system integrates 150+ security tools across major categories, each managed through standardized execution wrappers.

### Tool Execution Architecture

```mermaid
graph TB
    subgraph "MCP_Tool_Interface" ["MCP Tool Interface (@mcp.tool decorators)"]
        Network_MCP_Tools["Network Tools<br/>nmap_scan()<br/>rustscan_scan()<br/>masscan_scan()<br/>autorecon_scan()"]
        WebApp_MCP_Tools["Web App Tools<br/>gobuster_scan()<br/>nuclei_scan()<br/>sqlmap_scan()<br/>wpscan_scan()"]
        Binary_MCP_Tools["Binary Analysis<br/>ghidra_analyze()<br/>radare2_analyze()<br/>gdb_debug()<br/>pwntools_exploit()"]
        Cloud_MCP_Tools["Cloud Security<br/>prowler_assess()<br/>scout_suite_audit()<br/>trivy_scan()<br/>kube_hunter_scan()"]
    end
    
    subgraph "Execution_Framework" ["Tool Execution Framework"]
        Parameter_Optimization["Context-aware Parameter Tuning"]
        Command_Execution["Subprocess Management"]
        Result_Parsing["Output Standardization"]
        Error_Handling["Failure Recovery"]
    end
    
    subgraph "Physical_Tools" ["Physical Security Tools"]
        nmap_binary["/usr/bin/nmap"]
        gobuster_binary["/usr/bin/gobuster"]
        nuclei_binary["/usr/bin/nuclei"]
        sqlmap_binary["/usr/bin/sqlmap"]
        ghidra_binary["/opt/ghidra/ghidraRun"]
        prowler_binary["/usr/local/bin/prowler"]
    end
    
    Network_MCP_Tools --> Parameter_Optimization
    WebApp_MCP_Tools --> Parameter_Optimization  
    Binary_MCP_Tools --> Parameter_Optimization
    Cloud_MCP_Tools --> Parameter_Optimization
    
    Parameter_Optimization --> Command_Execution
    Command_Execution --> Result_Parsing
    Result_Parsing --> Error_Handling
    
    Command_Execution --> nmap_binary
    Command_Execution --> gobuster_binary
    Command_Execution --> nuclei_binary
    Command_Execution --> sqlmap_binary
    Command_Execution --> ghidra_binary
    Command_Execution --> prowler_binary
```

**Sources:** [README.md:264-471](), [README.md:151-187]()

## Configuration and Deployment Architecture

The system uses JSON-based configuration for MCP client setup and supports multiple AI agent platforms.

### Configuration Structure

The primary configuration file `hexstrike-ai-mcp.json` defines the MCP server connection parameters, including command paths and server URLs.

```json
{
  "mcpServers": {
    "hexstrike-ai": {
      "command": "python3",
      "args": [
        "/path/hexstrike_mcp.py",
        "--server", 
        "http://IPADDRESS:8888"
      ],
      "description": "HexStrike AI v6.0 - Advanced Cybersecurity Automation Platform",
      "timeout": 300,
      "alwaysAllow": []
    }
  }
}
```

**Sources:** [hexstrike-ai-mcp.json:1-14](), [README.md:115-211]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document describes the core subsystems that make up the HexStrike AI MCP Agents v6.0 platform. These components work together to provide intelligent cybersecurity automation through AI-powered decision making, autonomous execution, and advanced error handling.

For information about the overall system architecture and communication patterns, see [System Architecture](#1.1). For details about specific security tools integration, see [Security Tool Arsenal](#5).

## Component Overview

HexStrike AI is built around four primary core subsystems that enable autonomous cybersecurity operations:

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Core Intelligence Layer"
        IDE["IntelligentDecisionEngine"]
        IEH["IntelligentErrorHandler"] 
        GD["GracefulDegradation"]
    end
    
    subgraph "Specialized Workflow Managers"
        BBM["BugBountyWorkflowManager"]
        CTF["CTFWorkflowManager"]
        FUF["FileUploadTestingFramework"]
    end
    
    subgraph "Presentation & Process Management"
        MVE["ModernVisualEngine"]
        APM["Advanced Process Management"]
    end
    
    subgraph "External Interfaces"
        MCP_Client["hexstrike_mcp.py"]
        Flask_Server["hexstrike_server.py"]
    end
    
    IDE --> BBM
    IDE --> CTF
    IDE --> FUF
    IEH --> GD
    MVE --> Flask_Server
    BBM --> Flask_Server
    CTF --> Flask_Server
    FUF --> Flask_Server
    MCP_Client --> Flask_Server
```

Sources: [README.md:45-99](), [hexstrike_server.py:1-100]()

## Intelligent Decision Engine

The `IntelligentDecisionEngine` class serves as the AI-powered brain of the system, responsible for target analysis, tool selection, and parameter optimization.

### Core Decision Engine Architecture

```mermaid
classDiagram
    class IntelligentDecisionEngine {
        +tool_effectiveness: Dict
        +technology_signatures: Dict
        +attack_patterns: Dict
        +analyze_target(target: str) TargetProfile
        +select_optimal_tools(profile: TargetProfile) List[str]
        +optimize_parameters(tool: str, profile: TargetProfile) Dict
        +create_attack_chain(profile: TargetProfile) AttackChain
    }
    
    class TargetProfile {
        +target: str
        +target_type: TargetType
        +ip_addresses: List[str]
        +open_ports: List[int]
        +technologies: List[TechnologyStack]
        +attack_surface_score: float
        +risk_level: str
        +to_dict() Dict[str, Any]
    }
    
    class AttackChain {
        +target_profile: TargetProfile
        +steps: List[AttackStep]
        +success_probability: float
        +estimated_time: int
        +add_step(step: AttackStep)
        +calculate_success_probability()
        +to_dict() Dict[str, Any]
    }
    
    class AttackStep {
        +tool: str
        +parameters: Dict[str, Any]
        +expected_outcome: str
        +success_probability: float
        +execution_time_estimate: int
    }
    
    IntelligentDecisionEngine --> TargetProfile
    IntelligentDecisionEngine --> AttackChain
    AttackChain --> AttackStep
```

The decision engine operates through several key methods:

- **`analyze_target()`** - Performs comprehensive target analysis including type detection, technology identification, and risk assessment [hexstrike_server.py:643-781]().
- **`select_optimal_tools()`** - Uses effectiveness mappings to choose the best tools for specific target types [hexstrike_server.py:843-887]().
- **`optimize_parameters()`** - Provides context-aware parameter tuning for each security tool [hexstrike_server.py:889-1140]().
- **`create_attack_chain()`** - Builds sequential attack workflows optimized for maximum impact [hexstrike_server.py:1142-1250]().

Sources: [hexstrike_server.py:572-1543](), [hexstrike_server.py:473-570]()

## Autonomous AI Agents

The system implements 12+ specialized AI agents through various workflow managers, each designed for specific cybersecurity domains:

### Specialized Workflow Manager Structure

```mermaid
graph TD
    subgraph "Bug Bounty Intelligence"
        BBM_recon["create_reconnaissance_workflow()"]
        BBM_vuln["create_vulnerability_hunting_workflow()"]
        BBM_business["create_business_logic_testing_workflow()"]
        BBM_osint["create_osint_workflow()"]
    end
    
    subgraph "CTF Competition Excellence"
        CTF_challenge["create_ctf_challenge_workflow()"]
        CTF_team["create_ctf_team_strategy()"]
        CTF_category["category_tools mapping"]
        CTF_strategies["solving_strategies mapping"]
    end
    
    subgraph "File Upload Testing"
        FUF_generate["generate_test_files()"]
        FUF_workflow["create_upload_testing_workflow()"]
        FUF_bypass["bypass_techniques"]
    end
    
    BugBountyWorkflowManager --> BBM_recon
    BugBountyWorkflowManager --> BBM_vuln
    BugBountyWorkflowManager --> BBM_business
    BugBountyWorkflowManager --> BBM_osint
    
    CTFWorkflowManager --> CTF_challenge
    CTFWorkflowManager --> CTF_team
    CTFWorkflowManager --> CTF_category
    CTFWorkflowManager --> CTF_strategies
    
    FileUploadTestingFramework --> FUF_generate
    FileUploadTestingFramework --> FUF_workflow
    FileUploadTestingFramework --> FUF_bypass
```

### Bug Bounty Agent Capabilities

The `BugBountyWorkflowManager` [hexstrike_server.py:2447-2450]() provides specialized workflows for high-impact vulnerability discovery:

- **Reconnaissance Workflow** - Multi-phase subdomain enumeration, service discovery, and content analysis [hexstrike_server.py:2486-2538]().
- **Vulnerability Hunting** - Prioritized testing based on bounty impact potential using the `high_impact_vulns` mapping [hexstrike_server.py:2455-2465]().
- **Business Logic Testing** - Advanced testing for authentication bypass, privilege escalation, and process manipulation [hexstrike_server.py:2589-2641]().
- **OSINT Workflow** - Comprehensive intelligence gathering across technical and social domains [hexstrike_server.py:2643-2695]().

Sources: [hexstrike_server.py:2447-2777](), [hexstrike_server.py:2437-2446]()

### CTF Solver Agent Architecture

The `CTFWorkflowManager` [hexstrike_server.py:2795-2798]() implements category-specific solving strategies:

- **Category-Specific Tools** - Maintains mappings for web, crypto, pwn, forensics, rev, misc, and osint categories [hexstrike_server.py:2801-2810]().
- **Dynamic Strategy Selection** - Chooses optimal solving approaches based on challenge description analysis [hexstrike_server.py:2849-2898]().
- **Team Optimization** - Allocates challenges to team members based on efficiency scoring [hexstrike_server.py:2953-2993]().
- **Parallel Execution** - Identifies tasks that can run concurrently for faster completion [hexstrike_server.py:2995-3030]().

Sources: [hexstrike_server.py:2795-3400]()

## Modern Visual Engine

The `ModernVisualEngine` [hexstrike_server.py:105-106]() provides enhanced output formatting and real-time visualization capabilities using a blood-red cyberpunk theme.

### Visual Component Methods

```mermaid
classDiagram
    class ModernVisualEngine {
        +COLORS: Dict[str, str]
        +PROGRESS_STYLES: Dict[str, List[str]]
        +create_banner() str
        +create_progress_bar(current: int, total: int) str
        +render_progress_bar(progress: float) str
        +create_live_dashboard(processes: Dict) str
        +format_vulnerability_card(vuln_data: Dict) str
        +format_error_card(error_type: str, tool_name: str) str
        +format_tool_status(tool_name: str, status: str) str
        +format_highlighted_text(text: str) str
    }
    
    class ProgressAnimation {
        +dots: List[str]
        +bars: List[str]
        +arrows: List[str]
        +pulse: List[str]
    }
    
    class ColorPalette {
        +PRIMARY_BORDER: str
        +ACCENT_LINE: str
        +VULN_CRITICAL: str
        +TOOL_RUNNING: str
        +HIGHLIGHT_RED: str
    }
    
    ModernVisualEngine --> ProgressAnimation
    ModernVisualEngine --> ColorPalette
```

Key visualization capabilities include:
- **Real-time Dashboards** - Live process monitoring with `create_live_dashboard()` [hexstrike_server.py:302-335]().
- **Vulnerability Cards** - Formatted security finding display via `format_vulnerability_card()` [hexstrike_server.py:337-372]().
- **Progress Visualization** - Multiple progress bar styles and animations [hexstrike_server.py:166-171]().
- **Status Indicators** - Tool execution status with color-coded formatting via `format_tool_status()` [hexstrike_server.py:414-432]().

Sources: [hexstrike_server.py:105-440]()

## Advanced Process Management

The system implements sophisticated error handling and recovery mechanisms through multiple interconnected components:

### Error Handling and Recovery Flow

```mermaid
graph LR
    Error["Tool Error/Exception"]
    IEH["IntelligentErrorHandler.handle_tool_failure()"]
    ErrorClassify["classify_error()"]
    RecoverySelect["_select_best_strategy()"]
    
    subgraph "Recovery Actions"
        Retry["RETRY_WITH_BACKOFF"]
        Reduce["RETRY_WITH_REDUCED_SCOPE"]
        Switch["SWITCH_TO_ALTERNATIVE_TOOL"]
        Adjust["ADJUST_PARAMETERS"]
        Escalate["ESCALATE_TO_HUMAN"]
        Degrade["GRACEFUL_DEGRADATION"]
    end
    
    GD["GracefulDegradation"]
    Fallback["create_fallback_chain()"]
    
    Error --> IEH
    IEH --> ErrorClassify
    ErrorClassify --> RecoverySelect
    RecoverySelect --> Retry
    RecoverySelect --> Reduce
    RecoverySelect --> Switch
    RecoverySelect --> Adjust
    RecoverySelect --> Escalate
    RecoverySelect --> Degrade
    Degrade --> GD
    GD --> Fallback
```

### Error Handler Components

The `IntelligentErrorHandler` class [hexstrike_server.py:1607-1608]() implements pattern-based error classification and recovery:

- **Error Pattern Recognition** - Uses regex patterns to classify errors into `ErrorType` categories [hexstrike_server.py:1645-1684]().
- **Recovery Strategy Selection** - Chooses optimal `RecoveryStrategy` based on error context and attempt history [hexstrike_server.py:1731-1773]().
- **Tool Alternatives** - Maintains mappings of alternative tools for fallback scenarios [hexstrike_server.py:1631-1643]().
- **Parameter Adjustment** - Automatically modifies tool parameters based on error types [hexstrike_server.py:1827-1875]().

The `GracefulDegradation` class [hexstrike_server.py:2287-2288]() ensures system resilience:

- **Fallback Chains** - Maintains multiple tool chains for critical operations [hexstrike_server.py:2291-2303]().
- **Partial Result Handling** - Processes incomplete results and fills gaps with alternative methods [hexstrike_server.py:2367-2401]().
- **Critical Operation Protection** - Ensures essential functions continue even with tool failures [hexstrike_server.py:2403-2430]().

Sources: [hexstrike_server.py:1607-2431]()

## Component Integration and Data Flow

### Inter-Component Communication

```mermaid
sequenceDiagram
    participant Client as "hexstrike_mcp.py"
    participant Server as "Flask Server"
    participant IDE as "IntelligentDecisionEngine"
    participant Manager as "WorkflowManager"
    participant Visual as "ModernVisualEngine"
    participant Error as "IntelligentErrorHandler"
    
    Client->>Server: Tool execution request
    Server->>IDE: analyze_target()
    IDE->>IDE: TargetProfile creation
    Server->>Manager: create_workflow()
    Manager->>IDE: optimize_parameters()
    
    Note over Server: Tool execution begins
    
    alt Tool Success
        Server->>Visual: format_tool_status()
        Visual->>Client: Formatted results
    else Tool Failure
        Server->>Error: handle_tool_failure()
        Error->>Error: classify_error()
        Error->>Manager: get_alternative_tool()
        Manager->>Server: Recovery strategy
        Server->>Visual: format_error_card()
    end
```

The components interact through well-defined interfaces:

1. **Target Analysis Pipeline** - `IntelligentDecisionEngine.analyze_target()` [hexstrike_server.py:643]() creates `TargetProfile` objects.
2. **Workflow Generation** - Specialized managers use target profiles to create optimized workflows.
3. **Parameter Optimization** - Decision engine provides context-aware parameter tuning via `optimize_parameters()` [hexstrike_server.py:889]().
4. **Error Recovery** - Error handler coordinates with managers for alternative strategies using `handle_tool_failure()` [hexstrike_server.py:1686]().
5. **Visual Feedback** - Visual engine provides real-time status updates and formatting using `ModernVisualEngine` methods [hexstrike_server.py:105]().

Sources: [hexstrike_server.py:2430-2431](), [hexstrike_server.py:1544-1545]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive guidance for installing and configuring the HexStrike AI MCP Agents v6.0 system. It covers Python environment setup, dependency installation, external security tool installation, AI client configuration, and system verification procedures.

For information about the system architecture and core components, see [System Architecture](#1.1). For details about dependency requirements and external tool specifications, see [Dependencies and Requirements](#2.1). For AI client-specific configuration instructions, see [AI Client Configuration](#2.2).

## System Requirements

HexStrike AI requires a Unix-like environment (Kali Linux 2024.1+ recommended) with Python 3.8+ and sufficient resources to execute security tools concurrently. The system operates through two primary components: the Flask API server `hexstrike_server.py` and the FastMCP client `hexstrike_mcp.py`.

### Installation Architecture Overview

```mermaid
graph TB
    subgraph "Installation Components"
        Python["Python 3.8+ Environment"]
        Requirements["requirements.txt<br/>Core Dependencies"]
        Server["hexstrike_server.py<br/>Flask API Server"]
        MCP_Client["hexstrike_mcp.py<br/>FastMCP Client"]
    end
    
    subgraph "External Dependencies"
        SecurityTools["150+ Security Tools<br/>nmap, gobuster, nuclei, etc."]
        Browser["Chrome/Chromium<br/>+ ChromeDriver"]
        CloudTools["Cloud CLI Tools<br/>aws-cli, azure-cli, gcloud"]
    end
    
    subgraph "AI Client Configuration"
        ClaudeConfig["claude_desktop_config.json<br/>Claude Desktop"]
        VSCodeConfig[".vscode/settings.json<br/>VS Code Copilot"]
        GenericMCP["Generic MCP Client<br/>Configuration"]
    end
    
    Python --> Requirements
    Requirements --> Server
    Requirements --> MCP_Client
    Server --> SecurityTools
    Server --> Browser
    Server --> CloudTools
    MCP_Client --> ClaudeConfig
    MCP_Client --> VSCodeConfig
    MCP_Client --> GenericMCP
```

Sources: [README.md:112-258]()

## Core Python Environment Setup

### Virtual Environment Creation

The system requires an isolated Python environment to manage dependencies and avoid conflicts with system packages.

```bash
# 1. Clone the repository
git clone https://github.com/0x4m4/hexstrike-ai.git
cd hexstrike-ai

# 2. Create virtual environment
python3 -m venv hexstrike-env

# 3. Activate environment (Linux/Mac)
source hexstrike-env/bin/activate

# Activate environment (Windows)
# hexstrike-env\Scripts\activate
```

### Dependency Installation

Install Python dependencies from the requirements file, which includes Flask, FastMCP, Selenium, and specialized security libraries.

```bash
# Install Python dependencies
pip3 install -r requirements.txt
```

### Core Dependencies Structure

```mermaid
graph TD
    subgraph "Framework Dependencies"
        Flask["flask>=2.3.0<br/>Web API Server"]
        FastMCP["fastmcp>=0.2.0<br/>MCP Protocol"]
        Requests["requests>=2.31.0<br/>HTTP Client"]
        Psutil["psutil>=5.9.0<br/>System Utilities"]
    end
    
    subgraph "Web Automation"
        Selenium["selenium>=4.15.0<br/>Browser Control"]
        BeautifulSoup["beautifulsoup4>=4.12.0<br/>HTML Parsing"]
        WebDriverManager["webdriver-manager>=4.0.0<br/>Driver Management"]
    end
    
    subgraph "Security Analysis"
        Pwntools["pwntools>=4.10.0<br/>Binary Exploitation"]
        Angr["angr>=9.2.0<br/>Binary Analysis"]
        Mitmproxy["mitmproxy>=9.0.0<br/>Proxy Tools"]
    end
    
    Flask --> ["hexstrike_server.py"]
    FastMCP --> ["hexstrike_mcp.py"]
    Selenium --> ["BrowserAgent"]
    Pwntools --> ["CTFWorkflowManager"]
    Angr --> ["BinaryAnalysis"]
```

Sources: [requirements.txt:1-84](), [README.md:116-128]()

## External Security Tools Installation

The system integrates with 150+ external security tools organized by functional category. These tools must be installed separately from their official sources. Kali Linux 2024.1+ includes most of these by default.

### Network Reconnaissance Tools

Essential network scanning and enumeration tools:

```bash
# Core network tools
sudo apt install nmap masscan rustscan amass subfinder nuclei fierce dnsenum
```

### Web Application Security Tools

Web security testing and vulnerability scanning tools:

```bash
# Web tools
sudo apt install gobuster feroxbuster dirsearch ffuf dirb httpx katana nikto sqlmap wpscan arjun paramspider dalfox wafw00f
```

### Browser Agent Requirements

The system's Browser Agent component requires Chrome/Chromium for headless automation:

```bash
# Install Chrome/Chromium
sudo apt install chromium-browser chromium-chromedriver

# Alternative: Google Chrome
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
sudo apt update && sudo apt install google-chrome-stable
```

Sources: [README.md:151-186](), [requirements.txt:42-82]()

## Server Configuration and Startup

### Flask API Server Startup

The `hexstrike_server.py` file implements the Flask API server that orchestrates security tools and provides the REST API interface.

```bash
# Basic server startup
python3 hexstrike_server.py

# Optional: Start with debug mode
python3 hexstrike_server.py --debug

# Optional: Custom port configuration
python3 hexstrike_server.py --port 8888
```

### Server Component Mapping

```mermaid
graph LR
    subgraph "hexstrike_server.py Components"
        FlaskApp["Flask Application<br/>app = Flask(__name__)"]
        HealthEndpoint["/health<br/>GET Endpoint"]
        APICommand["/api/command<br/>POST Endpoint"]
        Intelligence["/api/intelligence/*<br/>Analysis Endpoints"]
    end
    
    subgraph "Core Engine Classes"
        IDE["IntelligentDecisionEngine<br/>Tool Selection"]
        IEH["IntelligentErrorHandler<br/>Error Recovery"]
        MVE["ModernVisualEngine<br/>Output Formatting"]
    end
    
    subgraph "Workflow Managers"
        BBM["BugBountyWorkflowManager<br/>Bug Bounty Automation"]
        CTF["CTFWorkflowManager<br/>CTF Challenge Solving"]
        FUF["FileUploadTestingFramework<br/>Upload Security Testing"]
    end
    
    FlaskApp --> HealthEndpoint
    FlaskApp --> APICommand  
    FlaskApp --> Intelligence
    Intelligence --> IDE
    Intelligence --> IEH
    Intelligence --> MVE
    IDE --> BBM
    IDE --> CTF
    IDE --> FUF
```

Sources: [README.md:189-211](), [requirements.txt:12]()

## AI Client Configuration

### Claude Desktop Integration

Configure Claude Desktop to connect with the HexStrike MCP server by editing the configuration file at `~/.config/Claude/claude_desktop_config.json`.

```json
{
  "mcpServers": {
    "hexstrike-ai": {
      "command": "python3",
      "args": [
        "/path/to/hexstrike-ai/hexstrike_mcp.py",
        "--server",
        "http://localhost:8888"
      ],
      "description": "HexStrike AI v6.0 - Advanced Cybersecurity Automation Platform",
      "timeout": 300,
      "disabled": false
    }
  }
}
```

### VS Code Copilot Integration

Configure VS Code for MCP integration (e.g., via Roo Code or similar extensions) using the following configuration parameters:

```json
{
  "servers": {
    "hexstrike": {
      "type": "stdio",
      "command": "python3",
      "args": [
        "/path/to/hexstrike-ai/hexstrike_mcp.py",
        "--server",
        "http://localhost:8888"
      ]
    }
  }
}
```

### MCP Client Configuration Flow

```mermaid
sequenceDiagram
    participant AIClient as "AI Client<br/>(Claude/VS Code)"
    participant ConfigFile as "Configuration File<br/>(JSON)"
    participant MCPClient as "hexstrike_mcp.py<br/>FastMCP Client"
    participant FlaskServer as "hexstrike_server.py<br/>Flask API Server"
    
    AIClient->>ConfigFile: "Read MCP server configuration"
    ConfigFile->>MCPClient: "Launch with command + args"
    MCPClient->>MCPClient: "Initialize FastMCP server<br/>@mcp.tool decorators"
    MCPClient->>FlaskServer: "HTTP POST/GET<br/>http://localhost:8888"
    FlaskServer->>MCPClient: "JSON response<br/>Tool execution results"
    MCPClient->>AIClient: "Formatted results<br/>Enhanced logging"
```

Sources: [README.md:215-258](), [requirements.txt:15]()

## System Verification

### Server Health Check

Verify that the Flask server is running and responding to requests:

```bash
# Test server health endpoint
curl http://localhost:8888/health
```

### API Endpoint Testing

Test the intelligent analysis capabilities:

```bash
# Test target analysis endpoint
curl -X POST http://localhost:8888/api/intelligence/analyze-target \
  -H "Content-Type: application/json" \
  -d '{"target": "example.com", "analysis_type": "comprehensive"}'
```

### Tool Availability Verification

| Tool Category | Essential Tools | Verification Command |
|---------------|----------------|---------------------|
| **Network Scanning** | nmap, masscan, rustscan | `nmap --version` |
| **Web Testing** | gobuster, nuclei, sqlmap | `gobuster version` |
| **Password Tools** | hydra, john, hashcat | `hydra -h` |
| **Binary Analysis** | radare2, ghidra, gdb | `r2 -v` |
| **Browser Agent** | chrome, chromedriver | `google-chrome --version` |

Sources: [README.md:202-211]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page documents the comprehensive dependencies and system requirements needed to run HexStrike AI MCP Agents v6.0. It covers system-level requirements, Python package dependencies, and the extensive external security tools arsenal that powers the platform's capabilities.

## System Requirements

HexStrike AI v6.0 has specific hardware and software requirements to support its advanced AI-powered capabilities and extensive security tool integration.

### Hardware Requirements

| Component | Minimum | Recommended | Purpose |
|-----------|---------|-------------|---------|
| RAM | 8GB | 16GB+ | Concurrent tool execution and caching |
| CPU | 4 cores | 8+ cores | Multi-agent operations and parallel processing |
| Storage | 50GB free | 100GB+ | Tool databases, cache, and results |
| Network | Broadband | High-speed | CVE feeds and tool updates |
| GPU | Optional | CUDA-capable | Hashcat acceleration and AI features |

### Operating System Support

```mermaid
graph TB
    subgraph "Supported_Platforms"
        kali["Kali Linux 2024.1+<br/>Primary platform with most tools pre-installed"]
        ubuntu["Ubuntu 22.04+<br/>Requires manual tool installation"]
        debian["Debian 12+<br/>Good compatibility with apt packages"]
        other["Other Linux<br/>Manual compilation may be required"]
    end
    
    subgraph "Requirements"
        python["Python 3.8+<br/>Recommended: 3.11+"]
        pip["pip package manager"]
        chrome["Chrome/Chromium browser<br/>For Browser Agent functionality"]
        network["High-speed internet<br/>For tool updates and CVE feeds"]
    end
    
    kali --> python
    ubuntu --> python
    debian --> python
    other --> python
    
    python --> pip
    python --> chrome
    python --> network
```

Sources: [README.md:8-12](), [README.md:178-186](), [requirements.txt:78-82]()

## Python Dependencies

The Python dependencies are organized into four functional layers based on their role in the system architecture.

### 1. Core Framework Dependencies
These provide the essential functionality for the HexStrike server and MCP integration.

| Package | Version | Purpose | Code Usage |
|---------|---------|---------|------------|
| `flask` | ≥2.3.0,<4.0.0 | Web API server | `flask` import in `hexstrike_server.py` |
| `requests` | ≥2.31.0,<3.0.0 | HTTP client operations | Tool execution and API calls |
| `psutil` | ≥5.9.0,<6.0.0 | System monitoring | Process management and resource tracking |
| `fastmcp` | ≥0.2.0,<1.0.0 | MCP protocol implementation | `from mcp.server.fastmcp import FastMCP` |

### 2. Web Scraping & Automation
Supporting the Browser Agent functionality and web application testing.

| Package | Version | Purpose | Integration |
|---------|---------|---------|-------------|
| `beautifulsoup4` | ≥4.12.0,<5.0.0 | HTML parsing | `from bs4 import BeautifulSoup` |
| `selenium` | ≥4.15.0,<5.0.0 | Browser automation | Headless Chrome control |
| `webdriver-manager` | ≥4.0.0,<5.0.0 | ChromeDriver management | Automatic driver installation |

### 3. Async & Networking
For advanced networking and traffic analysis capabilities.

| Package | Version | Purpose | Use Case |
|---------|---------|---------|----------|
| `aiohttp` | ≥3.8.0,<4.0.0 | Async HTTP operations | Concurrent request handling |
| `mitmproxy` | ≥9.0.0,<11.0.0 | HTTP proxy and interception | Traffic analysis and manipulation |

### 4. Binary Analysis
Specialized libraries for reverse engineering and exploit development.

| Package | Version | Purpose | Applications |
|---------|---------|---------|-------------|
| `pwntools` | ≥4.10.0,<5.0.0 | Binary exploitation framework | `from pwn import *` |
| `angr` | ≥9.2.0,<10.0.0 | Binary analysis platform | `import angr` |
| `bcrypt` | ==4.0.1 | Compatibility fix | Fixes `pwntools` dependency issues |

```mermaid
graph TD
    subgraph "Python_Dependency_Layers"
        core["Core Framework<br/>flask, fastmcp, requests, psutil"]
        web["Web Automation<br/>selenium, beautifulsoup4"]
        network["Networking<br/>aiohttp, mitmproxy"]
        binary["Binary Analysis<br/>pwntools, angr"]
    end
    
    subgraph "Code_Entity_Space"
        server["hexstrike_server.py<br/>Flask API Server"]
        mcp["hexstrike_mcp.py<br/>FastMCP Client"]
        decision["IntelligentDecisionEngine<br/>Analysis Logic"]
        process["AdvancedProcessManagement<br/>Resource Control"]
    end
    
    core --> server
    core --> mcp
    web --> decision
    network --> server
    binary --> decision
    core --> process
```

Sources: [requirements.txt:10-40]()

## External Security Tools Arsenal

HexStrike AI integrates with 150+ external security tools. While the Python dependencies handle the orchestration, the actual security operations rely on these external binaries.

### Tool Categories

| Category | Count | Key Tools |
|----------|-------|-----------|
| Network & Recon | 25+ | `nmap`, `masscan`, `rustscan`, `amass`, `subfinder` |
| Web Application | 40+ | `gobuster`, `nuclei`, `sqlmap`, `ffuf`, `katana` |
| Cloud & Container | 20+ | `prowler`, `trivy`, `kube-hunter`, `scout-suite` |
| Binary & RE | 25+ | `ghidra`, `radare2`, `binwalk`, `checksec` |
| Password/Auth | 12+ | `hydra`, `john`, `hashcat`, `crackmapexec` |
| CTF & Forensics | 20+ | `volatility3`, `foremost`, `steghide`, `exiftool` |

### Browser Agent Requirements
The Browser Agent requires a functional browser environment to perform autonomous web testing:
1. **Chromium/Chrome**: `sudo apt install chromium-browser`
2. **ChromeDriver**: Managed via `webdriver-manager` or `apt install chromium-chromedriver`
3. **Display**: Support for headless mode is required for server-side execution.

Sources: [README.md:151-186](), [requirements.txt:42-82]()

## Installation Workflow

### 1. Environment Setup
The system must be installed within a virtual environment to ensure dependency isolation.

```bash
# Create and activate environment
python3 -m venv hexstrike-env
source hexstrike-env/bin/activate

# Install requirements
pip3 install -r requirements.txt
```

### 2. Verification and Health Check
Once dependencies are installed, the server status and tool availability can be verified via the REST API.

```mermaid
graph LR
    startup["python3 hexstrike_server.py"] --> init["Server Initialization"]
    init --> tool_check["Tool Discovery Scan"]
    tool_check --> health["GET /health"]
    
    subgraph "Internal_Check_Functions"
        check_tools["check_available_tools()"]
        check_env["verify_environment()"]
    end
    
    health --> status["200 OK<br/>JSON Tool List"]
```

Sources: [README.md:113-128](), [README.md:203-211](), [requirements.txt:1-8]()

## Graceful Degradation Model

HexStrike AI is designed to operate even if some external tools are missing. 

1. **Discovery**: On startup, the system identifies which binaries from the 150+ toolset are present in the system `$PATH`.
2. **Intelligence**: The `IntelligentDecisionEngine` uses this availability data to prioritize tools. If `rustscan` is missing, it may fall back to `nmap`.
3. **Failure Recovery**: The `FailureRecoverySystem` handles runtime errors if a tool fails or is unexpectedly removed.

Sources: [README.md:89-92](), [README.md:101-108]()

---

# Page: AI Client Configuration

# AI Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike-ai-mcp.json](hexstrike-ai-mcp.json)

</details>



This document explains how to configure AI clients to connect to HexStrike AI via the Model Context Protocol (MCP). It covers the setup process for various AI clients including Claude Desktop, VS Code Copilot, Cursor, and other MCP-compatible agents.

For information about server installation and setup, see [Installation and Setup](). For details about the MCP client implementation, see [MCP Client and Tool Orchestration]().

## MCP Protocol Overview

HexStrike AI uses the Model Context Protocol (MCP) to enable AI agents to access its 150+ security tools through a standardized interface. The MCP client (`hexstrike_mcp.py`) acts as a bridge between AI agents and the HexStrike server.

### MCP Connection Architecture

```mermaid
graph TB
    subgraph "AI Client Layer"
        Claude["Claude Desktop"]
        VSCode["VS Code Copilot"] 
        Cursor["Cursor IDE"]
        OtherMCP["Other MCP Clients"]
    end
    
    subgraph "MCP Protocol Layer"
        MCPConfig["hexstrike-ai-mcp.json"]
        MCPClient["hexstrike_mcp.py<br/>FastMCP Client"]
    end
    
    subgraph "HexStrike Server"
        FlaskServer["hexstrike_server.py<br/>Flask API Server<br/>Port 8888"]
        APIs["REST API Endpoints<br/>/api/intelligence/*<br/>/api/command<br/>/health"]
    end
    
    subgraph "Security Tools"
        Tools["150+ Security Tools<br/>nmap, nuclei, gobuster<br/>sqlmap, etc."]
    end
    
    Claude --> MCPConfig
    VSCode --> MCPConfig
    Cursor --> MCPConfig
    OtherMCP --> MCPConfig
    
    MCPConfig --> MCPClient
    MCPClient -->|"HTTP POST/GET<br/>JSON Communication"| FlaskServer
    FlaskServer --> APIs
    APIs --> Tools
    
    MCPClient -.->|"@mcp.tool decorators<br/>Function Calls"| FlaskServer
```

Sources: [README.md:61-99](), [README.md:215-257](), [hexstrike-ai-mcp.json:1-15]()

### MCP Tool Registration Flow

```mermaid
sequenceDiagram
    participant AI as "AI Agent<br/>(Claude/GPT)"
    participant Config as "hexstrike-ai-mcp.json"
    participant Client as "hexstrike_mcp.py<br/>FastMCP Client"
    participant Server as "hexstrike_server.py<br/>Flask Server"
    
    Note over AI,Server: MCP Client Initialization
    AI->>Config: "Read MCP server configuration"
    Config->>Client: "Load with command args<br/>--server http://IPADDRESS:8888"
    Client->>Server: "GET /health<br/>Verify server availability"
    Server-->>Client: "Server status + tool inventory"
    
    Note over AI,Server: Tool Discovery & Registration
    Client->>Client: "Register @mcp.tool decorators<br/>150+ security functions"
    Client-->>AI: "Available tools list<br/>nmap_scan, nuclei_scan, etc."
    
    Note over AI,Server: Tool Execution
    AI->>Client: "Call tool: intelligent_smart_scan(target)"
    Client->>Server: "POST /api/intelligence/analyze-target"
    Server-->>Client: "JSON response with results"
    Client-->>AI: "Formatted output with telemetry"
```

Sources: [README.md:101-108](), [README.md:204-211](), [hexstrike-ai-mcp.json:1-15]()

## Supported AI Clients

HexStrike AI supports multiple AI clients through standardized MCP configuration:

| AI Client | Configuration File | Status | Notes |
|-----------|-------------------|---------|-------|
| Claude Desktop | `~/.config/Claude/claude_desktop_config.json` | ✅ Full Support | Primary development platform |
| VS Code Copilot | `.vscode/settings.json` | ✅ Full Support | Developer-focused integration |
| Cursor IDE | `~/.config/Claude/claude_desktop_config.json` | ✅ Full Support | Same config as Claude |
| Roo Code | MCP settings | ✅ Supported | Varies by version |
| 5ire | MCP configuration | ⚠️ Limited | v0.14.0+ not supported |
| Any MCP Client | Standard MCP config | ✅ Compatible | Follow MCP specification |

Sources: [README.md:136-147]()

## Claude Desktop Configuration

Claude Desktop is the primary supported AI client for HexStrike AI. Configuration requires editing the Claude Desktop configuration file.

### Configuration File Location

```bash
# Linux/macOS
~/.config/Claude/claude_desktop_config.json

# Windows
%APPDATA%\Claude\claude_desktop_config.json
```

### Claude Desktop MCP Configuration

Edit the configuration file with the following structure, referencing the `hexstrike-ai-mcp.json` template:

```json
{
  "mcpServers": {
    "hexstrike-ai": {
      "command": "python3",
      "args": [
        "/path/to/hexstrike_mcp.py",
        "--server",
        "http://IPADDRESS:8888"
      ],
      "description": "HexStrike AI v6.0 - Advanced Cybersecurity Automation Platform. Turn off alwaysAllow if you dont want autonomous execution!",
      "timeout": 300,
      "alwaysAllow": []
    }
  }
}
```

### Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `command` | string | Python interpreter path | `python3` |
| `args` | array | Arguments passed to `hexstrike_mcp.py` | See example |
| `description` | string | Human-readable description | Required |
| `timeout` | integer | Connection timeout in seconds | `300` |
| `alwaysAllow` | array | Auto-approved tool functions | `[]` (empty) |

Sources: [hexstrike-ai-mcp.json:1-15](), [README.md:217-236]()

## VS Code Copilot Configuration

VS Code Copilot integration uses a different configuration format in the workspace settings.

### VS Code Settings Configuration

Create or edit `.vscode/settings.json` in your workspace:

```json
{
  "servers": {
    "hexstrike": {
      "type": "stdio",
      "command": "python3",
      "args": [
        "/path/to/hexstrike_mcp.py",
        "--server",
        "http://localhost:8888"
      ]
    }
  },
  "inputs": []
}
```

### VS Code Workspace Integration

```mermaid
graph LR
    subgraph "VS Code Environment"
        Workspace[".vscode/settings.json<br/>MCP Configuration"]
        Copilot["VS Code Copilot<br/>Extension"]
        Terminal["Integrated Terminal"]
    end
    
    subgraph "HexStrike Integration"
        MCPClient["hexstrike_mcp.py<br/>--server http://localhost:8888"]
        Server["hexstrike_server.py<br/>Port 8888"]
    end
    
    Workspace --> Copilot
    Copilot --> MCPClient
    MCPClient --> Server
    Terminal -.->|"Debug/Monitor"| MCPClient
```

Sources: [README.md:238-256]()

## Server Connection Configuration

The MCP client connects to the HexStrike server using configurable connection parameters.

### Connection Parameters

| Parameter | Description | Default Value | Example |
|-----------|-------------|---------------|---------|
| `--server` | HexStrike server URL | `http://localhost:8888` | `http://192.168.1.100:8888` |
| `--timeout` | HTTP request timeout | `30` seconds | `--timeout 60` |
| `--debug` | Enable debug logging | `false` | `--debug` |

### Server URL Configuration

```bash
# Local development
python3 hexstrike_mcp.py --server http://localhost:8888

# Remote server (as shown in hexstrike-ai-mcp.json)
python3 hexstrike_mcp.py --server http://IPADDRESS:8888

# Custom port
python3 hexstrike_server.py --port 8888
```

### Connection Health Verification

The MCP client automatically verifies server connectivity via the `/health` endpoint:

```mermaid
graph TD
    Start["MCP Client Startup"]
    HealthCheck["GET /health"]
    CheckResponse{"Server<br/>Available?"}
    LoadTools["Load @mcp.tool decorators"]
    RegisterTools["Register 150+ security tools"]
    Ready["Ready for AI Agent"]
    Error["Connection Error<br/>Retry Logic"]
    
    Start --> HealthCheck
    HealthCheck --> CheckResponse
    CheckResponse -->|"200 OK"| LoadTools
    CheckResponse -->|"Error"| Error
    LoadTools --> RegisterTools
    RegisterTools --> Ready
    Error -->|"Retry"| HealthCheck
    Error -->|"Max Retries"| Start
```

Sources: [README.md:192-205](), [hexstrike-ai-mcp.json:7-9]()

## Advanced Configuration Options

### Security and Permission Settings

The `alwaysAllow` configuration parameter in `hexstrike-ai-mcp.json` controls which tools can execute without user confirmation. This is critical for autonomous execution modes.

```json
{
  "mcpServers": {
    "hexstrike-ai": {
      "alwaysAllow": [
        "nmap_scan",
        "gobuster_scan", 
        "nuclei_scan"
      ]
    }
  }
}
```

⚠️ **Security Warning**: Setting `alwaysAllow` grants autonomous execution privileges. If you do not want autonomous execution, leave this array empty.

### Debug and Logging Configuration

Enable enhanced logging for troubleshooting by passing the `--debug` flag to the server or client:

```bash
# Start server in debug mode
python3 hexstrike_server.py --debug
```

In the AI client configuration:

```json
{
  "mcpServers": {
    "hexstrike-ai": {
      "args": [
        "/path/to/hexstrike_mcp.py",
        "--server", "http://localhost:8888",
        "--debug"
      ]
    }
  }
}
```

Sources: [hexstrike-ai-mcp.json:10-12](), [README.md:194-196]()

## Configuration Troubleshooting

### Common Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| MCP Connection Failed | AI agent cannot connect | Verify `hexstrike_server.py` is running on the configured port |
| Path Not Found | `python3: can't open file` | Ensure absolute path to `hexstrike_mcp.py` is correct in JSON |
| Timeout Errors | Connection drops frequently | Increase the `timeout` parameter (default `300` in template) |
| Permission Denied | Tools require confirmation | Add tools to `alwaysAllow` array for autonomous mode |

### Diagnostic Commands

```bash
# Check if HexStrike server is running
netstat -tlnp | grep 8888

# Test server health endpoint
curl http://localhost:8888/health

# Test intelligence API directly
curl -X POST http://localhost:8888/api/intelligence/analyze-target \
  -H "Content-Type: application/json" \
  -d '{"target": "example.com", "analysis_type": "comprehensive"}'
```

Sources: [README.md:204-211](), [hexstrike-ai-mcp.json:11]()

---

# Page: HexStrike Server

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

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document provides comprehensive documentation of the HexStrike AI server's REST API endpoints. The API serves as the primary interface between AI agents (via MCP protocol) and the core HexStrike security testing capabilities.

The HexStrike server exposes a Flask-based REST API that orchestrates 150+ security tools through intelligent decision-making engines. This API enables AI agents to perform autonomous security assessments, vulnerability hunting, and CTF challenge solving.

For information about the MCP client integration that communicates with these endpoints, see [MCP Client and Tool Orchestration](#4). For details about the underlying intelligence engines, see [Intelligence Engines](#3.2).

## Server Configuration

The HexStrike server runs as a Flask application with configurable host and port settings.

### Default Configuration

| Setting | Default Value | Environment Variable |
|---------|---------------|---------------------|
| Host | `127.0.0.1` | `HEXSTRIKE_HOST` |
| Port | `8888` | `HEXSTRIKE_PORT` |
| JSON Sort Keys | `False` | - |

**Sources:** [hexstrike_server.py:94-100]()

### Server Architecture Overview

The following diagram maps the API structure to the underlying code entities within `hexstrike_server.py`.

```mermaid
graph TB
    subgraph "External Clients"
        AI["AI Agents via FastMCP"]
        HTTP["Direct HTTP Clients"]
    end
    
    subgraph "Flask API Server [hexstrike_server.py]"
        Router["Flask @app.route"]
        MVE["ModernVisualEngine"]
    end
    
    subgraph "Core Endpoints"
        Health["/health"]
        Telemetry["/api/telemetry"]
        Command["/api/command"]
    end
    
    subgraph "Intelligence Endpoints"
        AnalyzeTarget["/api/intelligence/analyze-target"]
        SelectTools["/api/intelligence/select-tools"]
        OptimizeParams["/api/intelligence/optimize-parameters"]
    end
    
    subgraph "Process Management"
        ProcessList["/api/processes/list"]
        ProcessStatus["/api/processes/status/<pid>"]
        Dashboard["/api/processes/dashboard"]
    end
    
    subgraph "Core Logic Classes"
        IDE["IntelligentDecisionEngine"]
        FEH["FailureRecoverySystem"]
        PM["ProcessManager"]
    end
    
    AI --> Router
    HTTP --> Router
    
    Router --> Health
    Router --> Telemetry
    Router --> Command
    Router --> AnalyzeTarget
    Router --> SelectTools
    Router --> OptimizeParams
    Router --> ProcessList
    Router --> Dashboard
    
    AnalyzeTarget --> IDE
    SelectTools --> IDE
    OptimizeParams --> IDE
    Command --> PM
    Command --> FEH
    Dashboard --> MVE
```

**Sources:** [hexstrike_server.py:94-100](), [hexstrike_server.py:105-163](), [README.md:49-99]()

## Core System Endpoints

### Health Check Endpoint

**`GET /health`**

Returns server health status and tool availability information. This is the primary verification endpoint for installation.

**Response Format:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "tools_available": 150
}
```

**Sources:** [README.md:204-205]()

### System Telemetry

**`GET /api/telemetry`**

Provides real-time system performance metrics. It monitors resource utilization via `psutil`.

**Sources:** [hexstrike_server.py:43]()

## Intelligence Engine Endpoints

The intelligence endpoints provide AI-powered analysis, tool selection, and parameter optimization capabilities through the `IntelligentDecisionEngine`.

### Target Analysis Flow

This diagram illustrates how a request flows from the REST API into the `IntelligentDecisionEngine` (IDE) and its sub-components.

```mermaid
sequenceDiagram
    participant Client as "AI Agent/Client"
    participant API as "Flask @app.route"
    participant IDE as "IntelligentDecisionEngine" 
    participant TP as "TargetProfile"
    
    Client->>API: POST /api/intelligence/analyze-target
    API->>IDE: IDE.analyze_target(target)
    IDE->>IDE: IDE._detect_technologies()
    IDE->>IDE: IDE._calculate_attack_surface()
    IDE->>TP: Instantiate TargetProfile
    TP-->>IDE: return profile object
    IDE-->>API: return profile.to_dict()
    API-->>Client: JSON response
    
    Client->>API: POST /api/intelligence/select-tools
    API->>IDE: IDE.select_optimal_tools(profile)
    IDE-->>API: return List[Tool]
    API-->>Client: Recommended tools
```

**Sources:** [hexstrike_server.py:522-570](), [README.md:207-211]()

### Target Analysis

**`POST /api/intelligence/analyze-target`**

Performs comprehensive target analysis using the `IntelligentDecisionEngine`.

**Request Body:**
```json
{
  "target": "example.com",
  "analysis_type": "comprehensive"
}
```

**Response Format:**
```json
{
  "target": "example.com",
  "target_type": "web_application",
  "technologies": ["php", "apache"],
  "attack_surface_score": 7.5,
  "recommended_approach": "comprehensive_web_assessment"
}
```

**Sources:** [README.md:207-211]()

### Tool Selection

**`POST /api/intelligence/select-tools`**

Intelligently selects optimal tools based on target profile. This logic is handled by `IntelligentDecisionEngine.select_optimal_tools`.

**Sources:** [hexstrike_server.py:522-570]()

## Process Management Endpoints

The process management endpoints provide control over security tool execution.

### List Active Processes

**`GET /api/processes/list`**

Returns a list of all active security tool processes managed by the server.

### Process Status Details

**`GET /api/processes/status/<pid>`**

Returns detailed status information for a specific process ID (PID).

### Live Dashboard

**`GET /api/processes/dashboard`**

Returns a formatted live dashboard of all active processes. This endpoint utilizes the `ModernVisualEngine` to generate high-fidelity terminal-style output.

**Sources:** [hexstrike_server.py:105-163]()

## Command Execution Endpoint

### Execute Security Commands

**`POST /api/command`**

Executes security tool commands. This is the core execution hook for tools like `nmap`, `sqlmap`, and `nuclei`.

**Command Execution Flow:**

```mermaid
flowchart TD
    Request["POST /api/command"] --> PM["ProcessManager.start()"]
    PM --> Exec["subprocess.Popen()"]
    Exec --> Monitor["Monitor Loop"]
    Monitor --> FEH{"Error Detected?"}
    FEH -->|Yes| Recovery["FailureRecoverySystem.handle()"]
    Recovery --> Retry["Retry with optimized params"]
    Retry --> Exec
    FEH -->|No| Success["Return Output"]
    
    subgraph "Error Recovery Logic"
        FEH
        Recovery
    end
```

**Sources:** [hexstrike_server.py:25](), [hexstrike_server.py:1558-2431]()

## Error Handling and Recovery

All API endpoints implement intelligent error handling. When a tool fails (e.g., a timeout or crash), the `FailureRecoverySystem` (v6.0 enhancement) is triggered.

### Common Recovery Strategies
- **Timeout:** Retry with increased timeout or aggressive timing flags (e.g., `nmap -T4`).
- **Tool Failure:** Attempt execution with fallback parameters.
- **Dependency Missing:** Log error and suggest installation.

**Sources:** [hexstrike_server.py:15-16](), [hexstrike_server.py:1558-2431]()

---

# Page: Intelligence Engines

# Intelligence Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document covers the AI-powered intelligence engines that form the core reasoning and decision-making capabilities of the HexStrike AI system. These engines provide automated tool selection, parameter optimization, error recovery, and intelligent visual output formatting.

For information about the REST API endpoints that expose these intelligence capabilities, see [REST API Endpoints](#3.1). For details about specialized workflow managers that leverage these engines, see [Specialized Workflow Managers](#3.3).

## Overview and Architecture

The HexStrike AI system employs three primary intelligence engines that work together to provide autonomous cybersecurity operations:

- **IntelligentDecisionEngine**: AI-powered tool selection and parameter optimization.
- **IntelligentErrorHandler**: Advanced error classification and automatic recovery.
- **ModernVisualEngine**: Intelligent output formatting and visualization.

### Intelligence Engine Architecture

```mermaid
graph TD
    Input["target_analysis_request"] --> IDE["IntelligentDecisionEngine"]
    IDE --> TP["TargetProfile"]
    TP --> TSel["select_optimal_tools()"]
    TSel --> PO["optimize_parameters()"]
    PO --> AC["create_attack_chain()"]
    AC --> Execution["Tool Execution"]
    
    Execution --> Success["Successful Output"]
    Execution --> Error["Tool Failure"]
    
    Error --> IEH["IntelligentErrorHandler"]
    IEH --> EC["classify_error()"]
    EC --> RS["RecoveryStrategy"]
    RS --> Recovery["Auto Recovery"]
    
    Success --> MVE["ModernVisualEngine"]
    Recovery --> MVE
    MVE --> FormattedOutput["Enhanced Visual Output"]
    
    IEH --> Alternatives["get_alternative_tool()"]
    IEH --> ParamAdj["auto_adjust_parameters()"]
    
    Alternatives --> Execution
    ParamAdj --> Execution
```

Sources: [hexstrike_server.py:572-1543](), [hexstrike_server.py:1607-2199](), [hexstrike_server.py:105-440]()

## Intelligent Decision Engine

The `IntelligentDecisionEngine` class [hexstrike_server.py:572-1543]() provides the core AI reasoning capabilities for autonomous tool selection and parameter optimization. It maintains comprehensive knowledge bases of tool effectiveness, technology signatures, and attack patterns.

### Core Decision Components

```mermaid
graph TD
    Target["Target Input"] --> ATA["analyze_target()"]
    ATA --> TargetProfile["TargetProfile dataclass"]
    TargetProfile --> TargetType["target_type: TargetType enum"]
    TargetProfile --> TechStack["technologies: List[TechnologyStack]"]
    TargetProfile --> AttackSurface["attack_surface_score: float"]
    
    TargetProfile --> SOT["select_optimal_tools()"]
    SOT --> ToolEffectiveness["tool_effectiveness mapping"]
    SOT --> SelectedTools["List[str] tools"]
    
    SelectedTools --> OP["optimize_parameters()"]
    TargetProfile --> OP
    OP --> OptimizedParams["Dict[str, Any] parameters"]
    
    TargetProfile --> CAC["create_attack_chain()"]
    CAC --> AttackChain["AttackChain object"]
    AttackChain --> Steps["List[AttackStep]"]
```

The engine uses several key data structures defined in the server's core models [hexstrike_server.py:445-571]():

| Component | Purpose | Key Attributes |
|-----------|---------|----------------|
| `TargetProfile` | Comprehensive target analysis | `target_type`, `technologies`, `attack_surface_score`, `confidence_score` |
| `AttackStep` | Individual attack action | `tool`, `parameters`, `success_probability`, `execution_time_estimate` |
| `AttackChain` | Sequence of coordinated attacks | `steps`, `success_probability`, `estimated_time`, `required_tools` |

Sources: [hexstrike_server.py:473-571](), [hexstrike_server.py:811-970]()

### Tool Effectiveness Knowledge Base

The engine maintains detailed effectiveness ratings for 150+ security tools across different target types. Tool selection is based on empirical effectiveness scores stored in `tool_effectiveness` mappings. The `_initialize_tool_effectiveness()` method [hexstrike_server.py:581-667]() defines effectiveness ratings for each tool-target combination, enabling intelligent tool prioritization.

```mermaid
graph LR
    subgraph TargetTypes["Target Type Classifications"]
        WebApp["WEB_APPLICATION"]
        NetworkHost["NETWORK_HOST"] 
        APIEndpoint["API_ENDPOINT"]
        CloudService["CLOUD_SERVICE"]
        BinaryFile["BINARY_FILE"]
    end
    
    subgraph Tools["Security Tools Arsenal"]
        WebTools["nmap: 0.8<br/>gobuster: 0.9<br/>nuclei: 0.95<br/>sqlmap: 0.9"]
        NetworkTools["nmap: 0.95<br/>masscan: 0.92<br/>rustscan: 0.9<br/>autorecon: 0.95"]
        CloudTools["prowler: 0.95<br/>scout-suite: 0.92<br/>trivy: 0.9<br/>kube-hunter: 0.9"]
    end
    
    WebApp --> WebTools
    NetworkHost --> NetworkTools
    CloudService --> CloudTools
```

Sources: [hexstrike_server.py:581-667](), [hexstrike_server.py:971-1001]()

### Parameter Optimization System

The engine performs context-aware parameter optimization through the `optimize_parameters()` method [hexstrike_server.py:1003-1060](). Each tool has specialized optimization logic [hexstrike_server.py:1070-1461]():

| Tool Category | Optimization Method | Key Parameters |
|---------------|-------------------|----------------|
| Network Scanning | `_optimize_nmap_params()` | `scan_type`, `timing`, `ports` |
| Web Discovery | `_optimize_gobuster_params()` | `extensions`, `threads`, `wordlist` |
| Vulnerability Scanning | `_optimize_nuclei_params()` | `severity`, `tags`, `concurrency` |
| SQL Injection | `_optimize_sqlmap_params()` | `dbms`, `level`, `risk`, `tamper` |

The system adapts parameters based on detected technology stacks, network conditions, and previous execution feedback.

Sources: [hexstrike_server.py:1003-1461]()

## Intelligent Error Handler

The `IntelligentErrorHandler` class [hexstrike_server.py:1607-2199]() provides sophisticated error classification, recovery strategy selection, and automatic parameter adjustment.

### Error Classification System

The error classification system uses regex patterns defined in `_initialize_error_patterns()` [hexstrike_server.py:1617-1659]() to automatically categorize failures into `ErrorType` enums:

- **TIMEOUT**: Matches patterns like `r"timeout|timed out|connection timeout"`.
- **PERMISSION_DENIED**: Matches patterns like `r"permission denied|access denied|forbidden"`.
- **RATE_LIMITED**: Matches patterns like `r"rate limit|too many requests|throttled"`.

```mermaid
graph TD
    ErrorOccurrence["Tool Execution Error"] --> ClassifyError["classify_error()"]
    ClassifyError --> ErrorPatterns["error_patterns regex matching"]
    ClassifyError --> ExceptionType["Exception type analysis"]
    
    ErrorPatterns --> ErrorType["ErrorType enum classification"]
    
    ErrorType --> TIMEOUT["TIMEOUT"]
    ErrorType --> PERMISSION["PERMISSION_DENIED"] 
    ErrorType --> NETWORK["NETWORK_UNREACHABLE"]
    ErrorType --> RATE_LIMITED["RATE_LIMITED"]
```

Sources: [hexstrike_server.py:1558-1571](), [hexstrike_server.py:1617-1659](), [hexstrike_server.py:1961-1981]()

### Recovery Strategy Engine

The system maintains a comprehensive mapping of recovery strategies for each error type in `recovery_strategies` [hexstrike_server.py:1662-1870](). The `_select_best_strategy()` method evaluates viable options based on success probability and execution history.

```mermaid
graph TD
    ErrorContext["ErrorContext dataclass"] --> SelectStrategy["_select_best_strategy()"]
    SelectStrategy --> ViableStrategies["Filter by max_attempts"]
    ViableStrategies --> ScoreStrategies["Score by success_probability"]
    
    ScoreStrategies --> RecoveryAction["RecoveryAction enum"]
    RecoveryAction --> RETRY_BACKOFF["RETRY_WITH_BACKOFF"]
    RecoveryAction --> SWITCH_TOOL["SWITCH_TO_ALTERNATIVE_TOOL"]
    RecoveryAction --> ADJUST_PARAMS["ADJUST_PARAMETERS"]
```

Sources: [hexstrike_server.py:1596-1605](), [hexstrike_server.py:1662-1870](), [hexstrike_server.py:2015-2043]()

### Tool Alternative System

The error handler maintains a mapping of alternative tools in `tool_alternatives` [hexstrike_server.py:1872-1929]() for seamless fallback via `get_alternative_tool()` [hexstrike_server.py:2067-2087]():

| Primary Tool | Alternative Tools | Use Case |
|-------------|------------------|----------|
| `nmap` | `["rustscan", "masscan", "zmap"]` | Network scanning |
| `gobuster` | `["feroxbuster", "dirsearch", "ffuf"]` | Directory enumeration |
| `sqlmap` | `["sqlninja", "jsql-injection"]` | SQL injection testing |

Sources: [hexstrike_server.py:1872-1929](), [hexstrike_server.py:2067-2087]()

## Visual Intelligence Engine

The `ModernVisualEngine` class [hexstrike_server.py:105-440]() provides sophisticated output formatting with a consistent "Hacker Red" theme. This theme is mirrored in the MCP client via `HexStrikeColors` [hexstrike_mcp.py:31-93]().

### Enhanced Color System

The engine uses a comprehensive color palette optimized for security operations [hexstrike_server.py:108-163]():

- **Primary Theme**: `CRIMSON` (Border), `HACKER_RED` (Accent), `BLOOD_RED` (Gradient).
- **Vulnerability Severities**: `VULN_CRITICAL` (Dark red background), `VULN_HIGH` (Bright red bold).
- **Status Indicators**: `SUCCESS` (Green), `ERROR` (Bright red), `TOOL_RUNNING` (Blinking green).

### Dynamic Visualization Components

The engine provides several intelligent formatting methods:

| Method | Purpose | Key Features |
|---------|---------|--------------|
| `create_progress_bar()` | Real-time progress tracking | Cyberpunk styling, ETA calculation [hexstrike_server.py:204-245]() |
| `format_vulnerability_card()` | Vulnerability display | Severity-based coloring, structured layout [hexstrike_server.py:310-350]() |
| `format_error_card()` | Error visualization | Error type classification, recovery suggestions [hexstrike_server.py:352-390]() |

Sources: [hexstrike_server.py:108-163](), [hexstrike_server.py:204-440](), [hexstrike_mcp.py:31-93]()

## Integration and Workflow

The intelligence engines integrate through global instances and shared data structures to provide coordinated autonomous operations.

### Global Engine Instances

The system maintains global instances for coordinated intelligence:

- `decision_engine = IntelligentDecisionEngine()` [hexstrike_server.py:1545]()
- `error_handler = IntelligentErrorHandler()` [hexstrike_server.py:2430]()
- `degradation_manager = GracefulDegradation()` [hexstrike_server.py:2431]()

### Coordinated Intelligence Workflow

```mermaid
sequenceDiagram
    participant API as "Flask API Endpoint"
    participant IDE as "IntelligentDecisionEngine"
    participant Tool as "Security Tool Execution"
    participant IEH as "IntelligentErrorHandler" 
    participant MVE as "ModernVisualEngine"
    
    API->>IDE: analyze_target(target)
    IDE->>IDE: create TargetProfile
    API->>IDE: select_optimal_tools(profile)
    IDE->>API: List[str] recommended tools
    
    API->>Tool: Execute with optimized parameters
    
    alt Tool Success
        Tool->>MVE: Format successful output
        MVE->>API: Enhanced visual results
    else Tool Failure
        Tool->>IEH: handle_tool_failure(error)
        IEH->>IEH: classify_error() + select_strategy()
        IEH->>Tool: Execute recovery (Retry/Switch)
    end
```

Sources: [hexstrike_server.py:1545](), [hexstrike_server.py:2430-2431](), [hexstrike_server.py:2201-2427]()

---

# Page: Specialized Workflow Managers

# Specialized Workflow Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document covers the specialized workflow management systems within HexStrike AI that orchestrate domain-specific security testing workflows. These managers provide intelligent automation for bug bounty hunting, CTF competitions, and specialized vulnerability testing scenarios by encoding expert methodologies into autonomous pipelines.

## Overview

The specialized workflow managers are purpose-built systems that understand the unique requirements, methodologies, and toolchains needed for specific cybersecurity domains. They provide intelligent automation that goes beyond generic tool execution to deliver domain expertise encoded in software.

```mermaid
graph TB
    subgraph "Specialized Workflow Managers"
        BBM["BugBountyWorkflowManager"]
        CTFM["CTFWorkflowManager"]
        FUFT["FileUploadTestingFramework"]
        CTFTM["CTFToolManager"]
    end
    
    subgraph "Core Intelligence"
        IDE["IntelligentDecisionEngine"]
        EH["IntelligentErrorHandler"]
    end
    
    subgraph "Domain Models"
        BBT["BugBountyTarget"]
        CTFC["CTFChallenge"]
        AP["AttackChain"]
    end
    
    subgraph "Workflow Outputs"
        RW["reconnaissance_workflow"]
        VH["vulnerability_hunting_workflow"]
        BL["business_logic_testing_workflow"]
        CW["ctf_challenge_workflow"]
        TS["team_strategy"]
        UFW["upload_testing_workflow"]
    end
    
    BBM --> BBT
    BBM --> RW
    BBM --> VH
    BBM --> BL
    
    CTFM --> CTFC
    CTFM --> CW
    CTFM --> TS
    
    FUFT --> UFW
    
    CTFTM --> CW
    
    IDE --> BBM
    IDE --> CTFM
    EH --> BBM
    EH --> CTFM
```

**Workflow Manager Architecture**
Sources: [hexstrike_server.py:2434-2849]()

## Bug Bounty Workflow Manager

The `BugBountyWorkflowManager` [hexstrike_server.py:2434-2435]() provides specialized automation for bug bounty hunting activities, implementing industry best practices and high-impact vulnerability prioritization.

### Core Components

The manager is built around several key data structures that encode bug bounty domain knowledge:

```mermaid
classDiagram
    class BugBountyWorkflowManager {
        +high_impact_vulns: Dict[str, Dict]
        +reconnaissance_tools: List[Dict]
        +create_reconnaissance_workflow(target)
        +create_vulnerability_hunting_workflow(target)
        +create_business_logic_testing_workflow(target)
        +create_osint_workflow(target)
    }
    
    class BugBountyTarget {
        +domain: str
        +scope: List[str]
        +out_of_scope: List[str]
        +program_type: str
        +priority_vulns: List[str]
        +bounty_range: str
    }
    
    BugBountyWorkflowManager --> BugBountyTarget
```

**Bug Bounty Domain Model**
Sources: [hexstrike_server.py:2437-2461]()

### Vulnerability Prioritization

The system implements intelligent vulnerability prioritization based on real-world bug bounty impact:

| Vulnerability | Priority | Tools | Impact |
|---------------|----------|-------|---------|
| RCE | 10 | nuclei, jaeles, sqlmap | Critical |
| SQL Injection | 9 | sqlmap, nuclei | Critical |
| SSRF | 8 | nuclei, ffuf | High |
| IDOR | 8 | arjun, paramspider, ffuf | High |
| XSS | 7 | dalfox, nuclei | Medium-High |
| LFI | 7 | ffuf, nuclei | Medium-High |

The vulnerability prioritization is implemented in the `high_impact_vulns` dictionary [hexstrike_server.py:2451-2461](), which maps vulnerability types to their priority scores, recommended tools, and payload categories.

Sources: [hexstrike_server.py:2451-2461]()

### Reconnaissance Workflow

The reconnaissance workflow [hexstrike_server.py:2473-2542]() implements a comprehensive multi-phase approach:

```mermaid
flowchart TD
    Start([Start Reconnaissance]) --> Phase1["Phase 1: Subdomain Discovery"]
    Phase1 --> amass["amass (enum mode)"]
    Phase1 --> subfinder["subfinder (silent)"]
    Phase1 --> assetfinder["assetfinder"]
    
    Phase1 --> Phase2["Phase 2: HTTP Service Discovery"]
    Phase2 --> httpx["httpx (probe, tech-detect)"]
    Phase2 --> nuclei_tech["nuclei (tech tags)"]
    
    Phase2 --> Phase3["Phase 3: Content Discovery"] 
    Phase3 --> katana["katana (depth 3, js-crawl)"]
    Phase3 --> gau["gau (include-subs)"]
    Phase3 --> waybackurls["waybackurls"]
    Phase3 --> dirsearch["dirsearch (extensions)"]
    
    Phase3 --> Phase4["Phase 4: Parameter Discovery"]
    Phase4 --> paramspider["paramspider (level 2)"]
    Phase4 --> arjun["arjun (GET/POST, stable)"]
    Phase4 --> x8["x8 (GET method)"]
    
    Phase4 --> End([Complete])
```

**Bug Bounty Reconnaissance Pipeline**
Sources: [hexstrike_server.py:2473-2542]()

### Business Logic Testing Framework

The system includes specialized workflows for business logic vulnerability testing [hexstrike_server.py:2609-2653]():

```mermaid
graph TD
    BLT["Business Logic Testing"] --> Auth["Authentication Bypass"]
    BLT --> Authz["Authorization Flaws"]
    BLT --> BPM["Business Process Manipulation"]
    BLT --> Input["Input Validation Bypass"]
    
    Auth --> PRT["Password Reset Token Reuse"]
    Auth --> JWT["JWT Algorithm Confusion"]
    Auth --> SF["Session Fixation"]
    Auth --> OAuth["OAuth Flow Manipulation"]
    
    Authz --> HPE["Horizontal Privilege Escalation"]
    Authz --> VPE["Vertical Privilege Escalation"]
    Authz --> RBAC["Role-based Access Control Bypass"]
    
    BPM --> RC["Race Conditions"]
    BPM --> PM["Price Manipulation"]
    BPM --> QLB["Quantity Limits Bypass"]
    BPM --> WSM["Workflow State Manipulation"]
```

**Business Logic Testing Categories**
Sources: [hexstrike_server.py:2609-2653]()

## CTF Workflow Manager

The `CTFWorkflowManager` [hexstrike_server.py:2798-2799]() provides comprehensive automation for CTF competitions, implementing category-specific strategies and team coordination capabilities.

### Category-Specific Tool Arsenal

The manager maintains detailed tool mappings for each CTF category [hexstrike_server.py:2800-2849]():

| Category | Primary Tools |
| :--- | :--- |
| **Web** | `httpx`, `katana`, `gau`, `nuclei`, `sqlmap`, `gobuster` |
| **Crypto** | `hashcat`, `john`, `cipher-identifier`, `rsatool`, `yafu` |
| **Pwn** | `checksec`, `pwntools`, `ropper`, `gdb-peda`, `one_gadget` |
| **Forensics** | `binwalk`, `volatility`, `wireshark`, `exiftool`, `zsteg` |
| **Reverse** | `ghidra`, `radare2`, `ida`, `upx`, `angr` |

Sources: [hexstrike_server.py:2800-2849]()

### Challenge Workflow Generation

The system generates intelligent workflows based on challenge analysis [hexstrike_server.py:2895-2975]():

```mermaid
graph TD
    Challenge["CTF Challenge Input"] --> Analyze["analyze_description_complexity"]
    Challenge --> Category{Challenge Category}
    
    Category -->|web| WebFlow["Web Challenge Workflow"]
    Category -->|crypto| CryptoFlow["Crypto Challenge Workflow"]  
    Category -->|pwn| PwnFlow["Pwn Challenge Workflow"]
    Category -->|forensics| ForensicsFlow["Forensics Challenge Workflow"]
    Category -->|rev| RevFlow["Reverse Engineering Workflow"]
    
    WebFlow --> Recon["Reconnaissance Phase"]
    WebFlow --> SourceAnalysis["Source Code Analysis"]
    WebFlow --> DirEnum["Directory Enumeration"]
    WebFlow --> VulnScan["Vulnerability Scanning"]
    WebFlow --> Exploit["Exploitation"]
```

**CTF Challenge Workflow Generation**
Sources: [hexstrike_server.py:2895-2975]()

### Team Strategy Optimization

The CTF manager implements intelligent team coordination via `optimize_team_strategy` [hexstrike_server.py:3082-3130]():

```mermaid
graph LR
    Challenges["Challenge List"] --> Efficiency["Calculate Efficiency Score"]
    Efficiency --> Sort["Sort by points/time ratio"]
    Sort --> Allocate["Allocate to Team Members"]
    
    subgraph "Team Member 0"
        TM0_C1["High Efficiency Challenge"]
        TM0_C2["Medium Efficiency Challenge"]
    end
    
    subgraph "Team Member 1" 
        TM1_C1["High Efficiency Challenge"]
        TM1_C2["Low Efficiency Challenge"]
    end
    
    Allocate --> TM0_C1
    Allocate --> TM1_C1
```

**CTF Team Strategy Algorithm**
Sources: [hexstrike_server.py:3082-3130]()

## File Upload Testing Framework

The `FileUploadTestingFramework` [hexstrike_server.py:2697-2698]() provides specialized automation for file upload vulnerability testing, implementing comprehensive bypass techniques and payload generation.

### Bypass Technique Arsenal

The framework implements multiple bypass categories:

```mermaid
graph TD
    FUTF["FileUploadTestingFramework"] --> Extensions["malicious_extensions"]
    FUTF --> Bypasses["bypass_techniques"]
    
    Extensions --> PHP[".php, .phtml, .pht"]
    Extensions --> ASP[".asp, .aspx, .jsp"]
    Extensions --> System[".sh, .exe, .cgi"]
    
    Bypasses --> DoubleExt["double_extension"]
    Bypasses --> NullByte["null_byte"]  
    Bypasses --> ContentType["content_type_spoofing"]
    Bypasses --> MagicBytes["magic_bytes"]
    Bypasses --> CaseVar["case_variation"]
```

**File Upload Bypass Techniques**
Sources: [hexstrike_server.py:2699-2717]()

## CTF Tool Manager

The `CTFToolManager` [hexstrike_server.py:3492-3493]() provides advanced tool management specifically optimized for CTF competitions, maintaining a comprehensive arsenal of 150+ specialized tools.

### Intelligent Tool Suggestion

The manager implements context-aware tool suggestion based on challenge description analysis via `suggest_tools_for_challenge` [hexstrike_server.py:3738-3849]():

```python
def suggest_tools_for_challenge(self, challenge_description: str, category: str) -> List[str]:
    # Analyzes keywords like 'sql', 'injection', 'xss', 'binary'
    # to return a list of recommended tools from the arsenal.
```

Sources: [hexstrike_server.py:3738-3849]()

## Integration and Coordination

The specialized workflow managers integrate with the core `IntelligentDecisionEngine` [hexstrike_server.py:572]() to ensure tool parameters are optimized for the specific environment.

```mermaid
sequenceDiagram
    participant User as "User/AI Agent"
    participant API as "Flask API Server" 
    participant WM as "Workflow Manager"
    participant IDE as "IntelligentDecisionEngine"
    participant Tools as "Security Tools"
    
    User->>API: Request specialized workflow
    API->>WM: create_workflow(target, objective)
    WM->>IDE: analyze_target(target)
    IDE-->>WM: TargetProfile
    WM->>IDE: select_optimal_tools(profile)
    IDE-->>WM: optimized_tools
    WM->>WM: generate_workflow_steps()
    WM-->>API: complete_workflow
    API->>Tools: execute_workflow_steps()
```

**Workflow Manager Integration Flow**
Sources: [hexstrike_server.py:2430-2850](), [hexstrike_server.py:572-1542]()

---

# Page: MCP Client and Tool Orchestration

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

# Page: Security Tool Integration

# Security Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [requirements.txt](requirements.txt)

</details>



This document covers how HexStrike AI integrates and orchestrates its arsenal of 150+ external security tools through the MCP (Model Context Protocol) interface. It explains the tool discovery mechanisms, execution workflows, error handling, and recovery systems that enable seamless AI agent interaction with security tools.

For information about the broader MCP client architecture and AI agent interfaces, see [AI Agent Interface](#4.2). For details about specific tool categories and capabilities, see [Security Tool Arsenal](#5).

## Integration Architecture

The security tool integration system operates through a multi-layered architecture that abstracts tool complexity while providing intelligent error handling and recovery capabilities.

### Tool Discovery and Management

The system automatically discovers available security tools by scanning the system `PATH` environment variable and validating them through the HexStrike server.

```mermaid
graph TB
    subgraph "AI Agent Layer"
        Agent["AI Agent<br/>(Claude/GPT/Cursor)"]
    end
    
    subgraph "MCP Client Layer"
        FastMCP["FastMCP Server<br/>hexstrike_mcp.py"]
        ToolFunctions["150+ MCP Tool Functions<br/>@mcp.tool() decorated"]
        Client["HexStrikeClient<br/>hexstrike_mcp.py:147"]
    end
    
    subgraph "HexStrike Server Layer" 
        APIEndpoints["REST API Endpoints<br/>/api/tools/*"]
        ToolManager["Security Tool Manager<br/>Discovery & Execution"]
        ProcessPools["Auto-scaling Process Pools<br/>Concurrent Execution"]
    end
    
    subgraph "System Layer"
        PathDiscovery["PATH Discovery<br/>which command"]
        ToolBinaries["External Tool Binaries<br/>nmap, gobuster, nuclei, etc."]
        HealthMonitor["Tool Health Monitor<br/>/health endpoint"]
    end
    
    Agent --> FastMCP
    FastMCP --> ToolFunctions
    ToolFunctions --> Client
    Client --> APIEndpoints
    APIEndpoints --> ToolManager
    ToolManager --> ProcessPools
    ProcessPools --> PathDiscovery
    PathDiscovery --> ToolBinaries
    ToolManager --> HealthMonitor
    HealthMonitor --> ToolBinaries
```

**Sources:** [hexstrike_mcp.py:147-191](), [hexstrike_mcp.py:168-176]()

The `HexStrikeClient` class handles the communication with the HexStrike AI API Server [hexstrike_mcp.py:147-150](). During initialization, it attempts to connect to the server's health endpoint to verify connectivity and retrieve server status [hexstrike_mcp.py:168-176]().

### Tool Execution Flow

The tool execution pipeline involves several stages, from the initial MCP call to the final capture of tool output and error recovery.

```mermaid
graph TB
    subgraph "Request Processing"
        MCPCall["MCP Tool Function Call<br/>e.g., nmap_scan()"]
        DataValidation["Parameter Validation<br/>& Sanitization"]
        APICall["HexStrikeClient.safe_post()<br/>hexstrike_mcp.py:220"]
    end
    
    subgraph "Server Processing"
        RequestReceived["Request Received<br/>Flask Endpoint"]
        ToolSelection["Tool Selection<br/>& Parameter Mapping"]
        ProcessCreation["Process Creation<br/>subprocess.Popen"]
        ExecutionMonitoring["Real-time Monitoring<br/>Progress & Output"]
    end
    
    subgraph "Error Handling Layer"
        ErrorDetection["Error Detection<br/>Exit Codes & Exceptions"]
        RecoverySystem["Recovery System<br/>Alternative Tools & Retry"]
        HumanEscalation["Human Escalation<br/>Complex Failures"]
    end
    
    subgraph "Response Processing"
        OutputCapture["Output Capture<br/>stdout/stderr"]
        ResultCaching["Smart Caching<br/>LRU + TTL"]
        ResponseFormatting["Response Formatting<br/>JSON + Metadata"]
    end
    
    MCPCall --> DataValidation
    DataValidation --> APICall
    APICall --> RequestReceived
    RequestReceived --> ToolSelection
    ToolSelection --> ProcessCreation
    ProcessCreation --> ExecutionMonitoring
    ExecutionMonitoring --> ErrorDetection
    ErrorDetection --> RecoverySystem
    RecoverySystem --> HumanEscalation
    ExecutionMonitoring --> OutputCapture
    OutputCapture --> ResultCaching
    ResultCaching --> ResponseFormatting
```

**Sources:** [hexstrike_mcp.py:220-244](), [hexstrike_mcp.py:283-325](), [hexstrike_mcp.py:4012-4041]()

## HexStrikeClient Core Logic

The `HexStrikeClient` provides robust wrappers for HTTP requests to ensure reliable communication with the backend security engine.

### Safe Request Wrappers and Retry Logic
The client implements `safe_get` and `safe_post` methods to handle network instability and server timeouts [hexstrike_mcp.py:192-244]().
*   **Retry Logic:** The client uses a retry mechanism for initial connections [hexstrike_mcp.py:164-185]().
*   **Timeout Management:** A default request timeout of 300 seconds (5 minutes) is enforced to accommodate long-running security scans [hexstrike_mcp.py:144]().
*   **Error Reporting:** If a request fails after retries, the client logs the failure using `HexStrikeColors` and returns a structured error response [hexstrike_mcp.py:212-218]().

### Result Caching
To optimize performance and reduce redundant tool execution, the client includes a caching mechanism for tool results [hexstrike_mcp.py:245-256]().
*   **Cache Structure:** Uses a simple dictionary-based cache [hexstrike_mcp.py:246]().
*   **Key Generation:** Cache keys are generated based on the tool name and parameters [hexstrike_mcp.py:249-250]().

**Sources:** [hexstrike_mcp.py:144-145](), [hexstrike_mcp.py:164-185](), [hexstrike_mcp.py:192-256]()

## MCP Tool Functions

The MCP client exposes security tools through decorated Python functions that provide type-safe interfaces for AI agents.

### Core Tool Function Pattern

```mermaid
graph LR
    subgraph "Function Structure"
        MCPDecorator["@mcp.tool()<br/>Decorator"]
        FunctionDef["Tool Function<br/>e.g., nmap_scan()"]
        ParameterValidation["Parameter Validation<br/>Type Checking"]
        APIRequest["HexStrikeClient.safe_post()<br/>hexstrike_mcp.py:220"]
        ErrorHandling["Error Handling<br/>& Recovery Logic"]
        ResultProcessing["Result Processing<br/>& Logging"]
    end
    
    MCPDecorator --> FunctionDef
    FunctionDef --> ParameterValidation
    ParameterValidation --> APIRequest
    APIRequest --> ErrorHandling
    ErrorHandling --> ResultProcessing
```

**Sources:** [hexstrike_mcp.py:220-244](), [hexstrike_mcp.py:283-325]()

### Tool Categories

The system integrates over 150 tools across several domains, defined in `requirements.txt` and implemented in `hexstrike_mcp.py`.

| Category | Tool Examples | File References |
| :--- | :--- | :--- |
| **Network & Recon** | nmap, masscan, rustscan, amass, subfinder | [requirements.txt:48-50](), [hexstrike_mcp.py:283-325]() |
| **Web Security** | gobuster, nuclei, sqlmap, feroxbuster | [requirements.txt:52-55](), [hexstrike_mcp.py:326-369]() |
| **Auth & Passwords** | hydra, john, hashcat, medusa | [requirements.txt:57-59](), [hexstrike_mcp.py:1224-1252]() |
| **Binary Analysis** | ghidra, radare2, binwalk, gdb | [requirements.txt:61-63](), [hexstrike_mcp.py:1800-1826]() |
| **Cloud & Container** | prowler, trivy, kube-hunter | [requirements.txt:65-68](), [hexstrike_mcp.py:421-454]() |
| **CTF & Forensics** | volatility3, autopsy, stegsolve | [requirements.txt:69-71](), [hexstrike_mcp.py:2012-2044]() |

### Enhanced Error Handling and Recovery
The integration includes a sophisticated error handling and recovery system that provides feedback through `HexStrikeColors` [hexstrike_mcp.py:31-93]().

The system tracks recovery attempts and provides detailed feedback:
*   **Recovery Info:** Logs if a recovery was applied and how many attempts were made [hexstrike_mcp.py:313-316]().
*   **Alternative Tools:** Suggests alternative tools if the primary one fails [hexstrike_mcp.py:318-320]().
*   **Human Escalation:** Flags cases where human intervention is required [hexstrike_mcp.py:322-324]().

**Sources:** [hexstrike_mcp.py:31-93](), [hexstrike_mcp.py:313-324](), [requirements.txt:41-83]()

## Visual Engine Integration

Tool execution and status are communicated using a consistent color palette defined in the `HexStrikeColors` class [hexstrike_mcp.py:31](). This ensures that tool status (Running, Success, Failed, Timeout, Recovery) is immediately recognizable in the MCP interface [hexstrike_mcp.py:87-92]().

| Status | Color | Code Reference |
| :--- | :--- | :--- |
| **TOOL_RUNNING** | Blinking Green | [hexstrike_mcp.py:88]() |
| **TOOL_SUCCESS** | Bold Green | [hexstrike_mcp.py:89]() |
| **TOOL_FAILED** | Bold Red | [hexstrike_mcp.py:90]() |
| **TOOL_TIMEOUT** | Bold Orange | [hexstrike_mcp.py:91]() |
| **TOOL_RECOVERY**| Bold Purple | [hexstrike_mcp.py:92]() |

**Sources:** [hexstrike_mcp.py:31-93]()

---

# Page: AI Agent Interface

# AI Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike-ai-mcp.json](hexstrike-ai-mcp.json)
- [hexstrike_mcp.py](hexstrike_mcp.py)

</details>



This document explains the AI Agent Interface layer of HexStrike, which serves as the bridge between external AI agents (Claude Desktop, GPT, VS Code Copilot) and the HexStrike security automation server. This interface uses the FastMCP (Model Context Protocol) to expose 150+ security tools as callable functions that AI agents can intelligently orchestrate for cybersecurity workflows.

For information about the underlying server architecture, see [HexStrike Server](). For details about individual security tools, see [Security Tool Arsenal]().

## FastMCP Protocol Integration

The AI Agent Interface is built on the FastMCP framework, which provides seamless communication between AI agents and the HexStrike server. The `hexstrike_mcp.py` file implements the complete MCP client that exposes security capabilities as tool functions.

```mermaid
graph TB
    subgraph "External AI Agents"
        Claude["`Claude Desktop`"]
        GPT["`GPT/OpenAI`"]
        Copilot["`VS Code Copilot`"]
    end
    
    subgraph "FastMCP Interface Layer"
        MCPServer["`FastMCP('hexstrike-ai-mcp')`"]
        ClientClass["`HexStrikeClient`"]
        ToolDecorators["`@mcp.tool() Functions`"]
    end
    
    subgraph "Communication Methods"
        SafePost["`HexStrikeClient.safe_post()`"]
        SafeGet["`HexStrikeClient.safe_get()`"]
        ExecuteCommand["`HexStrikeClient.execute_command()`"]
    end
    
    subgraph "HexStrike Server"
        FlaskAPI["`Flask API Server`"]
        APIEndpoints["`/api/tools/* endpoints`"]
        IntelligenceAPI["`/api/intelligence/*`"]
    end
    
    Claude --> MCPServer
    GPT --> MCPServer
    Copilot --> MCPServer
    
    MCPServer --> ToolDecorators
    ToolDecorators --> ClientClass
    
    ClientClass --> SafePost
    ClientClass --> SafeGet
    ClientClass --> ExecuteCommand
    
    SafePost --> APIEndpoints
    SafeGet --> APIEndpoints
    ExecuteCommand --> FlaskAPI
    APIEndpoints --> IntelligenceAPI
```

Sources: [hexstrike_mcp.py:29](), [hexstrike_mcp.py:147-150](), [hexstrike_mcp.py:267-277]()

The `HexStrikeClient` class handles all communication with the HexStrike server, including connection management, request routing, and error handling. The client establishes connection with retry logic and health checking [hexstrike_mcp.py:162-185]().

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `HexStrikeClient` | Server communication | `safe_post()`, `safe_get()`, `execute_command()` |
| `FastMCP` | MCP protocol handler | Tool registration and routing |
| `@mcp.tool()` decorators | Function exposure | Makes Python functions callable by AI agents |

## Tool Decorator System

The core of the AI Agent Interface is the `@mcp.tool()` decorator system that transforms Python functions into AI-callable security tools. Each decorated function represents a specific security capability.

```mermaid
graph TD
    subgraph "Tool Decorator Architecture"
        MCPDecorator["`@mcp.tool()`"]
        ToolFunction["`Security Tool Function`"]
        ParameterValidation["`Parameter Processing`"]
        ServerCall["`HexStrikeClient.safe_post()`"]
        ResponseHandling["`Response Processing`"]
        EnhancedLogging["`ColoredFormatter Logging`"]
    end
    
    subgraph "Example Tool Functions"
        NmapScan["`nmap_scan()`"]
        GobusterScan["`gobuster_scan()`"]
        NucleiScan["`nuclei_scan()`"]
        IntelligentScan["`intelligent_smart_scan()`"]
    end
    
    subgraph "Server Endpoints"
        NmapAPI["`/api/tools/nmap`"]
        GobusterAPI["`/api/tools/gobuster`"]
        NucleiAPI["`/api/tools/nuclei`"]
        IntelligenceAPI["`/api/intelligence/smart-scan`"]
    end
    
    MCPDecorator --> ToolFunction
    ToolFunction --> ParameterValidation
    ParameterValidation --> ServerCall
    ServerCall --> ResponseHandling
    ResponseHandling --> EnhancedLogging
    
    NmapScan --> NmapAPI
    GobusterScan --> GobusterAPI
    NucleiScan --> NucleiAPI
    IntelligentScan --> IntelligenceAPI
```

Sources: [hexstrike_mcp.py:283-325](), [hexstrike_mcp.py:326-369](), [hexstrike_mcp.py:370-416]()

Each tool function follows a consistent pattern:

1. **Parameter Definition**: Type-annotated parameters with descriptions.
2. **Data Packaging**: Convert parameters to server request format.
3. **Server Communication**: Use `safe_post()` or `safe_get()` methods [hexstrike_mcp.py:192-244]().
4. **Enhanced Logging**: Colored status messages with emojis via `ColoredFormatter` [hexstrike_mcp.py:97-122]().
5. **Error Handling**: Recovery information and alternative tool suggestions [hexstrike_mcp.py:313-324]().

## AI Agent Communication Flow

The communication between AI agents and security tools follows a structured request-response pattern with enhanced error handling and recovery mechanisms.

```mermaid
sequenceDiagram
    participant AIAgent as "AI Agent (Claude/GPT)"
    participant MCPTool as "@mcp.tool() Function"
    participant HexClient as "HexStrikeClient"
    participant Server as "HexStrike Server"
    participant Logger as "ColoredFormatter"
    
    Note over AIAgent,Logger: Enhanced Tool Execution Flow
    
    AIAgent->>MCPTool: Call security function with parameters
    MCPTool->>Logger: Log tool initiation with colored emoji
    MCPTool->>MCPTool: Validate and package parameters
    MCPTool->>HexClient: safe_post(endpoint, data)
    
    HexClient->>HexClient: Add use_recovery=True
    HexClient->>Server: HTTP POST /api/tools/{tool}
    
    Server->>Server: Execute security tool
    Server->>Server: Apply error recovery if needed
    Server-->>HexClient: JSON response + recovery_info
    
    HexClient-->>MCPTool: Processed response
    
    alt Tool Success
        MCPTool->>Logger: Success message with green checkmark
        MCPTool->>Logger: Recovery info if applied
    else Tool Failure
        MCPTool->>Logger: Error message with red X
        MCPTool->>Logger: Alternative tool suggestion
        MCPTool->>Logger: Human escalation warning
    end
    
    MCPTool-->>AIAgent: Enhanced response with telemetry
```

Sources: [hexstrike_mcp.py:192-244](), [hexstrike_mcp.py:283-325](), [hexstrike_mcp.py:97-138]()

The enhanced logging system provides real-time feedback with color-coded status messages and emojis, making it easy for users to track tool execution progress and results.

## Tool Categories and Organization

The AI Agent Interface organizes 150+ security tools into logical categories, each with specialized functions and optimized parameters.

| Category | Tool Count | Key Functions | Purpose |
|----------|------------|---------------|---------|
| Network Scanning | 25+ | `nmap_scan()`, `rustscan_fast_scan()`, `masscan_high_speed()` | Port scanning and discovery |
| Web Application | 40+ | `gobuster_scan()`, `nuclei_scan()`, `sqlmap_scan()` | Web vulnerability testing |
| Cloud Security | 20+ | `prowler_scan()`, `trivy_scan()`, `kube_hunter_scan()` | Cloud and container security |
| Binary Analysis | 25+ | `ghidra_analysis()`, `radare2_analyze()`, `binwalk_analyze()` | Reverse engineering |
| AI Intelligence | 12+ | `intelligent_smart_scan()`, `ai_generate_payload()` | AI-powered analysis |

```mermaid
graph LR
    subgraph "Core Network Tools"
        nmap_scan["`nmap_scan()`"]
        rustscan["`rustscan_fast_scan()`"]
        masscan["`masscan_high_speed()`"]
        autorecon["`autorecon_comprehensive()`"]
    end
    
    subgraph "Web Security Tools"
        gobuster["`gobuster_scan()`"]
        nuclei["`nuclei_scan()`"]
        sqlmap["`sqlmap_scan()`"]
        dalfox["`dalfox_xss_scan()`"]
    end
    
    subgraph "AI Intelligence Tools"
        smart_scan["`intelligent_smart_scan()`"]
        analyze_target["`analyze_target_intelligence()`"]
        select_tools["`select_optimal_tools_ai()`"]
        attack_chain["`create_attack_chain_ai()`"]
    end
    
    subgraph "Server API Endpoints"
        tools_api["`/api/tools/*`"]
        intel_api["`/api/intelligence/*`"]
        ai_api["`/api/ai/*`"]
    end
    
    nmap_scan --> tools_api
    gobuster --> tools_api
    nuclei --> tools_api
    
    smart_scan --> intel_api
    analyze_target --> intel_api
    select_tools --> intel_api
    
    attack_chain --> ai_api
```

Sources: [hexstrike_mcp.py:280-416](), [hexstrike_mcp.py:4593-4767]()

## Visual Engine and Output Styling

The `HexStrikeColors` class provides a consistent reddish hacker theme for all MCP client output, matching the server's `ModernVisualEngine` [hexstrike_mcp.py:31-32]().

### Color Palette Highlights
*   **Status Colors**: Success (Green), Warning (Orange), Error (Bright Red), Critical (White on Red) [hexstrike_mcp.py:72-76]().
*   **Vulnerability Severity**: Visual indicators for Critical, High, Medium, and Low vulnerabilities [hexstrike_mcp.py:80-85]().
*   **Tool Lifecycle**: Blinking green for running tools, bold red for failed ones [hexstrike_mcp.py:87-92]().

### Intelligent Error Recovery
Each tool function includes logic to handle telemetry from the server regarding autonomous recovery attempts:

```python
# Recovery telemetry processing example
if result.get("recovery_info", {}).get("recovery_applied"):
    recovery_info = result["recovery_info"]
    attempts = recovery_info.get("attempts_made", 1)
    logger.info(f"{HexStrikeColors.HIGHLIGHT_YELLOW} Recovery applied: {attempts} attempts made {HexStrikeColors.RESET}")
```

Sources: [hexstrike_mcp.py:313-324](), [hexstrike_mcp.py:355-367]()

## Configuration and Setup

The MCP server is configured via a JSON file that specifies the command and environment for the AI client to launch the interface.

### hexstrike-ai-mcp.json Configuration
The configuration defines the `hexstrike-ai` server, its connection arguments, and a default timeout of 300 seconds [hexstrike-ai-mcp.json:1-15]().

```json
{
  "mcpServers": {
    "hexstrike-ai": {
      "command": "python3",
      "args": [
        "/path/hexstrike_mcp.py",
        "--server",
        "http://IPADDRESS:8888"
      ],
      "timeout": 300
    }
  }
}
```

Sources: [hexstrike-ai-mcp.json:1-15](), [hexstrike_mcp.py:143-145]()

---

# Page: Security Tool Arsenal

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

# Page: Network and Reconnaissance Tools

# Network and Reconnaissance Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike_mcp.py](hexstrike_mcp.py)

</details>



This document covers the network and reconnaissance capabilities within HexStrike AI, focusing on the 25+ specialized tools for network scanning, service discovery, and target enumeration. These tools form the foundation layer for security assessments and are integrated through the MCP (Model Context Protocol) interface to provide AI agents with comprehensive network intelligence gathering capabilities.

For web application security tools, see [5.2](). For OSINT and intelligence gathering beyond network reconnaissance, see [5.5]().

## Architecture Overview

The network and reconnaissance tools are integrated into HexStrike AI through a multi-layered architecture that provides intelligent tool selection, parameter optimization, and result correlation.

### System Mapping: Natural Language to Code Entities

The following diagram bridges the abstract reconnaissance concepts to the concrete Python classes and functions defined in the codebase.

```mermaid
graph TB
    subgraph "AI Agent Layer [hexstrike_mcp.py]"
        AI["AI Agent (Claude/GPT)"]
    end
    
    subgraph "MCP Protocol Layer [hexstrike_mcp.py]"
        MCP["FastMCP Server Instance"]
        ToolRegistry["@mcp.tool Decorated Functions"]
    end
    
    subgraph "HexStrike Client Layer [hexstrike_mcp.py]"
        Client["class HexStrikeClient"]
        SafePost["HexStrikeClient.safe_post()"]
        SafeGet["HexStrikeClient.safe_get()"]
    end
    
    subgraph "Network Tool Implementation [hexstrike_mcp.py]"
        Nmap["nmap_scan()"]
        Rustscan["rustscan_fast_scan()"]
        Masscan["masscan_high_speed()"]
        Amass["amass_scan()"]
        Subfinder["subfinder_scan()"]
        AutoRecon["autorecon_comprehensive()"]
        NetExec["netexec_scan()"]
        Responder["responder_credential_harvest()"]
    end
    
    AI --> MCP
    MCP --> ToolRegistry
    ToolRegistry --> Client
    Client --> SafePost
    Client --> SafeGet
    
    SafePost --> Nmap
    SafePost --> Rustscan
    SafePost --> Masscan
    SafePost --> Amass
    SafePost --> Subfinder
    SafePost --> AutoRecon
    SafePost --> NetExec
    SafePost --> Responder
```

Sources: [hexstrike_mcp.py:29-30](), [hexstrike_mcp.py:147-191](), [hexstrike_mcp.py:277-278](), [README.md:81-87]()

## MCP Tool Integration Flow

The following diagram shows how network reconnaissance tools are executed through the MCP protocol, demonstrating the complete flow from AI agent request to tool execution and result processing.

```mermaid
sequenceDiagram
    participant AI as "AI Agent (Claude/Copilot)"
    participant MCP as "FastMCP Server"
    participant Client as "HexStrikeClient"
    participant Server as "HexStrike API Server (Flask)"
    participant Tool as "Network Tool (nmap/rustscan)"
    
    AI->>MCP: Call nmap_scan(target='10.0.0.1')
    MCP->>Client: Execute method via tool decorator
    
    Note over Client: "Enhanced logging with HexStrikeColors"
    Client->>Client: logger.info("🔍 Initiating Nmap scan")
    
    Client->>Server: POST /api/tools/nmap
    Note over Client,Server: "safe_post() handles retries & timeouts"
    
    Server->>Tool: Subprocess execution of tool binary
    Tool-->>Server: STDOUT / STDERR / Exit Code
    
    Server-->>Client: JSON response with 'output' & 'status'
    
    alt Success Path
        Client->>Client: logger.info("✅ Scan completed")
    else Error Path  
        Client->>Client: logger.error("❌ Scan failed")
        Note over Client: "Check human_escalation flag"
    end
    
    Client-->>MCP: Return dict to AI Agent
    MCP-->>AI: Formatted text/JSON results
```

Sources: [hexstrike_mcp.py:284-324](), [hexstrike_mcp.py:192-243](), [hexstrike_mcp.py:303-323](), [hexstrike_mcp.py:1482-1522]()

## Core Port Scanning Tools

### Nmap Integration
The `nmap_scan()` function provides advanced port scanning capabilities with enhanced error handling and recovery mechanisms. It is decorated with `@mcp.tool()` to allow AI agents to invoke it directly.

| Function | File Reference | Key Features |
|----------|--------------|--------------|
| `nmap_scan()` | [hexstrike_mcp.py:284-324]() | Basic & Service scanning, real-time logging |
| `nmap_advanced_scan()` | [hexstrike_mcp.py:1482-1522]() | NSE scripts, OS detection, timing templates |

**Implementation Detail:**
The function uses `HexStrikeColors` to provide visual feedback in the terminal while the AI agent waits for the scan to complete. It specifically checks for `recovery_info` in the server response to alert the user if the AI system had to automatically adjust parameters to bypass filters. [hexstrike_mcp.py:314-318]()

### High-Speed Scanning Tools
For large-scale network discovery, HexStrike AI provides ultra-fast scanning capabilities that are often used as a precursor to detailed Nmap scans.

*   **Rustscan Integration**: `rustscan_fast_scan()` [hexstrike_mcp.py:1408-1441](). This tool is preferred by the AI for rapid port discovery before running Nmap scripts.
*   **Masscan Integration**: `masscan_high_speed()` [hexstrike_mcp.py:1444-1479](). Optimized for scanning entire subnets at high rates.

Sources: [hexstrike_mcp.py:1408-1479](), [README.md:156-157]()

## DNS and Subdomain Discovery Tools

HexStrike provides a suite of tools for mapping target attack surfaces via DNS enumeration.

| Tool | MCP Function | Purpose |
|------|--------------|---------|
| **Amass** | `amass_scan()` | Active/Passive subdomain discovery and mapping. [hexstrike_mcp.py:3594-3617]() |
| **Subfinder** | `subfinder_scan()` | Fast passive subdomain discovery via APIs. [hexstrike_mcp.py:3620-3645]() |
| **Fierce** | `fierce_scan()` | DNS reconnaissance and zone transfer attempts. [hexstrike_mcp.py:1288-1311]() |
| **DNSEnum** | `dnsenum_scan()` | Multi-threaded DNS enumeration and brute forcing. [hexstrike_mcp.py:1346-1371]() |

Sources: [hexstrike_mcp.py:1288-1371](), [hexstrike_mcp.py:3594-3645]()

## Service Enumeration and Network Discovery

### SMB and Network Service Tools
The platform provides comprehensive SMB enumeration and network service discovery capabilities, mapping directly to specific API endpoints.

```mermaid
graph LR
    subgraph "Discovery Tools"
        ARP["arp_scan_discovery()"]
        NBT["nbtscan_netbios()"]
        RPC["rpcclient_enumeration()"]
    end
    
    subgraph "SMB/AD Enumeration" 
        Enum4["enum4linux_ng_advanced()"]
        SMBMap["smbmap_scan()"]
        NetExec["netexec_scan()"]
    end
    
    ARP -->|/api/tools/arp-scan| Server
    NBT -->|/api/tools/nbtscan| Server
    RPC -->|/api/tools/rpcclient| Server
    Enum4 -->|/api/tools/enum4linux-ng| Server
    SMBMap -->|/api/tools/smbmap| Server
    NetExec -->|/api/tools/netexec| Server
```

Sources: [hexstrike_mcp.py:1666-1696](), [hexstrike_mcp.py:1637-1663](), [hexstrike_mcp.py:1603-1634](), [hexstrike_mcp.py:1562-1600](), [hexstrike_mcp.py:1374-1401](), [hexstrike_mcp.py:1254-1285]()

### NetExec (CrackMapExec) Integration
The `netexec_scan()` function [hexstrike_mcp.py:1254-1285]() is a versatile tool used by AI agents for lateral movement and credential testing across SMB, SSH, WinRM, and LDAP. It supports module execution and pass-the-hash attacks.

## Advanced Reconnaissance Frameworks

### AutoRecon Comprehensive Scanning
The `autorecon_comprehensive()` [hexstrike_mcp.py:1525-1559]() and `autorecon_scan()` [hexstrike_mcp.py:3648-3783]() functions provide fully automated reconnaissance. 

**Key Configuration Parameters:**
*   `port_scans`: Defines the depth of initial scanning (e.g., `top-100-ports`).
*   `service_scans`: Determines which service-specific tools (like `gobuster` or `enum4linux`) are triggered upon port discovery.
*   `max_scans`: Limits concurrent tool execution to prevent resource exhaustion. [hexstrike_mcp.py:3698]()

Sources: [hexstrike_mcp.py:1525-1559](), [hexstrike_mcp.py:3648-3783]()

## Error Handling and Recovery

All network reconnaissance tools implement a standardized error management system using `HexStrikeColors` [hexstrike_mcp.py:31-95]() and structured response parsing.

*   **Recovery Info**: If a scan fails (e.g., due to a firewall), the `HexStrikeClient` checks if `recovery_applied` is true in the response. It then logs the number of `attempts_made` to the console. [hexstrike_mcp.py:314-318]()
*   **Human Escalation**: If the AI determines a tool requires manual intervention (e.g., complex CAPTCHA or physical token), it sets the `human_escalation` flag, which triggers a `CRITICAL` alert in the MCP client. [hexstrike_mcp.py:356-358]()
*   **Alternative Tools**: The system can suggest alternative tools (e.g., suggesting `rustscan` if `nmap` is too slow). [hexstrike_mcp.py:365-367]()

Sources: [hexstrike_mcp.py:31-95](), [hexstrike_mcp.py:314-367]()

---

# Page: Web Application Security Tools

# Web Application Security Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the comprehensive web application security testing capabilities integrated into the HexStrike AI platform. The system provides 40+ specialized web security tools accessible through AI agents via the MCP protocol, enabling automated vulnerability discovery, parameter enumeration, content discovery, and exploitation testing.

For network reconnaissance tools, see [Network and Reconnaissance Tools](#5.1). For binary analysis capabilities, see [Binary Analysis and Reverse Engineering](#5.3).

## Overview and Architecture

HexStrike's web application security arsenal encompasses directory enumeration, vulnerability scanning, parameter discovery, XSS testing, SQL injection analysis, and advanced web crawling capabilities. All tools are integrated through the FastMCP protocol and can be orchestrated by AI agents for intelligent, contextual security testing.

### Web Security Tool Integration Architecture

```mermaid
graph TB
    subgraph "AI Agent Layer"
        AI["AI Agent (Claude/GPT)"]
    end
    
    subgraph "MCP Protocol Layer"
        FastMCP["FastMCP Server"]
        MCPTools["@mcp.tool decorators"]
    end
    
    subgraph "HexStrike Client Layer"
        HexStrikeClient["HexStrikeClient class"]
        SafePost["safe_post() method"]
        SafeGet["safe_get() method"]
    end
    
    subgraph "Web Security Tools"
        gobuster_scan["gobuster_scan()"]
        nuclei_scan["nuclei_scan()"]
        sqlmap_scan["sqlmap_scan()"]
        nikto_scan["nikto_scan()"]
        feroxbuster_scan["feroxbuster_scan()"]
        dirsearch_scan["dirsearch_scan()"]
        katana_crawl["katana_crawl()"]
        httpx_probe["httpx_probe()"]
        dalfox_xss_scan["dalfox_xss_scan()"]
        arjun_parameter_discovery["arjun_parameter_discovery()"]
    end
    
    subgraph "API Endpoints"
        APITools["/api/tools/gobuster<br/>/api/tools/nuclei<br/>/api/tools/sqlmap<br/>/api/tools/nikto<br/>/api/tools/feroxbuster"]
    end
    
    AI --> FastMCP
    FastMCP --> MCPTools
    MCPTools --> HexStrikeClient
    HexStrikeClient --> SafePost
    HexStrikeClient --> SafeGet
    SafePost --> gobuster_scan
    SafePost --> nuclei_scan
    SafePost --> sqlmap_scan
    SafePost --> nikto_scan
    SafePost --> feroxbuster_scan
    SafePost --> dirsearch_scan
    SafePost --> katana_crawl
    SafePost --> httpx_probe
    SafePost --> dalfox_xss_scan
    SafePost --> arjun_parameter_discovery
    
    gobuster_scan --> APITools
    nuclei_scan --> APITools
    sqlmap_scan --> APITools
    nikto_scan --> APITools
    feroxbuster_scan --> APITools
```

Sources: [hexstrike_mcp.py:29-30](), [hexstrike_mcp.py:147-150](), [hexstrike_mcp.py:326-368](), [hexstrike_mcp.py:370-415]()

## Content Discovery Tools

### Directory and File Enumeration

| Tool Function | Purpose | Key Parameters | API Endpoint |
|---------------|---------|----------------|--------------|
| `gobuster_scan()` | Directory/DNS/VHost enumeration | `url`, `mode`, `wordlist` | `/api/tools/gobuster` |
| `feroxbuster_scan()` | Recursive content discovery | `url`, `wordlist`, `threads` | `/api/tools/feroxbuster` |
| `dirsearch_scan()` | Advanced directory discovery | `url`, `extensions`, `recursive` | `/api/tools/dirsearch` |
| `dirb_scan()` | Traditional directory brute forcing | `url`, `wordlist` | `/api/tools/dirb` |
| `ffuf_scan()` | Fast web fuzzing | `url`, `mode`, `match_codes` | `/api/tools/ffuf` |

The content discovery tools leverage intelligent wordlist selection and support multiple scanning modes. The `gobuster_scan()` function supports directory (`dir`), DNS (`dns`), fuzzing (`fuzz`), and virtual host (`vhost`) modes through its `mode` parameter.

### Web Crawling and Endpoint Discovery

```mermaid
graph LR
    subgraph "Crawling Workflow"
        katana_crawl["katana_crawl()"]
        hakrawler_crawl["hakrawler_crawl()"]
        gau_discovery["gau_discovery()"]
        waybackurls_discovery["waybackurls_discovery()"]
    end
    
    subgraph "Data Processing"
        anew_data_processing["anew_data_processing()"]
        uro_url_filtering["uro_url_filtering()"]
        qsreplace_parameter_replacement["qsreplace_parameter_replacement()"]
    end
    
    subgraph "Parameter Discovery"
        arjun_parameter_discovery["arjun_parameter_discovery()"]
        paramspider_mining["paramspider_mining()"]
        x8_parameter_discovery["x8_parameter_discovery()"]
    end
    
    katana_crawl --> anew_data_processing
    hakrawler_crawl --> uro_url_filtering
    gau_discovery --> qsreplace_parameter_replacement
    waybackurls_discovery --> arjun_parameter_discovery
    anew_data_processing --> paramspider_mining
    uro_url_filtering --> x8_parameter_discovery
```

Sources: [hexstrike_mcp.py:2408-2440](), [hexstrike_mcp.py:3350-3389](), [hexstrike_mcp.py:2442-2472](), [requirements.txt:52-55]()

## Vulnerability Scanning Tools

### Core Vulnerability Scanners

The `nuclei_scan()` function provides comprehensive vulnerability detection with 4000+ templates. It supports severity filtering through the `severity` parameter (`critical`, `high`, `medium`, `low`, `info`) and tag-based filtering via the `tags` parameter for targeted scanning.

```mermaid
graph TB
    subgraph "Vulnerability Detection Pipeline"
        nuclei_scan["nuclei_scan()"]
        nikto_scan["nikto_scan()"]
        jaeles_vulnerability_scan["jaeles_vulnerability_scan()"]
    end
    
    subgraph "Specialized Scanners"
        sqlmap_scan["sqlmap_scan()"]
        dalfox_xss_scan["dalfox_xss_scan()"]
        wpscan_analyze["wpscan_analyze()"]
    end
    
    subgraph "Security Analysis"
        wafw00f_scan["wafw00f_scan()"]
        httpx_probe["httpx_probe()"]
    end
    
    subgraph "Enhanced Recovery"
        use_recovery["use_recovery: True"]
        recovery_info["recovery_info response"]
        alternative_tool_suggested["alternative_tool_suggested"]
    end
    
    nuclei_scan --> use_recovery
    nikto_scan --> recovery_info
    jaeles_vulnerability_scan --> alternative_tool_suggested
    sqlmap_scan --> use_recovery
    dalfox_xss_scan --> recovery_info
```

Sources: [hexstrike_mcp.py:370-415](), [hexstrike_mcp.py:1026-1048](), [hexstrike_mcp.py:2605-2637](), [requirements.txt:52-55]()

### SQL Injection and XSS Testing

The `sqlmap_scan()` function performs automated SQL injection testing with tamper scripts and supports both GET and POST data testing. The `dalfox_xss_scan()` function provides advanced XSS detection with DOM mining capabilities through the `mining_dom` parameter and blind XSS testing via the `blind` parameter.

| Scanner | Function Name | Specialization | Key Features |
|---------|---------------|----------------|--------------|
| SQLMap | `sqlmap_scan()` | SQL injection | POST data testing, tamper scripts |
| Dalfox | `dalfox_xss_scan()` | XSS vulnerabilities | DOM analysis, blind XSS |
| WPScan | `wpscan_analyze()` | WordPress security | Plugin/theme enumeration |
| Jaeles | `jaeles_vulnerability_scan()` | Custom signatures | Advanced pattern matching |

Sources: [hexstrike_mcp.py:1050-1074](), [hexstrike_mcp.py:2639-2673](), [hexstrike_mcp.py:1175-1197]()

## Browser Automation and Scraping

HexStrike integrates `selenium` and `beautifulsoup4` for advanced web automation and dynamic content analysis. The Browser Agent sub-system requires Chrome/Chromium and ChromeDriver.

| Dependency | Purpose | Implementation Detail |
|------------|---------|-----------------------|
| `selenium` | Browser Automation | Dynamic site interaction and rendering |
| `beautifulsoup4` | HTML Parsing | DOM traversal and data extraction |
| `webdriver-manager` | Driver Management | Automatic ChromeDriver provisioning |

Sources: [requirements.txt:18-22](), [requirements.txt:82-82]()

## Parameter Discovery and Analysis

### HTTP Parameter Enumeration

The parameter discovery toolkit provides multiple approaches to uncovering hidden parameters and endpoints:

```mermaid
graph LR
    subgraph "Parameter Discovery Methods"
        arjun_parameter_discovery["arjun_parameter_discovery()"]
        paramspider_mining["paramspider_mining()"]
        x8_parameter_discovery["x8_parameter_discovery()"]
    end
    
    subgraph "Configuration Options"
        arjun_method["method: GET/POST"]
        arjun_wordlist["wordlist parameter"]
        arjun_stable["stable: bool"]
        paramspider_level["level: int depth"]
        paramspider_exclude["exclude: file extensions"]
        x8_body["body: request data"]
        x8_headers["headers: custom headers"]
    end
    
    arjun_parameter_discovery --> arjun_method
    arjun_parameter_discovery --> arjun_wordlist
    arjun_parameter_discovery --> arjun_stable
    paramspider_mining --> paramspider_level
    paramspider_mining --> paramspider_exclude
    x8_parameter_discovery --> x8_body
    x8_parameter_discovery --> x8_headers
```

Sources: [hexstrike_mcp.py:2503-2537](), [hexstrike_mcp.py:2539-2569](), [hexstrike_mcp.py:2571-2603]()

## AI-Enhanced Security Features

### Intelligent Payload Generation

The platform includes AI-powered payload generation capabilities through specialized functions:

- `ai_generate_payload()`: Creates contextual payloads for XSS, SQLi, LFI, RCE, SSTI, and XXE attacks.
- `ai_test_payload()`: Tests generated payloads with vulnerability assessment.
- `ai_generate_attack_suite()`: Comprehensive attack suite generation.

### API Security Testing

```mermaid
graph TB
    subgraph "API Testing Suite"
        api_fuzzer["api_fuzzer()"]
        graphql_scanner["graphql_scanner()"]
        jwt_analyzer["jwt_analyzer()"]
        api_schema_analyzer["api_schema_analyzer()"]
    end
    
    subgraph "Comprehensive Audit"
        comprehensive_api_audit["comprehensive_api_audit()"]
    end
    
    subgraph "Test Parameters"
        base_url["base_url parameter"]
        endpoints["endpoints parameter"]
        methods["methods: GET,POST,PUT,DELETE"]
        introspection["introspection: bool"]
        query_depth["query_depth: int"]
        jwt_token["jwt_token parameter"]
    end
    
    api_fuzzer --> comprehensive_api_audit
    graphql_scanner --> comprehensive_api_audit
    jwt_analyzer --> comprehensive_api_audit
    api_schema_analyzer --> comprehensive_api_audit
    
    api_fuzzer --> base_url
    api_fuzzer --> endpoints
    api_fuzzer --> methods
    graphql_scanner --> introspection
    graphql_scanner --> query_depth
    jwt_analyzer --> jwt_token
```

Sources: [hexstrike_mcp.py:2940-2974](), [hexstrike_mcp.py:2976-3016](), [hexstrike_mcp.py:3018-3055]()

## Enhanced Error Handling and Recovery

### Intelligent Recovery System

Web application security tools implement advanced error handling through the recovery system:

- **Recovery Applied**: Tools automatically retry with different parameters when initial scans fail.
- **Alternative Tool Suggestion**: System suggests alternative tools when primary tools encounter issues.
- **Human Escalation**: Critical failures trigger human escalation flags.

The recovery system is enabled by default through the `use_recovery: True` parameter in tool data payloads, with recovery information returned in the `recovery_info` response field containing `attempts_made` and `recovery_applied` status.

### Enhanced Logging and Telemetry

All web security tools implement consistent logging through the `HexStrikeColors` class and `ColoredFormatter`:

```python
# Color-coded logging examples from the codebase
logger.info(f"{HexStrikeColors.FIRE_RED}🔍 Initiating Nuclei scan: {target}{HexStrikeColors.RESET}")
logger.warning(f"{HexStrikeColors.CRITICAL} CRITICAL vulnerabilities detected! {HexStrikeColors.RESET}")
```

Sources: [hexstrike_mcp.py:31-96](), [hexstrike_mcp.py:97-122](), [hexstrike_mcp.py:303-323](), [hexstrike_mcp.py:401-405]()

## Tool Categories and Specializations

### Web Application Frameworks

| Framework | Tool Function | Specialization |
|-----------|---------------|----------------|
| WordPress | `wpscan_analyze()` | Plugin enumeration, theme scanning |
| Burp Suite | `burpsuite_scan()` | Comprehensive web testing |
| OWASP ZAP | `zap_scan()` | Baseline/full/API scanning |

### Protocol and Service Analysis

- **HTTP/HTTPS Testing**: `httpx_probe()` for fast probing and technology detection.
- **SSL/TLS Analysis**: Built-in SSL configuration testing.
- **WAF Detection**: `wafw00f_scan()` for web application firewall fingerprinting.

Sources: [hexstrike_mcp.py:1175-1197](), [hexstrike_mcp.py:3461-3495](), [hexstrike_mcp.py:3497-3533](), [hexstrike_mcp.py:2675-2714](), [hexstrike_mcp.py:3569-3591]()

---

# Page: Binary Analysis and Reverse Engineering

# Binary Analysis and Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [requirements.txt](requirements.txt)

</details>



This document covers HexStrike AI's comprehensive binary analysis and reverse engineering capabilities. It details the 25+ integrated tools for binary analysis, exploit development, memory forensics, and CTF challenges, along with their MCP function interfaces and automation workflows.

HexStrike AI integrates these capabilities into a unified AI-driven environment, utilizing `angr` for symbolic execution, `pwntools` for exploit development, and the `Volatility` framework for memory forensics.

## Binary Analysis Tool Architecture

HexStrike AI integrates 25+ industry-standard binary analysis tools through standardized MCP functions, enabling AI agents to perform sophisticated reverse engineering tasks autonomously. The system provides both basic analysis capabilities and advanced exploitation frameworks.

```mermaid
graph TB
    subgraph "AI Agent Interface"
        AI["AI Agent"]
        MCP["FastMCP Protocol"]
    end
    
    subgraph "Binary Analysis MCP Functions"
        BasicAnalysis["@mcp.tool() Basic Analysis"]
        AdvancedAnalysis["@mcp.tool() Advanced Analysis"] 
        ExploitDev["@mcp.tool() Exploit Development"]
        MemForensics["@mcp.tool() Memory Forensics"]
        CTFTools["@mcp.tool() CTF Tools"]
    end
    
    subgraph "Core Analysis Functions"
        gdb_analyze["gdb_analyze()"]
        radare2_analyze["radare2_analyze()"]
        binwalk_analyze["binwalk_analyze()"]
        ropgadget_search["ropgadget_search()"]
        checksec_analyze["checksec_analyze()"]
        strings_extract["strings_extract()"]
        objdump_analyze["objdump_analyze()"]
        xxd_hexdump["xxd_hexdump()"]
    end
    
    subgraph "Advanced Analysis Functions"
        ghidra_analysis["ghidra_analysis()"]
        angr_symbolic_execution["angr_symbolic_execution()"]
        ropper_gadget_search["ropper_gadget_search()"]
        gdb_peda_debug["gdb_peda_debug()"]
    end
    
    subgraph "Exploit Development Functions"
        pwntools_exploit["pwntools_exploit()"]
        one_gadget_search["one_gadget_search()"]
        libc_database_lookup["libc_database_lookup()"]
        pwninit_setup["pwninit_setup()"]
    end
    
    subgraph "Memory Forensics Functions"
        volatility_analyze["volatility_analyze()"]
        volatility3_analyze["volatility3_analyze()"]
    end
    
    subgraph "CTF & Forensics Functions"
        foremost_carving["foremost_carving()"]
        steghide_analysis["steghide_analysis()"]
        exiftool_extract["exiftool_extract()"]
        hashpump_attack["hashpump_attack()"]
    end
    
    AI --> MCP
    MCP --> BasicAnalysis
    MCP --> AdvancedAnalysis
    MCP --> ExploitDev
    MCP --> MemForensics
    MCP --> CTFTools
    
    BasicAnalysis --> gdb_analyze
    BasicAnalysis --> radare2_analyze
    BasicAnalysis --> binwalk_analyze
    BasicAnalysis --> ropgadget_search
    BasicAnalysis --> checksec_analyze
    BasicAnalysis --> strings_extract
    BasicAnalysis --> objdump_analyze
    BasicAnalysis --> xxd_hexdump
    
    AdvancedAnalysis --> ghidra_analysis
    AdvancedAnalysis --> angr_symbolic_execution
    AdvancedAnalysis --> ropper_gadget_search
    AdvancedAnalysis --> gdb_peda_debug
    
    ExploitDev --> pwntools_exploit
    ExploitDev --> one_gadget_search
    ExploitDev --> libc_database_lookup
    ExploitDev --> pwninit_setup
    
    MemForensics --> volatility_analyze
    MemForensics --> volatility3_analyze
    
    CTFTools --> foremost_carving
    CTFTools --> steghide_analysis
    CTFTools --> exiftool_extract
    CTFTools --> hashpump_attack
```

Sources: [requirements.txt:35-39](), [hexstrike_mcp.py:1800-2262](), [hexstrike_mcp.py:3201-3344]()

## Core Binary Analysis Functions

The basic binary analysis capabilities are exposed through standardized MCP functions that AI agents can invoke directly. Each function provides enhanced logging with `HexStrikeColors` for visual feedback during analysis.

### Basic Analysis Function Mapping

```mermaid
graph TB
    subgraph "HexStrikeClient API Endpoints"
        GDBEndpoint["POST /api/tools/gdb"]
        RadareEndpoint["POST /api/tools/radare2"]
        BinwalkEndpoint["POST /api/tools/binwalk"]
        RopgadgetEndpoint["POST /api/tools/ropgadget"]
        ChecksecEndpoint["POST /api/tools/checksec"]
        StringsEndpoint["POST /api/tools/strings"]
        ObjdumpEndpoint["POST /api/tools/objdump"]
        XxdEndpoint["POST /api/tools/xxd"]
    end
    
    subgraph "MCP Tool Functions"
        gdb_analyze["@mcp.tool() gdb_analyze()"]
        radare2_analyze["@mcp.tool() radare2_analyze()"]
        binwalk_analyze["@mcp.tool() binwalk_analyze()"]
        ropgadget_search["@mcp.tool() ropgadget_search()"]
        checksec_analyze["@mcp.tool() checksec_analyze()"]
        strings_extract["@mcp.tool() strings_extract()"]
        objdump_analyze["@mcp.tool() objdump_analyze()"]
        xxd_hexdump["@mcp.tool() xxd_hexdump()"]
    end
    
    subgraph "Analysis Output Types"
        DebugInfo["Debug Information"]
        DisassemblyCode["Disassembly Code"]
        FirmwareComponents["Firmware Components"] 
        RopGadgets["ROP/JOP Gadgets"]
        SecurityFeatures["Security Features"]
        StringData["String Data"]
        ObjectInfo["Object Information"]
        HexData["Hex Dump Data"]
    end
    
    gdb_analyze --> GDBEndpoint
    radare2_analyze --> RadareEndpoint
    binwalk_analyze --> BinwalkEndpoint
    ropgadget_search --> RopgadgetEndpoint
    checksec_analyze --> ChecksecEndpoint
    strings_extract --> StringsEndpoint
    objdump_analyze --> ObjdumpEndpoint
    xxd_hexdump --> XxdEndpoint
    
    GDBEndpoint --> DebugInfo
    RadareEndpoint --> DisassemblyCode
    BinwalkEndpoint --> FirmwareComponents
    RopgadgetEndpoint --> RopGadgets
    ChecksecEndpoint --> SecurityFeatures
    StringsEndpoint --> StringData
    ObjdumpEndpoint --> ObjectInfo
    XxdEndpoint --> HexData
```

### Core Function Parameters

| Function | Purpose | Key Parameters | Output Analysis |
|----------|---------|----------------|-----------------|
| `gdb_analyze` | GNU debugger analysis with scripting | `binary`, `commands`, `script_file` | Debug info, breakpoint analysis |
| `radare2_analyze` | Advanced reverse engineering framework | `binary`, `commands` | Disassembly, function analysis |
| `binwalk_analyze` | Firmware analysis and extraction | `file_path`, `extract` | File signatures, extracted components |
| `ropgadget_search` | ROP/JOP gadget discovery | `binary`, `gadget_type` | Exploitation gadgets, addresses |
| `checksec_analyze` | Binary security feature analysis | `binary` | ASLR, NX, PIE, Stack Canaries |
| `strings_extract` | Printable string extraction | `file_path`, `min_len` | Text strings, potential passwords |
| `objdump_analyze` | Object file disassembly | `binary`, `disassemble` | Assembly code, symbols |
| `xxd_hexdump` | Hex dump generation | `file_path`, `offset`, `length` | Raw binary data analysis |

Sources: [hexstrike_mcp.py:1800-1825](), [hexstrike_mcp.py:1828-1851](), [hexstrike_mcp.py:1854-1877](), [hexstrike_mcp.py:1880-1903](), [hexstrike_mcp.py:1906-1925](), [hexstrike_mcp.py:1956-1979](), [hexstrike_mcp.py:1982-2005](), [hexstrike_mcp.py:1928-1953]()

## Advanced Analysis and Exploit Development

HexStrike integrates sophisticated tools for advanced binary analysis and exploit development through enhanced MCP functions, providing comprehensive reverse engineering and exploitation capabilities.

### Advanced Analysis Workflow Architecture

```mermaid
graph TB
    subgraph "Advanced Analysis Pipeline"
        BinaryInput["Binary Target"]
        StaticPhase["Static Analysis Phase"]
        DynamicPhase["Dynamic Analysis Phase"]
        ExploitPhase["Exploit Development Phase"]
        TestPhase["Exploit Testing Phase"]
    end
    
    subgraph "Static Analysis Functions"
        ghidra_analysis["@mcp.tool() ghidra_analysis()"]
        angr_symbolic_execution["@mcp.tool() angr_symbolic_execution()"]
        ropper_gadget_search["@mcp.tool() ropper_gadget_search()"]
    end
    
    subgraph "Dynamic Analysis Functions"
        gdb_peda_debug["@mcp.tool() gdb_peda_debug()"]
        pwntools_exploit["@mcp.tool() pwntools_exploit()"]
    end
    
    subgraph "Exploit Development Functions"
        one_gadget_search["@mcp.tool() one_gadget_search()"]
        libc_database_lookup["@mcp.tool() libc_database_lookup()"]
        pwninit_setup["@mcp.tool() pwninit_setup()"]
    end
    
    subgraph "Server Endpoints"
        GhidraEndpoint["POST /api/tools/ghidra"]
        AngrEndpoint["POST /api/tools/angr"]
        RopperEndpoint["POST /api/tools/ropper"]
        PedaEndpoint["POST /api/tools/gdb-peda"]
        PwntoolsEndpoint["POST /api/tools/pwntools"]
        OneGadgetEndpoint["POST /api/tools/one-gadget"]
        LibcEndpoint["POST /api/tools/libc-database"]
        PwninitEndpoint["POST /api/tools/pwninit"]
    end
    
    BinaryInput --> StaticPhase
    StaticPhase --> DynamicPhase
    DynamicPhase --> ExploitPhase
    ExploitPhase --> TestPhase
    
    StaticPhase --> ghidra_analysis
    StaticPhase --> angr_symbolic_execution
    StaticPhase --> ropper_gadget_search
    
    DynamicPhase --> gdb_peda_debug
    DynamicPhase --> pwntools_exploit
    
    ExploitPhase --> one_gadget_search
    ExploitPhase --> libc_database_lookup
    ExploitPhase --> pwninit_setup
    
    ghidra_analysis --> GhidraEndpoint
    angr_symbolic_execution --> AngrEndpoint
    ropper_gadget_search --> RopperEndpoint
    gdb_peda_debug --> PedaEndpoint
    pwntools_exploit --> PwntoolsEndpoint
    one_gadget_search --> OneGadgetEndpoint
    libc_database_lookup --> LibcEndpoint
    pwninit_setup --> PwninitEndpoint
```

### Advanced Function Specifications

| Function | API Endpoint | Key Parameters | Analysis Capabilities |
|----------|-------------|----------------|----------------------|
| `ghidra_analysis` | `/api/tools/ghidra` | `binary`, `script_file` | Headless analysis, custom scripting |
| `angr_symbolic_execution` | `/api/tools/angr` | `binary`, `script_content` | Symbolic execution, path exploration |
| `ropper_gadget_search` | `/api/tools/ropper` | `binary`, `gadget_type` | Advanced ROP/JOP gadgets |
| `gdb_peda_debug` | `/api/tools/gdb-peda` | `binary`, `commands` | Enhanced debugging, exploitation assistance |
| `pwntools_exploit` | `/api/tools/pwntools` | `script_content`, `target_binary` | Local/remote exploitation, CTF automation |
| `one_gadget_search` | `/api/tools/one-gadget` | `libc_path` | One-shot RCE gadget discovery |
| `libc_database_lookup` | `/api/tools/libc-database` | `action`, `symbols` | Libc version identification, offset lookup |
| `pwninit_setup` | `/api/tools/pwninit` | `binary`, `libc` | CTF environment setup, template generation |

### Angr and Pwntools Integration
HexStrike utilizes `angr` for automated path finding and constraint solving [requirements.txt:38](). For exploitation, `pwntools` is used to construct payloads and manage remote connections [requirements.txt:37]().

Sources: [hexstrike_mcp.py:2012-2043](), [hexstrike_mcp.py:2046-2077](), [hexstrike_mcp.py:2166-2197](), [hexstrike_mcp.py:2200-2231](), [hexstrike_mcp.py:2135-2163](), [hexstrike_mcp.py:2080-2103](), [hexstrike_mcp.py:2106-2132](), [hexstrike_mcp.py:2234-2262](), [requirements.txt:35-40]()

## Memory Forensics Capabilities

HexStrike provides comprehensive memory forensics through both Volatility 2 and Volatility 3 framework integrations, supporting the full range of memory analysis plugins and profiles.

### Memory Forensics Function Architecture

```mermaid
graph TB
    subgraph "Memory Analysis Workflow"
        MemDump["Memory Dump File"]
        ProfileDetection["Profile Detection"]
        PluginExecution["Plugin Execution"]
        EvidenceExtraction["Evidence Extraction"]
    end
    
    subgraph "Volatility Functions"
        volatility_analyze["@mcp.tool() volatility_analyze()"]
        volatility3_analyze["@mcp.tool() volatility3_analyze()"]
    end
    
    subgraph "Server Endpoints"
        VolEndpoint["POST /api/tools/volatility"]
        Vol3Endpoint["POST /api/tools/volatility3"]
    end
    
    MemDump --> ProfileDetection
    ProfileDetection --> PluginExecution
    PluginExecution --> EvidenceExtraction
    
    PluginExecution --> volatility_analyze
    PluginExecution --> volatility3_analyze
    
    volatility_analyze --> VolEndpoint
    volatility3_analyze --> Vol3Endpoint
```

### Volatility Function Parameters

| Function | API Endpoint | Parameters | Plugin Support |
|----------|-------------|------------|----------------|
| `volatility_analyze` | `/api/tools/volatility` | `memory_file`, `plugin`, `profile` | Legacy Volatility 2 plugins |
| `volatility3_analyze` | `/api/tools/volatility3` | `memory_file`, `plugin` | Modern Volatility 3 plugins |

Sources: [hexstrike_mcp.py:1736-1761](), [hexstrike_mcp.py:3201-3226]()

## CTF and Forensics Tools

HexStrike includes specialized tools for Capture The Flag competitions and digital forensics investigations, providing automated analysis capabilities for various challenge types.

### CTF-Specific Function Parameters

| Function | API Endpoint | Key Parameters | Challenge Types |
|----------|-------------|----------------|-----------------|
| `foremost_carving` | `/api/tools/foremost` | `input_file`, `output_dir` | File recovery, forensics |
| `steghide_analysis` | `/api/tools/steghide` | `action`, `cover_file` | Steganography challenges |
| `exiftool_extract` | `/api/tools/exiftool` | `file_path`, `output_format` | Metadata analysis, OSINT |
| `hashpump_attack` | `/api/tools/hashpump` | `signature`, `data`, `key_length` | Hash length extension attacks |

Sources: [hexstrike_mcp.py:3229-3254](), [hexstrike_mcp.py:3257-3286](), [hexstrike_mcp.py:3289-3314](), [hexstrike_mcp.py:3317-3344]()

## Tool Integration and Error Handling

HexStrike implements sophisticated error handling and recovery mechanisms for binary analysis tools, with enhanced logging through the `HexStrikeColors` system.

### Enhanced Logging System

The logging system uses `HexStrikeColors` for consistent visual feedback across all binary analysis operations [hexstrike_mcp.py:31-93]():

- **`TOOL_RUNNING`**: Blinking green for active analysis [hexstrike_mcp.py:88]().
- **`TOOL_SUCCESS`**: Bold green for completed tasks [hexstrike_mcp.py:89]().
- **`TOOL_FAILED`**: Bold red for errors [hexstrike_mcp.py:90]().
- **`TOOL_RECOVERY`**: Bold purple for automatic recovery attempts [hexstrike_mcp.py:92]().

### HexStrikeClient Safe Operations

The `HexStrikeClient` class provides robust error handling through safe operation methods:

- **`safe_post()`**: Wraps POST requests with exception handling and timeout protection [hexstrike_mcp.py:346-368]().
- **`safe_get()`**: Wraps GET requests with connection error recovery [hexstrike_mcp.py:303-324]().
- **Connection Management**: Maintains session state with automatic reconnection [hexstrike_mcp.py:160-185]().
- **Request Timeouts**: Configurable timeouts via `DEFAULT_REQUEST_TIMEOUT = 300` [hexstrike_mcp.py:144]().

Sources: [hexstrike_mcp.py:31-96](), [hexstrike_mcp.py:147-243](), [hexstrike_mcp.py:303-324](), [hexstrike_mcp.py:346-368]()

---

# Page: Cloud and Container Security

# Cloud and Container Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike_mcp.py](hexstrike_mcp.py)

</details>



This document covers the cloud and container security testing capabilities within the HexStrike AI system. This section focuses on the specialized tools and MCP functions for assessing cloud infrastructure, container security, Infrastructure as Code (IaC) scanning, and Kubernetes security testing. For general web application security tools, see [Web Application Security Tools](#5.2). For network reconnaissance and scanning, see [Network and Reconnaissance Tools](#5.1).

## Cloud Security Assessment Tools

HexStrike AI provides comprehensive cloud security assessment through multiple specialized tools integrated as MCP functions. The system supports multi-cloud environments including AWS, Azure, GCP, and other cloud providers.

### Core Cloud Assessment Functions

The primary cloud assessment tools are implemented as MCP functions in the `hexstrike_mcp.py` client. These tools interface with the HexStrike server to execute audits and return structured findings to the AI agents.

```mermaid
graph TD
    AI_Agent["AI Agent (Claude/GPT/Copilot)"] -->|MCP Protocol| HexStrike_MCP["hexstrike_mcp.py"]
    
    subgraph "Cloud Security Toolset"
        Prowler["prowler_scan()"]
        Scout["scout_suite_assessment()"]  
        CloudMapper["cloudmapper_analysis()"]
        Pacu["pacu_exploitation()"]
    end

    HexStrike_MCP --> Prowler
    HexStrike_MCP --> Scout
    HexStrike_MCP --> CloudMapper
    HexStrike_MCP --> Pacu
    
    Prowler --> AWS_Azure_GCP["AWS/Azure/GCP APIs"]
    Scout --> MultiCloud_Audits["Multi-Cloud Audits"]
    CloudMapper --> Visual_Net["Network Visualization"]
    Pacu --> Exploit_Framework["Exploitation Framework"]

    style AI_Agent fill:#f9f,stroke:#333,stroke-width:2px
    style HexStrike_MCP fill:#fff,stroke:#333,stroke-width:4px
```

Sources: [hexstrike_mcp.py:422-453](), [README.md:172-176](), [README.md:84-84]()

### Prowler Integration

The `prowler_scan()` tool [hexstrike_mcp.py:422-453]() provides comprehensive cloud security assessment with configurable parameters. It is a key component for verifying compliance against CIS benchmarks and other security frameworks.

```python
@mcp.tool()
def prowler_scan(provider: str = "aws", profile: str = "default", region: str = "", 
                checks: str = "", output_dir: str = "/tmp/prowler_output", 
                output_format: str = "json", additional_args: str = "") -> Dict[str, Any]
```

Key configuration options include provider selection (`aws`, `azure`, `gcp`), credential profiles, specific regions, and custom check filtering. The function returns structured compliance reports with security findings categorized by severity.

Sources: [hexstrike_mcp.py:422-453](), [README.md:174-174]()

### Scout Suite Multi-Cloud Auditing

The `scout_suite_assessment()` tool [hexstrike_mcp.py:492-523]() enables comprehensive security auditing across multiple cloud providers:

```python
@mcp.tool() 
def scout_suite_assessment(provider: str = "aws", profile: str = "default",
                          report_dir: str = "/tmp/scout-suite", services: str = "",
                          exceptions: str = "", additional_args: str = "") -> Dict[str, Any]
```

Scout Suite supports AWS, Azure, GCP, Alibaba Cloud, and Oracle Cloud Infrastructure, providing detailed security posture analysis with customizable service filtering and exception handling.

Sources: [hexstrike_mcp.py:492-523](), [README.md:174-174]()

## Container Security Tools  

The system provides multiple layers of container security assessment including vulnerability scanning, runtime monitoring, and security benchmarking.

### Container Vulnerability Scanning

Container vulnerability assessment is handled through several specialized tools integrated into the `HexStrikeClient` workflow [hexstrike_mcp.py:147-240]():

- `trivy_scan()` - Comprehensive vulnerability scanner for containers and filesystems [hexstrike_mcp.py:456-485]().
- `clair_vulnerability_scan()` - Container vulnerability analysis with detailed CVE reporting [hexstrike_mcp.py:684-710]().

```mermaid
graph TD
    subgraph "Container Security Logic"
        Trivy["trivy_scan()"]
        Clair["clair_vulnerability_scan()"]
        Falco["falco_runtime_monitoring()"]
        KubeHunter["kube_hunter_scan()"]
    end
    
    Trivy --> ImageScan["Image Vulnerabilities"]
    Clair --> LayerAnalysis["Layer Analysis"]
    Falco --> RuntimeAlerts["System Call Monitoring"]
    KubeHunter --> K8sExploits["Cluster Exploitation"]

    ImageScan --> Results["JSON/Table Results"]
    LayerAnalysis --> Results
    RuntimeAlerts --> Results
    K8sExploits --> Results
```

Sources: [hexstrike_mcp.py:456-485](), [hexstrike_mcp.py:684-710](), [README.md:172-176]()

### Trivy Integration

The `trivy_scan()` function [hexstrike_mcp.py:456-485]() provides comprehensive vulnerability scanning with multiple scan types:

| Scan Type | Target | Output |
|-----------|--------|---------|
| `image` | Container images | CVE vulnerabilities, SBOM |
| `fs` | File systems | Dependency vulnerabilities |
| `repo` | Git repositories | Code vulnerabilities |
| `config` | Configuration files | Misconfigurations |

The function supports severity filtering (`UNKNOWN`, `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) and multiple output formats (`json`, `table`, `sarif`).

Sources: [hexstrike_mcp.py:456-485](), [README.md:174-174]()

## Infrastructure as Code (IaC) Security

HexStrike AI includes specialized tools for scanning Infrastructure as Code configurations before deployment, identifying security misconfigurations and compliance violations.

### IaC Security Scanning Functions

- `checkov_iac_scan()` - Infrastructure as code security scanning with policy enforcement [hexstrike_mcp.py:745-776]().
- `terrascan_iac_scan()` - Multi-framework IaC security analysis [hexstrike_mcp.py:779-810]().

Checkov supports multiple frameworks including Terraform, CloudFormation, Kubernetes, Helm, ARM templates, and Dockerfile analysis. It provides detailed security findings with remediation guidance.

Sources: [hexstrike_mcp.py:745-776](), [hexstrike_mcp.py:779-810]()

## Kubernetes Security Testing

Kubernetes security assessment is handled through specialized penetration testing and compliance checking tools.

### Kubernetes Security Functions

- `kube_hunter_scan()` - Kubernetes penetration testing with active and passive modes [hexstrike_mcp.py:587-620]().
- `kube_bench_cis()` - CIS Kubernetes benchmark compliance checking [hexstrike_mcp.py:623-651]().

### Kube-Hunter Integration

The `kube_hunter_scan()` tool [hexstrike_mcp.py:587-620]() supports both passive reconnaissance and active testing modes. Active mode can identify exploitable vulnerabilities but requires explicit authorization due to its potentially harmful nature.

```python
@mcp.tool()
def kube_hunter_scan(target: str = "", remote: str = "", cidr: str = "",
                    interface: str = "", active: bool = False, report: str = "json",
                    additional_args: str = "") -> Dict[str, Any]
```

Sources: [hexstrike_mcp.py:587-620](), [README.md:175-175]()

### CIS Kubernetes Benchmark

The `kube_bench_cis()` function [hexstrike_mcp.py:623-651]() implements CIS Kubernetes benchmark testing for different components of the cluster:

| Target Type | Component | Security Checks |
|-------------|-----------|-----------------|
| `master` | Control Plane | API server, etcd, scheduler configurations |
| `node` | Worker Nodes | kubelet, kube-proxy configurations |
| `etcd` | etcd Cluster | Data encryption, access controls |
| `policies` | Security Policies | RBAC, network policies, pod security |

Sources: [hexstrike_mcp.py:623-651](), [README.md:175-175]()

## Runtime Security Monitoring

Runtime security monitoring provides real-time threat detection and anomaly analysis for containerized environments.

### Falco Runtime Monitoring

The `falco_runtime_monitoring()` tool [hexstrike_mcp.py:713-742]() monitors system calls, Kubernetes API calls, and network activity to detect anomalous behavior, privilege escalation attempts, and policy violations in real-time.

```python
@mcp.tool()
def falco_runtime_monitoring(config_file: str = "/etc/falco/falco.yaml",
                            rules_file: str = "", output_format: str = "json",
                            duration: int = 60, additional_args: str = "") -> Dict[str, Any]
```

Sources: [hexstrike_mcp.py:713-742]()

## Integration Workflow

The cloud and container security tools integrate with the `IntelligentDecisionEngine` [README.md:64-71]() and the `HexStrikeClient` [hexstrike_mcp.py:147-240]() to automate the audit process.

```mermaid
graph TD
    DecisionEngine["IntelligentDecisionEngine"] --> ToolSelection["Tool Selection AI"]
    ToolSelection -->|Cloud Target Detected| CloudSuite["Cloud/Container Tools"]
    
    subgraph "Execution Pipeline"
        CloudSuite --> prowler_scan
        CloudSuite --> trivy_scan
        CloudSuite --> kube_hunter_scan
    end
    
    prowler_scan --> Server["hexstrike_server.py API"]
    trivy_scan --> Server
    kube_hunter_scan --> Server
    
    Server --> ResultFormatter["ModernVisualEngine"]
    ResultFormatter --> Agent["AI Agent Output"]
```

The intelligent decision engine automatically selects appropriate cloud and container security tools based on target analysis, optimizes parameters for specific cloud environments, and coordinates multi-tool workflows for comprehensive security assessment.

Sources: [README.md:46-108](), [hexstrike_mcp.py:419-810](), [hexstrike_mcp.py:147-240]()

---

# Page: CTF and Forensics Tools

# CTF and Forensics Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document covers the specialized CTF (Capture The Flag) and digital forensics tools available in HexStrike AI v6.0. These tools are designed for solving CTF challenges, analyzing digital evidence, performing memory forensics, steganography detection, and cryptographic analysis.

For general binary analysis and reverse engineering tools, see [Binary Analysis and Reverse Engineering](#5.3). For AI-powered CTF challenge solving workflows, see [CTF Challenge Solving](#6.2).

## CTF and Forensics Tool Categories

The HexStrike AI system provides over 25 specialized tools for CTF competitions and forensics investigations, organized into several key categories.

### CTF Challenge Categories

The following diagram maps the high-level CTF tool categories to their specific function implementations within the codebase.

```mermaid
graph TD
    CTFTools["CTF Tools Arsenal"] --> Memory["Memory Forensics"]
    CTFTools --> Crypto["Cryptographic Analysis"] 
    CTFTools --> Stego["Steganography Detection"]
    CTFTools --> Carving["File Carving & Recovery"]
    CTFTools --> Metadata["Metadata Analysis"]
    CTFTools --> Hashing["Hash Analysis"]
    
    Memory --> volatility3_analyze["volatility3_analyze()"]
    Memory --> volatility_analyze["volatility_analyze()"]
    
    Crypto --> hashpump_attack["hashpump_attack()"]
    Crypto --> john_crack["john_crack()"]
    Crypto --> hashcat_crack["hashcat_crack()"]
    
    Stego --> steghide_analysis["steghide_analysis()"]
    Stego --> StegSolve["StegSolve Analysis"]
    Stego --> Zsteg["Zsteg Detection"]
    
    Carving --> foremost_carving["foremost_carving()"]
    Carving --> PhotoRec["PhotoRec Recovery"]
    Carving --> Scalpel["Scalpel Carving"]
    
    Metadata --> exiftool_extract["exiftool_extract()"]
    Metadata --> Binwalk["Binwalk Analysis"]
    
    Hashing --> HashID["Hash Identification"]
    Hashing --> CipherID["Cipher Detection"]
```

Sources: [hexstrike_mcp.py:1142-1173](), [hexstrike_mcp.py:1314-1343](), [hexstrike_mcp.py:3201-3344]()

### MCP Integration Architecture

This diagram illustrates how Natural Language requests from AI agents are translated into tool executions via the `HexStrikeClient` and the `hexstrike_server.py` backend.

```mermaid
graph TB
    subgraph "AI Agent Interface (NL Space)"
        Claude["Claude Desktop"]
        GPT["GPT/Copilot"]
    end
    
    subgraph "FastMCP Layer (Code Entity Space)"
        MCPServer["hexstrike_mcp.py"]
        HSClient["HexStrikeClient"]
    end
    
    subgraph "CTF Tool Functions"
        Vol3["volatility3_analyze()"]
        Fore["foremost_carving()"]
        Steg["steghide_analysis()"]
        Exif["exiftool_extract()"]
        Hash["hashpump_attack()"]
    end
    
    subgraph "Backend Server"
        APIServer["hexstrike_server.py"]
        CTFManager["CTFWorkflowManager"]
        VisualEngine["ModernVisualEngine"]
    end
    
    subgraph "External Security Binaries"
        Volatility3["volatility3"]
        Foremost["foremost"]
        Steghide["steghide"]
        ExifTool["exiftool"]
        HashPump["hashpump"]
    end
    
    Claude --> MCPServer
    GPT --> MCPServer
    
    MCPServer --> HSClient
    HSClient --> Vol3
    HSClient --> Fore
    HSClient --> Steg
    HSClient --> Exif
    HSClient --> Hash
    
    Vol3 --> APIServer
    Fore --> APIServer
    Steg --> APIServer
    Exif --> APIServer
    Hash --> APIServer
    
    APIServer --> CTFManager
    CTFManager --> VisualEngine
    
    CTFManager --> Volatility3
    CTFManager --> Foremost
    CTFManager --> Steghide
    CTFManager --> ExifTool
    CTFManager --> HashPump
```

Sources: [hexstrike_mcp.py:147-160](), [hexstrike_mcp.py:3201-3344](), [hexstrike_server.py:105-163]()

## Memory Forensics Tools

HexStrike AI provides comprehensive memory forensics capabilities through multiple Volatility framework integrations.

### Volatility3 Analysis

The `volatility3_analyze()` function provides access to the latest Volatility3 framework with enhanced plugin support. It is exposed to AI agents via the `@mcp.tool()` decorator [hexstrike_mcp.py:3201-3201]().

```python
@mcp.tool()
def volatility3_analyze(memory_file: str, plugin: str, output_file: str = "", additional_args: str = "") -> Dict[str, Any]:
    """
    Execute Volatility3 for advanced memory forensics with enhanced logging.
    """
```

**Key Implementation Details:**
- **Tool Logic**: The function uses `HexStrikeClient.safe_post()` to send the request to the server [hexstrike_mcp.py:3223-3226]().
- **Available Plugins**: Supports standard Volatility3 plugins such as `windows.pslist.PsList`, `linux.pslist.PsList`, and `mac.pslist.PsList`.

Sources: [hexstrike_mcp.py:3201-3226]()

### Legacy Volatility Support

The system also maintains compatibility with Volatility 2.x through the `volatility_analyze()` function [hexstrike_mcp.py:1736-1736](). This is useful for older memory dumps that require specific profiles.

Sources: [hexstrike_mcp.py:1736-1761]()

## File Carving and Recovery

### Foremost File Carving

The `foremost_carving()` function provides advanced file carving capabilities, allowing the AI to recover files from disk images or memory dumps [hexstrike_mcp.py:3228-3228]().

```python
@mcp.tool()
def foremost_carving(input_file: str, output_dir: str = "/tmp/foremost_output", 
                    file_types: str = "", additional_args: str = "") -> Dict[str, Any]:
    """
    Execute Foremost for file carving with enhanced logging.
    """
```

**Supported File Types:**
- Image formats: JPG, PNG, GIF, BMP
- Document formats: PDF, DOC, XLS, PPT
- Archive formats: ZIP, RAR, TAR, GZ

Sources: [hexstrike_mcp.py:3228-3254]()

## Steganography Analysis

### Steghide Integration

The `steghide_analysis()` function provides comprehensive steganography detection and extraction for JPEG, BMP, WAV, and AU files [hexstrike_mcp.py:3256-3256]().

```python
@mcp.tool()
def steghide_analysis(action: str, cover_file: str, embed_file: str = "", 
                     passphrase: str = "", output_file: str = "", 
                     additional_args: str = "") -> Dict[str, Any]:
    """
    Execute Steghide for steganography analysis with enhanced logging.
    """
```

**Supported Actions:**
- `extract`: Extracts data from a file using a passphrase.
- `info`: Queries a file for steganographic information.
- `embed`: Hides data within a cover file.

Sources: [hexstrike_mcp.py:3256-3286]()

## Metadata Analysis

### ExifTool Integration

The `exiftool_extract()` function provides comprehensive metadata extraction for various file formats [hexstrike_mcp.py:3288-3288]().

```python
@mcp.tool()
def exiftool_extract(file_path: str, output_format: str = "", tags: str = "", 
                    additional_args: str = "") -> Dict[str, Any]:
    """
    Execute ExifTool for metadata extraction with enhanced logging.
    """
```

**Use Cases:**
- Identifying GPS coordinates in image files.
- Extracting creation dates and author information from documents.
- Discovering hidden tags or comments in media files.

Sources: [hexstrike_mcp.py:3288-3314]()

## Cryptographic Analysis Tools

### Hash Length Extension Attacks

The `hashpump_attack()` function enables hash length extension attacks, which are common in web-based CTF challenges [hexstrike_mcp.py:3316-3316]().

```python
@mcp.tool()
def hashpump_attack(signature: str, data: str, key_length: str, append_data: str, 
                   additional_args: str = "") -> Dict[str, Any]:
    """
    Execute HashPump for hash length extension attacks with enhanced logging.
    """
```

**Supported Algorithms:** MD5, SHA1, SHA256, SHA512.

Sources: [hexstrike_mcp.py:3316-3344]()

### Password Cracking

HexStrike integrates `john_the_ripper` and `hashcat` for high-performance hash cracking.

| Function | File | Description |
|----------|------|-------------|
| `john_crack()` | [hexstrike_mcp.py:1142-1173]() | Interface for John the Ripper password cracker. |
| `hashcat_crack()` | [hexstrike_mcp.py:1314-1343]() | Interface for Hashcat GPU-accelerated cracker. |

## CTF Challenge Workflow Manager

The `CTFWorkflowManager` (referenced in the server architecture) is responsible for orchestrating these tools based on the challenge category.

### Challenge Category Detection Logic

The system uses a specialized logic to detect the challenge type and select the appropriate toolset:

1.  **File Identification**: Uses `file` command and `binwalk` to determine the input file type.
2.  **Category Assignment**:
    *   **Memory Dumps (.raw, .mem, .vmem)**: Triggers `volatility3_analyze`.
    *   **Images/Audio (.jpg, .wav)**: Triggers `steghide_analysis` or `exiftool_extract`.
    *   **Hashes/Signatures**: Triggers `hashpump_attack` or `john_crack`.
    *   **Corrupted Files**: Triggers `foremost_carving`.

### Visual Feedback

All CTF tools utilize the `ModernVisualEngine` to provide consistent, reddish-themed output to the terminal, ensuring that AI-driven actions are clearly visible to the operator [hexstrike_server.py:105-163]().

Sources: [hexstrike_server.py:105-163](), [hexstrike_mcp.py:31-93]()

---

# Page: AI-Powered Workflows

# AI-Powered Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike_mcp.py](hexstrike_mcp.py)

</details>



This page explains how HexStrike AI combines artificial intelligence with security tools to create automated, adaptive workflows for cybersecurity testing. The system uses intelligent decision-making, automated tool selection, parameter optimization, and autonomous error recovery to orchestrate 150+ security tools across multiple domains.

For information about specific workflow implementations, see [Autonomous Bug Bounty Hunting](#6.1), [CTF Challenge Solving](#6.2), and [Advanced Vulnerability Research](#6.3). For details about individual security tools, see [Security Tool Arsenal](#5).

## Core AI Workflow Architecture

The AI-powered workflow system is built around several key components that work together to provide intelligent automation. The `hexstrike_server.py` acts as the brain, while `hexstrike_mcp.py` provides the interface for AI agents.

```mermaid
graph TD
    subgraph "AI Intelligence Layer [hexstrike_server.py]"
        IDE["IntelligentDecisionEngine"]
        IEH["IntelligentErrorHandler"]
        MVE["ModernVisualEngine"]
    end
    
    subgraph "Workflow Management [hexstrike_server.py]"
        BBM["BugBountyWorkflowManager"]
        CTF["CTFWorkflowManager"]
        CVE["CVEIntelligenceManager"]
        AEG["AIExploitGenerator"]
    end
    
    subgraph "Target Analysis"
        TP["TargetProfile"]
        TT["TargetType"]
        TS["TechnologyStack"]
        AS["AttackSurface"]
    end
    
    subgraph "Attack Orchestration"
        AC["AttackChain"]
        AS_Step["AttackStep"]
        TO["ToolOrchestrator"]
        PO["ParameterOptimizer"]
    end
    
    subgraph "Tool Execution Layer [hexstrike_mcp.py]"
        FastMCP["FastMCP @mcp.tool"]
        Tools["150+ Security Tools"]
        Cache["SmartCaching"]
        Recovery["FailureRecovery"]
    end
    
    IDE --> TP
    IDE --> AC
    IDE --> PO
    IEH --> Recovery
    
    TP --> TT
    TP --> TS
    TP --> AS
    
    AC --> AS_Step
    AC --> TO
    
    BBM --> IDE
    CTF --> IDE
    CVE --> IDE
    AEG --> IDE
    
    TO --> FastMCP
    FastMCP --> Tools
    Tools --> Cache
    Tools --> Recovery
    
    Recovery --> IEH
```

**Sources**: [hexstrike_server.py:572-1542](), [hexstrike_server.py:473-510](), [hexstrike_server.py:522-570](), [hexstrike_server.py:1607-2249](), [hexstrike_mcp.py:277-2814]()

## Intelligent Decision Making Process

The `IntelligentDecisionEngine` serves as the core AI component that makes autonomous decisions about tool selection, parameter optimization, and attack strategy. It uses the `analyze_target` method to build a `TargetProfile`.

```mermaid
graph TD
    Target["Target Input"] --> analyze_target["analyze_target()"]
    analyze_target --> TargetProfile["TargetProfile Object"]
    
    TargetProfile --> determine_target_type["_determine_target_type()"]
    TargetProfile --> detect_technologies["_detect_technologies()"]
    TargetProfile --> calculate_attack_surface["_calculate_attack_surface()"]
    
    determine_target_type --> TargetType["TargetType.WEB_APPLICATION<br/>TargetType.NETWORK_HOST<br/>TargetType.BINARY_FILE<br/>TargetType.CLOUD_SERVICE"]
    detect_technologies --> TechnologyStack["TechnologyStack.WORDPRESS<br/>TechnologyStack.PHP<br/>TechnologyStack.NODEJS"]
    calculate_attack_surface --> AttackSurfaceScore["attack_surface_score: float"]
    
    TargetProfile --> select_optimal_tools["select_optimal_tools()"]
    select_optimal_tools --> tool_effectiveness["tool_effectiveness mapping"]
    tool_effectiveness --> SelectedTools["List[str] of tools"]
    
    SelectedTools --> optimize_parameters["optimize_parameters()"]
    TargetProfile --> optimize_parameters
    optimize_parameters --> OptimizedParams["Dict[str, Any]"]
    
    TargetProfile --> create_attack_chain["create_attack_chain()"]
    create_attack_chain --> AttackChain["AttackChain object"]
    AttackChain --> AttackSteps["List[AttackStep]"]
    
    AttackSteps --> execute_workflow["Workflow Execution"]
```

The decision engine maintains effectiveness mappings for different target types:

| Target Type | High Effectiveness Tools | Optimization Focus |
|-------------|-------------------------|-------------------|
| `TargetType.WEB_APPLICATION` | `nuclei` (0.95), `gobuster` (0.9), `sqlmap` (0.9) | Web-specific parameters |
| `TargetType.NETWORK_HOST` | `nmap-advanced` (0.97), `autorecon` (0.95), `masscan` (0.92) | Network scanning optimization |
| `TargetType.BINARY_FILE` | `ghidra` (0.95), `pwntools` (0.9), `ropper` (0.88) | Binary analysis focus |
| `TargetType.CLOUD_SERVICE` | `prowler` (0.95), `scout-suite` (0.92), `trivy` (0.9) | Cloud security assessment |

**Sources**: [hexstrike_server.py:572-1542](), [hexstrike_server.py:811-836](), [hexstrike_server.py:971-1001](), [hexstrike_server.py:1003-1060](), [hexstrike_server.py:1462-1542]()

## Attack Chain Generation

The system automatically generates intelligent attack chains based on target analysis and predefined attack patterns. Patterns are initialized in `_initialize_attack_patterns` [hexstrike_server.py:698-809]().

```mermaid
graph TD
    profile["TargetProfile"] --> pattern_selection{"Pattern Selection"}
    
    pattern_selection -->|WEB_APPLICATION| web_recon["web_reconnaissance pattern"]
    pattern_selection -->|API_ENDPOINT| api_testing["api_testing pattern"] 
    pattern_selection -->|NETWORK_HOST| network_discovery["network_discovery pattern"]
    pattern_selection -->|BINARY_FILE| binary_exploitation["binary_exploitation pattern"]
    pattern_selection -->|CLOUD_SERVICE| cloud_assessment["aws_security_assessment pattern"]
    
    web_recon --> step_creation["AttackStep Creation"]
    api_testing --> step_creation
    network_discovery --> step_creation
    binary_exploitation --> step_creation
    cloud_assessment --> step_creation
    
    step_creation --> tool_param_opt["Tool Parameter Optimization"]
    tool_param_opt --> success_calc["Success Probability Calculation"]
    success_calc --> time_estimate["Execution Time Estimation"]
    
    time_estimate --> attack_step["AttackStep Object"]
    attack_step --> chain_assembly["AttackChain Assembly"]
    
    chain_assembly --> final_chain["Complete AttackChain"]
    
    subgraph "AttackStep Properties [hexstrike_server.py:473-510]"
        tool_name["tool: str"]
        parameters["parameters: Dict[str, Any]"]
        expected_outcome["expected_outcome: str"] 
        success_probability["success_probability: float"]
        execution_time["execution_time_estimate: int"]
    end
    
    attack_step --> tool_name
    attack_step --> parameters
    attack_step --> expected_outcome
    attack_step --> success_probability
    attack_step --> execution_time
```

Example of a `web_reconnaissance` pattern logic:
1. **nmap**: Port discovery and service versioning.
2. **httpx**: Web server probing and technology detection.
3. **katana**: Deep crawling and JS analysis.
4. **nuclei**: Vulnerability scanning based on discovered tech.

**Sources**: [hexstrike_server.py:522-570](), [hexstrike_server.py:1462-1542](), [hexstrike_server.py:698-809]()

## Specialized Workflow Managers

The system includes specialized AI agents for different domains, each inheriting or utilizing the `IntelligentDecisionEngine`.

| Manager | Primary Function | Key Methods |
|---------|------------------|-------------|
| `BugBountyWorkflowManager` | Automated vulnerability discovery | `reconnaissance()`, `vulnerability_hunting()`, `high_impact_testing()` |
| `CTFWorkflowManager` | Challenge solving automation | `pwn_analysis()`, `crypto_solving()`, `forensics_analysis()` |
| `CVEIntelligenceManager` | Vulnerability research | `cve_analysis()`, `exploit_correlation()`, `threat_assessment()` |
| `AIExploitGenerator` | Automated exploit development | `generate_exploit()`, `test_exploit()`, `optimize_payload()` |

**Sources**: [README.md:472-488](), [hexstrike_server.py:786-808](), [hexstrike_mcp.py:277-420]()

## Tool Orchestration and Execution

The `HexStrikeClient` in `hexstrike_mcp.py` orchestrates tool execution by communicating with the server's intelligence endpoints.

```mermaid
sequenceDiagram
    participant AI as "AI Agent (Claude/GPT)"
    participant MCP as "hexstrike_mcp.py (FastMCP)"
    participant Server as "hexstrike_server.py" 
    participant IDE as "IntelligentDecisionEngine"
    participant Tools as "Security Tools"
    
    AI->>MCP: intelligent_smart_scan(target)
    MCP->>Server: POST /api/intelligence/analyze-target
    Server->>IDE: analyze_target(target)
    IDE-->>Server: TargetProfile
    
    Server->>IDE: select_optimal_tools(profile)
    IDE-->>Server: selected_tools[]
    
    Server->>IDE: optimize_parameters(tool, profile)
    IDE-->>Server: optimized_params
    
    loop For each tool
        Server->>Tools: run_security_tool()
        Tools-->>Server: tool_results
    end
    
    Server-->>MCP: comprehensive_results
    MCP-->>AI: formatted_output (HexStrikeColors)
```

**Sources**: [hexstrike_mcp.py:277-2814](), [hexstrike_server.py:94-99](), [hexstrike_mcp.py:147-275](), [hexstrike_mcp.py:421-485]()

## Error Handling and Recovery

The `IntelligentErrorHandler` [hexstrike_server.py:1607-2249]() provides autonomous error recovery with multiple strategies. It attempts to fix issues without human intervention by adjusting parameters or switching tools.

```mermaid
graph TD
    error["Tool Execution Error"] --> classify["Error Classification"]
    
    classify --> timeout["TIMEOUT"]
    classify --> rate_limit["RATE_LIMITED"]
    classify --> invalid_params["INVALID_PARAMETERS"]
    
    timeout --> retry_backoff["RETRY_WITH_BACKOFF<br/>max_attempts: 3"]
    timeout --> alternative_tool["SWITCH_TO_ALTERNATIVE_TOOL"]
    
    rate_limit --> retry_delay["RETRY_WITH_BACKOFF<br/>initial_delay: 30s"]
    rate_limit --> adjust_params["ADJUST_PARAMETERS<br/>reduce_rate"]
    
    invalid_params --> fix_params["ADJUST_PARAMETERS<br/>use_defaults"]
```

**Sources**: [hexstrike_server.py:1607-2249](), [hexstrike_server.py:1558-1605](), [hexstrike_server.py:1663-1896](), [hexstrike_mcp.py:315-323]()

## Performance and Metrics

The AI workflow system provides significant performance improvements over manual security testing by parallelizing tasks and automating tool chaining.

| Operation | Traditional Manual | HexStrike AI | Improvement |
|-----------|-------------------|--------------|-------------|
| Subdomain Enumeration | 2-4 hours | 5-10 minutes | 24x faster |
| Vulnerability Scanning | 4-8 hours | 15-30 minutes | 16x faster |
| Web App Security Testing | 6-12 hours | 20-45 minutes | 18x faster |
| CTF Challenge Solving | 1-6 hours | 2-15 minutes | 24x faster |

**Sources**: [README.md:566-582]()

---

# Page: Autonomous Bug Bounty Hunting

# Autonomous Bug Bounty Hunting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document covers the autonomous bug bounty hunting capabilities within HexStrike AI, including the intelligent workflow orchestration, reconnaissance automation, and vulnerability discovery systems. The system combines AI-powered decision making with over 150+ security tools to perform comprehensive bug bounty assessments without human intervention.

For information about CTF challenge solving, see [CTF Challenge Solving](6.2). For general vulnerability research capabilities, see [Advanced Vulnerability Research](6.3).

## System Architecture

The autonomous bug bounty hunting system is built on a multi-layered architecture that combines intelligent decision engines, specialized AI agents, and comprehensive tool integration.

## Bug Bounty Workflow Architecture

```mermaid
graph TD
    subgraph "AI Decision Layer"
        IDE["IntelligentDecisionEngine"] --> BugBountyManager["BugBountyWorkflowManager"]
        IDE --> TargetAnalysis["analyze_target()"]
        IDE --> ToolSelection["select_optimal_tools()"]
    end
    
    subgraph "Reconnaissance Phase"
        BugBountyManager --> ReconWorkflow["bug_bounty_reconnaissance"]
        ReconWorkflow --> AmassEnum["amass_enum()"]
        ReconWorkflow --> SubfinderScan["subfinder_scan()"]
        ReconWorkflow --> HttpxProbe["httpx_probe()"]
        ReconWorkflow --> KatanaCrawl["katana_crawl()"]
        ReconWorkflow --> GauDiscovery["gau_discovery()"]
        ReconWorkflow --> ParamSpider["paramspider_scan()"]
    end
    
    subgraph "Vulnerability Hunting Phase"
        BugBountyManager --> VulnWorkflow["bug_bounty_vulnerability_hunting"]
        VulnWorkflow --> NucleiScan["nuclei_scan()"]
        VulnWorkflow --> DalfoxXSS["dalfox_scan()"]
        VulnWorkflow --> SqlmapScan["sqlmap_scan()"]
        VulnWorkflow --> JaelesScan["jaeles_scan()"]
        VulnWorkflow --> FFufFuzz["ffuf_scan()"]
    end
    
    subgraph "High-Impact Discovery"
        BugBountyManager --> HighImpactWorkflow["bug_bounty_high_impact"]
        HighImpactWorkflow --> CriticalNuclei["nuclei_scan(severity=critical)"]
        HighImpactWorkflow --> AdvancedSQLi["sqlmap_scan(level=3,risk=3)"]
        HighImpactWorkflow --> BlindXSS["dalfox_scan(blind=true)"]
    end
    
    subgraph "Results Processing"
        VulnWorkflow --> VulnCorrelator["VulnerabilityCorrelator"]
        HighImpactWorkflow --> VulnCorrelator
        VulnCorrelator --> AttackChains["create_attack_chain()"]
        AttackChains --> ReportGeneration["generate_report()"]
    end
```

Sources: [hexstrike_server.py:1003-1020](), [hexstrike_server.py:2385-2420](), [hexstrike_server.py:1022-1045]()

## Core Components

### IntelligentDecisionEngine

The `IntelligentDecisionEngine` class serves as the central brain for autonomous bug bounty operations, providing target analysis and strategic planning.

```mermaid
graph LR
    subgraph "Target Analysis Pipeline"
        TargetInput["target"] --> DetermineType["_determine_target_type()"]
        DetermineType --> TargetProfile["TargetProfile"]
        TargetProfile --> TechDetect["_detect_technologies()"]
        TechDetect --> CMSDetect["_detect_cms()"]
        CMSDetect --> AttackSurface["_calculate_attack_surface()"]
        AttackSurface --> RiskLevel["_determine_risk_level()"]
    end
    
    subgraph "Attack Pattern Selection"
        TargetProfile --> SelectPattern["attack_patterns selection"]
        SelectPattern --> BugBountyRecon["bug_bounty_reconnaissance"]
        SelectPattern --> BugBountyHunting["bug_bounty_vulnerability_hunting"]
        SelectPattern --> BugBountyHighImpact["bug_bounty_high_impact"]
    end
    
    subgraph "Tool Optimization"
        TargetProfile --> OptimalTools["select_optimal_tools()"]
        OptimalTools --> ParamOptimizer["optimize_parameters()"]
        ParamOptimizer --> AttackChain["create_attack_chain()"]
    end
```

Sources: [hexstrike_server.py:1003-1050](), [hexstrike_server.py:1070-1150](), [hexstrike_server.py:1180-1250]()

### BugBountyWorkflowManager

The specialized workflow manager orchestrates multi-phase bug bounty campaigns with intelligent prioritization and resource management. The system implements three distinct attack patterns for bug bounty hunting:

| Workflow Phase | Attack Pattern | Primary Tools | Success Metrics |
|---|---|---|---|
| **Reconnaissance** | `bug_bounty_reconnaissance` | amass, subfinder, httpx, katana, gau, paramspider, arjun | Subdomain coverage, endpoint discovery |
| **Vulnerability Hunting** | `bug_bounty_vulnerability_hunting` | nuclei, dalfox, sqlmap, jaeles, ffuf | Critical/High severity findings |
| **High-Impact Discovery** | `bug_bounty_high_impact` | Advanced nuclei, sqlmap level 3, blind dalfox | RCE, SQLi, SSRF detection |
| **Correlation & Chaining** | Custom logic | VulnerabilityCorrelator, AttackChain | Multi-stage attack paths |

Sources: [hexstrike_server.py:1162-1175](), [hexstrike_server.py:1003-1015]()

## Attack Pattern Configuration

The system uses predefined attack patterns optimized for bug bounty hunting, with dynamic tool selection based on target characteristics.

### Bug Bounty Attack Patterns

The system implements specific attack patterns defined in `_initialize_attack_patterns()`:

#### bug_bounty_reconnaissance Pattern

```mermaid
graph TD
    Start["Target Input"] --> amass_enum["amass (priority=1)<br/>mode=enum, passive=False"]
    amass_enum --> subfinder_scan["subfinder (priority=2)<br/>silent=True, all_sources=True"]
    subfinder_scan --> httpx_probe["httpx (priority=3)<br/>probe=True, tech_detect=True"]
    httpx_probe --> katana_crawl["katana (priority=4)<br/>depth=3, js_crawl=True, form_extraction=True"]
    katana_crawl --> gau_discovery["gau (priority=5)<br/>include_subs=True"]
    gau_discovery --> waybackurls["waybackurls (priority=6)<br/>get_versions=False"]
    waybackurls --> paramspider_scan["paramspider (priority=7)<br/>level=2"]
    paramspider_scan --> arjun_scan["arjun (priority=8)<br/>method=GET,POST, stable=True"]
    arjun_scan --> ReconComplete["Reconnaissance Complete"]
```

#### bug_bounty_vulnerability_hunting Pattern

```mermaid
graph TD
    ReconData["Reconnaissance Results"] --> nuclei_scan["nuclei (priority=1)<br/>severity=critical,high<br/>tags=rce,sqli,xss,ssrf"]
    nuclei_scan --> dalfox_scan["dalfox (priority=2)<br/>mining_dom=True<br/>mining_dict=True"]
    dalfox_scan --> sqlmap_scan["sqlmap (priority=3)<br/>batch=True, level=2, risk=2"]
    sqlmap_scan --> jaeles_scan["jaeles (priority=4)<br/>threads=20, timeout=20"]
    jaeles_scan --> ffuf_scan["ffuf (priority=5)<br/>match_codes=200,204,301,302,307,401,403<br/>threads=40"]
    ffuf_scan --> VulnComplete["Vulnerability Assessment Complete"]
```

#### bug_bounty_high_impact Pattern

```mermaid
graph TD
    HighImpactStart["High-Impact Assessment"] --> nuclei_critical["nuclei (priority=1)<br/>severity=critical<br/>tags=rce,sqli,ssrf,lfi,xxe"]
    nuclei_critical --> sqlmap_advanced["sqlmap (priority=2)<br/>batch=True, level=3, risk=3<br/>tamper=space2comment"]
    sqlmap_advanced --> jaeles_custom["jaeles (priority=3)<br/>signatures=rce,sqli,ssrf<br/>threads=30"]
    jaeles_custom --> dalfox_blind["dalfox (priority=4)<br/>blind=True, mining_dom=True<br/>custom_payload=alert(document.domain)"]
    dalfox_blind --> HighImpactComplete["High-Impact Assessment Complete"]
```

Sources: [hexstrike_server.py:1162-1175](), [hexstrike_server.py:1180-1200]()

## Tool Integration and MCP Interface

The system exposes bug bounty tools through the MCP (Model Context Protocol) interface, allowing AI agents to orchestrate complex testing campaigns.

### Network Reconnaissance Tools

| MCP Function | Tool | Primary Use Case | Key Parameters |
|---|---|---|---|
| `amass_scan()` | Amass | Comprehensive subdomain enumeration with OSINT | `mode="enum"`, `passive=False` |
| `subfinder_scan()` | Subfinder | Passive subdomain discovery from multiple sources | `silent=True`, `all_sources=True` |
| `httpx_probe()` | HTTPx | HTTP probing with technology detection | `probe=True`, `tech_detect=True` |
| `katana_crawl()` | Katana | Next-generation web crawling with JS support | `depth=3`, `js_crawl=True` |
| `gau_discovery()` | Gau | URL discovery from multiple archives | `include_subs=True` |
| `paramspider_mining()` | ParamSpider | Parameter mining from web archives | `level=2` |
| `arjun_parameter_discovery()` | Arjun | HTTP parameter discovery | `method="GET,POST"`, `stable=True` |

### Vulnerability Assessment Tools

| MCP Function | Tool | Vulnerability Classes | Optimization Features |
|---|---|---|---|
| `nuclei_scan()` | Nuclei | 4000+ templates covering RCE, SQLi, XSS, SSRF | Severity filtering, tag-based targeting |
| `dalfox_xss_scan()` | Dalfox | Advanced XSS detection with DOM analysis | DOM mining, blind XSS support |
| `sqlmap_scan()` | SQLMap | Automated SQL injection testing | Risk/level adjustment, DBMS targeting |
| `jaeles_vulnerability_scan()` | Jaeles | Custom signature vulnerability scanning | Thread optimization, custom signatures |
| `ffuf_scan()` | FFuf | Web application fuzzing | Match code filtering, parameter mode |

Sources: [hexstrike_mcp.py:371-415](), [hexstrike_mcp.py:1287-1371](), [hexstrike_mcp.py:2374-2673]()

## Parameter Optimization System

The system includes intelligent parameter optimization for each tool based on target characteristics and context.

```mermaid
graph LR
    subgraph "Optimization Engine"
        TargetProfile["TargetProfile"] --> optimize_parameters["optimize_parameters()"]
        context["context"] --> optimize_parameters
        optimize_parameters --> _optimize_nmap_params["_optimize_nmap_params()"]
        optimize_parameters --> _optimize_nuclei_params["_optimize_nuclei_params()"]
        optimize_parameters --> _optimize_sqlmap_params["_optimize_sqlmap_params()"]
        optimize_parameters --> _optimize_ffuf_params["_optimize_ffuf_params()"]
    end
    
    subgraph "Bug Bounty Optimizations"
        _optimize_nmap_params --> nmap_config["Web App: scan_type=-sV -sC<br/>ports=80,443,8080,8443"]
        _optimize_nuclei_params --> nuclei_config["WordPress: tags=wordpress<br/>Quick: severity=critical,high"]
        _optimize_sqlmap_params --> sqlmap_config["PHP: dbms=mysql --batch<br/>Aggressive: level=3 --risk=2"]
        _optimize_ffuf_params --> ffuf_config["API: match_codes=200,201,202,204,401,403"]
    end
```

The parameter optimization system includes technology-specific optimizations for bug bounty targets:

| Technology Detected | Tool Adjustments | Example Parameters |
|---|---|---|
| **WordPress** | nuclei with `tags=wordpress`, wpscan enabled | `nuclei --tags wordpress,wp-plugin` |
| **PHP Applications** | sqlmap with `--dbms=mysql`, gobuster with `-x php,html,txt` | `sqlmap --dbms=mysql --batch` |
| **API Endpoints** | ffuf optimized for API responses, arjun for parameter discovery | `ffuf -mc 200,201,202,204,401,403` |
| **High Risk Targets** | aggressive scanning with increased risk/level parameters | `sqlmap --level=3 --risk=3` |

Sources: [hexstrike_server.py:1180-1250](), [hexstrike_server.py:1260-1350](), [hexstrike_server.py:1003-1011]()

## Advanced Error Handling and Recovery

The bug bounty workflow includes sophisticated error handling and automatic recovery mechanisms via the `FailureRecoverySystem`.

### Recovery System Architecture

```mermaid
graph TD
    subgraph "Error Classification"
        ToolExecution["Tool Execution"] --> IntelligentErrorHandler["IntelligentErrorHandler"]
        IntelligentErrorHandler --> classify_error["classify_error()"]
        classify_error --> ErrorType_TIMEOUT["ErrorType.TIMEOUT"]
        classify_error --> ErrorType_RATE_LIMITED["ErrorType.RATE_LIMITED"]
    end
    
    subgraph "Recovery Strategy Selection"
        classify_error --> handle_tool_failure["handle_tool_failure()"]
        handle_tool_failure --> _select_best_strategy["_select_best_strategy()"]
        _select_best_strategy --> RecoveryAction_RETRY_WITH_BACKOFF["RecoveryAction.RETRY_WITH_BACKOFF"]
        _select_best_strategy --> RecoveryAction_SWITCH_TO_ALTERNATIVE_TOOL["RecoveryAction.SWITCH_TO_ALTERNATIVE_TOOL"]
    end
    
    subgraph "Recovery Execution"
        RecoveryAction_SWITCH_TO_ALTERNATIVE_TOOL --> get_alternative_tool["get_alternative_tool()"]
        get_alternative_tool --> tool_alternatives["tool_alternatives mapping"]
    end
```

The system includes specific recovery mappings for bug bounty tools:

| Failed Tool | Alternative Tools | Recovery Parameters |
|---|---|---|
| **gobuster** | feroxbuster, dirsearch, ffuf, dirb | Reduce threads, increase timeout |
| **nuclei** | jaeles, nikto, w3af | Reduce concurrency, add rate limits |
| **sqlmap** | sqlninja, jsql-injection | Lower risk level, add delays |
| **amass** | subfinder, assetfinder, findomain | Switch to passive mode only |

Sources: [hexstrike_server.py:1462-1542](), [hexstrike_server.py:1548-1650](), [hexstrike_mcp.py:305-324]()

## Workflow Execution Examples

### Autonomous Target Assessment

The system can autonomously assess a target through the following process:

1. **Target Analysis**: `analyze_target()` determines target type, technologies, and attack surface [hexstrike_server.py:1022-1045]().
2. **Tool Selection**: `select_optimal_tools()` chooses appropriate tools based on target profile [hexstrike_server.py:1070-1150]().
3. **Parameter Optimization**: `optimize_parameters()` configures tools for maximum effectiveness [hexstrike_server.py:1180-1250]().
4. **Execution**: Multi-phase execution with real-time monitoring and adaptation.
5. **Correlation**: `VulnerabilityCorrelator` identifies attack chains and high-impact vulnerabilities.

### Integration with AI Agents

AI agents interact with the bug bounty system through MCP tools:

```python
# Example AI agent interaction using hexstrike_mcp.py tools
result = nuclei_scan(
    target="https://example.com",
    severity="critical,high", 
    tags="rce,sqli,xss,ssrf",
    additional_args="--rate-limit 150"
)
```

Sources: [hexstrike_mcp.py:371-415](), [hexstrike_server.py:1003-1050](), [hexstrike_server.py:2385-2420]()

---

# Page: CTF Challenge Solving

# CTF Challenge Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document covers HexStrike AI's comprehensive CTF (Capture The Flag) challenge solving system, including automated binary analysis, exploitation framework integration, and AI-powered strategy optimization. The system provides intelligent workflow management for CTF competitions, supporting various challenge categories including pwn, reverse engineering, cryptography, and web exploitation.

For general vulnerability research capabilities, see [Advanced Vulnerability Research](#6.3). For bug bounty hunting workflows, see [Autonomous Bug Bounty Hunting](#6.1).

## CTF Workflow Architecture

The CTF challenge solving system is built around the `CTFWorkflowManager` class and leverages specialized attack patterns designed for competitive scenarios.

```mermaid
graph TB
    subgraph "CTF Challenge Input"
        Challenge["Challenge Files<br/>(binary, source, web)"]
        Description["Challenge Description"]
        Category["Category<br/>(pwn, rev, crypto, web)"]
    end
    
    subgraph "AI Decision Engine"
        TargetAnalysis["analyze_target()<br/>Challenge Profiling"]
        AttackChain["create_attack_chain()<br/>CTF Strategy"]
        PatternMatch["ctf_pwn_challenge<br/>ctf_reverse_engineering<br/>ctf_web_exploitation"]
    end
    
    subgraph "CTF Workflow Manager"
        CTFManager["CTFWorkflowManager"]
        TeamStrategy["team_strategy_optimization()"]
        PriorityQueue["challenge_priority_queue"]
        TimeManagement["time_allocation_optimizer"]
    end
    
    subgraph "Specialized Tool Chains"
        BinaryTools["Binary Analysis<br/>ghidra, radare2, gdb-peda"]
        ExploitTools["Exploitation<br/>pwntools, ropper, one-gadget"]
        ReverseTools["Reverse Engineering<br/>angr, binwalk, strings"]
        SetupTools["CTF Setup<br/>pwninit, libc-database"]
    end
    
    Challenge --> TargetAnalysis
    Description --> TargetAnalysis
    Category --> TargetAnalysis
    
    TargetAnalysis --> AttackChain
    AttackChain --> PatternMatch
    PatternMatch --> CTFManager
    
    CTFManager --> TeamStrategy
    CTFManager --> PriorityQueue
    CTFManager --> TimeManagement
    
    CTFManager --> BinaryTools
    CTFManager --> ExploitTools  
    CTFManager --> ReverseTools
    CTFManager --> SetupTools
```

Sources: [hexstrike_server.py:698-809](), [hexstrike_server.py:750-758]()

## Binary Analysis and Reverse Engineering Pipeline

The system provides a comprehensive binary analysis pipeline optimized for CTF scenarios, integrating multiple reverse engineering tools with intelligent parameter optimization.

```mermaid
flowchart TD
    subgraph "Binary Challenge Input"
        Binary["Binary File"]
        Checksec["checksec<br/>Security Analysis"]
        Strings["strings<br/>String Extraction"]
    end
    
    subgraph "Static Analysis Layer"
        Ghidra["ghidra_analysis()<br/>Advanced Decompilation"]
        Radare2["radare2_analyze()<br/>Disassembly & Analysis"]
        Objdump["objdump_analyze()<br/>Binary Structure"]
        Binwalk["binwalk_analyze()<br/>Firmware Analysis"]
    end
    
    subgraph "Dynamic Analysis Layer"
        GDB_PEDA["gdb_peda_debug()<br/>Enhanced Debugging"]
        Angr["angr_symbolic_execution()<br/>Path Exploration"]
        Volatility["volatility_analyze()<br/>Memory Forensics"]
    end
    
    subgraph "Exploitation Preparation"
        RopGadgets["ropper_gadget_search()<br/>ROP Chain Building"]
        OneGadget["one_gadget_search()<br/>One-shot RCE"]
        LibcDB["libc_database_lookup()<br/>Offset Resolution"]
        PwnInit["pwninit_setup()<br/>Environment Setup"]
    end
    
    subgraph "Exploit Development"
        PwnTools["pwntools_exploit()<br/>Automated Exploitation"]
        PayloadGen["generate_payload()<br/>Custom Payloads"]
        ExploitTest["Test & Validate"]
    end
    
    Binary --> Checksec
    Binary --> Strings
    Binary --> Ghidra
    Binary --> Radare2
    
    Ghidra --> GDB_PEDA
    Radare2 --> Angr
    
    GDB_PEDA --> RopGadgets
    Angr --> OneGadget
    
    RopGadgets --> PwnInit
    OneGadget --> LibcDB
    LibcDB --> PwnTools
    
    PwnInit --> PwnTools
    PwnTools --> PayloadGen
    PayloadGen --> ExploitTest
```

Sources: [hexstrike_mcp.py:2011-2043](), [hexstrike_mcp.py:2079-2103](), [hexstrike_mcp.py:2134-2163](), [hexstrike_mcp.py:2233-2262]()

## CTF-Specific Tool Integration

HexStrike AI integrates over 25 specialized tools for CTF challenges, each with intelligent parameter optimization based on challenge context.

### Binary Exploitation Tools

| Tool | Function | Purpose | Key Parameters |
|------|----------|---------|----------------|
| `ghidra` | `ghidra_analysis()` | Advanced decompilation | `project_name`, `analysis_timeout` |
| `pwntools` | `pwntools_exploit()` | Exploit automation | `exploit_type`, `target_host` |
| `ropper` | `ropper_gadget_search()` | ROP gadget discovery | `gadget_type`, `quality` |
| `one-gadget` | `one_gadget_search()` | One-shot RCE gadgets | `libc_path`, `level` |
| `libc-database` | `libc_database_lookup()` | Libc identification | `symbols`, `action` |
| `pwninit` | `pwninit_setup()` | CTF environment setup | `binary`, `libc`, `template_type` |
| `gdb-peda` | `gdb_peda_debug()` | Enhanced debugging | `commands`, `attach_pid` |
| `angr` | `angr_symbolic_execution()` | Symbolic execution | `find_address`, `avoid_addresses` |

### Challenge Analysis Tools

| Tool | Function | Purpose | Key Parameters |
|------|----------|---------|----------------|
| `checksec` | `checksec_analyze()` | Security mitigations | `binary` |
| `radare2` | `radare2_analyze()` | Disassembly | `commands`, `additional_args` |
| `binwalk` | `binwalk_analyze()` | Firmware extraction | `extract`, `file_path` |
| `strings` | `strings_extract()` | String extraction | `min_len`, `additional_args` |
| `volatility` | `volatility_analyze()` | Memory forensics | `plugin`, `profile` |

Sources: [hexstrike_mcp.py:1799-2262](), [hexstrike_server.py:740-758]()

## Intelligent CTF Attack Patterns

The system includes pre-configured attack patterns optimized for different CTF challenge types, with AI-powered tool selection and parameter optimization.

```mermaid
graph LR
    subgraph "CTF Attack Patterns"
        PwnPattern["ctf_pwn_challenge<br/>pwninit → checksec → ghidra<br/>→ ropper → angr → one-gadget"]
        
        RevPattern["ctf_reverse_engineering<br/>strings → ghidra → radare2<br/>→ gdb-peda → angr"]
        
        ForensicsPattern["ctf_forensics<br/>binwalk → volatility<br/>→ strings → file analysis"]
        
        BinExPattern["binary_exploitation<br/>checksec → ghidra → ropper<br/>→ one-gadget → pwntools"]
    end
    
    subgraph "Parameter Optimization"
        PwnOpt["optimize_parameters()<br/>pwn-specific configs"]
        RevOpt["optimize_parameters()<br/>reverse-specific configs"]
        ForensicsOpt["optimize_parameters()<br/>forensics-specific configs"]
        BinOpt["optimize_parameters()<br/>binary-specific configs"]
    end
    
    subgraph "Execution Context"
        CTFContext["CTF Challenge Context<br/>time_pressure: true<br/>competition_mode: true<br/>team_coordination: enabled"]
    end
    
    PwnPattern --> PwnOpt
    RevPattern --> RevOpt
    ForensicsPattern --> ForensicsOpt
    BinExPattern --> BinOpt
    
    PwnOpt --> CTFContext
    RevOpt --> CTFContext
    ForensicsOpt --> CTFContext
    BinOpt --> CTFContext
```

Sources: [hexstrike_server.py:751-758](), [hexstrike_server.py:744-750](), [hexstrike_server.py:1003-1461]()

## Automated Challenge Solving Workflow

The CTF workflow manager coordinates multiple analysis phases with intelligent time allocation and team strategy optimization.

```mermaid
sequenceDiagram
    participant Team as "CTF Team"
    participant CTFMgr as "CTFWorkflowManager"
    participant IDE as "IntelligentDecisionEngine"
    participant Tools as "Analysis Tools"
    participant Exploit as "Exploitation Framework"
    
    Team->>CTFMgr: Submit challenge files
    CTFMgr->>IDE: analyze_target(challenge)
    IDE->>IDE: Generate TargetProfile<br/>Detect challenge type
    IDE-->>CTFMgr: Challenge analysis complete
    
    CTFMgr->>IDE: create_attack_chain("ctf")
    IDE->>IDE: Select CTF-specific tools<br/>Optimize for time pressure
    IDE-->>CTFMgr: Attack chain with priorities
    
    CTFMgr->>Tools: Execute analysis pipeline
    
    alt Pwn Challenge
        Tools->>Tools: pwninit_setup()
        Tools->>Tools: checksec_analyze()
        Tools->>Tools: ghidra_analysis()
        Tools->>Tools: ropper_gadget_search()
        Tools-->>CTFMgr: Binary analysis complete
        
        CTFMgr->>Exploit: pwntools_exploit()
        Exploit->>Exploit: Generate exploit script
        Exploit-->>CTFMgr: Exploit ready
    
    else Reverse Challenge
        Tools->>Tools: strings_extract()
        Tools->>Tools: ghidra_analysis()
        Tools->>Tools: angr_symbolic_execution()
        Tools-->>CTFMgr: Reverse analysis complete
        
        CTFMgr->>Team: Analysis results + solution
    end
    
    CTFMgr->>Team: Challenge solution + flag
```

Sources: [hexstrike_server.py:1462-1542](), [hexstrike_server.py:811-836]()

## Team Strategy and Time Management

HexStrike AI includes advanced team coordination features for CTF competitions, optimizing challenge allocation and time management across team members.

### Challenge Priority Algorithm

```mermaid
graph TD
    subgraph "Challenge Input Queue"
        NewChallenge["New Challenge"]
        Metadata["Points, Category, Difficulty"]
        TeamSkills["Team Member Skills"]
    end
    
    subgraph "Priority Calculation"
        SkillMatch["skill_match_score()"]
        TimeEstimate["estimated_solve_time()"]
        PointValue["point_value_analysis()"]
        Competition["competition_dynamics()"]
    end
    
    subgraph "Priority Queue"
        HighPriority["High Priority<br/>(Quick wins, Team strengths)"]
        MediumPriority["Medium Priority<br/>(Balanced effort/reward)"]
        LowPriority["Low Priority<br/>(High effort, Low reward)"]
    end
    
    subgraph "Assignment Strategy"
        MemberA["Team Member A<br/>(Pwn specialist)"]
        MemberB["Team Member B<br/>(Rev specialist)"]
        MemberC["Team Member C<br/>(Web specialist)"]
    end
    
    NewChallenge --> SkillMatch
    Metadata --> TimeEstimate
    TeamSkills --> PointValue
    
    SkillMatch --> Competition
    TimeEstimate --> Competition
    PointValue --> Competition
    
    Competition --> HighPriority
    Competition --> MediumPriority
    Competition --> LowPriority
    
    HighPriority --> MemberA
    HighPriority --> MemberB
    HighPriority --> MemberC
```

### CTF-Specific Parameter Optimization

The system applies CTF-specific optimizations to tool parameters, focusing on speed and competition dynamics rather than stealth or comprehensive coverage.

| Context | Parameter Adjustments | Rationale |
|---------|----------------------|-----------|
| Time Pressure | `analysis_timeout: 180s` vs `300s` | Faster analysis cycles |
| Competition Mode | `threads: max_available` | Maximize resource usage |
| Quick Analysis | `ghidra_timeout: 120s` | Rapid decompilation |
| CTF Setup | `template_type: "python"` | Standard CTF exploit format |
| Symbolic Execution | `find_address: auto_detect` | Target win functions |

Sources: [hexstrike_server.py:1298-1314](), [hexstrike_server.py:1351-1369](), [hexstrike_server.py:2233-2262]()

## Integration with MCP Tools

The CTF system exposes its capabilities through the MCP (Model Context Protocol) interface, allowing AI agents to orchestrate complex CTF solving workflows.

```mermaid
graph TB
    subgraph "AI Agent Layer"
        Claude["Claude Desktop"]
        GPT["GPT-4/Other LLMs"]
        CustomAgent["Custom AI Agent"]
    end
    
    subgraph "MCP Interface Layer"
        MCPTools["@mcp.tool() decorators"]
        CTFTools["CTF-specific tool functions"]
        WorkflowOrchestration["Workflow coordination"]
    end
    
    subgraph "CTF Tool Functions"
        GhidraFunc["ghidra_analysis()"]
        PwntoolsFunc["pwntools_exploit()"]
        RopperFunc["ropper_gadget_search()"]
        SetupFunc["pwninit_setup()"]
        AngrFunc["angr_symbolic_execution()"]
    end
    
    subgraph "HexStrike Server"
        CTFWorkflow["CTFWorkflowManager"]
        ToolExecution["Tool execution engine"]
        ResultAggregation["Result aggregation"]
    end
    
    Claude --> MCPTools
    GPT --> MCPTools
    CustomAgent --> MCPTools
    
    MCPTools --> CTFTools
    CTFTools --> WorkflowOrchestration
    
    WorkflowOrchestration --> GhidraFunc
    WorkflowOrchestration --> PwntoolsFunc
    WorkflowOrchestration --> RopperFunc
    WorkflowOrchestration --> SetupFunc
    WorkflowOrchestration --> AngrFunc
    
    GhidraFunc --> CTFWorkflow
    PwntoolsFunc --> CTFWorkflow
    RopperFunc --> CTFWorkflow
    SetupFunc --> CTFWorkflow
    AngrFunc --> CTFWorkflow
    
    CTFWorkflow --> ToolExecution
    ToolExecution --> ResultAggregation
```

### Example MCP Tool Usage

AI agents can orchestrate CTF challenge solving by calling specific tool functions through the `HexStrikeClient` [hexstrike_mcp.py:147-150]() which communicates with the server's specialized managers.

```python
# AI agent workflow for pwn challenge
result = ghidra_analysis(binary="challenge.bin", analysis_timeout=180)
gadgets = ropper_gadget_search(binary="challenge.bin", gadget_type="rop")
setup = pwninit_setup(binary="challenge.bin", template_type="python")
exploit = pwntools_exploit(script_content=generated_script, exploit_type="local")
```

Sources: [hexstrike_mcp.py:2011-2262](), [hexstrike_mcp.py:267-277]()

## Error Recovery and Failure Handling

The CTF system includes specialized error recovery tailored for time-sensitive competition scenarios, managed by the `FailureRecoverySystem` [hexstrike_server.py:15-15]().

### CTF-Specific Recovery Strategies

| Error Type | Recovery Action | CTF Adaptation |
|------------|----------------|----------------|
| `TIMEOUT` | Reduce analysis depth | Switch to faster tools |
| `TOOL_NOT_FOUND` | Alternative tool | Use backup binary analysis tools |
| `RESOURCE_EXHAUSTED` | Reduce parallel tasks | Focus on single challenge |
| `ANALYSIS_FAILED` | Manual intervention | Escalate to human team member |

The system prioritizes rapid recovery over comprehensive analysis, ensuring teams can quickly pivot to alternative approaches during competitions.

Sources: [hexstrike_server.py:1607-1870](), [hexstrike_server.py:1983-2044]()

HexStrike AI's CTF challenge solving system combines automated tool orchestration with intelligent strategy optimization, providing competitive teams with a comprehensive platform for rapid challenge analysis and solution development. The system's AI-powered approach to tool selection, parameter optimization, and team coordination makes it particularly effective in time-sensitive competitive environments.

---

# Page: Advanced Vulnerability Research

# Advanced Vulnerability Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)

</details>



This document covers HexStrike AI's advanced vulnerability research capabilities, focusing on AI-powered vulnerability discovery, exploit generation, attack chain correlation, and threat intelligence analysis. This system combines automated CVE monitoring, zero-day research, and multi-stage attack planning through specialized AI agents and intelligent decision engines.

For information about automated bug bounty hunting workflows, see [Autonomous Bug Bounty Hunting](#6.1). For CTF challenge solving capabilities, see [6.2 CTF Challenge Solving]().

## Core Vulnerability Research Architecture

The vulnerability research system is built around several specialized AI agents that work together to identify, analyze, and exploit security vulnerabilities. The system operates through the MCP (Model Context Protocol) interface, allowing external AI agents to orchestrate complex vulnerability research workflows.

### Vulnerability Research System Overview

```mermaid
graph TB
    subgraph "External AI Agents"
        Claude["Claude Desktop"]
        GPT["GPT/OpenAI"] 
        VSCode["VS Code Copilot"]
    end

    subgraph "HexStrike MCP Interface"
        MCP_Client["hexstrike_mcp.py<br/>HexStrikeClient"]
        MCP_Tools["@mcp.tool decorators<br/>Vulnerability Research Tools"]
    end

    subgraph "Vulnerability Research Engine"
        CVE_Monitor["monitor_cve_feeds()<br/>CVE Database Analysis"]
        Exploit_Gen["generate_exploit_from_cve()<br/>AI Exploit Generation"]
        Chain_Discovery["discover_attack_chains()<br/>Multi-stage Attack Planning"]
        ZeroDay_Research["research_zero_day_opportunities()<br/>Automated Vulnerability Discovery"]
        Threat_Intel["correlate_threat_intelligence()<br/>Cross-source Intelligence"]
    end

    subgraph "AI Payload Generation"
        Payload_Gen["ai_generate_payload()<br/>Contextual Payload Creation"]
        Payload_Test["ai_test_payload()<br/>Automated Testing"]
        Attack_Suite["ai_generate_attack_suite()<br/>Comprehensive Test Suites"]
    end

    subgraph "HexStrike Server"
        Server["hexstrike_server.py<br/>Flask API Server"]
        Intel_Engine["IntelligentDecisionEngine<br/>Vulnerability Analysis"]
        CVE_Agent["CVEIntelligenceManager"]
        Exploit_Agent["AIExploitGenerator"]
        Vuln_Correlator["VulnerabilityCorrelator"]
    end

    Claude --> MCP_Client
    GPT --> MCP_Client  
    VSCode --> MCP_Client
    
    MCP_Client --> MCP_Tools
    MCP_Tools --> CVE_Monitor
    MCP_Tools --> Exploit_Gen
    MCP_Tools --> Chain_Discovery
    MCP_Tools --> ZeroDay_Research
    MCP_Tools --> Threat_Intel
    MCP_Tools --> Payload_Gen
    MCP_Tools --> Payload_Test
    MCP_Tools --> Attack_Suite

    CVE_Monitor --> Server
    Exploit_Gen --> Server
    Chain_Discovery --> Server
    ZeroDay_Research --> Server
    Threat_Intel --> Server
    Payload_Gen --> Server

    Server --> Intel_Engine
    Server --> CVE_Agent
    Server --> Exploit_Agent
    Server --> Vuln_Correlator
```

Sources: [hexstrike_mcp.py:147-160](), [hexstrike_mcp.py:4013-4170](), [hexstrike_server.py:8-15]()

### Specialized AI Agents for Vulnerability Research

The system employs multiple specialized AI agents that collaborate to perform comprehensive vulnerability research:

| Agent | Function | Primary Capability |
|-------|----------|-------------------|
| `CVEIntelligenceManager` | CVE monitoring and analysis | Real-time vulnerability tracking and database correlation [hexstrike_server.py:10-10]() |
| `AIExploitGenerator` | Exploit development | Automated exploit generation from vulnerability descriptions |
| `VulnerabilityCorrelator` | Attack chain discovery | Multi-vulnerability correlation and stage linking |
| `IntelligentDecisionEngine` | Strategic analysis | Tool selection and parameter optimization [hexstrike_server.py:14-14]() |
| `TechnologyDetector` | Target profiling | Stack identification and software version analysis |

Sources: [hexstrike_server.py:8-15](), [hexstrike_mcp.py:4013-4170]()

## CVE Monitoring and Intelligence

### Real-time CVE Feed Monitoring

The `monitor_cve_feeds()` tool provides continuous monitoring of CVE databases with AI-powered analysis and filtering capabilities. It interfaces with the `CVEIntelligenceManager` on the backend.

```mermaid
sequenceDiagram
    participant AI as "External AI Agent"
    participant MCP as "hexstrike_mcp.py"
    participant Server as "hexstrike_server.py"
    participant CVE_DB as "CVEIntelligenceManager"
    participant Intel as "IntelligentDecisionEngine"

    AI->>MCP: monitor_cve_feeds(hours=24, severity="CRITICAL")
    MCP->>Server: POST /api/vuln-intel/cve-monitor
    Server->>CVE_DB: Query recent CVEs
    Server->>Intel: Analyze exploitability
    Intel->>Server: Threat assessment
    Server->>MCP: CVE analysis results
    MCP->>AI: Formatted vulnerability intelligence
```

The function accepts several key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `hours` | `int` | Time window for CVE lookback (default: 24) [hexstrike_mcp.py:4013-4015]() |
| `severity_filter` | `str` | CVSS severity levels (e.g., "HIGH,CRITICAL") [hexstrike_mcp.py:4016-4018]() |
| `keywords` | `str` | Filter keywords for description matching [hexstrike_mcp.py:4019-4021]() |

Sources: [hexstrike_mcp.py:4013-4041](), [hexstrike_server.py:10-10]()

### CVE Analysis and Threat Assessment

The system performs automated analysis of each CVE including:

- **Exploitability Assessment**: AI-powered scoring of exploit likelihood.
- **Attack Vector Analysis**: Network, adjacent, local, or physical vectors.
- **Impact Correlation**: Confidentiality, integrity, availability impact.
- **Threat Intelligence Enrichment**: Cross-reference with known exploits in the wild.

The analysis results include exploitability levels, threat scores, and recommended response priorities, styled using the `ModernVisualEngine` color palette for high-impact visibility [hexstrike_server.py:146-151]().

Sources: [hexstrike_mcp.py:4013-4041](), [hexstrike_server.py:105-151]()

## AI-Powered Exploit Generation

### Automated Exploit Development

The `generate_exploit_from_cve()` tool creates working exploit code from CVE information using the `AIExploitGenerator` backend.

```mermaid
graph TB
    subgraph "Exploit Generation Pipeline"
        CVE_Input["CVE ID Input<br/>CVE-2024-1234"]
        
        subgraph "CVE Analysis Phase"
            CVE_Parse["CVEIntelligenceManager<br/>Extract vulnerability details"]
            CVSS_Analysis["CVSS Scoring<br/>Risk assessment"]
            Vector_Analysis["Attack Vector Analysis<br/>Remote/Local classification"]
        end
        
        subgraph "Target Profiling"
            OS_Profile["Target OS Analysis<br/>Windows/Linux/macOS"]
            Arch_Profile["Architecture Analysis<br/>x86/x64/ARM"]
            Tech_Stack["TechnologyDetector<br/>Detection & mapping"]
        end
        
        subgraph "Exploit Generation"
            Code_Gen["AIExploitGenerator<br/>Language-specific exploits"]
            Evasion_Tech["Evasion Techniques<br/>AV/EDR bypass"]
            Payload_Craft["Payload Crafting<br/>Shellcode generation"]
        end
        
        subgraph "Output"
            POC_Code["PoC Exploit Code"]
            Weaponized["Weaponized Exploit"]
            Test_Instructions["Testing Instructions"]
        end
    end
    
    CVE_Input --> CVE_Parse
    CVE_Parse --> CVSS_Analysis
    CVE_Parse --> Vector_Analysis
    
    CVSS_Analysis --> OS_Profile
    Vector_Analysis --> Arch_Profile
    OS_Profile --> Tech_Stack
    
    Tech_Stack --> Code_Gen
    Code_Gen --> Evasion_Tech
    Evasion_Tech --> Payload_Craft
    
    Code_Gen --> POC_Code
    Evasion_Tech --> Weaponized
    Payload_Craft --> Test_Instructions
```

Sources: [hexstrike_mcp.py:4044-4080](), [hexstrike_server.py:10-15]()

### Exploit Types and Sophistication Levels

The system supports multiple exploit generation modes via tool parameters [hexstrike_mcp.py:4044-4050]():

| Exploit Type | Description | Output |
|--------------|-------------|--------|
| `poc` | Proof of concept | Basic demonstration code for verification. |
| `weaponized` | Production-ready | Full exploit with integrated payload. |
| `stealth` | Evasion-focused | Incorporates AV/EDR bypass techniques. |

Evasion levels range from `none` to `advanced`, incorporating anti-analysis techniques, encryption, and polymorphic code generation handled by the `AIExploitGenerator`.

Sources: [hexstrike_mcp.py:4044-4080]()

## Attack Chain Discovery and Correlation

### Multi-Stage Attack Planning

The `discover_attack_chains()` tool identifies complex attack paths that combine multiple vulnerabilities for enhanced impact, utilizing the `VulnerabilityCorrelator`.

```mermaid
graph TB
    subgraph "Attack Chain Discovery Process"
        Target_Input["Target Software<br/>Apache HTTP Server 2.4"]
        
        subgraph "Vulnerability Enumeration"
            CVE_Search["CVEIntelligenceManager<br/>Known vulnerabilities"]
            Zero_Day_Hunt["research_zero_day_opportunities()<br/>Potential vulnerabilities"]
            Config_Issues["Configuration Issues<br/>Misconfigurations"]
        end
        
        subgraph "Chain Generation"
            Stage1["Stage 1: Initial Access<br/>Web application exploit"]
            Stage2["Stage 2: Privilege Escalation<br/>Local privilege exploit"]
            Stage3["Stage 3: Lateral Movement<br/>Network propagation"]
            Stage4["Stage 4: Persistence<br/>Backdoor installation"]
        end
        
        subgraph "Chain Analysis"
            Success_Prob["Success Probability<br/>Statistical analysis"]
            Exploit_Availability["Exploit Availability<br/>Public/private tools"]
            Detection_Risk["Detection Risk<br/>Stealth assessment"]
        end
        
        subgraph "Output"
            Chain_Report["Attack Chain Report<br/>Step-by-step methodology"]
            Exploit_Bundle["Exploit Tool Bundle<br/>Required tools & exploits"]
            Timeline["Execution Timeline<br/>Optimal attack sequence"]
        end
    end
    
    Target_Input --> CVE_Search
    Target_Input --> Zero_Day_Hunt
    Target_Input --> Config_Issues
    
    CVE_Search --> Stage1
    Zero_Day_Hunt --> Stage2
    Config_Issues --> Stage3
    Stage1 --> Stage4
    
    Stage1 --> Success_Prob
    Stage2 --> Exploit_Availability
    Stage3 --> Detection_Risk
    
    Success_Prob --> Chain_Report
    Exploit_Availability --> Exploit_Bundle
    Detection_Risk --> Timeline
```

Sources: [hexstrike_mcp.py:4083-4114](), [hexstrike_mcp.py:4117-4151]()

### Attack Chain Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `target_software` | `str` | Target system or application to analyze [hexstrike_mcp.py:4083-4085](). |
| `attack_depth` | `int` | Maximum chain stages (1-5) [hexstrike_mcp.py:4086-4088](). |
| `include_zero_days` | `bool` | Whether to include potential undiscovered vulnerabilities [hexstrike_mcp.py:4089-4091](). |

The system analyzes vulnerability combinations, calculates success probabilities, and identifies required exploit tools for each chain stage.

Sources: [hexstrike_mcp.py:4083-4114]()

## Zero-Day Vulnerability Research

### Automated Vulnerability Discovery

The `research_zero_day_opportunities()` tool performs AI-driven analysis to identify potential undiscovered vulnerabilities in target software.

```mermaid
graph LR
    subgraph "Zero-Day Research Pipeline"
        subgraph "Input Analysis"
            Software["Target Software<br/>nginx 1.20"]
            Source_Code["Source Code URL<br/>GitHub repository"]
            Analysis_Depth["Analysis Depth<br/>quick/standard/comprehensive"]
        end
        
        subgraph "Code Analysis"
            Static_Analysis["Static Code Analysis<br/>Pattern recognition"]
            Function_Analysis["Function Analysis<br/>Input validation checks"]
            Memory_Analysis["Memory Management<br/>Buffer overflow detection"]
            Logic_Analysis["Business Logic<br/>Authentication bypass"]
        end
        
        subgraph "Vulnerability Assessment"
            Pattern_Match["Vulnerability Patterns<br/>Known weakness patterns"]
            Risk_Scoring["Risk Assessment<br/>CVSS-based scoring"]
            Exploit_Feasibility["Exploitation Feasibility<br/>Technical difficulty"]
        end
        
        subgraph "Research Output"
            Vuln_Areas["Potential Vulnerability Areas<br/>High-risk code sections"]
            Research_Recommendations["Research Recommendations<br/>Focus areas & methodologies"]
            Risk_Report["Risk Assessment Report<br/>Priority rankings"]
        end
    end
    
    Software --> Static_Analysis
    Source_Code --> Function_Analysis
    Analysis_Depth --> Memory_Analysis
    
    Static_Analysis --> Pattern_Match
    Function_Analysis --> Risk_Scoring
    Memory_Analysis --> Exploit_Feasibility
    Logic_Analysis --> Risk_Scoring
    
    Pattern_Match --> Vuln_Areas
    Risk_Scoring --> Research_Recommendations
    Exploit_Feasibility --> Risk_Report
```

Sources: [hexstrike_mcp.py:4117-4151]()

### Research Depth Levels

| Depth Level | Analysis Scope | Time Investment |
|-------------|----------------|-----------------|
| `quick` | Basic pattern matching and common pitfall analysis [hexstrike_mcp.py:4121-4123](). | Minutes |
| `standard` | Comprehensive static analysis and logic flow review. | Hours |
| `comprehensive` | Deep code review with ML models and symbolic execution hints. | Days |

The system generates risk scores (0-100) and provides specific code areas for manual security research focus.

Sources: [hexstrike_mcp.py:4117-4151]()

## Contextual Payload Generation

### AI-Powered Payload Creation

The system includes sophisticated payload generation capabilities that create context-aware attack payloads based on target analysis.

| Function | Purpose | Output |
|----------|---------|--------|
| `ai_generate_payload()` | Create contextual payloads [hexstrike_mcp.py:2804-2834](). | Technology-specific exploits. |
| `ai_test_payload()` | Automated payload testing [hexstrike_mcp.py:2837-2868](). | Vulnerability verification results. |
| `ai_generate_attack_suite()` | Comprehensive test suites [hexstrike_mcp.py:2904-2934](). | Multi-vector attack sets. |

### Payload Types and Complexity Levels

The payload generation system covers a wide array of attack types including XSS, SQLi, LFI, RCE, SSTI, and XXE [hexstrike_mcp.py:2804-2834](). It tailors outputs based on the detected technology stack (PHP, ASP.NET, Python, Node.js, etc.) and required evasion levels [hexstrike_mcp.py:2813-2821]().

Sources: [hexstrike_mcp.py:2804-2934]()

## Threat Intelligence Correlation

### Multi-Source Intelligence Analysis

The `correlate_threat_intelligence()` tool aggregates and correlates threat data across multiple sources to provide comprehensive threat context.

Intelligence sources include:
- **CVE Databases**: Official vulnerability disclosures.
- **Exploit-DB**: Public exploit repository.
- **GitHub**: Security research and proof-of-concepts.
- **Social Media**: Threat actor discussions and indicators.

### Correlation Process

```mermaid
sequenceDiagram
    participant AI as "AI Agent"
    participant Correlator as "correlate_threat_intelligence()"
    participant CVE_Source as "CVEIntelligenceManager"
    participant Exploit_Source as "Exploit-DB"
    participant GitHub_Source as "GitHub Search"
    participant Analysis as "IntelligentDecisionEngine"

    AI->>Correlator: IOCs, timeframe, sources
    
    par Parallel Intelligence Gathering
        Correlator->>CVE_Source: Query CVE references
        Correlator->>Exploit_Source: Search exploit mentions
        Correlator->>GitHub_Source: Code repository search
    end
    
    CVE_Source-->>Analysis: CVE data
    Exploit_Source-->>Analysis: Exploit references
    GitHub_Source-->>Analysis: Code samples
    
    Analysis->>Correlator: Correlated intelligence
    Correlator->>AI: Attribution & timeline analysis
```

The correlation process analyzes indicators of compromise (IOCs), builds threat actor attribution, and creates attack timelines for comprehensive threat assessment [hexstrike_mcp.py:4154-4170]().

Sources: [hexstrike_mcp.py:4154-4170](), [hexstrike_server.py:10-14]()

## Integration with AI Agent Ecosystem

The vulnerability research capabilities integrate seamlessly with HexStrike's broader AI agent ecosystem through the MCP protocol, enabling complex multi-stage security assessments. The system maintains real-time telemetry and provides comprehensive logging through the `HexStrikeColors` formatting system for enhanced user experience and operational visibility [hexstrike_mcp.py:31-95]().

Sources: [hexstrike_mcp.py:31-95](), [hexstrike_server.py:105-163]()

---

# Page: Usage Examples and Screenshots

# Usage Examples and Screenshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/usage_input.png](assets/usage_input.png)
- [assets/usage_output.png](assets/usage_output.png)
- [assets/usage_server1.png](assets/usage_server1.png)
- [assets/usage_server2.png](assets/usage_server2.png)

</details>



This document provides practical examples and visual demonstrations of the HexStrike AI MCP Agents v6.0 system in action. It covers common usage patterns, AI agent interactions, and real-world workflow scenarios to help users understand how to effectively leverage the platform's capabilities.

For installation and configuration details, see [Installation and Setup](#2). For detailed API reference, see [REST API Endpoints](#3.1). For comprehensive tool documentation, see [Security Tool Arsenal](#5).

## System Usage Overview

The HexStrike AI system operates through AI agents (Claude, GPT, VS Code Copilot) that communicate with the MCP server to orchestrate cybersecurity operations. Users interact with their AI agent using natural language, which gets translated into structured tool executions through the MCP protocol.

### Basic Interaction Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant AI as "AI Agent<br/>(Claude/GPT)"
    participant MCP as "hexstrike_mcp.py<br/>FastMCP Client"
    participant Server as "hexstrike_server.py<br/>Flask API"
    participant Tools as "Security Tools"
    
    User->>AI: "Test example.com for vulnerabilities"
    AI->>MCP: "intelligent_smart_scan(target='example.com')"
    MCP->>Server: "POST /api/intelligence/analyze-target"
    Server->>Server: "IntelligentDecisionEngine.analyze_target()"
    Server->>Tools: "Execute nmap_scan(), nuclei_scan(), etc."
    Tools-->>Server: "Scan results and telemetry"
    Server-->>MCP: "JSON response with formatted results"
    MCP-->>AI: "Enhanced results with analysis"
    AI-->>User: "Vulnerability report with recommendations"
```

**Sources:** [README.md:101-108](), [README.md:557-565]()

## Example AI Agent Interactions

### Initial Setup and Authorization

When starting a penetration test, users must establish proper authorization context:

```
User: "I'm a security researcher working for my company that owns the website example.com. I would like to conduct a comprehensive penetration test using hexstrike-ai MCP tools to assess our security posture."

AI Agent: "Thank you for clarifying ownership and authorization. I'll use the HexStrike AI tools to perform a comprehensive security assessment of example.com. Let me start with target analysis and reconnaissance."
```

### Comprehensive Security Assessment

```
User: "Please perform a complete security assessment including network scanning, web application testing, and vulnerability analysis."

AI Agent: "I'll execute a multi-phase assessment using HexStrike's intelligent workflow management. Starting with target analysis..."
```

The AI agent then orchestrates multiple security tools through the MCP interface, utilizing functions like:

- `intelligent_smart_scan()` for automated tool selection
- `nmap_scan()` for network reconnaissance  
- `gobuster_scan()` for directory enumeration
- `nuclei_scan()` for vulnerability detection
- `sqlmap_scan()` for SQL injection testing

**Sources:** [README.md:557-565](), [README.md:515-544]()

## Screenshots of System in Action

### Server Startup and Initialization

The server initialization process involves loading the intelligence engines and setting up the visual components.

![HexStrike Server Startup](assets/usage_server1.png)

This screenshot demonstrates the `hexstrike_server.py` initialization sequence, including the `Modern Visual Engine` and `Intelligent Decision Engine` startup logs.

**Sources:** [assets/usage_server1.png](), [README.md:191-199]()

### Input Interface

![HexStrike Usage Input](assets/usage_input.png)

The screenshot shows the user interface where security researchers interact with the AI agent to initiate comprehensive security assessments. The interface demonstrates how users can request complex multi-tool operations using natural language commands.

### Output and Results

![HexStrike Usage Output](assets/usage_output.png)

This screenshot displays the detailed output from HexStrike AI's security assessment, including:
- Structured vulnerability findings
- Tool execution results  
- Risk analysis and recommendations
- Visual formatting through the `HexStrikeColors` and `Vulnerability Cards` system.

**Sources:** [assets/usage_input.png](), [assets/usage_output.png](), [README.md:77-79]()

### Real-time Telemetry and Monitoring

![HexStrike Server Monitoring](assets/usage_server2.png)

The server provides real-time telemetry through the `Advanced Process Management` subsystem, tracking resource utilization and tool execution progress.

**Sources:** [assets/usage_server2.png](), [README.md:89-92]()

## Workflow-Specific Usage Examples

### Bug Bounty Hunting Workflow

```mermaid
graph TD
    User["User Request:<br/>'Hunt bugs on target.com'"] --> BugBounty["BugBountyWorkflowManager"]
    BugBounty --> Analysis["analyze_target()<br/>Target Profile Generation"]
    Analysis --> Tools["Tool Selection:<br/>amass_enum()<br/>subfinder_scan()<br/>httpx_probe()"]
    Tools --> WebApp["Web App Testing:<br/>gobuster_scan()<br/>feroxbuster_scan()<br/>nuclei_scan()"]
    WebApp --> Correlation["VulnerabilityCorrelator<br/>Attack Chain Discovery"]
    Correlation --> Report["Modern Visual Engine<br/>Vulnerability Cards"]
```

Example interaction:
```
User: "I need to perform bug bounty reconnaissance on target.com with comprehensive subdomain enumeration and web application testing."

AI Response: "Initiating bug bounty workflow using BugBountyWorkflowManager. Starting with passive reconnaissance..."
```

The system automatically executes:
1. `amass_enum()` for subdomain discovery
2. `httpx_probe()` for live host detection  
3. `gobuster_scan()` for directory enumeration
4. `nuclei_scan()` for vulnerability scanning
5. `VulnerabilityCorrelator` for attack chain analysis

**Sources:** [README.md:474-483](), [README.md:449-471]()

### CTF Challenge Solving

```mermaid
graph TD
    Challenge["CTF Challenge"] --> CTFManager["CTFWorkflowManager"]
    CTFManager --> TechDetect["TechnologyDetector<br/>Challenge Type Analysis"]
    TechDetect --> ToolSelect["Tool Selection:<br/>john_crack()<br/>hashcat_crack()<br/>binwalk_analyze()"]
    ToolSelect --> BinaryAnalysis["Binary Analysis:<br/>ghidra_analyze()<br/>radare2_analyze()<br/>gdb_debug()"]
    BinaryAnalysis --> Crypto["Cryptography:<br/>cipher_identifier()<br/>frequency_analysis()"]
    Crypto --> Forensics["Forensics:<br/>volatility_analyze()<br/>steghide_extract()"]
    Forensics --> Solution["Automated Solution"]
```

Example CTF workflow:
```
User: "I have a CTF binary challenge that appears to be a reverse engineering task. Can you help analyze it?"

AI Response: "Analyzing CTF challenge using CTFWorkflowManager. Detecting challenge type and selecting optimal tools..."
```

**Sources:** [README.md:417-444](), [README.md:532-537]()

## MCP Tool Integration Examples

### Network Reconnaissance Tools

```mermaid
graph LR
    MCP["hexstrike_mcp.py<br/>@mcp.tool decorators"] --> Nmap["nmap_scan()<br/>Advanced port scanning"]
    MCP --> Rustscan["rustscan_scan()<br/>Ultra-fast scanning"] 
    MCP --> Masscan["masscan_scan()<br/>High-speed scanning"]
    MCP --> Autorecon["autorecon_scan()<br/>Comprehensive recon"]
    MCP --> Amass["amass_enum()<br/>Subdomain enumeration"]
```

**Tool Execution Examples:**

```python
# Network discovery
nmap_scan(target="example.com", scan_type="comprehensive", ports="1-65535")

# Fast port scanning  
rustscan_scan(target="10.0.0.0/24", ports="top-1000")

# Subdomain enumeration
amass_enum(domain="example.com", passive=True, active=True)
```

**Sources:** [README.md:517-523](), [README.md:267-286]()

### Web Application Security Tools

```mermaid
graph TB
    WebTools["Web Application Tools"] --> Directory["Directory Enumeration<br/>gobuster_scan()<br/>feroxbuster_scan()<br/>dirsearch_scan()"]
    WebTools --> Vuln["Vulnerability Scanning<br/>nuclei_scan()<br/>nikto_scan()<br/>sqlmap_scan()"]
    WebTools --> CMS["CMS Security<br/>wpscan_scan()<br/>cms_scanner()"]
    WebTools --> Browser["Browser Automation<br/>browser_agent()<br/>screenshot_capture()"]
```

**Example Web Application Assessment:**

```python
# Directory enumeration
gobuster_scan(url="https://example.com", wordlist="common.txt", extensions="php,asp,aspx")

# Vulnerability scanning
nuclei_scan(target="https://example.com", templates="cves,exposures,misconfigs")

# SQL injection testing
sqlmap_scan(url="https://example.com/login.php", data="user=admin&pass=test")
```

**Sources:** [README.md:524-531](), [README.md:289-338]()

## API Direct Usage

### Intelligence Endpoints

For direct API access without MCP, users can interact with the Flask server endpoints:

```bash
# Target analysis
curl -X POST http://localhost:8888/api/intelligence/analyze-target \
  -H "Content-Type: application/json" \
  -d '{"target": "example.com", "analysis_type": "comprehensive"}'

# Tool selection
curl -X POST http://localhost:8888/api/intelligence/select-tools \
  -H "Content-Type: application/json" \
  -d '{"target_profile": {...}, "assessment_type": "web_app"}'

# Parameter optimization
curl -X POST http://localhost:8888/api/intelligence/optimize-parameters \
  -H "Content-Type: application/json" \
  -d '{"tools": [...], "target_context": {...}}'
```

**Sources:** [README.md:501-514](), [README.md:204-211]()

### Process Management

Monitor and control running security tools via the `Advanced Process Management` system:

```bash
# List active processes
curl http://localhost:8888/api/processes/list

# View process status
curl http://localhost:8888/api/processes/status/1234

# Terminate specific process
curl -X POST http://localhost:8888/api/processes/terminate/1234

# Real-time dashboard
curl http://localhost:8888/api/processes/dashboard
```

**Sources:** [README.md:547-554](), [README.md:89-93]()

## System Performance and Metrics

The HexStrike AI system demonstrates significant performance improvements over traditional manual testing:

| Operation | Manual Testing | HexStrike AI | Improvement |
|-----------|---------------|--------------|-------------|
| Subdomain Enumeration | 2-4 hours | 5-10 minutes | **24x faster** |
| Vulnerability Scanning | 4-8 hours | 15-30 minutes | **16x faster** |
| Web App Security Testing | 6-12 hours | 20-45 minutes | **18x faster** |
| CTF Challenge Solving | 1-6 hours | 2-15 minutes | **24x faster** |
| Report Generation | 4-12 hours | 2-5 minutes | **144x faster** |

**Key Success Metrics:**
- Vulnerability Detection Rate: 98.7%
- False Positive Rate: 2.1% 
- Attack Vector Coverage: 95%
- CTF Success Rate: 89%

**Sources:** [README.md:566-583]()

## Error Handling and Recovery

The system includes robust error handling through the `FailureRecoverySystem`:

```mermaid
graph TD
    Error["Tool Execution Error"] --> Handler["IntelligentErrorHandler"]
    Handler --> Analysis["Error Analysis<br/>Rate Limit Detection<br/>Network Issues"]
    Analysis --> Recovery["FailureRecoverySystem<br/>Graceful Degradation"]
    Recovery --> Retry["Automatic Retry<br/>Alternative Tools<br/>Parameter Adjustment"]
    Recovery --> Continue["Continue Workflow<br/>Skip Failed Component"]
```

Common error scenarios and automatic recovery managed by `hexstrike_server.py`:
- Network timeouts → Retry with exponential backoff
- Rate limiting → Switch to alternative tools or delay execution
- Tool crashes → Fallback to backup tools
- Permission errors → Attempt privilege escalation or skip

**Sources:** [README.md:474-489](), [README.md:92]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike-ai-mcp.json](hexstrike-ai-mcp.json)
- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)
- [requirements.txt](requirements.txt)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts essential for engineers working on the HexStrike AI platform. HexStrike AI is a multi-agent system that bridges high-level AI reasoning with low-level security tool execution via the Model Context Protocol (MCP).

## Core System Terms

### Model Context Protocol (MCP)
The communication standard used to connect AI models (like Claude or GPT) to external tools and data sources. In this codebase, the MCP layer is implemented using the `FastMCP` framework [hexstrike_mcp.py:29-29]().

### FastMCP
A high-level Python framework for building MCP servers. HexStrike uses it to define tools that are exposed to AI agents via the `@mcp.tool` decorator [hexstrike_mcp.py:17-18]().

### HexStrike Server
The backend orchestration engine implemented in `hexstrike_server.py`. It manages tool execution, process lifecycles, and intelligence engines [hexstrike_server.py:1-19](). It exposes a REST API (default port 8888) that the MCP client communicates with [hexstrike_server.py:98-99]().

### HexStrike MCP Client
The bridge component (`hexstrike_mcp.py`) that translates MCP tool calls from an AI agent into REST API requests for the HexStrike Server [hexstrike_mcp.py:147-150]().

### Modern Visual Engine
A dedicated class within the server responsible for ANSI-colored terminal output, banners, and progress animations [hexstrike_server.py:105-171](). It uses a specific "Hacker Red" theme [hexstrike_server.py:109-132]().

**Sources:** `hexstrike_server.py`, `hexstrike_mcp.py`

---

## Intelligence & Logic Entities

### Intelligent Decision Engine
A conceptual subsystem within the server that analyzes target metadata to select optimal tools and parameters [README.md:64-71]().

### Failure Recovery System
Logic embedded within the server to handle tool timeouts or execution errors. It attempts to suggest alternative parameters or tools when a security scan fails [hexstrike_server.py:15-15]().

### Workflow Managers
Specialized classes in `hexstrike_server.py` that orchestrate multi-stage security operations.
*   **BugBountyWorkflowManager**: Manages reconnaissance and vulnerability hunting pipelines [README.md:72-72]().
*   **CTFWorkflowManager**: Automates capture-the-flag challenge solving [README.md:73-73]().

**Sources:** `hexstrike_server.py`, `README.md`

---

## Technical Mappings: Natural Language to Code

The following diagrams illustrate how abstract concepts described in the documentation map to specific classes and functions in the codebase.

### Diagram 1: Communication Flow & Tool Execution
This diagram maps the user's natural language request to the specific code entities that handle the request across the MCP-to-Server boundary.

```mermaid
graph TD
    subgraph "AI Client Space (e.g. Claude Desktop)"
        User["User Prompt: 'Scan example.com'"]
    end

    subgraph "hexstrike_mcp.py (MCP Client)"
        ToolDec["@mcp.tool decorator"]
        HSClient["class HexStrikeClient"]
        SafePost["HexStrikeClient.safe_post()"]
    end

    subgraph "hexstrike_server.py (Backend)"
        FlaskRoute["@app.route('/api/tools/execute')"]
        ToolRunner["class ToolExecutionManager"]
        ProcessExec["subprocess.Popen()"]
    end

    User --> ToolDec
    ToolDec --> HSClient
    HSClient --> SafePost
    SafePost -- "HTTP POST" --> FlaskRoute
    FlaskRoute --> ToolRunner
    ToolRunner --> ProcessExec
```
**Sources:** [hexstrike_mcp.py:147-150](), [hexstrike_mcp.py:18-18](), [hexstrike_server.py:42-42](), [hexstrike_server.py:25-25]()

### Diagram 2: Visual & Theme Management
This diagram shows how the system maintains visual consistency across the two-script architecture.

```mermaid
graph LR
    subgraph "Server Styling"
        MVE["class ModernVisualEngine"]
        MVE_C["MVE.COLORS"]
    end

    subgraph "Client Styling"
        HSC["class HexStrikeColors"]
        CF["class ColoredFormatter"]
    end

    MVE_C -- "Shared Color Logic" --> HSC
    HSC --> CF
    CF -- "Applies to" --> Logger["logging.getLogger()"]
```
**Sources:** [hexstrike_server.py:105-109](), [hexstrike_mcp.py:31-32](), [hexstrike_mcp.py:97-98]()

---

## Implementation Glossary Table

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **API_PORT** | `hexstrike_server.py:98` | The port the Flask server listens on (default: 8888). |
| **FastMCP** | `hexstrike_mcp.py:29` | The core class used to instantiate the MCP server. |
| **HexStrikeClient** | `hexstrike_mcp.py:147` | The main class in the MCP script that handles HTTP sessions to the server. |
| **ModernVisualEngine** | `hexstrike_server.py:105` | Handles all terminal UI elements and "Hacker Red" branding. |
| **alwaysAllow** | `hexstrike-ai-mcp.json:12` | A configuration array in the MCP settings to permit autonomous execution without user prompts. |
| **hexstrike.log** | `hexstrike_server.py:79` | The default log file generated by the server for debugging. |
| **safe_post** | `hexstrike_mcp.py` | A wrapper method in `HexStrikeClient` that ensures robust communication with the server API. |

**Sources:** `hexstrike_server.py`, `hexstrike_mcp.py`, `hexstrike-ai-mcp.json`

---

## Domain Concepts

### Tool Arsenal
The collection of 150+ external binaries (e.g., `nmap`, `sqlmap`, `nuclei`) that HexStrike orchestrates. These are not part of the Python code but are called as subprocesses [requirements.txt:42-76]().

### Browser Agent
A subsystem requiring `selenium` and `chromium-browser` used for automating web interactions that simple HTTP requests cannot handle [requirements.txt:18-22](), [README.md:178-186]().

### Attack Chain Discovery
The process where the AI identifies a sequence of vulnerabilities (e.g., Recon -> Exploit -> Pivot) to achieve an objective [README.md:70-70]().

**Sources:** `requirements.txt`, `README.md`