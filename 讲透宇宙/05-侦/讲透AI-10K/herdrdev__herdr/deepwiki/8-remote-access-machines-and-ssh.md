<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 8 Remote Access, Machines, and SSH · fetched 2026-11-19 -->

# Remote Access, Machines, and SSH

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/connecting-machines.mdx](docs/next/website/src/content/docs/connecting-machines.mdx)
- [src/api/schema/agents.rs](src/api/schema/agents.rs)
- [src/api/schema/common.rs](src/api/schema/common.rs)
- [src/api/schema/server.rs](src/api/schema/server.rs)
- [src/api/schema/tabs.rs](src/api/schema/tabs.rs)
- [src/api/schema/workspaces.rs](src/api/schema/workspaces.rs)
- [src/api/schema/worktrees.rs](src/api/schema/worktrees.rs)
- [src/cli/status.rs](src/cli/status.rs)
- [src/cli/target.rs](src/cli/target.rs)
- [src/remote.rs](src/remote.rs)
- [src/remote/attach.rs](src/remote/attach.rs)
- [src/remote/host.rs](src/remote/host.rs)
- [src/remote/process.rs](src/remote/process.rs)
- [src/remote/saved.rs](src/remote/saved.rs)
- [tests/machine_api.rs](tests/machine_api.rs)

</details>



This page provides an overview of herdr's remote access, multi-machine federation, SSH bootstrapping, and persistence mechanisms. Herdr allows users to treat remote servers as seamless local development environments by running a local **thin client** that bridges terminal UI, input, and desktop integration to a remote **headless server** over an SSH tunnel [src/remote/attach.rs:54-107](), [docs/next/website/src/content/docs/connecting-machines.mdx:3-8]().

## Thin Client Architecture

When running in remote mode, the local herdr client avoids managing local PTYs or session states directly. Instead, it establishes an `SshStdioBridge` that multiplexes the herdr IPC protocol over standard input and output streams of an underlying SSH process [src/remote/attach.rs:75-107](), [src/remote/saved.rs:35-43](). The local thin client handles `ratatui` rendering, local keybindings, sidebars, and client-side theming, while the remote headless server manages panes, workspaces, and background agent processes [docs/next/website/src/content/docs/connecting-machines.mdx:6-8]().

Title: Remote Attach & Stdio Bridge Subsystem
```mermaid
graph TD
    CLI["\"herdr --remote <target>\""] --> RunRemote["\"remote::attach::run_remote()\""]
    RunRemote --> RemoteSsh["\"remote::attach::RemoteSsh\""]
    RemoteSsh --> Bridge["\"remote::attach::SshStdioBridge\""]
    Bridge --> LocalSocket["\"interprocess::local_socket\""]
    LocalSocket --> Client["\"client::run_client_process()\""]
```
Sources: [src/remote/attach.rs:54-107](), [src/remote/saved.rs:35-43]()

For details on platform detection, binary discovery, compatibility checks, setup of the session lifecycle, and the `SshStdioBridge` IPC tunnel, see [Remote Session Lifecycle](#8.1).

## SSH Bootstrap, Provisioning, and Configuration Management

Herdr automates remote environment setup by executing pre-flight checks against SSH targets. It detects the remote host architecture and operating system, discovers or provisions compatible binaries via Homebrew, mise, Nix, or direct script installation, and manages temporary SSH `ControlMaster` configuration overlays for connection reuse and keepalives [src/remote/attach.rs:109-146](), [docs/next/website/src/content/docs/connecting-machines.mdx:10-18](). Unmanaged or custom SSH targets rely on existing user configuration while enforcing strict host-key checking and fallback paths.

Sources: [src/remote/attach.rs:109-146](), [src/remote/saved.rs:20-57](), [docs/next/website/src/content/docs/connecting-machines.mdx:10-18]()

## Session Persistence and Live Handoff

To protect against unexpected network drops or server restarts, herdr employs multiple persistence layers. Remote servers run as independent daemons maintaining PTY processes across client disconnections [docs/next/website/src/content/docs/connecting-machines.mdx:6-8](). Upon server restart, session state, pane geometry, and working directories are restored from persistence files [src/remote/attach.rs:54-88](). Additionally, experimental live handoff mechanisms allow transferring active PTY file descriptors via socket file descriptor passing (`SCM_RIGHTS`) during zero-downtime server upgrades [src/api/schema/server.rs:8-32]().

Sources: [src/remote/attach.rs:54-88](), [src/api/schema/server.rs:8-32](), [docs/next/website/src/content/docs/connecting-machines.mdx:6-8]()

For an in-depth explanation of live persistence, snapshot restore, live handoff mechanics, and pane screen history replay, see [Persistence Modes](#8.2).

## Multi-Machine Endpoints and Federation

Herdr supports organizing multiple local and remote machines as first-class navigable endpoints within a single TUI instance [docs/next/website/src/content/docs/connecting-machines.mdx:3-6](). The client loads machine profiles via `EndpointCatalog`, monitors endpoint health and reconnection states through a background supervisor loop, and multiplexes requests via `SavedSshApiBridge` [src/remote/saved.rs:59-122](), [src/cli/target.rs:66-101]().

Title: Multi-Machine CLI Target & API Bridge
```mermaid
graph TD
    User["\"User Machine Command\""] --> Target["\"cli::target::maybe_run()\""]
    Target --> Catalog["\"client::endpoint::EndpointCatalog\""]
    Catalog --> SavedApiBridge["\"remote::saved::SavedSshApiBridge\""]
    SavedApiBridge --> ApiClient["\"api::client::ApiClient\""]
```
Sources: [src/cli/target.rs:27-101](), [src/remote/saved.rs:59-122]()

For comprehensive details on endpoint catalogs, supervisor health loops, writer message lanes, aggregate navigation, and management of saved SSH machine profiles via `herdr machine`, see [Multi-Machine Endpoints and Federation](#8.3).

## Child Pages

- [Remote Session Lifecycle](#8.1) — Platform detection, binary discovery, compatibility checks, provisioning, ControlMaster, and SshStdioBridge.
- [Persistence Modes](#8.2) — Live persistence, snapshot restore, live handoff, and pane screen history replay.
- [Multi-Machine Endpoints and Federation](#8.3) — Endpoint catalog/registry, activation, supervisor/health, writer lanes, aggregate navigation, and saved SSH machines.

---

Sources:
- [src/remote/attach.rs:54-146]()
- [src/remote/saved.rs:20-122]()
- [src/cli/target.rs:27-101]()
- [src/api/schema/server.rs:8-32]()
- [docs/next/website/src/content/docs/connecting-machines.mdx:3-18]()

---

