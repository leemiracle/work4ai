<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 5 @json-render/react · fetched 2026-11-19 -->

# @json-render/react

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dashboard/components/widget.tsx](examples/dashboard/components/widget.tsx)
- [examples/dashboard/lib/render/registry.tsx](examples/dashboard/lib/render/registry.tsx)
- [examples/dashboard/lib/render/renderer.tsx](examples/dashboard/lib/render/renderer.tsx)
- [packages/react/src/index.ts](packages/react/src/index.ts)

</details>



`@json-render/react` is the primary React renderer for the json-render ecosystem. It provides the runtime components, hooks, and providers needed to render JSON specifications as interactive React component trees. This package implements the rendering layer for web applications, consuming specs produced by the AI generation pipeline and managing state, validation, event handling, and streaming.

For details on specific sub-topics, see:
- [defineRegistry and Renderer](#5.1) — Document `defineRegistry` for React, the `Renderer` component, and basic usage patterns. Cover `ElementRenderer`, `React.memo` optimization, and the rendering lifecycle.
- [Streaming Hooks](#5.2) — Document `useUIStream`, `useChatUI`, `useJsonRenderMessage` hooks for AI integration. Cover Vercel AI SDK integration, message parts handling, and streaming state management.
- [Context Providers](#5.3) — Document `StateProvider`, `ValidationProvider`, `ActionProvider`, `VisibilityProvider`, `JSONUIProvider`. Cover provider composition, controlled vs uncontrolled modes, and the provider tree order.
- [React Hooks](#5.4) — Document `useStateStore`, `useStateValue`, `useActions`, `useAction`, `useIsVisible`, `useFieldValidation`, `useBoundProp`. Cover two-way binding patterns and hook composition.
- [@json-render/shadcn](#5.5) — Document the shadcn/ui component library integration with pre-built components. Cover the catalog vs main entrypoint split, server-safe imports, and component customization.

**Sources:** [packages/react/package.json:2-5](), [packages/react/src/index.ts:1-109]()

---

## Package Architecture

The React renderer bridges the gap between the platform-agnostic `@json-render/core` and the React component model. It uses a provider-based architecture to inject state management and action execution into the component tree.

### Entity Mapping: Natural Language to Code

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["UI Specification"]
        ["Component Definitions"]
        ["Implementation Mapping"]
        ["Application State"]
        ["Event Handlers"]
    end

    subgraph "CodeEntitySpace (@json-render/react)"
        UI_SPEC["Spec Interface (ReactSpec)"]
        DEF_CAT["defineCatalog()"]
        DEF_REG["defineRegistry()"]
        S_PROV["StateProvider"]
        A_PROV["ActionProvider"]
        RENDER["Renderer Component"]
    end

    ["UI Specification"] -.-> UI_SPEC
    ["Component Definitions"] -.-> DEF_CAT
    ["Implementation Mapping"] -.-> DEF_REG
    ["Application State"] -.-> S_PROV
    ["Event Handlers"] -.-> A_PROV
    RENDER -.-> UI_SPEC
    RENDER -.-> DEF_REG

    style DEF_REG stroke-width:2px
    style RENDER stroke-width:2px
```

**Diagram: Mapping Concepts to Code Entities**

**Sources:** [packages/react/src/renderer.tsx:92-101](), [packages/react/src/schema.ts:47-55]()

---

## Core Rendering API

The rendering process starts with a `Catalog` (the "contract") and a `Registry` (the "implementation").

### defineRegistry and Renderer
The `defineRegistry` function creates a type-safe mapping between the catalog's abstract components and actual React components [packages/react/src/renderer.tsx:77-88](). The `Renderer` component then takes a `Spec` and this `Registry` to build the UI [packages/react/src/renderer.tsx:84-89](). The renderer handles the flat element map format, resolving the `root` element and its children recursively.

For details, see [defineRegistry and Renderer](#5.1).

**Sources:** [packages/react/src/renderer.tsx:75-91]()

---

## State and Logic Providers

`@json-render/react` relies on a nested provider stack to handle the dynamic nature of Generative UI.

### Context Providers
The framework includes several specialized providers to manage different aspects of the UI:
- **`StateProvider`**: Manages the JSON state model using a `StateStore`. It supports an internal store or an external one for controlled mode [packages/react/src/index.ts:2-9]().
- **`ActionProvider`**: Handles event execution and provides handlers for actions, including built-in actions [packages/react/src/index.ts:20-28]().
- **`ValidationProvider`**: Manages form field registration and cross-field validation logic [packages/react/src/index.ts:30-38]().
- **`VisibilityProvider`**: Controls conditional rendering by evaluating visibility conditions against the current state [packages/react/src/index.ts:11-17]().

For details, see [Context Providers](#5.3).

**Sources:** [packages/react/src/index.ts:1-44]()

### React Hooks
A comprehensive set of hooks allows custom components to interact with the renderer's internals:
- **`useStateStore`**: Direct access to the underlying state store for state reading and writing operations [packages/react/src/index.ts:4-5]().
- **`useFieldValidation`**: Connects a component to the validation system for real-time feedback [packages/react/src/index.ts:34]().
- **`useBoundProp`**: Simplifies two-way binding for inputs by managing state synchronization via bindings [packages/react/src/index.ts:97]().

For details, see [React Hooks](#5.4).

**Sources:** [packages/react/src/index.ts:1-109]()

---

## AI and Streaming Integration

One of the core strengths of the React renderer is its first-class support for streaming AI responses using spec patch streams.

### Streaming Hooks
The package provides hooks to handle the complexity of receiving streams and progressively updating the `Spec` in real-time.
- **`useUIStream`**: High-level hook for managing AI UI generation streams [packages/react/src/index.ts:95]().
- **`useChatUI`**: Integrated hook for conversational UI generation workflows [packages/react/src/index.ts:96]().

For details, see [Streaming Hooks](#5.2).

**Sources:** [packages/react/src/index.ts:95-101]()

---

## Execution Flow

The following diagram illustrates how a user interaction triggers an action that updates the state and re-renders the UI within the React ecosystem.

```mermaid
sequenceDiagram
    participant C as "Component (Registry)"
    participant R as "ElementRenderer"
    participant AP as "ActionProvider"
    participant SP as "StateProvider"

    Note over C: User clicks button
    C->>R: emit("press")
    R->>AP: executeAction(ActionBinding)
    Note over AP: Built-in handlers (e.g. setState)
    AP->>SP: store.set("/path", value)
    SP-->>R: useSyncExternalStore (re-render)
    R->>R: resolveElementProps()
    R->>C: Updated Props
```

**Diagram: Interaction and State Update Flow**

**Sources:** [packages/react/src/index.ts:20-28](), [packages/react/src/index.ts:2-9]()

---

