<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 4 @json-render/core · fetched 2026-11-19 -->

# @json-render/core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



`@json-render/core` is the foundational package that provides the platform-agnostic abstractions, type system, and utilities that all json-render renderers depend on. It defines the schema and catalog system for component registration, the JSONL streaming protocol for progressive UI generation, JSON Pointer utilities for state manipulation, and AI prompt generation for constraining LLM outputs.

For renderer-specific implementations, see [@json-render/react](#5) for `@json-render/react`, [Other Web Renderers](#6) for other web renderers, and [@json-render/react-native](#7) for `@json-render/react-native`. For state management concepts that leverage the core `StateStore` interface, see [State Management](#3.5).

---

## Package Structure

The core package is organized into several logical subsystems that work together to enable AI-driven UI generation with guardrails:

### Core Architecture Flow

```mermaid
graph TB
    subgraph "Schema_Catalog_System"
        SCHEMA["defineSchema() [packages/core/src/schema.ts]"]
        CATALOG["defineCatalog() [packages/core/src/schema.ts]"]
        SCHEMA --> CATALOG
    end
    
    subgraph "Prompt_Generation"
        PROMPT["catalog.prompt() [packages/core/src/schema.ts]"]
        USER_PROMPT["buildUserPrompt() [packages/core/src/prompt.ts]"]
        CATALOG --> PROMPT
    end
    
    subgraph "Type_System"
        TYPES["Spec, UIElement, StateStore [packages/core/src/types.ts]"]
        INFER["InferSpec, InferCatalogComponents [packages/core/src/schema.ts]"]
        SCHEMA --> INFER
    end
    
    subgraph "Streaming_Protocol"
        COMPILER["createSpecStreamCompiler() [packages/core/src/types.ts]"]
        PARSER["createMixedStreamParser() [packages/core/src/types.ts]"]
        TRANSFORM["createJsonRenderTransform() [packages/core/src/types.ts]"]
        COMPILER --> PARSER
        PARSER --> TRANSFORM
    end
    
    subgraph "JSON_Pointer_Utilities"
        POINTER["getByPath(), setByPath() [packages/core/src/types.ts]"]
        PATCH["applySpecStreamPatch() [packages/core/src/types.ts]"]
        POINTER --> PATCH
    end
    
    subgraph "State_Props"
        STATE["StateStore [packages/core/src/state-store.ts]"]
        PROPS["resolvePropValue() [packages/core/src/props.ts]"]
        VISIBILITY["evaluateVisibility() [packages/core/src/visibility.ts]"]
    end
    
    subgraph "Validation"
        SPEC_VAL["validateSpec() [packages/core/src/spec-validator.ts]"]
        FIELD_VAL["runValidation() [packages/core/src/validation.ts]"]
    end
    
    CATALOG --> Streaming_Protocol
    Streaming_Protocol --> PATCH
    POINTER --> STATE
    TYPES --> STATE
    TYPES --> PROPS
```

Sources: [packages/core/src/index.ts:1-229](), [packages/core/src/schema.ts:8-105]()

---

## Schema Builder API

The schema system defines the grammar of json-render specifications — how specs and catalogs are structured. It uses a builder pattern to create type-safe, composable schema definitions via `defineSchema`.

For details, see [Schema Builder API](#4.1).

### SchemaBuilder Primitives

The `SchemaBuilder` interface provides methods to construct the shape of both the AI-generated `spec` and the `catalog` requirements.

| Method | Purpose | File Pointer |
|--------|---------|--------------|
| `string()` | String type | [packages/core/src/schema.ts:11-11]() |
| `number()` | Number type | [packages/core/src/schema.ts:13-13]() |
| `boolean()` | Boolean type | [packages/core/src/schema.ts:15-15]() |
| `array(item)` | Array of type | [packages/core/src/schema.ts:17-17]() |
| `object(shape)` | Object with shape | [packages/core/src/schema.ts:19-21]() |
| `record(value)` | Map with value type | [packages/core/src/schema.ts:23-23]() |
| `ref(path)` | Reference to catalog key | [packages/core/src/schema.ts:29-29]() |
| `propsOf(path)` | Props from catalog entry | [packages/core/src/schema.ts:31-31]() |
| `map(shape)` | Named entries with shared shape | [packages/core/src/schema.ts:33-35]() |

Sources: [packages/core/src/schema.ts:9-38]()

---

## Catalog API

A `Catalog` is an instance created from a `Schema` that provides the specific vocabulary (components and actions) available to the AI. It is the primary interface for generating prompts and validating incoming specs.

For details, see [Catalog API](#4.2).

### Core Catalog Methods

| Method | Role | File Pointer |
|--------|------|--------------|
| `prompt()` | Generates the system prompt for the LLM | [packages/core/src/schema.ts:96-96]() |
| `jsonSchema()` | Exports the spec structure as JSON Schema | [packages/core/src/schema.ts:98-98]() |
| `validate()` | Checks if a spec matches the catalog definitions | [packages/core/src/schema.ts:100-100]() |
| `zodSchema()` | Returns a Zod object for runtime validation | [packages/core/src/schema.ts:102-102]() |

Sources: [packages/core/src/schema.ts:83-105]()

---

## SpecStream Processing

SpecStream is the JSONL-based streaming protocol used to transmit UI updates. Instead of sending a full JSON object, the system sends RFC 6902 JSON Patch operations line-by-line.

For details, see [SpecStream Processing](#4.3).

### Streaming Logic Association

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        LLM_TEXT["LLM Output Text Stream"]
        PROSE["Conversational Prose"]
        JSONL["JSONL Patch Lines"]
    end

    subgraph "Code_Entity_Space"
        PARSER["createMixedStreamParser() [packages/core/src/types.ts]"]
        COMPILER["createSpecStreamCompiler() [packages/core/src/types.ts]"]
        TRANSFORM["createJsonRenderTransform() [packages/core/src/types.ts]"]
        PATCH_OP["PatchOp [packages/core/src/types.ts]"]
    end

    LLM_TEXT --> TRANSFORM
    TRANSFORM --> PARSER
    PARSER --> PROSE
    PARSER --> JSONL
    JSONL --> COMPILER
    COMPILER --> PATCH_OP
```

Sources: [packages/core/src/index.ts:45-59](), [packages/core/src/types.ts:21-32]()

---

## JSON Pointer Utilities

The core package includes a complete implementation of RFC 6901 (JSON Pointer) and RFC 6902 (JSON Patch) to allow fine-grained state and UI manipulation.

For details, see [JSON Pointer Utilities](#4.4).

| Function | Description | File Pointer |
|----------|-------------|--------------|
| `getByPath` | Retrieves a value from an object using a pointer | [packages/core/src/index.ts:40-40]() |
| `setByPath` | Sets a value at a pointer, creating intermediate objects | [packages/core/src/index.ts:41-41]() |
| `addByPath` | Implements RFC 6902 "add" (inserts into arrays) | [packages/core/src/index.ts:42-42]() |
| `removeByPath`| Implements RFC 6902 "remove" | [packages/core/src/index.ts:43-43]() |

Sources: [packages/core/src/index.ts:40-43]()

---

## Validation and Auto-Fix

Beyond structural Zod validation, the core package provides tools to identify and repair common issues in AI-generated specs, such as broken parent-child references.

For details, see [Validation and Auto-Fix](#4.5).

- **`validateSpec`**: Performs deep structural and integrity checks. [packages/core/src/index.ts:177-177]()
- **`autoFixSpec`**: Attempts to repair a broken spec (e.g., removing references to missing elements). [packages/core/src/index.ts:177-177]()

Sources: [packages/core/src/spec-validator.ts:1-178]()

---

## Type System and Utilities

The core package uses TypeScript's advanced features to provide full type safety from the catalog definition through to the renderer.

For details, see [Type System and Utilities](#4.6).

### Inference Helpers

```typescript
// Type inference examples
type Components = InferCatalogComponents<typeof myCatalog>;
type ButtonProps = InferComponentProps<typeof myCatalog, "Button">;
type ActionParams = InferActionParams<typeof myCatalog, "submit">;
```

Sources: [packages/core/src/schema.ts:199-205]()

---

## buildUserPrompt and Prompt Construction

Prompting is not just about the system message. The `buildUserPrompt` utility helps construct the user's message by combining the raw request with context and current state.

For details, see [buildUserPrompt and Prompt Construction](#4.7).

- **`buildUserPrompt`**: Merges user requests with optional data context. [packages/core/src/index.ts:212-212]()
- **`buildEditUserPrompt`**: Constructs messages for multi-turn refinement. [packages/core/src/index.ts:226-226]()
- **`buildEditInstructions`**: Generates instructions for modifying an existing UI spec. [packages/core/src/index.ts:225-225]()

Sources: [packages/core/src/prompt.ts:1-98](), [packages/core/src/edit-modes.ts:1-229]()

---

