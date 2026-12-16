<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 6 Local Execution Engines · fetched 2026-11-16 -->

# Local Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-engine/src/registry.rs](crates/ai-engine/src/registry.rs)
- [docs/ADD-AN-ENGINE.md](docs/ADD-AN-ENGINE.md)

</details>



This page provides an overview of local model execution within the workspace via `craft-ai-engine`. Local execution engines allow applications to run models directly on the user's hardware using weights files (e.g., via engines like Candle or Burn), bridging local execution capabilities with the standard `Provider` and `AiClient` lifecycles.

For deep technical details, implementation specifics, and guides, refer to the child pages:
- **Engine Registry and Runners** ([Engine Registry and Runners](#6.1)) — Details on `EngineRegistry`, `ModelRunner`, `RunContext`, `job.rs`, provider bridging, testing helpers, and adding a new engine.
- **Feature Catalogue and Recipes** ([Feature Catalogue and Recipes](#6.2)) — Details on `craft-ai-features`, Wasm-safe tool catalogues, recipes (size, SHA, source, licence), setup steps, options, and engine requirements.
- **Custom and Third-Party Tools** ([Custom and Third-Party Tools](#6.3)) — Details on adopting custom tools, declarations, conformance tests, third-party integration, and custom connections/sources.

Sources: `crates/ai-engine/src/registry.rs:1-13`, `docs/ADD-AN-ENGINE.md:1-13`

---

## 6.1 Engine Registry and Runners

The local engine subsystem is anchored by `EngineRegistry`, which serves as a centralized collection of available model runners (`[crates/ai-engine/src/registry.rs:10-13]()`). App launchers or host environments register runners into an `EngineRegistry`, which is then supplied to the provider factory (`[docs/ADD-AN-ENGINE.md:112-119]()`).

A `ModelRunner` defines metadata for a model, its capabilities, input roles, and how to load its weights into a `LoadedModel` instance (`[docs/ADD-AN-ENGINE.md:16-42]()`). Execution occurs via `LoadedModel::run`, which interacts with `RunContext` to handle cancellation and progress reporting (`[docs/ADD-AN-ENGINE.md:46-56]()`). The testing utility `check_runner` provides a shared conformance harness to validate runner lifecycles, cancellation, and error handling (`[docs/ADD-AN-ENGINE.md:64-99]()`).

For detailed implementation patterns, provider bridging, and instructions on adding an engine, see [Engine Registry and Runners](#6.1).

```mermaid
title "Local Model Execution to Code Entities"
graph TD
    A["NaturalLanguage: "RegisterEngine""] --> B["CodeEntity: EngineRegistry::register()"]
    B --> C["CodeEntity: ModelRunner::load()"]
    C --> D["CodeEntity: LoadedModel::run()"]
    D --> E["CodeEntity: RunContext::check_cancelled()"]
    D --> F["CodeEntity: RunContext::progress()"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

Sources: `crates/ai-engine/src/registry.rs:1-94`, `docs/ADD-AN-ENGINE.md:1-127`

---

## 6.2 Feature Catalogue and Recipes

The `craft-ai-features` crate maintains the tool catalogue and declarative recipes required to expose models and tools to the application layer. Recipes specify metadata including file size, SHA hashes, source URLs, licensing details, setup steps, optional configurations, and execution engine requirements (`[docs/ADD-AN-ENGINE.md:124-126]()`).

To surface a local model in the UI launcher, a corresponding `NativeRoute` pointing to the engine name and model ID must be registered in the feature catalogue (`[docs/ADD-AN-ENGINE.md:124-126]()`). 

For complete documentation on Wasm-safe tool catalogues, recipe structures, and setup workflows, see [Feature Catalogue and Recipes](#6.2).

Sources: `docs/ADD-AN-ENGINE.md:124-126`

---

## 6.3 Custom and Third-Party Tools

Extending the system beyond built-in models involves adopting custom and third-party tools. This includes authoring custom tool declarations, executing conformance tests against runner implementations, configuring custom connection adapters, and integrating external data sources.

The architecture ensures that third-party integrations adhere to the same contract boundaries as core engine models, maintaining uniform handling of capabilities, request validation, and error translation.

For guidance on adopting tools, running conformance checks, and setting up custom connections, see [Custom and Third-Party Tools](#6.3).

Sources: `docs/ADD-AN-ENGINE.md:1-127`

```mermaid
title "Local Engine Integration Architecture"
graph TD
    Registry["EngineRegistry"] --> Runner["ModelRunner"]
    Runner --> Loaded["LoadedModel"]
    Loaded --> Context["RunContext"]
    FeatureCat["Feature Catalogue"] --> Recipe["Model Recipe"]
    Recipe --> NativeRoute["NativeRoute"]

    style Registry fill:none,stroke:#000,stroke-width:1px
    style Runner fill:none,stroke:#000,stroke-width:1px
    style Loaded fill:none,stroke:#000,stroke-width:1px
    style Context fill:none,stroke:#000,stroke-width:1px
    style FeatureCat fill:none,stroke:#000,stroke-width:1px
    style Recipe fill:none,stroke:#000,stroke-width:1px
    style NativeRoute fill:none,stroke:#000,stroke-width:1px
```

Sources: `crates/ai-engine/src/registry.rs:10-81`, `docs/ADD-AN-ENGINE.md:16-56`, `docs/ADD-AN-ENGINE.md:124-126`

---

