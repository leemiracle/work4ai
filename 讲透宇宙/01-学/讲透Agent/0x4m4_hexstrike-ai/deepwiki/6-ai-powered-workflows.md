<!-- source: DeepWiki mcp.deepwiki.com · repo 0x4m4/hexstrike-ai · page 6 AI-Powered Workflows · fetched 2026-11-13 -->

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

