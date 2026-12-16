<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 12 Configuration Reference · fetched 2026-11-13 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/webmcp.mdx](packages/docs/v4/basics/webmcp.mdx)
- [packages/docs/v4/reference/clipboard.mdx](packages/docs/v4/reference/clipboard.mdx)
- [packages/docs/v4/reference/context.mdx](packages/docs/v4/reference/context.mdx)
- [packages/docs/v4/reference/locator.mdx](packages/docs/v4/reference/locator.mdx)
- [packages/docs/v4/reference/response.mdx](packages/docs/v4/reference/response.mdx)
- [packages/docs/v4/reference/stagehand.mdx](packages/docs/v4/reference/stagehand.mdx)
- [packages/sdk-ts/src/locator.ts](packages/sdk-ts/src/locator.ts)
- [rules/ast-grep/sdk-parity.test.ts](rules/ast-grep/sdk-parity.test.ts)
- [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts](rules/oxlint/no-loose-json-schema-in-protocol-operations.ts)

</details>



This page provides a high-level overview of configuration options for Stagehand. Stagehand is designed to be secure by default, relying on environment variables for sensitive credentials and constructor options for execution parameters. For deep technical details, see the child pages:
- [Stagehand.create() Options](#12.1)
- [Browser Configuration](#12.2)
- [Environment Variables](#12.3)

Sources: [packages/docs/v4/reference/stagehand.mdx:1-78]()

---

## Configuration Surfaces

Configuration in Stagehand is organized into three primary surfaces:

1. **`Stagehand.create()` Options**: Parameters passed during initialization, defining execution environments, models, caching behavior, and more. These options control how Stagehand connects to browsers and executes AI-powered actions. For details, see [Stagehand.create() Options](#12.1). [packages/docs/v4/reference/stagehand.mdx:40-78]()

2. **Browser Configuration**: Settings related to Browserbase cloud sessions and local browser launches. This includes multi-region endpoints, proxy configurations, session keep-alive, headless launch modes, and API endpoint overrides. For details, see [Browser Configuration](#12.2). [packages/docs/v4/reference/stagehand.mdx:41-43]()

3. **Environment Variables**: System-level environment variables controlling API keys, evaluation frameworks, tracing transports, and feature flags. Environment variables centralize credentials and operational settings without embedding them in code. For details, see [Environment Variables](#12.3). [packages/docs/v4/reference/stagehand.mdx:44-46]()

Sources: [packages/docs/v4/reference/stagehand.mdx:40-78]()

---

## Configuration Architecture

Title: "Natural Language to Code Entity Configuration Flow"

```mermaid
graph TB
  subgraph "Natural_Language_Space"
    UserIntent["User intent & CLI instructions"]
  end

  subgraph "Environment_and_Files"
    EnvFile["process.env & .env file"]
  end

  subgraph "Code_Entity_Space"
    CreateOpts["Stagehand.create() parameters"]
    BrowserConfig["browserbase.launch() / localBrowser.launch()"]
    EnvVars["Model API keys & configuration"]
  end

  subgraph "Runtime_Space"
    StagehandInst["Stagehand class instance"]
    BrowserSessions["Browserbase sessions / localBrowser"]
    LLMProviders["Model Gateway / AISdkClient"]
    CacheSystem["Server-side cache"]
  end

  UserIntent --> CreateOpts
  EnvFile --> EnvVars

  CreateOpts --> StagehandInst
  BrowserConfig --> BrowserSessions
  EnvVars --> LLMProviders

  StagehandInst --> BrowserSessions
  StagehandInst --> LLMProviders
  StagehandInst --> CacheSystem

  BrowserSessions --> StagehandInst
```

This diagram illustrates the bridge from high-level user intents and environment configurations into specific code entities (`Stagehand.create()`, browser factories, and runtime instances).

Sources: [packages/docs/v4/reference/stagehand.mdx:1-78]()

---

## Core Configuration Options: `Stagehand.create()`

Stagehand instances are initialized via the asynchronous factory method `Stagehand.create()` [packages/docs/v4/reference/stagehand.mdx:33-38](). This method accepts configuration options that govern browser connection, AI model usage, caching behavior, and timeouts.

| Option | Type | Default | Description |
|---|---|---|---|
| `browser` | `StagehandBrowser` (required) | N/A | Browser handle from local launch or Browserbase connection [packages/docs/v4/reference/stagehand.mdx:40-42](). |
| `apiKey` | `string` (optional) | - | API key used for Browserbase managed services like Model Gateway and caching [packages/docs/v4/reference/stagehand.mdx:44-46](). |
| `model` | `ModelConfig \| ClientLLM` (optional) | Model Gateway auto-selection | Default model configuration or custom client LLM [packages/docs/v4/reference/stagehand.mdx:52-54](). |
| `cache` | `Caching` (optional) | - | Controls server-side caching for `act()`, `observe()`, and `extract()` [packages/docs/v4/reference/stagehand.mdx:72-74](). |

Example usage snippet in TypeScript:

```typescript
import { localBrowser, Stagehand } from "@browserbasehq/stagehand";

const browser = await localBrowser.launch();
const stagehand = await Stagehand.create({
  browser,
  model: { modelName: "openai/gpt-4o" },
});
```

Sources: [packages/docs/v4/reference/stagehand.mdx:14-78]()

---

## Browser Configuration

Stagehand supports both local browser instances and managed cloud sessions via Browserbase. Configuration governs session parameters, launch options, and API endpoint overrides.

### Browserbase Sessions and Local Launches
- Cloud sessions use `browserbase.launch()` taking options like `apiKey`, `timeout`, and `keepAlive`.
- Local runs use `localBrowser.launch()` accepting options such as headless launch modes, executable paths, and user data directories [packages/docs/v4/reference/stagehand.mdx:15-28]().

Title: "Browser Configuration Binding"

```mermaid
graph TB
  subgraph "Natural_Language_Intent"
    BrowserIntent["Configure local or remote browser execution"]
  end

  subgraph "Code_Entity_Space"
    BrowserbaseLaunch["browserbase.launch()"]
    LocalLaunch["localBrowser.launch()"]
  end

  subgraph "Runtime_Space"
    CloudSession["Browserbase Cloud Session"]
    LocalInstance["Local Chromium Instance"]
  end

  BrowserIntent --> BrowserbaseLaunch
  BrowserIntent --> LocalLaunch
  BrowserbaseLaunch --> CloudSession
  LocalLaunch --> LocalInstance
```

Sources: [packages/docs/v4/reference/stagehand.mdx:15-28]()

---

## Environment Variables

Environment variables configure sensitive parameters external to code, such as API keys and operational feature flags. Stagehand requires credentials to be read explicitly in application code and passed to browser factories or model configs.

Typical variables include `BROWSERBASE_API_KEY`, model provider keys (e.g., `OPENAI_API_KEY`), and tracing configuration variables. For complete details, see [Environment Variables](#12.3).

Sources: [packages/docs/v4/reference/stagehand.mdx:44-54]()

---

## Navigating Configuration: Summary and Links

| Configuration Surface | Description | Link |
|---|---|---|
| **Stagehand.create() Options** | Controls runtime connection, AI models, caching, and execution timeouts | [Stagehand.create() Options](#12.1) |
| **Browser Configuration** | Specifies parameters for Browserbase sessions, local Chromium launch options, and proxies | [Browser Configuration](#12.2) |
| **Environment Variables** | Environment-based configuration for authentication keys, tracing, and settings | [Environment Variables](#12.3) |

For detailed technical references, please consult the linked child pages.

Sources: [packages/docs/v4/reference/stagehand.mdx:1-78]()

---

