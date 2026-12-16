<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · extra page hindsight-coding-agents Core · fetched 2026-11-19 -->

# hindsight-coding-agents Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hindsight-docs/docs-integrations/coding-agents.md](hindsight-docs/docs-integrations/coding-agents.md)
- [hindsight-integrations/coding-agents/README.md](hindsight-integrations/coding-agents/README.md)
- [hindsight-integrations/coding-agents/skill/SKILL.md](hindsight-integrations/coding-agents/skill/SKILL.md)
- [hindsight-integrations/coding-agents/src/core/chat.test.ts](hindsight-integrations/coding-agents/src/core/chat.test.ts)
- [hindsight-integrations/coding-agents/src/core/chat.ts](hindsight-integrations/coding-agents/src/core/chat.ts)
- [hindsight-integrations/coding-agents/src/core/config.test.ts](hindsight-integrations/coding-agents/src/core/config.test.ts)
- [hindsight-integrations/coding-agents/src/core/config.ts](hindsight-integrations/coding-agents/src/core/config.ts)
- [hindsight-integrations/coding-agents/src/core/hindsight.pages.test.ts](hindsight-integrations/coding-agents/src/core/hindsight.pages.test.ts)
- [hindsight-integrations/coding-agents/src/core/hindsight.test.ts](hindsight-integrations/coding-agents/src/core/hindsight.test.ts)
- [hindsight-integrations/coding-agents/src/core/hindsight.ts](hindsight-integrations/coding-agents/src/core/hindsight.ts)
- [hindsight-integrations/coding-agents/src/core/hook.test.ts](hindsight-integrations/coding-agents/src/core/hook.test.ts)
- [hindsight-integrations/coding-agents/src/core/hook.ts](hindsight-integrations/coding-agents/src/core/hook.ts)
- [hindsight-integrations/coding-agents/src/core/missions.test.ts](hindsight-integrations/coding-agents/src/core/missions.test.ts)
- [hindsight-integrations/coding-agents/src/core/missions.ts](hindsight-integrations/coding-agents/src/core/missions.ts)
- [hindsight-integrations/coding-agents/src/core/retain-cursor.test.ts](hindsight-integrations/coding-agents/src/core/retain-cursor.test.ts)
- [hindsight-integrations/coding-agents/src/core/retain-cursor.ts](hindsight-integrations/coding-agents/src/core/retain-cursor.ts)
- [hindsight-integrations/coding-agents/src/core/retain-hook.ts](hindsight-integrations/coding-agents/src/core/retain-hook.ts)
- [hindsight-integrations/coding-agents/src/core/runtime.test.ts](hindsight-integrations/coding-agents/src/core/runtime.test.ts)
- [hindsight-integrations/coding-agents/src/core/runtime.ts](hindsight-integrations/coding-agents/src/core/runtime.ts)
- [hindsight-integrations/coding-agents/src/core/session-start.test.ts](hindsight-integrations/coding-agents/src/core/session-start.test.ts)
- [hindsight-integrations/coding-agents/src/core/session-start.ts](hindsight-integrations/coding-agents/src/core/session-start.ts)
- [hindsight-integrations/coding-agents/src/core/survey.test.ts](hindsight-integrations/coding-agents/src/core/survey.test.ts)
- [hindsight-integrations/coding-agents/src/core/survey.ts](hindsight-integrations/coding-agents/src/core/survey.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-util.ts](hindsight-integrations/coding-agents/src/core/transcript-util.ts)
- [hindsight-integrations/coding-agents/src/core/transcript.test.ts](hindsight-integrations/coding-agents/src/core/transcript.test.ts)
- [hindsight-integrations/coding-agents/src/deepen.ts](hindsight-integrations/coding-agents/src/deepen.ts)
- [hindsight-integrations/coding-agents/src/mcp-server.test.ts](hindsight-integrations/coding-agents/src/mcp-server.test.ts)
- [hindsight-integrations/coding-agents/src/mcp-server.ts](hindsight-integrations/coding-agents/src/mcp-server.ts)
- [skills/hindsight-docs/references/sdks/integrations/coding-agents.md](skills/hindsight-docs/references/sdks/integrations/coding-agents.md)

</details>



## Purpose and scope

This page explains the shared core of `hindsight-coding-agents`: how it resolves configuration and memory banks, talks to the Hindsight API, injects project memory into agent sessions, exposes knowledge tools, and ingests conversations and Git history in the background. Harness-specific installation and adapters are outside this page’s scope; the package’s design is a shared reflect-and-inject core with thin harness entry points [hindsight-integrations/coding-agents/README.md:1-13]().

Sources: `hindsight-integrations/coding-agents/README.md:1-13()`

---

## 1. Configuration layering and `HindsightClient`

### Configuration layers

The package uses a single user-level JSON configuration file, normally `~/.hindsight/coding-agent.json`; `HINDSIGHT_CONFIG` can override its path [hindsight-integrations/coding-agents/src/core/config.ts:39-42](). Configuration is resolved in this order, with later layers taking precedence per field:

1. Built-in defaults.
2. Environment variables, which provide fallback values for containers, CI, and secret managers.
3. The config file’s top-level fields.
4. `harnesses.<name>` overrides for the active harness [hindsight-integrations/coding-agents/src/core/config.ts:1-12]().

The configuration deliberately has no project-local file. The documented rationale is to avoid a repository-controlled configuration surface that could influence memory behavior; per-repository routing is handled through bank resolution, and per-agent variations belong in `harnesses.<name>` [hindsight-integrations/coding-agents/src/core/config.ts:1-12]().

The visible config shape includes server selection (`serverMode`), API URL and token, daemon settings, bank routing, opt-in controls, session retention, retain concurrency, and separate automatic-reflect timeout settings [hindsight-integrations/coding-agents/src/core/config.ts:51-115](). For example, `retainSessions` controls transcript write-back without disabling recall or Git ingestion; `disabled` is the broader off-switch [hindsight-integrations/coding-agents/src/core/config.ts:95-100]().

| Layer or setting | Role |
|---|---|
| Built-in defaults | Baseline behavior when no override is supplied. [hindsight-integrations/coding-agents/src/core/config.ts:1-8]() |
| Environment variables | Fallback configuration for deployment and secret injection. [hindsight-integrations/coding-agents/src/core/config.ts:4-8]() |
| Top-level file fields | User-wide configuration in the single config file. [hindsight-integrations/coding-agents/src/core/config.ts:2-12]() |
| `harnesses.<name>` | Per-agent overrides layered after the file’s top level. [hindsight-integrations/coding-agents/src/core/config.ts:7-12]() |

The configuration file path and daemon defaults are defined in `config.ts`: the default config path is under the user’s home directory, the daemon profile defaults to `coding-agent`, and its port defaults to `9077` [hindsight-integrations/coding-agents/src/core/config.ts:37-48]().

Sources: `hindsight-integrations/coding-agents/src/core/config.ts:1-12()`, `hindsight-integrations/coding-agents/src/core/config.ts:37-48()`, `hindsight-integrations/coding-agents/src/core/config.ts:51-115()`

### `HindsightClient`

`HindsightClient` is the harness-agnostic HTTP client. It uses raw `fetch`, has no SDK dependency, and is shared by harness adapters and the backfill/deepen process [hindsight-integrations/coding-agents/src/core/hindsight.ts:1-7](). Its responsibilities include configuring a bank, retaining memories, reflecting over memory, draining asynchronous operations, and creating knowledge pages.

The client options include `apiUrl`, `apiToken`, `bank`, `project`, `maxParallelRetains`, `observationScopes`, `pageSearchLimit`, `recallOptions`, `tokenProvider`, and `rateLimitPatienceMs` [hindsight-integrations/coding-agents/src/core/hindsight.ts:103-135](). The `USER_AGENT` identifies requests as `hindsight-coding-agents/<package version>` [hindsight-integrations/coding-agents/src/core/hindsight.ts:28-29]().

The default observation scope is `shared` [hindsight-integrations/coding-agents/src/core/hindsight.ts:98-101](). This keeps provenance tags on retained facts while consolidating observations into one untagged scope per bank, rather than fragmenting a repository’s beliefs by agent or source tags [hindsight-integrations/coding-agents/src/core/hindsight.ts:88-101](). The client can also resolve `per_source` locally: it emits the empty scope plus one scope for each distinct `source:` tag, sorted deterministically [hindsight-integrations/coding-agents/src/core/hindsight.ts:79-86]().

Sources: `hindsight-integrations/coding-agents/src/core/hindsight.ts:1-7()`, `hindsight-integrations/coding-agents/src/core/hindsight.ts:28-42()`, `hindsight-integrations/coding-agents/src/core/hindsight.ts:44-135()`

### Configuration-to-client flow

Title: "Configuration layers and shared API client"

```mermaid
flowchart LR
    Defaults["Built-in defaults"] --> Resolve["resolveConfig / config loading"]
    Env["Environment variables"] --> Resolve
    File["~/.hindsight/coding-agent.json"] --> Resolve
    Harness["harnesses.<name>"] --> Resolve
    Resolve --> Bank["deriveBankIdOrSkip"]
    Bank --> Client["HindsightClient"]
    Client --> API["Hindsight HTTP API"]
```

Sources: `hindsight-integrations/coding-agents/src/core/config.ts:1-12()`, `hindsight-integrations/coding-agents/src/core/config.ts:37-48()`, `hindsight-integrations/coding-agents/src/core/hindsight.ts:1-7()`, `hindsight-integrations/coding-agents/src/core/hindsight.ts:103-135()`, `hindsight-integrations/coding-agents/src/core/hook.ts:24-32()`

---

## 2. Bank derivation and repository routing

The package supports static and dynamic bank selection [hindsight-integrations/coding-agents/src/core/config.ts:80-83](). An explicit `bankId` selects a static bank; otherwise, the documented default template is `coding-agent::{gitProject}` [hindsight-integrations/coding-agents/src/core/config.ts:80-83](). The config also exposes `mapPathToBank`, `resolveWorktrees`, and opt-in controls [hindsight-integrations/coding-agents/src/core/config.ts:80-93]().

`mapPathToBank` maps absolute path prefixes to bank IDs, with the longest matching prefix taking precedence [hindsight-integrations/coding-agents/src/core/config.ts:84](). `resolveWorktrees` controls whether worktrees resolve to the main repository’s bank [hindsight-integrations/coding-agents/src/core/config.ts:85](). With `optInOnly` enabled, projects not covered by configured opt-in paths or routing are inert: the package does not create a bank, retain data, or seed it [hindsight-integrations/coding-agents/src/core/config.ts:88-93]().

The shared session-start and deepen entry points call `deriveBankIdOrSkip`; they then apply bank configuration before constructing or using the client [hindsight-integrations/coding-agents/src/core/hook.ts:24-27](), [hindsight-integrations/coding-agents/src/deepen.ts:25-28](), [hindsight-integrations/coding-agents/src/deepen.ts:54-63]().

Sources: `hindsight-integrations/coding-agents/src/core/config.ts:80-93()`, `hindsight-integrations/coding-agents/src/core/hook.ts:24-27()`, `hindsight-integrations/coding-agents/src/deepen.ts:25-28()`, `hindsight-integrations/coding-agents/src/deepen.ts:54-63()`

---

## 3. Session start, prompt hooks, and memory injection

### Session-start lifecycle

`session-start.ts` implements the shared `SessionStart` lifecycle [hindsight-integrations/coding-agents/src/core/session-start.ts:1-21](). It performs a tri-state cold-bank check by listing document IDs: a request failure means the server is unreachable and the next session should retry; a non-empty result means the bank is already warm; an empty result means the bank is cold and background seeding should start [hindsight-integrations/coding-agents/src/core/session-start.ts:15-21]().

The session-start path produces a visible banner naming the bank and describing whether it is learning the repository or tracking its history [hindsight-integrations/coding-agents/src/core/session-start.ts:76-84](). It can include a concise Git sync status [hindsight-integrations/coding-agents/src/core/session-start.ts:86-127]().

Session startup also starts background seed work and prepares knowledge-page context for the agent [hindsight-integrations/coding-agents/src/core/session-start.ts:23-40](). The hook performs seeding itself rather than asking the agent to execute a command, making initialization deterministic and non-blocking [hindsight-integrations/coding-agents/src/core/session-start.ts:7-11]().

Sources: `hindsight-integrations/coding-agents/src/core/session-start.ts:1-21()`, `hindsight-integrations/coding-agents/src/core/session-start.ts:76-127()`

### Prompt hook and automatic injection

`hook.ts` provides a shared runtime for hook-based harnesses [hindsight-integrations/coding-agents/src/core/hook.ts:1-22](). A `HookSpec` supplies the harness name, event parser, optional event acceptance gate, native output wrapper, and optional tool-hook behavior [hindsight-integrations/coding-agents/src/core/hook.ts:61-85](). The common logic is separated into `buildHookOutput`, while `runHook` handles event and process plumbing [hindsight-integrations/coding-agents/src/core/hook.ts:21-23]().

Automatic injection is controlled by the configured source:

| Source | Behavior |
|---|---|
| `reflect` | Runs a bounded synthesis over the bank and injects the result. [hindsight-integrations/coding-agents/src/core/hook.ts:4-10]() |
| `pages` | Searches knowledge pages for the current prompt. [hindsight-integrations/coding-agents/src/core/hook.ts:4-10]() |
| `recall` | Retrieves observations for the prompt without the reflect synthesis step. [hindsight-integrations/coding-agents/src/core/hook.ts:4-10]() |
| `none` | Injects no automatic memory result, leaving retrieval to explicit tools. [hindsight-integrations/coding-agents/src/core/hook.ts:4-10]() |

The hook caches the automatic result per session. Failed and empty results are kept unresolved for a limited number of attempts so a transient first-prompt failure or an uninformative opener does not permanently deprive the session of memory [hindsight-integrations/coding-agents/src/core/hook.ts:117-124](). The failure budget is two attempts; the empty-result budget for pages and recall is five [hindsight-integrations/coding-agents/src/core/hook.ts:102-110]().

Knowledge-page handling is separate from automatic memory-result injection. The runtime describes a page set fetched on a cadence and matched locally against the prompt by section-level lexical scoring [hindsight-integrations/coding-agents/src/core/hook.ts:11-14]().

Title: "Hook event to agent context"

```mermaid
flowchart TD
    Event["HookSpec event"] --> Parse["HookSpec.parse"]
    Parse --> Bank["deriveBankIdOrSkip"]
    Bank --> Start["SessionStart / buildSessionStartContext"]
    Start --> Cold{"Bank document set"}
    Cold -->|Empty| Seed["startBackgroundSeed"]
    Cold -->|Non-empty| Warm["Existing bank"]
    Cold -->|Request failure| Retry["Leave state unset; retry later"]
    Parse --> Prompt["buildHookOutput"]
    Prompt --> Choice{"autoInject source"}
    Choice -->|reflect| Reflect["HindsightClient.reflect"]
    Choice -->|pages| PageSearch["searchKnowledgePages"]
    Choice -->|recall| Recall["recallObservations"]
    Choice -->|none| NoAuto["No automatic result"]
    Reflect --> Cache["session-cache"]
    PageSearch --> Cache
    Recall --> Cache
    Cache --> Emit["HookSpec.emit"]
    NoAuto --> Emit
    Emit --> Context["Harness-native injected context"]
```

Sources: `hindsight-integrations/coding-agents/src/core/hook.ts:1-22()`, `hindsight-integrations/coding-agents/src/core/hook.ts:55-124()`, `hindsight-integrations/coding-agents/src/core/session-start.ts:13-40()`

---

## 4. Knowledge tools, knowledge pages, and missions

### Knowledge tools

The package exposes harness-agnostic knowledge tools, including knowledge-page search and reading, reflect, document ingestion, and initiative capture via `buildKnowledgeTools` [hindsight-integrations/coding-agents/src/core/runtime.ts:88-102](). The agent-facing skill describes `hindsight_search_knowledge_pages` as the first stop for project questions; `hindsight_read_knowledge_page` and `hindsight_list_knowledge_pages` provide page access; `hindsight_reflect` is the deeper retrieval path; and `hindsight_ingest_document` and `hindsight_capture_initiative` write durable material [hindsight-integrations/coding-agents/skill/SKILL.md:29-50]().

### Knowledge pages and missions

Knowledge pages are curated project references, such as architecture, conventions, and in-flight initiatives [hindsight-integrations/coding-agents/README.md:9-13](). `HindsightClient` imports page and mission helpers from `missions.ts`, including `pagesFor`, page-trigger builders, page-scope rules, and retain-extraction types [hindsight-integrations/coding-agents/src/core/hindsight.ts:8-23](). It represents page tree nodes using `KnowledgeNode`, whose optional `description` is the source query and whose optional `trigger` is the effective refresh policy when the server reports it [hindsight-integrations/coding-agents/src/core/hindsight.ts:31-42]().

During background ingestion, the package configures the bank’s missions and retain strategies and creates knowledge pages when the bank does not yet have them [hindsight-integrations/coding-agents/src/deepen.ts:7-18]().

Sources: `hindsight-integrations/coding-agents/src/core/hindsight.ts:8-42()`, `hindsight-integrations/coding-agents/src/deepen.ts:7-18()`, `hindsight-integrations/coding-agents/skill/SKILL.md:29-50()`

---

## 5. Retain hooks, transcript cursors, chat, and Git synchronization

### Transcript write-back and chat ingestion

Session conversations are retained automatically via JSONL transcript representations (`renderSessionJsonl`), where a leading `system` turn carries the `REF-ID` tracer and every turn gets an absolute timestamp [hindsight-integrations/coding-agents/src/core/chat.ts:1-46](). The configuration field `retainSessions` can opt out of transcript retention while leaving recall, Git ingestion, seeding, and memory tools available [hindsight-integrations/coding-agents/src/core/config.ts:96-100]().

The deepen engine imports `ingestChats` from `core/chat.ts` and ingests conversations that are not already represented in the bank [hindsight-integrations/coding-agents/src/deepen.ts:7-12](). Chat history is deduplicated by `chat:<id>` document IDs [hindsight-integrations/coding-agents/src/core/chat.ts:95-108]().

### Git history synchronization

The Git module functions used by deepen include `commitsSince`, `repoNameOf`, `retainCommit`, and `syncGitLog` [hindsight-integrations/coding-agents/src/deepen.ts:25-28](). Session-start logic uses Git-head and Git-log freshness checks to show a short sync state in the banner [hindsight-integrations/coding-agents/src/core/session-start.ts:23-28](), [hindsight-integrations/coding-agents/src/core/session-start.ts:86-127]().

Sources: `hindsight-integrations/coding-agents/src/core/chat.ts:1-46()`, `hindsight-integrations/coding-agents/src/core/config.ts:96-100()`, `hindsight-integrations/coding-agents/src/core/session-start.ts:23-28()`, `hindsight-integrations/coding-agents/src/deepen.ts:7-28()`

---

## 6. Background deepen ingestion engine

`src/deepen.ts` is the background ingestion engine [hindsight-integrations/coding-agents/src/deepen.ts:1-5](). The runtime starts it detached at session start; benchmark and end-to-end paths can also run it directly [hindsight-integrations/coding-agents/src/deepen.ts:3-5](). The process is designed to be idempotent and resumable [hindsight-integrations/coding-agents/src/deepen.ts:7-8]().

The workflow follows these phases:
1. Configure bank missions and retain strategies without resetting existing bank state [hindsight-integrations/coding-agents/src/deepen.ts:8-9]().
2. Ingest conversations not already represented in the bank [hindsight-integrations/coding-agents/src/deepen.ts:10-12]().
3. Seed aggregated commit-message history if it is absent [hindsight-integrations/coding-agents/src/deepen.ts:13]().
4. Progressively ingest individual commits with full diffs, newest first, under a per-run cap (`DIFF_BATCH = 50`) [hindsight-integrations/coding-agents/src/deepen.ts:14-16](), [hindsight-integrations/coding-agents/src/deepen.ts:46]().
5. Drain extraction operations and create knowledge pages if the bank has none [hindsight-integrations/coding-agents/src/deepen.ts:17-18]().

Concurrency is controlled by a per-bank lease in the operating system’s temporary directory (`acquireLease`, `heartbeatLease`, `releaseLease`) [hindsight-integrations/coding-agents/src/deepen.ts:31-35](), [hindsight-integrations/coding-agents/src/deepen.ts:99-117]().

Title: "Idempotent background ingestion"

```mermaid
flowchart TD
    Start["Session start launches deepen"] --> Resolve["Resolve repo, config, and bank"]
    Resolve --> Lease{"Acquire per-bank lease"}
    Lease -->|No lease| Exit["No-op; another run owns bank"]
    Lease -->|Lease acquired| Configure["Configure missions and retain strategies"]
    Configure --> Chats["Ingest missing chat documents"]
    Chats --> GitLog["Seed aggregated commit-message document"]
    GitLog --> Diffs["Deepen newest commits with full diffs"]
    Diffs --> Drain["Drain retain extraction operations"]
    Drain --> Pages["Create knowledge pages if absent"]
    Pages --> Release["Release per-bank lease"]
    Lease --> Heartbeat["Heartbeat while work runs"]
    Heartbeat --> Lease
```

Sources: `hindsight-integrations/coding-agents/src/deepen.ts:1-40()`, `hindsight-integrations/coding-agents/src/deepen.ts:99-117()`

---

## 7. End-to-end concept-to-code map

The package connects project-memory concepts to code entities through a shared core rather than embedding separate memory logic in each harness [hindsight-integrations/coding-agents/README.md:3-7](), [hindsight-integrations/coding-agents/src/core/hindsight.ts:1-7]().

Title: "Natural Language Space to Code Entity Space — runtime memory path"

```mermaid
flowchart LR
    NLRepo["Natural language: memory for this repository"] --> BankCode["deriveBankIdOrSkip"]
    BankCode --> BankConfig["applyBankConfig"]
    BankConfig --> ClientCode["HindsightClient"]
    NLStart["Natural language: initialize session memory"] --> StartCode["buildSessionStartContext"]
    StartCode --> SeedCode["startBackgroundSeed"]
    NLPrompt["Natural language: supply relevant memory before work"] --> HookCode["buildHookOutput"]
    HookCode --> InjectionCode["buildSystemInjection / buildReflectQuery"]
    InjectionCode --> ClientCode
    NLWrite["Natural language: save conversation turns"] --> RetainCode["retain-hook.ts / retain-cursor.ts"]
    RetainCode --> ClientCode
    NLHistory["Natural language: ingest repository history"] --> DeepenCode["src/deepen.ts"]
    DeepenCode --> GitCode["commitsSince / syncGitLog / retainCommit"]
    DeepenCode --> ChatCode["ingestChats"]
    GitCode --> ClientCode
    ChatCode --> ClientCode
```

Sources: `hindsight-integrations/coding-agents/README.md:3-7()`, `hindsight-integrations/coding-agents/src/core/hindsight.ts:1-7()`, `hindsight-integrations/coding-agents/src/core/hook.ts:24-43()`, `hindsight-integrations/coding-agents/src/core/session-start.ts:23-40()`, `hindsight-integrations/coding-agents/src/deepen.ts:25-28()`

Title: "Natural Language Space to Code Entity Space — knowledge and retrieval path"

```mermaid
flowchart LR
    NLDecisions["Natural language: durable project decisions"] --> Chat["core/chat.ts"]
    NLCommits["Natural language: Git history and diffs"] --> Git["core/git.ts"]
    Chat --> Retain["HindsightClient.retain"]
    Git --> Retain
    Retain --> Facts["Hindsight bank memories"]
    Facts --> Missions["core/missions.ts"]
    Missions --> Pages["Knowledge pages"]
    NLQuestion["Natural language: question about project"] --> Prompt["core/hook.ts buildHookOutput"]
    Prompt --> Search["HindsightClient.searchKnowledgePages"]
    Prompt --> Reflect["HindsightClient.reflect"]
    Pages --> Search
    Facts --> Reflect
    Search --> Inject["core/inject.ts"]
    Reflect --> Inject
    Inject --> Agent["Harness-native context"]
```

Sources: `hindsight-integrations/coding-agents/README.md:9-13()`, `hindsight-integrations/coding-agents/src/core/hindsight.ts:8-23()`, `hindsight-integrations/coding-agents/src/core/hook.ts:31-43()`, `hindsight-integrations/coding-agents/src/deepen.ts:25-38()`

---

## References and source boundaries

The package-level documentation and code establish the shared architecture, configuration order, client options, session cold-check, hook behavior, and deepen workflow described above [hindsight-integrations/coding-agents/src/core/config.ts:1-12](), [hindsight-integrations/coding-agents/src/core/hindsight.ts:1-7](), [hindsight-integrations/coding-agents/src/core/hook.ts:1-22](), [hindsight-integrations/coding-agents/src/deepen.ts:1-20]().

Sources: `hindsight-integrations/coding-agents/src/core/config.ts:1-12()`, `hindsight-integrations/coding-agents/src/core/hindsight.ts:1-7()`, `hindsight-integrations/coding-agents/src/core/hook.ts:1-22()`, `hindsight-integrations/coding-agents/src/deepen.ts:1-20()`

---

