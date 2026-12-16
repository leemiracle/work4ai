<!-- source: DeepWiki mcp.deepwiki.com · repo google-gemini/gemini-cli · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sandbox.yml](.github/workflows/release-sandbox.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/cli/sandbox.md](docs/cli/sandbox.md)
- [docs/ide-integration/index.md](docs/ide-integration/index.md)
- [packages/cli/src/config/sandboxConfig.test.ts](packages/cli/src/config/sandboxConfig.test.ts)
- [packages/cli/src/config/sandboxConfig.ts](packages/cli/src/config/sandboxConfig.ts)
- [packages/cli/src/utils/ideBridge.test.ts](packages/cli/src/utils/ideBridge.test.ts)
- [packages/cli/src/utils/ideBridge.ts](packages/cli/src/utils/ideBridge.ts)
- [packages/cli/src/utils/ideBridgeHelper.ts](packages/cli/src/utils/ideBridgeHelper.ts)
- [packages/cli/src/utils/sandbox.test.ts](packages/cli/src/utils/sandbox.test.ts)
- [packages/cli/src/utils/sandbox.ts](packages/cli/src/utils/sandbox.ts)
- [packages/cli/src/utils/sandboxUtils.test.ts](packages/cli/src/utils/sandboxUtils.test.ts)
- [packages/cli/src/utils/sandboxUtils.ts](packages/cli/src/utils/sandboxUtils.ts)
- [packages/core/src/ide/ide-client.sandbox.test.ts](packages/core/src/ide/ide-client.sandbox.test.ts)
- [packages/core/src/ide/ide-connection-utils.test.ts](packages/core/src/ide/ide-connection-utils.test.ts)
- [packages/core/src/ide/ide-connection-utils.ts](packages/core/src/ide/ide-connection-utils.ts)
- [scripts/build_sandbox.js](scripts/build_sandbox.js)

</details>



This page guides new users through installation, authentication, and basic configuration to get the Gemini CLI running. By the end of this guide, you will understand the initial bootstrap process and be ready to dive into interactive development sessions.

For detailed information about specific topics:
- Installation methods, system specifications, and release channels: See [Installation and Setup](#2.1)
- Authentication configuration and credential management: See [Authentication](#2.2)  
- Advanced configuration options, `.gemini/` directory structure, and settings precedence: See [Basic Configuration](#2.3)

---

## 2.1. Installation and Setup

Gemini CLI can be installed through multiple package managers depending on your environment, with `npm` serving as the primary distribution channel [README.md:30-72](). To balance stability and cutting-edge features, the project maintains three distinct release channels: `@latest` (stable weekly release), `@preview` (experimental weekly features), and `@nightly` (daily builds from `main`) [README.md:74-106](). Configuration parameters and sandbox image defaults are resolved during bootstrap via package configuration routines [packages/cli/src/config/sandboxConfig.ts:126-168]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        InstallCmd["User Installation Command"]
        ReleaseSelection["Release Channel Choice"]
    end

    subgraph "Code Entity Space"
        PkgJson["package.json [README.md:30-72]()"]
        SandboxConfigLoader["loadSandboxConfig [packages/cli/src/config/sandboxConfig.ts:126-168]()"]
    end

    InstallCmd --> PkgJson
    ReleaseSelection --> SandboxConfigLoader
```
Sources: [README.md:30-106](), [packages/cli/src/config/sandboxConfig.ts:126-168]()

For detailed installation methods, system requirements, and release channel setup, see [Installation and Setup](#2.1).

---

## 2.2. Authentication

Gemini CLI supports three primary authentication mechanisms defined via `AuthType`: Sign in with Google (OAuth), Gemini API Key (`GEMINI_API_KEY`), and Vertex AI [README.md:124-165](), [packages/core/src/config/config.ts:21-27](). When you launch the CLI for the first time, `Config.initialize()` checks for existing credentials and prompts for configuration if none are found [packages/core/src/config/config.ts:132-200]().

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        GoogleLogin["Google Account Login"]
        ApiKeyLogin["API Key Setup"]
        VertexLogin["Enterprise Vertex AI"]
    end

    subgraph "Code Entity Space"
        AuthEnum["AuthType [packages/core/src/config/config.ts:21-27]()"]
        ClientInit["GeminiClient [packages/core/src/core/geminiClient.ts:1-50]()"]
    end

    GoogleLogin --> AuthEnum
    ApiKeyLogin --> AuthEnum
    VertexLogin --> AuthEnum
    AuthEnum --> ClientInit
```
Sources: [README.md:124-165](), [packages/core/src/config/config.ts:21-27]()

For a detailed breakdown of authentication options, enterprise project configuration, and credential storage, see [Authentication](#2.2).

---

## 2.3. Basic Configuration

Gemini CLI uses a hierarchical configuration system where system defaults, user-level settings (`~/.gemini/settings.json`), and project-level settings (`.gemini/settings.json`) are merged [packages/cli/src/config/settings.ts:80-156](). Custom project context is managed using `GEMINI.md` files discovered hierarchically by the context management pipeline [packages/core/src/config/config.ts:132-200]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserWorkspace["User Workspace Settings"]
    end

    subgraph "Code Entity Space"
        SettingsLoader["Settings [packages/cli/src/config/settings.ts:80-156]()"]
        ConfigInstance["Config [packages/core/src/config/config.ts:132-200]()"]
    end

    UserWorkspace --> SettingsLoader
    SettingsLoader --> ConfigInstance
```
Sources: [packages/cli/src/config/settings.ts:80-156](), [packages/core/src/config/config.ts:132-200]()

For comprehensive configuration details, directory structures, and merging precedence rules, see [Basic Configuration](#2.3).

---

