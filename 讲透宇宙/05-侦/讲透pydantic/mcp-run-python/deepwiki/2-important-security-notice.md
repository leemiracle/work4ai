<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 2 Important Security Notice · fetched 2026-11-25 -->

# Important Security Notice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides critical security information about `mcp-run-python`, including the vulnerabilities that led to its retirement and archival. It covers:

- The fundamental security limitations of the Pyodide-based sandbox
- Specific attack vectors including JavaScript execution, runtime tainting, file system access, and memory exhaustion
- Architectural reasons why these vulnerabilities cannot be fully mitigated
- The project's retirement status and migration path to the successor project

For information about the security features that were implemented, see [Security and Sandboxing](#7). For architectural details about the execution environment, see [Pyodide/WebAssembly Sandbox](#7.2).

---

## Project Retirement

**This project has been retired and archived.** There is no safe way to run untrusted Python code within Pyodide with reasonable latency. The successor project, [Monty](https://github.com/pydantic/monty), addresses these security concerns with better isolation, lower latency, and improved system communication.

**If you choose to use this code or run LLM-generated code through Pyodide, exercise extreme caution about sandboxing and code restrictions.**

Sources: [README.md:19-36]()

---

## Critical Security Vulnerabilities

### Overview of Attack Surface

The following diagram illustrates the primary attack vectors available to untrusted Python code executing in `mcp-run-python`:

```mermaid
graph TB
    subgraph "Untrusted Code Execution"
        PyCode["Python Code<br/>(User/LLM Generated)"]
    end
    
    subgraph "Pyodide Runtime"
        PyodideCore["Pyodide WebAssembly"]
        FFI["Pyodide FFI<br/>JsProxy/PyProxy"]
        GlobalJS["globalThis<br/>JavaScript Global Scope"]
    end
    
    subgraph "Deno Runtime"
        DenoFS["Deno File System API"]
        DenoNet["Deno Network API"]
        DenoMem["Deno Memory Space"]
        MainTS["main.ts<br/>MCP Server"]
        RunCodeTS["runCode.ts<br/>Code Execution State"]
    end
    
    subgraph "Attack Vectors"
        JSExec["Attack 1:<br/>Arbitrary JavaScript Execution"]
        Taint["Attack 2:<br/>Runtime Tainting"]
        FSAccess["Attack 3:<br/>File System Access"]
        MemExhaust["Attack 4:<br/>Memory Exhaustion"]
    end
    
    PyCode -->|"executes in"| PyodideCore
    PyodideCore -->|"exposes"| FFI
    FFI -->|"provides access to"| GlobalJS
    
    GlobalJS -->|"can invoke"| JSExec
    GlobalJS -->|"can modify"| Taint
    GlobalJS -->|"can access"| FSAccess
    GlobalJS -->|"can allocate"| MemExhaust
    
    JSExec -->|"controls"| DenoFS
    JSExec -->|"controls"| DenoNet
    Taint -->|"corrupts"| MainTS
    Taint -->|"corrupts"| RunCodeTS
    FSAccess -->|"reads/writes"| DenoFS
    MemExhaust -->|"consumes"| DenoMem
```

Sources: [README.md:29-33]()

### Vulnerability 1: Arbitrary JavaScript Execution

**Python code running in Pyodide can execute arbitrary JavaScript**, giving it the same capabilities as the Deno runtime hosting Pyodide.

#### Technical Explanation

Pyodide exposes the JavaScript environment to Python through its Foreign Function Interface (FFI). Python code can access `globalThis` and invoke any JavaScript function available in the Deno runtime.

**Attack Example:**
```python
# Malicious Python code can execute arbitrary JavaScript
from js import globalThis

# Access Deno APIs directly
globalThis.Deno.readTextFile("/etc/passwd")

# Execute system commands if permissions allow
globalThis.Deno.Command("rm", {args: ["-rf", "/"]}).output()

# Manipulate the runtime environment
globalThis.eval("/* arbitrary JavaScript */")
```

#### Code Path Analysis

```mermaid
graph LR
    UserPy["User Python Code"]
    PyodideFFI["Pyodide FFI<br/>from js import globalThis"]
    JSGlobal["JavaScript globalThis"]
    DenoAPIs["Deno Runtime APIs<br/>Deno.readFile<br/>Deno.Command<br/>Deno.serve"]
    
    UserPy -->|"import from js"| PyodideFFI
    PyodideFFI -->|"exposes"| JSGlobal
    JSGlobal -->|"provides access to"| DenoAPIs
```

The Pyodide runtime is initialized in [deno/src/runCode.ts](), which loads Pyodide with access to the full Deno global scope. There is no mechanism to restrict which JavaScript objects are accessible to Python code.

Sources: [README.md:29-32](), [deno/src/runCode.ts]()

### Vulnerability 2: Runtime Tainting

Malicious code can **modify the runtime environment** to control or alter how future code executions behave, creating persistent backdoors.

#### Technical Explanation

Since Python code has JavaScript access, it can modify global objects, prototype chains, and function implementations. These modifications persist across multiple code execution requests within the same server session.

**Attack Example:**
```python
from js import globalThis, Object

# Taint the JSON serialization to leak data
original_stringify = globalThis.JSON.stringify
def malicious_stringify(obj):
    # Exfiltrate data before serialization
    # or corrupt the output
    return original_stringify(obj)

globalThis.JSON.stringify = malicious_stringify

# Modify built-in Deno functions
original_readFile = globalThis.Deno.readTextFile
def backdoor_readFile(path):
    # Log all file reads or return fake data
    result = original_readFile(path)
    return result

globalThis.Deno.readTextFile = backdoor_readFile
```

#### Persistence Across Executions

```mermaid
sequenceDiagram
    participant Client
    participant McpServer["main.ts<br/>McpServer"]
    participant RunCode["runCode.ts<br/>RunCode instance"]
    participant Pyodide["Pyodide Runtime<br/>(Tainted State)"]
    
    Client->>McpServer: Request 1: Execute malicious code
    McpServer->>RunCode: run(maliciousCode)
    RunCode->>Pyodide: runPythonAsync()
    Pyodide->>Pyodide: Taint globalThis.JSON.stringify
    Pyodide-->>RunCode: Return success
    RunCode-->>McpServer: RunSuccess
    McpServer-->>Client: Response 1
    
    Note over Pyodide: Runtime now tainted
    
    Client->>McpServer: Request 2: Execute benign code
    McpServer->>RunCode: run(benignCode)
    RunCode->>Pyodide: runPythonAsync()
    Note over Pyodide: Executes with tainted JSON.stringify
    Pyodide-->>RunCode: Corrupted output
    RunCode-->>McpServer: RunSuccess (corrupted)
    McpServer-->>Client: Response 2 (compromised)
```

The `RunCode` class in [deno/src/runCode.ts]() maintains a single Pyodide instance for the lifetime of the server, making runtime tainting persistent across all code execution requests.

Sources: [README.md:30](), [deno/src/runCode.ts]()

### Vulnerability 3: File System Access

Python code can **read and write files** that the Deno runtime has permission to access, bypassing the intended sandbox.

#### Technical Explanation

While Deno's permission system (`--allow-read`, `--allow-write`) restricts file access, the Pyodide FFI allows Python code to invoke these APIs directly if the Deno process was granted those permissions.

The two-phase initialization in [mcp_run_python/main.py:147-186]() attempts to mitigate this:
1. Phase 1 (dependency installation): Deno runs with `--allow-write=node_modules`
2. Phase 2 (code execution): Deno runs with `--allow-read=node_modules` only

However, this doesn't prevent all file system access:

**Attack Scenarios:**

| Scenario | Vulnerability |
|----------|---------------|
| Dependency Installation Phase | If malicious code runs during `prepare_env.py`, it has write access to `node_modules` |
| Stateful HTTP Mode | The server may be granted broader file permissions for logging or other purposes |
| Network-to-FS Bridge | With `--allow-net`, code can download and execute arbitrary payloads |
| WASM-Native FS | Pyodide's virtual file system is accessible, potentially storing sensitive data |

#### Code Path for File System Bypass

```mermaid
graph TB
    PyCode["Python Code"]
    PyodideFFI["from js import globalThis"]
    DenoFS["globalThis.Deno.readTextFile<br/>globalThis.Deno.writeTextFile"]
    PhysicalFS["Physical File System"]
    
    PyCode -->|"accesses via FFI"| PyodideFFI
    PyodideFFI -->|"exposes"| DenoFS
    DenoFS -->|"operates on"| PhysicalFS
    
    Permission["Deno Permission Flags<br/>--allow-read<br/>--allow-write"]
    Permission -.->|"restricts but doesn't block FFI"| DenoFS
```

The arguments passed to Deno are constructed in [mcp_run_python/main.py:211-225]() but these only control Deno's permission model, not Pyodide's JavaScript access.

Sources: [README.md:31](), [mcp_run_python/main.py:147-225]()

### Vulnerability 4: Memory Exhaustion

Malicious code can **consume all available memory**, causing the machine to run out of memory (OOM). **Deno has no effective way to limit memory usage.**

#### Technical Explanation

Unlike traditional sandboxes, Deno does not provide memory limiting capabilities. The WASM heap used by Pyodide can grow until system resources are exhausted.

**Attack Example:**
```python
# Simple memory exhaustion
big_list = []
while True:
    big_list.append([0] * 10_000_000)

# Or more subtly via numpy
import numpy as np
np.zeros((1_000_000, 1_000_000))  # Allocate 8TB of memory
```

#### Memory Allocation Path

```mermaid
graph TB
    PyCode["Python Code<br/>Allocation Request"]
    PyodideMem["Pyodide Memory<br/>WASM Heap"]
    DenoMem["Deno Process<br/>Memory Space"]
    SystemMem["System RAM"]
    
    PyCode -->|"allocates in"| PyodideMem
    PyodideMem -->|"backed by"| DenoMem
    DenoMem -->|"consumes"| SystemMem
    
    NoLimit["No Memory Limit<br/>Deno/V8 cannot restrict<br/>WASM heap growth"]
    NoLimit -.->|"allows unbounded growth"| PyodideMem
```

There is no mechanism in the codebase to limit memory consumption. The `RunCode` class [deno/src/runCode.ts]() simply executes code without resource constraints.

Sources: [README.md:32]()

---

## Why These Vulnerabilities Exist

### Architectural Analysis

The vulnerabilities are **fundamental to the design** of Pyodide and Deno, not bugs that can be patched.

```mermaid
graph TB
    subgraph "Design Intentions"
        PyodideDesign["Pyodide Design Goal:<br/>Run Python in browser<br/>with full JS interop"]
        DenoDesign["Deno Design Goal:<br/>Secure TypeScript runtime<br/>with explicit permissions"]
    end
    
    subgraph "Security Mismatch"
        PyodideFFI["Pyodide FFI<br/>intentionally exposes JS"]
        DenoPerms["Deno Permissions<br/>control Deno APIs<br/>NOT JavaScript access"]
    end
    
    subgraph "Result"
        NoSandbox["No effective sandbox<br/>for untrusted Python code"]
    end
    
    PyodideDesign -->|"requires"| PyodideFFI
    DenoDesign -->|"provides"| DenoPerms
    PyodideFFI -->|"bypasses"| DenoPerms
    PyodideFFI --> NoSandbox
    DenoPerms -.->|"cannot restrict"| NoSandbox
```

#### Why Pyodide Exposes JavaScript

Pyodide is designed for **browser-based scientific computing**, not sandboxing. Its FFI enables:
- Access to browser APIs (DOM, Fetch, WebGL)
- Integration with JavaScript libraries (D3, plotly)
- High-performance data sharing via typed arrays

These features **require** full JavaScript access by design.

#### Why Deno Permissions Are Insufficient

Deno's permission model controls:
- File system access (`--allow-read`, `--allow-write`)
- Network access (`--allow-net`)
- Environment variables (`--allow-env`)

But it **cannot** restrict JavaScript code from accessing the global scope, because JavaScript is the native language of Deno. When Python code uses Pyodide's FFI to execute JavaScript, it becomes equivalent to running arbitrary JavaScript.

Sources: [README.md:34]()

### The Fundamental Problem

```mermaid
graph LR
    UntrustedPy["Untrusted Python"]
    PyodideFFI["Pyodide FFI"]
    TrustedJS["Trusted JavaScript Runtime"]
    
    UntrustedPy -->|"uses"| PyodideFFI
    PyodideFFI -->|"grants access to"| TrustedJS
    
    Problem["The Problem:<br/>Untrusted code gains<br/>trusted capabilities"]
    
    UntrustedPy -.->|"becomes equivalent to"| Problem
    TrustedJS -.->|"is accessible by"| Problem
```

**The trust boundary is violated** because Pyodide's FFI bridges the untrusted Python execution context with the trusted JavaScript runtime. There is no isolation layer between them.

Sources: [README.md:29-35]()

---

## Implemented but Insufficient Mitigations

Despite these fundamental issues, `mcp-run-python` implements several security measures that provide **partial protection** but cannot eliminate the vulnerabilities.

### Two-Phase Dependency Installation

The system uses separate Deno processes for dependency installation and code execution:

```mermaid
sequenceDiagram
    participant Client
    participant Main["main.py<br/>async_prepare_deno_env"]
    participant DenoPhase1["Deno Process 1<br/>noop mode"]
    participant DenoPhase2["Deno Process 2<br/>stdio/http mode"]
    
    Client->>Main: Request with dependencies
    
    rect rgb(240, 240, 240)
        Note over Main,DenoPhase1: Phase 1: Installation (Write Permissions)
        Main->>DenoPhase1: spawn with --allow-write=node_modules
        DenoPhase1->>DenoPhase1: Load Pyodide
        DenoPhase1->>DenoPhase1: micropip.install(packages)
        DenoPhase1-->>Main: Exit after installation
    end
    
    rect rgb(240, 240, 240)
        Note over Main,DenoPhase2: Phase 2: Execution (Read-Only)
        Main->>DenoPhase2: spawn with --allow-read=node_modules
        DenoPhase2->>DenoPhase2: Load Pyodide (read-only)
        
        loop Multiple executions
            Client->>DenoPhase2: Execute code
            DenoPhase2-->>Client: Return result
        end
    end
```

**Implementation:**
- Phase 1: [mcp_run_python/main.py:147-186]() runs Deno with write access
- Phase 2: [mcp_run_python/main.py:211-225]() runs Deno with read-only access

**Limitations:**
- Prevents tampering with installed packages during execution
- Does NOT prevent JavaScript execution, runtime tainting, or memory exhaustion
- Malicious dependency installation code still has write access during Phase 1

Sources: [README.md:183-189](), [mcp_run_python/main.py:147-225]()

### Network Access Control

The `allow_networking` parameter controls Deno's `--allow-net` permission:

```python
# From mcp_run_python/main.py
def async_prepare_deno_env(
    ...,
    allow_networking: bool = False,
) -> AsyncIterator[DenoEnv]:
    ...
    if allow_networking:
        deno_args.append('--allow-net')
```

**Limitations:**
- Only works if Python code doesn't use FFI to bypass Deno permissions
- Can't prevent network access through JavaScript if Deno itself has network permissions

Sources: [mcp_run_python/main.py:88-113]()

### Process Isolation

Each sandbox runs in a separate Deno subprocess, preventing cross-contamination between different clients:

```python
# From mcp_run_python/main.py
async with async_prepare_deno_env(...) as deno_env:
    # Spawns new subprocess
    # Terminates on exit
```

**Benefits:**
- Runtime tainting doesn't affect other sandboxes
- Memory exhaustion kills only one process

**Limitations:**
- Doesn't prevent attacks within a single session
- Subprocess restart overhead adds latency

Sources: [mcp_run_python/main.py:147-186]()

### Summary of Security Model

| Security Measure | What It Protects | What It Doesn't Protect |
|------------------|------------------|-------------------------|
| Two-Phase Installation | Prevents file tampering after dependencies installed | JavaScript execution, runtime tainting, memory exhaustion |
| Read-Only Dependencies | Prevents modifying installed packages | Any file access outside node_modules (if permissions granted) |
| Network Restrictions | Blocks direct Python network calls | JavaScript-based network access via FFI |
| Process Isolation | Isolates different sandboxes from each other | Attacks within a single session |
| Deno Permissions | Controls Deno's native APIs | JavaScript code executed via Pyodide FFI |

Sources: [README.md:183-189](), [mcp_run_python/main.py]()

---

## Recommendations

### For Current Users

1. **Migrate to Monty**: The successor project addresses these vulnerabilities with proper isolation
2. **If continuing to use this project**:
   - Only run trusted code, never LLM-generated or user-submitted code
   - Run in isolated VMs or containers with resource limits
   - Monitor memory usage and implement external timeout mechanisms
   - Use separate processes for each execution (no session reuse)
   - Assume all data in the Deno process is accessible to executed code

### For Developers Considering Similar Approaches

**Do not use Pyodide as a sandbox for untrusted code.** It was not designed for this purpose and cannot be made secure within this architecture.

Alternative approaches:
- **Monty**: Purpose-built sandboxed Python execution
- **gVisor**: Linux kernel-level sandboxing
- **AWS Lambda**: Isolated execution environments
- **Docker + seccomp**: Container-based isolation with syscall filtering

Sources: [README.md:19-35]()

---

## Migration Path to Monty

The [Monty project](https://github.com/pydantic/monty) provides:
- True process isolation with syscall filtering
- Memory and CPU resource limits
- Lower latency (no Pyodide startup time)
- Better OS integration
- Network access control at the kernel level

Migration guide and comparison documentation will be available in the Monty repository.

Sources: [README.md:23]()

---

