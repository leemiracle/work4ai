<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 10 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/site/public/docs/assets/anomaly-w9.pdf](services/site/public/docs/assets/anomaly-w9.pdf)
- [services/site/src/component/go-models.ts](services/site/src/component/go-models.ts)
- [services/site/src/docs/content/console/billing.mdx](services/site/src/docs/content/console/billing.mdx)
- [services/site/src/docs/content/console/go.mdx](services/site/src/docs/content/console/go.mdx)
- [services/site/src/docs/content/console/models.mdx](services/site/src/docs/content/console/models.mdx)
- [services/site/src/docs/content/network.mdx](services/site/src/docs/content/network.mdx)

</details>



This page provides a high-level quick reference overview of OpenCode's provider integrations, model catalogs, pricing tiers, and configuration architecture. It serves as a parent page linking to detailed child pages that contain comprehensive technical specifications about each topic.

OpenCode integrates an extensive array of AI model providers, custom inference gateways (such as OpenCode Console and Go plans), and a structured configuration schema [services/site/src/docs/content/console/models.mdx:1-10](). This page connects these reference areas to help users and developers understand system integration points and configuration boundaries.

For in-depth technical details and full specifications, see the child pages:
- [Providers & Models Reference](#10.1) — Supported LLM providers, authentication methods including OAuth and API keys, model selection, filtering mechanisms, and provider-specific configuration guidance.
- [Configuration Schema Reference](#10.2) — Complete schema and precedence rules for OpenCode configuration files including agents, providers, plugins, tools, permissions, keybinds, network/proxy rules, and configuration loading.

---

## 10.1 Providers & Models Reference

OpenCode supports over 75 LLM providers out of the box via the `packages/ai` protocol abstraction and integration with `models.dev` [services/site/src/docs/content/console/models.mdx:1-10](). Credentials such as API keys or OAuth tokens are managed locally or through the `/connect` command [services/site/src/docs/content/console/models.mdx:12-25]().

In addition to standard third-party providers, OpenCode supports specialized inference products:
- **OpenCode Console**: Pay-as-you-go curated coding models with dedicated endpoints like `https://opencode.ai/inference/openai/v1/responses` [services/site/src/docs/content/console/models.mdx:29-41]().
- **OpenCode Go / Go Plus / Go Teams**: Subscription-based reliable access to open coding models with defined rate limits and session header tracking (`x-opencode-session`) [services/site/src/docs/content/console/go.mdx:1-118]().

Providers are configured via `opencode.json` configuration files, allowing base URL overrides, custom TLS certificates, and model whitelisting/blacklisting [services/site/src/docs/content/network.mdx:95-125]().

For full credentials management, configuration options, provider-specific hints, and model catalogs, see [Providers & Models Reference](#10.1).

Diagram: Provider and Model Resolution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ProviderAuth[""Provider Authentication & Connect""]
        ConsoleInference[""Console & Go Inference Tiers""]
    end

    subgraph "CodeEntitySpace"
        ConnectCommand["ConnectCLICommand [services/site/src/docs/content/console/models.mdx:14-25]()"]
        GoModelRegistry["GoModelRegistry [services/site/src/component/go-models.ts:14-105]()"]
        ProviderConfig["opencode.json Providers [services/site/src/docs/content/network.mdx:100-116]()"]
    end

    ProviderAuth --> ConnectCommand
    ConsoleInference --> GoModelRegistry
    ConsoleInference --> ProviderConfig
```
Sources:
- services/site/src/docs/content/console/models.mdx
- services/site/src/docs/content/console/go.mdx
- services/site/src/component/go-models.ts
- services/site/src/docs/content/network.mdx

---

## 10.2 Configuration Schema Reference

OpenCode uses a layered configuration system built around the `opencode.json` schema and environment-based service overrides [services/site/src/docs/content/network.mdx:20-30](). Configuration sources include global user directories, project-local files, environment variables (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`, `NODE_EXTRA_CA_CERTS`), and remote well-known endpoints [services/site/src/docs/content/network.mdx:1-74]().

Network settings, proxy configurations, mutual TLS client certificates (`settings.tls`), and enterprise security requirements (such as handling corporate SSL inspection proxies) are fully configurable at the provider and system level [services/site/src/docs/content/network.mdx:58-125]().

Diagram: Configuration and Network Resolution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ProxyAndNetwork[""Proxy & Certificate Setup""]
        SchemaCustomization[""Schema & Provider Config""]
    end

    subgraph "CodeEntitySpace"
        NetworkEnvVars["EnvironmentVariables [services/site/src/docs/content/network.mdx:9-12]()"]
        TLSSettings["ProviderTLSSettings [services/site/src/docs/content/network.mdx:100-116]()"]
        ServiceEnvCLI["ServiceEnvCLI [services/site/src/docs/content/network.mdx:25-30]()"]
    end

    ProxyAndNetwork --> NetworkEnvVars
    ProxyAndNetwork --> TLSSettings
    ProxyAndNetwork --> ServiceEnvCLI
```
Sources:
- services/site/src/docs/content/network.mdx

For exhaustive schema definitions covering agents, providers, plugins, tools, permissions, keybinds, network settings, and migration strategies from v1 config, see [Configuration Schema Reference](#10.2).

Sources:
- services/site/src/docs/content/network.mdx

---

