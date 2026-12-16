<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 8 Security · fetched 2026-11-16 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/architecture.md](docs/architecture.md)

</details>



This document outlines the security considerations, potential vulnerabilities, and architectural security controls for the JADX-AI-MCP system. It covers security aspects across the 3-tier architecture, focusing on network isolation, input validation, and the process for reporting vulnerabilities.

## 1. Security Overview

The JADX-AI-MCP system operates as a bridge between a local reverse engineering tool (JADX) and AI models. The security model relies on **Localhost Isolation** and **Process Separation**.

### 1.1 High-Level Security Boundaries

```mermaid
graph TD
    subgraph "External World (Public Internet)"
        LLM_Provider["Claude API / LLM Endpoint"]
    end

    subgraph "Host Machine (Local Environment)"
        subgraph "User Space"
            LLM_Client["LLM Client (Claude Desktop/Cherry Studio)"]
        end

        subgraph "MCP Tier (Python)"
            MCPServer["JADX MCP Server (Python)"]
            FastMCP["FastMCP Framework"]
        end

        subgraph "Data Tier (Java/JADX)"
            Javalin["Javalin Internal API (Port 8650)"]
            JADX_Core["JADX Core Engine"]
            APK["Target APK (Data)"]
        end
    end

    LLM_Client <--> |"stdio / JSON-RPC"| MCPServer
    MCPServer <--> |"HTTP (127.0.0.1 ONLY)"| Javalin
    MCPServer -.-> |"HTTPS (TLS 1.3)"| LLM_Provider
    Javalin <--> JADX_Core
    JADX_Core <--> APK

    style LLM_Provider stroke-dasharray: 5 5
```

Sources: [docs/architecture.md:7-31](), [docs/architecture.md:72-76]()

---

## 2. Network Security Controls

The system implements several layers of network isolation to prevent unauthorized remote access to the decompiled code.

### 2.1 Localhost Binding
The JADX-AI-MCP Java plugin initializes an embedded Javalin server that binds **strictly** to `127.0.0.1` [docs/architecture.md:75-76](). This ensures that the internal API endpoints (which lack authentication) are not exposed to the local area network (LAN) or the public internet.

### 2.2 Proxy Isolation
To prevent sensitive decompilation data from being intercepted by corporate proxies or accidentally routed externally, the Python MCP server configures its HTTP client (`httpx.AsyncClient`) with `trust_env=False` [docs/architecture.md:84-84](). This bypasses OS-level HTTP/HTTPS proxy settings for internal communication between the MCP server and the JADX plugin.

### 2.3 Stdio Integrity
When operating in `stdio` transport mode, the Python server strictly separates communication channels:
- **`stdout`**: Reserved exclusively for JSON-RPC messages [docs/architecture.md:85-86]().
- **`stderr`**: Used for all logging, application banners, and error reporting to prevent protocol corruption or injection of log data into the LLM's command stream [docs/architecture.md:85-86]().

Sources: [docs/architecture.md:74-86]()

---

## 3. Input Validation and Mitigation

The system handles untrusted data from both the APK being analyzed and the LLM generating refactoring suggestions.

| Threat Vector | Mitigation Strategy | Implementation Detail |
| :--- | :--- | :--- |
| **Path Traversal** | Resource Path Validation | Resource paths requested via the API are validated against the APK root to prevent access to the host filesystem [docs/architecture.md:79-79](). |
| **Code Injection** | Java Identifier Validation | Refactoring inputs (new class/method names) are validated against Java naming rules before being applied to the JADX AST [docs/architecture.md:81-81](). |
| **SQL Injection** | Not Applicable | The system does not use a SQL database; state is managed via Java Preferences and JADX Core memory [docs/architecture.md:80-80](). |
| **UI Thread Safety** | EDT Synchronization | To prevent `ConcurrentModificationException` or UI hangs during API-driven data access, the plugin uses `SwingUtilities.invokeLater` for all JADX GUI interactions [docs/architecture.md:45-56](). |

Sources: [docs/architecture.md:42-56](), [docs/architecture.md:78-82]()

---

## 4. Vulnerability Reporting Process

The project maintains a formal policy for security disclosures.

### 4.1 Reporting Mechanism
Vulnerabilities should be reported via **GitHub Security Advisories** rather than public issues.
- **URL**: [https://github.com/zinja-coder/jadx-ai/security/advisories](https://github.com/zinja-coder/jadx-ai/security/advisories) [SECURITY.md:5-5]()
- **Required Info**: Reproduction steps, affected versions, and potential mitigations [SECURITY.md:5-5]().

### 4.2 Response SLA
The maintainers commit to the following timeline:
1.  **Initial Response**: Within 3 working days [SECURITY.md:5-5]().
2.  **Mitigation**: If confirmed, a fix will be applied in the next scheduled release [SECURITY.md:5-5]().

Sources: [SECURITY.md:1-5]()

---

## 5. Data Handling and Privacy

The system processes potentially sensitive intellectual property (decompiled code).

### 5.1 External Data Flow
When a user interacts with an LLM (e.g., Claude), the code snippets retrieved by the MCP tools are sent to the LLM provider's servers. 
- **Encryption**: Communication with the LLM provider is handled by the LLM client (e.g., Claude Desktop) via HTTPS.
- **Retention**: Data retention depends on the LLM provider's Terms of Service.

### 5.2 Persistence
- **Plugin State**: Port configurations are stored in the `Java Preferences` node `com.zin.jadxaimcp` [docs/architecture.md:63-63]().
- **Server State**: The Python server is stateless; configurations are passed via CLI flags at runtime and not persisted to disk by the server itself [docs/architecture.md:66-68]().

Sources: [docs/architecture.md:60-70]()

---

## 6. Security Architecture Mapping

This diagram maps security concepts to specific code components and boundaries.

```mermaid
flowchart LR
    subgraph "External"
        LLM["LLM Provider"]
    end

    subgraph "Python_Process [MCPServer]"
        Client["httpx.AsyncClient (trust_env=False)"]
        Transport["Stdio (stdout/stderr separation)"]
    end

    subgraph "Java_Process [Javalin]"
        Auth["(Implicit) Localhost Only"]
        Validation["Input Validation (Refactoring/Paths)"]
        EDT["EDT Thread Marshalling"]
    end

    LLM <--- TLS ---> Client
    Client <--- Loopback ---> Auth
    Transport <--- JSON-RPC ---> Client
    Validation --- EDT
    EDT --- JADX["JADX Core"]

    linkStyle 1 stroke:#ff0000,stroke-width:2px;
```

Sources: [docs/architecture.md:37-56](), [docs/architecture.md:74-86]()

---

