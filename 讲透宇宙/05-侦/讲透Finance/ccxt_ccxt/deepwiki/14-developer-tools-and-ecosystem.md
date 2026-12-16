<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 14 Developer Tools and Ecosystem · fetched 2026-11-12 -->

# Developer Tools and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



The CCXT ecosystem extends beyond the core library to provide a comprehensive suite of tools for development, debugging, real-time monitoring, and AI-assisted trading. This ecosystem includes a powerful Command Line Interface (CLI), an interactive web-based Playground, a Model Context Protocol (MCP) server for LLMs, and an extensive library of cross-language code examples.

## Ecosystem Overview

The following diagram illustrates how the various supplementary tools and agent skills interact with the core CCXT library and the developer workflow.

### Developer Tool Interaction Map
```mermaid
graph TD
    subgraph "Natural Language & AI Space"
        MCP["CCXT MCP Server"]
        SKILLS[".agents/ & .claude/ Skills"]
        ASKAI["Ask-AI (docs.ccxt.com)"]
    end

    subgraph "Developer Interface"
        CLI["CCXT CLI"]
        PG["CCXT Playground"]
        DOCS["Documentation Site"]
        EX["examples/ Library"]
    end

    subgraph "Code Entity Space (Core)"
        EXCH["BaseExchange Class"]
        Unified["Unified API Methods"]
        Pro["CCXT Pro (WS)"]
    end

    MCP -->|Exposes Tools| Unified
    SKILLS -->|Context for| Unified
    CLI -->|Calls| Unified
    PG -->|Executes| EXCH
    EX -->|Implements| EXCH
    DOCS -->|References| EXCH
    Pro -.->|Extended by| CLI
```
Sources: [wiki/Manual.md:9-44](), [wiki/ccxt.pro.manual.md:15-55](), [js/src/base/Exchange.js:58-61]()

---

## CCXT CLI
The CCXT CLI is a command-line utility that provides instant access to exchange data without writing code. It supports both public and private API calls across all 100+ supported exchanges.

*   **Capabilities**: Fetching tickers, order books, OHLCV data (with terminal charts), and account balances.
*   **Authentication**: Supports loading API keys from environment variables or configuration files for private operations.
*   **Explain Command**: A unique feature that provides technical metadata about exchange methods and their requirements directly in the terminal.

For details, see [CCXT CLI](#14.1).

---

## CCXT Playground
The [CCXT Playground](https://docs.ccxt.com/playground) is an online multi-language IDE designed for rapid prototyping and testing of trading logic.

*   **Sandboxing**: Code is executed in a secure environment with an egress allowlist to prevent unauthorized data exfiltration.
*   **IntelliSense**: Powered by the Monaco editor, providing full autocomplete for CCXT classes and methods.
*   **Multi-Language**: Allows switching between JavaScript, Python, PHP, C#, Go, and Java implementations.

For details, see [CCXT Playground](#14.2).
Sources: [docs/playground/README.md:1-10](), [docs/playground/lib/languages.ts:1-20]()

---

## Documentation Website
The official documentation at [docs.ccxt.com](https://docs.ccxt.com) serves as the central knowledge hub for the project.

*   **Generation Pipeline**: The site is built using Fumadocs/Next.js, with content automatically synchronized from the `wiki/*.md` files in the main repository.
*   **Ask-AI**: An integrated AI assistant trained on the CCXT codebase and documentation to answer technical integration questions.

For details, see [Documentation Website](#14.3).

---

## Code Examples Library
The `examples/` directory in the CCXT repository contains hundreds of production-ready scripts across all supported languages.

### Language Distribution
| Language | Directory | Key Focus |
| :--- | :--- | :--- |
| **JS / TS** | `examples/js/`, `examples/ts/` | Web integrations, Node.js scripts |
| **Python** | `examples/py/` | Data science, async bot logic |
| **PHP** | `examples/php/` | Server-side web hooks |
| **C# / Go / Java** | `examples/` | High-performance enterprise integrations |

For details, see [Code Examples Library](#14.4).
Sources: [README.md:5-25](), [js/ccxt.d.ts:9-111]()

---

## CCXT MCP Server
The `ccxt-mcp` server implements the Model Context Protocol, allowing LLMs (like Claude or ChatGPT) to interact directly with cryptocurrency exchanges.

*   **Security**: API keys remain local to the user's machine.
*   **Capability Tiers**: Fine-grained control over whether the AI can only read data or also execute trades.
*   **Tool Categories**: Provides tools for market data, account balances, and order management.

For details, see [CCXT MCP Server](#14.5).

---

## Agent Skills and Claude Integration
CCXT provides specialized "skills" located in `.agents/` and `.claude/` directories to enhance AI agent performance.

*   **Language Skills**: Dedicated context for `ccxt-python`, `ccxt-typescript`, etc., helping LLMs write idiomatic code for each language.
*   **Specialized Agents**: Includes skills for specific tasks like adding new exchanges or managing Binance-specific agentic wallets.

For details, see [Agent Skills and Claude Integration](#14.6).

---

### Core Entity Mapping
The following diagram bridges natural language trading concepts to the specific code entities used by the tools and agents.

```mermaid
classDiagram
    class UnifiedAPI {
        <<Interface>>
        +fetchTicker(symbol)
        +fetchOrderBook(symbol)
        +createOrder(symbol, type, side, amount)
        +fetchBalance()
    }
    class BaseExchange {
        +apiKey
        +secret
        +throttler
        +markets
        +describe()
    }
    class MCPServer {
        +listTools()
        +callTool(name, args)
    }
    MCPServer ..> UnifiedAPI : Invokes
    UnifiedAPI --|> BaseExchange : Implemented in
```
Sources: [js/src/base/Exchange.js:58-131](), [wiki/Manual.md:15-37]()

---

