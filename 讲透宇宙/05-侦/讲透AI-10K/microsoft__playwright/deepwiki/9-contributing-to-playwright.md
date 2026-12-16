<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 9 Contributing to Playwright · fetched 2026-11-19 -->

# Contributing to Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/html-reporter/playwright.config.ts](packages/html-reporter/playwright.config.ts)
- [packages/html-reporter/src/DEPS.list](packages/html-reporter/src/DEPS.list)
- [packages/html-reporter/src/headerView.story.tsx](packages/html-reporter/src/headerView.story.tsx)
- [packages/html-reporter/src/sampleReport.ts](packages/html-reporter/src/sampleReport.ts)
- [packages/html-reporter/src/testCaseView.story.tsx](packages/html-reporter/src/testCaseView.story.tsx)
- [packages/html-reporter/src/testFileView.spec.ts](packages/html-reporter/src/testFileView.spec.ts)
- [packages/html-reporter/src/testFileView.story.tsx](packages/html-reporter/src/testFileView.story.tsx)
- [packages/recorder/src/index.tsx](packages/recorder/src/index.tsx)
- [packages/trace-viewer/src/ui/consoleTab.css](packages/trace-viewer/src/ui/consoleTab.css)
- [packages/trace-viewer/src/ui/consoleTab.tsx](packages/trace-viewer/src/ui/consoleTab.tsx)
- [packages/web/playwright.config.ts](packages/web/playwright.config.ts)
- [packages/web/src/third_party/vscode/codicon.css](packages/web/src/third_party/vscode/codicon.css)
- [packages/web/src/third_party/vscode/codicon.ttf](packages/web/src/third_party/vscode/codicon.ttf)
- [tests/page/page-evaluate-callback.spec.ts](tests/page/page-evaluate-callback.spec.ts)
- [tests/page/page-evaluate.spec.ts](tests/page/page-evaluate.spec.ts)
- [tests/playwright-test/list-mode.spec.ts](tests/playwright-test/list-mode.spec.ts)
- [tests/playwright-test/snapshot-path-template.spec.ts](tests/playwright-test/snapshot-path-template.spec.ts)
- [tests/playwright-test/test-server.spec.ts](tests/playwright-test/test-server.spec.ts)
- [tests/playwright-test/ui-mode-test-output.spec.ts](tests/playwright-test/ui-mode-test-output.spec.ts)
- [tests/playwright-test/ui-mode-test-source.spec.ts](tests/playwright-test/ui-mode-test-source.spec.ts)
- [tsconfig.json](tsconfig.json)
- [utils/build/build.js](utils/build/build.js)
- [utils/check_deps.js](utils/check_deps.js)

</details>



This page provides a high-level guide for developers contributing to the Playwright codebase. It covers the essential workflows for extending the framework's capabilities, from adding public APIs to implementing developer tools and managing the build system.

Playwright is a monorepo containing multiple packages, including `playwright-core`, `playwright`, and `@playwright/test`. The development workflow often involves synchronized changes across documentation, protocol definitions, client and server implementations, and testing.

---

## Adding APIs and Protocol Changes

To add a new feature or modify an existing one in Playwright, contributors start by defining the public API and updating the internal communication protocol.

Playwright uses a Channel protocol architecture where client-side API objects (such as `Page`) communicate with server-side Dispatchers over a message protocol described in the `playwright.yml` specification ([packages/protocol/spec/playwright.yml:1-20]()). The common development steps include:

1. **Document the API**: Author or modify the API interfaces in Markdown files under `docs/src/api/`. These Markdown files serve as the authoritative API spec and drive code and docs generation.

2. **Define Protocol Messages**: Update the `playwright.yml` file to describe new protocol commands, events, and types. The `generate_channels.js` script processes this spec to generate TypeScript channel type definitions and runtime validators ([utils/generate_channels.js:141-163]()).

3. **Implement Client and Server**: Add the client-side channel owners that mirror the API objects and forward calls through channels, along with server-side Dispatchers that implement the command handling logic.

4. **Generate Types**: Run the auto-generation scripts to produce `types.d.ts` that define the public TypeScript API surface based on the docs ([utils/generate_types/index.js:80-121]()).

5. **Tests and DocLint**: Create tests verifying functionality and run doclint tools to validate the API documentation and protocol correctness.

For detailed, step-by-step instructions, see the child page [Adding APIs and Protocol Changes](#9.1).

### Diagram: API Definition Pipeline to Code Entities

```mermaid
graph TD
    DOC["docs/src/api/class-page.md"] -- "Parsed by" --> PARSER["ApiParser"]
    SPEC["playwright.yml"] -- "Processed by" --> GENC["generate_channels.js"]
    PARSER -- "Metadata" --> TYPES["TypesGenerator"]
    GENC -- "Generates" --> CHANS["channels.d.ts"]
    GENC -- "Generates" --> VAL["validator.ts"]
    TYPES -- "Produces" --> DT["playwright-core/types/types.d.ts"]
    
    subgraph "Natural Language & Spec Space"
    DOC
    SPEC
    end
    
    subgraph "Code Entity Space"
    PARSER["utils/doclint/api_parser.js"]
    TYPES["utils/generate_types/index.js"]
    GENC["utils/generate_channels.js"]
    VAL["packages/playwright-core/src/server/common/validator.ts"]
    end
```

---

## Adding MCP Tools and CLI Commands

Playwright's Model Context Protocol (MCP) server facilitates AI-driven browser automation agents and CLI tooling. Contributors can extend the MCP ecosystem by adding new tools or CLI commands.

- **MCP Tools**: Created via `defineTool` or `defineTabTool`, these tools implement structured browser automation capabilities exposed through strongly typed request and response schemas. They cover operations like element clicking, navigation, input simulation, and network mocking.

- **CLI Commands**: Declared using `declareCommand`, these provide user-facing command-line functionality that maps internally to MCP tools. Commands support argument parsing, categorization, and parameter conversion.

- **AI Agent Scaffolding**: Playwright supports advanced AI agents (e.g., Claude, Copilot) by generating agent skills and configurations from Markdown specifications (`SKILL.md` files). The `generateAgents.ts` script coordinates this generation process ([packages/playwright-core/src/server/debugger.ts:59-85]()).

See the dedicated page [Adding MCP Tools and CLI Commands](#9.2) for a comprehensive guide.

### Diagram: AI Agent Generation Flow

```mermaid
graph LR
    subgraph "Spec Space"
    MD["Agent .md Specs"]
    end
    
    subgraph "Generator Space"
    GEN["generateAgents.ts"]
    CLAUDE["ClaudeGenerator"]
    COPILOT["CopilotGenerator"]
    end
    
    MD -- "Parsed" --> GEN
    GEN -- "Invokes" --> CLAUDE
    GEN -- "Invokes" --> COPILOT
    
    CLAUDE -- "Writes" --> CLAUDE_SKILLS[".claude/skills/"]
```

---

## Build System and Tooling

Playwright’s monorepo uses a sophisticated build setup mixing `esbuild` and `Vite` for compiling TypeScript, bundling frontend assets, and generating code from protocol definitions and API docs.

Key components include:

- **build.js**: The main build orchestration script that runs concurrent build steps with watch mode support for incremental development ([utils/build/build.js:152-193]()).

- **Vite Configurations**: Used for frontend-focused packages like Trace Viewer and Recorder UI, supporting multiple entry points and complex outputs ([packages/trace-viewer/vite.config.ts:25-63]()).

- **Code Generation Tools**: Scripts such as `generate_channels.js` parse the protocol spec into channel typings and runtime validators, while `generate_types` produces TypeScript API declarations based on the documented API.

- **DocLint**: Validates the API docs for correctness and consistency, including browser version tags and contract annotations.

- **Dependency Enforcement**: The `check_deps.js` script ensures package dependencies are declared correctly, imports obey workspace boundaries, and no unauthorized usage occurs ([utils/check_deps.js:43-133]()).

A detailed overview is available in the child page [Build System and Tooling](#9.3).

### Build Workflow Summary Table

| Tool                 | Purpose                                          | Location                                        |
|----------------------|-------------------------------------------------|------------------------------------------------|
| build.js             | Coordinates concurrent builds & watch mode       | [utils/build/build.js:19-193]()                  |
| generate_channels.js | Parses `playwright.yml`, generates typings       | [utils/generate_channels.js:1-25]()              |
| generate_types       | Generates TypeScript API declaration files       | [utils/generate_types/index.js:80-121]()         |
| Vite Config          | Bundles frontend UI packages (trace-viewer, etc) | [packages/trace-viewer/vite.config.ts:25-63]()   |

---

## Test Suite Organization

The Playwright test suite is organized into subdirectories focusing on different components and platforms:

- **tests/page, tests/library**: Core API tests for pages and libraries.
- **tests/playwright-test**: Tests validating the Playwright test runner itself.
- **tests/mcp**: Tests for the MCP protocol server, CLI commands, and tools.
- **tests/installation, tests/electron, tests/android, tests/bidi, tests/webview, tests/image_tools**: Specialized tests for platform integrations and features.

Common fixtures and utilities reside in `tests/config`, providing a shared local HTTP server, snapshot expectation support, and testing helpers.

Tests can be run selectively or in groups, with support for snapshotting, parallelism, and sharding. For detailed test guidelines, see [Test Suite Organization](#9.4).

---

## Examples Directory

The `examples/` directory at the repository root offers runnable sample projects that demonstrate practical usage scenarios of Playwright APIs and integrations. Contributors are encouraged to refer to and augment these as they develop new features.

---

## Additional Contributor Resources

- The `.claude/skills/playwright-dev` directory contains local skills helpful for AI agent development and Playwright feature exploration.

- The Playwright CLI and MCP tools provide interactive and programmatic interfaces to exercise Playwright's core and extended capabilities.

- Running `playwright-cli install --skills` installs command skills enabling AI coding agents to operate Playwright commands ([docs/src/getting-started-cli.md:1-197]()).

---

# Summary Diagram: Contribution Workflow Landscape

```mermaid
graph LR
    API_DOC["API Docs (docs/src/api/)"]
    PROTOCOL["Protocol Spec (playwright.yml)"]
    CHANNELS_GEN["generate_channels.js"]
    TYPES_GEN["generate_types/index.js"]
    CLIENT_IMPL["Client ChannelOwners"]
    SERVER_IMPL["Server Dispatchers"]
    TESTS["Test Suites"]

    CLI_DEF["declareCommand (CLI commands)"]
    MCP_DEF["defineTool / defineTabTool (MCP tools)"]
    AI_SPEC["Agent .md Specs"]
    AGENT_GEN["generateAgents.ts"]
    CLAUDE_SKILLS[".claude/skills/"]

    BUILD_SYS["build.js, Vite configs"]
    DEP_CHECK["check_deps.js, doclint"]

    API_DOC --> TYPES_GEN
    PROTOCOL --> CHANNELS_GEN
    CHANNELS_GEN --> CLIENT_IMPL & SERVER_IMPL
    TYPES_GEN --> CLIENT_IMPL
    CLIENT_IMPL & SERVER_IMPL --> TESTS
    CLI_DEF & MCP_DEF --> TESTS
    AI_SPEC --> AGENT_GEN --> CLAUDE_SKILLS
    BUILD_SYS --> DEP_CHECK
```

---

For in-depth procedural instructions and guidance, please consult these child pages:

- [Adding APIs and Protocol Changes](#9.1)  
- [Adding MCP Tools and CLI Commands](#9.2)  
- [Build System and Tooling](#9.3)  
- [Test Suite Organization](#9.4)  

---

Sources:  
[utils/build/build.js:19-193](),  
[utils/generate_channels.js:141-163](),  
[utils/generate_types/index.js:80-121](),  
[packages/playwright-core/src/tools/cli-daemon/commands.ts:1-194](),  
[packages/playwright-core/src/server/debugger.ts:59-85](),  
[utils/check_deps.js:43-133](),  
[docs/src/getting-started-cli.md:1-197](),  
[packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md:1-214](),  
[packages/trace-viewer/vite.config.ts:25-63](),  
[utils/doclint/api_parser.js:29-64]()

---

