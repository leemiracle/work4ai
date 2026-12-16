<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 7 Examples & Data Fixtures · fetched 2026-11-16 -->

# Examples & Data Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/discord.mdx](docs/home/setup/cli/discord.mdx)
- [docs/home/setup/cli/gh.mdx](docs/home/setup/cli/gh.mdx)
- [docs/home/setup/cli/git.mdx](docs/home/setup/cli/git.mdx)
- [docs/home/setup/cli/gws.mdx](docs/home/setup/cli/gws.mdx)
- [docs/home/setup/cli/himalaya.mdx](docs/home/setup/cli/himalaya.mdx)
- [docs/home/setup/cli/linear.mdx](docs/home/setup/cli/linear.mdx)
- [docs/home/setup/cli/ntn.mdx](docs/home/setup/cli/ntn.mdx)
- [docs/home/setup/cli/slack.mdx](docs/home/setup/cli/slack.mdx)
- [docs/home/setup/clis.mdx](docs/home/setup/clis.mdx)
- [docs/home/setup/resources.mdx](docs/home/setup/resources.mdx)
- [docs/home/setup/runtime/python.mdx](docs/home/setup/runtime/python.mdx)
- [docs/home/setup/runtime/sandbox/ssh.mdx](docs/home/setup/runtime/sandbox/ssh.mdx)
- [docs/python/cli/index.mdx](docs/python/cli/index.mdx)
- [docs/typescript/cli/index.mdx](docs/typescript/cli/index.mdx)
- [examples/python/cli/pager.py](examples/python/cli/pager.py)
- [examples/python/demo/design_feedback.py](examples/python/demo/design_feedback.py)
- [examples/python/discord/discord.py](examples/python/discord/discord.py)
- [examples/python/email/example_email.py](examples/python/email/example_email.py)
- [examples/python/github/github.py](examples/python/github/github.py)
- [examples/python/google/sheets.py](examples/python/google/sheets.py)
- [examples/python/gsheets/gsheets.py](examples/python/gsheets/gsheets.py)
- [examples/python/langfuse/demo.py](examples/python/langfuse/demo.py)
- [examples/python/linear/linear.py](examples/python/linear/linear.py)
- [examples/python/slack/slack.py](examples/python/slack/slack.py)
- [examples/python/trello/trello.py](examples/python/trello/trello.py)
- [examples/typescript/cli/pager.ts](examples/typescript/cli/pager.ts)
- [examples/typescript/discord/discord.ts](examples/typescript/discord/discord.ts)
- [examples/typescript/email/email.ts](examples/typescript/email/email.ts)
- [examples/typescript/github/github.ts](examples/typescript/github/github.ts)
- [examples/typescript/gsheets/gsheets.ts](examples/typescript/gsheets/gsheets.ts)
- [examples/typescript/gslides/gslides.ts](examples/typescript/gslides/gslides.ts)
- [examples/typescript/langfuse/langfuse.ts](examples/typescript/langfuse/langfuse.ts)
- [examples/typescript/linear/linear.ts](examples/typescript/linear/linear.ts)
- [examples/typescript/slack/slack.ts](examples/typescript/slack/slack.ts)
- [examples/typescript/trello/trello.ts](examples/typescript/trello/trello.ts)
- [integ/truth/custom_cli.json](integ/truth/custom_cli.json)
- [python/mirage/core/github/search.py](python/mirage/core/github/search.py)
- [python/mirage/core/slack/readdir.py](python/mirage/core/slack/readdir.py)
- [python/tests/commands/builtin/github/test_rg_search.py](python/tests/commands/builtin/github/test_rg_search.py)

</details>



This section provides an overview of the practical resources available within the Mirage repository to assist with onboarding, testing, and integration. The codebase includes a comprehensive set of per-resource examples in both Python and TypeScript, alongside a rich library of data fixtures for validating filesystem operations across diverse file formats.

## 1. Directory Structure

The repository maintains a clear separation between executable examples and static data fixtures.

| Directory           | Purpose                                      | Languages/Formats                              |
|---------------------|----------------------------------------------|-----------------------------------------------|
| `examples/python/`  | Example scripts for Python SDK and Agent integrations. | Python (`.py`)                                |
| `examples/typescript/` | Examples for Node.js, Browser, and Agent frameworks.  | TypeScript (`.ts`)                            |
| `data/`              | Sample files for testing `cat`, `grep`, and data processing. | Parquet, Feather, HDF5, JSON, PDF, Audio, etc. |

## 2. Examples Overview

Mirage provides end-to-end examples for every supported resource backend. These examples demonstrate how to initialize a `Workspace`, mount resources (e.g., S3, Slack, GitHub, Notion, Linear), and perform VFS operations.

### Python Examples

The Python examples focus on data engineering pipelines and integration with Python-based AI frameworks. They leverage the `mirage-ai` package and often utilize `uv` for dependency management.

- **Resource Demos:** Individual scripts illustrate usage of resources such as `GitHubResource` via setting up a workspace mount and running standard Unix-like commands on GitHub repository data [examples/python/github/github.py:37-42, 54-80, 82-94]().
- **Agent Integrations:** Showcases how Mirage integrates with AI frameworks and agent patterns.
- **Command Parity:** Demonstrations include using commands like `ls`, `cat`, `grep`, `find`, and `du` over virtual mounts backed by cloud APIs.
- **Metadata Overlays:** Showcases use of `chmod`, `chown`, and `touch` metadata changes applied virtually and maintained in the workspace overlay rather than hitting the backend API [examples/python/github/github.py:82-94]().
- **Custom CLI Examples:** Includes an example `pager` CLI demonstrating task-specific incident management with typed configuration and subcommands implemented in Python [examples/python/cli/pager.py:26-114]().

For complete details, see [Python Examples](#7.1).

### TypeScript Examples

The TypeScript examples cover Node.js server-side usage, browser-based VFS implementations, and integrations with Model Context Protocol (MCP) or Vercel AI SDK.

- **Resource Clients:** Examples illustrate usage of resource mounts such as `GitHubResource` [examples/typescript/github/github.ts:76-133](), `LinearResource` [examples/typescript/linear/linear.ts:51-56, 58-166](), and `SlackResource` [examples/typescript/slack/slack.ts:45-153]().
- **Node.js Specifics:** Showcase using the TypeScript SDK with local filesystem access, including environment variable loading and OAuth setup.
- **CLI Programs:** Several examples display how to register and run typed CLIs, including a task-specific incident CLI (`pager`) implemented as a multi-command typed CLI [examples/typescript/cli/pager.ts:26-127]() that closely parallels the Python version.
- **Integration Tests:** These include recursive directory listings, `grep` searches, and metadata handling across mounted paths, verifying interoperability of file and API backend commands.
- **Browser and Agent Demos:** Some examples demonstrate browser runtime setups with Pyodide or JavaScript bridges, as well as runtime demos for the DSH harness.

For complete details, see [TypeScript Examples](#7.2).

## 3. Data Fixtures (`data/`)

The `data/` directory contains binary and text fixtures used across the test suite and demos. These files allow developers to verify that commands like `cat` correctly handle complex formats, ranging from tabular data to PDFs and audio files.

### File Format Matrix

| Format     | Purpose                               | Sample File               |
|------------|-------------------------------------|---------------------------|
| **Tabular**      | Testing data-aware `cat` and `jq`   | `data/example.parquet`, `data/example.feather` |
| **Hierarchical** | Large-scale scientific data testing | `data/example.h5` (HDF5)   |
| **Structured**   | Testing `grep`, `jq`, and JSON parsing | `data/example.json`, `data/example.jsonl`  |
| **Documents**    | Testing text extraction/OCR paths    | `data/example.pdf`, `data/example.xlsx`    |
| **Media**        | Testing binary streaming and metadata | `data/example.mp3`, `data/example.wav`      |

### Code-to-Data Relationship

This diagram illustrates how the `Workspace` and its `CommandRegistry` process commands interacting with the data fixtures.

```mermaid
%% Title: Command Execution on Data Fixtures %% 
graph TD

  subgraph "Natural Language Space"
    User["User request: 'Summarize the Parquet file'"]
  end

  subgraph "Code Entity Space"
    Agent["Agent / LLM"]
    Exec["Workspace.execute()"]
    Cmd["Command (cat, jq, grep, etc.)"]
    Fixture["data/example.parquet"]
    
    Agent -- "calls" --> Exec
    Exec -- "dispatches" --> Cmd
    Cmd -- "reads" --> Fixture
  end

  User -.-> Agent
```

## 4. Environment Setup for Examples

Most examples require external API credentials. The repository uses a `.env.development` file pattern to manage sensitive keys, following the `.env.example` template. Environment variables are loaded via `dotenv` in both Python and TypeScript examples.

### Credential Flow for Examples

```mermaid
%% Title: Credential Flow for Examples %%
graph LR

  subgraph "Local Environment"
    EnvFile[".env.development"]
    ExampleScript["examples/typescript/linear/linear.ts"]
  end

  subgraph "Code Entity Space"
    Config["LinearConfig"]
    Res["LinearResource"]
    WS["Workspace"]
  end

  subgraph "Cloud Infrastructure"
    LinearAPI["Linear GraphQL API"]
  end

  EnvFile -- "dotenv.config()" --> Config
  Config -- "instantiates" --> Res
  ExampleScript -- "mounts" --> WS
  WS -- "contains" --> Res
  Res -- "fetches from" --> LinearAPI
```

### Key Files for Configuration and Execution

- `.env.example`: Lists environment variables required for resource authentication (GitHub, Slack, Linear, Trello, Langfuse, etc.).
- `examples/python/github/github.py`: Loads GitHub token from `.env.development`, mounts `GitHubResource`, and executes file operations showcasing API-backed virtual filesystem [examples/python/github/github.py:15-131]().
- `examples/typescript/github/github.ts`: Parallel TypeScript example initializing `GitHubResource` with environment token [examples/typescript/github/github.ts:15-133]().

---

# Bridging "Natural Language Space" to "Code Entity Space": Resource Examples and CLI Integrations

To assist in understanding how natural language agent requests map into executable code and commands in the Mirage system, the following diagrams illustrate mappings from resource or service names to specific code entities in the Python and TypeScript examples.

```mermaid
%% Title: Python Example Mapping: Natural Language to Code Entities %%
graph TD

  User["User requests GitHub repository info"]
  Agent["Python Agent / LLM"]
  Exec["Workspace.execute()"]
  MountGitHub["/github mount → GitHubResource"]
  CLI_Pager["CLI 'pager' (incident management)"]
  PyExampleGitHub["examples/python/github/github.py"]
  PyExamplePager["examples/python/cli/pager.py"]

  User --> Agent
  Agent --> Exec
  Exec --> MountGitHub
  Exec --> CLI_Pager
  PyExampleGitHub -.-> MountGitHub
  PyExamplePager -.-> CLI_Pager
```

```mermaid
%% Title: TypeScript Example Mapping: Natural Language to Code Entities %%
graph TD

  User["User requests Slack channel data"]
  Agent["TypeScript Agent / Browser LLM"]
  Exec["Workspace.execute()"]
  MountSlack["/slack mount → SlackResource"]
  CLI_PagerTS["CLI 'pager' (incident management)"]
  TSExampleSlack["examples/typescript/slack/slack.ts"]
  TSExamplePager["examples/typescript/cli/pager.ts"]

  User --> Agent
  Agent --> Exec
  Exec --> MountSlack
  Exec --> CLI_PagerTS
  TSExampleSlack -.-> MountSlack
  TSExamplePager -.-> CLI_PagerTS
```

---

## 5. Summary

Mirage's examples and data fixtures provide essential reference implementations and test inputs that demonstrate the monorepo's multi-language resource mounting system, CLI registration, and command execution over cloud and local backends. These artifacts assist developers in both understanding and verifying Mirage's features end-to-end.

For detailed walkthroughs and usages, consult the child pages:

- [Python Examples](#7.1) — In-depth descriptions of Python resource scripts, CLI example implementations, agent integrations, permissions demonstrations, environment configuration, and cross-mount pipeline demos.
- [TypeScript Examples](#7.2) — Detailed exposés of TypeScript resource examples, browser and runtime demos, PKCE OAuth flows, DSH integration examples, and instructions for running examples via `pnpm run`.

---

**Sources:**

- `examples/python/github/github.py` [examples/python/github/github.py:15-131, 36-176]()
- `examples/typescript/github/github.ts` [examples/typescript/github/github.ts:15-185]()
- `examples/python/cli/pager.py` [examples/python/cli/pager.py:26-152]()
- `examples/typescript/cli/pager.ts` [examples/typescript/cli/pager.ts:26-161]()
- `examples/typescript/linear/linear.ts` [examples/typescript/linear/linear.ts:15-166]()
- `examples/typescript/slack/slack.ts` [examples/typescript/slack/slack.ts:15-153]()
- `examples/python/trello/trello.py` [examples/python/trello/trello.py:15-176]()
- `examples/typescript/trello/trello.ts` [examples/typescript/trello/trello.ts:15-171]()
- `examples/typescript/langfuse/langfuse.ts` [examples/typescript/langfuse/langfuse.ts:15-161]()
- `docs/python/cli/index.mdx` [docs/python/cli/index.mdx:7-70]()
- `docs/typescript/cli/index.mdx` [docs/typescript/cli/index.mdx:7-69]()

---

