<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · extra page CLI Commands Reference · fetched 2026-11-16 -->

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/docs.md](apps/docs/src/content/docs/cli/docs.md)
- [apps/docs/src/content/docs/cli/overview.md](apps/docs/src/content/docs/cli/overview.md)
- [apps/docs/src/content/docs/cli/run.md](apps/docs/src/content/docs/cli/run.md)
- [packages/cli/src/lib/blueprint-index.ts](packages/cli/src/lib/blueprint-index.ts)
- [packages/mongodb/README.md](packages/mongodb/README.md)
- [packages/mongodb/src/index.ts](packages/mongodb/src/index.ts)
- [packages/mongodb/src/mongodb-adapter.ts](packages/mongodb/src/mongodb-adapter.ts)
- [packages/mongodb/src/mongodb-runner.ts](packages/mongodb/src/mongodb-runner.ts)
- [packages/mongodb/src/schema.ts](packages/mongodb/src/schema.ts)

</details>



This page provides comprehensive technical reference documentation for the `flue` command-line interface (`@flue/cli`), detailing command syntax, flag specifications, configuration resolution, and target-specific execution behaviors.

---

## 1. Overview & Scope

The `flue` CLI is a focused command-line utility shipped in the `@flue/cli` package as a single `flue` binary [apps/docs/src/content/docs/cli/overview.md:7](). Its responsibilities are limited to project scaffolding (`flue init`), local one-shot module execution (`flue run`), blueprint integration retrieval (`flue add`, `flue update`), and offline documentation lookup (`flue docs`) [apps/docs/src/content/docs/cli/overview.md:27-31]().

**v2.x Deprecation Note:** The legacy `flue dev` and `flue build` commands have been completely removed in v2.x [apps/docs/src/content/docs/cli/overview.md:9](). All development servers and production compilation pipelines are now owned natively by Vite via `vite dev` and `vite build`, integrating the `flue()` plugin from `@flue/vite` [apps/docs/src/content/docs/cli/overview.md:9-10]().

Sources: [apps/docs/src/content/docs/cli/overview.md:7-10](), [apps/docs/src/content/docs/cli/overview.md:27-31]()

---

## 2. Runtime Requirements

The `@flue/cli` package enforces strict Node.js runtime boundaries. 

- **Node.js Version:** Requires Node.js `>=22.19` or `>=23.6` [packages/cli/bin/flue.mjs:23-25]().
- **Startup Check:** The binary wrapper performs an explicit version check in `bin/flue.mjs` before executing the compiled CLI bundle in `../dist/flue.js` [packages/cli/bin/flue.mjs:67-70](). This version floor guarantees native support for modern TypeScript configuration parsing and type-stripping features.

Sources: [packages/cli/bin/flue.mjs:23-70]()

---

## 3. Command Reference

### `flue init [directory]`
Scaffolds a new starter project. When flags are omitted, it interactively prompts the user for the deployment target (`node` or `cloudflare`) [apps/docs/src/content/docs/cli/overview.md:27]().

- **Syntax:** `flue init [directory] --target <node|cloudflare>`
- **Generated Artifacts:** Creates `vite.config.ts`, `flue.config.ts`, `package.json`, `src/app.ts`, and a baseline agent module in `src/agents/hello.ts`.
- **Target Differences:** 
  - `node` targets scaffold `src/db.ts` to configure a concrete `PersistenceAdapter`.
  - `cloudflare` targets configure Durable Objects and Workers AI bindings, omitting `src/db.ts` in favor of DO SQLite storage.

Sources: [apps/docs/src/content/docs/cli/overview.md:27](), [examples/assistant/package.json:1-20]()

### `flue run <path>`
Executes a single agent module directly in the local Node.js process: submits a user message, streams activity to `stderr`, outputs the assistant response to `stdout`, and terminates [apps/docs/src/content/docs/cli/run.md:13-15]().

- **Syntax:** `flue run <path> -m <text> [--id <id>] [--name <agent>] [--data <json>] [--uid <uid> | --new] [--env <path>] [--json]`
- **Execution Rules:** Loads only the targeted agent module file and its relative imports; it **never** loads `app.ts` [apps/docs/src/content/docs/cli/run.md:15](). Modules importing platform-specific `cloudflare:*` APIs fail instantly with pointers to `vite dev`.
- **Options:**
  - `-m, --message <text>`: Required user input message submitted to the agent turn [apps/docs/src/content/docs/cli/run.md:24]().
  - `--name <agent>`: Selects a specific agent by its `agentName` static property or exported function name when the module defines multiple agents [apps/docs/src/content/docs/cli/run.md:25]().
  - `--id <id>`: Conversation identifier to create or continue (defaults to a fresh ULID generated on stderr) [apps/docs/src/content/docs/cli/run.md:26]().
  - `--data <json>`: Initial instance-creation data consumed via `useInitialData()`. Ignored if the conversation already exists [apps/docs/src/content/docs/cli/run.md:27]().
  - `--uid <uid>`: Scopes execution exclusively to a conversation instance with this UID [apps/docs/src/content/docs/cli/run.md:28]().
  - `--new`: Restricts execution to creation only; throws an error if the conversation ID already exists [apps/docs/src/content/docs/cli/run.md:29]().
  - `--json`: Forces `stdout` to emit a structured JSON envelope instead of raw text [apps/docs/src/content/docs/cli/run.md:30]().
  - `--env <path>`: Loads an alternate `.env` configuration file prior to execution [apps/docs/src/content/docs/cli/run.md:31]().

Sources: [apps/docs/src/content/docs/cli/run.md:13-31]()

### `flue add [kind] [name|url]`
Fetches integration blueprint implementation guides from the Flue registry for AI coding assistants [apps/docs/src/content/docs/cli/overview.md:29](). Supports integration kinds including `sandbox`, `channel`, `database`, and `tooling` [packages/cli/src/lib/blueprint-index.ts:1-176]().

Sources: [apps/docs/src/content/docs/cli/overview.md:29](), [packages/cli/src/lib/blueprint-index.ts:1-176]()

### `flue update <kind> <name|url>`
Retrieves updated integration blueprints for existing projects to assist automated schema or code refactoring [apps/docs/src/content/docs/cli/overview.md:30]().

Sources: [apps/docs/src/content/docs/cli/overview.md:30]()

### `flue docs [read|search]`
Provides offline access to documentation bundles stored directly within the `@flue/cli` installation [apps/docs/src/content/docs/cli/overview.md:31]().

- `flue docs`: Lists all available pages (`<path> -- <title>`) [apps/docs/src/content/docs/cli/docs.md:16-18]().
- `flue docs read <path>`: Outputs a specific document as raw Markdown to `stdout` [apps/docs/src/content/docs/cli/docs.md:21-23]().
- `flue docs search <query>`: Executes a full-text search query across docs and prints matching results as JSON [apps/docs/src/content/docs/cli/docs.md:25-42]().

Sources: [apps/docs/src/content/docs/cli/overview.md:31](), [apps/docs/src/content/docs/cli/docs.md:16-42]()

---

## 4. Architecture & Data Flow

### Execution Mapping: `flue run`
This diagram bridges natural language CLI invocation to concrete code entities during `flue run`, illustrating how storage adapters, module loading, and the harness interact.

```mermaid
flueRunExecutionMap
    flowchart TD
        CLI["flue run <path>"] -->|"invokes module"| AgentModule["Agent Module File"]
        CLI -->|"discovers persistence"| Storage["db.ts or node_modules/.cache/flue/run.db"]
        AgentModule -->|"extracts handler"| AgentFn["Agent Function ('use agent')"]
        Storage -->|"supplies session"| InitialData["useInitialData()"]
        CLI -->|"coordinates turn"| Harness["FlueHarness"]
        Harness -->|"streams telemetry"| Stderr["stderr"]
        Harness -->|"emits reply"| Stdout["stdout"]
```
Sources: [apps/docs/src/content/docs/cli/run.md:13-17]()

### Project Scaffolding Mapping: `flue init`
This diagram maps `flue init` command options to the physical files and builder routines generated in the workspace.

```mermaid
initScaffoldingMap
    flowchart TD
        Init["flue init [directory]"] --> TargetFlag{"--target flag"}
        TargetFlag -->|"node"| NodeTarget["Node.js Target"]
        TargetFlag -->|"cloudflare"| CloudflareTarget["Cloudflare Target"]

        NodeTarget -->|"scaffolds"| DBTS["src/db.ts (PersistenceAdapter)"]
        NodeTarget -->|"scaffolds"| ViteNode["vite.config.ts (flue plugin)"]

        CloudflareTarget -->|"scaffolds"| CFTS["src/cloudflare.ts"]
        CloudflareTarget -->|"scaffolds"| ViteCF["vite.config.ts (@cloudflare/vite-plugin)"]

        NodeTarget & CloudflareTarget -->|"shares"| AppTS["src/app.ts (createAgentRouter)"]
        NodeTarget & CloudflareTarget -->|"shares"| ConfigTS["flue.config.ts (defineConfig)"]
        NodeTarget & CloudflareTarget -->|"shares"| AgentTS["src/agents/hello.ts ('use agent')"]
```
Sources: [apps/docs/src/content/docs/cli/overview.md:27](), [apps/docs/src/content/docs/cli/run.md:15-17]()

---

## 5. Global Flags

| Flag | Description |
|------|-------------|
| `--help`, `-h` | Prints usage information to `stdout` and exits with code `0` [apps/docs/src/content/docs/cli/overview.md:39](). |
| `--version`, `-v` | Prints the installed package version of `@flue/cli` to `stdout` and exits with code `0` [apps/docs/src/content/docs/cli/overview.md:40](). |

Sources: [apps/docs/src/content/docs/cli/overview.md:37-42]()

---

