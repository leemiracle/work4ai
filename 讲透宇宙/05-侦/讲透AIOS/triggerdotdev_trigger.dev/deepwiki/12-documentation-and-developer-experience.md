<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 12 Documentation and Developer Experience · fetched 2026-11-16 -->

# Documentation and Developer Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ai-chat/actions.mdx](docs/ai-chat/actions.mdx)
- [docs/ai-chat/anatomy.mdx](docs/ai-chat/anatomy.mdx)
- [docs/ai-chat/error-handling.mdx](docs/ai-chat/error-handling.mdx)
- [docs/ai-chat/how-it-works.mdx](docs/ai-chat/how-it-works.mdx)
- [docs/ai-chat/mcp.mdx](docs/ai-chat/mcp.mdx)
- [docs/ai-chat/patterns/branching-conversations.mdx](docs/ai-chat/patterns/branching-conversations.mdx)
- [docs/ai-chat/patterns/human-in-the-loop.mdx](docs/ai-chat/patterns/human-in-the-loop.mdx)
- [docs/ai-chat/patterns/oom-resilience.mdx](docs/ai-chat/patterns/oom-resilience.mdx)
- [docs/ai-chat/patterns/skills.mdx](docs/ai-chat/patterns/skills.mdx)
- [docs/ai-chat/patterns/tool-result-auditing.mdx](docs/ai-chat/patterns/tool-result-auditing.mdx)
- [docs/ai-chat/testing.mdx](docs/ai-chat/testing.mdx)
- [docs/ai-chat/tools.mdx](docs/ai-chat/tools.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/guides/ai-agents/overview.mdx](docs/guides/ai-agents/overview.mdx)
- [docs/guides/example-projects/mastra-agents-with-memory.mdx](docs/guides/example-projects/mastra-agents-with-memory.mdx)
- [docs/guides/example-projects/openai-agent-sdk-guardrails.mdx](docs/guides/example-projects/openai-agent-sdk-guardrails.mdx)
- [docs/guides/example-projects/openai-agents-sdk-typescript-playground.mdx](docs/guides/example-projects/openai-agents-sdk-typescript-playground.mdx)
- [docs/guides/example-projects/smart-spreadsheet.mdx](docs/guides/example-projects/smart-spreadsheet.mdx)
- [docs/guides/introduction.mdx](docs/guides/introduction.mdx)
- [docs/mcp-tools.mdx](docs/mcp-tools.mdx)
- [docs/v3-openapi.yaml](docs/v3-openapi.yaml)
- [packages/core/src/v3/apiClient/index.ts](packages/core/src/v3/apiClient/index.ts)

</details>



## Purpose and scope

This page surveys the resources that help developers learn Trigger.dev, build with its SDK, use AI coding assistants, and contribute to the project. As a parent page, each topic is introduced at a high level and linked to a dedicated child page for deeper technical details. The documentation navigation structures material into areas such as getting started, fundamentals, building with AI, writing tasks, and agents [docs/docs.json:15-63]().

Sources: [docs/docs.json:15-63]()

## Documentation Structure

The documentation site is organized through `docs/docs.json`, which configures the Mintlify site architecture and navigation sidebar [docs/docs.json:1-5](), [docs/docs.json:15-63](). Its groups cover getting started, task authoring, runs, webhooks, and configuration. The repository also supplies an OpenAPI specification for the v3 REST API, defining endpoints for managing schedules and operations [docs/v3-openapi.yaml:1-16](), [docs/v3-openapi.yaml:92-200](). The `ApiClient` in `@trigger.dev/core` provides a TypeScript interface for interacting with these API endpoints [packages/core/src/v3/apiClient/index.ts:140-149]().

The docs provide conceptual guides alongside reference material. For details on configuration, site architecture, management API references, and content organization, see [Documentation Structure](#12.1).

### Natural Language Space to Code Entity Space: Finding Documentation and API References

Title: "Documentation and API Reference Mapping"

```mermaid
graph LR
    Q1["How do I learn the fundamentals?"] --> N1["docs.json: Documentation.dropdowns.Documentation.groups.Fundamentals"]
    N1 --> P1["tasks/overview"]
    N1 --> P2["triggering"]
    N1 --> P3["runs"]
    Q2["How do I create or list a schedule?"] --> O1["docs/v3-openapi.yaml"]
    O1 --> R1["POST /api/v1/schedules"]
    O1 --> R2["GET /api/v1/schedules"]
    Q3["How do I retrieve or update a schedule?"] --> O1
    O1 --> R3["GET /api/v1/schedules/{schedule_id}"]
    O1 --> R4["PUT /api/v1/schedules/{schedule_id}"]
    R1 --> C1["packages/core/src/v3/apiClient/index.ts::createSchedule()"]
    R2 --> C2["packages/core/src/v3/apiClient/index.ts::listSchedules()"]
    R3 --> C3["packages/core/src/v3/apiClient/index.ts::retrieveSchedule()"]
    R4 --> C4["packages/core/src/v3/apiClient/index.ts::updateSchedule()"]
```

Sources: [docs/docs.json:35-63](), [docs/v3-openapi.yaml:15-40](), [docs/v3-openapi.yaml:92-171](), [packages/core/src/v3/apiClient/index.ts:38-51](), [packages/core/src/v3/apiClient/index.ts:120-121]()

Sources: [docs/docs.json:1-63](), [docs/v3-openapi.yaml:1-16](), [docs/v3-openapi.yaml:92-200](), [packages/core/src/v3/apiClient/index.ts:140-149]()

## Example Projects and Reference Implementations

The guides collection brings together framework integrations, task walkthroughs, and forkable example projects [docs/guides/introduction.mdx:8-16](), [docs/guides/introduction.mdx:20-52](). Topics span scheduled work, AI agents, webhook handlers, browser automation, and Realtime UI streams [docs/guides/introduction.mdx:53-59]().

These resources bridge abstract task design with working code. For instance, the Hacker News scraping guide demonstrates scheduled triggers combined with batch tasks, while Realtime guides show how task progress is surfaced to frontend applications. For details, see [Example Projects and Reference Implementations](#12.2).

| Resource | Illustrative topics |
| :--- | :--- |
| Framework guides | Bun, Next.js, Node.js, Remix, and SvelteKit [docs/guides/introduction.mdx:8-16]() |
| AI agent guides | Durable chat agents, prompt chaining, routing, and parallelization [docs/guides/ai-agents/overview.mdx:95-160]() |
| Example projects | Chat agents, LLM evaluation, and forkable repositories [docs/guides/introduction.mdx:49-59]() |
| Task walkthroughs | Scheduled scraping, batch processing, and Realtime updates |

Sources: [docs/guides/introduction.mdx:8-59](), [docs/guides/ai-agents/overview.mdx:95-160]()

## AI Integration Tools

Trigger.dev incorporates AI coding assistant integration via Model Context Protocol (MCP) servers, predefined skills, and versioned agent rules [docs/docs.json:53-63](). The tools enable agents to search documentation, initialize projects, trigger tasks, and inspect run diagnostics directly from the development environment [docs/mcp-tools.mdx:9-213](). The `chat.agent()` API supports human-in-the-loop patterns, allowing agents to pause and wait for user input or approval before continuing [docs/ai-chat/patterns/human-in-the-loop.mdx:6-13](). Error handling in `chat.agent()` is designed to be conversation-preserving, ensuring that errors in hooks or `run()` functions do not terminate the chat session [docs/ai-chat/error-handling.mdx:11-12]().

### Natural Language Space to Code Entity Space: MCP Tools

Title: "MCP Tools and Commands Mapping"

```mermaid
graph LR
    Q1["Find a guide for scheduled tasks"] --> T1["search_docs"]
    T1 --> D1["docs/docs.json"]
    Q2["Set up Trigger.dev in this project"] --> T2["initialize_project"]
    Q2 --> T3["create_project_in_org"]
    Q3["Run a task with a payload"] --> T4["trigger_task"]
    Q4["Why did this run fail?"] --> T5["get_run_details"]
    Q5["Replay a failed run"] --> T6["replay_run"]
    Q6["Deploy to production"] --> T7["deploy"]
    T1 --> M1["docs/mcp-tools.mdx::search_docs"]
    T2 --> M2["docs/mcp-tools.mdx::initialize_project"]
    T3 --> M3["docs/mcp-tools.mdx::create_project_in_org"]
    T4 --> M4["docs/mcp-tools.mdx::trigger_task"]
    T5 --> M5["docs/mcp-tools.mdx::get_run_details"]
    T6 --> M6["docs/mcp-tools.mdx::replay_run"]
    T7 --> M7["docs/mcp-tools.mdx::deploy"]
```

Sources: [docs/mcp-tools.mdx:7-17](), [docs/mcp-tools.mdx:36-69](), [docs/mcp-tools.mdx:71-117](), [docs/mcp-tools.mdx:119-135]()

For details on the MCP Server, Skills, Agent Rules, the `.claude/`, `.cursor/`, `ai/` and `rules/` directories, and the versioned rules manifest, see [AI Integration Tools](#12.3). The `chat.agent()` lifecycle, including how it handles turns, idle states, suspension, and continuation, is detailed in the documentation [docs/ai-chat/how-it-works.mdx:26-51]().

Sources: [docs/docs.json:53-63](), [docs/mcp-tools.mdx:9-213](), [docs/ai-chat/patterns/human-in-the-loop.mdx:6-13](), [docs/ai-chat/error-handling.mdx:11-12](), [docs/ai-chat/how-it-works.mdx:26-51]()

## Contributing Guidelines

Contributing to the monorepo involves adhering to specific architectural constraints, code quality checks, and verification workflows. Local development relies on Docker configurations, custom test suites, and script automation. The documentation also provides examples of integrating with the OpenAI Agent SDK for Python, demonstrating guardrails and the Python build extension [docs/guides/example-projects/openai-agent-sdk-guardrails.mdx:9-17]().

For details on the contribution lifecycle, the architectural vouch system, local workspace setup, and pull request guidelines, see [Contributing Guidelines](#12.4).

Sources: [docs/guides/example-projects/openai-agent-sdk-guardrails.mdx:9-17]()

---

