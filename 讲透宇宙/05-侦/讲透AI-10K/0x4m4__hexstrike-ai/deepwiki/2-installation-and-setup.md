<!-- source: DeepWiki mcp.deepwiki.com · repo 0x4m4/hexstrike-ai · page 2 Installation and Setup · fetched 2026-11-19 -->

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

