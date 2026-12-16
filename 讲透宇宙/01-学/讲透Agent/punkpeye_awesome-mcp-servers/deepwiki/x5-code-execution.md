<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Code Execution · fetched 2026-11-13 -->

# Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ja.md](README-ja.md)
- [README-th.md](README-th.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents MCP servers that enable AI models to execute code in secure, isolated environments. Code execution servers provide tools for LLMs to run user-submitted or AI-generated code snippets, making them essential building blocks for autonomous coding agents and interactive programming assistants.

For servers that provide full autonomous coding capabilities with file editing and command execution, see [Coding Agents](#3.3.4). For general command-line and shell access, see [Command Line & Shell](#3.3.2).

## Overview

Code execution servers bridge the gap between AI language models and executable code environments. They accept code snippets from LLM tool calls and execute them in controlled environments with security boundaries, returning results (stdout, stderr, return values) to the AI model.

The primary challenge these servers address is **safe execution**: allowing AI models to run arbitrary code without compromising the host system. Different implementations use various isolation mechanisms including Docker containers, language-level sandboxes (v8 isolates), and restricted Python interpreters.

**Sources:** [README.md:294-307]()

## Execution Architecture

The following diagram illustrates how code execution servers integrate into the MCP request-response cycle:

```mermaid
graph TB
    subgraph "AI Client Layer"
        Claude["Claude Desktop / AI Client"]
    end
    
    subgraph "MCP Protocol Layer"
        MCPClient["MCP Client"]
        MCPServer["MCP Server (Code Execution)"]
    end
    
    subgraph "Execution Environment Layer"
        Sandbox["Isolated Sandbox"]
        Runtime["Language Runtime<br/>(Python/JS/etc)"]
        PackageManager["Package Manager<br/>(npm/pip)"]
    end
    
    subgraph "Results"
        Stdout["stdout"]
        Stderr["stderr"]
        ReturnValue["Return Value / Exit Code"]
    end
    
    Claude -->|"1. Generate code snippet"| MCPClient
    MCPClient -->|"2. Tool call: execute_code"| MCPServer
    MCPServer -->|"3. Spawn isolated env"| Sandbox
    Sandbox -->|"4. Initialize runtime"| Runtime
    Runtime -->|"5. Install dependencies"| PackageManager
    Runtime -->|"6. Execute code"| Runtime
    Runtime -->|"7. Collect results"| Stdout
    Runtime -->|"7. Collect results"| Stderr
    Runtime -->|"7. Collect results"| ReturnValue
    MCPServer -->|"8. Return execution results"| MCPClient
    MCPClient -->|"9. Present results"| Claude
```

**Sources:** [README.md:294-307]()

## Security Models

Code execution servers implement different security boundaries based on their isolation approach:

### Container-Based Isolation

Servers like `node-code-sandbox-mcp`, `openapi-mcp`, and `container-use` use Docker containers to provide OS-level isolation:

```mermaid
graph TB
    subgraph "Host System"
        MCPServer["MCP Server Process"]
        DockerDaemon["Docker Daemon"]
    end
    
    subgraph "Container 1"
        Runtime1["Runtime"]
        Code1["User Code"]
        FS1["Isolated Filesystem"]
    end
    
    subgraph "Container 2"
        Runtime2["Runtime"]
        Code2["User Code"]
        FS2["Isolated Filesystem"]
    end
    
    MCPServer -->|"docker run"| DockerDaemon
    DockerDaemon -->|"spawn"| Runtime1
    DockerDaemon -->|"spawn"| Runtime2
    
    Runtime1 --> Code1
    Code1 --> FS1
    Runtime2 --> Code2
    Code2 --> FS2
```

**Container isolation provides:**
- Process isolation via Linux namespaces
- Filesystem isolation with ephemeral containers
- Network isolation (optional)
- Resource limits (CPU, memory)
- Clean teardown after execution

**Implementations:**
- `alfonsograziano/node-code-sandbox-mcp`: Docker-based Node.js execution with npm dependency installation
- `ckanthony/openapi-mcp`: Dockerized environment for API access
- `dagger/container-use`: Full containerized coding environments with Git workflow

**Sources:** [README.md:298-300](), [README.md:306-307]()

### Language-Level Sandboxes

Servers like `mcp-js` and `mcp-run-python` use language runtime isolation without OS-level containers:

```mermaid
graph TB
    subgraph "Host Process"
        MCPServer["MCP Server"]
        
        subgraph "V8 Isolate 1"
            Context1["Execution Context"]
            Code1["User Code"]
            Heap1["Isolated Heap"]
        end
        
        subgraph "V8 Isolate 2"
            Context2["Execution Context"]
            Code2["User Code"]
            Heap2["Isolated Heap"]
        end
        
        subgraph "Restricted Python Interpreter"
            RestrictedGlobals["Restricted Globals"]
            PyCode["Python Code"]
            SafeModules["Safe Module Subset"]
        end
    end
    
    MCPServer --> Context1
    MCPServer --> Context2
    MCPServer --> RestrictedGlobals
    
    Context1 --> Code1
    Code1 --> Heap1
    Context2 --> Code2
    Code2 --> Heap2
    RestrictedGlobals --> PyCode
    PyCode --> SafeModules
```

**Language-level isolation provides:**
- Faster startup (no container overhead)
- Memory isolation without process spawning
- Restricted API access
- Limited filesystem access

**Implementations:**
- `r33drichards/mcp-js`: V8 isolates for JavaScript with heap snapshotting for session persistence
- `pydantic/pydantic-ai/mcp-run-python`: Restricted Python environment based on `LocalPythonExecutor`

**Sources:** [README.md:304-305](), [README.md:303]()

### Hybrid Approaches

Some servers combine multiple isolation mechanisms:

| Server | Primary Isolation | Secondary Controls |
|--------|------------------|-------------------|
| `yepcode/mcp-server-js` | Cloud sandbox | NPM/PyPI package isolation |
| `container-use` | Docker containers | Git branch isolation, process tracking |
| `PRIMS` | Process isolation | Restricted Python environment |

**Sources:** [README.md:305](), [README.md:306-307](), [README.md:301]()

## Implementation Categories

### Python Execution Servers

```mermaid
graph LR
    subgraph "Python Code Execution Servers"
        PRIMS["PRIMS<br/>hileamlakB/PRIMS"]
        RunPython["mcp-run-python<br/>pydantic/pydantic-ai"]
        SafeExecutor["mcp_safe_local_python_executor<br/>maxim-saplin"]
    end
    
    subgraph "Isolation Mechanisms"
        ProcIsolation["Process Isolation"]
        RestrictedEnv["Restricted Environment"]
        SafeExecutor_Impl["HF Smolagents<br/>LocalPythonExecutor"]
    end
    
    PRIMS --> ProcIsolation
    RunPython --> RestrictedEnv
    SafeExecutor --> SafeExecutor_Impl
```

**Key implementations:**

1. **PRIMS** (`hileamlakB/PRIMS`)
   - Python Runtime Interpreter MCP Server
   - Executes user-submitted Python code in isolated environment
   - Local execution (🏠)
   - Process-based isolation

2. **mcp-run-python** (`pydantic/pydantic-ai/tree/main/mcp-run-python`)
   - Official Pydantic AI implementation
   - Secure sandbox via MCP tool calls
   - Restricted Python interpreter
   - Local execution (🏠)

3. **mcp_safe_local_python_executor** (`maxim-saplin/mcp_safe_local_python_executor`)
   - Based on HuggingFace Smolagents `LocalPythonExecutor`
   - Safety-focused Python interpreter
   - Controlled execution environment

**Sources:** [README.md:301](), [README.md:303](), [README-ja.md:197]()

### JavaScript/Node.js Execution Servers

```mermaid
graph LR
    subgraph "JavaScript Code Execution"
        NodeSandbox["node-code-sandbox-mcp<br/>alfonsograziano"]
        MCPJS["mcp-js<br/>r33drichards"]
        YepCode["mcp-server-js<br/>yepcode"]
    end
    
    subgraph "Runtime Approach"
        Docker["Docker Containers"]
        V8["V8 Isolates"]
        CloudSandbox["Cloud Sandbox"]
    end
    
    subgraph "Features"
        NPM["NPM Installation"]
        HeapSnapshot["Heap Snapshotting"]
        PyPi["PyPI Support"]
    end
    
    NodeSandbox --> Docker
    NodeSandbox --> NPM
    
    MCPJS --> V8
    MCPJS --> HeapSnapshot
    
    YepCode --> CloudSandbox
    YepCode --> NPM
    YepCode --> PyPi
```

**Key implementations:**

1. **node-code-sandbox-mcp** (`alfonsograziano/node-code-sandbox-mcp`)
   - Docker-based Node.js sandbox
   - On-the-fly npm dependency installation
   - Clean container teardown
   - TypeScript implementation (📇)
   - Local execution (🏠)

2. **mcp-js** (`r33drichards/mcp-js`)
   - V8 isolate-based JavaScript execution
   - Heap snapshotting for persistent sessions
   - No external dependencies beyond V8
   - Rust implementation (🦀)
   - Local execution (🏠)

3. **mcp-server-js** (`yepcode/mcp-server-js`)
   - Official YepCode implementation (🎖️)
   - Scalable cloud sandbox environment
   - Support for both JavaScript and Python
   - Full NPM and PyPI package support
   - Create custom MCP tools programmatically
   - Cloud execution (☁️)

**Sources:** [README.md:298](), [README.md:304](), [README.md:305]()

### Multi-Language & API Execution

Some servers provide broader execution capabilities beyond single-language sandboxes:

```mermaid
graph TB
    subgraph "API-Focused Execution"
        OpenAPIMCP["openapi-mcp<br/>ckanthony"]
        OpenAPItoMCP["openapi-to-mcp<br/>ouvreboite"]
        OutsourceMCP["outsource-mcp<br/>gwbischof"]
    end
    
    subgraph "Container-Based Multi-Agent"
        ContainerUse["container-use<br/>dagger"]
    end
    
    subgraph "Capabilities"
        APIAccess["API Access via OpenAPI Specs"]
        OAuth["OAuth2 Support"]
        MultiAgent["Multi-Agent Isolation"]
        GitWorkflow["Git Branch Workflow"]
    end
    
    OpenAPIMCP --> APIAccess
    OpenAPItoMCP --> APIAccess
    OpenAPItoMCP --> OAuth
    OutsourceMCP --> APIAccess
    
    ContainerUse --> MultiAgent
    ContainerUse --> GitWorkflow
```

**Key implementations:**

1. **openapi-mcp** (`ckanthony/openapi-mcp`)
   - Dockerized MCP server for API access
   - Interprets OpenAPI documentation
   - Go implementation (🏎️)
   - Cloud execution (☁️)

2. **openapi-to-mcp** (`ouvreboite/openapi-to-mcp`)
   - Lightweight MCP server for OpenAPI specs
   - OAuth2 authentication support
   - Full JSON schema validation
   - C# implementation (#️⃣)
   - Cloud execution (☁️)

3. **outsource-mcp** (`gwbischof/outsource-mcp`)
   - AI assistant delegation framework
   - Enables AI-to-AI task delegation
   - Example: "Ask OpenAI to generate an image"
   - Python implementation (🐍)
   - Cloud execution (☁️)

4. **container-use** (`dagger/container-use`)
   - Containerized environments for coding agents
   - Multiple agents work independently
   - Fresh containers and Git branches per agent
   - Full execution history and terminal access
   - Go implementation (🏎️)
   - Local execution (🏠)
   - Cross-platform (🐧 🍎 🪟)

**Sources:** [README.md:299](), [README.md:302](), [README.md:300](), [README.md:306-307]()

## Execution Flow Example

The following sequence diagram shows a typical code execution request:

```mermaid
sequenceDiagram
    participant AI as AI Model
    participant Client as MCP Client
    participant Server as Code Execution Server
    participant Sandbox as Execution Sandbox
    participant Runtime as Language Runtime
    participant Packages as Package Manager
    
    AI->>Client: Generate Python code snippet
    Client->>Server: tool_call: execute_code(code="import requests...")
    
    Server->>Sandbox: Spawn isolated environment
    activate Sandbox
    
    Sandbox->>Runtime: Initialize Python interpreter
    activate Runtime
    
    Runtime->>Packages: Install dependencies (pip install requests)
    activate Packages
    Packages-->>Runtime: Dependencies installed
    deactivate Packages
    
    Runtime->>Runtime: Execute code
    Runtime->>Runtime: Capture stdout/stderr
    
    Runtime-->>Sandbox: Execution complete
    deactivate Runtime
    
    Sandbox-->>Server: Results: {stdout, stderr, exit_code}
    deactivate Sandbox
    
    Server->>Server: Clean up environment
    Server-->>Client: Return execution results
    Client-->>AI: Display results
```

**Sources:** [README.md:294-307]()

## Package Management Integration

Many code execution servers support dynamic package installation to enable code that depends on external libraries:

| Server | Language | Package Manager | Installation Approach |
|--------|----------|----------------|----------------------|
| `node-code-sandbox-mcp` | JavaScript | npm | On-the-fly in container |
| `mcp-server-js` | JavaScript/Python | npm, PyPI | Cloud sandbox pre-configured |
| `container-use` | Multi-language | Any | Per-container package cache |

**Package installation workflow:**

```mermaid
graph TB
    CodeRequest["Code Execution Request<br/>with dependencies"]
    
    ParseDeps["Parse Dependencies<br/>(package.json, requirements.txt)"]
    
    CheckCache["Check Package Cache"]
    
    InstallNew["Install New Packages"]
    
    UseCache["Use Cached Packages"]
    
    Execute["Execute Code"]
    
    CodeRequest --> ParseDeps
    ParseDeps --> CheckCache
    CheckCache -->|"Cache miss"| InstallNew
    CheckCache -->|"Cache hit"| UseCache
    InstallNew --> Execute
    UseCache --> Execute
```

**Sources:** [README.md:298](), [README.md:305](), [README.md:306-307]()

## Session Persistence

Some implementations support persistent execution contexts across multiple code execution requests:

**mcp-js heap snapshotting:**
- Creates V8 heap snapshots after code execution
- Restores snapshots for subsequent executions
- Maintains variables, functions, and state across calls
- Enables REPL-like interaction patterns

**container-use execution history:**
- Maintains full execution history per agent
- Terminal access to agent environments
- Git workflow integration
- Multiple agents with isolated histories

**Sources:** [README.md:304](), [README.md:306-307]()

## Use Cases

Code execution servers enable several AI-driven workflows:

### 1. Interactive Data Analysis
```
AI: "Let me analyze the CSV data"
→ execute_code: read_csv(), plot(), analyze()
→ Return visualization and statistics
```

### 2. API Integration Testing
```
AI: "Test this OpenAPI endpoint"
→ execute_code: make_request(), validate_schema()
→ Return API response and validation results
```

### 3. Algorithm Prototyping
```
AI: "Let me implement quicksort"
→ execute_code: implement, test with sample data
→ Return results and performance metrics
```

### 4. Dependency Resolution
```
AI: "I need to use the requests library"
→ Install requests via pip in sandbox
→ execute_code: import requests, make_call()
→ Return results
```

**Sources:** [README.md:294-307]()

## Security Considerations

All code execution servers must balance capability with security:

**Threat Model:**
- Arbitrary code execution risk
- Resource exhaustion attacks
- Filesystem access concerns
- Network access controls
- Privilege escalation attempts

**Mitigation Strategies:**

| Strategy | Implementation |
|----------|---------------|
| Process isolation | Docker containers, OS-level namespaces |
| Resource limits | CPU/memory quotas, execution timeouts |
| Filesystem restrictions | Read-only mounts, tmpfs, ephemeral containers |
| Network isolation | Disabled networking or allowlist-based access |
| API restrictions | Subset of language APIs, no dangerous modules |
| Clean teardown | Container destruction, process termination |

**Sources:** [README.md:294-307]()

## Server Comparison Matrix

| Server | Language | Isolation | Package Mgmt | Persistence | Platform |
|--------|----------|-----------|--------------|-------------|----------|
| `node-code-sandbox-mcp` | JavaScript | Docker | npm | No | 🏠 |
| `mcp-js` | JavaScript | V8 isolate | No | Heap snapshots | 🏠 🐧 🍎 |
| `mcp-server-js` | JS/Python | Cloud sandbox | npm, PyPI | No | ☁️ |
| `PRIMS` | Python | Process | No | No | 🏠 |
| `mcp-run-python` | Python | Restricted env | No | No | 🏠 |
| `container-use` | Multi | Docker + Git | Any | Full history | 🏠 🐧 🍎 🪟 |
| `openapi-mcp` | API calls | Docker | N/A | No | ☁️ |

**Legend:**
- 🏠 = Local execution
- ☁️ = Cloud/remote execution
- 🐧 = Linux support
- 🍎 = macOS support
- 🪟 = Windows support

**Sources:** [README.md:294-307](), [README-ja.md:193-202]()

## Implementation Patterns

Common patterns observed across code execution servers:

### Pattern 1: Sandboxed Subprocess
```
MCP Server
  → spawn subprocess/container
  → inject user code
  → capture stdout/stderr
  → cleanup
  → return results
```

### Pattern 2: Persistent Runtime
```
MCP Server
  → initialize persistent runtime
  → accept multiple code snippets
  → maintain state between executions
  → snapshot state for recovery
```

### Pattern 3: API Proxy
```
MCP Server
  → parse OpenAPI specification
  → convert to API calls
  → execute in isolated environment
  → return API responses
```

**Sources:** [README.md:294-307]()

## Related Categories

- **[Coding Agents](#3.3.4)**: Full autonomous coding systems with file editing and command execution
- **[Command Line & Shell](#3.3.2)**: Direct shell access and command execution
- **[Browser Automation](#3.3.1)**: Web-based execution and scraping environments

**Sources:** [README.md:294-333]()

---

