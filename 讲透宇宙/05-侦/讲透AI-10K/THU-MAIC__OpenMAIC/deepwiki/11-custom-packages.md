<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 11 Custom Packages · fetched 2026-11-19 -->

# Custom Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-packages.yml](.github/workflows/publish-packages.yml)
- [packages/@openmaic/dsl/package.json](packages/@openmaic/dsl/package.json)
- [packages/@openmaic/importer/package.json](packages/@openmaic/importer/package.json)
- [packages/@openmaic/renderer/package.json](packages/@openmaic/renderer/package.json)
- [scripts/check-internal-dependency-ranges.mjs](scripts/check-internal-dependency-ranges.mjs)
- [scripts/check-package-version-bumps.mjs](scripts/check-package-version-bumps.mjs)
- [scripts/openmaic-packages.mjs](scripts/openmaic-packages.mjs)
- [scripts/smoke-test-package-tarballs.mjs](scripts/smoke-test-package-tarballs.mjs)
- [scripts/verify-package-artifacts.mjs](scripts/verify-package-artifacts.mjs)
- [tests/workflows/publish-packages-workflow.test.ts](tests/workflows/publish-packages-workflow.test.ts)

</details>



This page details the monorepo workspace packages developed for OpenMAIC. These packages are maintained as workspace dependencies within the repository and provide specialized functionality spanning the classroom DSL, slide rendering, PPTX import/export capabilities, storage abstractions, release workflows, and documentation systems integrated throughout the platform.

For an overview of how these relate to the export system, see [Export System](#7.4).

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-5]()

## Overview

OpenMAIC leverages a monorepo architecture to share code seamlessly between the Next.js frontend, the AI generation pipeline, and dedicated media-processing utilities. The workspace packages are built via coordinated scripts to fulfill internal dependencies and maintain version control consistency across the `@openmaic/*` package family.

| Package               | Purpose                                                   | Primary Use Case                                   |
|-----------------------|-----------------------------------------------------------|--------------------------------------------------|
| `@openmaic/dsl`       | Pure, dependency-free contract (types, JSON schemas)      | Shared schema for classroom generation and rendering [packages/@openmaic/dsl/package.json:1-5]() |
| `@openmaic/renderer`  | React components for slide rendering and canvas UIs       | Slide rendering engine, element components, snapshots [packages/@openmaic/renderer/package.json:1-5]() |
| `@openmaic/importer`  | PPTX to MAIC conversion pipeline                           | Importing existing PowerPoint decks [packages/@openmaic/importer/package.json:1-5]() |
| `@openmaic/storage`   | Pluggable storage seam                                     | Persistence layer for classrooms and runtime state |
| `@openmaic/generation`| Packaged generation pipeline and prompt assets            | Outline and scene content generation logic |
| `@openmaic/editor`    | v2 editing surface and gesture handlers                    | Editable slide canvas, rich text editing, gestures |
| `mathml2omml`         | MathML to OMML Converter                                   | Equation rendering in PowerPoint exports |
| `pptxgenjs`           | Customized PPTX Generator                                  | Creating PowerPoint files with math and slide export support |

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-5](), [packages/@openmaic/importer/package.json:1-5]()

## Workspace Architecture

OpenMAIC’s repository is organized using `pnpm` workspaces [scripts/openmaic-packages.mjs:54-60](). The `@openmaic/*` packages maintain a strict dependency order ensuring the core DSL contract remains pure and broadly sharable.

### Package Dependency Graph

```mermaid
graph TD
    subgraph "CoreContract"
        DSL["@openmaic/dsl"]
    end

    subgraph "LogicAndUI"
        Renderer["@openmaic/renderer"]
        Importer["@openmaic/importer"]
        Storage["@openmaic/storage"]
        Gen["@openmaic/generation"]
        Editor["@openmaic/editor"]
    end

    subgraph "ExternalExports"
        M2O["mathml2omml"]
        PGJS["pptxgenjs"]
    end

    Renderer --> DSL
    Importer --> DSL
    Storage --> DSL
    Gen --> DSL
    Editor --> DSL
    PGJS --> M2O
```

This dependency layering ensures that the DSL package forms the stable core, upon which the renderer, importer, storage, generation, and editor build higher-level capabilities. The external math and PowerPoint libraries `mathml2omml` and `pptxgenjs` specialize in math rendering and PowerPoint file creation, respectively.

Sources: [packages/@openmaic/renderer/package.json:80-89](), [packages/@openmaic/importer/package.json:48-62](), [packages/@openmaic/dsl/package.json:1-5]()

### Code Entity Mapping: Package to Application

This diagram bridges the "Natural Language Space" of package and system names to the "Code Entity Space" of Next.js application entities referencing or using them.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        API["/api/persistence"]
        UI["SlideCanvas"]
        JOB["generateClassroom"]
        SNAP["slideToPng"]
    end

    subgraph "NaturalLanguageSpace"
        STOR_E["@openmaic/storage"]
        REND_E["@openmaic/renderer"]
        DSL_E["@openmaic/dsl"]
    end

    API --> STOR_E
    UI --> REND_E
    SNAP --> REND_E
    UI --> DSL_E
```

- `/api/persistence` routes in the backend mainly depend on the `@openmaic/storage` package for document and session persistence.
- The React-based `SlideCanvas` UI heavily uses both the `@openmaic/renderer` package for slide rendering and relies on the `@openmaic/dsl` schemas and types.
- The `slideToPng` snapshot utility for rendering image snapshots originates from `@openmaic/renderer`.

Sources: [packages/@openmaic/renderer/package.json:10-27](), [scripts/openmaic-packages.mjs:34-42]()

## Package Summaries

### mathml2omml Package

The `mathml2omml` package provides conversion of MathML (Mathematical Markup Language) to Office Math Markup Language (OMML). This enables accurate rendering of mathematical equations within generated PowerPoint files, ensuring rich and dynamic equation support in the exported `.pptx` slides.

For full details, see [mathml2omml Package](#11.1).

Sources: [packages/@openmaic/importer/package.json:54-57]()

---

### pptxgenjs Package

`pptxgenjs` is a customized library for generating PowerPoint presentations (`.pptx` files). It integrates PowerPoint slide creation with specific support for embedding math objects using `mathml2omml`, and supports slide export workflows.

For full details, see [pptxgenjs Package](#11.2).

Sources: [packages/@openmaic/importer/package.json:53-60]()

---

### @openmaic/dsl Package

The `@openmaic/dsl` package provides the pure, dependency-free domain-specific language contract for OpenMAIC classrooms. It defines the classroom data schemas, action verbs for interactive elements, JSON Schema artifacts, migration registries, element normalization utilities, and versioning and validation APIs [packages/@openmaic/dsl/package.json:1-5]().

This package forms the foundational data contract that all other packages and components depend upon and validate against.

For full details, see [@openmaic/dsl Package](#11.3).

Sources: [packages/@openmaic/dsl/package.json:1-55]()

---

### @openmaic/renderer Package

The `@openmaic/renderer` package is the React-based slide rendering engine. It implements `SlideCanvas` along with element components such as text, shapes, images, video, and charts. It also supports snapshot rasterization via snapshot utilities [packages/@openmaic/renderer/package.json:22-25]().

The package maintains a strict import boundary enforced by tooling to isolate rendering concerns.

For full details, see [@openmaic/renderer Package](#11.4).

Sources: [packages/@openmaic/renderer/package.json:1-109]()

---

### @openmaic/storage Package

`@openmaic/storage` implements the pluggable persistence seam. It defines the `RuntimeStore`, `DocumentStore`, `AssetStore`, and `AgentSessionStore` contracts, and provides multiple backends including IndexedDB for the browser, HTTP/REST for remote access, and a PostgreSQL backend for server durability [scripts/smoke-test-package-tarballs.mjs:157-157]().

It supports storage for classrooms, media assets, and agent sessions, enabling flexible runtime state management and integration with server APIs.

For full details, see [@openmaic/storage Package](#11.5).

Sources: [packages/@openmaic/renderer/package.json:1-109](), [scripts/smoke-test-package-tarballs.mjs:157-157]()

---

### @openmaic/importer Package

The `@openmaic/importer` package facilitates PPTX-to-MAIC document import. It implements an import pipeline with serializers for key slide components such as text, shapes, charts, and math (including MathML/MTEF). It contains web media conversion helpers and normalization logic [packages/@openmaic/importer/package.json:48-62]().

The package serves as the adapter between PowerPoint content and the OpenMAIC classroom DSL and renderer.

For full details, see [@openmaic/importer Package](#11.6).

Sources: [packages/@openmaic/importer/package.json:1-87]()

---

### @openmaic/generation Package

This package encapsulates the classrooms’ outline generation, scene generation logic, prompt templates, and outline formatters. It provides reusable modules to consumers to enable teaching content generation workflows leveraged by the AI orchestrators [scripts/smoke-test-package-tarballs.mjs:156-156]().

For full details, see [@openmaic/generation Package](#11.7).

Sources: [packages/@openmaic/dsl/package.json:1-5](), [scripts/smoke-test-package-tarballs.mjs:156-156]()

---

### @openmaic/editor Package

`@openmaic/editor` provides the version 2 editing surface of OpenMAIC. It includes the `EditableSlideCanvas` React component, supports drag, resize, rotate, and marquee gestures via edit hooks, and integrates ProseMirror for rich-text editing schemas and commands [scripts/smoke-test-package-tarballs.mjs:159-161]().

This package forms the main editing UI framework for manual slide modifications.

For full details, see [@openmaic/editor Package](#11.8).

Sources: [packages/@openmaic/renderer/package.json:1-109](), [scripts/smoke-test-package-tarballs.mjs:159-161]()

---

### Documentation Site (`packages/docs`)

The `packages/docs` folder contains the Fumadocs-based documentation site, with MDX content for guides and references, multi-language documentation variants, application routing for the docs site, and build scripts.

For full details, see [Documentation Site (packages/docs)](#11.9).

Sources: [packages/@openmaic/dsl/package.json:1-5]()

---

### Package Release & Workspace Invariants

The release and workspace invariant infrastructure governs how `@openmaic/*` packages are published, version-bumped, and validated [.github/workflows/publish-packages.yml:1-40](). It covers automated publishing via `.github/workflows/publish-packages.yml`, workspace dependency rules (`workspace:^`) to prevent duplicate DSL instances [scripts/smoke-test-package-tarballs.mjs:38-57](), tarball verification and digests [scripts/verify-package-artifacts.mjs:1-103](), and pre-publish version gate checks [scripts/check-package-version-bumps.mjs:1-59]().

For full details, see [Package Release & Workspace Invariants](#11.10).

Sources: [.github/workflows/publish-packages.yml:1-40](), [scripts/smoke-test-package-tarballs.mjs:38-57]()

---

# Summary Diagram: Packages to Classroom System Entities

```mermaid
graph LR
    DSL["@openmaic/dsl\n(Core schema, actions, validation)"]
    RENDER["@openmaic/renderer\nReact SlideCanvas, elements, snapshots"]
    IMPORT["@openmaic/importer\nPPTX-to-MAIC parsing, serializers"]
    STORAGE["@openmaic/storage\nPersistence stores, multi-backend"]
    GEN["@openmaic/generation\nOutline & scene generation"]
    EDITOR["@openmaic/editor\nEditing UI, gestures, ProseMirror"]
    M2O["mathml2omml\nMathML → OMML converter"]
    PPTXGEN["pptxgenjs\nPowerPoint generator with math"]
    DOCS["packages/docs\nDocumentation site"]

    OPENMAIC_APP["OpenMAIC\nNext.js application"]

    OPENMAIC_APP --> DSL
    OPENMAIC_APP --> RENDER
    OPENMAIC_APP --> STORAGE
    OPENMAIC_APP --> GEN
    OPENMAIC_APP --> EDITOR
    OPENMAIC_APP --> IMPORT
    OPENMAIC_APP --> DOCS

    PPTXGEN --> M2O
    RENDER --> DSL
    IMPORT --> DSL
    STORAGE --> DSL
    GEN --> DSL
    EDITOR --> DSL
```

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-109](), [packages/@openmaic/importer/package.json:1-87]()

---

# Summary Diagram: Natural Language & User Concepts to Code Packages

```mermaid
graph TD
    Slides["Slides in UI"]
    Outline["Classroom Outline"]
    PPTX_IMPORT["PPTX Import"]
    PPTX_EXPORT["PPTX Export"]
    Storage["Document & Asset Storage"]
    EditorUI["Editing Interface"]
    Renderer["Slide Rendering"]
    ChatAPI["API - Persistence"]

    DSL_PKG["@openmaic/dsl"]
    RENDER_PKG["@openmaic/renderer"]
    IMPORT_PKG["@openmaic/importer"]
    STORAGE_PKG["@openmaic/storage"]
    EDITOR_PKG["@openmaic/editor"]
    GEN_PKG["@openmaic/generation"]
    M2O_PKG["mathml2omml"]
    PPTXGEN_PKG["pptxgenjs"]

    Slides --> RENDER_PKG
    Slides --> DSL_PKG
    Outline --> GEN_PKG
    Outline --> DSL_PKG
    PPTX_IMPORT --> IMPORT_PKG
    PPTX_EXPORT --> PPTXGEN_PKG
    PPTX_EXPORT --> M2O_PKG
    Storage --> STORAGE_PKG
    EditorUI --> EDITOR_PKG
    EditorUI --> RENDER_PKG
    ChatAPI --> STORAGE_PKG

    RENDER_PKG --> DSL_PKG
    IMPORT_PKG --> DSL_PKG
    STORAGE_PKG --> DSL_PKG
    GEN_PKG --> DSL_PKG
    EDITOR_PKG --> DSL_PKG
    PPTXGEN_PKG --> M2O_PKG
```

This diagram clarifies the conceptual mappings from user-facing features and natural language terms to the underlying package modules.

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-109](), [packages/@openmaic/importer/package.json:1-87]()

---

For technical details on these packages, please consult the respective child pages:

- [mathml2omml Package](#11.1) — MathML to OMML conversion  
- [pptxgenjs Package](#11.2) — PowerPoint generation with math support  
- [@openmaic/dsl Package](#11.3) — DSL schemas, actions, validation  
- [@openmaic/renderer Package](#11.4) — SlideCanvas rendering engine  
- [@openmaic/storage Package](#11.5) — Pluggable storage backends  
- [@openmaic/importer Package](#11.6) — PPTX-to-MAIC import pipeline  
- [@openmaic/generation Package](#11.7) — Scene generation and prompts  
- [@openmaic/editor Package](#11.8) — Editing surface and gestures  
- [Documentation Site (packages/docs)](#11.9) — MDX doc site  
- [Package Release & Workspace Invariants](#11.10) — Release workflow and workspace rules  

This layered modularization underpins OpenMAIC’s extensibility and maintainability.

# Sources

- packages/@openmaic/dsl/package.json:1-55  
- packages/@openmaic/renderer/package.json:1-109  
- packages/@openmaic/importer/package.json:1-87  
- packages/@openmaic/storage/package.json:1-109  
- .github/workflows/publish-packages.yml:1-40  
- scripts/smoke-test-package-tarballs.mjs:38-57  
- scripts/openmaic-packages.mjs:34-60  
- scripts/check-package-version-bumps.mjs:1-59  
- scripts/verify-package-artifacts.mjs:1-103

---

