<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 21 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



This glossary defines the core terminology, technical abstractions, and domain-specific concepts used throughout the `json-render` framework. It serves as a reference for engineers to understand the mapping between high-level Generative UI concepts and their specific implementations in the codebase.

## Core Concepts

### Catalog
A **Catalog** is the central definition of "what" the AI can generate. It acts as a contract between the LLM and the application, defining available components, their property schemas (via Zod), and allowed actions.
*   **Implementation**: Defined using `defineCatalog` [packages/core/src/schema.ts:83-105]() in `@json-render/core`.
*   **Role**: Used to generate system prompts for LLMs via `catalog.prompt()` [packages/core/src/schema.ts:96]() and to provide type-safe validation for incoming specs via `catalog.validate()` [packages/core/src/schema.ts:99]().
*   **Sources**: [README.md:47-78](), [packages/core/src/schema.ts:82-104]()

### Spec (UI Specification)
A **Spec** is the JSON (or YAML) data structure that represents a UI tree. It follows a flat format to optimize for streaming and random access.
*   **Structure**: Contains a `root` element ID and an `elements` map where keys are IDs and values are element definitions (type, props, children). [packages/core/src/schema.test.ts:10-22]()
*   **Sources**: [README.md:152-166](), [packages/core/src/index.ts:7-10]()

### Registry
While the Catalog defines the *interface*, the **Registry** defines the *implementation*. It maps component names from the Catalog to actual platform-specific components (e.g., React components, Vue components).
*   **Implementation**: Created via `defineRegistry` in platform renderer packages [README.md:89-94]().
*   **Sources**: [README.md:83-104]()

### StateStore
An interface that abstracts state management, allowing `json-render` to work with internal state or external libraries (Redux, Zustand, etc.).
*   **Interface**: Manages state mutations, subscriptions, and snapshots. [packages/core/src/index.ts:18-19]()
*   **Adapters**: Created via `createStateStore` [packages/core/src/index.ts:65-66]() and provided in packages like `@json-render/redux`, `@json-render/zustand`, and `@json-render/xstate`.
*   **Sources**: [packages/core/src/index.ts:18-19](), [packages/core/src/index.ts:65-66]()

### Generative UI
The overarching concept behind `json-render`. It refers to the process where AI generates user interfaces from natural language prompts, constrained by predefined components and actions. This ensures predictable and safe output within guardrails.
*   **Purpose**: To enable dynamic, personalized UI generation without sacrificing reliability.
*   **Sources**: [README.md:3-5](), [README.md:41-43]()

---

## Technical Mapping: Logic to Code

The following diagram bridges the natural language concepts of the Generative UI pipeline to the specific code entities in the repository.

### Pipeline Data Flow
```mermaid
graph TD
    UserPrompt[""UserPrompt""] --> UserPromptBuilder[""buildUserPrompt()""]
    CatalogDef[""defineCatalog()""] --> PromptGen[""catalog.prompt()""]
    PromptGen --> AIResponse[""AIResponse""]
    AIResponse --> UIStreamHook[""useUIStream()""]
    UIStreamHook --> SpecStreamCompiler[""createSpecStreamCompiler()""]
    SpecStreamCompiler --> SpecObject[""SpecObject""]
    SpecObject --> RendererComponent[""Renderer""]
    RegistryDef[""defineRegistry()""] --> RendererComponent
```
Sources: [README.md:47-114](), [packages/core/src/index.ts:51-62](), [packages/core/src/index.ts:212-216](), [packages/core/src/schema.ts:83-105]()

---

## Expressions and Bindings

### PropExpression
Special objects in a Spec that allow props or visibility to be dynamic rather than static. These are resolved at runtime.
*   **`$state`**: Resolves a value from the `StateStore` using a JSON pointer. [packages/core/src/index.ts:81-85]()
*   **`$item` / `$index`**: Used within repeat scopes to access the current iteration's data or index. [packages/core/src/index.ts:81-85]()
*   **`$computed`**: Executes a registered computed function at runtime. [packages/core/src/index.ts:81-85]()
*   **`$template`**: String interpolation for state values. [packages/core/src/index.ts:81-85]()
*   **Sources**: [packages/core/src/index.ts:81-85](), [skills/core/SKILL.md:100-102]()

### Two-Way Binding
Allows UI components to write values back to the state automatically.
*   **`$bindState`**: Maps a component's internal change event directly to a state path for two-way binding. [skills/core/SKILL.md:100-102]()
*   **`$bindItem`**: Similar to `$bindState` but specifically for binding to a field of an item within a `repeat` scope. [skills/core/SKILL.md:100-102]()
*   **Implementation**: Resolved by property resolution helpers like `resolveBoundProp` or `resolveBindings`. [packages/core/src/index.ts:87-92]()
*   **Sources**: [packages/core/src/index.ts:87-92](), [skills/core/SKILL.md:100-102]()

### Directives
Pre-built or custom functions that can be used within `$computed` expressions to perform common data transformations or logic.
*   **Package**: `@json-render/directives` provides built-in directives like `$format`, `$math`, `$concat`, `$count`, `$truncate`, `$pluralize`, `$join`, and `$t`. [README.md:147]()
*   **Implementation**: Registered via `createDirectiveRegistry` and evaluated using `defineDirective`. [packages/core/src/index.ts:94-101]()
*   **Sources**: [README.md:147](), [packages/core/src/index.ts:94-101]()

---

## Streaming and Wire Formats

### JSONL (JSON Lines) / SpecStream
The default streaming protocol where the AI outputs a sequence of JSON objects representing RFC 6902 JSON Patches that modify the Spec incrementally.
*   **Implementation**: Handled by `createSpecStreamCompiler` and `applySpecStreamPatch`. [packages/core/src/index.ts:48-62]()
*   **Sources**: [packages/core/src/index.ts:24-33](), [packages/core/src/index.ts:48-62]()

### YAML Wire Format
An alternative to JSONL that uses YAML fences (`yaml-spec`, `yaml-patch`, `yaml-edit`) for better LLM readability and surgical refinement.
*   **Package**: `@json-render/yaml` and prompt generators. [apps/web/lib/docs-navigation.ts:116](), [packages/yaml/src/prompt.ts:9-21]()
*   **Sources**: [apps/web/lib/docs-navigation.ts:116](), [packages/yaml/src/prompt.ts:9-21]()

### Generation Modes
| Mode | Description |
| :--- | :--- |
| **Standalone** | The LLM outputs only the UI Spec/Patches. [packages/core/src/schema.ts:141-147]() |
| **Inline** | The LLM outputs a mix of natural language text and UI Specs. [packages/core/src/schema.ts:141-147]() |
*   **Sources**: [packages/core/src/schema.ts:141-147]()

---

## Architecture Entity Mapping

This diagram associates system behaviors with specific functions and files in the monorepo.

### System Architecture
```mermaid
graph LR
    SchemaDef[""defineSchema()""] --> SpecValidator[""validateSpec()""]
    EditModeLogic[""buildEditInstructions()""] --> SchemaDef
    PromptBuilder[""buildUserPrompt()""] --> ReactRenderer[""Renderer""]
    StateManagement[""createStateStore()""] --> ReactRenderer
    StreamProcess[""createSpecStreamCompiler()""] --> ReactRenderer
    PropResolution[""resolveElementProps()""] --> ReactRenderer
```
Sources: [README.md:119-151](), [packages/core/src/schema.ts:1-77](), [packages/core/src/index.ts:179-212](), [packages/core/src/index.ts:218-231](), [packages/core/src/index.ts:88-92](), [packages/core/src/index.ts:65-66]()

---

## Validation and Guardrails

### Auto-Fix
A mechanism that detects common LLM errors in the generated Spec and corrects them before rendering.
*   **Implementation**: `autoFixSpec` in `@json-render/core`. [packages/core/src/index.ts:179-181]()
*   **Sources**: [packages/core/src/index.ts:179-181]()

### Field Validation
Component-level validation logic that runs on triggers like `blur`, `change`, or `submit`.
*   **Functions**: Configured via `ValidationConfig` and validation check functions. [packages/core/src/index.ts:153-171]()
*   **Sources**: [packages/core/src/index.ts:153-171]()

### Watchers
Elements can watch specific state paths and trigger defined actions when values change.
*   **Structure**: Defined alongside element definitions in schema specifications. [packages/core/src/schema.test.ts:10-22]()
*   **Sources**: [packages/core/src/schema.test.ts:10-22]()

### Edit Modes
Strategies for multi-turn spec refinement, allowing the AI to modify existing UIs surgically.
*   **Strategies**: `patch` (RFC 6902), `merge` (RFC 7396), and `diff`. [packages/core/src/schema.ts:2()]-[packages/core/src/schema.ts:3()], [packages/core/src/index.ts:221-231]()
*   **Sources**: [packages/core/src/schema.ts:2-3](), [packages/core/src/index.ts:221-231]()