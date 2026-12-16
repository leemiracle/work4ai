<!-- source: DeepWiki mcp.deepwiki.com · repo 0x4m4/hexstrike-ai · page 7 Usage Examples and Screenshots · fetched 2026-11-13 -->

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

