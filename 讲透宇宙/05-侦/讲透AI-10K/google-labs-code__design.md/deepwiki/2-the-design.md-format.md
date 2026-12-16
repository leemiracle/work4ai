<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 2 The DESIGN.md Format · fetched 2026-11-19 -->

# The DESIGN.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/spec.md](docs/spec.md)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/linter/spec-gen/spec.mdx](packages/cli/src/linter/spec-gen/spec.mdx)

</details>



The `DESIGN.md` format is a self-contained, plain-text specification for describing a visual identity to both human developers and AI coding agents [docs/spec.md:6-8](). It serves as a living source of truth by combining machine-readable design tokens with human-readable design rationale [README.md:7-8]().

## Document Structure

A `DESIGN.md` file consists of two primary layers:
1.  **YAML Frontmatter**: Normative, machine-readable design tokens delimited by `---` fences [README.md:105-106]().
2.  **Markdown Body**: Human-readable prose providing context, rationale, and guidance on how to apply the tokens [docs/spec.md:8-9]().

### The Dual-Space Bridge
The format bridges the gap between abstract design intent (Prose) and concrete implementation values (Tokens).

**Mapping Design Intent to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["## Colors Section"] --> B["'Deep ink for headlines'"]
        C["## Typography Section"] --> D["'Narrative body text'"]
    end

    subgraph "Code Entity Space (YAML Tokens)"
        B -.-> E["colors.primary: '#1A1C1E'"]
        D -.-> F["typography.body-md: { fontSize: '16px' }"]
    end

    subgraph "Implementation (Consumers)"
        E --> G["Tailwind: theme.extend.colors"]
        F --> H["DTCG: tokens.json"]
    end
```
Sources: [docs/spec.md:8-13](), [README.md:40-50]()

## YAML Frontmatter

The frontmatter contains the structured design tokens. It supports versioning, naming, and categorized token groups including colors, typography, spacing, and component-specific overrides [docs/spec.md:43-59]().

### Key Features
*   **Token References**: Uses the `{path.to.token}` syntax (e.g., `{colors.primary}`) to create aliases and maintain consistency [docs/spec.md:13-14]().
*   **Typed Values**: Enforces specific formats for `Color` (CSS strings), `Dimension` (px, em, rem), and `Typography` objects [docs/spec.md:63-86]().
*   **Omitted Sections**: An `omitted` key allows developers to explicitly declare sections that are intentionally absent to suppress linter warnings [docs/spec.md:87-96]().
*   **Component Mapping**: Allows mapping primitive tokens to specific UI components like `button-primary` [README.md:159-168]().

For a detailed breakdown of the YAML structure, see [YAML Frontmatter Schema (#2.1)]().

Sources: [docs/spec.md:39-99](), [README.md:112-128]()

## Markdown Sections

The body of the document is organized into eight canonical `##` (H2) sections. While sections can be omitted, those present must follow a specific sequence to ensure predictability for parsers and agents [docs/spec.md:100-104]().

### Canonical Order
1.  **Overview**: Brand personality and emotional response (Alias: "Brand & Style") [docs/spec.md:106-121]().
2.  **Colors**: Palette definitions and semantic roles [docs/spec.md:123-130]().
3.  **Typography**: Font families and scale levels [docs/spec.md:114-120]().
4.  **Layout**: Spacing and grid systems (Alias: "Layout & Spacing") [docs/spec.md:148-150]().
5.  **Elevation & Depth**: Shadows and layering (Alias: "Elevation") [README.md:149-149]().
6.  **Shapes**: Corner radii and border styles [README.md:150-150]().
7.  **Components**: Usage guidelines for specific UI elements [README.md:151-151]().
8.  **Do's and Don'ts**: Best practices and anti-patterns [README.md:152-152]().

For rules regarding section aliases and consumer behavior, see [Markdown Section Structure (#2.2)]().

Sources: [docs/spec.md:104-113](), [README.md:139-153]()

## Design Token Types

The specification defines several primitive and composite types to ensure consistency across different design systems.

| Type | Description | File Reference |
| :--- | :--- | :--- |
| **Color** | Any valid CSS color (Hex, RGB, OKLCH, etc.) | [docs/spec.md:63-70]() |
| **Dimension** | Value + unit suffix (px, em, rem) | [docs/spec.md:85-85]() |
| **Typography** | Object with `fontFamily`, `fontSize`, `fontWeight`, etc. | [docs/spec.md:75-83]() |
| **Scale Levels** | Named levels like `xs`, `sm`, `md`, `lg`, `xl`, `full` | [docs/spec.md:61-61]() |

For the full technical reference of these types, see [Design Token Types (#2.3)]().

**Token Hierarchy and Relationships**
```mermaid
graph LR
    subgraph "Primitives"
        Color["Color (#hex/oklch)"]
        Dim["Dimension (px/em/rem)"]
    end

    subgraph "Composite Tokens"
        Type["Typography Object"]
        Scale["Spacing/Rounded Scales"]
    end

    subgraph "High-Level Tokens"
        Comp["Components"]
    end

    Color --> Comp
    Dim --> Scale
    Dim --> Type
    Scale --> Comp
    Type --> Comp
```
Sources: [docs/spec.md:43-98](), [README.md:130-138]()

---

