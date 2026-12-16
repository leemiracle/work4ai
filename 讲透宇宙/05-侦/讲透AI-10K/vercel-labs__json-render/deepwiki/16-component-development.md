<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 16 Component Development · fetched 2026-11-19 -->

# Component Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/render/catalog.ts](apps/web/lib/render/catalog.ts)
- [apps/web/lib/render/registry.tsx](apps/web/lib/render/registry.tsx)
- [packages/core/src/props.test.ts](packages/core/src/props.test.ts)
- [packages/core/src/props.ts](packages/core/src/props.ts)

</details>



This page serves as a high-level guide for creating custom components in `json-render`, covering the separation between the catalog definition and registry implementation. 

For detailed tutorials on defining schemas and implementing registry components, see [Creating Custom Components](#16.1). For guidelines on prop design, AI-facing descriptions, and performance, see [Component Best Practices](#16.2).

---

## Component Development Lifecycle

Components in `json-render` follow a two-phase architecture: the **catalog** (which defines the schema, descriptions, and contract for the AI) and the **registry** (which maps those definitions to concrete framework implementations) [packages/core/README.md:49-75]().

The following diagram bridges the gap between the natural language requirements used by the AI and the code entities defined in the registry.

Title: "Component Development Flow (Natural Language to Code)"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DESC[""description string""]
        RULES[""PLAYGROUND_RULES""]
        PROMPT_GEN[""catalog.prompt()""]
    end

    subgraph "CodeEntitySpace"
        CAT[""defineCatalog()""]
        REG[""defineRegistry()""]
        Z_SCHEMA[""Zod Schema""]
        COMP_IMPL[""ComponentRenderer""]
        EMIT[""emit(event)""]
        BOUND[""useBoundProp()""]
    end
    
    CAT --> Z_SCHEMA
    CAT --> DESC
    DESC --> PROMPT_GEN
    RULES --> PROMPT_GEN
    
    REG --> COMP_IMPL
    Z_SCHEMA -.->|"Type Inference"| COMP_IMPL
    
    COMP_IMPL -->|"Interaction"| EMIT
    COMP_IMPL -->|"Two-way Binding"| BOUND
    
    subgraph "RuntimePipeline"
        SPEC[""Spec Object""]
        RENDERER[""Renderer Component""]
        UI[""Final UI""]
    end
    
    PROMPT_GEN -.->|"LLM Output"| SPEC
    SPEC --> RENDERER
    REG --> RENDERER
    RENDERER --> UI
```

Sources: [packages/core/README.md:49-75](), [apps/web/lib/render/registry.tsx:114-115](), [apps/web/app/api/generate/route.ts:16-27]()

---

## Defining Components in the Catalog

The catalog establishes the strict contract between the AI model and your application [apps/web/lib/render/catalog.ts:1-14](). Each component entry requires a Zod schema for props validation and a clear natural language description to guide the LLM [apps/web/lib/render/catalog.ts:17-28](). Optional metadata such as `slots`, `events`, and `example` payloads can also be provided [apps/web/lib/render/catalog.ts:24-27]().

For a complete tutorial on writing Zod schemas, designing slots, and declaring events, see [Creating Custom Components](#16.1).

Sources: [apps/web/lib/render/catalog.ts:14-28](), [packages/react/README.md:13-50]()

---

## Implementing Components in the Registry

The registry connects catalog definitions to executable code using type inference via `defineRegistry` [apps/web/lib/render/registry.tsx:114-115](). Components receive resolved props, children elements, and an `emit` callback for action handling [packages/core/src/props.ts:33-47](), [skills/react/SKILL.md:150-156]().

For guidelines on using hooks like `useBoundProp` and type-safe component binding, see [Creating Custom Components](#16.1).

Sources: [apps/web/lib/render/registry.tsx:114-152](), [packages/core/src/props.ts:33-47](), [skills/react/SKILL.md:150-167]()

---

## Platform-Specific Implementation

Because `json-render` separates the abstract `Spec` from concrete renderers, the same catalog definitions can target completely different rendering engines [packages/core/README.md:13-16]().

Title: "Cross-Platform Component Mapping"
```mermaid
graph LR
    subgraph "SharedCatalog"
        CAT[""Catalog (Zod + Descriptions)""]
    end

    subgraph "WebRegistry"
        W_REG[""@json-render/react""]
        W_COMP[""HTML/Tailwind (shadcn)""]
    end

    subgraph "TerminalRegistry"
        I_REG[""@json-render/ink""]
        I_COMP[""Ink (Yoga Layout)""]
    end

    subgraph "VideoRegistry"
        R_REG[""@json-render/remotion""]
        R_COMP[""Remotion Sequences""]
    end

    CAT --> W_REG
    W_REG --> W_COMP
    
    CAT --> I_REG
    I_REG --> I_COMP
    
    CAT --> R_REG
    R_REG --> R_COMP
```

Sources: [apps/web/lib/render/registry.tsx:114-234](), [packages/core/README.md:13-16]()

---

## Performance and Optimization

Optimizing component rendering involves memoization strategies and leveraging the core expression resolution engine before props reach the UI layer [packages/core/src/props.ts:165-192](), [packages/react/README.md:52-88](). 

For full guidelines on prop schema complexity, AI description tuning, and render performance best practices, see [Component Best Practices](#16.2).

Sources: [packages/core/src/props.ts:165-192](), [packages/react/README.md:52-88]()

---

## Child Pages

- **[Creating Custom Components](#16.1)**: Tutorial on defining components in the catalog and implementing them in the registry: Zod schemas, AI descriptions, slots, and events.
- **[Component Best Practices](#16.2)**: Guidelines for component design, prop schemas, AI-facing descriptions, example props, and render performance.

---

