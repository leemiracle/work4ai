<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 5 Authentication · fetched 2026-11-19 -->

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate_star_history.py](.github/scripts/generate_star_history.py)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [OAUTH.md](OAUTH.md)
- [README.md](README.md)
- [crates/jcode-base/src/auth/grok_build.rs](crates/jcode-base/src/auth/grok_build.rs)
- [crates/jcode-base/src/auth/mod.rs](crates/jcode-base/src/auth/mod.rs)
- [crates/jcode-base/src/auth/tests.rs](crates/jcode-base/src/auth/tests.rs)
- [crates/jcode-base/src/model_pricing.rs](crates/jcode-base/src/model_pricing.rs)
- [crates/jcode-base/src/provider/catalog_routes.rs](crates/jcode-base/src/provider/catalog_routes.rs)
- [crates/jcode-base/src/provider/openrouter.rs](crates/jcode-base/src/provider/openrouter.rs)
- [crates/jcode-base/src/provider/pricing.rs](crates/jcode-base/src/provider/pricing.rs)
- [crates/jcode-provider-grok-build-runtime/src/lib.rs](crates/jcode-provider-grok-build-runtime/src/lib.rs)
- [crates/jcode-tui/src/tui/app/auth_progress.rs](crates/jcode-tui/src/tui/app/auth_progress.rs)
- [crates/jcode-tui/src/tui/app/auth_types.rs](crates/jcode-tui/src/tui/app/auth_types.rs)
- [crates/jcode-tui/src/tui/app/tests/oauth_login_progress.rs](crates/jcode-tui/src/tui/app/tests/oauth_login_progress.rs)
- [docs/images/star-history.svg](docs/images/star-history.svg)
- [scripts/bench_headless_memory.py](scripts/bench_headless_memory.py)

</details>



Purpose: Overview of the multi-provider auth system, credential discovery hierarchy, and links to OAuth and provider-specific pages.

`jcode` implements a multi-provider authentication system designed for zero-config discovery of existing credentials while providing secure, local management for native sessions. The system supports a variety of flows, ranging from standard API keys and environment variables to PKCE-based OAuth2 and direct probing of external credential stores [crates/jcode-base/src/auth/mod.rs:38-43]().

---

## Authentication Architecture

The core of the system is the `AuthStatus` struct, which acts as a centralized registry for the state of all supported providers [crates/jcode-base/src/auth/mod.rs:38-43](). Authentication discovery follows a hierarchical waterfall approach: it first checks for native `jcode` credentials, then looks for external credentials, and finally falls back to environment variables [crates/jcode-base/src/auth/mod.rs:61-68]().

The system distinguishes between primary operational states for any given provider, tracking availability, expiration, and configuration readiness [crates/jcode-base/src/auth/mod.rs:38-41](). Cached statuses are managed globally via `AUTH_STATUS_CACHE` and generation counters (`AUTH_STATUS_GENERATION`) to ensure changes propagate instantly across UI redraws [crates/jcode-base/src/auth/mod.rs:61-84]().

**Auth Entity Relationship**
This diagram bridges user intent to internal code structures and state management.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User"]
        Provider["LLM Provider"]
    end

    subgraph "Code Entity Space"
        AS["AuthStatus (struct)"]
        AST["AuthState (enum)"]
        CE["COMMAND_EXISTS_CACHE"]
        ASC["AUTH_STATUS_CACHE"]
        GEN["AUTH_STATUS_GENERATION"]
    end

    User -->|"/login"| AS
    Provider -->|Status| AST
    AS -->|Check| CE
    AS -->|Throttle| ASC
    AS -->|Notify UI| GEN
    AST -->|"Available | Expired | NotConfigured"| AS
```
Sources: [crates/jcode-base/src/auth/mod.rs:38-64](), [crates/jcode-base/src/auth/mod.rs:79-84]()

For details on PKCE flows, local callback listeners, scriptable flows, and credential storage file layouts in `~/.jcode`, see [OAuth2 Flows and Credential Storage](#5.1).

---

## Provider-Specific Authentication and Import

A key feature of `jcode` is its ability to discover and import credentials from external CLIs and IDE databases (such as Claude Code, Cursor, Gemini, and Grok Build) without rewriting or breaking sibling tools [OAUTH.md:7-25]().

*   **Credential Waterfalls**: Each provider implements a specific fallback hierarchy [OAUTH.md:46-51]().
*   **External CLI Import**: Handled via dedicated import modules that respect user consent and security policies [OAUTH.md:9-12]().
*   **Auth Doctor**: End-to-end provider probes and live diagnostics verify account connectivity [crates/jcode-base/src/auth/doctor.rs:1-20]().

**Credential Waterfall Discovery**
This diagram maps checking routines to underlying filesystem and environment sources.

```mermaid
graph LR
    subgraph "Code Entities"
        Check["AuthStatus check methods"]
        Grok["grok_build::bearer_token"]
        Env["load_api_key_from_env_or_config"]
    end

    subgraph "Filesystem / Env"
        ProcessEnv["Process ENV"]
        GrokJSON["~/.grok/auth.json"]
        JcodeHome["JCODE_HOME"]
    end

    Check --> Grok
    Check --> Env
    Grok --> GrokJSON
    Env --> ProcessEnv
    Env --> JcodeHome
```
Sources: [crates/jcode-base/src/auth/grok_build.rs:1-12](), [crates/jcode-base/src/auth/mod.rs:61-68]()

For details on provider-specific waterfalls, env facts, external CLI credential import, and auth doctor diagnostics, see [Provider-Specific Authentication and Import](#5.2).

---

## Remote and SSH Login

For headless environments and remote development nodes, `jcode` supports native SSH login and import flows, allowing secure authentication handover and remote TUI session onboarding [crates/jcode-base/src/auth/lifecycle.rs:7-10]().

*   **Native SSH Flows**: Streamlines token provisioning across remote hosts.
*   **Auth Remote TUI Module**: Provides command dispatch, pickers, and guided onboarding workflows.
*   **Integration Testing**: Validated via automated Python and Rust SSH login/import test suites.

For details on native SSH login flows, the `auth_remote` TUI module, and integration test coverage, see [Remote and SSH Login](#5.3).

---

## Safety and Management

`jcode` implements a rigorous validation system for credentials, tracking functional status through readiness levels and method verification [crates/jcode-base/src/auth/mod.rs:38-41]().

*   **External Consent**: Explicit user confirmation is required before reading external credential files [OAUTH.md:9-13]().
*   **Dual-Auth Resolution**: For providers supporting both API keys and OAuth, `resolve_dual_credential_auth` determines the active route [crates/jcode-base/src/auth/mod.rs:43]().

Sources: [crates/jcode-base/src/auth/mod.rs:38-43](), [OAUTH.md:9-13]()

---

