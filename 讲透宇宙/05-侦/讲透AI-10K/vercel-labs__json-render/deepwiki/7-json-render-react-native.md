<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 7 @json-render/react-native · fetched 2026-11-19 -->

# @json-render/react-native

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-native/README.md](packages/react-native/README.md)

</details>



React Native renderer package that converts JSON specs into native mobile component trees for iOS and Android applications. It provides standard components, state management, visibility evaluation, action handling, and dynamic prop resolution optimized for mobile environments using React Native primitives.

This is a **parent page**. For detailed documentation on specific areas, see the child pages:
- [Standard Components](#7.1) — List and document standard React Native components, the catalog entrypoint, and schema definitions.
- [Mobile-Specific Features](#7.2) — Document mobile considerations, Expo integration, navigation, and platform differences.

Sources: [packages/react-native/README.md:1-10]()

## Architecture Overview

The architecture bridges the platform-agnostic `@json-render/core` with the React Native ecosystem, utilizing Zod schemas and a catalog-registry pattern to map AI-generated specs to native components.

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserPrompt: 'Create a mobile profile'"]
        LLM["LLM (GPT-4/Claude)"]
    end

    subgraph "CodeEntitySpaceCore"
        Catalog["defineCatalog"]
        Schema["schema"]
        PromptGen["catalog.prompt"]
    end
    
    subgraph "CodeEntitySpaceReactNative"
        RNCatalog["standardComponentDefinitions"]
        Registry["defineRegistry"]
        Renderer["Renderer"]
        StateProvider["StateProvider"]
    end
    
    UserPrompt --> LLM
    LLM -->|"GeneratesSpecJSON"| Renderer
    PromptGen -->|"SystemInstructions"| LLM
    Catalog --> PromptGen
    Schema --> Catalog
    RNCatalog --> Catalog
    Catalog --> Registry
    Registry --> Renderer
    Renderer --> StateProvider
```

Sources: [packages/react-native/README.md:13-40]()

## Rendering Pipeline

The rendering process transforms a JSON specification into a live React Native component tree, handling dynamic props, visibility rules, and actions.

### Sequence Diagram: Spec to Native UI

```mermaid
sequenceDiagram
    participant App as "ReactNativeApp"
    participant Renderer as "Renderer"
    participant State as "StateProvider"
    participant Action as "ActionProvider"
    participant Component as "NativeComponent"
    
    App->>Renderer: "PassSpecAndRegistry"
    Renderer->>State: "ResolveDynamicPropsAndVisibility"
    State-->>Renderer: "ResolvedValues"
    
    alt "IsVisible"
        Renderer->>Component: "RenderNativePrimitives"
        Component->>Action: "TriggerActionOnPress"
        Action->>State: "UpdateStateStore"
        Component-->>App: "NativeUI"
    end
```

Sources: [packages/react-native/README.md:64-90]()

## Core Features

### Standard Components and Catalog
The package bundles standard definitions across layout, content, input, feedback, and composite categories [packages/react-native/README.md:91-143](). For a comprehensive breakdown, see [Standard Components](#7.1).

### Mobile Considerations & Integration
Covers platform specifics, Expo setup, and navigation structures like tabs and stacks [packages/react-native/README.md:148-205](). For detailed guides, see [Mobile-Specific Features](#7.2).

Sources: [packages/react-native/README.md:91-205]()

## Getting Started

To use the React Native renderer, install the package along with core dependencies:

```bash
npm install @json-render/react-native @json-render/core zod
```

### Basic Implementation

```tsx
import { Renderer, StateProvider, ActionProvider } from "@json-render/react-native";
import { registry } from "./registry";

function App({ spec }) {
  return (
    <StateProvider initialState={{}}>
      <ActionProvider handlers={{}}>
        <Renderer spec={spec} registry={registry} />
      </ActionProvider>
    </StateProvider>
  );
}
```

Sources: [packages/react-native/README.md:5-10](), [packages/react-native/README.md:66-89]()

---

