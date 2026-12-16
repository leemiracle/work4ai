<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 13 State Management Adapters · fetched 2026-11-19 -->

# State Management Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/package.json](packages/image/package.json)
- [packages/jotai/package.json](packages/jotai/package.json)
- [packages/react-pdf/package.json](packages/react-pdf/package.json)
- [packages/redux/package.json](packages/redux/package.json)
- [packages/shadcn/package.json](packages/shadcn/package.json)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/xstate/package.json](packages/xstate/package.json)
- [packages/zustand/package.json](packages/zustand/package.json)

</details>



State management adapters enable integration between json-render's internal state system and external state management libraries. By implementing the `StateStore` interface, adapters allow Redux, Zustand, Jotai, XState, and other state management solutions to serve as the single source of truth for UI state in json-render applications.

For information about the core state management concepts and the `StateStore` interface, see [State Management](#3.5). For details on using state in specific renderers, see [@json-render/react](#5), [Other Web Renderers](#6), or other renderer packages.

---

## Overview

The json-render ecosystem provides official state management adapters that bridge popular state libraries to the `StateStore` interface:

| Package | State Library | Adapter Factory |
|---------|---------------|-----------------|
| `@json-render/redux` | Redux / Redux Toolkit | `reduxStateStore` |
| `@json-render/zustand` | Zustand | `zustandStateStore` |
| `@json-render/jotai` | Jotai | `jotaiStateStore` |
| `@json-render/xstate` | XState Store | `xstateStoreStateStore` |

Each adapter implements the same `StateStore` interface, enabling **controlled mode** where the external store becomes the authoritative state container. When a `store` is provided to a renderer or provider (such as `StateProvider`), the `initialState` and `onStateChange` props are ignored, and all state operations flow through the external store.

Sources: [packages/redux/package.json:2-5](), [packages/zustand/package.json:2-5](), [packages/jotai/package.json:2-5](), [packages/xstate/package.json:2-5]()

---

## Redux Adapter

The `@json-render/redux` package provides integration with Redux and Redux Toolkit (RTK) stores. It uses the `reduxStateStore` factory to create a `StateStore` that interacts with a Redux slice.

### Key Features
- **Slice Configuration**: Allows mapping json-render state updates to specific Redux actions via the `dispatch` option.
- **RTK Integration**: Seamlessly works with `configureStore` and `createSlice` [packages/redux/package.json:58-62]().
- **Time Travel**: Redux DevTools integration works automatically as all updates go through the Redux dispatcher.

For implementation details and configuration options, see [Redux Adapter](#13.1).

Sources: [packages/redux/package.json:2-5](), [packages/redux/package.json:58-62]()

---

## Zustand Adapter

The `@json-render/zustand` package provides integration with Zustand stores. It uses the `zustandStateStore` factory to wrap vanilla stores.

### Key Features
- **Vanilla Store Support**: Requires Zustand v5+ and works with the vanilla store implementation [packages/zustand/package.json:45-47]().
- **Selectors and Updaters**: Supports a `selector` to pick a nested slice and an `updater` to apply changes back to the store.
- **Reactivity**: Automatically subscribes to store changes to trigger json-render UI updates.

For implementation details and configuration options, see [Zustand Adapter](#13.2).

Sources: [packages/zustand/package.json:2-5](), [packages/zustand/package.json:45-47]()

---

## Jotai Adapter

The `@json-render/jotai` package provides integration with Jotai atoms. It uses the `jotaiStateStore` factory to bridge a Jotai `store` and a specific `atom` to the json-render lifecycle.

### Key Features
- **Atom-Based State**: Maps a single `WritableAtom` to the json-render state tree.
- **Store Injection**: Allows passing a custom Jotai `store` instance to share state with a standard Jotai `<Provider>`.
- **Fine-grained Updates**: Leverages Jotai's subscription model for efficient rendering.

For implementation details and configuration options, see [Jotai Adapter](#13.3).

Sources: [packages/jotai/package.json:2-5](), [packages/jotai/package.json:45-47]()

---

## XState Adapter

The `@json-render/xstate` package provides integration with XState Store (specifically `@xstate/store` v3+). It uses the `xstateStoreStateStore` factory to integrate event-driven state logic with json-render.

### Key Features
- **XState v5 Integration**: Built for the latest XState ecosystem [packages/xstate/package.json:8-11]().
- **Actor-Based State**: Maps json-render state updates to an `@xstate/store` atom [packages/xstate/package.json:46-48]().
- **Type Safety**: Inherits `StateModel` types from the XState store definition.

For implementation details and configuration options, see [XState Adapter](#13.4).

Sources: [packages/xstate/package.json:8-11](), [packages/xstate/package.json:46-48]()

---

## Adapter Architecture

The following diagram illustrates how adapters bridge the "Natural Language Space" (user actions/AI generation) to the "Code Entity Space" (specific store implementations).

### System Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AI["AI Generation / User Prompt"]
        ACTION["User Interaction (e.g. click)"]
    end

    subgraph "json-render Core"
        SPEC["UI Spec"]
        CORE_STORE["StateStore Interface"]
    end

    subgraph "CodeEntitySpace"
        REDUX_ADAPTER["@json-render/redux<br/>reduxStateStore()"]
        ZUSTAND_ADAPTER["@json-render/zustand<br/>zustandStateStore()"]
        JOTAI_ADAPTER["@json-render/jotai<br/>jotaiStateStore()"]
        XSTATE_ADAPTER["@json-render/xstate<br/>xstateStoreStateStore()"]
    end

    AI --> SPEC
    ACTION --> CORE_STORE
    CORE_STORE -.-> REDUX_ADAPTER
    CORE_STORE -.-> ZUSTAND_ADAPTER
    CORE_STORE -.-> JOTAI_ADAPTER
    CORE_STORE -.-> XSTATE_ADAPTER

    REDUX_ADAPTER --> REDUX_STORE["Redux Store"]
    ZUSTAND_ADAPTER --> ZUSTAND_STORE["Zustand StoreApi"]
    JOTAI_ADAPTER --> JOTAI_ATOM["Jotai WritableAtom"]
    XSTATE_ADAPTER --> XSTATE_STORE["XState Store Atom"]
```

Sources: [packages/redux/package.json:2-5](), [packages/zustand/package.json:2-5](), [packages/jotai/package.json:2-5](), [packages/xstate/package.json:2-5]()

---

## Platform Availability

Adapters are platform-agnostic and can be used across various renderers. Whether rendering to a web browser, a mobile app via React Native, or a static PDF, the same state adapter can be used to provide data.

### Cross-Platform State Integration
```mermaid
graph LR
    subgraph "Adapters"
        ADAPT["StateStore Adapters"]
    end

    subgraph "WebRenderers"
        REACT["@json-render/react"]
        VUE["@json-render/vue"]
    end

    subgraph "NativeAndDocument"
        RN["@json-render/react-native"]
        PDF["@json-render/react-pdf"]
        IMG["@json-render/image"]
    end

    ADAPT --> REACT
    ADAPT --> VUE
    ADAPT --> RN
    ADAPT --> PDF
    ADAPT --> IMG
```

Sources: [packages/vue/package.json:52-54](), [packages/react-pdf/package.json:62-64](), [packages/image/package.json:64-66](), [packages/jotai/package.json:42-44]()

---

