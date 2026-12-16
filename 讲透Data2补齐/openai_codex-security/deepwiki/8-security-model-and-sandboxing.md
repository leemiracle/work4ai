<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 8 Security Model and Sandboxing · fetched 2026-11-22 -->

# Security Model and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/src/helpers/inventory-git.ts](plugins/codex-security/mcp-app/src/helpers/inventory-git.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/src/trusted-executable.ts](sdk/typescript/src/trusted-executable.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/inventory-input.test.ts](sdk/typescript/tests-ts/inventory-input.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)
- [sdk/typescript/tests-ts/trusted-executable.test.ts](sdk/typescript/tests-ts/trusted-executable.test.ts)

</details>



Codex Security is designed to analyze untrusted codebases. Because the scanning process involves executing Python-based skills, interacting with local filesystems, and managing API credentials, the system implements a multi-layered security architecture to prevent unauthorized file access, credential leakage, and execution of malicious shims.

The security model focuses on primary areas: protected roots, output isolation, credential home permissions, trusted executables, environment sanitization, and sandboxed deployment.

### High-Level Architecture

The following diagram illustrates how the `CodexSecurity` orchestration layer bridges the gap between high-level scan requests and the low-level sandboxed execution environment.

**Scan Orchestration to Sandbox Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent/Model)"
        A["Skill Instructions (SKILL.md)"]
        B["Model Output (Proposed Patches)"]
    end

    subgraph "Code Entity Space (TypeScript SDK)"
        C["CodexSecurity.run()"]
        D["resolveTrustedExecutable()"]
        E["prepareOutputDir()"]
        F["resolveDeepWorkerParentSandbox()"]
    end

    subgraph "Code Entity Space (Plugin/OS)"
        G["Codex Worker Sandbox"]
        H["Protected Root (Repository)"]
        I["Output Directory (Artifacts)"]
    end

    A --> C
    C --> D
    C --> E
    C --> F
    D -- "Sanitizes PATH" --> G
    E -- "Enforces Isolation" --> I
    F -- "Restricts Permissions" --> G
    G -- "Read-Only Mount" --> H
    G -- "Write Mount" --> I
```
Sources: [sdk/typescript/src/runtime.ts:20-25](), [sdk/typescript/src/trusted-executable.ts:134-147](), [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-32]()

---

### Protected Roots and Output Isolation

The system uses a **Protected Root** concept to define the boundary of the repository under scan. To prevent "scan-in-scan" loops and accidental exposure of findings, the SDK enforces strict rules ensuring that output directories and state stores reside outside the repository being scanned.

The SDK validates relative paths, manages descriptor-relative I/O to defend against symlink and TOCTOU attacks, and handles Windows-specific path restrictions and ACL inheritance.

For details, see [Path Protection and Output Isolation](#8.1).

Sources: [sdk/typescript/src/runtime.ts:86-89](), [sdk/typescript/src/targets.ts:20-22]()

---

### Credential Home Permissions

The SDK isolates authentication credentials, session databases, and configuration state within a dedicated credential home directory managed by `prepareCodexSecurityCredentialHome` [sdk/typescript/src/runtime.ts:91-92]() and `requirePrivateCredentialHome` [sdk/typescript/src/runtime.ts:98-98](). 

On POSIX platforms, strict permissions (such as `0700`) are enforced to ensure that private keys and tokens cannot be read by other local users. On Windows, the runtime inspects Discretionary Access Control Lists (DACLs) using helper utilities like `inspectWindowsCredentialAcl` to verify volume ownership and secure ancestry before storing sensitive materials [sdk/typescript/tests-ts/runtime.test.ts:85-88]().

Sources: [sdk/typescript/tests-ts/runtime.test.ts:75-113](), [sdk/typescript/src/runtime.ts:91-103]()

---

### Trusted Executable Resolution

To prevent a malicious repository from hijacking system commands (e.g., by placing a fake `git` binary in `node_modules/.bin`), the SDK implements `resolveTrustedExecutable` [sdk/typescript/src/trusted-executable.ts:134-138]() and `inspectTrustedExecutable` [sdk/typescript/src/trusted-executable.ts:149-153]().

This subsystem:
* **Sanitizes PATH**: Strips any directory entries that fall within the designated protected roots [sdk/typescript/src/trusted-executable.ts:166-167]().
* **Validates Binaries**: Verifies executable permissions and checks wrapper safety.
* **Canonicalization**: Resolves symlinks via `realpath` to prevent directory traversal or bypasses [sdk/typescript/src/trusted-executable.ts:44-46]().

**Executable Resolution Flow**
```mermaid
graph LR
    subgraph "Input"
        Candidate["'git'"]
        Env["Environment PATH"]
        Root["Protected Root"]
    end

    subgraph "inspectTrustedExecutable()"
        Step1["Filter PATH entries inside Root"]
        Step2["Check executable permissions"]
        Step3["Validate file existence & canonical path"]
    end

    subgraph "Result"
        Trusted["/usr/bin/git"]
        CleanEnv["Sanitized PATH"]
    end

    Candidate --> Step2
    Env --> Step1
    Root --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Trusted
    Step3 --> CleanEnv
```
Sources: [sdk/typescript/src/trusted-executable.ts:134-200](), [sdk/typescript/tests-ts/trusted-executable.test.ts:154-188]()

---

### Environment Sanitization and Redaction

Before launching helper processes or dispatching prompts to model workers, the runtime sanitizes execution environments [plugins/codex-security/.mcp.json:7-64](). Sensitive keys (such as `OPENAI_API_KEY`, `CODEX_API_KEY`, and alternative provider secrets) are filtered or securely routed through controlled IPC channels, preventing leakage into untrusted plugin scripts.

Environment variables are normalized to ensure consistent behavior across platforms, stripping malformed entries and guarding against dynamic loader injections (`LD_PRELOAD`, `DYLD_INSERT_LIBRARIES`).

Sources: [sdk/typescript/src/runtime.ts:157-164](), [plugins/codex-security/.mcp.json:7-64]()

---

### Sandboxed Deployment

When running in containerized environments, the system leverages multi-stage Docker builds, secure entrypoint scripts, and strict sandbox profile definitions. The `resolveDeepWorkerParentSandbox` function ensures that background workers operate under read-only restrictions with explicit filesystem grant/deny policies [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-32]().

For details, see [Docker Container Deployment](#8.2).

Sources: [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-52]()

---

### Security Best Practices for Users

* **Permissions**: Only scan code you own or have explicit authorization to assess.
* **Review**: Always review proposed patches and remediation workflows before applying them to production source code.
* **Storage**: Store scan outputs, logs, and state databases in secure locations, as they contain snippets of source code and detailed vulnerability telemetry.

Sources: [sdk/typescript/src/runtime.ts:148-154]()

---

