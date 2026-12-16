<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 6 Sources and Channels · fetched 2026-11-19 -->

# Sources and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/sources.spec.ts](tests/sources.spec.ts)

</details>



The Sources and Channels subsystem serves as the plugin framework bridging external collaboration platforms (such as Feishu and GitHub) to the core single-writer orchestration engine. It defines a pluggable architecture where individual platform integrations are encapsulated as `SourceKind` implementations [src/sources/kind.ts:85](), managed dynamically by the `SourceRegistry` [src/sources/registry.ts:13](), and exposed to safe application contexts via `SourceContext` [src/sources/host.ts:31]().

As a parent page, this document outlines the high-level boundaries of the source subsystem. For detailed technical implementations, see the child pages:
- [Source Registry and Host Contract](#6.1)
- [Feishu Integration](#6.2)
- [GitHub Integration](#6.3)

---

## 6.1 Source Registry and Host Contract

The `SourceRegistry` manages installed `SourceKind` plugins, validates their configurations against Zod schemas, tracks instance health through the `HealthBoard`, and implements the `SourceScope` interface required by the core engine [src/sources/registry.ts:10](). Each plugin declares its own configuration schema, user interface fields, health entry identifiers, and optional outbound channel or thread context readers [src/sources/kind.ts:85]().

The `SourceContext` interface isolates platform plugins from direct database access, providing scoped access to state storage, thread metadata, ticket binding utilities, notification outboxes, and health reporting [src/sources/host.ts:31]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        SR["SourceRegistry (src/sources/registry.ts:13)"] -->|manages| SK["SourceKind (src/sources/kind.ts:85)"]
        SK -->|supplies| SC["SourceContext (src/sources/host.ts:31)"]
        SC -->|reports health to| HB["HealthBoard (src/infra/health.ts)"]
        SK -->|defines channel| CH["SourceChannel (src/sources/kind.ts:46)"]
        SK -->|defines context| TC["ThreadContext (src/sources/kind.ts:65)"]
    end
```
Sources: [src/sources/registry.ts:13-35](), [src/sources/kind.ts:85-102](), [src/sources/host.ts:31-66]()

For detailed information on instance lifecycles, health reporting rules, polling helpers, and host contracts, see [Source Registry and Host Contract](#6.1).

---

## 6.2 Feishu Integration

The Feishu platform integration (`feishuKind`) connects the orchestration engine to Feishu chat groups and direct messages via subprocess wrappers and event subscription loops. It handles incoming webhook events, backfills thread messages, normalizes conversation attachments, and manages thread-specific channel messaging [tests/sources.spec.ts:3]() [tests/sources.spec.ts:6]().

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
        FEI["Feishu Webhook or CLI"] -->|consumes events| FK["feishuKind (src/sources/feishu.ts)"]
        FK -->|reads thread| TC["ThreadContext (src/sources/kind.ts:65)"]
        FK -->|sends reply| CH["SourceChannel (src/sources/kind.ts:46)"]
    end
```
Sources: [tests/sources.spec.ts:3-7](), [src/sources/kind.ts:46-75]()

For detailed information on the Feishu event consumption loop, thread reading, image attachments, and skill documentation, see [Feishu Integration](#6.2).

---

## 6.3 GitHub Integration

The GitHub platform integration (`githubKind`) bridges repository events—such as issues, pull requests, comments, and CI workflow runs—into the orchestrator's trigger evaluation loop [tests/sources.spec.ts:8]() [tests/sources.spec.ts:11](). It executes periodic polling rounds, observes pull request lifecycles, and interacts with GitHub APIs through configured command-line tools.

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
        GHE["GitHub Webhook or API"] -->|polls rounds| GK["githubKind (src/sources/github.ts)"]
        GK -->|creates trigger| ENG["Engine (src/core/index.ts)"]
        GK -->|claims pull| TCK["Ticket (src/core/model.ts)"]
    end
```
Sources: [tests/sources.spec.ts:8-12](), [src/sources/registry.ts:46-49]()

For detailed information on polling passes, notification ingestion, pull request observation, and repository context handling, see [GitHub Integration](#6.3).

---

