<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



This page explains the fundamental concepts that underpin the `json-render` framework. These concepts enable **Generative UI**: dynamic, AI-generated interfaces that remain predictable through strict guardrails and type-safe component catalogs.

The core architecture is divided into several specialized subsystems. For details on specific layers, refer to the child sections below:
- [Schema and Catalog System](#3.1)
- [AI Generation Pipeline](#3.2)
- [Streaming and JSONL Protocol](#3.3)
- [Component Registry](#3.4)
- [State Management](#3.5)
- [Dynamic Props and Expressions](#3.6)
- [Event System and Actions](#3.7)
- [Validation System](#3.8)
- [Visibility and Conditional Rendering](#3.9)
- [Multi-Platform Architecture](#3.10)
- [Directives and Computed Functions](#3.11)

---

## The Generative UI Lifecycle

The framework operates in a continuous loop across four distinct phases: definition, AI generation, streaming/compilation, and rendering.

```mermaid
graph LR
    subgraph "Code Entity Space"
        DS["defineSchema()"]
        DC["defineCatalog()"]
        DR["defineRegistry()"]
    end

    subgraph "Natural Language Space"
        CP["Component Descriptions"]
        AP["Action Descriptions"]
    end

    DS --> DC
    DC -->|"provides types to"| DR
    CP -->|"stored in"| DC
    AP -->|"stored in"| DC
    DC -->|"generates"| SP["System Prompt"]
```
**Sources:** [packages/core/src/schema.ts:1-210]()

### 1. Definition Phase
Developers define the structural grammar using `defineSchema` [packages/core/src/schema.ts:193]() and component vocabularies via `defineCatalog` [packages/core/src/schema.ts:210](). Renderer-specific registries map these abstractions to platform-native implementations.

### 2. AI Generation Phase
Catalogs expose prompt generators (`catalog.prompt()`) that feed LLMs structural constraints and TypeScript-like prop definitions. User requests are merged via `buildUserPrompt` [packages/core/src/prompt.ts:98]() alongside selected edit modes [packages/core/src/edit-modes.ts:222]().

### 3. Streaming & Compilation Phase
Model responses are parsed as streams of RFC 6902 JSON Patches or YAML blocks using `createSpecStreamCompiler` [packages/core/src/index.ts:54]() or transport transformers like `pipeJsonRender` [packages/core/src/index.ts:59]().

### 4. Rendering Phase
Renderers traverse the compiled `Spec` [packages/core/src/index.ts:10](), resolve `PropExpression` types [packages/core/src/index.ts:82](), evaluate `VisibilityCondition` rules [packages/core/src/index.ts:11](), and execute bound actions.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Spec["Spec Object"]
        Store["StateStore"]
        RDR["Renderer Component"]
        RE["resolveElementProps()"]
        EV["evaluateVisibility()"]
    end

    Spec -->|"defines structure"| RDR
    Store -->|"provides data to"| RE
    Store -->|"triggers"| EV
    RE -->|"injects props into"| Comp["Platform Component"]
    EV -->|"toggles"| Comp
```
**Sources:** [packages/core/src/index.ts:8-19](), [packages/core/src/index.ts:88-92]()

---

## Core Data Structures

### The Spec
The `Spec` [packages/core/src/index.ts:10]() is the serialized representation of the UI tree, using a flat map structure to optimize incremental updates via JSON Pointers.

| Property | Type | Description |
| :--- | :--- | :--- |
| `root` | `string` | The ID of the top-level element. |
| `elements` | `Record<string, FlatElement>` | Map of all UI components by their unique ID. |
| `state` | `Record<string, unknown>` | Optional initial data model for the UI session. |

**Sources:** [packages/core/src/index.ts:8-10]()

---

## Architectural Subsystems

### 3.1 Schema and Catalog System
The schema builder (`defineSchema`) and catalog factory (`defineCatalog`) establish the structural contract between the LLM and the renderer. Using Zod schemas, developers define strict runtime validation rules and auto-generate prompt documentation. For details, see [Schema and Catalog System](#3.1).

**Sources:** [packages/core/src/schema.ts:1-210]()

### 3.2 AI Generation Pipeline
The pipeline manages the flow from `catalog.prompt()` generation to LLM provider execution, supporting both standalone JSONL generation and conversational inline modes. For details, see [AI Generation Pipeline](#3.2).

**Sources:** [packages/core/src/schema.ts:195-210]()

### 3.3 Streaming and JSONL Protocol
Real-time rendering is driven by RFC 6902 JSON Patches sent over incremental streams. Utilities like `createSpecStreamCompiler` and `pipeJsonRender` handle progressive spec reconstruction. For details, see [Streaming and JSONL Protocol](#3.3).

**Sources:** [packages/core/src/index.ts:48-62]()

### 3.4 Component Registry
Registries map abstract string component types defined in catalogs to concrete platform implementations, ensuring type safety and modular architecture. For details, see [Component Registry](#3.4).

**Sources:** [packages/core/src/index.ts:195-210]()

### 3.5 State Management
State is managed path-wise using RFC 6901 JSON Pointers. The `StateStore` interface abstracts state operations, allowing seamless integration with external stores like Redux, Zustand, Jotai, or XState. For details, see [State Management](#3.5).

**Sources:** [packages/core/src/index.ts:18-19]()

### 3.6 Dynamic Props and Expressions
Props can evaluate expressions dynamically at runtime, including state references (`$state`), list iteration scopes (`$item`, `$index`), computed functions (`$computed`), and template strings (`$template`). For details, see [Dynamic Props and Expressions](#3.6).

**Sources:** [packages/core/src/index.ts:81-92]()

### 3.7 Event System and Actions
Actions handle component interactions through an event emission pattern (`on` / `emit`). Built-in actions manage state mutations, while custom actions execute application logic and support cascading watchers. For details, see [Event System and Actions](#3.7).

**Sources:** [packages/core/src/index.ts:104-150]()

### 3.8 Validation System
Form elements support declarative validation via field registration, custom validation functions, and validation timing triggers (`validateOn`), orchestrated by `ValidationProvider`. For details, see [Validation System](#3.8).

**Sources:** [packages/core/src/index.ts:152-171]()

### 3.9 Visibility and Conditional Rendering
UI elements can be conditionally displayed using structured visibility conditions supporting comparison operators (`eq`, `neq`, `gt`, etc.) and logical combinators evaluated by `VisibilityProvider`. For details, see [Visibility and Conditional Rendering](#3.9).

**Sources:** [packages/core/src/index.ts:11-17](), [packages/core/src/index.ts:68-78]()

### 3.10 Multi-Platform Architecture
Because specs are pure JSON, the exact same generated interface can target web browsers, mobile devices via React Native, PDF documents, emails, terminal apps, or 3D environments. For details, see [Multi-Platform Architecture](#3.10).

**Sources:** [packages/core/src/index.ts:8-10]()

### 3.11 Directives and Computed Functions
The `@json-render/directives` package provides built-in utilities (formatting, math, string manipulation, and internationalization) that plug directly into `$computed` expression handlers. For details, see [Directives and Computed Functions](#3.11).

**Sources:** [packages/core/src/index.ts:94-101]()

---

