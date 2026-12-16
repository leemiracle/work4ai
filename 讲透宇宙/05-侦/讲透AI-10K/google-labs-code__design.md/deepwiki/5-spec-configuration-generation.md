<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 5 Spec Configuration & Generation · fetched 2026-11-19 -->

# Spec Configuration & Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [packages/cli/src/linter/spec-config.ts](packages/cli/src/linter/spec-config.ts)
- [packages/cli/src/linter/spec-config.yaml](packages/cli/src/linter/spec-config.yaml)
- [packages/cli/src/linter/spec-gen/spec.mdx](packages/cli/src/linter/spec-gen/spec.mdx)

</details>



The `design.md` project maintains a strict "single source of truth" architecture for the DESIGN.md format specification. This ensures that the documentation humans read is perfectly synchronized with the rules the linter enforces. This synchronization is managed via a central configuration file and an automated generation pipeline.

### Single Source of Truth

The entire specification—including valid units, canonical section orders, typography properties, and color roles—is defined in `packages/cli/src/linter/spec-config.yaml` [packages/cli/src/linter/spec-config.yaml:15-18](). 

The system uses this configuration in two ways:
1.  **Linter Validation**: The `spec-config.ts` module loads the YAML and exports constants (like `CANONICAL_ORDER` and `VALID_TYPOGRAPHY_PROPS`) used by the linter to validate design system files [packages/cli/src/linter/spec-config.ts:178-193]().
2.  **Spec Generation**: A generation script processes an MDX template (`spec.mdx`) and injects values from the config to produce the final `docs/spec.md` [packages/cli/src/linter/spec-config.ts:28-29]().

### System Data Flow

The following diagram illustrates how the `spec-config.yaml` propagates through the codebase to both documentation and runtime validation logic.

**Spec Configuration Flow**
```mermaid
graph TD
    subgraph "Natural Language & Source Space"
        CONFIG["spec-config.yaml"]
    end

    subgraph "Code Entity Space (TypeScript)"
        LOADER["loadSpecConfig()"]
        ZOD["ConfigSchema"]
        CONSTS["spec-config.ts Constants"]
        GET_CONFIG["getSpecConfig()"]
    end

    subgraph "Output Space"
        DOCS["docs/spec.md"]
        LINTER["Linter Rules (e.g., section-order)"]
    end

    CONFIG --> LOADER
    LOADER --> ZOD
    ZOD --> GET_CONFIG
    GET_CONFIG --> CONSTS
    CONSTS -- "Injected via MDX" --> DOCS
    CONSTS -- "Used for Validation" --> LINTER
```

**Sources:**
- [packages/cli/src/linter/spec-config.yaml:15-18]()
- [packages/cli/src/linter/spec-config.ts:21-31]()
- [packages/cli/src/linter/spec-config.ts:89-95]()
- [docs/spec.md:1-2]()

---

## 5.1 spec-config.yaml Schema

The `spec-config.yaml` file is validated using a strict **Zod** schema (`ConfigSchema`) to ensure that all required metadata for the design system specification is present and correctly typed [packages/cli/src/linter/spec-config.ts:49-70]().

Key areas defined in the schema include:
*   **Sections**: Defines the `canonical` names (e.g., "Elevation & Depth") and their `aliases` (e.g., "Elevation") [packages/cli/src/linter/spec-config.yaml:49-63]().
*   **Typography & Components**: Specifies valid keys like `fontFamily`, `lineHeight`, `backgroundColor`, and `padding` [packages/cli/src/linter/spec-config.yaml:65-102]().
*   **Recommended Tokens**: A non-normative list of tokens that the linter uses to suggest completions or identify missing standard roles like `primary` or `surface` [packages/cli/src/linter/spec-config.yaml:109-134]().

The `spec-config.ts` module derives several helper constants from this data, such as `SECTION_ALIASES` for normalizing headings and `VALID_TYPOGRAPHY_PROPS` for property validation [packages/cli/src/linter/spec-config.ts:181-193]().

For a full reference of every field and the derived constants, see [spec-config.yaml Schema](#5.1).

**Sources:**
- [packages/cli/src/linter/spec-config.ts:35-70]()
- [packages/cli/src/linter/spec-config.yaml:49-102]()
- [packages/cli/src/linter/spec-config.ts:181-193]()

---

## 5.2 Spec Generation Pipeline

The human-readable specification at `docs/spec.md` is a generated artifact. It should never be edited manually [docs/spec.md:1-2](). Instead, developers modify the configuration or the MDX template and run the generation script.

**Generation Workflow**
```mermaid
graph LR
    subgraph "Input"
        MDX["spec.mdx"]
        YAML["spec-config.yaml"]
    end

    subgraph "Process (bun run spec:gen)"
        COMPILER["compileMdx (remark)"]
        RENDER["renderers.js Functions"]
    end

    subgraph "Output"
        FINAL_MD["docs/spec.md"]
    end

    MDX --> COMPILER
    YAML --> RENDER
    RENDER --> COMPILER
    COMPILER --> FINAL_MD
```

The pipeline utilizes:
*   **`spec.mdx`**: The template file that imports constants like `SPEC_VERSION` and `SECTIONS` from the configuration [packages/cli/src/linter/spec-gen/spec.mdx:1-2]().
*   **Renderer Functions**: Specialized functions like `colorsExample()` or `typographyExample()` that format the YAML examples from the config into the Markdown blocks seen in the spec [packages/cli/src/linter/spec-gen/spec.mdx:21-22]().
*   **CI Enforcement**: The `bun run spec:gen --check` command is used in CI to ensure that `docs/spec.md` is up-to-date with the current configuration [packages/cli/src/linter/spec-config.ts:28-29]().

For details on the compiler and renderer implementation, see [Spec Generation Pipeline](#5.2).

**Sources:**
- [docs/spec.md:1-4]()
- [packages/cli/src/linter/spec-gen/spec.mdx:1-22]()
- [packages/cli/src/linter/spec-config.ts:21-31]()

---

