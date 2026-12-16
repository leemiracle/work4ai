<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 6 Developer Interfaces and Integration Patterns · fetched 2026-11-13 -->

# Developer Interfaces and Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [apps/site/docs/en/faq.md](apps/site/docs/en/faq.md)
- [apps/site/docs/en/integrate-with-any-interface.mdx](apps/site/docs/en/integrate-with-any-interface.mdx)
- [apps/site/docs/en/integrate-with-playwright.mdx](apps/site/docs/en/integrate-with-playwright.mdx)
- [apps/site/docs/en/integrate-with-puppeteer.mdx](apps/site/docs/en/integrate-with-puppeteer.mdx)
- [apps/site/docs/en/yaml-script-runner.mdx](apps/site/docs/en/yaml-script-runner.mdx)
- [apps/site/docs/zh/faq.md](apps/site/docs/zh/faq.md)
- [apps/site/docs/zh/integrate-with-any-interface.mdx](apps/site/docs/zh/integrate-with-any-interface.mdx)
- [apps/site/docs/zh/integrate-with-playwright.mdx](apps/site/docs/zh/integrate-with-playwright.mdx)
- [apps/site/docs/zh/integrate-with-puppeteer.mdx](apps/site/docs/zh/integrate-with-puppeteer.mdx)
- [apps/site/docs/zh/yaml-script-runner.mdx](apps/site/docs/zh/yaml-script-runner.mdx)
- [packages/cli/src/cli-utils.ts](packages/cli/src/cli-utils.ts)
- [packages/cli/src/config-factory.ts](packages/cli/src/config-factory.ts)
- [packages/cli/src/execution-summary.ts](packages/cli/src/execution-summary.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/yaml-batch-executor.ts](packages/cli/src/yaml-batch-executor.ts)
- [packages/cli/tests/unit-test/cli-utils.test.ts](packages/cli/tests/unit-test/cli-utils.test.ts)
- [packages/cli/tests/unit-test/config-factory.test.ts](packages/cli/tests/unit-test/config-factory.test.ts)
- [packages/cli/tests/unit-test/execution-summary.test.ts](packages/cli/tests/unit-test/execution-summary.test.ts)
- [packages/web-integration/src/playwright/ai-fixture.ts](packages/web-integration/src/playwright/ai-fixture.ts)

</details>



This page documents the various ways developers can integrate Midscene into their applications and workflows. It covers the package structure, entry points, and architectural patterns that enable different integration styles—from direct SDK usage to test framework fixtures, CLI tools, and AI assistant integrations via MCP servers.

For detailed API method signatures and parameters, see [Core Agent API Methods](#6.1). For platform-specific implementations, see [Platform Integrations](#5).

## Integration Patterns Overview

Midscene supports five primary integration patterns, each designed for different use cases and developer workflows:

1.  **Direct SDK Integration**: Import agent classes like `PlaywrightAgent` [packages/web-integration/src/playwright/index.ts:3-3]() or `PuppeteerAgent` [packages/web-integration/src/puppeteer/index.ts:12]() directly into your code and call automation methods programmatically. This approach gives full control over lifecycle and interactions, suitable for custom automation scripts and applications.
2.  **Test Framework Integration**: Use framework-specific fixtures, such as `PlaywrightAiFixture` [packages/web-integration/src/playwright/ai-fixture.ts:77-77](), that manage agent lifecycle, network synchronization, and report annotation within test suites. This enables AI-driven UI assertions and actions integrated into existing end-to-end tests.
3.  **YAML Script Execution**: Define automation workflows declaratively in YAML files, then execute them via CLI tools or the `ScriptPlayer`. This supports easy-to-write cross-platform automation without deep programming.
4.  **CLI Orchestration**: Command-line tools (`@midscene/cli`) manage running scripts and workflows on various platforms (web, Android, iOS), offering features like concurrency control [packages/cli/src/cli-utils.ts:64-67]() and environment-aware script interpolation.
5.  **MCP Server Integration**: Expose Midscene capabilities via Model Context Protocol (MCP) servers, enabling AI assistants (like Claude) to interact with real device interfaces using Midscene Skills [apps/site/docs/en/integrate-with-any-interface.mdx:194-197]().

### Natural Language Intent to Code Entity Mapping

This diagram bridges high-level developer intentions to specific codebase entities and packages that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Developer Intent]"
        IntentSDK["\"Write custom Node.js automation script using SDK\""]
        IntentTest["\"Add AI assertions to Playwright tests\""]
        IntentYAML["\"Define and run cross-platform YAML UI flows\""]
        IntentMCP["\"Enable Claude to control Android phone interface\""]
    end

    subgraph "CodeEntitySpace [Code Entities]"
        AgentClass["PuppeteerAgent / PlaywrightAgent<br/> (packages/web-integration/src/puppeteer/index.ts)"]
        Fixture["PlaywrightAiFixture<br/> (packages/web-integration/src/playwright/ai-fixture.ts)"]
        YAMLPlayer["runFrameworkTestConfig<br/> (packages/cli/src/framework.ts)"]
        MCPServer["runSkillCLI / runToolsCLI<br/> (packages/cli/src/index.ts)"]
    end

    IntentSDK --> AgentClass
    IntentTest --> Fixture
    IntentYAML --> YAMLPlayer
    IntentMCP --> MCPServer
```

**Sources:** [packages/web-integration/src/playwright/ai-fixture.ts:77-85](), [packages/cli/src/index.ts:15-29](), [apps/site/docs/en/integrate-with-playwright.mdx:33-53]()

## Package Structure and Exports

Midscene organizes platform-specific entry points in dedicated packages that wrap the core automation engine.

| Export Symbol / Package | Source File | Purpose |
| :--- | :--- | :--- |
| `PlaywrightAgent` | [packages/web-integration/src/playwright/index.ts:3-3]() | Agent implementation for Playwright |
| `PuppeteerAgent` | [packages/web-integration/src/puppeteer/index.ts:12]() | Agent implementation for Puppeteer |
| `PlaywrightAiFixture` | [packages/web-integration/src/playwright/ai-fixture.ts:77-77]() | Playwright testing integration fixture |
| `runSkillCLI` | [apps/site/docs/zh/integrate-with-any-interface.mdx:202-202]() | CLI entry for MCP/Skill integration |
| `parseProcessArgs` | [packages/cli/src/cli-utils.ts:25-25]() | CLI argument parser for YAML execution |

**Sources:** [apps/site/docs/en/integrate-with-playwright.mdx:33-53](), [packages/web-integration/src/playwright/ai-fixture.ts:77-85](), [packages/cli/src/cli-utils.ts:25-146]()

## Direct SDK Integration

Direct SDK integration involves importing Midscene agent classes and interfacing directly with the automation API.

### Agent Constructor and Options

Platform agents share a consistent constructor API pattern. For example, `PlaywrightAiFixture` accepts options like `forceSameTabNavigation` [packages/web-integration/src/playwright/ai-fixture.ts:79-85](). Developers can also provide `customActions` via `defineAction` to extend the agent's action space with domain-specific logic [apps/site/docs/zh/integrate-with-puppeteer.mdx:189-206]().

Common options include:
*   `cache`: Strategy (read-only, read-write, write-only) and ID for AI response caching [packages/web-integration/src/playwright/ai-fixture.ts:58-62]().
*   `autoFollowNewPage`: Whether the agent should automatically switch focus to new tabs [packages/web-integration/src/playwright/ai-fixture.ts:73-73]().
*   `replanningCycleLimit`: Upper bound for AI planning retries [apps/site/docs/en/integrate-with-playwright.mdx:175-175]().

For the full API-level details, refer to [Core Agent API Methods](#6.1).

**Sources:** [apps/site/docs/en/integrate-with-playwright.mdx:33-53](), [apps/site/docs/zh/integrate-with-puppeteer.mdx:189-213](), [packages/web-integration/src/playwright/ai-fixture.ts:77-85]()

## Test Framework Integration

Midscene provides deep integration with test runners, managing agent lifecycles and attaching visual evidence to test reports.

### Playwright AiFixture

The `PlaywrightAiFixture` [packages/web-integration/src/playwright/ai-fixture.ts:77-77]():
*   **Lifecycle Management**: Automatically creates or reuses agents per `page` instance using `createOrReuseAgentForPage` [packages/web-integration/src/playwright/ai-fixture.ts:136-140]().
*   **Reporting**: Annotates Playwright tests with `MIDSCENE_DUMP_ANNOTATION`, linking to the generated HTML reports [packages/web-integration/src/playwright/ai-fixture.ts:50-50](), [packages/web-integration/src/playwright/ai-fixture.ts:108-119]().
*   **Context Isolation**: Uses `pageAgentMap` to ensure agents are correctly scoped and destroyed when a page closes [packages/web-integration/src/playwright/ai-fixture.ts:96-96](), [packages/web-integration/src/playwright/ai-fixture.ts:193-200]().

For more details, see [Playwright Integration](#6.2) and [Puppeteer Integration](#6.3).

**Sources:** [packages/web-integration/src/playwright/ai-fixture.ts:77-204](), [apps/site/docs/en/integrate-with-playwright.mdx:163-180]()

## CLI and YAML Execution

The CLI enables declarative automation where workflows are defined in `.yaml` files, allowing cross-platform automation via a unified interface.

### CLI Configuration and Orchestration

The `@midscene/cli` package provides the main entry point for YAML execution [packages/cli/src/index.ts:11-13](). It handles:
*   **Argument Parsing**: `parseProcessArgs` handles complex flags like `--concurrent`, `--retry`, and platform-specific nested options (e.g., `--web.userAgent`) [packages/cli/src/cli-utils.ts:44-108]().
*   **File Matching**: `matchYamlFiles` resolves glob patterns to locate script files [packages/cli/src/cli-utils.ts:149-157]().
*   **Execution**: `runFrameworkTestConfig` orchestrates the batch execution of YAML scripts [packages/cli/src/index.ts:104-104]().

```mermaid
graph TD
  YAML[".yaml Script File"]
  CLI["@midscene/cli (packages/cli/src/index.ts)"]
  Parser["parseProcessArgs (packages/cli/src/cli-utils.ts)"]
  Framework["runFrameworkTestConfig (packages/cli/src/framework.ts)"]
  Agent["Platform Agent (Playwright/Android/iOS)"]

  YAML --> CLI
  CLI --> Parser
  Parser --> Framework
  Framework --> Agent
```

For details, see [CLI Tool and YAML Execution](#6.4).

**Sources:** [packages/cli/src/index.ts:38-104](), [packages/cli/src/cli-utils.ts:25-172](), [apps/site/docs/en/integrate-with-any-interface.mdx:253-262]()

## Model Context Protocol (MCP) Integration

Midscene supports the Model Context Protocol, allowing AI assistants to use Midscene as a toolset.

### Midscene Skills

Integration is handled through `runSkillCLI` [apps/site/docs/zh/integrate-with-any-interface.mdx:202-202](), which allows developers to wrap a custom `AbstractInterface` implementation and expose it as a CLI tool. This enables AI coding assistants like Claude to drive custom interfaces (IoT, internal apps) using natural language commands [apps/site/docs/en/integrate-with-any-interface.mdx:196-197]().

For more details, see [Model Context Protocol (MCP) Integration](#6.5).

**Sources:** [apps/site/docs/zh/integrate-with-any-interface.mdx:194-209](), [packages/cli/src/index.ts:15-29]()

## Workflow Engine and @midscene/test

The `@midscene/test` package introduces a more advanced workflow engine for defining complex test cases. Unlike the simpler YAML script runner, this engine provides a structured approach to test automation with lifecycle hooks and custom node definitions.

### Workflow Engine Architecture

The workflow engine uses a YAML-based format for test cases, allowing developers to define `beforeAll`, `afterAll`, `beforeEach`, and `afterEach` hooks, similar to traditional testing frameworks. It also supports a `defineNode` API for creating custom, reusable workflow steps. The `midscene-test` CLI binary is used to execute these workflows.

```mermaid
graph TD
    TestYAML["Test Case YAML<br/>(with lifecycle hooks)"]
    DefineNodeAPI["defineNode API<br/>(Custom Workflow Steps)"]
    WorkflowEngine["@midscene/test Workflow Engine"]
    MidsceneTestCLI["midscene-test CLI Binary"]
    Agent["Midscene Agent"]

    TestYAML --> WorkflowEngine
    DefineNodeAPI --> WorkflowEngine
    WorkflowEngine --> MidsceneTestCLI
    MidsceneTestCLI --> Agent
```

This approach offers greater flexibility and control for managing complex test scenarios compared to the basic YAML script runner.

For more details, see [Workflow Engine and @midscene/test](#6.6).

**Sources:** [apps/site/docs/zh/yaml-script-runner.mdx:3-8]()

## Integration Patterns Summary

| Pattern | Best For | Primary Entry Point |
| :--- | :--- | :--- |
| **SDK** | Custom automation apps, data scraping | `PlaywrightAgent` / `PuppeteerAgent` |
| **Test Framework** | E2E testing, UI regression | `PlaywrightAiFixture` |
| **YAML Scripts** | Declarative, no-code automation | `@midscene/cli` / `runFrameworkTestConfig` |
| **MCP Server** | AI assistants (Claude, Cline) | `runSkillCLI` / `runToolsCLI` |
| **Workflow Engine** | Complex test cases, structured automation | `@midscene/test` / `midscene-test` CLI |

---

**Sources:**
[packages/web-integration/src/playwright/ai-fixture.ts:1-204](),
[packages/cli/src/index.ts:1-118](),
[packages/cli/src/cli-utils.ts:1-172](),
[apps/site/docs/en/integrate-with-playwright.mdx:5-25](),
[apps/site/docs/zh/integrate-with-any-interface.mdx:1-209](),
[apps/site/docs/zh/yaml-script-runner.mdx:3-8]()

---

