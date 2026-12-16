<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Security & Threat Intelligence · fetched 2026-11-19 -->

# Security & Threat Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-th.md](README-th.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This page documents MCP servers that provide security analysis, threat intelligence, vulnerability scanning, and security research capabilities. These servers enable AI models to interact with security tools, vulnerability databases, threat intelligence platforms, and binary analysis frameworks.

For general monitoring and observability tools, see [Monitoring & Observability](#3.5.3). For security-focused cloud platform integrations, see [Cloud Platforms](#3.4.1).

## Overview

Security & Threat Intelligence MCP servers bridge AI assistants with the cybersecurity ecosystem, enabling automated vulnerability analysis, threat detection, code security scanning, and binary reverse engineering. These servers provide programmatic access to industry-standard security platforms and databases through standardized MCP interfaces.

The security servers in this category fall into six primary domains:

1. **Threat Intelligence Platforms** - APIs for accessing threat actor data, IOCs, and security research
2. **Vulnerability Databases** - CVE lookups, vulnerability tracking, and exploit databases  
3. **Binary Analysis & Reverse Engineering** - Integration with disassemblers and decompilers
4. **OSINT & Reconnaissance** - Username enumeration, DNS fuzzing, network scanning
5. **Code Security Scanning** - Dependency auditing, static analysis, vulnerability detection
6. **Authentication & Access Control** - Secure credential management and MFA integration

Sources: [README.md:111](), [README.md:513-529]()

## Security Intelligence Ecosystem Architecture

The following diagram illustrates the complete security intelligence workflow, from threat intelligence gathering through vulnerability analysis to binary reverse engineering.

```mermaid
graph TB
    subgraph "AI Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Custom["Custom MCP Clients"]
    end
    
    subgraph "MCP Security Servers"
        subgraph "Threat Intelligence"
            VirusTotal["virustotal<br/>mcp-virustotal<br/>File/URL/IP Analysis"]
            Shodan["shodan<br/>mcp-shodan<br/>Device Search API"]
            ORKL["orkl<br/>MCP_Security<br/>Threat Reports API"]
            ZoomEye["zoomeye<br/>mcp_zoomeye<br/>Network Space Search"]
        end
        
        subgraph "Vulnerability Databases"
            CVESearch["cve-search<br/>cve-search_mcp<br/>CVE Lookup Tools"]
            Intruder["intruder<br/>intruder-mcp<br/>Vulnerability Scanner"]
        end
        
        subgraph "Binary Analysis"
            BinaryNinja["binary_ninja<br/>binary_ninja_mcp<br/>Disassembler API"]
            Ghidra["ghidra<br/>GhidrAssistMCP<br/>31 Analysis Tools"]
        end
        
        subgraph "OSINT Tools"
            DNSTwist["dnstwist<br/>mcp-dnstwist<br/>Domain Fuzzing"]
            Maigret["maigret<br/>mcp-maigret<br/>Username OSINT"]
        end
        
        subgraph "Security Auditing"
            SecurityAudit["security-audit<br/>mcp-security-audit<br/>npm Dependency Scanner"]
            AIMGuard["aim-guard<br/>AIM-Guard-MCP<br/>Content Analysis"]
        end
        
        subgraph "Authentication"
            Authenticator["authenticator<br/>authenticator_mcp<br/>MFA/TOTP Integration"]
        end
    end
    
    subgraph "External Security Services"
        VTCloud["VirusTotal Cloud<br/>AV Engines & Sandboxes"]
        ShodanDB["Shodan Database<br/>IoT/Network Devices"]
        NIST["NIST NVD<br/>CVE Database"]
        ORKLPlatform["ORKL Platform<br/>Threat Intelligence"]
        ZoomEyeAPI["ZoomEye API<br/>Cyberspace Assets"]
        IntruderAPI["Intruder API<br/>Vulnerability Scanning"]
    end
    
    Claude --> VirusTotal
    Claude --> Shodan
    Claude --> BinaryNinja
    Cursor --> CVESearch
    Cursor --> SecurityAudit
    Custom --> DNSTwist
    
    VirusTotal --> VTCloud
    Shodan --> ShodanDB
    CVESearch --> NIST
    ORKL --> ORKLPlatform
    ZoomEye --> ZoomEyeAPI
    Intruder --> IntruderAPI
    
    BinaryNinja -.Local Binary Files.-> LocalFiles[("Local Binaries<br/>.exe, .dll, .so")]
    Ghidra -.Local Binary Files.-> LocalFiles
    
    SecurityAudit -.package.json.-> LocalCode[("Local Codebase<br/>package.json<br/>node_modules")]
```

**Diagram 1: Security Intelligence Ecosystem**

This diagram shows the complete security intelligence workflow from AI clients through MCP servers to external security services and local analysis targets.

Sources: [README.md:513-529]()

## Threat Intelligence Platforms

Threat intelligence MCP servers provide access to commercial and open-source threat intelligence platforms, enabling AI assistants to query indicators of compromise (IOCs), threat actor profiles, and security research data.

### VirusTotal Integration

The VirusTotal MCP server ([BurtTheCoder/mcp-virustotal](https://github.com/BurtTheCoder/mcp-virustotal)) provides tools for querying the VirusTotal API, which aggregates results from 70+ antivirus engines and URL/domain scanning services.

**Key Capabilities:**
- **URL Scanning** - Submit URLs for multi-engine analysis
- **File Hash Analysis** - Query reputation of file hashes (MD5, SHA1, SHA256)
- **IP Address Reports** - Retrieve geolocation and security intelligence for IPs
- **Domain Intelligence** - Historical and current domain reputation data

**Transport:** TypeScript (📇), Cloud (☁️), Windows (🪟)

Sources: [README.md:522]()

### Shodan Integration

The Shodan MCP server ([BurtTheCoder/mcp-shodan](https://github.com/BurtTheCoder/mcp-shodan)) exposes Shodan's search engine for Internet-connected devices, including IoT systems, industrial control systems, and misconfigured services.

**Available Tools:**
- **IP Lookup** - Device information, open ports, running services
- **Device Search** - Query devices by service type, location, organization
- **DNS Lookup** - Reverse DNS and subdomain enumeration
- **CVE Query** - Search Shodan CVEDB for vulnerability information
- **CPE Lookup** - Common Platform Enumeration product identification

**Transport:** TypeScript (📇), Cloud (☁️), Windows (🪟)

Sources: [README.md:521]()

### ORKL Threat Intelligence

The ORKL MCP server ([fr0gger/MCP_Security](https://github.com/fr0gger/MCP_Security)) provides access to ORKL's curated threat intelligence platform, focusing on threat actor tracking and behavior analysis.

**Features:**
- Threat actor profile retrieval
- Campaign and operation tracking
- Threat behavior analysis
- Intelligence source attribution

**Transport:** TypeScript (📇), Cloud (☁️), Security-focused (🛡️)

Sources: [README.md:523]()

### ZoomEye Network Search

The ZoomEye MCP server ([zoomeye-ai/mcp_zoomeye](https://github.com/zoomeye-ai/mcp_zoomeye)) enables searching global cyberspace assets through ZoomEye's search engine, similar to Shodan but with emphasis on Chinese internet infrastructure.

**Transport:** TypeScript (📇), Cloud (☁️)

Sources: [README.md:525]()

## Vulnerability Databases & Scanning

Vulnerability-focused MCP servers provide access to CVE databases and active vulnerability scanning platforms.

### CVE-Search Integration

The CVE-Search MCP server ([roadwy/cve-search_mcp](https://github.com/roadwy/cve-search_mcp)) provides tools for querying the Common Vulnerabilities and Exposures (CVE) database and related vulnerability information.

**Core Functions:**
- CVE information lookup by CVE-ID
- Vulnerability product information queries
- CVSS score analysis
- Patch availability tracking

**Transport:** Python (🐍), Local (🏠)

Sources: [README.md:527]()

### Intruder Vulnerability Scanner

The Intruder MCP server ([intruder-io/intruder-mcp](https://github.com/intruder-io/intruder-mcp)) integrates with Intruder's cloud-based vulnerability scanning platform for infrastructure security assessment.

**Capabilities:**
- Infrastructure vulnerability identification
- Security issue prioritization
- Remediation guidance
- Scan scheduling and management

**Transport:** Python (🐍), Cloud (☁️)

Sources: [README.md:528]()

### NPM Security Auditing

The Security Audit MCP server ([qianniuspace/mcp-security-audit](https://github.com/qianniuspace/mcp-security-audit)) audits npm package dependencies for known security vulnerabilities with built-in remote npm registry integration.

**Features:**
- Real-time npm package vulnerability checks
- Dependency tree analysis
- CVE mapping for JavaScript packages
- Severity scoring and recommendations

**Transport:** TypeScript (📇), Cloud (☁️), Security-focused (🛡️)

Sources: [README.md:524]()

## Binary Analysis & Reverse Engineering

Binary analysis MCP servers provide AI-assisted reverse engineering capabilities by integrating with professional disassemblers and decompilers.

```mermaid
graph LR
    subgraph "Analysis Workflow"
        BinaryFile["Binary File<br/>.exe, .dll, .elf"]
        
        subgraph "Binary Ninja Analysis"
            BNServer["binary_ninja_mcp<br/>MCP Server"]
            BNAPI["Binary Ninja API<br/>Disassembly Engine"]
            BNTools["Analysis Tools:<br/>- Disassembly<br/>- Decompilation<br/>- Control Flow<br/>- Data Flow"]
        end
        
        subgraph "Ghidra Analysis"
            GhidraServer["GhidrAssistMCP<br/>Native Java Server"]
            GhidraEngine["Ghidra Engine<br/>NSA Framework"]
            GhidraTools["31 Tools:<br/>- Function Analysis<br/>- String Extraction<br/>- Symbol Resolution<br/>- Graph Generation"]
        end
    end
    
    subgraph "AI Assistant"
        Claude["Claude/Cursor<br/>Code Analysis"]
    end
    
    BinaryFile --> BNServer
    BinaryFile --> GhidraServer
    
    BNServer --> BNAPI
    BNAPI --> BNTools
    
    GhidraServer --> GhidraEngine
    GhidraEngine --> GhidraTools
    
    BNTools --> Claude
    GhidraTools --> Claude
    
    Claude -.Queries & Commands.-> BNServer
    Claude -.Queries & Commands.-> GhidraServer
```

**Diagram 2: Binary Analysis Integration Architecture**

Sources: [README.md:518](), [README.md:519]()

### Binary Ninja Integration

The Binary Ninja MCP server ([Vector35/binaryninja-mcp](https://github.com/Vector35/binaryninja-mcp)) provides a bridge between AI assistants and Binary Ninja's commercial reverse engineering platform.

**Key Features:**
- Disassembly and decompilation APIs
- Control flow graph analysis
- Cross-reference tracking
- Custom architecture support
- Plugin ecosystem integration

**Implementation Details:**
- Python-based MCP server (`binary_ninja_mcp`)
- Requires Binary Ninja license
- Local execution (🏠)
- Cross-platform support (🍎 🪟 🐧)

Sources: [README.md:518]()

### Ghidra Integration

The Ghidra MCP server ([jtang613/GhidrAssistMCP](https://github.com/jtang613/GhidrAssistMCP)) is a native Java implementation providing 31 analysis tools with graphical configuration and logging.

**Architecture:**
- Native Ghidra plugin (Java ☕)
- No external dependencies required
- GUI configuration interface
- Comprehensive logging system

**Available Tools (31 Total):**
- Function analysis and extraction
- String and constant identification
- Symbol table management
- Call graph generation
- Data type reconstruction
- Script execution framework

**Transport:** Java (☕), Local (🏠)

Sources: [README.md:519]()

## OSINT & Reconnaissance Tools

OSINT (Open Source Intelligence) MCP servers enable reconnaissance activities including username enumeration, domain fuzzing, and public data gathering.

### DNS Fuzzing with DNSTwist

The DNSTwist MCP server ([BurtTheCoder/mcp-dnstwist](https://github.com/BurtTheCoder/mcp-dnstwist)) integrates the dnstwist tool for detecting domain squatting, phishing, and corporate espionage through DNS fuzzing.

**Capabilities:**
- Domain typosquatting detection
- Homoglyph generation
- Bitsquatting analysis
- DNS resolution verification
- WHOIS data collection

**Use Cases:**
- Brand protection monitoring
- Phishing domain detection
- Trademark infringement identification

**Transport:** TypeScript (📇), Cloud (☁️), Windows (🪟)

Sources: [README.md:517]()

### Username Intelligence with Maigret

The Maigret MCP server ([BurtTheCoder/mcp-maigret](https://github.com/BurtTheCoder/mcp-maigret)) provides OSINT capabilities for username enumeration across social networks and public platforms.

**Features:**
- Username search across 2,500+ websites
- Account presence verification
- Profile link aggregation
- URL analysis for user accounts

**Transport:** TypeScript (📇), Cloud (☁️), Windows (🪟)

Sources: [README.md:520]()

## Security Architecture Patterns

The following diagram illustrates common integration patterns for security MCP servers within development and security workflows.

```mermaid
graph TB
    subgraph "Development Environment"
        IDE["IDE<br/>Cursor/Claude"]
        LocalCode["Local Codebase"]
    end
    
    subgraph "Security Scanning Layer"
        CodeScan["security-audit<br/>npm Auditing"]
        BinAnalysis["binary_ninja_mcp<br/>Binary Analysis"]
        CVELookup["cve-search_mcp<br/>Vulnerability DB"]
    end
    
    subgraph "Threat Intelligence Layer"
        VirusTotal["virustotal<br/>Multi-AV Scanning"]
        Shodan["shodan<br/>Device Intelligence"]
        ORKL["orkl<br/>Threat Actors"]
    end
    
    subgraph "OSINT Layer"
        DNSTwist["dnstwist<br/>Domain Fuzzing"]
        Maigret["maigret<br/>Username OSINT"]
        ZoomEye["zoomeye<br/>Network Recon"]
    end
    
    subgraph "Authentication Layer"
        Auth["authenticator_mcp<br/>MFA/TOTP"]
        AIMGuard["AIM-Guard-MCP<br/>Content Security"]
    end
    
    IDE --> CodeScan
    IDE --> BinAnalysis
    IDE --> CVELookup
    
    LocalCode --> CodeScan
    LocalCode --> BinAnalysis
    
    CodeScan --> VirusTotal
    BinAnalysis --> VirusTotal
    
    IDE --> DNSTwist
    IDE --> Maigret
    
    DNSTwist --> Shodan
    DNSTwist --> ZoomEye
    Maigret --> Shodan
    
    IDE --> Auth
    IDE --> AIMGuard
    
    VirusTotal -.IOC Data.-> ORKL
    Shodan -.Network Intel.-> ORKL
```

**Diagram 3: Security Integration Patterns**

This diagram shows how security MCP servers integrate within typical development and security workflows, from local code analysis through threat intelligence correlation.

Sources: [README.md:513-529]()

## Authentication & Access Control

### Authenticator Integration

The Authenticator MCP server ([firstorderai/authenticator_mcp](https://github.com/firstorderai/authenticator_mcp)) provides secure integration with authenticator applications for multi-factor authentication (MFA) and time-based one-time password (TOTP) generation.

**Security Features:**
- TOTP token generation
- QR code parsing
- Secret key management
- Time synchronization
- Cross-platform support

**Implementation:**
- TypeScript-based (📇)
- Local execution (🏠)
- Platform support: 🍎 🪟 🐧

Sources: [README.md:516]()

### AIM-Guard Content Security

The AIM-Guard MCP server ([AIM-Intelligence/AIM-MCP](https://github.com/AIM-Intelligence/AIM-MCP)) provides security guidance and content analysis specifically designed for AI agents.

**Capabilities:**
- Security policy enforcement
- Content filtering and analysis
- Safe interaction guidelines
- Risk assessment for AI operations

**Transport:** TypeScript (📇), Local (🏠), Cross-platform (🍎 🪟 🐧)

Sources: [README.md:515]()

## Implementation Reference Table

The following table summarizes all security and threat intelligence MCP servers with their key characteristics:

| Server | Repository | Language | Scope | Platform | Primary Function |
|--------|-----------|----------|-------|----------|-----------------|
| **Threat Intelligence** |
| VirusTotal | BurtTheCoder/mcp-virustotal | 📇 TypeScript | ☁️ Cloud | 🪟 Windows | Multi-AV file/URL/IP analysis |
| Shodan | BurtTheCoder/mcp-shodan | 📇 TypeScript | ☁️ Cloud | 🪟 Windows | IoT/device search, CVE queries |
| ORKL | fr0gger/MCP_Security | 📇 TypeScript | ☁️ Cloud | 🛡️ Security | Threat actor intelligence |
| ZoomEye | zoomeye-ai/mcp_zoomeye | 📇 TypeScript | ☁️ Cloud | - | Network space asset search |
| **Vulnerability Management** |
| CVE-Search | roadwy/cve-search_mcp | 🐍 Python | 🏠 Local | - | CVE database queries |
| Intruder | intruder-io/intruder-mcp | 🐍 Python | ☁️ Cloud | - | Infrastructure vuln scanning |
| Security Audit | qianniuspace/mcp-security-audit | 📇 TypeScript | ☁️ Cloud | 🛡️ Security | npm dependency auditing |
| **Binary Analysis** |
| Binary Ninja | Vector35/binaryninja-mcp | 🐍 Python | 🏠 Local | 🍎🪟🐧 | Professional reverse engineering |
| Ghidra | jtang613/GhidrAssistMCP | ☕ Java | 🏠 Local | - | NSA framework, 31 tools |
| **OSINT** |
| DNSTwist | BurtTheCoder/mcp-dnstwist | 📇 TypeScript | ☁️ Cloud | 🪟 Windows | Domain fuzzing, phishing detect |
| Maigret | BurtTheCoder/mcp-maigret | 📇 TypeScript | ☁️ Cloud | 🪟 Windows | Username enumeration 2500+ sites |
| **Authentication** |
| Authenticator | firstorderai/authenticator_mcp | 📇 TypeScript | 🏠 Local | 🍎🪟🐧 | MFA/TOTP integration |
| AIM-Guard | AIM-Intelligence/AIM-MCP | 📇 TypeScript | 🏠 Local | 🍎🪟🐧 | AI agent security guidance |

Sources: [README.md:513-529]()

## Security Considerations

When implementing security and threat intelligence MCP servers, several critical security considerations must be addressed:

### API Key Management

Most threat intelligence platforms (VirusTotal, Shodan, ORKL, ZoomEye) require API keys for authentication. These should be:
- Stored securely using environment variables or secure credential management systems
- Never committed to version control
- Rotated regularly according to platform policies
- Scoped with minimum necessary permissions

### Data Sensitivity

Security analysis often involves sensitive data:
- **Binary files** may contain proprietary code or intellectual property
- **Vulnerability data** should be handled with appropriate confidentiality
- **OSINT results** may contain personal information subject to privacy regulations
- **Threat intelligence** could include classified or restricted information

### Rate Limiting

External security APIs typically enforce rate limits:
- VirusTotal: 4 requests/minute (public API)
- Shodan: 1 request/second (API dependent)
- Implement exponential backoff for rate limit errors
- Cache results when appropriate to minimize API calls

### Local vs. Cloud Execution

Security tools have different execution requirements:

**Local Execution (🏠):**
- Binary Ninja, Ghidra: Require local installation and licenses
- CVE-Search: Can run against local CVE database mirrors
- Authenticator: TOTP generation must be local for security

**Cloud Execution (☁️):**
- VirusTotal, Shodan, ORKL: Always cloud-based
- Security Audit: Can check remote npm registry
- Network reconnaissance tools: Require internet connectivity

### Access Control

MCP servers providing security capabilities should implement:
- **Authentication verification** before exposing sensitive tools
- **Authorization checks** to ensure users have appropriate permissions
- **Audit logging** of all security-related operations
- **Sandboxing** for binary analysis to prevent malware execution

Sources: [README.md:513-529]()

## Usage Patterns

### Vulnerability Research Workflow

```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant CVE as cve-search_mcp
    participant VT as virustotal
    participant Shodan as shodan
    
    AI->>CVE: search_cve("CVE-2024-1234")
    CVE-->>AI: CVE details, CVSS score, affected products
    
    AI->>VT: analyze_hash("abc123def456...")
    VT-->>AI: AV detection: 45/70 engines flagged
    
    AI->>Shodan: search_cve("CVE-2024-1234")
    Shodan-->>AI: 15,234 vulnerable devices found
    
    AI->>Shodan: search_devices("product:Apache version:2.4.49")
    Shodan-->>AI: Device list with IPs and locations
```

**Diagram 4: Vulnerability Research Sequence**

This sequence shows a typical vulnerability research workflow where an AI assistant correlates CVE data, malware analysis, and exposed device information.

### Binary Reverse Engineering Workflow

```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant BN as binary_ninja_mcp
    participant Ghidra as GhidrAssistMCP
    participant VT as virustotal
    
    AI->>VT: analyze_file_hash("malware.exe hash")
    VT-->>AI: Detection: Trojan.Generic (65/70)
    
    AI->>BN: disassemble("malware.exe")
    BN-->>AI: Disassembly, entry point at 0x401000
    
    AI->>BN: decompile_function(0x401000)
    BN-->>AI: Decompiled C code
    
    AI->>Ghidra: extract_strings("malware.exe")
    Ghidra-->>AI: C2 URLs, encryption keys, config data
    
    AI->>Ghidra: generate_call_graph()
    Ghidra-->>AI: Function relationships, API imports
```

**Diagram 5: Binary Analysis Sequence**

This sequence demonstrates AI-assisted malware analysis combining threat intelligence (VirusTotal) with static analysis tools (Binary Ninja and Ghidra).

Sources: [README.md:513-529]()

## Related Pages

- For monitoring and observability tools, see [Monitoring & Observability](#3.5.3)
- For knowledge graph and memory systems that may store security intelligence, see [Knowledge & Memory](#3.5.1)
- For search capabilities across security databases, see [Search & Retrieval](#3.5.2)
- For cloud security integrations, see [Cloud Platforms](#3.4.1)

Sources: [README.md:1-714]()

---

