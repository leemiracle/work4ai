<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 10 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/cua-cli/reference/cli/index.mdx](docs/content/docs/cua-cli/reference/cli/index.mdx)
- [docs/content/docs/cua-cli/reference/cli/spaces-and-computers.mdx](docs/content/docs/cua-cli/reference/cli/spaces-and-computers.mdx)
- [docs/content/docs/cua-cli/reference/index.mdx](docs/content/docs/cua-cli/reference/index.mdx)
- [docs/content/docs/spaces/guides/phone.mdx](docs/content/docs/spaces/guides/phone.mdx)
- [libs/cua/crates/cua-cli/src/host.rs](libs/cua/crates/cua-cli/src/host.rs)
- [libs/cua/crates/cua-cli/src/lib.rs](libs/cua/crates/cua-cli/src/lib.rs)
- [libs/cua/crates/cua-cli/src/team_cmd.rs](libs/cua/crates/cua-cli/src/team_cmd.rs)
- [libs/cua/crates/cua-daemon/tests/relay_spaces.rs](libs/cua/crates/cua-daemon/tests/relay_spaces.rs)
- [libs/cua/crates/cua-host/src/testing.rs](libs/cua/crates/cua-host/src/testing.rs)
- [libs/cua/crates/cua-sandbox-core/src/settings.rs](libs/cua/crates/cua-sandbox-core/src/settings.rs)
- [libs/cua/crates/cua-spaces-app-core/parity/golden/share-sheet.json](libs/cua/crates/cua-spaces-app-core/parity/golden/share-sheet.json)
- [libs/cua/crates/cua-spaces-app-core/src/share.rs](libs/cua/crates/cua-spaces-app-core/src/share.rs)
- [libs/cua/crates/cua-spaces/src/registry.rs](libs/cua/crates/cua-spaces/src/registry.rs)
- [libs/cua/crates/cua-spaces/src/share.rs](libs/cua/crates/cua-spaces/src/share.rs)
- [libs/cua/crates/cua-spaces/src/share/publish.rs](libs/cua/crates/cua-spaces/src/share/publish.rs)
- [libs/cua/crates/cua-spaces/src/thread_route.rs](libs/cua/crates/cua-spaces/src/thread_route.rs)
- [libs/cua/crates/cua-spaces/tests/relay_publish.rs](libs/cua/crates/cua-spaces/tests/relay_publish.rs)
- [libs/cua/crates/cua-spaces/tests/share.rs](libs/cua/crates/cua-spaces/tests/share.rs)
- [libs/cua/crates/cua-telemetry/src/cli_commands.in](libs/cua/crates/cua-telemetry/src/cli_commands.in)
- [scripts/docs-generators/cli-specs/cua.json](scripts/docs-generators/cli-specs/cua.json)
- [scripts/docs-generators/cua-cli.ts](scripts/docs-generators/cua-cli.ts)

</details>



This page serves as the parent section for the various user interfaces provided by the Cua platform, ranging from command-line tools and web UIs to specialized co-op tools and sample applications. 

As a parent page, this overview provides a high-level summary of each interface category. For comprehensive reference material, command options, and implementation details, consult the designated child pages:
- [Command Line Interface](#10.1)
- [Gradio UI and Playground](#10.2)
- [cuabot: Co-op Computer-Use](#10.3)
- [Examples and Demo Apps](#10.4)

---

## 10.1 Command Line Interface

The Cua command-line interface (`cua`) is implemented in Rust (`libs/cua/crates/cua-cli`) and acts as the primary control plane for local and remote environments [libs/cua/crates/cua-cli/src/lib.rs:1-23](). It exposes subcommands for authentication (`auth`), sandbox and space management (`sandbox`, `spaces`), unattended host configuration (`host`), sharing (`share`), and MCP server integration (`mcp`) [libs/cua/crates/cua-cli/src/lib.rs:1-22]().

The CLI abstracts complex daemon communication and embedded runtime resolution, allowing operators to provision VMs, manage container disks, and wire AI agent execution loops seamlessly.

**CLI Component Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["\"Set up this machine for unattended access\""]
    end

    subgraph "Code Entity Space"
        CLI["libs/cua/crates/cua-cli/src/lib.rs:Cli"]
        HostCmd["libs/cua/crates/cua-cli/src/host.rs:HostCmd"]
        HostStruct["libs/cua/crates/cua-host/src/lib.rs:Host"]
    end

    NL1 --> CLI
    CLI --> HostCmd
    HostCmd -->|"cua host setup"| HostStruct
```
Sources: [libs/cua/crates/cua-cli/src/lib.rs:1-23](), [libs/cua/crates/cua-cli/src/host.rs:1-40]()

For complete reference documentation on every command, flag, and generated schema, see [Command Line Interface](#10.1).

---

## 10.2 Gradio UI and Playground

To facilitate interactive agent monitoring and trajectory inspection, Cua provides browser-based visualization tools. The Python agent packages expose Gradio interface components [libs/python/cua-agent] for real-time model interaction, screenshot streaming, and execution step inspection. 

Concurrently, the TypeScript component library `@trycua/playground` provides React components for rendering sandbox state, video streams, and structured action logs. These tools bridge raw model telemetry with human-readable diagnostic surfaces.

For details on component APIs and playground configurations, see [Gradio UI and Playground](#10.2).

---

## 10.3 cuabot: Co-op Computer-Use

`cuabot` and its companion daemon (`cuabotd`) provide a specialized environment for "co-op" computer-use workflows [libs/cuabot](). They allow assistant models and human operators to share sandboxed GUI sessions backed by Xpra and Docker containers.

The control flow coordinates secure socket streaming, screenshot capture, and input injection while preserving isolation guarantees.

**Co-op Space Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL2["\"Share this Space with my team\""]
    end

    subgraph "Code Entity Space"
        ShareMod["libs/cua/crates/cua-spaces/src/share.rs:ShareConsent"]
        PublishMod["libs/cua/crates/cua-spaces/src/share/publish.rs:Spaces::publish_to_relay"]
        FakeRelayMod["libs/cua/crates/cua-host/src/testing.rs:FakeRelay"]
    end

    NL2 --> ShareMod
    ShareMod --> PublishMod
    PublishMod --> FakeRelayMod
```
Sources: [libs/cua/crates/cua-spaces/src/share.rs:1-30](), [libs/cua/crates/cua-spaces/src/share/publish.rs:1-28](), [libs/cua/crates/cua-host/src/testing.rs:1-30]()

For details on onboarding flows, daemon lifecycle management, and container specifications, see [cuabot: Co-op Computer-Use](#10.3).

---

## 10.4 Examples and Demo Apps

The `examples/` directory contains reference applications, client libraries, and multi-platform integrations demonstrating Cua's capabilities [examples/]. These include `openkoalabot` scenarios across TypeScript, Swift, and Tauri, native iOS/macOS integration harnesses (`cua-bots`), streaming media clients, and isolated training sandboxes.

These applications serve as implementation templates for developers building custom agent harnesses or embedding computer-use runtimes into larger product architectures.

For a catalog of available applications and execution guides, see [Examples and Demo Apps](#10.4).

---

