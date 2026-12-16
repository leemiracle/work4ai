<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 11 Self-Update System · fetched 2026-11-19 -->

# Self-Upating System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/install.mdx](docs/next/website/src/content/docs/install.mdx)
- [docs/next/website/src/content/docs/ja/install.mdx](docs/next/website/src/content/docs/ja/install.mdx)
- [docs/next/website/src/content/docs/ja/windows-beta.mdx](docs/next/website/src/content/docs/ja/windows-beta.mdx)
- [docs/next/website/src/content/docs/windows-beta.mdx](docs/next/website/src/content/docs/windows-beta.mdx)
- [docs/next/website/src/content/docs/zh-cn/install.mdx](docs/next/website/src/content/docs/zh-cn/install.mdx)
- [docs/next/website/src/content/docs/zh-cn/windows-beta.mdx](docs/next/website/src/content/docs/zh-cn/windows-beta.mdx)
- [src/config/write.rs](src/config/write.rs)
- [src/update.rs](src/update.rs)

</details>



The self-update system for `herdr` provides a mechanism for discovering, verifying, and installing new versions of the application. It manages multiple release channels, performs platform and package manager detection, and supports experimental live server handoff to update running server processes without terminating active PTY sessions.

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Update Pipeline and Channels](#11.1)
- [Installers and Packaging](#11.2)

---

## Update Manifests and Channels

`herdr` checks hosted JSON manifests on `herdr.dev` to discover new releases [src/update.rs:3-5](). These manifests define version identifiers, release notes URLs, supported protocol versions, and platform-specific asset download locations with SHA-256 checksums [src/update.rs:124-171]().

- **Stable Channel:** Tracks production releases via `https://herdr.dev/latest.json` [src/update.rs:25]().
- **Preview Channel:** Tracks automated CI builds from the `master` branch via `https://herdr.dev/preview.json` [src/update.rs:26]().

Update checks are implemented in `src/update.rs`, invoking `curl` as a subprocess to fetch manifests without additional Rust HTTP dependencies [src/update.rs:6](). Deserialization uses `serde_json` to parse semver versions via `Version::parse` and `AssetRef` structs [src/update.rs:7](), [src/update.rs:64-171]().

```mermaid
graph TD
  subgraph "Code Entity Space: Update Discovery"
    Config["crate::config::Config::load()"] --> Channel["UpdateChannel::configured()"]
    Channel --> Fetch["curl fetch manifest URL"]
    Fetch --> Parse["AssetRef / serde_json deserialize\n[src/update.rs:131-171]()"]
    Parse --> Ver["Version::current() vs remote Version\n[src/update.rs:64-89]()"]
    Ver -- "Newer version" --> Notify["Notify UI / CLI"]
  end
```
Sources: [src/update.rs:3-7](), [src/update.rs:25-26](), [src/update.rs:64-171]()

For full implementation details, see [Update Pipeline and Channels](#11.1).

---

## Platform and Package Manager Detection

Before applying updates or recommending commands, `herdr` inspects the environment to determine how the binary was installed:

| Detection Signal | Package Manager | Update Strategy |
|------------------|-----------------|-----------------|
| Presence of Homebrew formula info | Homebrew | `brew update && brew upgrade herdr` [src/update.rs:29]() |
| `MISE_INSTALLS_DIR` environment variable | mise | `mise upgrade herdr` [src/update.rs:30]() |
| Executable path residing under `/nix/store` | Nix | Update via Nix tooling [src/update.rs:31]() |
| None of the above | Standalone / Direct | `herdr update` [src/update.rs:28]() |

By recognizing package-managed installations, `herdr` avoids clobbering external package manager files and guides the user to the correct upgrade path.

Sources: [src/update.rs:28-32]()

---

## Atomic Binary Replacement for Standalone Installs

For standalone installations managed directly by `herdr`, updates follow an atomic replacement workflow:

1. **Download & Verify:** The update process uses `curl` to fetch the binary asset and verifies its SHA-256 checksum against the manifest [src/update.rs:6](), [docs/next/website/src/content/docs/install.mdx:80-92]().
2. **Execution Permissions:** Unix-like systems mark the new binary executable [docs/next/website/src/content/docs/install.mdx:96]().
3. **Atomic Overwrite:**
   - On UNIX systems, the new binary is renamed atomically over the old executable. Running processes maintain open file descriptors to the old inode, ensuring uninterrupted execution [docs/next/website/src/content/docs/install.mdx:142]().
   - On Windows, overwriting active `.exe` files is prevented by the OS. Standalone Windows updates use zipped packages containing `herdr.exe` and its app-local ConPTY runtime, managing staged directory activations under `%USERPROFILE%\.herdr\packages\standalone\releases` [docs/next/website/src/content/docs/install.mdx:100-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]().

For detailed mechanics, see [Update Pipeline and Channels](#11.1) and [Installers and Packaging](#11.2).

Sources: [src/update.rs:6](), [docs/next/website/src/content/docs/install.mdx:80-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]()

---

## Live Server Handoff (Experimental)

To minimize disruption during updates, `herdr` includes experimental support for live server handoff (`herdr update --handoff`) [docs/next/website/src/content/docs/install.mdx:147]():

- **Compatibility Validation:** Prior to handoff, `autodetect::validate_running_server_compatibility` checks protocol version parity between the running server and the incoming binary [src/server/autodetect.rs:145-171]().
- **IPC Coordination:** Uses local domain sockets or named pipes to coordinate shutdown and state transfer [src/update.rs:22-23]().
- **Descriptor Passing:** On supported UNIX platforms, active PTY socket file descriptors are transferred across processes using control messages (`SCM_RIGHTS`) [src/update.rs:22-43]().

```mermaid
graph TD
  subgraph "Code Entity Space: Handoff & Compatibility"
    CLI["herdr update --handoff\n[docs/install.mdx:147]()"] --> Compat["autodetect::validate_running_server_compatibility\n[src/server/autodetect.rs:145-171]()"]
    Compat --> Proto["protocol::PROTOCOL_VERSION check"]
    Proto -- "Compatible" --> Socket["Local Socket / Named Pipe IPC\n[src/update.rs:22-23]()"]
    Socket --> FD["SCM_RIGHTS PTY File Descriptor Handoff"]
    FD --> Rehydrate["State Rehydration & Re-attachment"]
  end
```
Sources: [src/update.rs:22-43](), [src/server/autodetect.rs:145-171](), [docs/next/website/src/content/docs/install.mdx:147]()

For further details, consult [Update Pipeline and Channels](#11.1).

---

## Installers and Packaging

Distribution spans multiple platforms and package managers:

- **Shell Installers:** `install.sh` (macOS/Linux) and PowerShell/CMD installers (`install.ps1`, `install.cmd`) automate downloading and configuring the `PATH` [docs/next/website/src/content/docs/install.mdx:10-27]().
- **Package Managers:** Native formulas and registries for Homebrew (`brew install herdr`) [docs/next/website/src/content/docs/install.mdx:33-36]() and mise (`mise use -g herdr`) [docs/next/website/src/content/docs/install.mdx:40-46]().
- **Nix Flakes:** Source builds and profile installations via `nix run` or `nix profile install` [docs/next/website/src/content/docs/install.mdx:50-75]().
- **Windows Packaging:** Zipped standalone distributions bundling app-local ConPTY runtimes with path alias management (`current` and `bin`) [docs/next/website/src/content/docs/install.mdx:100-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]().

For complete packaging specifications, see [Installers and Packaging](#11.2).

Sources: [docs/next/website/src/content/docs/install.mdx:10-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]()

---

## Child Pages

- [Update Pipeline and Channels](#11.1) — Manifest fetching, platform detection, checksum verification, atomic replacement, stable vs preview channels, and live server handoff.
- [Installers and Packaging](#11.2) — Distribution installer scripts, bundled detection manifests, Nix flakes, and Windows ConPTY packaging details.

---

