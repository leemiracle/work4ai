<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 11 @json-render/codegen · fetched 2026-11-19 -->

# @json-render/codegen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/package.json](packages/codegen/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/react-native/package.json](packages/react-native/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/remotion/package.json](packages/remotion/package.json)

</details>



The `@json-render/codegen` package provides utilities for generating static code from `json-render` UI specs. It enables the conversion of dynamically rendered specs into executable, standalone projects with component implementations, allowing users to export AI-generated UIs as deployable applications.

For information about the core rendering system that produces specs, see [Core Concepts](#3). For the React renderer that displays specs dynamically, see [@json-render/react](#5).

---

## Overview

The codegen package bridges the gap between dynamic JSON-driven interfaces and static source code. While the `json-render` system excels at dynamic rendering from JSON specs, production applications often require static code for deployment, customization, and version control. The codegen utilities analyze a spec's structure and facilitate the generation of a complete Next.js project with:

- Component implementation files (TypeScript/React)
- Project configuration (`package.json`, `tsconfig.json`, `next.config.js`)
- Style configuration (Tailwind CSS)
- App structure following Next.js App Router conventions

**Sources:** [packages/codegen/package.json:1-51]()

---

## Core Utilities

The package exports primary functions for analyzing specs and serializing data into code-compatible formats. These are used extensively in the web playground to facilitate the "Export" feature.

### Spec Analysis and Serialization

| Function | Purpose |
|----------|---------|
| `collectUsedComponents` | Analyzes a `Spec` object to return a set of all unique component types referenced in the element tree. |
| `serializeProps` | Converts a JavaScript props object into a JSX-compatible attribute string, handling strings, numbers, and complex objects. |

The `serializeProps` utility handles type-appropriate serialization for JSX templates:

| Value Type | Output Format | Example |
|------------|---------------|---------|
| String | `key="value"` | `title="Team Performance"` |
| Number | `key={number}` | `value={72}` |
| Boolean | `key={boolean}` | `centered={true}` |
| Object/Array | `key={JSON}` | `data={{"$state": "/chartData"}}` |

**Sources:** [packages/codegen/package.json:1-51]()

---

## Code Generation Workflow

The following diagram maps the transformation from a `Spec` object to a complete Next.js project, showing how `@json-render/codegen` utilities integrate with generation logic.

**Spec-to-Code Transformation Pipeline**

```mermaid
graph TB
    SpecObj["Spec"]
    
    subgraph Analysis["@json-render/codegen Analysis"]
        CollectComps["collectUsedComponents"]
    end
    
    subgraph Serialization["Code Serialization"]
        SerProps["serializeProps"]
    end
    
    GenJSX["generateJSX"]
    
    subgraph Output["Generated Project"]
        PKG["package.json"]
        PAGE["app/page.tsx"]
        COMP["components/ui"]
    end
    
    SpecObj --> Analysis
    SpecObj --> GenJSX
    GenJSX --> Serialization
    Analysis --> Output
    Serialization --> PAGE
```

**Key Code Entities:**
- `collectUsedComponents`: Analyzes `spec.elements` to determine required component files.
- `serializeProps`: Formats props for JSX string injection.
- `Spec`: The wire format defined in `@json-render/core` containing the UI tree. [packages/core/package.json:1-64]()

**Sources:** [packages/codegen/package.json:1-51](), [packages/core/package.json:1-64]()

---

## Detailed Documentation

The following child pages provide deep dives into specific areas of the code generation system:

### [Code Generation API](#11.1)
This page documents the programmatic API for exporting projects. It covers `collectUsedComponents`, `serializeProps`, `generateJSX`, and the logic used in the web playground to generate `package.json`, `tsconfig.json`, and Tailwind configurations for Next.js exports. For details, see [Code Generation API](#11.1).

### [Spec Traversal](#11.2)
This page covers the low-level utilities for walking the UI tree. It documents the `traverseSpec` utility, the `TreeVisitor` interface, and patterns for depth-first search (DFS) across the element map. For details, see [Spec Traversal](#11.2).

**Sources:** [packages/codegen/package.json:1-51]()

---

## Integration with Demo Application

The `Demo` component in the web application provides a practical implementation of these utilities. When a user views the "Export" modal, the system uses codegen utilities to transform the active `Spec` into a downloadable file structure.

**Natural Language to Code Entity Space Mapping**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["Prompt"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Spec["Spec Object"]
        Util1["collectUsedComponents"]
        Util2["serializeProps"]
        Registry["Registry Implementation"]
        Output["Generated Files"]
    end

    Prompt --> Spec
    Spec --> Util1
    Spec --> Util2
    Util1 --> Registry
    Registry --> Output
    Util2 --> Output
```

**Sources:** [packages/codegen/package.json:1-51](), [packages/react/package.json:1-66]()

---

