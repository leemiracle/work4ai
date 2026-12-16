<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · extra page CLI Framework & Bundled CLIs (gws, hf, gh, ntn, himalaya, slack) · fetched 2026-11-16 -->

# CLI Framework & Bundled CLIs (gws, hf, gh, ntn, himalaya, slack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/discord.mdx](docs/home/setup/cli/discord.mdx)
- [docs/home/setup/cli/gh.mdx](docs/home/setup/cli/gh.mdx)
- [docs/home/setup/cli/git.mdx](docs/home/setup/cli/git.mdx)
- [docs/home/setup/cli/gws.mdx](docs/home/setup/cli/gws.mdx)
- [docs/home/setup/cli/hf.mdx](docs/home/setup/cli/hf.mdx)
- [docs/home/setup/cli/himalaya.mdx](docs/home/setup/cli/himalaya.mdx)
- [docs/home/setup/cli/linear.mdx](docs/home/setup/cli/linear.mdx)
- [docs/home/setup/cli/ntn.mdx](docs/home/setup/cli/ntn.mdx)
- [docs/home/setup/cli/slack.mdx](docs/home/setup/cli/slack.mdx)
- [docs/home/setup/clis.mdx](docs/home/setup/clis.mdx)
- [docs/home/setup/resources.mdx](docs/home/setup/resources.mdx)
- [docs/home/setup/runtime/python.mdx](docs/home/setup/runtime/python.mdx)
- [docs/home/setup/runtime/sandbox/ssh.mdx](docs/home/setup/runtime/sandbox/ssh.mdx)
- [docs/python/cli/gws.mdx](docs/python/cli/gws.mdx)
- [docs/python/cli/hf.mdx](docs/python/cli/hf.mdx)
- [docs/python/cli/index.mdx](docs/python/cli/index.mdx)
- [docs/typescript/cli/gws.mdx](docs/typescript/cli/gws.mdx)
- [docs/typescript/cli/hf.mdx](docs/typescript/cli/hf.mdx)
- [docs/typescript/cli/index.mdx](docs/typescript/cli/index.mdx)
- [docs/typescript/setup/hf_datasets.mdx](docs/typescript/setup/hf_datasets.mdx)
- [docs/typescript/setup/hf_models.mdx](docs/typescript/setup/hf_models.mdx)
- [docs/typescript/setup/hf_spaces.mdx](docs/typescript/setup/hf_spaces.mdx)
- [examples/python/cli/pager.py](examples/python/cli/pager.py)
- [examples/typescript/cli/pager.ts](examples/typescript/cli/pager.ts)
- [integ/cli/gws.json](integ/cli/gws.json)
- [integ/cli/himalaya.json](integ/cli/himalaya.json)
- [integ/fixtures/hf-cards/data-a/README.md](integ/fixtures/hf-cards/data-a/README.md)
- [integ/fixtures/hf-cards/data-a/rows.csv](integ/fixtures/hf-cards/data-a/rows.csv)
- [integ/fixtures/hf-cards/data-b/README.md](integ/fixtures/hf-cards/data-b/README.md)
- [integ/fixtures/hf-cards/data-b/rows.csv](integ/fixtures/hf-cards/data-b/rows.csv)
- [integ/fixtures/hf-cards/model-a/README.md](integ/fixtures/hf-cards/model-a/README.md)
- [integ/fixtures/hf-cards/model-a/config.json](integ/fixtures/hf-cards/model-a/config.json)
- [integ/fixtures/hf-hub/v1.json](integ/fixtures/hf-hub/v1.json)
- [integ/fixtures/hf-mcp/README.md](integ/fixtures/hf-mcp/README.md)
- [integ/fixtures/hf-mcp/tools.json](integ/fixtures/hf-mcp/tools.json)
- [integ/prisma/hf_hub.prisma](integ/prisma/hf_hub.prisma)
- [integ/resources/email/basic.json](integ/resources/email/basic.json)
- [integ/resources/hf_hub/repo.json](integ/resources/hf_hub/repo.json)
- [integ/server/gws/calendar/event.ts](integ/server/gws/calendar/event.ts)
- [integ/server/gws/calendar/routes.ts](integ/server/gws/calendar/routes.ts)
- [integ/server/gws/calendar/zone.ts](integ/server/gws/calendar/zone.ts)
- [integ/server/gws/docs/body.ts](integ/server/gws/docs/body.ts)
- [integ/server/gws/seed.ts](integ/server/gws/seed.ts)
- [integ/server/gws/selftest.ts](integ/server/gws/selftest.ts)
- [integ/server/gws/wire/reply.ts](integ/server/gws/wire/reply.ts)
- [integ/server/hf_hub/capture.ts](integ/server/hf_hub/capture.ts)
- [integ/server/hf_hub/card.ts](integ/server/hf_hub/card.ts)
- [integ/server/hf_hub/fake.ts](integ/server/hf_hub/fake.ts)
- [integ/server/hf_hub/mcp.ts](integ/server/hf_hub/mcp.ts)
- [integ/server/hf_hub/render.ts](integ/server/hf_hub/render.ts)
- [integ/server/hf_hub/routes.ts](integ/server/hf_hub/routes.ts)
- [integ/server/hf_hub/selftest.ts](integ/server/hf_hub/selftest.ts)
- [integ/server/hf_hub/store.ts](integ/server/hf_hub/store.ts)
- [integ/server/hf_hub/wire.ts](integ/server/hf_hub/wire.ts)
- [integ/truth/custom_cli.json](integ/truth/custom_cli.json)
- [python/mirage/commands/builtin/email/grep.py](python/mirage/commands/builtin/email/grep.py)
- [python/mirage/commands/builtin/grep_pushdown.py](python/mirage/commands/builtin/grep_pushdown.py)
- [python/mirage/commands/cli/__init__.py](python/mirage/commands/cli/__init__.py)
- [python/mirage/commands/cli/builtin/discord/__init__.py](python/mirage/commands/cli/builtin/discord/__init__.py)
- [python/mirage/commands/cli/builtin/git/diff.py](python/mirage/commands/cli/builtin/git/diff.py)
- [python/mirage/commands/cli/builtin/git/log.py](python/mirage/commands/cli/builtin/git/log.py)
- [python/mirage/commands/cli/builtin/git/show.py](python/mirage/commands/cli/builtin/git/show.py)
- [python/mirage/commands/cli/builtin/gws/__init__.py](python/mirage/commands/cli/builtin/gws/__init__.py)
- [python/mirage/commands/cli/builtin/gws/docs/write.py](python/mirage/commands/cli/builtin/gws/docs/write.py)
- [python/mirage/commands/cli/builtin/himalaya/__init__.py](python/mirage/commands/cli/builtin/himalaya/__init__.py)
- [python/mirage/commands/cli/builtin/himalaya/util.py](python/mirage/commands/cli/builtin/himalaya/util.py)
- [python/mirage/commands/cli/builtin/linear/__init__.py](python/mirage/commands/cli/builtin/linear/__init__.py)
- [python/mirage/commands/cli/builtin/ntn/__init__.py](python/mirage/commands/cli/builtin/ntn/__init__.py)
- [python/mirage/commands/cli/builtin/slack/__init__.py](python/mirage/commands/cli/builtin/slack/__init__.py)
- [python/mirage/commands/cli/compile.py](python/mirage/commands/cli/compile.py)
- [python/mirage/commands/cli/types.py](python/mirage/commands/cli/types.py)
- [python/mirage/commands/spec/compile.py](python/mirage/commands/spec/compile.py)
- [python/mirage/core/gdocs/read.py](python/mirage/core/gdocs/read.py)
- [python/mirage/core/gdocs/write.py](python/mirage/core/gdocs/write.py)
- [python/mirage/ops/types.py](python/mirage/ops/types.py)
- [python/mirage/resource/gdocs/prompt.py](python/mirage/resource/gdocs/prompt.py)
- [python/mirage/workspace/cli/registry.py](python/mirage/workspace/cli/registry.py)
- [python/tests/commands/builtin/email/test_grep.py](python/tests/commands/builtin/email/test_grep.py)
- [python/tests/commands/builtin/test_grep_pushdown.py](python/tests/commands/builtin/test_grep_pushdown.py)
- [python/tests/commands/cli/builtin/discord/test_tree.py](python/tests/commands/cli/builtin/discord/test_tree.py)
- [python/tests/commands/cli/builtin/gws/test_tree.py](python/tests/commands/cli/builtin/gws/test_tree.py)
- [python/tests/commands/cli/builtin/himalaya/test_tree.py](python/tests/commands/cli/builtin/himalaya/test_tree.py)
- [python/tests/commands/cli/builtin/linear/test_tree.py](python/tests/commands/cli/builtin/linear/test_tree.py)
- [python/tests/commands/cli/builtin/ntn/test_tree.py](python/tests/commands/cli/builtin/ntn/test_tree.py)
- [python/tests/commands/cli/test_compile.py](python/tests/commands/cli/test_compile.py)
- [python/tests/commands/spec/test_compile.py](python/tests/commands/spec/test_compile.py)
- [python/tests/core/gdocs/test_read.py](python/tests/core/gdocs/test_read.py)
- [python/tests/core/gdocs/test_write.py](python/tests/core/gdocs/test_write.py)
- [python/tests/resource/gdocs/test_prompt.py](python/tests/resource/gdocs/test_prompt.py)
- [scripts/check_docs_frontmatter.py](scripts/check_docs_frontmatter.py)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.ts)
- [typescript/packages/core/src/commands/cli/builtin/gws/docs/write.ts](typescript/packages/core/src/commands/cli/builtin/gws/docs/write.ts)
- [typescript/packages/core/src/commands/cli/builtin/gws/gws.test.ts](typescript/packages/core/src/commands/cli/builtin/gws/gws.test.ts)
- [typescript/packages/core/src/commands/cli/builtin/gws/index.ts](typescript/packages/core/src/commands/cli/builtin/gws/index.ts)
- [typescript/packages/core/src/commands/cli/builtin/ntn/index.ts](typescript/packages/core/src/commands/cli/builtin/ntn/index.ts)
- [typescript/packages/core/src/commands/cli/types.test.ts](typescript/packages/core/src/commands/cli/types.test.ts)
- [typescript/packages/core/src/commands/cli/types.ts](typescript/packages/core/src/commands/cli/types.ts)
- [typescript/packages/core/src/commands/spec/compile.test.ts](typescript/packages/core/src/commands/spec/compile.test.ts)
- [typescript/packages/core/src/commands/spec/compile.ts](typescript/packages/core/src/commands/spec/compile.ts)
- [typescript/packages/core/src/commands/spec/types.test.ts](typescript/packages/core/src/commands/spec/types.test.ts)
- [typescript/packages/core/src/core/gdocs/read.test.ts](typescript/packages/core/src/core/gdocs/read.test.ts)
- [typescript/packages/core/src/core/gdocs/read.ts](typescript/packages/core/src/core/gdocs/read.ts)
- [typescript/packages/core/src/ops/types.ts](typescript/packages/core/src/ops/types.ts)
- [typescript/packages/core/src/resource/gdocs/prompt.ts](typescript/packages/core/src/resource/gdocs/prompt.ts)
- [typescript/packages/core/src/workspace/cli/registry.ts](typescript/packages/core/src/workspace/cli/registry.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.test.ts](typescript/packages/node/src/commands/builtin/email/grep.test.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.ts](typescript/packages/node/src/commands/builtin/email/grep.ts)
- [typescript/packages/node/src/commands/cli/builtin/himalaya/himalaya.test.ts](typescript/packages/node/src/commands/cli/builtin/himalaya/himalaya.test.ts)
- [typescript/packages/node/src/commands/cli/builtin/himalaya/index.ts](typescript/packages/node/src/commands/cli/builtin/himalaya/index.ts)
- [typescript/packages/node/src/commands/cli/builtin/himalaya/util.ts](typescript/packages/node/src/commands/cli/builtin/himalaya/util.ts)

</details>



## Purpose and Scope

This section documents Mirage's CLI framework, covering the `CLISpec` and `CLIInvocation` grammar, command resolution and dispatch via `handleCli`, execution runtimes, cache-drop semantics, and the suite of bundled provider CLIs (`gws`, `hf`, `gh`, `ntn`, `himalaya`, and `slack`). It also explains how to register custom tool CLIs within a `Workspace`.

---

## 1. The `CLISpec` and `CLIInvocation` Grammar

The Mirage CLI framework models hierarchical command-line interfaces as declarative specification trees using `CLISpec`, while runtime executions are encapsulated in `CLIInvocation` objects.

* `CLISpec` defines a command or subcommand node, including its name, description, associated configuration validation schema (`configModel`), positional operands (`Operand`), option flags (`Option`), subcommands, write-mutating flags (`write`), and execution callback (`fn`) [examples/typescript/cli/pager.ts:17-127]().
* `CLIInvocation` provides the parsed runtime context passed to command handlers, carrying validated configuration (`inv.config`), positional arguments (`inv.texts`), path operands (`inv.paths`), parsed flags (`inv.flags`), environment variables (`inv.env`), and standard input streams (`inv.stdin`) [examples/typescript/cli/pager.ts:51-55]().

```mermaid
graph TD
    A["Workspace"] -->|"registerCli()"| B["CLISpec (Root: e.g., pager)"]
    B --> C["CLISpec (Subcommand: list)"]
    B --> D["CLISpec (Subcommand: ack)"]
    D --> E["Operand: INCIDENT_ID"]
    D --> F["Option: --by"]
    
    classDef default stroke:#000,fill:none;
```
*Title: CLI Specification Hierarchy*

**Sources:** `examples/typescript/cli/pager.ts:17-127`, `typescript/packages/core/src/commands/cli/types.ts:1-50` [typescript/packages/core/src/commands/cli/types.ts:1-50]()

---

## 2. Execution, Dispatch (`handleCli`), and CLI Doors

When a user or agent executes a command in the shell shell pipeline, the workspace consults its registered CLI registry. 

1. **Resolution**: The head word of the command line matches a registered CLI spec (e.g., `pager-eng`, `gws`) [examples/typescript/cli/pager.ts:142-143]().
2. **Parsing & Validation**: Arguments are parsed against the subcommand's `CLISpec` definition (checking required `Operand` rules and `Option` types). Configuration schemas (such as Zod models in TypeScript or Pydantic models in Python) validate installed credentials or tenant properties [examples/typescript/cli/pager.ts:29-30]().
3. **Dispatch**: `handleCli` invokes the leaf handler function (`fn`), passing the `CLIInvocation` structure [examples/typescript/cli/pager.ts:51-77]().
4. **Cache-Drop Semantics**: If a CLI verb performs a mutation (indicated by `write: true` on the `CLISpec`), downstream resource caches or VFS directory listings associated with mounted providers are automatically invalidated or marked for refresh, ensuring consistency between tool-driven API modifications and virtual filesystem views.

```mermaid
graph TD
    A["Workspace Execute"] --> B["Shell Parser"]
    B --> C["handleCli Dispatcher"]
    C --> D["CLISpec Tree Walk"]
    D --> E["Config Validation"]
    E --> F["Handler Execution (fn)"]
    F --> G{{"Write Mutating?"}}
    G -->|Yes| H["Trigger Cache-Drop / Invalidation"]
    G -->|No| I["Return IOResult"]
    H --> I

    classDef default stroke:#000,fill:none;
```
*Title: CLI Dispatch and Execution Pipeline*

**Sources:** `examples/typescript/cli/pager.ts:51-127`, `typescript/packages/core/src/commands/cli/types.ts:10-80` [typescript/packages/core/src/commands/cli/types.ts:10-80]()

---

## 3. Script-Backed CLIs and Runtimes

Beyond pure native handler functions, Mirage supports script-backed and external runtime CLIs. These allow sandboxed interpreters or subprocess boundaries to execute external command-line binaries while securely injecting workspace-scoped environment variables, credentials, and virtual filesystem bindings.

**Sources:** `examples/typescript/cli/pager.ts:37-40` [examples/typescript/cli/pager.ts:37-40]()

---

## 4. Bundled Provider CLIs

Mirage bundles several standard provider CLIs that mirror upstream API conventions while integrating directly into the VFS and workspace runner.

### Google Workspace (`gws`)
The `gws` CLI mirrors the command surface of `googleworkspace/cli`, providing Discovery-based API passthroughs and ergonomic helpers for Google Drive, Sheets, Docs, Slides, Gmail, Calendar, and Forms [docs/typescript/cli/gws.mdx:7-10]().
* **Passthroughs**: Execute direct API requests via `<service> <resource> <method> --params JSON --json JSON` [docs/typescript/cli/gws.mdx:37]().
* **Helpers**: Streamlined shorthand verbs like `gws gmail send`, `gws sheets read`, `gws sheets append`, and `gws docs write` [docs/typescript/cli/gws.mdx:147-159]().
* **Folder Scoping**: Config options supporting `folderId` ensure newly created remote files land inside mounted VFS directory scopes [docs/typescript/cli/gws.mdx:76-80]().

### Hugging Face Hub (`hf`)
The `hf` CLI provides repository creation, commit pushing, model/dataset searching, and file downloads matching Hugging Face Hub workflows [integ/server/hf_hub/mcp.ts:73-89]().

### GitHub (`gh`), Notion (`ntn`), Himalaya (`himalaya`), and Slack (`slack`)
* `gh`: GitHub API operations for pull requests, issues, and repository inspections.
* `ntn`: Notion workspace search, page reads, and database queries.
* `himalaya`: Command-line interface for IMAP email management, supporting search, read, and message delivery.
* `slack`: Channel posting, message retrieval, and user lookup operations.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub5 --> NL1["User requests email triage or spreadsheet batch update"]
    
    sub6["Code Entity Space"]
    NL1 --> C1["Workspace.register_cli() / registerCli()"]
    C1 --> C2["CLISpec Tree (gws, hf, gh, ntn, himalaya, slack)"]
    C2 --> C3["CLIInvocation Context"]
    C3 --> C4["handleCli() Execution Engine"]
    C4 --> C5["Resource Accessors & API Clients"]

    classDef default stroke:#000,fill:none;
```
*Title: Natural Language Space to Code Entity Space: Bundled CLI Integration*

**Sources:** `docs/typescript/cli/gws.mdx:7-163`, `integ/server/hf_hub/mcp.ts:73-89`, `integ/cli/gws.json:1-54` [integ/cli/gws.json:1-54]()

---

## 5. Registering Custom CLIs

Custom CLIs are registered to a `Workspace` instance by supplying a unique head-word, a `CLISpec` tree, and configuration parameters [examples/typescript/cli/pager.ts:137-144](). Multiple installations of the same CLI spec with distinct configurations allow agents to operate across multiple accounts or tenants simultaneously [examples/typescript/cli/pager.ts:141-144]().

```typescript
// Example custom CLI registration in TypeScript
const ws = new Workspace({ '/workspace': new RAMResource() })
ws.registerCli('pager-eng', PAGER, { account: 'engineering' })
ws.registerCli('pager-support', PAGER, { account: 'support' })
```
*[examples/typescript/cli/pager.ts:137-144]*

**Sources:** `examples/typescript/cli/pager.ts:137-158`, `typescript/packages/core/src/commands/cli/types.ts:20-60` [typescript/packages/core/src/commands/cli/types.ts:20-60]()

---

