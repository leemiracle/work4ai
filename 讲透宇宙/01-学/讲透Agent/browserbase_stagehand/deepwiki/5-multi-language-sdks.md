<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 5 Multi-Language SDKs · fetched 2026-11-13 -->

# Multi-Language SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/integrations/core/package.json](packages/integrations/core/package.json)
- [packages/integrations/eve/package.json](packages/integrations/eve/package.json)
- [packages/integrations/mastra/package.json](packages/integrations/mastra/package.json)
- [packages/integrations/vercel-ai/package.json](packages/integrations/vercel-ai/package.json)
- [packages/sdk-go/cdp_client.go](packages/sdk-go/cdp_client.go)
- [packages/sdk-go/cdp_client_test.go](packages/sdk-go/cdp_client_test.go)
- [packages/sdk-go/package.json](packages/sdk-go/package.json)
- [packages/sdk-go/runtime_compatibility.go](packages/sdk-go/runtime_compatibility.go)
- [packages/sdk-go/runtime_compatibility_test.go](packages/sdk-go/runtime_compatibility_test.go)
- [packages/sdk-go/sdk_version.gen.go](packages/sdk-go/sdk_version.gen.go)
- [packages/sdk-python/package.json](packages/sdk-python/package.json)
- [packages/sdk-python/pyproject.toml](packages/sdk-python/pyproject.toml)
- [packages/sdk-python/src/stagehand/__init__.py](packages/sdk-python/src/stagehand/__init__.py)
- [packages/sdk-python/src/stagehand/cdp_client.py](packages/sdk-python/src/stagehand/cdp_client.py)
- [packages/sdk-python/tests/test_cdp_client.py](packages/sdk-python/tests/test_cdp_client.py)
- [packages/sdk-python/uv.lock](packages/sdk-python/uv.lock)
- [packages/sdk-ts/package.json](packages/sdk-ts/package.json)
- [packages/sdk-ts/src/cdpClient.ts](packages/sdk-ts/src/cdpClient.ts)
- [packages/sdk-ts/src/index.ts](packages/sdk-ts/src/index.ts)
- [packages/sdk-ts/src/runtimeCompatibility.ts](packages/sdk-ts/src/runtimeCompatibility.ts)
- [packages/sdk-ts/tests/cdpClient.test.ts](packages/sdk-ts/tests/cdpClient.test.ts)
- [packages/sdk-ts/tests/cdpClientLifecycle.test.ts](packages/sdk-ts/tests/cdpClientLifecycle.test.ts)

</details>



## Purpose and Scope

Stagehand v4 is a protocol-first browser automation framework that provides native SDKs for **TypeScript**, **Python**, and **Go** [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5](). While each SDK adopts idiomatic patterns suited to its host language—such as `asyncio` concurrency patterns in Python or generics and structs in Go—they maintain rigorous functional parity by interacting with the browser extension runtime through a shared JSON-RPC protocol layer [CHANGELOG.md:18-20]().

This page provides a high-level overview of the multi-language SDK architecture and parity strategy. Detailed language-specific documentation and parity tooling are available in dedicated child pages:
- [TypeScript SDK](#5.1) — Reference implementation: exports, browser factories, `Stagehand.create()`, Zod schemas, `experimentalBatch()`, and `AISdkClient` [packages/sdk-ts/package.json:2-3]().
- [Python SDK](#5.2) — Asyncio API, Pydantic models, browser factories, installation, configuration, and examples [packages/sdk-python/pyproject.toml:2-3]().
- [Go SDK](#5.3) — Generic `Extract[T]()`, idiomatic Go patterns, browser factories, embedded extension assets, examples, and generation pipeline [packages/sdk-go/sdk_version.gen.go:3-5]().
- [SDK Parity and Protocol Generation](#5.4) — Protocol-driven parity, `generate:python`/`generate:go` commands, `ast-grep` parity rules (`sdk-parity`, `rpc-parity`, `example-parity`), `oxlint` rules, and schema-registry tests [CHANGELOG.md:18-20]().

Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Multi-Language Architecture & Code Mapping

Stagehand’s design cleanly separates AI-driven browser automation primitives (`act`, `extract`, `observe`, `experimentalBatch`) from the low-level browser driver and runtime. Each SDK acts as a thin wrapper that sends commands over the unified protocol layer to the extension runtime in the browser [CHANGELOG.md:18-20]().

### Natural Language Space to Code Entity Space: Core Actions

This diagram bridges natural language inputs and semantic intents with their corresponding code entities in each SDK, illustrating the symmetry of command APIs across TypeScript, Python, and Go.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Act["\"click the login button\""]
        NL_Extract["\"extract the product price\""]
    end

    subgraph "TypeScript_SDK"
        TS_SH["\"Stagehand.create()\""]
        TS_Act["\"stagehand.act()\""]
        TS_Ext["\"stagehand.extract()\""]
    end

    subgraph "Python_SDK"
        PY_SH["\"Stagehand.create()\""]
        PY_Act["\"stagehand.act()\""]
        PY_Ext["\"stagehand.extract()\""]
    end

    subgraph "Go_SDK"
        GO_SH["\"stagehand.Create()\""]
        GO_Act["\"client.Act()\""]
        GO_Ext["\"stagehand.Extract[T]()\""]
    end

    NL_Act --> TS_Act
    NL_Act --> PY_Act
    NL_Act --> GO_Act

    NL_Extract --> TS_Ext
    NL_Extract --> PY_Ext
    NL_Extract --> GO_Ext
```
Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

### Natural Language Space to Code Entity Space: Observation and Batch Operations

Here we show how natural language intents for element discovery and batch execution map to specific SDK methods that implement observation and batch routines.

```mermaid
graph TD
    subgraph "Natural_Language_Space_2"
        NL_Obs["\"discover actionable elements\""]
        NL_Batch["\"execute multiple steps in batch\""]
    end

    subgraph "TypeScript_SDK_2"
        TS_Obs["\"stagehand.observe()\""]
        TS_Batch["\"experimentalBatch()\""]
    end

    subgraph "Python_SDK_2"
        PY_Obs["\"stagehand.observe()\""]
        PY_Batch["\"stagehand.batch()\""]
    end

    subgraph "Go_SDK_2"
        GO_Obs["\"client.Observe()\""]
        GO_Batch["\"client.Batch()\""]
    end

    NL_Obs --> TS_Obs
    NL_Obs --> PY_Obs
    NL_Obs --> GO_Obs

    NL_Batch --> TS_Batch
    NL_Batch --> PY_Batch
    NL_Batch --> GO_Batch
```
Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Language-Specific Paradigms

While the Stagehand SDKs faithfully replicate the same browser automation features, they each leverage the conventions, concurrency models, and type systems native to their language ecosystem [packages/sdk-ts/package.json:45-50](), [packages/sdk-python/pyproject.toml:7-12]().

| Feature                | TypeScript SDK                     | Python SDK                        | Go SDK                                  |
|------------------------|----------------------------------|---------------------------------|----------------------------------------|
| **Concurrency Model**   | `async/await` (Promises)          | `async/await` (`asyncio`)        | `context.Context` with goroutines      |
| **Schema Validation**   | `Zod` schemas                    | `Pydantic` models               | `JSON struct tags` and Go generics     |
| **Entry Point Creation**| `Stagehand.create()`              | `Stagehand.create()`             | `stagehand.Create()`                    |
| **Version Tracking**    | `package.json`                   | `pyproject.toml`                 | `sdk_version.gen.go`                    |

These language-tailored idioms allow seamless integration into existing projects with idiomatic error handling, type safety, and asynchronous control flow.

Sources: [packages/sdk-ts/package.json:45-50](), [packages/sdk-python/pyproject.toml:7-12](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Protocol-Driven Parity

The multi-language parity is enforced by generating code from a single canonical protocol schema file (`stagehand.v4.json`). This JSON schema defines all commands, types, and protocols that the SDKs implement.

An automated build step (`just generate`) produces language-specific client code in each SDK package. Static analysis with `ast-grep` checks parity rules such as `sdk-parity`, `rpc-parity`, and `example-parity`. Additionally, custom linting rules in `rules/` (`oxlint`) and schema-registry tests verify alignment across implementations.

```mermaid
graph LR
    Schema["\"stagehand.v4.json\""]
    Generator["\"just generate\""]

    subgraph "SDK_Implementations"
        TS_Impl["\"packages/sdk-ts\""]
        PY_Impl["\"packages/sdk-python\""]
        GO_Impl["\"packages/sdk-go\""]
    end

    Schema --> Generator
    Generator --> TS_Impl
    Generator --> PY_Impl
    Generator --> GO_Impl

    TS_Impl <-->|"ast-grep parity check"| PY_Impl
    TS_Impl <-->|"ast-grep parity check"| GO_Impl
```
Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

This protocol-first approach guarantees that new features and protocol changes propagate automatically with consistent behavior and interfaces across all three major programming languages.

Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Summary and Child Page Links

Stagehand v4’s multi-language SDKs provide a standardized automation experience with idiomatic bindings for TypeScript, Python, and Go. Their strict parity is maintained through protocol-driven code generation and rigorous static analysis tooling.

For detailed guidance on using each SDK and their unique features, consult the dedicated sections:
- [TypeScript SDK](#5.1) — Explore the primary SDK implementation (`@browserbasehq/stagehand`), including browser factories, `Stagehand.create()`, Zod validation, batch API, and AI client [packages/sdk-ts/package.json:2-3]().
- [Python SDK](#5.2) — Learn about the asynchronous `asyncio` API, Pydantic models, installation process, configuration, and use cases [packages/sdk-python/pyproject.toml:2-3]().
- [Go SDK](#5.3) — Discover Go idiomatic patterns using generics, embedded extension assets, browser factories, and example workflows [packages/sdk-go/sdk_version.gen.go:3-5]().
- [SDK Parity and Protocol Generation](#5.4) — Understand the code generation pipeline, parity enforcement tools, and schema registry tests that ensure uniform behavior [CHANGELOG.md:18-20]().

Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

