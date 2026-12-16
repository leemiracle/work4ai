<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · page 8 SDK Package · fetched 2026-11-22 -->

# SDK Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdk/guides/embedded-override-mode.mdx](docs/sdk/guides/embedded-override-mode.mdx)
- [docs/sdk/guides/persistence.mdx](docs/sdk/guides/persistence.mdx)
- [docs/sdk/guides/querying-and-editing.mdx](docs/sdk/guides/querying-and-editing.mdx)
- [docs/sdk/guides/undo-redo-and-patches.mdx](docs/sdk/guides/undo-redo-and-patches.mdx)
- [packages/core/src/parsers/gsapParserAcorn.ts](packages/core/src/parsers/gsapParserAcorn.ts)
- [packages/core/src/parsers/gsapWriterAcorn.ts](packages/core/src/parsers/gsapWriterAcorn.ts)
- [packages/parsers/src/hfIdAssignment.ts](packages/parsers/src/hfIdAssignment.ts)
- [packages/parsers/src/hfIds.parseCount.test.ts](packages/parsers/src/hfIds.parseCount.test.ts)
- [packages/parsers/src/hfIds.test.ts](packages/parsers/src/hfIds.test.ts)
- [packages/parsers/src/hfIds.ts](packages/parsers/src/hfIds.ts)
- [packages/parsers/src/htmlParser.test.ts](packages/parsers/src/htmlParser.test.ts)
- [packages/parsers/src/htmlParser.ts](packages/parsers/src/htmlParser.ts)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/sdk/src/document.ts](packages/sdk/src/document.ts)
- [packages/sdk/src/engine/apply-patches.ts](packages/sdk/src/engine/apply-patches.ts)
- [packages/sdk/src/engine/model.ts](packages/sdk/src/engine/model.ts)
- [packages/sdk/src/engine/mutate.gsap.test.ts](packages/sdk/src/engine/mutate.gsap.test.ts)
- [packages/sdk/src/engine/mutate.test.ts](packages/sdk/src/engine/mutate.test.ts)
- [packages/sdk/src/engine/mutate.ts](packages/sdk/src/engine/mutate.ts)
- [packages/sdk/src/engine/patches.ts](packages/sdk/src/engine/patches.ts)
- [packages/sdk/src/index.ts](packages/sdk/src/index.ts)
- [packages/sdk/src/session.subcomp.test.ts](packages/sdk/src/session.subcomp.test.ts)
- [packages/sdk/src/session.template.test.ts](packages/sdk/src/session.template.test.ts)
- [packages/sdk/src/session.test.ts](packages/sdk/src/session.test.ts)
- [packages/sdk/src/session.timings.test.ts](packages/sdk/src/session.timings.test.ts)
- [packages/sdk/src/session.ts](packages/sdk/src/session.ts)
- [packages/sdk/src/types.ts](packages/sdk/src/types.ts)

</details>



## Purpose and Scope

`@hyperframes/sdk` is HyperFrames’ headless, framework-neutral composition editing engine. It provides a typed API for opening and editing composition documents, with adapter interfaces that let a host application choose how to persist changes and connect a preview. The package depends on `@hyperframes/core`, `@hyperframes/parsers`, and `linkedom` [packages/sdk/package.json:2-4]()[packages/sdk/package.json:86-90](). This page summarizes the package’s role and integration boundaries; implementation details belong in the child pages.

Sources: [packages/sdk/package.json:2-4](), [packages/sdk/package.json:86-90]()

---

## Purpose and Scope of `@hyperframes/sdk`

The SDK exports `openComposition()` and the `Composition` interface, along with edit, document, patch, and adapter types [packages/sdk/src/index.ts:1-21]()[packages/sdk/src/index.ts:51-65](). Its session implementation maintains an editable document and supports local history and persistence wiring; embedded callers can instead supply overrides and use the SDK’s patches while the host owns state [packages/sdk/src/session.ts:1-8]().

Choose the interface that matches the task:

| Interface | Best fit | Boundary |
|---|---|---|
| CLI (`hyperframes`) | Command-line project and workflow tasks | Refer to the CLI documentation for commands and orchestration. |
| SDK (`@hyperframes/sdk`) | Programmatic composition editing | Session API, edit operations, and host-provided integration adapters [packages/sdk/src/index.ts:1-21]()[packages/sdk/src/index.ts:51-65](). |
| Player (`@hyperframes/player`) | Browser playback and embedding | Separate package; it is not presented here as an SDK dependency. |

Sources: [packages/sdk/src/index.ts:1-21](), [packages/sdk/src/index.ts:51-65]()

---

## Session-Based Composition Model

A session is opened through `openComposition()` and represented by the exported `Composition` interface [packages/sdk/src/index.ts:19-21]()[packages/sdk/src/index.ts:51-52](). Internally, the SDK parses a mutable document using `linkedom`; `parseMutable()` stamps IDs before parsing, and the live DOM is the mutable backing store [packages/sdk/src/engine/model.ts:1-6]()[packages/sdk/src/engine/model.ts:34-39](). The session can connect persistence and preview adapters, maintain overrides, and attach history and a persistence queue [packages/sdk/src/session.ts:101-165]().

The session exposes typed editing methods and an operation-dispatch model. Batching accumulates forward and inverse patches, and the session records override state at the outer batch boundary for restoration if the batch throws [packages/sdk/src/session.ts:136-143](). For details, see [Composition Session and Mutation Engine](#8.1).

### Diagram: Session Concepts Mapped to SDK Entities

```mermaid
flowchart LR
  Host["Host application"] -->|"opens"| openComposition["openComposition()"]
  openComposition -->|"creates"| CompositionImpl["CompositionImpl"]
  CompositionImpl -->|"mutates"| ParsedDocument["ParsedDocument"]
  ParsedDocument -->|"contains"| linkedomDocument["linkedom Document"]
  CompositionImpl -->|"accepts"| EditOp["EditOp"]
  EditOp -->|"handled by"| applyOp["applyOp()"]
  applyOp -->|"emits"| JsonPatchOp["JsonPatchOp"]
  CompositionImpl -->|"can attach"| HistoryModule["HistoryModule"]
  CompositionImpl -->|"can attach"| PersistQueueModule["PersistQueueModule"]
```

Sources: [packages/sdk/src/session.ts:101-165](), [packages/sdk/src/engine/model.ts:17-39](), [packages/sdk/src/types.ts:104-133](), [packages/sdk/src/engine/mutate.ts:107-110]()

---

## Edit Operations (`EditOp`) and Mutation Engine

`EditOp` is a discriminated union of edits with explicit targets for element operations; its types include style, text, attribute, timing, structure, variable, and GSAP operations [packages/sdk/src/types.ts:104-166](). The mutation engine applies operations to the parsed document and returns forward and inverse RFC 6902 patches [packages/sdk/src/engine/mutate.ts:3-8]()[packages/sdk/src/engine/mutate.ts:107-110](). The session also imports mutation and validation functions as part of its editing pipeline [packages/sdk/src/session.ts:33-38]().

The SDK provides a `can()` result type for operation checks, and the mutation engine defines a stable error code for unsupported operations [packages/sdk/src/types.ts:93-102]()[packages/sdk/src/engine/mutate.ts:154-165](). For details, see [Composition Session and Mutation Engine](#8.1).

Sources: [packages/sdk/src/types.ts:93-102](), [packages/sdk/src/types.ts:104-166](), [packages/sdk/src/engine/mutate.ts:3-8](), [packages/sdk/src/engine/mutate.ts:107-110](), [packages/sdk/src/engine/mutate.ts:154-165]()

---

## SDK Adapters: Persistence and Preview Integration

Adapter interfaces keep storage and preview concerns outside the core editing API. The SDK exports `PersistAdapter` and `PreviewAdapter` types, and its entry point exports memory, headless, and iframe-preview adapter factories; filesystem support is available through a separate package subpath [packages/sdk/src/index.ts:60-70]()[packages/sdk/package.json:22-40]().

At session creation, persistence, preview, and override-set options can be supplied. The session connects preview selection events to session selection state, while standalone sessions can attach history and a persistence queue [packages/sdk/src/session.ts:67-84]()[packages/sdk/src/session.ts:145-165](). For details, see [SDK Adapters and Integration Patterns](#8.2).

### Diagram: Adapter and Host Integration Mapped to SDK Entities

```mermaid
flowchart LR
  Host["Host application"] -->|"supplies options to"| openComposition["openComposition()"]
  openComposition -->|"creates"| CompositionImpl["CompositionImpl"]
  CompositionImpl -->|"uses"| PersistAdapter["PersistAdapter"]
  CompositionImpl -->|"uses"| PreviewAdapter["PreviewAdapter"]
  PersistAdapter -->|"implemented by"| createMemoryAdapter["createMemoryAdapter()"]
  PersistAdapter -->|"implemented by"| fsSubpath["@hyperframes/sdk/adapters/fs"]
  PreviewAdapter -->|"implemented by"| createHeadlessAdapter["createHeadlessAdapter()"]
  PreviewAdapter -->|"implemented by"| createIframePreviewAdapter["createIframePreviewAdapter()"]
  CompositionImpl -->|"embedded state input"| OverrideSet["OverrideSet"]
```

Sources: [packages/sdk/src/index.ts:60-70](), [packages/sdk/package.json:22-40](), [packages/sdk/src/session.ts:67-84](), [packages/sdk/src/session.ts:145-165]()

---

## When to Use SDK vs CLI vs Player

| Interface | Role | Use it when |
|---|---|---|
| CLI (`hyperframes`) | Command-line interface | You need a command-oriented project workflow. |
| SDK (`@hyperframes/sdk`) | Composition editing engine | Your application needs to query or mutate compositions through a session API [packages/sdk/src/index.ts:1-21]()[packages/sdk/src/index.ts:51-65](). |
| Player (`@hyperframes/player`) | Playback and embedding package | Your application needs the Player package’s browser playback functionality. |

The SDK is the editing layer in this comparison, not a command runner or playback component. Its package metadata exposes the main SDK entry point and adapter subpaths [packages/sdk/package.json:16-46](). The `sdk-playground` is a place to explore SDK usage; the supplied source excerpts do not establish its implementation details.

Sources: [packages/sdk/package.json:16-46](), [packages/sdk/src/index.ts:1-21](), [packages/sdk/src/index.ts:51-65]()

---

## Further Reading and Child Pages

- **8.1 Composition Session and Mutation Engine** — Details on `openComposition()`, the `Composition` interface, the `EditOp` pipeline, the linkedom document model, validation, patches, GSAP editing, and transactional batching.
- **8.2 SDK Adapters and Integration Patterns** — Details on persistence and preview adapters, embedded override mode, undo/redo, persistence coalescing, and integration patterns.

Sources: [packages/sdk/src/index.ts:1-21](), [packages/sdk/src/index.ts:51-65](), [packages/sdk/src/session.ts:67-84](), [packages/sdk/src/session.ts:136-165]()

---

# Summary

`@hyperframes/sdk` provides a session-oriented API for editing HyperFrames compositions independently of a UI framework. Its document and mutation engine connect to optional persistence and preview adapters, allowing a host application to own integration choices. Use the child pages for session internals and adapter patterns [packages/sdk/package.json:2-4]()[packages/sdk/src/index.ts:51-70]().

Sources: [packages/sdk/package.json:2-4](), [packages/sdk/src/index.ts:51-70]()

---

