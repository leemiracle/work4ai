<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 8 Security · fetched 2026-11-19 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/cleanup_windows_sandbox.py](scripts/cleanup_windows_sandbox.py)
- [src/qwenpaw/sandbox/__init__.py](src/qwenpaw/sandbox/__init__.py)
- [src/qwenpaw/sandbox/bubblewrap_sandbox.py](src/qwenpaw/sandbox/bubblewrap_sandbox.py)
- [src/qwenpaw/sandbox/config.py](src/qwenpaw/sandbox/config.py)
- [src/qwenpaw/sandbox/linux_sandbox.py](src/qwenpaw/sandbox/linux_sandbox.py)
- [src/qwenpaw/sandbox/local_sandbox.py](src/qwenpaw/sandbox/local_sandbox.py)
- [src/qwenpaw/sandbox/macos_sandbox.py](src/qwenpaw/sandbox/macos_sandbox.py)
- [src/qwenpaw/sandbox/windows_appcontainer_sandbox.py](src/qwenpaw/sandbox/windows_appcontainer_sandbox.py)
- [src/qwenpaw/sandbox/windows_elevated_sandbox.py](src/qwenpaw/sandbox/windows_elevated_sandbox.py)
- [src/qwenpaw/sandbox/windows_unelevated_sandbox.py](src/qwenpaw/sandbox/windows_unelevated_sandbox.py)
- [tests/unit/sandbox/test_bubblewrap_sandbox.py](tests/unit/sandbox/test_bubblewrap_sandbox.py)
- [tests/unit/sandbox/test_config.py](tests/unit/sandbox/test_config.py)
- [tests/unit/sandbox/test_linux_sandbox.py](tests/unit/sandbox/test_linux_sandbox.py)
- [tests/unit/sandbox/test_unenforced_config.py](tests/unit/sandbox/test_unenforced_config.py)
- [website/public/docs/mcp.en.md](website/public/docs/mcp.en.md)
- [website/public/docs/mcp.zh.md](website/public/docs/mcp.zh.md)
- [website/public/docs/security.en.md](website/public/docs/security.en.md)
- [website/public/docs/security.zh.md](website/public/docs/security.zh.md)

</details>



Overview of QwenPaw's multi-layer security model. This page serves as a high-level parent overview of QwenPaw's security subsystem. For complete technical details, custom configurations, and deep-dive implementations, refer to the child pages:
- [Tool Guard & File Guard](#8.1)
- [Skill Scanner & Secret Store](#8.2)
- [Sandbox & Resource Governance](#8.3)

QwenPaw implements a robust multi-layer security model protecting agents from malicious inputs, unsafe skills, and unauthorized system access. This defense-in-depth strategy combines runtime validation, filesystem protections, OS-level isolation, pre-execution scanning, and access control policies to secure your AI agent environment. Configuration is managed primarily through the Web Console (**Settings → Security**) or via `config.json` [website/public/docs/security.en.md:1-29]().

---

## Security Architecture

The core architecture entails five complementary layers that interlock for comprehensive security coverage:

```
Security Architecture:
├─ Governance Policy — Runtime tool call protection
│  Detects dangerous commands, injections, and malicious patterns
│  using YAML regex rules plus quote-aware shell evasion analysis
│
├─ File Guard — Sensitive file access control
│  Prevents unauthorized filesystem operations on protected paths
│
├─ Sandbox — OS kernel-level execution isolation
│  Restricts command execution inside confined virtual environments
│  using native platform mechanisms (Seatbelt / bubblewrap / AppContainer)
│
├─ Skill Scanner — Pre-activation skill security scanning
│  Analyzes skill source code for embedded threats and secrets before enablement
│
└─ Access Policy — Declarative access control
   Applies fine-grained, source-aware authorization rules per capability
```

**Additional Feature:** Web Authentication optionally protects Console access via login verification.

This architecture uses a mixin-based approach to intercept tool calls (`ToolGuardMixin`), centralize policy enforcement (`GovernancePolicy`), manage sandbox execution (`ResourceGovernor`), and secure skills (`SkillScanner`). Decisions and audit records flow through a coherent pipeline that enforces layered checks [website/public/docs/security.en.md:9-29]().

### Diagram: Security Architecture Overview Bridging Natural Language and Code Entity Spaces

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserIntent["User Intent"]
    end

    subgraph "CodeEntitySpace"
        ToolGuardMixin["ToolGuardMixin"]
        GovernancePolicy["GovernancePolicy"]
        ResourceGovernor["ResourceGovernor"]
        SkillScanner["SkillScanner"]
        ShellEvasionGuardian["ShellEvasionGuardian"]
        AuditLog["AuditLog"]
        ToolRegistry["ToolRegistry"]
    end

    subgraph "ExecutionLayer"
        PolicyGuardedTool["PolicyGuardedTool"]
        ExecuteShellCommand["execute_shell_command"]
        ReadWriteFile["read_file / write_file"]
        SkillActivation["SkillActivation"]
    end

    UserIntent --> ToolGuardMixin
    ToolGuardMixin -- "ToolCallSpec" --> GovernancePolicy
    GovernancePolicy -- "ToolRegistry Lookup / Rule Matching" --> ToolRegistry
    GovernancePolicy -- "Shell Evasion Checks" --> ShellEvasionGuardian
    GovernancePolicy -- "GovernanceDecision (ALLOW / DENY / ASK)" --> ResourceGovernor
    ResourceGovernor -- "SandboxConfig applied" --> PolicyGuardedTool
    PolicyGuardedTool --> ExecuteShellCommand
    ToolGuardMixin -- "File Access Inspection" --> ReadWriteFile
    ResourceGovernor -- "Audit Recording" --> AuditLog
    SkillActivation -- "Pre-activation scanning" --> SkillScanner
```

Sources:  
[website/public/docs/security.en.md:9-29](),  
[src/qwenpaw/governance/policy.py:39-63](),  
[src/qwenpaw/governance/resource_governor.py:44-178](),  
[src/qwenpaw/governance/audit.py:26-90](),  
[src/qwenpaw/governance/tool_registry.py:27-45](),  
[src/qwenpaw/security/tool_guard/engine.py:59-201]()

---

## Tool Guard & File Guard

**Tool Guard** intercepts all tool invocation requests before execution to analyze inputs for dangerous patterns. It combines these detection mechanisms:

- **YAML-driven Regex Rules:** Configurable in `policy.yaml`, these rules detect command injections, reverse shells, data exfiltration commands, privilege escalations, and more by matching tool names and parameter patterns.
- **ShellEvasionGuardian:** A quote-aware, advanced heuristic detector that identifies shell obfuscation, command substitution, and evasion techniques that evade simplistic regex detection.

When high-severity (CRITICAL or HIGH) violations are detected, the system requires explicit user approval for the command in interactive contexts. Non-interactive invocations log findings and may be denied based on configuration (e.g., `denied_tools`). The guard's scope covers shell commands, file operations, and network calls and detects both high-level behavioral patterns and detailed payloads [website/public/docs/security.en.md:44-61]().

**File Guard** complements Tool Guard by blocking filesystem operations targeting explicitly protected files or directories. These deny lists include secret directories (e.g., `.qwenpaw.secret`), user-configured sensitive paths, and sensitive files. File paths are normalized for cross-platform consistency and expanded from environment variables for reliable detection, regardless of how tool parameters are specified. This adds a critical layer of protection against unauthorized file read/write operations [src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204]().

### Key Components for Tool Guard & File Guard

| Component               | Code Entity                     | Role / Description                                                  |
|-------------------------|--------------------------------|--------------------------------------------------------------------|
| Governance Policy       | `GovernancePolicy` (`policy.py`)             | Core policy engine applying YAML rules, user rules, and deep scan findings to decide allow/deny/ask.  |
| Tool Call Specification | `ToolCallSpec` (`policy.py`)                 | Represents a tool call invocation including tool name, target, agent and session context.           |
| Tool Registry           | `ToolRegistry` (`tool_registry.py`)          | Central registry of tool metadata: type, target param names, sandbox requirements.                   |
| Shell Evasion Detector  | `ShellEvasionGuardian` (`shell_evasion_guardian.py`) | Stateful quote-aware scanner for command obfuscation evasion patterns.                              |
| File Guard              | `FilePathToolGuardian` (in `tool_guard/guardians/file_guardian.py`) | Detects and blocks access to sensitive file paths.                            |
| Tool Guard Engine       | `ToolGuardEngine` (`tool_guard/engine.py`)   | Orchestrates all active guardians, aggregates findings, and decides final verdict.                  |
| Policy Enforcement      | `PolicyGuardedTool` (conceptual wrapper)    | Applies governance and sandbox restrictions on tool execution.                                   |

For full technical details, including custom rule syntax, approval flows, and security settings UI, see the child page [Tool Guard & File Guard](#8.1).

Sources:  
[website/public/docs/security.en.md:44-96](),  
[src/qwenpaw/governance/policy.py:39-63](),  
[src/qwenpaw/security/tool_guard/engine.py:59-201](),  
[src/qwenpaw/security/tool_guard/guardians/file_guardian.py:1-204]()

---

## Skill Scanner & Secret Store

The **Skill Scanner** acts as a static code analyzer that inspects new skills before agent enablement. It detects embedded threats such as prompt injection attempts, unsafe code patterns, or hardcoded secrets. The scanner supports configurable enforcement modes:

- **Block:** Reject skill enablement for unsafe code detected.  
- **Warn:** Allow enablement but with a warning shown.  
- **Off:** Disable scanning for legacy compatibility.

A content-hash whitelist mechanism allows trusted skills to bypass scanning with explicit approval, improving flexibility without sacrificing security [website/public/docs/security.en.md:22-41]().

Complementing this, the **Secret Store** provides an encrypted vault for API keys and environment variables. Secrets loaded here are injected securely at runtime, never exposed or logged in plaintext, isolating sensitive credentials from source code or agent conversations.

For detailed mechanisms including prompt injection heuristics, whitelist management, and secret encryption, refer to the child page [Skill Scanner & Secret Store](#8.2).

Sources:  
[website/public/docs/security.en.md:22-41]()

---

## Sandbox & Resource Governance

QwenPaw enforces OS-level isolation to securely contain shell and tool executions. This is achieved via platform-native sandboxing backends:

- **Linux:** Uses `BubblewrapSandbox` as the primary container, with fallback `LinuxSandbox` leveraging Landlock LSM for fine policies.  
- **macOS:** Utilizes the Seatbelt kernel sandbox via `MacOSSandbox`.  
- **Windows:** Chooses among `WindowsAppContainerSandbox` (AppContainer with strict ACLs), `WindowsElevatedSandbox` (admin token with restricted rights), and `WindowsUnelevatedSandbox` (user token with restricted privileges) [src/qwenpaw/sandbox/config.py:9-25](), [src/qwenpaw/sandbox/windows_*.py](). 

At runtime, the **ResourceGovernor** class evaluates tool calls against governance policies, compiles sandbox configurations (mounts, network, I/O limits), enforces resource constraints, and logs all decisions for auditability [src/qwenpaw/governance/resource_governor.py:44-178]().

The **AuditLog** subsystem records every policy assertion and decision into a thread-safe SQLite database (`audit.db`), preserving immutable audit trails for security investigations or review [src/qwenpaw/governance/audit.py:26-90]().

### Diagram: Sandbox and Governance Subsystem Routing Bridging Natural Language and Code Entity Spaces

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        ToolInvocation["Tool Invocation Intent"]
    end

    subgraph "CodeEntitySpace"
        ResourceGovernor["ResourceGovernor"]
        GovernancePolicy["GovernancePolicy"]
        AuditLog["AuditLog"]
    end

    subgraph "SandboxBackends"
        BubblewrapSandbox["BubblewrapSandbox"]
        MacOSSandbox["MacOSSandbox"]
        WindowsAppContainerSandbox["WindowsAppContainerSandbox"]
        WindowsElevatedSandbox["WindowsElevatedSandbox"]
        WindowsUnelevatedSandbox["WindowsUnelevatedSandbox"]
        NoneSandbox["NoneSandbox"]
    end

    ToolInvocation --> ResourceGovernor
    ResourceGovernor -- "assert_policy(tool_call: ToolCallSpec)" --> GovernancePolicy
    GovernancePolicy -- "GovernanceDecision" --> ResourceGovernor
    ResourceGovernor -- "compile_sandbox_config()" --> BubblewrapSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> MacOSSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> WindowsAppContainerSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> WindowsElevatedSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> WindowsUnelevatedSandbox
    ResourceGovernor -- "compile_sandbox_config()" --> NoneSandbox
    ResourceGovernor -- "record_audit(tool_call, decision)" --> AuditLog
```

Sources:  
[website/public/docs/security.en.md:18-29](),  
[src/qwenpaw/governance/policy.py:39-63](),  
[src/qwenpaw/governance/resource_governor.py:44-178](),  
[src/qwenpaw/governance/audit.py:26-90](),  
[src/qwenpaw/sandbox/config.py:9-25](),  
[src/qwenpaw/sandbox/windows_elevated_sandbox.py:1-210](),  
[src/qwenpaw/sandbox/windows_unelevated_sandbox.py:1-229](),  
[src/qwenpaw/sandbox/windows_appcontainer_sandbox.py:1-227]()

For deep technical understanding of sandbox backends, policy evaluation, resource limits, and audit foundations, see the child page [Sandbox & Resource Governance](#8.3).

---

## Web Authentication & Auditing

QwenPaw optionally supports **Web Authentication** to restrict access to the Web Console, requiring user login for administrative control and enhancing operational security [website/public/docs/security.en.md:31-40]().

At runtime, **all tool calls, approval decisions, and policy assertions are logged** via the `AuditLog` singleton. This SQLite-backed log ensures tamper-resistant, detailed traceability of security-relevant operations across all agents and user sessions, critical for compliance and incident response [src/qwenpaw/governance/audit.py:26-90]().

Sources:  
[website/public/docs/security.en.md:31-40](),  
[src/qwenpaw/governance/audit.py:26-90]()

---

# Summary

QwenPaw's multi-layer security framework unites runtime inspection, static analysis, access control, and kernel-level isolation to protect AI agents and their environments. The major components work together:

- **Tool Guard & File Guard:** Runtime interception and blocking of unsafe tool parameters and sensitive file access.
- **Skill Scanner & Secret Store:** Pre-execution skill vetting and secure secret management.
- **Sandbox & Resource Governor:** Secure execution within OS-level sandboxes guided by dynamic policy decisions.
- **Access Policy:** Fine-grained, source- and tool-aware authorization rules governing capability invocation.
- **Web Authentication:** Optional user authentication for administrative console access.

This architecture ensures a defense-in-depth posture that balances flexibility with strong security guarantees.

For complete, in-depth exploration of each component, consult the child pages:

- [Tool Guard & File Guard](#8.1)  
- [Skill Scanner & Secret Store](#8.2)  
- [Sandbox & Resource Governance](#8.3)  

Sources:  
[website/public/docs/security.en.md:1-41]()

---

