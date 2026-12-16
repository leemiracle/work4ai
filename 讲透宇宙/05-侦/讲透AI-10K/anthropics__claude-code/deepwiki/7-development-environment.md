<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-code · page 7 Development Environment · fetched 2026-11-19 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/init-firewall.sh](.devcontainer/init-firewall.sh)
- [.gitattributes](.gitattributes)
- [.vscode/extensions.json](.vscode/extensions.json)
- [LICENSE.md](LICENSE.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

The Claude Code development environment provides a secure, isolated, and reproducible container-based setup for developing and testing Claude Code. The environment enforces network egress restrictions through a firewall, installs required tooling, configures VS Code extensions, and supports orchestration across backends. This page covers the overall architecture and configuration of the devcontainer setup and enterprise deployment mechanisms.

For detailed information about specific aspects of the environment, see:
- [DevContainer Configuration](#7.1) — Container structure, VS Code settings, and capability requirements.
- [Network Security & Firewall](#7.2) — Implementation of the `init-firewall.sh` script and domain whitelisting.
- [Container Orchestration](#7.3) — Scripts for running the environment across different container backends.
- [Enterprise MDM Deployment](#7.4) — Templates for fleet-wide policy enforcement via Jamf, Intune, and Group Policy.

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/init-firewall.sh:1-136]()

## 7.1. DevContainer Configuration

The DevContainer environment is defined by `[.devcontainer/devcontainer.json:1-57]()` and built using `[.devcontainer/Dockerfile:1-91]()`. It provisions a Node.js 20 base image `[.devcontainer/Dockerfile:1]()` with essential developer utilities, `git-delta` `[.devcontainer/Dockerfile:51-55]`, and `zsh` configured via `zsh-in-docker` `[.devcontainer/Dockerfile:72-79]()`. 

Container capabilities are extended with `--cap-add=NET_ADMIN` and `--cap-add=NET_RAW` `[.devcontainer/devcontainer.json:12-15]()` to allow network firewall configuration at startup. The container automatically installs recommended VS Code extensions such as `anthropic.claude-code`, ESLint, Prettier, and GitLens `[.devcontainer/devcontainer.json:18-23]()`, `[.vscode/extensions.json:1-8]()`.

### DevContainer Tooling Architecture Diagram

```mermaid
graph TB
    subgraph "Code Entity Space"
        DevJSON[".devcontainer/devcontainer.json"]
        DkFile[".devcontainer/Dockerfile"]
        InitFW["init-firewall.sh"]
        ExtJSON[".vscode/extensions.json"]
    end
    
    subgraph "Container Environment"
        BaseNode["Node 20 Base Image"]
        GitDelta["git-delta 0.18.2"]
        ZshShell["zsh shell environment"]
        ClaudeCLI["@anthropic-ai/claude-code"]
    end
    
    DevJSON -->|"builds with args"| DkFile
    DevJSON -->|"invokes postStartCommand"| InitFW
    DevJSON -->|"recommends extensions"| ExtJSON
    DkFile -->|"installs"| BaseNode
    BaseNode -->|"downloads deb"| GitDelta
    BaseNode -->|"configures"| ZshShell
    BaseNode -->|"npm install -g"| ClaudeCLI
```

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/Dockerfile:1-91](), [.vscode/extensions.json:1-8]()

For details on container structure, VS Code settings, capability requirements, and Dockerfile tooling, see [DevContainer Configuration](#7.1).

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/Dockerfile:1-91]()

## 7.2. Network Security & Firewall

To ensure secure execution, the container executes `[.devcontainer/init-firewall.sh:1-136]()` via `postStartCommand` `[.devcontainer/devcontainer.json:55]()`. The script preserves Docker DNS rules `[.devcontainer/init-firewall.sh:5-25]()`, flushes existing iptables rules `[.devcontainer/init-firewall.sh:9-15]()`, and configures an `ipset` named `allowed-domains` `[.devcontainer/init-firewall.sh:41]()`.

The firewall dynamically populates the allowlist with GitHub IP ranges fetched from `https://api.github.com/meta` `[.devcontainer/init-firewall.sh:43-64]()` and resolved IPs for approved domains like `registry.npmjs.org`, `api.anthropic.com`, `sentry.io`, `statsig.com`, and Visual Studio Code marketplaces `[.devcontainer/init-firewall.sh:67-90]()`. It then sets default policies to `DROP` and rejects all unauthorized outbound traffic `[.devcontainer/init-firewall.sh:107-120]()`.

### Firewall Flow Diagram

```mermaid
graph TB
    subgraph "Code Entity Space"
        Script["init-firewall.sh"]
        IptablesCmd["iptables -P OUTPUT DROP"]
        IpsetCreate["ipset create allowed-domains"]
    end
    
    subgraph "Execution Pipeline"
        SaveDNS["Extract Docker DNS 127.0.0.11"]
        Flush["Flush iptables & ipset"]
        Populate["Fetch GitHub Meta & Resolve npm/Anthropic/Sentry"]
        ApplyPolicy["Enforce Default-Deny & ICMP Reject"]
    end
    
    Script --> SaveDNS
    SaveDNS --> Flush
    Flush --> IpsetCreate
    IpsetCreate --> Populate
    Populate --> IptablesCmd
    IptablesCmd --> ApplyPolicy
```

Sources: [.devcontainer/init-firewall.sh:1-136]()

For details on `init-firewall.sh`, `iptables`/`ipset` rules, and domain whitelisting, see [Network Security & Firewall](#7.2).

Sources: [.devcontainer/init-firewall.sh:1-136]()

## 7.3. Container Orchestration

Orchestration of the devcontainer across different host environments and backends (such as Docker or Podman) is supported by automation scripts. The PowerShell script `Script/run_devcontainer_claude_code.ps1` handles environment validation, container image building, volume mounting (`claude-code-bashhistory`, `claude-code-config`) `[.devcontainer/devcontainer.json:44-47]()`, and interactive session attachment.

For details on running the devcontainer with Docker or Podman, see [Container Orchestration](#7.3).

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/Dockerfile:1-91]()

## 7.4. Enterprise MDM Deployment

For enterprise fleet management, Claude Code supports managed settings deployment through Mobile Device Management (MDM) platforms such as Jamf, Kandji, Microsoft Intune, and Windows Group Policy. Configurations are delivered via macOS `plist`/`mobileconfig` files, Windows ADMX/PowerShell scripts, and `managed-settings.json` files to enforce security baselines, restrict unauthorized tool execution, and control telemetry.

For details on enterprise MDM deployment templates and configuration files, see [Enterprise MDM Deployment](#7.4).

Sources: [.devcontainer/devcontainer.json:1-57]()

---

