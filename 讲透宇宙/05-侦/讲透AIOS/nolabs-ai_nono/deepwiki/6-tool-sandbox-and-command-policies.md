<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 6 Tool Sandbox and Command Policies · fetched 2026-11-16 -->

# Tool Sandbox and Command Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/command_policy.rs](crates/nono-cli/src/command_policy.rs)
- [crates/nono-cli/src/tool-sandbox/credentials.rs](crates/nono-cli/src/tool-sandbox/credentials.rs)
- [crates/nono-cli/src/tool-sandbox/env.rs](crates/nono-cli/src/tool-sandbox/env.rs)
- [crates/nono-cli/src/tool-sandbox/mod.rs](crates/nono-cli/src/tool-sandbox/mod.rs)
- [crates/nono-cli/src/tool-sandbox/platform/linux.rs](crates/nono-cli/src/tool-sandbox/platform/linux.rs)
- [crates/nono-cli/src/tool-sandbox/platform/macos.rs](crates/nono-cli/src/tool-sandbox/platform/macos.rs)
- [crates/nono-cli/src/tool-sandbox/policy.rs](crates/nono-cli/src/tool-sandbox/policy.rs)
- [docs/cli/features/tool-sandbox.mdx](docs/cli/features/tool-sandbox.mdx)

</details>



The **Tool Sandbox** subsystem provides a mechanism for fine-grained, per-command isolation within a larger sandboxed session. While the primary sandbox (see [Core Sandbox Engine](#2)) isolates the main agent process, the Tool Sandbox allows specific tools (e.g., `git`, `curl`, `kubectl`) to be launched into ephemeral, zero-trust child sandboxes with their own unique security policies. This prevents a compromised agent from abusing the broad permissions of its primary session to perform unauthorized actions via sub-processes.

For details on specific aspects, refer to the child pages:
- [Brokered Execution Lifecycle](#6.1)
- [Command Policy Configuration](#6.2)
- [Tool Sandbox Examples](#6.3)

---

### Command Policies Overview

Configuration for this subsystem is defined within the `command_policies` block of a profile. It enables the supervisor to act as a **Capability Broker**, materializing shims that intercept command execution and delegate the actual launch to the supervisor.

*   **Brokered Execution**: Commands are not executed directly. Instead, `nono` materializes a "shim" binary. When the agent calls a tool, the shim communicates with the supervisor to request a brokered launch [crates/nono-cli/src/tool-sandbox/platform/linux.rs:94-99]().
*   **Policy Chaining**: Policies can define which tools a specific command is allowed to invoke (the `can_use` field), creating a directed graph of trusted execution [docs/cli/features/tool-sandbox.mdx:67-73]().
*   **Dynamic Grants**: The system supports dynamic path expansion (e.g., `@git:config-files`) via dynamic providers to grant access to user-specific configuration without hardcoding paths in the profile [crates/nono-cli/src/tool-sandbox/mod.rs:65-65]().

### Conceptual Mapping: Policy to Code

The following diagram illustrates how natural language policy concepts map to specific structures in the `nono-cli` crate.

**Policy Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CommandPolicy"]
        B["InvocationRule"]
        C["ChainingPermission"]
        D["DynamicPath"]
    end

    subgraph "Code Entity Space"
        A --> E["CommandPoliciesConfig"]
        E --> F["CommandPolicyConfig"]
        B --> G["CommandSandboxConfig"]
        C --> H["can_use"]
    end

    subgraph "Expansion Logic"
        D --> I["parse_token"]
        I --> J["read_files"]
    end
```
**Sources:** [crates/nono-cli/src/command_policy.rs:88-121](), [docs/cli/features/tool-sandbox.mdx:12-28]()

---

### Brokered Execution Lifecycle

The lifecycle of a tool invocation involves shim interception, supervisor authentication, and platform-specific sandbox application. The supervisor ensures that the child process receives only the capabilities defined for that specific "edge" in the command policy graph.

*   **Shim Materialization**: `nono` creates a temporary directory containing copies of the `nono` binary (`ShimIdentity`) named after the allowed tools [crates/nono-cli/src/tool-sandbox/platform/linux.rs:101-112]().
*   **Authentication**: The supervisor verifies the shim's identity using `peer_credentials` [crates/nono-cli/src/tool-sandbox/platform/linux.rs:35-35]() and inode verification (`FileId`) to prevent TOCTOU attacks [crates/nono-cli/src/tool-sandbox/platform/macos.rs:103-113]().
*   **Ancestry Walk**: The supervisor performs a trusted ancestry walk (limited by `ANCESTRY_DEPTH_LIMIT`) to ensure the command was invoked by a permitted caller [crates/nono-cli/src/tool-sandbox/platform/linux.rs:69-69]().

For a detailed walkthrough of the handshake, shim IPC protocol, supervisor authentication, and launch specification handling, see [Brokered Execution Lifecycle](#6.1).

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant A as "ChildProcess"
    participant S as "ToolSandboxShimRequest"
    participant V as "ToolSandboxState"
    participant T as "ResolvedCommandBinary"

    A->>S: execve("git", args)
    S->>V: UnixStreamHandshake
    Note over V: Authenticate via peer_credentials
    V->>V: ResolvePlan
    V->>T: SupervisedLaunch
    T-->>V: ExitStatus
    V-->>S: ToolSandboxShimResponse
    S-->>A: Exit
```
**Sources:** [crates/nono-cli/src/tool-sandbox/platform/linux.rs:94-144](), [crates/nono-cli/src/tool-sandbox/platform/macos.rs:142-176](), [docs/cli/features/tool-sandbox.mdx:6-10]()

---

### Command Policy Configuration

Command policies are highly configurable, supporting invocation policies, intercept actions, stdio limits, and dynamic environment wiring.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Invocation Policy** | Controls if a command is `allow`, `deny`, or requires manual approval. | [crates/nono-cli/src/tool-sandbox/command_policy_decision.rs:1-15]() |
| **Intercept Actions** | Mediates specific subcommands (e.g., `Capture` or `Respond` actions). | [crates/nono-cli/src/tool-sandbox/platform/macos.rs:6-9]() |
| **Stdio Limits** | Limits the amount of data a tool can write to prevent log flooding. | [crates/nono-cli/src/tool-sandbox/platform/linux.rs:64-67]() |
| **Dynamic Providers** | Expands dynamic profile tokens for runtime configuration mapping. | [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:1-10]() |

For full schema definitions, parsing rules, and validation details, see [Command Policy Configuration](#6.2).

**Sources:** [crates/nono-cli/src/command_policy.rs:88-121](), [docs/cli/features/tool-sandbox.mdx:46-94]()

---

### Tool Sandbox Examples

To demonstrate how these policies and sandbox profiles work in practice, the codebase includes several real-world examples in the `tool-sandbox-examples/` directory. These configurations cover common development and operational utilities:

- **GitHub CLI (`gh`)**: Demonstrates local socket credentials and scoped API permissions.
- **AWS CLI (`aws`)**: Illustrates credential brokering and SigV4 request signing.
- **Kubernetes (`kubectl`)**: Shows interactive approval workflows and cluster access boundaries.
- **Package Managers (`npm`)**: Mediates external module downloads and cache filesystem mounts.
- **SSH and Git (`git-ssh`)**: Restricts remote shell execution paths and private key access.
- **Container Daemons (`docker`)**: Manages socket mounting and network namespace controls.

For comprehensive configuration walkthroughs for each of these tools, see [Tool Sandbox Examples](#6.3).

**Sources:** [docs/cli/features/tool-sandbox.mdx:1-10]()

---

### Environment and Credential Isolation

Tool sandboxes do not inherit the full environment of the parent agent. Instead, they receive a sanitized environment filtered through pattern matching [crates/nono-cli/src/tool-sandbox/env.rs:8-30](). 

Crucially, the supervisor manages environment injection for brokered children:
*   **Chaining Control**: Injects connection identifiers to enable further tool calls [crates/nono-cli/src/tool-sandbox/env.rs:32-45]().
*   **URL Delegation**: Points browser environment variables at the internal URL open shim when requested [crates/nono-cli/src/tool-sandbox/env.rs:16-18]().
*   **Credential Isolation**: Real credential values are held by a token broker and resolved securely during child environment filtering [crates/nono-cli/src/tool-sandbox/platform/linux.rs:139-141](), [crates/nono-cli/src/tool-sandbox/credentials.rs:10-27]().

**Sources:** [crates/nono-cli/src/tool-sandbox/env.rs:8-51](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:139-144](), [crates/nono-cli/src/tool-sandbox/credentials.rs:10-27]()

---

