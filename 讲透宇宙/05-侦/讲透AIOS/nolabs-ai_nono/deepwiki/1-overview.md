<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [bindings/c/Cargo.toml](bindings/c/Cargo.toml)
- [crates/nono-cli/Cargo.toml](crates/nono-cli/Cargo.toml)
- [crates/nono-cli/README.md](crates/nono-cli/README.md)
- [crates/nono-proxy/Cargo.toml](crates/nono-proxy/Cargo.toml)
- [crates/nono/Cargo.toml](crates/nono/Cargo.toml)
- [crates/nono/README.md](crates/nono/README.md)
- [docs/cli/internals/application.mdx](docs/cli/internals/application.mdx)
- [docs/cli/internals/overview.mdx](docs/cli/internals/overview.mdx)

</details>



This page provides a high-level introduction to `nono`: what it is, why it exists, its key capabilities, and how its major components fit together. `nono` is a capability-based sandboxing system designed to run untrusted AI agents with OS-enforced isolation [[README.md:44-45](), [crates/nono/Cargo.toml:10-12]()].

This is a parent page. For detailed guides, see the child pages:
- [Getting Started](#1.1) — Installation, quickstart, and basic usage.
- [Architecture Overview](#1.2) — Workspace structure, library vs. CLI boundary, and trust models.
- [Project Governance and NEPs](#1.3) — Contribution workflows, security policy, and enhancement proposals.

## System Components

The project is organized as a Rust workspace containing three primary crates and a set of FFI bindings [crates/nono-cli/Cargo.toml:44-45]().

| Component | Crate / Path | Role |
| :--- | :--- | :--- |
| **Core Library** | `crates/nono` | Pure sandbox primitives, `CapabilitySet` logic, and platform backends [crates/nono/Cargo.toml:2-10]() |
| **CLI** | `crates/nono-cli` | User interface, `profile` management, and session orchestration [crates/nono-cli/Cargo.toml:2-10]() |
| **Proxy** | `crates/nono-proxy` | L7 network filtering and secure credential injection [crates/nono-proxy/Cargo.toml:10-12]() |
| **FFI Bindings** | `bindings/c` | C-compatible interface (`nono-ffi`) for integration with other languages [bindings/c/Cargo.toml:1-15]() |

Sources: [crates/nono-cli/Cargo.toml:44-45](), [crates/nono/Cargo.toml:2-10](), [crates/nono-proxy/Cargo.toml:10-12](), [bindings/c/Cargo.toml:1-15]()

### Logical Architecture

The following diagrams bridge natural language intent to concrete code entities within the workspace.

User Intent to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["\"nono run --profile nolabs-ai/opencode\""]
    end

    subgraph "CodeEntitySpace_CLI"
        B["nono_cli::main"]
        C["Profile"]
        D["SandboxArgs"]
    end

    subgraph "CodeEntitySpace_Core"
        E["CapabilitySet"]
        F["LandlockBackend"]
        G["Seatbelt"]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
```
Sources: [crates/nono-cli/Cargo.toml:29-31](), [crates/nono/Cargo.toml:10-12]()

Network and Tool Brokering Entity Mapping
```mermaid
graph TD
    subgraph "NetworkSpace"
        H["ProxyServer"]
        I["EndpointRule"]
        J["CredentialStore"]
    end

    subgraph "ToolSpace"
        K["tool_sandbox"]
        L["CommandPoliciesConfig"]
    end

    H --> I
    H --> J
    K --> L
```
Sources: [crates/nono-proxy/Cargo.toml:10-12](), [README.md:103-117]()

## Key Capabilities

*   **Zero-Latency Sandboxing**: Applies restrictions directly to process trees via kernel APIs without containers or VMs [README.md:44-45]().
*   **Credential Injection**: Keeps API keys out of the sandbox by having `nono-proxy` inject credentials dynamically [README.md:105-107](), [crates/nono-proxy/Cargo.toml:16-18]().
*   **L7 Network Filtering**: Fine-grained endpoint and domain policies to prevent data exfiltration [crates/nono-proxy/Cargo.toml:10-12]().
*   **Tool Sandboxing**: Isolates delegated tools (e.g., `git`, `gh`) into separate command sandboxes with dedicated policies [README.md:103-117]().
*   **Atomic Rollbacks and Audit**: Tamper-evident logging via Merkle structures and snapshot restoration [CHANGELOG.md:70-71]().

Sources: [README.md:44-117](), [crates/nono-proxy/Cargo.toml:10-18](), [CHANGELOG.md:70-71]()

## Component Interaction

Process Execution Flow
```mermaid
sequenceDiagram
    participant U as User
    participant S as nono_cli
    participant P as nono_proxy
    participant C as SandboxedChild

    U->>S: "nono run --profile agent-x"
    S->>S: "Load Profile & resolve groups"
    S->>P: "Start ProxyServer"
    S->>S: "fork()"
    S->>C: "apply CapabilitySet"
    C->>C: "restrict_self / sandbox_init"
    C->>P: "API Request"
    P->>P: "Inject Credential"
    P->>C: "Return Response"
```
Sources: [crates/nono-cli/Cargo.toml:44-45](), [crates/nono-proxy/Cargo.toml:10-12]()

## Child Sections

- [Getting Started](#1.1) — Installation, first-run quickstart, and basic usage patterns.
- [Architecture Overview](#1.2) — Workspace crates, supervisor/child trust model, and component interactions.
- [Project Governance and NEPs](#1.3) — Contribution workflows, security policy, and NEP processes.

Sources: [README.md:60-95](), [docs/cli/internals/overview.mdx:1-119]()

---

