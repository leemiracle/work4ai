<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 5 Roblox Build Acquisition and Updates · fetched 2026-11-16 -->

# Roblox Build Acquisition and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-shell/src/download_progress.rs](crates/cordial-shell/src/download_progress.rs)
- [crates/cordial-shell/src/install.rs](crates/cordial-shell/src/install.rs)
- [crates/cordial-shell/src/instructions.rs](crates/cordial-shell/src/instructions.rs)
- [crates/cordial-shell/src/plugin_preferences.rs](crates/cordial-shell/src/plugin_preferences.rs)
- [crates/cordial-shell/src/updater.rs](crates/cordial-shell/src/updater.rs)
- [crates/cordial-update/Cargo.toml](crates/cordial-update/Cargo.toml)
- [crates/cordial-update/examples/fetch_probe.rs](crates/cordial-update/examples/fetch_probe.rs)
- [crates/cordial-update/examples/verify-apk.rs](crates/cordial-update/examples/verify-apk.rs)
- [crates/cordial-update/src/apk_signature.rs](crates/cordial-update/src/apk_signature.rs)
- [crates/cordial-update/src/changelog.rs](crates/cordial-update/src/changelog.rs)
- [crates/cordial-update/src/deno.rs](crates/cordial-update/src/deno.rs)
- [crates/cordial-update/src/engine.rs](crates/cordial-update/src/engine.rs)
- [crates/cordial-update/src/http.rs](crates/cordial-update/src/http.rs)
- [crates/cordial-update/src/install.rs](crates/cordial-update/src/install.rs)
- [crates/cordial-update/src/lib.rs](crates/cordial-update/src/lib.rs)
- [crates/cordial-update/src/provider/mirror.rs](crates/cordial-update/src/provider/mirror.rs)
- [crates/cordial-update/src/provider/mod.rs](crates/cordial-update/src/provider/mod.rs)
- [crates/cordial-update/src/url_policy.rs](crates/cordial-update/src/url_policy.rs)
- [crates/cordial-update/src/version.rs](crates/cordial-update/src/version.rs)
- [docs/analysis/apk-mirrors.md](docs/analysis/apk-mirrors.md)
- [docs/design/fetching-the-roblox-build.md](docs/design/fetching-the-roblox-build.md)
- [packaging/trust/roblox-signing-certificates.json](packaging/trust/roblox-signing-certificates.json)
- [tools/.gitignore](tools/.gitignore)

</details>



## Purpose and Scope

Cordial does not ship, vendor, or commit Roblox binaries, adhering to ADR-015 [crates/cordial-update/src/lib.rs:3-9](). Instead, it dynamically acquires the official Android build, cryptographically verifies its signature against pinned Roblox certificates [crates/cordial-update/src/provider/mirror.rs:5-10](), files it into a content-hashed local store [crates/cordial-update/src/install.rs:26-34](), and manages profile-level version selections. 

This parent page provides a high-level architectural overview of how builds are fetched, verified, stored, and updated. For comprehensive technical details, refer to the child pages:
- [Mirrors, Download and Verification](#5.1)
- [The Build Store](#5.2)

Sources: `crates/cordial-update/src/lib.rs:1-10`, `crates/cordial-update/src/provider/mirror.rs:1-12`, `crates/cordial-update/src/install.rs:1-34`

---

## Architectural Overview

The build acquisition pipeline spans several core crates (`cordial-shell`, `cordial-update`), separating UI orchestration (`cordial_shell::updater`, `cordial_shell::instructions`) from network fetching, cryptographic validation, and persistent storage (`cordial_update`).

```mermaid
graph TD
    UI["cordial_shell::updater / instructions"] -->|"Triggers fetch or check"| PROV["cordial_update::provider"]
    PROV -->|"Mirror API protocol"| MIRROR["cordial_update::provider::mirror"]
    PROV -->|"Sober local import"| IMPORT["cordial_update::provider::import"]
    MIRROR -->|"Raw APK bytes"| SIG["cordial_update::apk_signature"]
    IMPORT -->|"Local APK bytes"| SIG
    SIG -->|"Pinned Roblox certs"| STORE["cordial_update::install::file_into_store"]
    STORE -->|"Content-hashed versions"| BUILDSTORE["cordial_update::store"]
    BUILDSTORE -->|"Resolved Build"| RUNTIME["cordial_shell::install"]
```
*Figure 1: Natural Language to Code Entity Mapping for Build Acquisition Pipeline.*

Sources: `crates/cordial-shell/src/updater.rs:1-64`, `crates/cordial-update/src/provider/mod.rs:1-74`, `crates/cordial-update/src/install.rs:1-34`, `crates/cordial-shell/src/install.rs:1-24`

---

## 5.1 Mirrors, Download and Verification

Because Roblox publishes no direct Android download link on its web endpoints (`client-version/AndroidApp` returns HTTP 500) [crates/cordial-shell/src/updater.rs:6-10](), Cordial fetches updates via third-party mirrors using a customized protocol handler (`cordial_update::provider::mirror`) [crates/cordial-update/src/provider/mirror.rs:1-22](). 

Key aspects covered in detail in the child page include:
- **Provider Abstraction:** The `Provider` trait and APKPure-compatible binary protocol parser [crates/cordial-update/src/provider/mod.rs:30-44](), [crates/cordial-update/src/provider/mirror.rs:21-29]().
- **URL Policy and Redirect Walking:** Guarding network boundaries via `cordial_update::url_policy` to prevent untrusted redirects [crates/cordial-update/src/provider/mirror.rs:115-127]().
- **Cryptographic Verification:** Validating APK signatures using `ring` against pinned Roblox distribution certificates (`packaging/trust/roblox-signing-certificates.json`) [crates/cordial-update/Cargo.toml:33](), [crates/cordial-update/src/provider/mirror.rs:5-10]().
- **Metered Networks:** Querying NetworkManager over D-Bus via `zbus` to respect metered connections before initiating large downloads [crates/cordial-update/Cargo.toml:38-41](), [crates/cordial-shell/src/updater.rs:78-78]().

For details, see [Mirrors, Download and Verification](#5.1).

Sources: `crates/cordial-shell/src/updater.rs:6-10`, `crates/cordial-update/src/provider/mod.rs:25-44`, `crates/cordial-update/src/provider/mirror.rs:21-127`, `crates/cordial-update/Cargo.toml:33-41`

---

## 5.2 The Build Store

Once an APK is downloaded and verified, it is filed into a persistent, content-hashed local build store [crates/cordial-update/src/install.rs:26-34](). Cordial owns its Roblox builds independently, separating them from other applications like Sober [crates/cordial-shell/src/install.rs:1-19]().

```mermaid
graph TD
    INCOMING["Verified APK Archives"] -->|`cordial_update::install::file_into_store`| STAGING["Hidden Staging Directory"]
    STAGING -->|`zip / apk validation`| EXTRACT["Extract Engine & Assets"]
    EXTRACT -->|`Atomic Rename`| STORE["XDG_DATA_HOME/cordial/builds/<version>"]
    STORE -->|`Latest Resolution`| PROFILE["Profile Pin / Latest Select"]
```
*Figure 2: Store Ingestion and Resolution Pipeline.*

Key aspects covered in the child page include:
- **Content-Hashed Storage:** Organizing builds by version codes with exclusive file locking (`rustix::fs::flock`) [crates/cordial-update/src/provider/mod.rs:68-74]().
- **Split APKs & Multiarch:** Managing monolithic vs split APK distributions (`base.apk` for assets, `split_config.x86_64.apk` or `split_config.arm64_v8a.apk` for `libroblox.so`) [crates/cordial-update/src/install.rs:14-25](), [crates/cordial-update/src/install.rs:42-55]().
- **Version Pinning & Latest Resolution:** Resolving profile pins or falling back to the highest recorded complete store entry [crates/cordial-shell/src/install.rs:1-19]().
- **Migration:** Automatically importing legacy layouts (such as Sober's package directory or old cache paths) into the managed store structure [crates/cordial-shell/src/install.rs:11-18]().

For details, see [The Build Store](#5.2).

Sources: `crates/cordial-update/src/install.rs:1-76`, `crates/cordial-shell/src/install.rs:1-19`, `crates/cordial-update/src/provider/mod.rs:68-74`

---

