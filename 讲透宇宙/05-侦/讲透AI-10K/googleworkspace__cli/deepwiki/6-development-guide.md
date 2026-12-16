<!-- source: DeepWiki mcp.deepwiki.com · repo googleworkspace/cli · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/google-workspace-cli/Cargo.toml](crates/google-workspace-cli/Cargo.toml)
- [crates/google-workspace/Cargo.toml](crates/google-workspace/Cargo.toml)
- [flake.lock](flake.lock)
- [package.json](package.json)

</details>



This page is the entry point for contributors to the `gws` binary and surrounding tooling. It covers prerequisites, local build and test commands, the changeset policy, and the key security invariants that must be maintained when modifying the code. For a more detailed breakdown of topics, refer to the sub-pages:

- **Project layout, Cargo dependencies, and the `scripts/` directory** → see page [Project Structure](#6.1)
- **CI jobs (lint, test, coverage, smoketest)** → see page [CI Pipeline](#6.2)
- **End-to-end release pipeline** → see page [Release Process](#6.3)

---

## Prerequisites

The repository is a polyglot project: the `gws` binary is written in Rust, but Node.js tooling drives changesets, version synchronization, and pre-commit hooks. The project is organized as a Cargo workspace containing the CLI binary and a shared library crate.

| Requirement | Minimum | Notes |
|---|---|---|
| Rust (stable) | 1.78+ | Install via `rustup` [Cargo.toml:17]() |
| Node.js | 18 | Required by `@changesets/cli` [package.json:29-31]() |
| pnpm | 10.0.0 | **Use `pnpm`, not `npm`** — enforced by `packageManager` [package.json:32]() |
| git | any | `lefthook` hooks are installed on `pnpm install` [package.json:21]() |

Sources: [package.json:29-32](), [Cargo.toml:15-18]()

---

## Repository Setup

After cloning, run `pnpm install` to register the `lefthook` pre-commit hooks. This is handled automatically via the `prepare` script.

```bash
git clone https://github.com/googleworkspace/cli.git
cd cli
pnpm install   # installs lefthook and @changesets/cli [package.json:21]
cargo build    # compile the gws binary in dev mode [package.json:20]
```

Sources: [package.json:19-24]()

---

## Build and Test Commands

The project uses a standard Rust workflow for the binary and library, with Node.js scripts wrapping release-related tasks.

**Diagram: Local Development Commands and Their Entry Points**

```mermaid
flowchart TD
    dev["Developer Workstation"]

    subgraph "Rust (cargo)"
        build["cargo build\n(dev profile)"]
        build_dist["cargo build --profile dist\n(LTO thin, optimized)"]
        test["cargo test"]
        clippy["cargo clippy -- -D warnings"]
    end

    subgraph "Node.js (pnpm)"
        pnpm_test["pnpm test\n(delegates to cargo test)"]
        version_sync["pnpm run version-sync\n(scripts/version-sync.sh)"]
        tag_release["pnpm run tag-release\n(scripts/tag-release.sh)"]
    end

    subgraph "Output Entities"
        bin["target/debug/gws"]
        bin_dist["target/release/gws"]
        lib_crate["crates/google-workspace"]
        cli_crate["crates/google-workspace-cli"]
    end

    dev --> build --> bin
    dev --> build_dist --> bin_dist
    dev --> test
    dev --> clippy
    dev --> pnpm_test
    dev --> version_sync
    dev --> tag_release
    
    bin --> cli_crate
    bin_dist --> cli_crate
    cli_crate --> lib_crate
```

| Task | Command |
|---|---|
| Compile (dev) | `cargo build` |
| Compile (optimized) | `cargo build --profile dist` [Cargo.toml:20-23]() |
| Run all tests | `cargo test` [package.json:20]() |
| Lint (clippy) | `cargo clippy -- -D warnings` |
| Format check | `cargo fmt --all -- --check` |
| Sync version to `Cargo.toml` | `pnpm run version-sync` [package.json:22]() |
| Create release tag | `pnpm run tag-release` [package.json:23]() |

Sources: [Cargo.toml:15-23](), [package.json:19-24](), [crates/google-workspace-cli/Cargo.toml:28-30]()

---

## Changeset Policy

Every pull request **must** include a changeset file. Changesets drive the automated version bump and changelog generation. This is managed by `@changesets/cli` [package.json:54]().

Create a file at `.changeset/<descriptive-name>.md` with this structure:

```markdown
---
"@googleworkspace/cli": patch
---

Brief description of the change
```

Use the bump type that matches the scope of the change:

| Bump type | When to use |
|---|---|
| `patch` | Bug fixes, chores, dependency updates [CHANGELOG.md:5]() |
| `minor` | New features, new service support, new flags [CHANGELOG.md:59-61]() |
| `major` | Breaking changes to CLI interface or output format |

Sources: [package.json:54](), [CHANGELOG.md:1-83]()

---

## Key Architecture Constraint for Contributors

**Do not add Google API-specific Rust crates** (e.g., `google-drive3`, `google-sheets4`) to `Cargo.toml`. The entire API surface is generated at runtime from the Google Discovery Service via the `google-workspace` library crate. Adding new services requires only registering the alias and verifying the Discovery URL pattern in the library.

This constraint ensures the binary remains dynamic and lightweight. The CLI crate `google-workspace-cli` depends on the local `google-workspace` library crate [crates/google-workspace-cli/Cargo.toml:33]().

Sources: [crates/google-workspace-cli/Cargo.toml:32-68](), [crates/google-workspace/Cargo.toml:28-36]()

---

## Security Requirements for New Code

The CLI is frequently invoked by AI/LLM agents, so all user-supplied inputs must be treated as potentially adversarial. Recent security hardening includes migrating the skills registry from YAML to TOML to improve supply chain security [CHANGELOG.md:16-19]() and implementing strict OS keychain integration for credential storage on macOS and Windows [CHANGELOG.md:38-41]().

**Diagram: Input Validation and Security Entities**

```mermaid
flowchart LR
    input["User / Agent Input"]

    subgraph "crates/google-workspace-cli/src"
        setup_tui["setup_tui.rs\n(Interactive Auth)"]
        cred_store["credential_store.rs\n(AES-256-GCM / Keyring)"]
        token_storage["token_storage.rs\n(EncryptedTokenStorage)"]
    end

    subgraph "Security Controls"
        keyring["OS Keyring\n(macOS/Windows)"]
        aes["AES-256-GCM\n(aes-gcm crate)"]
        masking["mask_secret\n(UTF-8 safe)"]
    end

    input --> setup_tui
    setup_tui --> cred_store
    cred_store --> keyring
    cred_store --> aes
    token_storage --> aes
    input --> masking
```

| Security Measure | Implementation | Rejects / Prevents |
|---|---|---|
| Credential Storage | `credential_store.rs` | Plaintext storage (uses AES-256-GCM and OS Keyring) [CHANGELOG.md:38-41]() |
| Secret Masking | `mask_secret` | Multi-byte UTF-8 panics and secret exposure [CHANGELOG.md:133-134]() |
| Dependency Audit | `cargo-audit` / `cargo-deny` | Vulnerable or non-compliant dependencies [CHANGELOG.md:7-8]() |
| Binary Integrity | `SHA256 checksum` | Tampered npm binary downloads [CHANGELOG.md:17]() |

Sources: [CHANGELOG.md:7-41](), [crates/google-workspace-cli/Cargo.toml:35,70-78]()

---

## Environment Variables

| Variable | Effect |
|---|---|
| `GOOGLE_WORKSPACE_CLI_TOKEN` | Pre-obtained OAuth2 access token (highest priority) |
| `GOOGLE_WORKSPACE_CLI_SANITIZE_MODE` | Sets Model Armor mode (`warn` vs `block`) |
| `GOOGLE_WORKSPACE_CLI_LOG` | Stderr log filter (e.g., `gws=debug`) |

`.env` files are loaded automatically via the `dotenvy` crate [crates/google-workspace-cli/Cargo.toml:39]().

Sources: [crates/google-workspace-cli/Cargo.toml:39](), [package.json:5-15]()

---

