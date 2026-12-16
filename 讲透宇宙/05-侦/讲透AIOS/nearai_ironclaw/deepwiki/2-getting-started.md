<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.githooks/pre-commit](.githooks/pre-commit)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/capabilities/configuration.mdx](docs/capabilities/configuration.mdx)
- [docs/capabilities/database.mdx](docs/capabilities/database.mdx)
- [docs/channels/overview.mdx](docs/channels/overview.mdx)
- [docs/channels/slack.mdx](docs/channels/slack.mdx)
- [docs/channels/telegram.mdx](docs/channels/telegram.mdx)
- [docs/internal/reborn/setup-slack-for-reborn-binary.md](docs/internal/reborn/setup-slack-for-reborn-binary.md)
- [docs/onboard.mdx](docs/onboard.mdx)
- [docs/zh/channels/overview.mdx](docs/zh/channels/overview.mdx)
- [docs/zh/channels/telegram.md](docs/zh/channels/telegram.md)

</details>



This page guides users through installing IronClaw, completing initial setup via the onboarding wizard, and configuring basic runtime parameters. As a parent overview, this page introduces the core bootstrap concepts and links to detailed child pages for execution specifics.

For comprehensive system requirements, dependency installations, and source compilation workflows, see [Installation and Prerequisites](#2.1). For a full walkthrough of the initialization wizard, see [Interactive Setup Wizard](#2.2). For details regarding precedence layers, profiles, and configuration sources, see [Configuration System](#2.3).

---

## 1. Overview of Installation and Setup

IronClaw relies on a streamlined initialization sequence that provisions the local home directory, establishes encrypted secrets management, and configures the default inference provider [README.md:52-62](). The entrypoint binary coordinates this setup through the `onboard` command [README.md:52-56]().

Title: Onboarding Subsystem Mapping
```mermaid
graph TB
    NaturalOnboard[""Interactive Setup Wizard (User Space)""] --> CodeCli[""ironclaw onboard CLI Command""]
    CodeCli --> CodeHome[""~/.ironclaw/reborn Directory Resolution""]
    CodeHome --> CodeConfig[""config.toml & providers.json Configuration Engine""]
    CodeHome --> CodeSecret[""SecretsStore OS Keychain Backend""]
    CodeSecret --> CodeService[""OS Service Integration (launchd/systemd)""]
```
Sources: [README.md:52-62](), [docs/onboard.mdx:20-94]()

---

## 2. Installation and Prerequisites

IronClaw is distributed via pre-compiled binaries, installation scripts, or direct source builds using cargo [README.md:46-158](). Supported operating systems include macOS, Linux, and Windows/WSL [README.md:43-44]().

For detailed instructions covering dependency management, database prerequisites (such as PostgreSQL with `pgvector`), dev-setup scripts, and deployment profiles, see [Installation and Prerequisites](#2.1).

Sources: [README.md:43-158](), [README.zh-CN.md:82-153]()

---

## 3. Interactive Setup Wizard

The guided onboarding assistant is invoked to prepare a fresh installation [README.md:52-56]():

```bash
ironclaw onboard
```

The wizard handles home directory creation, master encryption key generation in the OS keychain, model provider selection, web login token generation, and optional background service installation [docs/onboard.mdx:28-92]().

For a complete walkthrough of all interactive prompts, non-interactive execution modes, and post-setup verification steps, see [Interactive Setup Wizard](#2.2).

Sources: [README.md:52-62](), [docs/onboard.mdx:7-94]()

---

## 4. Configuration System

IronClaw uses a layered configuration model where options are resolved across built-in defaults, file-based storage (`config.toml`), environment variables, and explicit CLI flags [docs/capabilities/configuration.mdx:33-50]().

Title: Configuration Precedence Resolution
```mermaid
graph LR
    UserConfig[""config.toml Selection Layer""] --> Resolver[""Config Resolver Pipeline""]
    EnvVars[""Environment Variables (e.g. IRONCLAW_REBORN_HOME)""] --> Resolver
    CliFlags[""CLI Flags (e.g. --port)""] --> Resolver
    Resolver --> Runtime[""RebornRuntime Initialization""]
```
Sources: [docs/capabilities/configuration.mdx:44-54](), [docs/capabilities/configuration.mdx:168-170]()

For detailed specifications on dotted path access, configuration sources, runtime update protocols, and deployment profiles (`local-dev`, `production`, etc.), see [Configuration System](#2.3).

Sources: [docs/capabilities/configuration.mdx:1-176](), [docs/onboard.mdx:36-46]()

---

