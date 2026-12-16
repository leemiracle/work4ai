<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · extra page Importer (Agent Memory Migration) · fetched 2026-11-19 -->

# Importer (Agent Memory Migration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companions/ai-memory-importer/Cargo.lock](companions/ai-memory-importer/Cargo.lock)
- [companions/ai-memory-importer/Cargo.toml](companions/ai-memory-importer/Cargo.toml)
- [companions/ai-memory-importer/README.md](companions/ai-memory-importer/README.md)
- [companions/ai-memory-importer/src/agentmemory/e2e.rs](companions/ai-memory-importer/src/agentmemory/e2e.rs)
- [companions/ai-memory-importer/src/agentmemory/export/tests.rs](companions/ai-memory-importer/src/agentmemory/export/tests.rs)
- [companions/ai-memory-importer/src/agentmemory/mock.rs](companions/ai-memory-importer/src/agentmemory/mock.rs)
- [companions/ai-memory-importer/src/agentmemory/vault.rs](companions/ai-memory-importer/src/agentmemory/vault.rs)
- [companions/ai-memory-importer/src/document.rs](companions/ai-memory-importer/src/document.rs)
- [companions/ai-memory-importer/src/main.rs](companions/ai-memory-importer/src/main.rs)
- [companions/ai-memory-importer/src/mcp.rs](companions/ai-memory-importer/src/mcp.rs)
- [crates/ai-memory-cli/src/commands/agentmemory_residue.rs](crates/ai-memory-cli/src/commands/agentmemory_residue.rs)
- [crates/ai-memory-cli/src/commands/service_host.rs](crates/ai-memory-cli/src/commands/service_host.rs)
- [crates/ai-memory-cli/src/commands/setup.rs](crates/ai-memory-cli/src/commands/setup.rs)
- [crates/ai-memory-cli/src/commands/user_service.rs](crates/ai-memory-cli/src/commands/user_service.rs)
- [crates/ai-memory-cli/tests/suite/auth_default_e2e.rs](crates/ai-memory-cli/tests/suite/auth_default_e2e.rs)
- [crates/ai-memory-cli/tests/suite/service_host_windows.rs](crates/ai-memory-cli/tests/suite/service_host_windows.rs)
- [crates/ai-memory-cli/tests/suite/setup_e2e.rs](crates/ai-memory-cli/tests/suite/setup_e2e.rs)

</details>



## Purpose and Scope

The `companions/ai-memory-importer` tool provides data migration and document ingestion utilities for transferring existing agent memory corpora, flat Markdown wikis, external conversations, and local document archives into a running `ai-memory` server instance. This leaf page details the crate's standalone workspace topology, document conversion engines, agentmemory vault and export parsers, the MCP conditional-write verification layer, and the CLI residue cleanup subsystem.

Sources: `companions/ai-memory-importer/README.md:1-12`, `companions/ai-memory-importer/Cargo.toml:1-11` [()]

---

## Importer Crate Architecture & Topology

The `ai-memory-importer` tool is isolated from the root workspace. Its `Cargo.toml` maintains a separate `[workspace]` and relies exclusively on crates.io dependencies alongside the `ai-memory-client` library [companions/ai-memory-importer/README.md:4-6] [()]. The CLI interface is defined using `clap` subcommands [companions/ai-memory-importer/src/main.rs:35-54] [()].

```mermaid
graph TD
    subgraph "Natural Language Space: Importer CLI"
        CLI["Cli Command Dispatcher"]
        Omc["OMC Flat Wiki Importer"]
        Conv["External Conversation Replay"]
        Vault["Agentmemory Vault Importer"]
        Export["Agentmemory JSON Export"]
        Doc["Local Document Extractor"]
    end

    subgraph "Code Entity Space: Importer Crates"
        MainRs["companions/ai-memory-importer/src/main.rs:35-54"]
        DocRs["companions/ai-memory-importer/src/document.rs:43-79"]
        VaultRs["companions/ai-memory-importer/src/agentmemory/vault.rs:43-69"]
        McpRs["companions/ai-memory-importer/src/mcp.rs:104-124"]
    end

    CLI -->|OmcWiki| Omc
    CLI -->|ExternalConversation| Conv
    CLI -->|AgentmemoryVault| Vault
    CLI -->|AgentmemoryExport| Export
    CLI -->|Document| Doc

    Omc --> MainRs
    Conv --> MainRs
    Vault --> VaultRs
    Doc --> DocRs
    VaultRs --> McpRs
    DocRs --> McpRs
```

Sources: `companions/ai-memory-importer/README.md:4-7`, `companions/ai-memory-importer/src/main.rs:35-54` [()]

---

## Supported Migration Sources & Document Conversion

The importer handles several external formats, transforming them into structured Markdown wiki pages and conversation replays [companions/ai-memory-importer/README.md:8-140] [()]:

1. **OMC Wiki Directory (`OmcWiki`)**: Reads top-level `*.md` files from an `oh-my-claudecode` flat Markdown wiki directory, ignoring `index.md` and `session-log-*` by default, and writes deterministic paths under `omc/<slug>.md` [companions/ai-memory-importer/README.md:10-15] [()].
2. **Generic External Conversations (`ExternalConversation`)**: Accepts a structured JSON conversation envelope containing `project`, `source`, `session_id`, and a list of `messages` (`system`, `user`, `assistant`), replaying them through the `/hook/batch` endpoint [companions/ai-memory-importer/README.md:17-50] [()].
3. **Local Documents (`Document`)**: Extracts bounded local files (UTF-8 text, Markdown, text-layer PDF via `lopdf`, DOCX, PPTX, XLSX, WebVTT, and SRT) into attributed wiki pages under `imported/documents/` [companions/ai-memory-importer/README.md:127-140, companions/ai-memory-importer/src/document.rs:43-92] [()].

Sources: `companions/ai-memory-importer/README.md:8-140`, `companions/ai-memory-importer/src/document.rs:43-92` [()]

---

## Agentmemory Vault Export, Mock, and E2E Modules

The `agentmemory` subsystem processes exports from Obsidian and JSON export dumps [companions/ai-memory-importer/README.md:52-125] [()]:

- **Vault Export (`VaultArgs`)**: Parses directories produced by agentmemory's Obsidian export (`memories/`, `lessons/`, `crystals/`, `sessions/`) containing YAML frontmatter and `[[id]]` wikilinks. Internal links are rewritten to correspond with their new wiki paths [companions/ai-memory-importer/src/agentmemory/vault.rs:43-70] [()].
- **Mock Server (`MockState`, `MockServer`)**: Implements a stateful test harness in `companions/ai-memory-importer/src/agentmemory/mock.rs` that validates conditional write semantics (`create_only`, `expected_page_id`) and tracks version chains across test runs [companions/ai-memory-importer/src/agentmemory/mock.rs:34-95] [()].

```mermaid
graph TD
    subgraph "Natural Language Space: Vault & Export Engine"
        VaultDir["Obsidian Vault Export Directory"]
        ExportJson["Agentmemory JSON Export File"]
        MockSrv["Stateful Mock Server"]
    end

    subgraph "Code Entity Space: Parser & Test Harness"
        VaultPlan["companions/ai-memory-importer/src/agentmemory/vault.rs:150-188"]
        MockHandle["companions/ai-memory-importer/src/agentmemory/mock.rs:102-132"]
        McpClientVerify["companions/ai-memory-importer/src/mcp.rs:108-124"]
    end

    VaultDir --> VaultPlan
    ExportJson --> VaultPlan
    MockSrv --> MockHandle
    VaultPlan --> McpClientVerify
```

Sources: `companions/ai-memory-importer/src/agentmemory/vault.rs:43-188`, `companions/ai-memory-importer/src/agentmemory/mock.rs:34-132` [()]

---

## MCP Interface & Conditional-Write Seam

All writes performed by the agentmemory and document importer routes execute through the public Model Context Protocol (MCP) tools `memory_write_page` and `memory_read_page` [companions/ai-memory-importer/src/mcp.rs:1-10] [()]. 

To prevent race conditions and unintended overwrites, the importer verifies server compatibility and enforces conditional preconditions:

```rust
pub(crate) enum Precondition<'a> {
    Absent,
    Latest(&'a str),
}
```

The client calls `ensure_conditional_writes()` to verify that the target server supports `create_only` and `expected_page_id` parameters [companions/ai-memory-importer/src/mcp.rs:108-124] [()]:

```mermaid
sequenceDiagram
    participant Importer as "ImportClient (ai-memory-importer)"
    participant Server as "MCP Server / MockServer"

    Importer->>Server: "tools/list"
    Server-->>Importer: "Return schema with create_only & expected_page_id"
    Note over Importer: ensure_conditional_writes() passes (ai-memory >= 3.0)
    
    Importer->>Server: "tools/call: memory_write_page (create_only: true)"
    alt Page Exists / Conflict
        Server-->>Importer: "PreconditionFailed error"
    else Page Absent
        Server-->>Importer: "Returns page_id"
    end
```

Sources: `companions/ai-memory-importer/src/mcp.rs:1-157` [()]

---

## CLI Residue Cleanup Command

When migrating from legacy memory storage systems or cleaning up obsolete agentmemory residues, `ai-memory` provides specialized CLI residue management [crates/ai-memory-cli/src/commands/agentmemory_residue.rs:1-50] [()]. This module inspects filesystem paths, scans configurations for deprecated hook registrations or leftover state stores, and removes untracked residues safely.

Sources: `crates/ai-memory-cli/src/commands/agentmemory_residue.rs:1-50` [()]

---

