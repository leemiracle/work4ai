<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 6 Other Web Renderers · fetched 2026-11-19 -->

# Other Web Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/src/schema.ts](packages/image/src/schema.ts)
- [packages/ink/src/schema.ts](packages/ink/src/schema.ts)
- [packages/react-email/src/schema.ts](packages/react-email/src/schema.ts)
- [packages/react-native/src/schema.ts](packages/react-native/src/schema.ts)
- [packages/react-pdf/src/schema.ts](packages/react-pdf/src/schema.ts)
- [packages/solid/src/schema.ts](packages/solid/src/schema.ts)
- [packages/svelte/src/schema.ts](packages/svelte/src/schema.ts)

</details>



This page documents the alternative renderers provided by `json-render` for environments outside of standard React DOM: `@json-render/vue`, `@json-render/svelte`, `@json-render/solid`, and `@json-render/ink`. These packages share the core architecture, catalog contracts, state management, and expression systems of the framework while tailoring their rendering pipelines to framework-specific reactive primitives and output targets.

For details on the primary React renderer, see [@json-render/react](#5).

---

## Overview

While React is the primary web target, the `json-render` ecosystem is platform-agnostic at its core. The framework supports multiple web and terminal environments through dedicated packages:

| Package | Framework / Target | Primary Reactivity Model | Key Code Entity |
|---------|--------------------|--------------------------|-----------------|
| `@json-render/vue` | Vue 3 | Composition API / `ref` / `computed` | `defineRegistry` [packages/vue/src/renderer.ts:82-82]() |
| `@json-render/svelte` | Svelte 5 | Runes (`$state`, `$derived`) | `defineRegistry` [packages/svelte/src/schema.ts:10-54]() |
| `@json-render/solid` | SolidJS | Signals and Accessors (`createSignal`, `createMemo`) | `defineRegistry` [packages/solid/src/schema.ts:10-54]() |
| `@json-render/ink` | Terminal (Node.js TUI) | React Hooks + Ink Primitives (`Box`, `Text`) | `defineRegistry` [packages/ink/src/schema.ts:9-52]() |

All alternative renderers consume the same standardized Spec wire format (`{ root, elements }`) defined in schemas like `[packages/solid/src/schema.ts:10-31]()`, `[packages/svelte/src/schema.ts:10-31]()`, and `[packages/ink/src/schema.ts:11-30]()`.

### Architecture Comparison

```mermaid
graph TB
    subgraph "Core Abstractions"
        CATALOG["defineCatalog (@json-render/core)"]
        SPEC["Spec Wire Format (root, elements)"]
    end
    
    subgraph "Vue Renderer (@json-render/vue)"
        V_REG["defineRegistry"]
        V_RENDER["Renderer.ts"]
    end
    
    subgraph "Svelte Renderer (@json-render/svelte)"
        S_REG["defineRegistry"]
        S_RENDER["Renderer.ts"]
    end
    
    subgraph "Solid Renderer (@json-render/solid)"
        SO_REG["defineRegistry"]
        SO_RENDER["Renderer.tsx"]
    end

    subgraph "Ink Renderer (@json-render/ink)"
        I_REG["defineRegistry"]
        I_RENDER["Renderer.tsx"]
    end

    CATALOG --> V_REG & S_REG & SO_REG & I_REG
    SPEC --> V_RENDER & S_RENDER & SO_RENDER & I_RENDER
```

Sources: [packages/solid/src/schema.ts:10-31](), [packages/svelte/src/schema.ts:10-31](), [packages/ink/src/schema.ts:9-30]()

---

## Multi-Renderer Spec Compatibility

The following diagram bridges natural language interface descriptions to code entities across different target renderers, demonstrating how a single generated spec maps to framework-specific component implementations via shared registries.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        PROMPT["AI Prompt / LLM Generation"]
    end

    subgraph "Code Entity Space"
        SPEC["Spec JSON / YAML"]
        CORE_SCHEMA["defineSchema (@json-render/core)"]
    end

    subgraph "Target Renderers"
        V_RENDER["Vue Renderer"]
        S_RENDER["Svelte Renderer"]
        SO_RENDER["Solid Renderer"]
        I_RENDER["Ink Renderer"]
    end

    PROMPT --> SPEC
    CORE_SCHEMA --> SPEC
    SPEC --> V_RENDER & S_RENDER & SO_RENDER & I_RENDER
```

Sources: [packages/solid/src/schema.ts:10-98](), [packages/svelte/src/schema.ts:10-98](), [packages/ink/src/schema.ts:9-93]()

---

## 6.1. Vue Renderer

The `@json-render/vue` package implements a Vue 3 renderer that maps JSON component specifications to Vue component trees using the Composition API. It integrates with Vue's reactivity system to handle dynamic props, two-way bindings via `$bindState`, and event emissions.

For detailed configuration, composables (`useStateStore`, `useActions`), and component patterns, see [Vue Renderer](#6.1).

Sources: [packages/vue/src/renderer.ts:1-100]()

---

## 6.2. Svelte Renderer

The `@json-render/svelte` package provides a Svelte renderer built specifically for Svelte 5. It leverages Svelte 5 Runes (`$state` and `$derived`) to manage streaming JSON patches and reactive prop resolution efficiently. It includes integration with `defineRegistry` and supports the standard catalog schema [packages/svelte/src/schema.ts:10-98]().

For detailed Svelte 5 integration patterns and rune-based reactivity models, see [Svelte Renderer](#6.2).

Sources: [packages/svelte/src/schema.ts:10-98]()

---

## 6.3. SolidJS Renderer

The `@json-render/solid` package enables generative UI rendering inside SolidJS applications. Solid utilizes fine-grained reactivity with signals and memos instead of virtual DOM diffing. The package provides `defineRegistry`, reactive accessors via `useStateValue`, and built-in actions like `setState`, `pushState`, `removeState`, and `validateForm` [packages/solid/src/schema.ts:56-76]().

For detailed instructions on Solid providers, signals, and fine-grained updates, see [SolidJS Renderer](#6.3).

Sources: [packages/solid/src/schema.ts:10-98]()

---

## 6.4. @json-render/ink — Terminal Renderer

The `@json-render/ink` package adapts the `json-render` framework for command-line interfaces using `ink`. It translates JSON specifications into terminal elements like `Box`, `Text`, and custom TUI controls. It defines terminal-specific layout rules (such as compact vertical flows and monospace padding constraints) in its schema [packages/ink/src/schema.ts:83-91]() and standard built-in actions [packages/ink/src/schema.ts:54-70]().

For detailed terminal component catalogs, TUI hooks, and interactive CLI patterns, see [@json-render/ink — Terminal Renderer](#6.4).

Sources: [packages/ink/src/schema.ts:9-93]()

---

