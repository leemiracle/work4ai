<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 4 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/commands/common.rs](crates/openshell-cli/src/commands/common.rs)
- [crates/openshell-cli/src/commands/mod.rs](crates/openshell-cli/src/commands/mod.rs)
- [crates/openshell-cli/src/commands/provider_readiness.rs](crates/openshell-cli/src/commands/provider_readiness.rs)
- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/src/test_utils.rs](crates/openshell-cli/src/test_utils.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



This page provides a high-level overview of the `openshell` command-line interface (CLI), covering its structure, global flags, environment variables, gateway resolution mechanisms, authentication modes, and links to the detailed child pages for each command group.

For deep technical details on individual command groups, refer to the child pages listed at the bottom of this page.

---

## CLI Structure

The `openshell` CLI is organized into command groups reflecting the core functional areas of OpenShell, implemented in `crates/openshell-cli` and configured in `crates/openshell-cli/src/main.rs`.

All commands follow the general invocation pattern:

```bash
openshell [GLOBAL FLAGS] <command> <subcommand> [COMMAND FLAGS]
```

### Primary Command Groups

| Command Group | Description | Alias | Child Page Link |
|---------------|-------------|-------|-----------------|
| `gateway` | Manage gateway lifecycle: add, list, use, login, info, status, select. | `gw` | [Gateway Commands](#4.1) |
| `sandbox` | Manage sandboxes: create, connect, list, delete, exec, upload, download, forward. | `sb` | [Sandbox Commands](#4.2) |
| `policy` | Manage sandbox and global policies: set, get, list; and settings channels. | `pol` | [Policy and Settings Commands](#4.3) |
| `provider` | Manage provider credentials and profiles: create, list, refresh, readiness checks. | — | [Provider and Profile Commands](#4.4) |
| `doctor` | Gateway diagnostics and troubleshooting: logs, exec, check commands. | `dr` | [Diagnostics and Doctor Commands](#4.5) |
| `term` | Interactive terminal UI based on ratatui, supporting monitoring and management. | — | [Terminal UI (openshell term)](#4.6) |

Sources: [crates/openshell-cli/src/main.rs:8-24](), [crates/openshell-cli/src/run.rs:19-37]()

### Internal Command Hierarchy

```mermaid
graph TB
    CLI["openshell CLI"]

    CLI --> Gateway["gateway (gw)"]
    CLI --> Sandbox["sandbox (sb)"]
    CLI --> Policy["policy (pol)"]
    CLI --> Provider["provider"]
    CLI --> Doctor["doctor (dr)"]
    CLI --> Term["term"]

    Gateway --> GWAdd["gateway_add"]
    Gateway --> GWLogin["gateway_login"]
    Gateway --> GWInfo["gateway_info"]
    Gateway --> GWSelect["gateway_select"]

    Sandbox --> SBCreate["CreateSandboxRequest"]
    Sandbox --> SBConnect["sandbox_connect"]
    Sandbox --> SBList["ListSandboxesRequest"]
    Sandbox --> SBDelete["DeleteSandboxRequest"]

    Policy --> PolGet["GetGatewayConfigRequest"]
    Policy --> PolSetting["settings"]

    Provider --> ProvCreate["provider_create"]
    Provider --> ProvList["provider_list"]
```

**Title:** CLI Command Group and Code Entity Mapping

Sources: [crates/openshell-cli/src/main.rs:1-30](), [crates/openshell-cli/src/run.rs:19-37]()

---

## Global Flags and Environment Variables

Global flags apply across all commands and must be supplied before any subcommand.

| Flag | Short | Environment Variable | Description |
|------|-------|----------------------|-------------|
| `--gateway <name>` | `-g` | `OPENSHELL_GATEWAY` | Specifies the active gateway name |
| `--gateway-endpoint <url>` | — | `OPENSHELL_GATEWAY_ENDPOINT` | Directly specifies the gateway endpoint URL |
| `--verbose` | `-v` | — | Increases logging verbosity (repeatable) |
| `--help` | `-h` | — | Displays help information |
| `--version` | `-V` | — | Displays CLI version |

Sources: [crates/openshell-cli/src/main.rs:79-127]()

---

## Gateway Resolution and Context

The CLI resolves gateway contexts dynamically through a prioritized lookup chain:

1. The `--gateway-endpoint` flag or `OPENSHELL_GATEWAY_ENDPOINT` environment variable.
2. The `--gateway` flag or `OPENSHELL_GATEWAY` environment variable.
3. The active gateway stored in local configuration (`~/.config/openshell/active_gateway`).

```mermaid
flowchart TD
    Start["CLI Invocation"] --> CheckEndpoint["resolve_gateway() endpoint check"]
    CheckEndpoint -->|("--gateway-endpoint set")| UseEndpoint["Parse GatewayContext with raw endpoint"]
    CheckEndpoint -->|("--gateway-endpoint absent")| CheckFlag["Check --gateway flag or OPENSHELL_GATEWAY env"]
    CheckFlag -->|("Found")| LoadMeta["load_gateway_metadata()"]
    CheckFlag -->|("Absent")| LoadActive["load_active_gateway()"]
    LoadActive -->|("Found")| LoadMeta
    LoadActive -->|("Absent")| Err["Return miette error: No active gateway"]
    LoadMeta --> Resolved["Return GatewayContext"]
```

**Title:** Gateway Resolution Flow (`resolve_gateway`)

Sources: [crates/openshell-cli/src/main.rs:48-127]()

---

## Authentication and TLS

Authentication tokens and mTLS options are managed via `TlsOptions` and applied prior to establishing gRPC connections.

- **Cloudflare JWT (`cloudflare_jwt`):** Loads edge tokens via `load_edge_token()` and injects them into request headers.
- **OIDC (`oidc`):** Loads OIDC token bundles via `load_oidc_token()`, refreshing them automatically when near expiration.

```mermaid
graph LR
    subgraph Natural Language Space
        User["User Identity"]
        Token["OIDC / Edge Token"]
        SecureChan["Secure gRPC Channel"]
    end

    subgraph Code Entity Space
        AO["apply_auth()"]
        LET["load_edge_token()"]
        LOID["load_oidc_token()"]
        TO["TlsOptions"]
        GC["grpc_client()"]
    end

    User --> AO
    Token --> LET
    Token --> LOID
    LET --> TO
    LOID --> TO
    AO --> TO
    TO --> GC
    GC --> SecureChan
```

**Title:** Authentication and TLS Binding (`apply_auth`)

Sources: [crates/openshell-cli/src/main.rs:160-204](), [crates/openshell-cli/src/run.rs:38-42]()

---

## Related Child Pages

For comprehensive documentation on specific CLI commands and subsystems, consult the child pages:

- [Gateway Commands](#4.1) — Gateway lifecycle management (`add`, `list`, `use`, `login`, `info`, `status`, `select`).
- [Sandbox Commands](#4.2) — Sandbox operations (`create`, `connect`, `list`, `delete`, `exec`, `upload`, `download`, `forward`).
- [Policy and Settings Commands](#4.3) — Global and sandbox-scoped policy and settings channels.
- [Provider and Profile Commands](#4.4) — Provider and profile creation, listing, readiness, and credential rotation.
- [Diagnostics and Doctor Commands](#4.5) — Troubleshooting helpers, health checks, and logs.
- [Terminal UI (openshell term)](#4.6) — Interactive Ratatui-based TUI overview.

Sources: [skills/openshell-cli/SKILL.md:1-43]()

---

