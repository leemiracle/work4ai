<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 8 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the OpenFang development workflow for contributors. It covers the workspace architecture, build system, testing strategy, and common development patterns. OpenFang is organized as a Cargo workspace with 14 crates organized into logical layers [CONTRIBUTING.md:130-148]().

---

## Workspace Architecture

The workspace uses a unified versioning strategy with a minimum Rust version of `1.75` [CONTRIBUTING.md:23]().

**Workspace Crate Organization**

```mermaid
graph TB
    subgraph "Foundation Layer"
        TYPES["openfang-types<br/>AgentManifest, KernelConfig<br/>ModelCatalog"]
        MEMORY["openfang-memory<br/>MemorySubstrate<br/>SQLite + Vector Embeddings"]
    end
    
    subgraph "Core Logic Layer"
        KERNEL["openfang-kernel<br/>OpenFangKernel<br/>Workflow Engine, RBAC"]
        RUNTIME["openfang-runtime<br/>AgentLoop, ToolRunner<br/>LlmDriver trait"]
        WIRE["openfang-wire<br/>OpenFangProtocol<br/>HMAC-SHA256 Mutual Auth"]
    end
    
    subgraph "Integration Layer"
        CHANNELS["openfang-channels<br/>ChannelAdapter trait<br/>40+ implementations"]
        SKILLS["openfang-skills<br/>SkillRegistry<br/>FangHub marketplace"]
        HANDS["openfang-hands<br/>HandRegistry<br/>Autonomous packages"]
        EXTENSIONS["openfang-extensions<br/>Credential Vault<br/>MCP server manager"]
    end
    
    subgraph "Interface Layer"
        API["openfang-api<br/>Axum 0.8 Server<br/>76+ endpoints"]
        CLI["openfang-cli<br/>Clap CLI<br/>50+ subcommands"]
        DESKTOP["openfang-desktop<br/>Tauri 2.0 wrapper"]
    end
    
    subgraph "Utilities"
        MIGRATE["openfang-migrate<br/>OpenClaw detection<br/>Migration wizard"]
        XTASK["xtask<br/>Build automation"]
    end
    
    TYPES --> KERNEL
    TYPES --> RUNTIME
    MEMORY --> KERNEL
    KERNEL --> API
    KERNEL --> CLI
    RUNTIME --> KERNEL
    WIRE --> KERNEL
    CHANNELS --> API
    SKILLS --> KERNEL
    HANDS --> KERNEL
    EXTENSIONS --> KERNEL
    API --> DESKTOP
```

**Key Code Entities by Crate**

| Crate | Primary Types | Role |
|---|---|---|
| `openfang-types` | `AgentManifest`, `KernelConfig`, `AgentId` | Shared types and manifest signing [CONTRIBUTING.md:134]() |
| `openfang-memory` | `MemorySubstrate`, `SessionStore` | SQLite-backed memory with usage tracking [CONTRIBUTING.md:135]() |
| `openfang-kernel` | `OpenFangKernel`, `AgentRegistry` | Orchestrates subsystems and hot-reloads config [CONTRIBUTING.md:139]() |
| `openfang-runtime` | `AgentLoop`, `ToolRunner`, `LlmDriver` | Execution environment and LLM abstraction [CONTRIBUTING.md:136]() |
| `openfang-api` | `AppState`, `create_router()` | REST/WS/SSE API and dashboard SPA [CONTRIBUTING.md:140]() |
| `openfang-cli` | `Cli` struct, `Commands` enum | CLI with daemon auto-detection [CONTRIBUTING.md:143]() |
| `openfang-channels` | `ChannelAdapter` trait | Messaging platform integration (Telegram, etc.) [CONTRIBUTING.md:141]() |

Sources: [CONTRIBUTING.md:130-155]()

---

## Development Environment

### Prerequisites

| Requirement | Minimum Version | Purpose |
|---|---|---|
| Rust | 1.75+ | Core language toolchain [CONTRIBUTING.md:23]() |
| Git | Any | Version control |
| Python | 3.8+ | Optional; for Python-based skills [CONTRIBUTING.md:25]() |
| LLM API key | — | Groq/Anthropic for integration tests [CONTRIBUTING.md:26]() |

The first build compiles SQLite (bundled) and Wasmtime, which takes several minutes [CONTRIBUTING.md:36]().

```bash
git clone https://github.com/RightNow-AI/openfang.git
cd openfang
cargo build --workspace
```

For faster local iteration, use the `release-fast` profile which utilizes thin LTO and 8 codegen units to cut link time [CONTRIBUTING.md:61-64]():

```bash
cargo build --profile release-fast -p openfang-cli
```

Sources: [CONTRIBUTING.md:21-67]()

---

## Testing Strategy

OpenFang uses a multi-tiered testing approach. The test suite contains over 1,744 tests [CONTRIBUTING.md:75]().

**Test Distribution by Crate**

```mermaid
graph LR
    subgraph "Unit Tests"
        UT1["openfang-memory<br/>SQLite operations<br/>KV store"]
        UT2["openfang-runtime<br/>WASM sandbox<br/>Tool logic"]
        UT3["openfang-kernel<br/>RBAC checks<br/>Workflow steps"]
    end
    
    subgraph "Integration Tests"
        IT1["openfang-api<br/>76+ endpoints<br/>SSE/WS streaming"]
        IT2["openfang-channels<br/>40 adapters<br/>Rate limiting"]
        IT3["openfang-cli<br/>Daemon detection<br/>In-process fallback"]
    end
    
    subgraph "Live System Tests"
        LT1["Real LLM calls<br/>Requires API keys"]
        LT2["A2A Protocol<br/>Cross-instance sync"]
        LT3["ClawHub Skills<br/>Marketplace downloads"]
    end
    
    UT1 & UT2 & UT3 --> IT1 & IT2 & IT3
    IT1 & IT2 & IT3 --> LT1 & LT2 & LT3
```

**Core Test Commands**

```bash
# Full test suite
cargo test --workspace

# Crate-specific tests
cargo test -p openfang-kernel
cargo test -p openfang-runtime

# Linting and formatting
cargo clippy --workspace --all-targets -- -D warnings
cargo fmt --all
```

Tests that require a real LLM key (e.g., `GROQ_API_KEY`) will skip gracefully if the environment variable is absent [CONTRIBUTING.md:47](). Developers should use `tempfile::TempDir` for filesystem isolation in new tests [CONTRIBUTING.md:123]().

Sources: [CONTRIBUTING.md:71-100](), [CONTRIBUTING.md:123]()

---

## Code Entity Reference Map

This diagram maps natural language system concepts to their concrete code implementations.

**System Concept to Code Entity Mapping**

```mermaid
graph TB
    subgraph "API Layer → Code"
        C1["HTTP Server"] --> E1["openfang-api/src/server.rs<br/>serve() function"]
        C2["WS/SSE Streams"] --> E2["openfang-api/src/routes.rs<br/>WebSocket/SSE handlers"]
        C3["OpenAI Compatibility"] --> E3["/v1/chat/completions<br/>openai_compat_handler"]
    end
    
    subgraph "Kernel Layer → Code"
        C4["Orchestrator"] --> E4["OpenFangKernel struct<br/>openfang-kernel/src/lib.rs"]
        C5["Security/RBAC"] --> E5["openfang-kernel/src/auth.rs<br/>check_capability()"]
        C6["Workflows"] --> E6["WorkflowEngine<br/>openfang-kernel/src/workflow.rs"]
    end
    
    subgraph "Runtime Layer → Code"
        C7["Agent Logic"] --> E7["AgentLoop struct<br/>openfang-runtime/src/loop.rs"]
        C8["Tools/Capabilities"] --> E8["ToolRunner in<br/>openfang-runtime/src/tool_runner.rs"]
        C9["LLM Drivers"] --> E9["LlmDriver trait in<br/>openfang-runtime/src/drivers/mod.rs"]
    end
    
    subgraph "Storage Layer → Code"
        C10["SQLite Memory"] --> E10["MemorySubstrate struct<br/>openfang-memory/src/substrate.rs"]
        C11["Audit Logs"] --> E11["AuditLog in<br/>openfang-memory/src/audit.rs"]
    end
```

Sources: [CONTRIBUTING.md:130-155]()

---

## Continuous Integration & Release

The project uses GitHub Actions for CI and automated releases across multiple platforms. CI enforces zero Clippy warnings and formatted code [CONTRIBUTING.md:88-99]().

**Release Pipeline**

```mermaid
graph TD
    Tag["Push v* Tag"] --> Desktop["Build Tauri Desktop App<br/>(Win/macOS/Linux)"]
    Tag --> CLI["Build CLI Binaries<br/>(5 platforms)"]
    Tag --> Docker["Build & Push Docker Image<br/>(ghcr.io)"]
    
    Desktop --> Manifest["Generate latest.json<br/>(Auto-updater)"]
    CLI --> Archive["Package .tar.gz / .zip<br/>+ SHA256"]
    
    Manifest & Archive & Docker --> Release["GitHub Release<br/>OpenFang vX.Y.Z"]
```

Dependabot is configured to check for `cargo` and `github-actions` updates weekly [.github/dependabot.yml:1-17]().

Sources: [CONTRIBUTING.md:88-99](), [.github/dependabot.yml:1-17]()

---

## Child Pages

For detailed guides on specific development tasks, see:

*   **[Building and Testing](#8.1)** — Detailed build instructions, workspace structure, dependency management, and release profile.
*   **[Contributing New Drivers](#8.2)** — How to implement the `LlmDriver` trait and add support for new LLM providers.
*   **[Contributing New Channel Adapters](#8.3)** — How to implement the `ChannelAdapter` trait and integrate new messaging platforms.

---

