<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · extra page Playwright Pro and Testing Toolkits · fetched 2026-11-19 -->

# Playwright Pro and Testing Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c-level-advisor/executive-mentor/.claude-plugin/plugin.json](c-level-advisor/executive-mentor/.claude-plugin/plugin.json)
- [commands/a11y-audit.md](commands/a11y-audit.md)
- [engineering-team/a11y-audit/.claude-plugin/plugin.json](engineering-team/a11y-audit/.claude-plugin/plugin.json)
- [engineering-team/a11y-audit/README.md](engineering-team/a11y-audit/README.md)
- [engineering-team/google-workspace-cli/.claude-plugin/plugin.json](engineering-team/google-workspace-cli/.claude-plugin/plugin.json)
- [engineering-team/playwright-pro/.claude-plugin/plugin.json](engineering-team/playwright-pro/.claude-plugin/plugin.json)
- [engineering-team/playwright-pro/CLAUDE.md](engineering-team/playwright-pro/CLAUDE.md)
- [engineering-team/playwright-pro/README.md](engineering-team/playwright-pro/README.md)
- [engineering-team/playwright-pro/integrations/mcp-servers.example.json](engineering-team/playwright-pro/integrations/mcp-servers.example.json)
- [engineering-team/playwright-pro/skills/browserstack/SKILL.md](engineering-team/playwright-pro/skills/browserstack/SKILL.md)
- [engineering-team/playwright-pro/skills/migrate/SKILL.md](engineering-team/playwright-pro/skills/migrate/SKILL.md)
- [engineering-team/playwright-pro/skills/pw/SKILL.md](engineering-team/playwright-pro/skills/pw/SKILL.md)
- [engineering-team/playwright-pro/skills/testrail/SKILL.md](engineering-team/playwright-pro/skills/testrail/SKILL.md)
- [engineering-team/self-improving-agent/.claude-plugin/plugin.json](engineering-team/self-improving-agent/.claude-plugin/plugin.json)
- [engineering-team/self-improving-agent/skills/self-improving-agent/SKILL.md](engineering-team/self-improving-agent/skills/self-improving-agent/SKILL.md)
- [engineering-team/snowflake-development/.claude-plugin/plugin.json](engineering-team/snowflake-development/.claude-plugin/plugin.json)
- [engineering/agenthub/.claude-plugin/plugin.json](engineering/agenthub/.claude-plugin/plugin.json)
- [engineering/autoresearch-agent/.claude-plugin/plugin.json](engineering/autoresearch-agent/.claude-plugin/plugin.json)
- [engineering/docker-development/.claude-plugin/plugin.json](engineering/docker-development/.claude-plugin/plugin.json)
- [engineering/helm-chart-builder/.claude-plugin/plugin.json](engineering/helm-chart-builder/.claude-plugin/plugin.json)
- [product-team/research-summarizer/.claude-plugin/plugin.json](product-team/research-summarizer/.claude-plugin/plugin.json)

</details>



This page documents the `playwright-pro` plugin (`pw`), its underlying testing skills, specialized test agents, 55 production-ready test templates, manual MCP server integrations (TestRail and BrowserStack), and the validation flows associated with test-driven development (`tdd-guide`) and test execution (`skill-tester`).

---

## 1. Plugin Architecture and Manifest (`playwright-pro`)

The `playwright-pro` plugin is structured as a self-contained domain module inside the repository, exposing production-grade end-to-end testing capabilities for AI coding agents. The plugin manifest (`plugin.json`) defines its entry points, versioning (`2.9.0`), and skill directories [engineering-team/playwright-pro/.claude-plugin/plugin.json:1-15]().

The following diagram bridges natural language prompt inputs and slash commands to the underlying code entities and skill packages within the repository.

```mermaid
graph TD
    UserCommand["User Slash Command (/pw:generate /pw:fix /pw:testrail)"] --> SkillRouter["Plugin Skill Router (skills/pw/SKILL.md)"]
    SkillRouter --> CoreGen["Test Generator (skills/pw/SKILL.md)"]
    SkillRouter --> TestRailMod["TestRail Sync (skills/testrail/SKILL.md)"]
    SkillRouter --> BrowserStackMod["Cloud Grid (skills/browserstack/SKILL.md)"]
    
    SubagentLaunch["Agent Orchestration"] --> TestArchitect["test-architect Agent"]
    SubagentLaunch --> TestDebugger["test-debugger Agent"]
    SubagentLaunch --> MigrationPlanner["migration-planner Agent"]

    CoreGen --> TemplateLibrary["Templates (templates/README.md)"]
    TestRailMod --> TestRailMCP["MCP Server (integrations/testrail-mcp)"]
    BrowserStackMod --> BrowserStackMCP["MCP Server (integrations/browserstack-mcp)"]

    classDef default stroke:#000,fill:#fff;
```

Sources: `engineering-team/playwright-pro/.claude-plugin/plugin.json:1-15`, `engineering-team/playwright-pro/README.md:1-51`, `engineering-team/playwright-pro/skills/pw/SKILL.md:1-25`

---

## 2. Core Testing Skills and Command Set

The plugin exposes 9 specialized slash commands that translate user requirements into robust, self-healing Playwright test suites [engineering-team/playwright-pro/README.md:17-30](). 

### Available Commands

| Command | Target Action | Implementation Reference |
|---|---|---|
| `/pw:pw-init` | Scaffolds Playwright configuration, CI pipelines, and initial tests | `engineering-team/playwright-pro/README.md:21` |
| `/pw:generate <spec>` | Generates tests from user stories, URLs, or component names | `engineering-team/playwright-pro/README.md:22` |
| `/pw:pw-review` | Scans existing tests for anti-patterns and coverage deficiencies | `engineering-team/playwright-pro/README.md:23` |
| `/pw:fix <test>` | Diagnoses and resolves flaky or failing test executions | `engineering-team/playwright-pro/README.md:24` |
| `/pw:migrate` | Converts legacy Cypress or Selenium suites to Playwright | `engineering-team/playwright-pro/README.md:25` |
| `/pw:coverage` | Evaluates tested paths against application specifications | `engineering-team/playwright-pro/README.md:26` |
| `/pw:testrail` | Synchronizes test cases, runs, and results with TestRail | `engineering-team/playwright-pro/README.md:27` |
| `/pw:browserstack` | Dispatches execution across the BrowserStack cloud grid | `engineering-team/playwright-pro/README.md:28` |
| `/pw:report` | Formats custom test metrics and coverage summaries | `engineering-team/playwright-pro/README.md:29` |

### Golden Rules and Locator Priority

To maintain deterministic execution, all generated code adheres strictly to 10 golden rules enforced by the plugin context [engineering-team/playwright-pro/CLAUDE.md:5-17]():
1. **`getByRole()` over CSS/XPath** — Prioritizes user-facing accessibility semantics.
2. **Zero `page.waitForTimeout()`** — Enforces web-first assertions (`expect(locator).toBeVisible()`).
3. **Web-first assertions** — Utilizes auto-retrying `expect(locator)` matchers.
4. **Test isolation** — Prohibits shared state and execution-order coupling.
5. **Configuration-driven URLs** — Mandates `baseURL` usage in `playwright.config.ts`.

Sources: `engineering-team/playwright-pro/README.md:17-30`, `engineering-team/playwright-pro/CLAUDE.md:1-31`, `engineering-team/playwright-pro/skills/pw/SKILL.md:10-25`

---

## 3. Specialized Test Agents and Templates

Playwright Pro bundles specialized subagents and 55 pre-configured parameterizable test templates covering diverse domain requirements [engineering-team/playwright-pro/README.md:46-69]().

### Specialized Agents
* **`test-architect`**: Formulates end-to-end test strategies, fixture hierarchies, and directory layouts for complex applications [engineering-team/playwright-pro/README.md:48]().
* **`test-debugger`**: Systematic diagnostic agent analyzing traces, screenshots, and network failures using a structured taxonomy [engineering-team/playwright-pro/README.md:49]().
* **`migration-planner`**: Constructs file-by-file conversion matrices when porting legacy test frameworks to Playwright [engineering-team/playwright-pro/README.md:50]().

### Template Distribution
The 55 bundled templates span authentication (8), CRUD operations (6), checkout flows (6), search parameters (5), forms (6), dashboards (5), settings (4), onboarding (4), notifications (3), API verification (5), and accessibility audits (3) [engineering-team/playwright-pro/README.md:56-69]().

Sources: `engineering-team/playwright-pro/README.md:46-69`, `engineering-team/playwright-pro/skills/pw/SKILL.md:89-95`

---

## 4. MCP Integrations and Manual Registration

Optional integrations with TestRail and BrowserStack rely on Model Context Protocol (MCP) servers. Due to repository policies regarding vendored dependencies (`node_modules`), these servers are **not auto-registered** in the default plugin configuration (Issue #978) [engineering-team/playwright-pro/README.md:81-90]().

The integration and data synchronization workflow is mapped below:

```mermaid
graph TD
    LocalTestExec["Playwright Test Execution (npx playwright test)"] --> JSONReport["Output Report (test-results.json)"]
    JSONReport --> CLICommand["Command Router (/pw:testrail or /pw:browserstack)"]
    
    CLICommand --> ManualMCPConfig["User MCP Config (.mcp.json)"]
    ManualMCPConfig --> TestRailServer["Node Process (integrations/testrail-mcp/src/index.ts)"]
    ManualMCPConfig --> BrowserStackServer["Node Process (integrations/browserstack-mcp/src/index.ts)"]

    TestRailServer --> TestRailAPI["TestRail Cloud API"]
    BrowserStackServer --> BrowserStackCloud["BrowserStack CDP Endpoint"]

    classDef default stroke:#000,fill:#fff;
```

### Manual Setup Instructions
1. Navigate to the integration directory: `cd integrations/testrail-mcp` or `cd integrations/browserstack-mcp` [engineering-team/playwright-pro/README.md:86-88]().
2. Install dependencies locally: `npm install` [engineering-team/playwright-pro/README.md:88]().
3. Register the server in your project or user MCP configuration using `integrations/mcp-servers.example.json` as a reference template [engineering-team/playwright-pro/integrations/mcp-servers.example.json:1-27]().
4. Configure required environment variables (`TESTRAIL_URL`, `TESTRAIL_USER`, `TESTRAIL_API_KEY` or `BROWSERSTACK_USERNAME`, `BROWSERSTACK_ACCESS_KEY`) [engineering-team/playwright-pro/README.md:96-108]().

Sources: `engineering-team/playwright-pro/README.md:81-111`, `engineering-team/playwright-pro/skills/testrail/SKILL.md:13-30`, `engineering-team/playwright-pro/skills/browserstack/SKILL.md:13-29`, `engineering-team/playwright-pro/integrations/mcp-servers.example.json:1-27`

---

## 5. Validation Flows and Quality Gates

The plugin integrates tightly with validation and review loops to ensure code quality before commits are finalized [engineering-team/playwright-pro/skills/pw/SKILL.md:37-41]().

### Validation Checkpoints
* **Post-Generation Review**: Following `/pw:generate`, agents execute `/pw:pw-review` to inspect tests for locator anti-patterns, missing assertions, and isolation breaches [engineering-team/playwright-pro/skills/pw/SKILL.md:38]().
* **Regression Verification**: Following `/pw:fix`, test suites are re-run locally (`npx playwright test`) to confirm that regression boundaries are respected [engineering-team/playwright-pro/skills/pw/SKILL.md:39]().
* **Migration Coverage Parity**: Following `/pw:migrate`, `/pw:coverage` validates that all test cases mapped from legacy suites have functional equivalents in the generated Playwright code [engineering-team/playwright-pro/skills/pw/SKILL.md:40]().

Sources: `engineering-team/playwright-pro/skills/pw/SKILL.md:37-41`, `engineering-team/playwright-pro/CLAUDE.md:35-64`

---

