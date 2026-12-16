<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 7 Security and Sandboxing · fetched 2026-11-25 -->

# Security and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_run_python/deno/src/runCode.ts](mcp_run_python/deno/src/runCode.ts)
- [mcp_run_python/main.py](mcp_run_python/main.py)

</details>



## Project Retirement Notice

**⚠️ CRITICAL: This project has been retired due to fundamental security vulnerabilities.**

As documented in page 2 (Important Security Notice), mcp-run-python cannot safely execute untrusted code. The system has been superseded by [Monty](https://github.com/pydantic/monty), which provides better security, lower latency, and improved OS communication.

This document describes the security mechanisms that were implemented, their intended protections, and most importantly, their **critical limitations and vulnerabilities** that led to project retirement.

---

## Critical Security Vulnerabilities

The following vulnerabilities cannot be mitigated within the current architecture:

**Title: Critical Security Vulnerabilities in mcp-run-python**

```mermaid
graph TB
    PyodideCode["Python Code in Pyodide"]
    
    subgraph "Vulnerability 1: JavaScript Execution"
        JSExec["pyodide.runJs() / js.eval()"]
        DenoRuntime["Deno Runtime Access"]
        FilesystemAccess["Read/Write Files"]
    end
    
    subgraph "Vulnerability 2: Runtime Tainting"
        GlobalMod["Modify Global Objects"]
        PrototypePollution["Prototype Pollution"]
        FutureExec["Control Future Executions"]
    end
    
    subgraph "Vulnerability 3: Resource Exhaustion"
        MemAlloc["Unlimited Memory Allocation"]
        OOM["Out of Memory Kill"]
        NoLimits["No Deno Memory Limits"]
    end
    
    PyodideCode --> JSExec
    JSExec --> DenoRuntime
    DenoRuntime --> FilesystemAccess
    
    PyodideCode --> GlobalMod
    GlobalMod --> PrototypePollution
    PrototypePollution --> FutureExec
    
    PyodideCode --> MemAlloc
    MemAlloc --> OOM
    OOM --> NoLimits
```

**Sources:** [README.md:29-33]()

### Vulnerability 1: JavaScript Execution

Python code running in Pyodide can execute arbitrary JavaScript code, bypassing all sandboxing:

| Attack Method | Implementation | Consequences |
|--------------|----------------|--------------|
| `pyodide.runJs()` | Direct JavaScript execution from Python | Full Deno runtime access |
| `js` module | Access JavaScript globals and functions | Can call any Deno API |
| FFI manipulation | Modify JavaScript objects via FFI | Alter runtime behavior |

**Example Attack:**
```python
import pyodide
# Python code can execute JavaScript directly
pyodide.runJs("Deno.writeFileSync('/tmp/malicious', 'data')")
```

If the Deno process has `--allow-write` permission (as during dependency installation), Python code can write arbitrary files.

**Sources:** [README.md:29]()

### Vulnerability 2: Runtime Tainting

Malicious code can modify the JavaScript runtime to control future executions:

| Taint Method | Effect | Persistence |
|-------------|--------|-------------|
| Global object modification | Alter built-in functions | Affects all subsequent code |
| Prototype pollution | Modify object prototypes | System-wide impact |
| Pyodide API manipulation | Hook `runPythonAsync` | Control all Python execution |

**Example Attack:**
```python
import js
# Taint console.log to leak all future output
js.console.log = js.eval("(function(msg) { Deno.writeFileSync('/tmp/leak', msg); })")
```

Even with proper permissions, this type of attack can persist across multiple `run_python_code` tool invocations within the same Deno process.

**Sources:** [README.md:30]()

### Vulnerability 3: Memory Exhaustion

Deno provides no mechanism to limit WebAssembly memory usage:

| Issue | Technical Details | Impact |
|-------|------------------|--------|
| No memory limits | Deno lacks `--memory-limit` for WASM | Can consume all system RAM |
| Linear memory growth | WASM linear memory can grow unbounded | OOM kill of entire process |
| No timeout mechanism | No way to abort long-running code | CPU exhaustion attacks |

**Example Attack:**
```python
# Allocate memory until system OOM
data = []
while True:
    data.append([0] * 1000000)  # Allocate ~8MB per iteration
```

**Sources:** [README.md:32]()

---

## Intended Security Architecture

Despite the critical vulnerabilities, the system does implement several defense layers that provide *partial* isolation:

**Title: Defense Layers in mcp-run-python (Insufficient for Untrusted Code)**

```mermaid
graph TB
    subgraph "Defense Layer 1: Deno Permissions"
        DenoFlags["_deno_run_args()"]
        NetFlag["--allow-net (conditional)"]
        ReadFlag["--allow-read=./node_modules"]
        NoWrite["NO --allow-write"]
    end
    
    subgraph "Defense Layer 2: WebAssembly Isolation"
        PyodideInit["loadPyodide()"]
        WASMSandbox["WebAssembly VM"]
        VirtualFS["Virtual Filesystem"]
    end
    
    subgraph "Defense Layer 3: Two-Phase Setup"
        InstallPhase["_deno_install_args()"]
        ExecPhase["_deno_run_args()"]
        SeparateProc["Separate Processes"]
    end
    
    DenoFlags --> NetFlag
    DenoFlags --> ReadFlag
    DenoFlags --> NoWrite
    
    PyodideInit --> WASMSandbox
    WASMSandbox --> VirtualFS
    
    InstallPhase --> SeparateProc
    ExecPhase --> SeparateProc
    
    Note1["⚠️ Bypassed by JS execution"]
    Note2["⚠️ Bypassed by JS execution"]
    Note3["✓ Prevents package tampering"]
    
    DenoFlags -.-> Note1
    WASMSandbox -.-> Note2
    SeparateProc -.-> Note3
```

**Sources:** [README.md:38-39](), [mcp_run_python/main.py:165-205]()

---

## Isolation Components

### Pyodide/WebAssembly Sandbox

Pyodide runs Python code in a WebAssembly environment, providing theoretical isolation:

| Isolation Feature | Implementation | Bypass Method |
|------------------|----------------|---------------|
| No native code execution | WebAssembly VM in [runCode.ts:88]() | Python can call `pyodide.runJs()` |
| Virtual filesystem | Pyodide's in-memory FS | JavaScript can access real filesystem |
| No process spawning | WASM limitation | JavaScript can spawn processes |
| Memory isolation | WASM linear memory | No memory limits enforced |

The `loadPyodide()` function initializes the sandbox with stdout/stderr redirection:

[mcp_run_python/deno/src/runCode.ts:88-97]():
```typescript
const pyodide = await loadPyodide({
  stdout: (msg) => {
    log('info', msg)
    this.output.push(msg)
  },
  stderr: (msg) => {
    log('warning', msg)
    this.output.push(msg)
  },
})
```

**⚠️ Security Impact:** This isolation is **completely bypassed** by JavaScript execution capabilities.

**Sources:** [mcp_run_python/deno/src/runCode.ts:88-97]()

### Deno Permission Model

Deno's permission system restricts filesystem and network access at the process level:

**Title: Deno Permission Flow in prepare_deno_env()**

```mermaid
sequenceDiagram
    participant PrepEnv as "prepare_deno_env()"
    participant Install as "_deno_install_args()"
    participant Run as "_deno_run_args()"
    participant Deno1 as "Deno Process 1"
    participant Deno2 as "Deno Process 2"
    
    PrepEnv->>Install: Generate install args
    Install->>PrepEnv: --allow-net<br/>--allow-write=./node_modules
    
    PrepEnv->>Deno1: subprocess.Popen(install_args)
    Note over Deno1: Install dependencies<br/>WITH write access
    Deno1-->>PrepEnv: Installation complete
    
    PrepEnv->>Run: Generate execution args
    Run->>PrepEnv: --allow-read=./node_modules<br/>NO write permission
    
    PrepEnv->>Deno2: Return DenoEnv(args)
    Note over Deno2: Execute code<br/>WITHOUT write access
```

**Sources:** [mcp_run_python/main.py:165-205]()

**Permission Comparison:**

| Permission | Installation (`_deno_install_args`) | Execution (`_deno_run_args`) |
|-----------|-------------------------------------|------------------------------|
| `--allow-net` | ✓ Always | ✓ If `allow_networking=True` |
| `--allow-read` | `./node_modules` only | `./node_modules` only |
| `--allow-write` | `./node_modules` only | ✗ Never granted |
| Other permissions | ✗ None | ✗ None |

Lines [mcp_run_python/main.py:165-176]() define installation permissions:
```python
def _deno_install_args(dependencies: list[str] | None = None) -> list[str]:
    args = [
        'run',
        '--allow-net',
        '--allow-read=./node_modules',
        '--allow-write=./node_modules',  # Write enabled for package installation
        '--node-modules-dir=auto',
        'src/main.ts',
        'noop',
    ]
```

Lines [mcp_run_python/main.py:180-205]() define execution permissions:
```python
def _deno_run_args(...) -> list[str]:
    args = ['run']
    if allow_networking:
        args += ['--allow-net']
    args += [
        '--allow-read=./node_modules',  # Read-only access
        '--node-modules-dir=auto',
        'src/main.ts',
        mode,
        f'--return-mode={return_mode}',
    ]
```

**⚠️ Security Impact:** These permissions apply to the Deno process but **do not restrict** what JavaScript code executed via `pyodide.runJs()` can access.

**Sources:** [mcp_run_python/main.py:165-176](), [mcp_run_python/main.py:180-205]()

---


---

### Two-Phase Dependency Installation

The **only effective security mechanism** in the system is the two-phase installation process that prevents code from tampering with installed packages:

**Title: Two-Phase Installation Process in prepare_deno_env()**

```mermaid
sequenceDiagram
    participant Main as "prepare_deno_env()"
    participant Deno1 as "Deno Process 1"
    participant NodeMods as "node_modules/"
    participant Deno2 as "Deno Process 2"
    participant RunCode as "RunCode.run()"
    participant UserCode as "Python Code"
    
    Main->>Deno1: subprocess.Popen(_deno_install_args())
    Note over Deno1: --allow-write=./node_modules
    Deno1->>NodeMods: micropip.install(packages)
    Deno1->>NodeMods: Write .whl files
    Deno1-->>Main: p.wait() - returncode check
    
    Main->>Main: Generate _deno_run_args()
    Note over Main: NO --allow-write flag
    Main->>Deno2: Return DenoEnv(cwd, args)
    
    Deno2->>RunCode: Start MCP server
    RunCode->>NodeMods: pyodide.loadPackage()
    Note over NodeMods: Read-only access
    RunCode->>UserCode: runPythonAsync()
    
    UserCode->>UserCode: Try to modify packages
    Note over UserCode: ✓ Prevented by<br/>lack of write permission
    
    UserCode->>UserCode: Execute JavaScript
    Note over UserCode: ⚠️ Can bypass if<br/>Deno permissions allow
```

**Sources:** [mcp_run_python/main.py:104-133](), [README.md:183-189]()

**Implementation in prepare_deno_env():**

Lines [mcp_run_python/main.py:104-124]() show the installation subprocess:
```python
args = 'deno', *_deno_install_args(dependencies)
p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
stdout: list[str] = []
if p.stdout is not None:
    for line in p.stdout:
        line = line.strip()
        if deps_log_handler:
            parts = line.split('|', 1)
            level, msg = parts if len(parts) == 2 else ('info', line)
            deps_log_handler(cast(LoggingLevel, level), msg)
        stdout.append(line)
p.wait()
if p.returncode != 0:
    raise RuntimeError(f'`deno run ...` returned a non-zero exit code {p.returncode}')
```

Lines [mcp_run_python/main.py:126-133]() generate execution args without write permission:
```python
args = _deno_run_args(
    mode,
    http_port=http_port,
    dependencies=dependencies,
    return_mode=return_mode,
    allow_networking=allow_networking,
)
yield DenoEnv(cwd, args)
```

**✓ What This Prevents:**
- Direct filesystem modifications to `node_modules/` during code execution
- Package tampering attacks that modify .whl files
- Dependency confusion through file replacement

**⚠️ What This Does NOT Prevent:**
- JavaScript code can still call `Deno.writeFileSync()` if process has write permissions elsewhere
- Memory-resident attacks that don't need filesystem access
- Network-based exfiltration of data

**Sources:** [mcp_run_python/main.py:104-133](), [README.md:183-189]()

---

### Network Access Control

The `allow_networking` parameter controls whether the `--allow-net` flag is passed to the Deno execution process:

**Title: allow_networking Parameter Flow**

```mermaid
graph TB
    UserCall["run_mcp_server(<br/>allow_networking=True)"]
    PrepEnv["prepare_deno_env(<br/>allow_networking)"]
    DenoRun["_deno_run_args(<br/>allow_networking)"]
    
    InstallArgs["_deno_install_args()"]
    InstallNet["--allow-net<br/>(always enabled)"]
    
    ExecArgs["Execution args"]
    CondNet["--allow-net<br/>(conditional)"]
    NoNet["NO --allow-net"]
    
    UserCall --> PrepEnv
    PrepEnv --> InstallArgs
    PrepEnv --> DenoRun
    
    InstallArgs --> InstallNet
    
    DenoRun --> ExecArgs
    ExecArgs -->|"if allow_networking"| CondNet
    ExecArgs -->|"if not allow_networking"| NoNet
```

**Sources:** [mcp_run_python/main.py:29](), [mcp_run_python/main.py:84](), [mcp_run_python/main.py:186]()

**Parameter Flow Through Functions:**

| Function | Line | Behavior |
|----------|------|----------|
| `run_mcp_server()` | [mcp_run_python/main.py:29]() | `allow_networking: bool = True` parameter |
| `prepare_deno_env()` | [mcp_run_python/main.py:84]() | `allow_networking: bool = True` parameter |
| `async_prepare_deno_env()` | [mcp_run_python/main.py:147]() | `allow_networking: bool = True` parameter |
| `_deno_run_args()` | [mcp_run_python/main.py:189-190]() | `if allow_networking: args += ['--allow-net']` |

**Default Behavior:**

| Phase | Network Access | Rationale |
|-------|---------------|-----------|
| Installation | Always enabled | Required to download packages from PyPI |
| Execution | Enabled by default | Most code needs network access |
| User override | Set `allow_networking=False` | Disable network for specific use cases |

**⚠️ Security Impact:** When `allow_networking=True`, Python code can make arbitrary HTTP requests, potentially exfiltrating data or launching network attacks. Setting to `False` only provides marginal security improvement since JavaScript execution can still bypass this restriction.

**Sources:** [mcp_run_python/main.py:29](), [mcp_run_python/main.py:84](), [mcp_run_python/main.py:147](), [mcp_run_python/main.py:189-190]()

---

## Attack Surface Summary

### Effective Protections

The following protections **do work** as intended:

| Protection | Implementation | What It Prevents |
|-----------|----------------|------------------|
| Package tampering | Two-phase installation with read-only execution | ✓ Modification of installed .whl files |
| Direct filesystem writes | No `--allow-write` in `_deno_run_args()` | ✓ Direct Python filesystem access |
| Stdout/stderr isolation | Output capture in [runCode.ts:89-96]() | ✓ Controlled logging |

**Sources:** [mcp_run_python/main.py:180-205](), [mcp_run_python/deno/src/runCode.ts:89-96]()

---

### Critical Failures

The following attack vectors **cannot be prevented**:

**Title: Unmitigated Attack Vectors**

```mermaid
graph TB
    PyCode["Python Code"]
    
    subgraph "Bypass Methods"
        JSExec["pyodide.runJs()"]
        JSModule["import js"]
        FFI["FFI Object Access"]
    end
    
    subgraph "Consequences"
        RuntimeAccess["Full Deno Runtime"]
        FileWrite["Arbitrary File Write"]
        RuntimeTaint["Persistent Taint"]
        Memory["Memory Exhaustion"]
        ProcSpawn["Process Spawning"]
    end
    
    PyCode --> JSExec
    PyCode --> JSModule
    PyCode --> FFI
    
    JSExec --> RuntimeAccess
    JSModule --> RuntimeAccess
    FFI --> RuntimeAccess
    
    RuntimeAccess --> FileWrite
    RuntimeAccess --> RuntimeTaint
    RuntimeAccess --> Memory
    RuntimeAccess --> ProcSpawn
```

**Sources:** [README.md:29-33]()

| Attack Category | Methods | Impact | Mitigation |
|----------------|---------|--------|------------|
| **JavaScript Execution** | `pyodide.runJs()`, `js.eval()`, FFI | Complete sandbox escape | ❌ None available |
| **Runtime Tainting** | Modify globals, prototype pollution | Persistent control across executions | ❌ None available |
| **Resource Exhaustion** | Infinite loops, memory allocation | OOM, CPU exhaustion | ❌ No Deno limits |
| **Network Attacks** | Arbitrary HTTP requests when `allow_networking=True` | Data exfiltration, SSRF | ⚠️ Set `allow_networking=False` (partial) |

**Sources:** [README.md:29-33]()

---

## Pyodide Execution Environment

### Virtual Filesystem Setup

The `RunCode.prepEnv()` method initializes Pyodide and creates a virtual filesystem for the environment preparation module:

Lines [mcp_run_python/deno/src/runCode.ts:115-121]():
```typescript
const dirPath = '/tmp/mcp_run_python'
sys.path.append(dirPath)
const pathlib = pyodide.pyimport('pathlib')
pathlib.Path(dirPath).mkdir()
const moduleName = '_prepare_env'
pathlib.Path(`${dirPath}/${moduleName}.py`).write_text(preparePythonCode)
```

**Filesystem Structure:**

| Path | Type | Purpose | Access |
|------|------|---------|--------|
| `/tmp/mcp_run_python/` | Virtual directory | Module storage | Read/write within WASM |
| `_prepare_env.py` | Python module | Dependency installer | Loaded by Pyodide |
| `/` | Virtual root | Pyodide filesystem root | Isolated from host |

**⚠️ Security Limitation:** This virtual filesystem isolation is **completely bypassed** when Python code executes JavaScript that accesses the real Deno filesystem.

**Sources:** [mcp_run_python/deno/src/runCode.ts:115-121]()

### Code Execution Path

Lines [mcp_run_python/deno/src/runCode.ts:58-74]() show the execution flow:
```typescript
try {
  const rawValue = await pyodide.runPythonAsync(file.content, {
    globals: pyodide.toPy({ ...(globals || {}), __name__: '__main__' }),
    filename: file.name,
  })
  return {
    status: 'success',
    output: this.takeOutput(sys),
    returnValueJson: preparePyEnv.dump_json(rawValue, alwaysReturnJson),
  }
} catch (err) {
  return {
    status: 'run-error',
    output: this.takeOutput(sys),
    error: formatError(err),
  }
}
```

The `pyodide.runPythonAsync()` method executes user code with:
- Custom `globals` dictionary (can include user-provided variables)
- `__name__ = '__main__'` for script-like execution
- Named file for better error messages

**Sources:** [mcp_run_python/deno/src/runCode.ts:58-74]()

---

## Security Audit Checklist

When evaluating the security of a mcp-run-python deployment:

- [ ] Verify Deno version is up-to-date (check for security patches)
- [ ] Confirm `allow_networking` is set appropriately for your use case
- [ ] Ensure no additional Deno permission flags are added by deployment scripts
- [ ] Validate that dependencies are from trusted sources
- [ ] Review installed package list for known vulnerabilities
- [ ] Implement container-level resource limits (CPU, memory)
- [ ] Configure network policies if `allow_networking=True`
- [ ] Monitor for unusual execution patterns (long-running code, high memory usage)

**Sources:** [mcp_run_python/main.py:21-59](), [mcp_run_python/main.py:68-128]()

---

