<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 4 Installer System · fetched 2026-11-19 -->

# Installer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [docs/technical/agent-profile-registry.md](docs/technical/agent-profile-registry.md)
- [docs/technical/install-and-update.md](docs/technical/install-and-update.md)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/install.js](installer/install.js)
- [installer/lib/openclaw.js](installer/lib/openclaw.js)
- [installer/lib/owned-install.js](installer/lib/owned-install.js)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [src/rules/caveman-openclaw-bootstrap.md](src/rules/caveman-openclaw-bootstrap.md)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/download-hardening.test.mjs](tests/installer/download-hardening.test.mjs)
- [tests/installer/e2e.freshinstall.test.mjs](tests/installer/e2e.freshinstall.test.mjs)
- [tests/installer/owned-install.test.mjs](tests/installer/owned-install.test.mjs)
- [tests/installer/provider-skills.test.mjs](tests/installer/provider-skills.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)
- [tests/installer/uninstall-safety.test.mjs](tests/installer/uninstall-safety.test.mjs)

</details>



## Purpose and Scope

The `caveman` installation architecture provides a unified cross-platform installation system (`installer/install.js`) that provisions 30+ AI coding agent integrations across macOS, Linux, and Windows environments [installer/install.js:1-12](). This page serves as a high-level overview of the installer subsystem, covering bootstrap shims, agent provider matrix detection, ownership journals, and safe uninstall lifecycles. 

For deep technical details, refer to the child pages:
- **[Bootstrap Shims & Provider Discovery](#4.1)** — `install.sh` / `install.ps1` ref fetching, Node/Bun runtime validation, package-runner invocation, and the `PROVIDERS` matrix.
- **[Owned Installs, Settings & Uninstall Safety](#4.2)** — `installer/lib/owned-install.js` journals, JSONC-tolerant `settings.js`, OpenClaw workspace merging, and uninstall safety.
- **[Cross-Platform & Windows Concerns](#4.3)** — Windows/PowerShell path handling, portable process spawning, secure home ACLs, and platform tests.

---

## Unified Installer & Architecture Overview

The installation pipeline replaces legacy multi-script designs with a single Node.js script (`installer/install.js`) that operates with zero npm runtime dependencies using only the standard library [installer/install.js:1-15](). It coordinates configuration merging, hook deployment, and provider discovery.

```mermaid
graph TD
    Shim["install.sh / install.ps1"] -->|"Delegates via npx / local execution"| InstallJS["installer/install.js"]
    InstallJS --> ParseArgs["parseCommandArgs()"]
    ParseArgs --> RuntimeChk["Node >= 18 / Bun Detect"]
    RuntimeChk --> ProvMatrix["PROVIDERS Detection Matrix"]
    ProvMatrix --> Owners["installer/lib/owned-install.js"]
    ProvMatrix --> Settings["installer/lib/settings.js"]
    ProvMatrix --> OpenClaw["installer/lib/openclaw.js"]
```
Sources: [installer/install.js:1-37](), [install.sh:1-43](), [install.ps1:1-55]()

---

## Bootstrap Shims & Provider Discovery

Installation begins via thin bootstrap shims (`install.sh` and `install.ps1`) or direct execution of `installer/install.js` [installer/install.js:10-13](). These shims validate runtime constraints (requiring Node.js $\ge 18$ or Bun as an experimental fallback) and fetch release-pinned payloads (`PINNED_REF`) to prevent drift [installer/install.js:39-55]().

For details, see [Bootstrap Shims & Provider Discovery](#4.1).

Sources: [installer/install.js:39-55](), [install.sh:22-52](), [install.ps1:33-63]()

---

## Owned Installs, Settings & Uninstall Safety

To prevent configuration corruption, the installer uses JSONC-tolerant readers/writers in `installer/lib/settings.js` that preserve comments and trailing commas [installer/install.js:25](). It records created state and file modifications using ownership journals in `installer/lib/owned-install.js` and `installer/lib/openclaw.js` [installer/install.js:26-27](). Uninstall operations verify ownership before deleting hooks or registry keys, ensuring foreign plugins are never disrupted [installer/install.js:72-87]().

```mermaid
graph LR
    subgraph "Settings and Journals"
        SettingsJS["installer/lib/settings.js"]
        OwnedJS["installer/lib/owned-install.js"]
        OpenclawJS["installer/lib/openclaw.js"]
    end
    subgraph "Target Artifacts"
        SettingsJSON["settings.json"]
        JournalFile[".caveman-journal"]
        SoulMarkdown["SOUL.md"]
    end
    SettingsJS -->|"readSettings() writeSettings()"| SettingsJSON
    OwnedJS -->|"trackOwnership()"| JournalFile
    OpenclawJS -->|"atomicWriteRegular()"| SoulMarkdown
```
Sources: [installer/lib/settings.js:1-6](), [installer/lib/owned-install.js:1-15](), [installer/lib/openclaw.js:1-44]()

For details, see [Owned Installs, Settings & Uninstall Safety](#4.2).

---

## Cross-Platform & Windows Concerns

Cross-platform compatibility requires careful path normalization across POSIX and Windows PowerShell environments. The installer utilizes `installer/lib/platform-paths.js` and `installer/lib/portable-process.js` to handle process spawning, safe home directory ACLs, and wedge installer configurations without quoting errors [installer/install.js:31-33]().

For details, see [Cross-Platform & Windows Concerns](#4.3).

Sources: [installer/install.js:31-33](), [tests/installer/node-floor.test.mjs:1-20]()

---

