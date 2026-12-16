<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 7 Pack Registry and Package Management · fetched 2026-11-16 -->

# Pack Registry and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/credential_runtime.rs](crates/nono-cli/src/credential_runtime.rs)
- [crates/nono-cli/src/pack_update_hint.rs](crates/nono-cli/src/pack_update_hint.rs)
- [crates/nono-cli/src/package.rs](crates/nono-cli/src/package.rs)
- [crates/nono-cli/src/package_cmd.rs](crates/nono-cli/src/package_cmd.rs)
- [crates/nono-cli/src/platform.rs](crates/nono-cli/src/platform.rs)
- [crates/nono-cli/src/wiring.rs](crates/nono-cli/src/wiring.rs)
- [docs/cli/features/managing-packs.mdx](docs/cli/features/managing-packs.mdx)
- [docs/cli/features/package-publishing.mdx](docs/cli/features/package-publishing.mdx)
- [docs/cli/features/profile-introspection.mdx](docs/cli/features/profile-introspection.mdx)

</details>



The nono pack system provides a secure, declarative mechanism for distributing and managing AI agent integrations. A **pack** is a signed bundle of artifacts—such as sandbox profiles, plugins, and agent-specific hooks—that are verified at install time and managed via a local lockfile.

The package management system ensures that agent configurations are portable, versioned, and cryptographically verified before they are applied to the user's environment. For deep technical details on package reference resolution, registry client internals, trust validation, and the lockfile schema, see **[Registry Client and Pack Lifecycle](#7.1)**. For details on declarative wiring directives, reversibility records, and variable expansion, see **[Wiring Engine](#7.2)**.

---

## Pack Management Overview and Lifecycle

The `nono` CLI manages the full lifecycle of a pack, from discovery in a remote registry to local installation and eventual removal [crates/nono-cli/src/package_cmd.rs:20-188]().

| Action | Command | Description |
|:---|:---|:---|
| **Search** | `nono search <query>` | Queries the registry for available packs [crates/nono-cli/src/package_cmd.rs:4-10]() |
| **Pull** | `nono pull <ns>/<name>` | Fetches, verifies, and installs a pack [crates/nono-cli/src/package_cmd.rs:20-117]() |
| **Update** | `nono update` | Checks for newer versions and applies updates [crates/nono-cli/src/package_cmd.rs:225-230]() |
| **Pin** | `nono pin <pack>` | Prevents a pack from being updated automatically [crates/nono-cli/src/package_cmd.rs:349-360]() |
| **Remove** | `nono remove <pack>` | Reverses wiring and deletes pack artifacts [crates/nono-cli/src/package_cmd.rs:119-188]() |

When a pack is pulled, the system follows a strict pipeline managed by `package_cmd::run_pull`:
1. **Resolution**: The `PackageRef` (e.g., `nolabs-ai/claude@1.2.0`) is parsed via `package::parse_package_ref` and resolved against the registry URL [crates/nono-cli/src/package_cmd.rs:21-23]().
2. **Verification**: Artifacts and trust bundles are downloaded. The CLI verifies cryptographic provenance and enforces **Signer Pinning** via `enforce_signer_pinning` [crates/nono-cli/src/package_cmd.rs:45-54]().
3. **Staging**: Verified artifacts are placed in the local pack store via `package::package_install_dir` [crates/nono-cli/src/package_cmd.rs:107]().
4. **Wiring**: The **Wiring Engine** executes declarative `WiringDirective` objects to integrate the pack with specific agents [crates/nono-cli/src/package.rs:61-62]().
5. **Locking**: The final state, including a `WiringRecord` list for reversibility, is committed to the `Lockfile` structure [crates/nono-cli/src/package.rs:108-134]().

### Pack Management Data Flow
```mermaid
graph TD
    subgraph "Registry_Space"
        R["registry_client::RegistryClient"]
        RB["trust_bundles"]
    end

    subgraph "nono_cli_Local"
        PC["package_cmd::run_pull"]
        RC["registry_client::resolve_registry_url"]
        WE["wiring::execute"]
        LF["package::Lockfile"]
    end

    subgraph "Filesystem"
        PS["package::package_install_dir"]
        AC["agent_configs"]
    end

    PC -->|"fetch_pull_response"| RC
    RC -->|"GET /pull"| R
    R -.->|"verify trust"| RB
    PC -->|"install_package"| PS
    PC -->|"reverse / apply"| WE
    WE -->|"modify files"| AC
    WE -->|"update_lockfile"| LF
```
Sources: `[crates/nono-cli/src/package_cmd.rs:20-117]`, `[crates/nono-cli/src/package.rs:108-134]`, `[crates/nono-cli/src/registry_client.rs:15-25]()`

---

## Registry Client and Pack Lifecycle

The `RegistryClient` handles all network communication with the nono registry [crates/nono-cli/src/registry_client.rs:15-25](). It manages the downloading of `PackageManifest` objects and `ArtifactEntry` files [crates/nono-cli/src/package.rs:40-96]().

A critical feature of the lifecycle is **Signer Pinning**. On first install, the signer's identity from the Sigstore attestation bundle is recorded in the `LockedPackage` [crates/nono-cli/src/package.rs:118-145](). Subsequent updates or re-pulls will fail if the signer identity changes, protecting against repository takeovers unless explicitly overridden with `--force` [crates/nono-cli/src/package_cmd.rs:49-54]().

For details on resolution, trust verification, and the lockfile schema, see **[Registry Client and Pack Lifecycle](#7.1)**.

Sources: `[crates/nono-cli/src/registry_client.rs:15-25]`, `[crates/nono-cli/src/package_cmd.rs:49-54]`, `[crates/nono-cli/src/package.rs:118-145]()`

---

## Wiring Engine

The **Wiring Engine** is responsible for the "last mile" of installation. Many agent integrations require specific files or configuration entries to be present in their respective configuration directories [crates/nono-cli/src/wiring.rs:1-10]().

Instead of custom code per agent, nono uses a closed vocabulary of `WiringDirective` types defined in `wiring.rs`:
* `Symlink`: Create links from agent directories to the pack store [crates/nono-cli/src/wiring.rs:51]()
* `WriteFile`: Copy a file from inside the pack to an absolute path [crates/nono-cli/src/wiring.rs:56]()
* `JsonMerge` / `YamlMerge`: Deep-merge patches into agent configuration files [crates/nono-cli/src/wiring.rs:58-62](), [crates/nono-cli/src/wiring.rs:87-96]()
* `TomlBlock`: Insert fenced, managed blocks into TOML files [crates/nono-cli/src/wiring.rs:81-86]()
* `JsonArrayAppend`: Idempotently extend JSON arrays [crates/nono-cli/src/wiring.rs:68-73]()

Every action taken by the engine is recorded as a `WiringRecord`. This allows `nono remove` to perfectly undo changes by replaying records in reverse, even if the original pack manifest is no longer available in the registry [crates/nono-cli/src/package_cmd.rs:119-160]().

For details on directive types, idempotency guarantees, platform predicates, and variable expansion, see **[Wiring Engine](#7.2)**.

Sources: `[crates/nono-cli/src/wiring.rs:39-96]`, `[crates/nono-cli/src/package.rs:127-134]`, `[crates/nono-cli/src/package_cmd.rs:119-160]()`

---

## Update and Migration Logic

Nono includes background update hints during `nono run`. If a pack-provided profile in the active `extends` chain has a newer version available in the registry, a non-blocking hint is displayed [crates/nono-cli/src/pack_update_hint.rs:49-109]().

These update checks are cached for 24 hours in local state storage (`pack-update-hints.json`) and refreshed out-of-process via `pack_update_hint::run_refresh_helper` to avoid introducing latency or additional threads before supervised mode forks [crates/nono-cli/src/pack_update_hint.rs:18-125]().

### Pack Update Hints Architecture
```mermaid
graph TD
    subgraph "nono_cli_runtime"
        HP["pack_update_hint::show_pack_update_hints"]
        CP["pack_update_hint::collect_profile_packs"]
        RH["pack_update_hint::run_refresh_helper"]
        PI["platform::PlatformInfo"]
    end

    HP -->|"inspects extends chain"| CP
    CP -->|"reads installed lockfile"| LF["package::read_lockfile"]
    HP -->|"spawns detached helper"| RH
    RH -->|"queries registry"| RC["registry_client::RegistryClient"]
    PI -->|"detects host OS"| DET["platform::detect"]
```
Sources: `[crates/nono-cli/src/pack_update_hint.rs:49-125]`, `[crates/nono-cli/src/platform.rs:48-65]()`

---

