<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 8 Operations · fetched 2026-11-19 -->

# Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This section covers the operational aspects of Plannotator, including self-hosting services, remote and tailnet access, environment variables, and update management. Plannotator is designed as a local-first tool, but it provides optional services and advanced networking capabilities for multi-machine collaboration.

For detailed information, refer to the child pages:
- [Hosted Services and Self-Hosting](#8.1)
- [Remote, Devcontainer and Tailnet Access](#8.2)
- [Configuration and Environment Variables](#8.3)
- [Updates and Uninstall](#8.4)

Sources: [apps/marketing/src/content/docs/getting-started/configuration.md:1-10](), [packages/shared/config.ts:1-15]()

---

## 8.1 Hosted Services and Self-Hosting

Plannotator offers several deployable services located in `apps/` to support auxiliary workflows like URL sharing and telemetry. The core local binary operates independently, but optional infrastructure components can be self-hosted for isolated environments.

### Component Architecture & Services

The monorepo contains several backend and frontend web applications designed for cloud deployment:
- `apps/paste-service`: Stores compressed and encrypted ciphertext payloads for sharing large plans (`apps/paste-service/wrangler.toml:1-15`) [apps/paste-service/wrangler.toml:5-9]().
- `apps/marketing`: Astro-based marketing and documentation site (`apps/marketing/src/content/docs/getting-started/configuration.md:1-5`) [apps/marketing/src/content/docs/getting-started/configuration.md:1-3]().
- Other auxiliary apps include `apps/portal`, `apps/relay`, `apps/telemetry`, `apps/feedback-service`, and `apps/waitlist-service`.

**Share and Paste Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Client Browser & Hash Fragments]"
        Client["User Browser"] -->|"URL Hash #key=..."`| SharePortal["Share Portal UI"]
    end

    subgraph "CodeEntitySpace [apps/paste-service & packages/shared]"
        SharePortal -->|"POST /api/paste"| Handler["apps/paste-service/src/handler.ts"]
        Handler -->|"Store Ciphertext"| KVStore["PASTE_KV / Filesystem Storage"]
        KVStore -->|"GET /api/paste/:id"| Handler
    end

    Client -.->|"Zero-Knowledge Decrypt"| SharePortal

    classDef default stroke:#000,fill:#fff;
```
*Title: Share and Paste Architecture Mapping*
Sources: [apps/paste-service/wrangler.toml:5-9](), [apps/marketing/src/content/docs/getting-started/configuration.md:1-10]()

For full details on build pipelines, CloudFront deployments, storage backends, and environment setup, see **[Hosted Services and Self-Hosting (#8.1)]()**.

Sources: [apps/paste-service/wrangler.toml:1-15](), [apps/marketing/src/content/docs/getting-started/configuration.md:1-5]()

---

## 8.2 Remote, Devcontainer and Tailnet Access

When running Plannotator inside remote development environments, Docker containers, SSH sessions, or Tailscale tailnets, specific environment variables and networking options dictate how servers bind and advertise URLs.

### Remote and Tailnet Operation

Remote mode is triggered automatically when `SSH_CONNECTION` or `SSH_TTY` is present, or manually via `PLANNOTATOR_REMOTE=1` [apps/marketing/src/content/docs/reference/environment-variables.md:15-15](). In remote mode, the server binds to all interfaces and uses a fixed port (default `19432`) to accommodate port forwarding and Tailscale serve bindings [apps/marketing/src/content/docs/reference/environment-variables.md:15-16]().

**Remote Networking Configuration Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Remote Host & Tailnet]"
        EnvCheck["PLANNOTATOR_REMOTE or SSH Detection"] -->|Enabled| BindAll["Bind to 0.0.0.0"]
        BindAll --> FixedPort["Use PLANNOTATOR_PORT (Default 19432)"]
    end

    subgraph "CodeEntitySpace [packages/server Network & Browser Routing]"
        FixedPort --> ServerHost["packages/server HTTP Listener"]
        ServerHost --> SkipBrowser["openBrowser() -> Returns { opened: false, isRemote: true }"]
        SkipBrowser --> PrintURL["Print Advertised URL to Terminal"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Title: Remote Networking Architecture Mapping*
Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:15-16](), [apps/marketing/src/content/docs/getting-started/configuration.md:15-18]()

For detailed instructions on port forwarding, Tailscale tailnet integration, device doors, and pairing checks, see **[Remote, Devcontainer and Tailnet Access (#8.2)]()**.

Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:15-18](), [apps/marketing/src/content/docs/getting-started/configuration.md:15-19]()

---

## 8.3 Configuration and Environment Variables

Plannotator resolves configuration through a strict precedence hierarchy: CLI flags take highest priority, followed by environment variables, local configuration files (`~/.plannotator/config.json`), and finally built-in defaults [packages/shared/config.ts:1-25]().

### Configuration Precedence & Variables

The configuration schema governs everything from server bindings to UI preferences and AI capabilities [packages/shared/config.ts:166-190]().

| Variable / Setting | Default | Purpose / Scope |
|----------------|---------|-----------------|
| `PLANNOTATOR_REMOTE` | auto-detect | Forces remote or local mode behavior [apps/marketing/src/content/docs/reference/environment-variables.md:15-15]() |
| `PLANNOTATOR_PORT` | random / `19432` | Configures the HTTP server port or port range [apps/marketing/src/content/docs/reference/environment-variables.md:16-16]() |
| `PLANNOTATOR_BROWSER` | system default | Specifies custom browser executable or `none` [apps/marketing/src/content/docs/reference/environment-variables.md:22-22]() |
| `PLANNOTATOR_AI` | enabled | Controls AI runtime availability and features [apps/marketing/src/content/docs/reference/environment-variables.md:27-27]() |

**Configuration Resolution Order**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace [User Inputs]"
        CLI["CLI Flags"] --> Precedence["Configuration Precedence Resolution"]
        Env["Environment Variables"] --> Precedence
        ConfigJson["~/.plannotator/config.json"] --> Precedence
        Defaults["Built-in Defaults"] --> Precedence
    end

    subgraph "CodeEntitySpace [packages/shared/config.ts]"
        Precedence --> ResolveConfig["loadConfig() & resolve* Functions"]
        ResolveConfig --> RuntimeState["Server & Editor Runtime State"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Title: Configuration Resolution Mapping*
Sources: [packages/shared/config.ts:1-15](), [apps/marketing/src/content/docs/reference/environment-variables.md:15-28]()

For the complete reference table of `PLANNOTATOR_*` variables, service-specific parameters, and the data directory layout, see **[Configuration and Environment Variables (#8.3)]()**.

Sources: [packages/shared/config.ts:1-25](), [apps/marketing/src/content/docs/reference/environment-variables.md:11-29]()

---

## 8.4 Updates and Uninstall

Plannotator includes automated update checking and lifecycle management mechanisms to keep binaries and host hooks synchronized across sessions.

### Update and Lifecycle Management

The system verifies available versions, handles stuck updates, manages inbox notices, and executes clean uninstalls by scrubbing host hooks and reference directories.

**Update Lifecycle Flow**
```mermaid
sequenceDiagram
    participant UI as "UI / Inbox Banner"
    participant GH as "GitHub Releases API"
    participant CLI as "plannotator update CLI"

    UI->>GH: "Query Latest Release Tag"
    GH-->>UI: "Return version metadata"
    Note over UI: "Compare with local binary version"
    UI->>CLI: "Trigger update-check / update-prepare"
    CLI-->>UI: "Download binary, verify hash & attestation"
```
*Title: Update Check Lifecycle Sequence*
Sources: [scripts/install.sh:1-25](), [apps/marketing/src/content/docs/reference/environment-variables.md:62-68]()

For full details on the update lifecycle model, stuck-update handling, "What's New" inbox notices, and host/hook reference cleanup during uninstallation, see **[Updates and Uninstall (#8.4)]()**.

Sources: [scripts/install.sh:1-25](), [apps/marketing/src/content/docs/reference/environment-variables.md:62-68]()

---

