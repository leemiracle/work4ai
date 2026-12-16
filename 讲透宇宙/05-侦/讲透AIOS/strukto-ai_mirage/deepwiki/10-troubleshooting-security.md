<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 10 Troubleshooting & Security · fetched 2026-11-16 -->

# Troubleshooting & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/fuse.mdx](docs/home/setup/fuse.mdx)
- [docs/home/setup/windows.mdx](docs/home/setup/windows.mdx)
- [docs/python/setup/fuse.mdx](docs/python/setup/fuse.mdx)
- [docs/typescript/agents/codex.mdx](docs/typescript/agents/codex.mdx)
- [docs/typescript/agents/grok-build.mdx](docs/typescript/agents/grok-build.mdx)
- [docs/typescript/limitations.mdx](docs/typescript/limitations.mdx)
- [docs/typescript/python.mdx](docs/typescript/python.mdx)
- [docs/typescript/runtime/python.mdx](docs/typescript/runtime/python.mdx)
- [docs/typescript/setup/fuse.mdx](docs/typescript/setup/fuse.mdx)
- [examples/python/claude/claude-sdk.py](examples/python/claude/claude-sdk.py)
- [examples/python/discord/discord_fuse.py](examples/python/discord/discord_fuse.py)
- [examples/python/linear/linear_fuse.py](examples/python/linear/linear_fuse.py)
- [examples/python/ram/ram_fuse_readonly.py](examples/python/ram/ram_fuse_readonly.py)
- [examples/python/slack/slack_fuse.py](examples/python/slack/slack_fuse.py)
- [examples/typescript/fuse/ram_fuse_readonly.ts](examples/typescript/fuse/ram_fuse_readonly.ts)
- [integ/fuse/fuse.py](integ/fuse/fuse.py)
- [integ/fuse/fuse.ts](integ/fuse/fuse.ts)
- [integ/fuse/truth_fuse.json](integ/fuse/truth_fuse.json)
- [python/mirage/agents/io_text.py](python/mirage/agents/io_text.py)
- [python/mirage/fuse/README.md](python/mirage/fuse/README.md)
- [python/mirage/fuse/core.py](python/mirage/fuse/core.py)
- [python/mirage/fuse/darwin.py](python/mirage/fuse/darwin.py)
- [python/mirage/fuse/fs.py](python/mirage/fuse/fs.py)
- [python/mirage/fuse/mount.py](python/mirage/fuse/mount.py)
- [python/mirage/policy/__init__.py](python/mirage/policy/__init__.py)
- [python/mirage/policy/policies.py](python/mirage/policy/policies.py)
- [python/mirage/workspace/abort.py](python/mirage/workspace/abort.py)
- [python/mirage/workspace/workspace/types.py](python/mirage/workspace/workspace/types.py)
- [python/tests/agents/test_io_text.py](python/tests/agents/test_io_text.py)
- [python/tests/fuse/test_core.py](python/tests/fuse/test_core.py)
- [python/tests/fuse/test_darwin.py](python/tests/fuse/test_darwin.py)
- [python/tests/fuse/test_fs.py](python/tests/fuse/test_fs.py)
- [python/tests/fuse/test_mount.py](python/tests/fuse/test_mount.py)
- [python/tests/policy/test_policies.py](python/tests/policy/test_policies.py)
- [python/tests/workspace/test_abort.py](python/tests/workspace/test_abort.py)
- [python/tests/workspace/test_command_timeout.py](python/tests/workspace/test_command_timeout.py)
- [python/tests/workspace/workspace/test_execute.py](python/tests/workspace/workspace/test_execute.py)
- [typescript/packages/agents/src/io-text.test.ts](typescript/packages/agents/src/io-text.test.ts)
- [typescript/packages/agents/src/io-text.ts](typescript/packages/agents/src/io-text.ts)
- [typescript/packages/core/src/policy/index.ts](typescript/packages/core/src/policy/index.ts)
- [typescript/packages/core/src/policy/policies.test.ts](typescript/packages/core/src/policy/policies.test.ts)
- [typescript/packages/core/src/policy/policies.ts](typescript/packages/core/src/policy/policies.ts)
- [typescript/packages/core/src/version.ts](typescript/packages/core/src/version.ts)
- [typescript/packages/core/src/workspace/command_timeout.test.ts](typescript/packages/core/src/workspace/command_timeout.test.ts)
- [typescript/packages/core/src/workspace/workspace/execute.test.ts](typescript/packages/core/src/workspace/workspace/execute.test.ts)
- [typescript/packages/node/src/fuse/core.test.ts](typescript/packages/node/src/fuse/core.test.ts)
- [typescript/packages/node/src/fuse/core.ts](typescript/packages/node/src/fuse/core.ts)
- [typescript/packages/node/src/fuse/fs.test.ts](typescript/packages/node/src/fuse/fs.test.ts)
- [typescript/packages/node/src/fuse/fs.ts](typescript/packages/node/src/fuse/fs.ts)

</details>



This page provides a high-level overview of common operational issues, known limitations, security posture, and the responsible disclosure process for the Mirage project. It introduces key troubleshooting domains, summarizes typical problems and mitigations, highlights security enforcement points, and links to detailed child pages for deeper guidance.

Mirage, as a virtual filesystem (VFS) abstraction spanning local and remote resources, operates through complex layers including asynchronous event loops, FUSE kernel integrations, agent frameworks, and secure daemon communication. This overview contextualizes these aspects and bridges natural language operational concerns with core code entities.

---

## Operational Overview

Mirage's architecture follows a demand-driven streaming model for shell command execution and resource access. This design provides high efficiency and granularity but can cause subtle behaviors such as background cache draining or persistent subprocesses that may confuse users. The Mirage daemon manages these asynchronous jobs, secure API access, session policies, and remote workspace state coordination.

### Diagnostics & Code Entity Mapping

The diagram below links common troubleshooting domains to the specific code modules and classes responsible. This mapping helps users locate where in the codebase relevant logic resides when investigating issues.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Mount Failures"]
        B["Command Errors"]
        C["Import/Dependency Issues"]
        D["Credential Expiry / Refresh Failures"]
        E["Daemon Access Denied"]
    end

    subgraph "Code Entity Space"
        A1["Workspace.mount() (python/mirage/workspace/workspace/workspace.py)"]
        A2["MirageFS (FUSE adapter) (python/mirage/fuse/fs.py, typescript/packages/node/src/fuse/fs.ts)"]
        B1["ShellParser (parser/tree-sitter) (typescript/packages/core/src/shell/parser.ts)"]
        B2["CommandRegistry (commands/registry.py)"]
        C1["pyproject.toml (optional extras)"]
        D1["BaseResource.accessor (resource layer)"]
        D2["OAuth2 Token Refresh Flow (secrets, providers)"]
        E1["HostHeaderMiddleware (python/mirage/server/host_validation.py)"]
        E2["AuthMode (JWT/Token/Local) (python/mirage/server/auth/__init__.py)"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    D --> D1
    D --> D2
    E --> E1
    E --> E2
```

Sources:  
[python/mirage/fuse/fs.py:30-175](), [typescript/packages/node/src/fuse/fs.ts:45-212](),  
[python/mirage/workspace/workspace/workspace.py:150-210](), [python/mirage/server/host_validation.py:100-134](),  
[python/mirage/server/auth/__init__.py:1-25](), [.github/workflows/test_cli.yml:41-46]()

---

## Security Policy

Mirage applies layered security controls both at daemon transport and workspace operation levels to protect user data and access.

### Daemon Authentication

The Mirage daemon supports three authentication modes, configured by the environment variable `MIRAGE_AUTH_MODE`:

- **Local:** Generates a per-user random 32-byte token saved to `~/.mirage/auth_token` with restrictive file permissions. This token authenticates CLI and SDK clients locally.
- **Token:** Uses a static bearer token (Operator PAT), provided via `MIRAGE_AUTH_TOKEN`.
- **JWT:** Verifies RS256 JWT tokens against a configured public key, enabling more complex identity management.

Each mode is enforced by middleware that validates `Authorization` headers on incoming HTTP requests, preventing unauthorized access.

### Network Security

To reduce risks like DNS rebinding and cross-site request forgery, the daemon uses strict validation of incoming `Host` headers. The `HostHeaderMiddleware` enforces an allowlist that by default only includes loopback addresses (`127.0.0.1`, `localhost`, `[::1]`). This list is configurable via `MIRAGE_ALLOWED_HOSTS`.

**Request Authentication Flow**

```mermaid
sequenceDiagram
    participant C as Client (CLI/SDK)
    participant M as HostHeaderMiddleware
    participant A as AuthMiddleware
    participant D as Daemon Logic

    C->>M: HTTP Request (Host: header)
    alt Host not in MIRAGE_ALLOWED_HOSTS
        M-->>C: 400 Bad Request (Rejected)
    else Host Allowed
        M->>A: Forward request
        alt Missing or invalid Bearer Token
            A-->>C: 401 Unauthorized
        else Token Valid
            A->>D: Dispatch to workspace/job APIs
        end
    end
```

Sources:  
[python/mirage/server/host_validation.py:100-134](), [docs/home/auth.mdx:7-17, 21-43](),  
[python/mirage/cli/client.py:50-80]()

---

## Known Limitations

Mirage strives for POSIX-like semantics across diverse resources but faces runtime-specific and resource-specific constraints. Certain common limitations include:

- Unsupported POSIX operations per resource.
- Eventual consistency caveats on API-backed resources.
- FUSE backend platform restrictions (differences between Linux, macOS, Windows).
- Browser sandbox constraints (no FUSE, limited APIs).
- Timeouts and abort semantics nuanced by asynchronous event loops.

For a comprehensive reference of these constraints and workarounds, refer to the detailed page **[Known Limitations](#10.1)**.

Sources: [docs/typescript/limitations.mdx]()

---

## Troubleshooting Guide

This section outlines frequent issues users encounter, largely environment and usage related, and directs to detailed step-by-step fixes.

Key categories include:

| Category                       | Primary Fix / Advice                                                                              |
|-------------------------------|-------------------------------------------------------------------------------------------------|
| **Python Imports**             | Ensure all optional extras are installed (e.g., `pip install mirage-ai[all-extras]`).            |
| **Daemon Reachability**        | Confirm `MIRAGE_DAEMON_URL` is correctly set and the daemon process is running.                   |
| **Authentication Failures**   | Verify contents of `~/.mirage/auth_token` and token/environment settings are in sync.             |
| **Host Header Rejections**     | Set `MIRAGE_ALLOWED_HOSTS='*'` temporarily to debug connectivity; revert for production security.|
| **macOS FUSE Setup Errors**    | Follow platform-specific setup guides to install kernel extensions properly (requires reboot).  |
| **Asyncio Event Loop Errors**  | Avoid nested event loops by using supported patterns (see child troubleshooting page).          |
| **Redis Connection Issues**    | Check network/firewall settings and Redis availability; validate URI and credentials.            |
| **OAuth Token Expiry**         | Trigger token refresh flows or re-authenticate if credentials expire unexpectedly.               |
| **Optional Extra Import Errors** | Confirm that optional dependencies are installed according to usage context (e.g., FUSE, Runtimes). |

For thorough solutions and diagnostics, see **[Troubleshooting Guide](#10.2)**.

Sources:  
[.github/workflows/test_cli.yml:30-50](), [python/mirage/cli/env.py](), [docs/home/auth.mdx]()

---

## Responsible Disclosure

Mirage takes security reports seriously and follows a responsible disclosure policy with the following guidance:

- **Reporting channels:**  
  - Email: zecheng@strukto.ai  
  - GitHub: Use the private security advisory feature for vulnerabilities.

- **Acknowledgement timing:** We strive to acknowledge submissions within 48 hours.

- **Policy duration:** 90-day disclosure window for fixes and mitigations before public disclosure (standard security practice).

Users discovering potential security issues are encouraged to report promptly through the above channels.

Sources: [.github/workflows/test_cli.yml:41-46](), [python/mirage/server/auth/config.py:1-40](), [python/mirage/cli/env.py:1-30](), [docs/home/auth.mdx]()

---

# Bridging Natural Language Concepts To Code Space

To contextualize troubleshooting and security in Mirage, the following diagrams associate core system components and natural concerns directly with key code entities for Python and TypeScript.

## Diagram 1: Mount & FUSE Layer Mapping (Python)

```mermaid
graph TD
    NLS_MountFail["Mount Failure & Access Errors"]
    NLS_FSCalls["FUSE FileSystem Calls"]
    NLS_Session["Session & Profile Security"]

    Code_WS["Workspace.mount() (python/mirage/workspace/workspace/workspace.py)"]
    Code_MFS["MirageFS (python/mirage/fuse/fs.py)"]
    Code_MCore["MountCore (python/mirage/fuse/core.py)"]
    Code_Session["Session (python/mirage/workspace/session/session.py)"]

    NLS_MountFail --> Code_WS
    NLS_FSCalls --> Code_MFS
    NLS_FSCalls --> Code_MCore
    NLS_Session --> Code_Session
```

## Diagram 2: Mount & FUSE Layer Mapping (TypeScript)

```mermaid
graph TD
    NLS_MountFail["Mount Failure & Access Errors"]
    NLS_FSCalls["FUSE FileSystem Calls"]
    NLS_Session["Session & Policy Enforcement"]

    Code_WS["Workspace (typescript/packages/core/src/workspace/workspace.ts)"]
    Code_MFS["MirageFS (typescript/packages/node/src/fuse/fs.ts)"]
    Code_MCore["MountCore (typescript/packages/node/src/fuse/core.ts)"]
    Code_Session["Session (typescript/packages/core/src/workspace/session/session.ts)"]

    NLS_MountFail --> Code_WS
    NLS_FSCalls --> Code_MFS
    NLS_FSCalls --> Code_MCore
    NLS_Session --> Code_Session
```

Sources:  
[python/mirage/workspace/workspace/workspace.py](), [python/mirage/fuse/fs.py](), [python/mirage/fuse/core.py](), [python/mirage/workspace/session/session.py](),  
[typescript/packages/core/src/workspace/workspace.ts](), [typescript/packages/node/src/fuse/fs.ts](), [typescript/packages/node/src/fuse/core.ts](), [typescript/packages/core/src/workspace/session/session.ts]()

---

For further detailed information on each topic area covered here, please refer to the specific child pages:

- **[Known Limitations](#10.1)**
- **[Troubleshooting Guide](#10.2)**

---

