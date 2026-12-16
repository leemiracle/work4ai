<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install](install)
- [packages/kilo-docs/lib/nav/ai-providers.ts](packages/kilo-docs/lib/nav/ai-providers.ts)
- [packages/kilo-docs/pages/ai-providers/daoxe.md](packages/kilo-docs/pages/ai-providers/daoxe.md)
- [packages/kilo-docs/pages/ai-providers/edenai.md](packages/kilo-docs/pages/ai-providers/edenai.md)
- [packages/kilo-docs/pages/ai-providers/gmicloud.md](packages/kilo-docs/pages/ai-providers/gmicloud.md)
- [packages/kilo-docs/pages/ai-providers/index.md](packages/kilo-docs/pages/ai-providers/index.md)
- [packages/kilo-docs/pages/ai-providers/nebius.md](packages/kilo-docs/pages/ai-providers/nebius.md)
- [packages/kilo-docs/pages/ai-providers/openai-chatgpt-plus-pro.md](packages/kilo-docs/pages/ai-providers/openai-chatgpt-plus-pro.md)
- [packages/kilo-docs/pages/ai-providers/poolside.md](packages/kilo-docs/pages/ai-providers/poolside.md)
- [packages/kilo-docs/pages/ai-providers/trustedrouter.md](packages/kilo-docs/pages/ai-providers/trustedrouter.md)
- [packages/kilo-docs/pages/ai-providers/xai.md](packages/kilo-docs/pages/ai-providers/xai.md)
- [packages/kilo-docs/pages/collaborate/teams/analytics.md](packages/kilo-docs/pages/collaborate/teams/analytics.md)
- [packages/kilo-docs/pages/getting-started/byok.md](packages/kilo-docs/pages/getting-started/byok.md)
- [packages/kilo-docs/pages/getting-started/cost-controls-and-usage-safeguards.md](packages/kilo-docs/pages/getting-started/cost-controls-and-usage-safeguards.md)
- [packages/kilo-docs/pages/getting-started/installing.md](packages/kilo-docs/pages/getting-started/installing.md)
- [packages/kilo-docs/pages/getting-started/quickstart.md](packages/kilo-docs/pages/getting-started/quickstart.md)
- [packages/kilo-docs/pages/getting-started/setup-authentication.md](packages/kilo-docs/pages/getting-started/setup-authentication.md)
- [packages/kilo-docs/public/img/nebius/cli-connect.png](packages/kilo-docs/public/img/nebius/cli-connect.png)
- [packages/kilo-docs/public/img/nebius/cloud-byok.png](packages/kilo-docs/public/img/nebius/cloud-byok.png)
- [packages/kilo-docs/public/img/nebius/gateway-allowlist.png](packages/kilo-docs/public/img/nebius/gateway-allowlist.png)
- [packages/kilo-docs/public/img/nebius/vscode-api-key.jpg](packages/kilo-docs/public/img/nebius/vscode-api-key.jpg)
- [packages/kilo-docs/public/img/nebius/vscode-find-provider.png](packages/kilo-docs/public/img/nebius/vscode-find-provider.png)
- [packages/kilo-docs/public/img/nebius/vscode-model-picker.jpg](packages/kilo-docs/public/img/nebius/vscode-model-picker.jpg)
- [packages/kilo-indexing/src/tree-sitter/languageParser.ts](packages/kilo-indexing/src/tree-sitter/languageParser.ts)
- [packages/kilo-indexing/test/kilocode/tree-sitter/wasm-resolution.test.ts](packages/kilo-indexing/test/kilocode/tree-sitter/wasm-resolution.test.ts)
- [packages/opencode/bin/kilo](packages/opencode/bin/kilo)
- [packages/opencode/bin/kilocode/windows-avx2.cjs](packages/opencode/bin/kilocode/windows-avx2.cjs)
- [packages/opencode/test/kilocode/bin-startup.test.ts](packages/opencode/test/kilocode/bin-startup.test.ts)
- [packages/opencode/test/kilocode/bin-tree-sitter-env.test.ts](packages/opencode/test/kilocode/bin-tree-sitter-env.test.ts)
- [packages/opencode/test/kilocode/startup-speed.test.ts](packages/opencode/test/kilocode/startup-speed.test.ts)

</details>



This page provides a high-level overview of getting started with Kilo's various user interfaces — the **VS Code extension**, the **JetBrains plugin**, the **Cloud Agent**, and the **CLI** with its integrated terminal user interface (TUI). It also guides you through connecting your first AI provider, running your initial coding session, and linking to detailed installation and documentation child pages.

---

## Overview of Entry Points

Kilo is built on a client-server architecture where all interfaces connect to a central backend provided by the `opencode` package. The backend handles AI agent runtime, tool execution, and session management.

- **VS Code Extension**: Bundles the CLI binary and manages the agentic workflow within the IDE, spawning `kilo serve` as a child process.
- **CLI / TUI**: The core engine featuring an interactive terminal UI built with SolidJS and OpenTUI, coordinated via robust launcher scripts [packages/opencode/bin/kilo:1-231]() and automated installation handlers [install:1-68]().
- **JetBrains Plugin**: Native integration for JetBrains IDEs bundling the CLI binary.
- **Cloud Agent**: A web-based interface for running Kilo without local machine setup.

### Frontend to Backend Communication

```mermaid
flowchart TD
  subgraph "Frontends"
    VSC["VS Code Extension\n(packages/kilo-vscode)"]
    JB["JetBrains Plugin\n(packages/kilo-jetbrains)"]
    TUI["CLI TUI\n(packages/opencode)"]
    WEB["Cloud Agent\n(app.kilo.ai)"]
  end

  subgraph "Backend Services"
    SVR["kilo serve\n(Hono HTTP + SSE)"]
    AG["Agent Runtime\n(Code/Plan/Debug/Ask)"]
    SDK["@kilocode/sdk\n(Auto-generated)"]
  end

  VSC -->|"HTTP/SSE"| SVR
  JB -->|"HTTP/SSE"| SVR
  TUI -->|"In-process Bridge"| SVR
  WEB -->|"Kilo Gateway API"| SVR
  SVR -.-> SDK
  SVR --> AG
```

Sources:
[packages/opencode/bin/kilo:1-231]()

---

## Installation, Upgrade, and CLI Reference

Kilo provides multiple installation channels including a shell installer script [install:11-28](), npm packages, and package managers. The Node.js launcher at [packages/opencode/bin/kilo:1-231]() automatically resolves platform-specific binaries, detects CPU feature flags such as AVX2 support via `supportsAvx2()` [packages/opencode/bin/kilo:114-143](), and manages tree-sitter resource paths [packages/opencode/bin/kilo:11-16]().

For detailed instructions on the install script options, binary selection caching, upgrade/uninstall commands, and the generated CLI command reference, see **[Installation, Upgrade, and CLI Reference](#2.1)**.

Sources:
[install:11-28](), [packages/opencode/bin/kilo:1-231](), [packages/opencode/bin/kilo:11-16](), [packages/opencode/bin/kilo:114-143]()

---

## Documentation Site (kilo-docs)

Kilo's documentation is maintained in a dedicated Next.js and Markdoc-based site located under `packages/kilo-docs`. It includes custom navigation structures, automated redirects, and source-link extraction workflows.

For detailed documentation on the documentation site's layout, page structures, `lib/nav` configuration, and build workflows, see **[Documentation Site (kilo-docs)](#2.2)**.

Sources:
[packages/kilo-docs/lib/nav/ai-providers.ts:1-93]()

---

## Connecting a Provider

Kilo Code supports a wide variety of AI providers, including cloud providers, local models, and AI gateways [packages/kilo-docs/pages/ai-providers/index.md:8-9](). The fastest way to get started is with Kilo Code's built-in provider, which requires no configuration [packages/kilo-docs/pages/ai-providers/index.md:12-13](). For users who want to use their own API keys or need specific models, Kilo supports over 30 providers [packages/kilo-docs/pages/ai-providers/index.md:15-16]().

### 1. Kilo Gateway (Recommended)

The Kilo Gateway provides unified access to hundreds of models.
- **Sign In**: Account creation provides immediate access to provider-priced models.
- **Auto Model**: Use model tiers like `kilo-auto/frontier` or `kilo-auto/efficient` for dynamic task-based routing.

### 2. Bring Your Own Key (BYOK)

Bring Your Own Key (BYOK) lets you use your own API keys or connect a ChatGPT subscription with the Kilo Gateway, while retaining Kilo platform features like Code Reviews and Cloud Agents [packages/kilo-docs/pages/getting-started/byok.md:8-9]().

#### Supported BYOK Providers
Kilo Gateway supports BYOK keys for various providers, including:
- **Standard API keys**: Anthropic, AWS Bedrock, OpenAI, xAI, and many more [packages/kilo-docs/pages/getting-started/byok.md:24-42]().
- **Subscription and direct provider plans**: BytePlus Coding Plan, Kimi Code, NVIDIA, and others [packages/kilo-docs/pages/getting-started/byok.md:46-62]().

#### Connecting a ChatGPT Subscription
You can connect your ChatGPT Go, Plus, or Pro subscription to Kilo to use your allowance for supported OpenAI models through the Kilo Gateway [packages/kilo-docs/pages/getting-started/byok.md:64-67](). This does not require an OpenAI API key [packages/kilo-docs/pages/ai-providers/openai-chatgpt-plus-pro.md:16-18](). For detailed steps, see [Using ChatGPT subscriptions with Kilo Code](packages/kilo-docs/pages/ai-providers/openai-chatgpt-plus-pro.md) [packages/kilo-docs/pages/getting-started/byok.md:68]().

#### Adding a BYOK Key
1. Log into the Kilo platform and select your account or organization.
2. Navigate to the [Bring Your Own Key (BYOK) page](https://app.kilo.ai/byok).
3. Click `Add Your First Key`, select the provider, and paste your API key [packages/kilo-docs/pages/getting-started/byok.md:72-75]().

For specific configuration details for AWS Bedrock and Azure Foundry, refer to the [BYOK documentation](packages/kilo-docs/pages/getting-started/byok.md).

Sources:
[packages/kilo-docs/pages/ai-providers/index.md:8-16](), [packages/kilo-docs/pages/getting-started/byok.md:8-75](), [packages/kilo-docs/pages/ai-providers/openai-chatgpt-plus-pro.md:16-18]()

---

## Running Your First Session

After you [set up Kilo Code](/docs/getting-started/setup-authentication), you can run your first task.

### Interactive TUI

1.  Open a terminal in your project directory.
2.  Run `kilo` to start the interactive TUI [packages/kilo-docs/pages/getting-started/quickstart.md:59-61](). If it's your first time, run `kilo auth login` to authenticate [packages/kilo-docs/pages/getting-started/quickstart.md:63]().
3.  Type your request in natural language at the prompt, e.g., "Create a file named `hello.txt` containing 'Hello, world!'." [packages/kilo-docs/pages/getting-started/quickstart.md:68-72]().
4.  Press **Enter** to send [packages/kilo-docs/pages/getting-started/quickstart.md:74]().
5.  Review and approve actions as prompted. By default, most tools are auto-approved, but shell commands, external directory access, and sensitive file reads will prompt for confirmation [packages/kilo-docs/pages/getting-started/quickstart.md:77-78]().

### Headless Execution

For quick, non-interactive tasks, use `kilo run` [packages/kilo-docs/pages/getting-started/quickstart.md:88]():

```bash
kilo run "add error handling to src/api.ts"
```

Add `--auto` to auto-approve all permissions (use carefully) [packages/kilo-docs/pages/getting-started/quickstart.md:94]():

```bash
kilo run --auto "fix the failing tests in test/auth.test.ts"
```

Sources:
[packages/kilo-docs/pages/getting-started/quickstart.md:59-99]()

---

## Mapping Natural Language Space to Code Entities

### AI Model Routing Logic

```mermaid
graph LR
    subgraph "Natural Language (User Request)"
        FRONTIER["'Use best model'\n(Frontier Tier)"]
        EFFICIENT["'Save money'\n(Efficient Tier)"]
        FREE["'Free models'\n(Free Tier)"]
    end

    subgraph "Code Entities (System)"
        GATEWAY["Kilo Gateway\n(packages/kilo-gateway)"]
        AUTO_MDL["AutoModel Tier\n(kilo-auto/frontier)"]
        ROUTING["Routing Logic\n(packages/kilo-docs/pages/ai-providers/index.md)"]
        PROVIDER["Provider ID\n(e.g., 'openai', 'anthropic')"]
    end

    FRONTIER --> AUTO_MDL
    EFFICIENT --> AUTO_MDL
    FREE --> AUTO_MDL
    AUTO_MDL --> ROUTING
    ROUTING --> GATEWAY
    GATEWAY --> PROVIDER
```

Sources:
[packages/kilo-docs/pages/ai-providers/index.md:75-92]()

### Error Handling and Re-authentication

```mermaid
graph TD
    subgraph "Natural Language (User Experience)"
        ERR_401["'Unauthorized error'\n(Missing Token)"]
        ERR_403["'Forbidden error'\n(Subscription Expired)"]
        ERR_LIMIT["'Rate limit hit'\n(Too many requests)"]
    end

    subgraph "Code Entities (System Logic)"
        AUTH_LOGIN["kilo auth login\n(CLI Command)"]
        BYOK_PAGE["app.kilo.ai/byok\n(Web Console)"]
        PROVIDER_SETTINGS["VS Code/JetBrains\n(Provider Settings)"]
        SPEND_ALERTS["Spend Alerts\n(packages/kilo-docs/pages/getting-started/cost-controls-and-usage-safeguards.md:58-68)"]
    end

    ERR_401 --> AUTH_LOGIN
    ERR_403 --> BYOK_PAGE
    ERR_LIMIT --> SPEND_ALERTS
    AUTH_LOGIN --> PROVIDER_SETTINGS
```

Sources:
[packages/kilo-docs/pages/getting-started/setup-authentication.md:20-21](), [packages/kilo-docs/pages/ai-providers/openai-chatgpt-plus-pro.md:29-30](), [packages/kilo-docs/pages/getting-started/cost-controls-and-usage-safeguards.md:58-68]()

---

