<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/spec.md](docs/spec.md)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/commands/export.test.ts](packages/cli/src/commands/export.test.ts)
- [packages/cli/src/linter/css-vars/handler.test.ts](packages/cli/src/linter/css-vars/handler.test.ts)
- [packages/cli/src/linter/css-vars/handler.ts](packages/cli/src/linter/css-vars/handler.ts)
- [packages/cli/src/linter/css-vars/serialize.ts](packages/cli/src/linter/css-vars/serialize.ts)
- [packages/cli/src/linter/css-vars/spec.ts](packages/cli/src/linter/css-vars/spec.ts)
- [packages/cli/src/linter/index.ts](packages/cli/src/linter/index.ts)
- [packages/cli/src/linter/linter/rules/levenshtein.test.ts](packages/cli/src/linter/linter/rules/levenshtein.test.ts)
- [packages/cli/src/linter/linter/rules/levenshtein.ts](packages/cli/src/linter/linter/rules/levenshtein.ts)
- [packages/cli/src/linter/linter/rules/token-like-ignored.ts](packages/cli/src/linter/linter/rules/token-like-ignored.ts)
- [packages/cli/src/linter/linter/rules/unknown-key.test.ts](packages/cli/src/linter/linter/rules/unknown-key.test.ts)
- [packages/cli/src/linter/linter/rules/unknown-key.ts](packages/cli/src/linter/linter/rules/unknown-key.ts)
- [packages/cli/src/linter/model/spec.ts](packages/cli/src/linter/model/spec.ts)
- [packages/cli/src/linter/spec-gen/spec.mdx](packages/cli/src/linter/spec-gen/spec.mdx)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used in the `design.md` project. It serves as a reference for onboarding engineers to understand the relationship between design tokens, the Markdown specification, and the internal linter architecture.

## Core Concepts

### DESIGN.md
The primary file format and namesake of the project. It is a self-contained, plain-text representation of a design system that combines machine-readable design tokens (YAML frontmatter) with human-readable design rationale (Markdown prose) [docs/spec.md:4-9]().

### Design Token
A name-value pair representing a design decision (e.g., a specific hex code or spacing increment). Tokens are stored in the YAML frontmatter and are normative, meaning they are the source of truth for implementation [docs/spec.md:10-17]().

### Frontmatter
The YAML block at the beginning of a `DESIGN.md` file, delimited by `---` fences [docs/spec.md:17-18](). It contains structured data for colors, typography, spacing, and components [docs/spec.md:43-58]().

### Section
A top-level division of the Markdown body, denoted by `##` (H2) headings. The specification defines a canonical order for these sections (e.g., Overview, Colors, Typography) [docs/spec.md:100-104]().

### Omitted
A frontmatter key `omitted` (or the `OmittedSection` type) used to explicitly list sections that are intentionally absent from the design system. This suppresses linter warnings for missing required sections [docs/spec.md:87-96](), [packages/cli/src/linter/model/spec.ts:75-75]().

---

## Technical Domain Terms

### Canonical Order
The standardized sequence in which `DESIGN.md` sections must appear. The linter enforces this order to ensure consistency across different design systems [docs/spec.md:104-113]().

### Token Reference
A syntax `{path.to.token}` used within the YAML frontmatter to alias one token value to another, preventing duplication [docs/spec.md:98-99]().
*   **Implementation:** `isTokenReference` in [packages/cli/src/linter/model/spec.ts:199-201]().

### Symbol Table
An internal flat lookup map created during the Model phase that resolves all token paths (e.g., `colors.primary`) to their final `ResolvedValue` [packages/cli/src/linter/model/spec.ts:81-82]().

### Scale Level
A named key in a sizing or spacing scale, such as `xs`, `sm`, `md`, `lg`, `xl`, or `full` [docs/spec.md:61-61]().

### Dimension
A value consisting of a number and a unit suffix (e.g., `16px`, `1.5rem`). The spec formally supports `px`, `em`, and `rem` [docs/spec.md:85-85]().
*   **Implementation:** `ResolvedDimension` in [packages/cli/src/linter/model/spec.ts:47-52]().

### css-vars
An export format that generates a CSS `:root` block containing custom properties derived from the design system [packages/cli/src/commands/export.test.ts:41-41]().

### Levenshtein
A utility function used to calculate the edit distance between strings. It powers the `unknown-key` rule to detect typos in YAML keys [packages/cli/src/linter/linter/rules/unknown-key.ts:18-18](), [packages/cli/src/linter/linter/rules/unknown-key.ts:42-42]().

---

## Internal Architecture Entities

### Parser (ParserHandler)
The component responsible for extracting YAML frontmatter and identifying Markdown headings from the raw file content [docs/spec.md:17-18]().

### Model (ModelHandler)
The component that transforms raw parsed YAML into a `DesignSystemState`, performing color luminance calculations, dimension parsing, and reference resolution [packages/cli/src/linter/model/spec.ts:72-89]().

### Emitter
A class that transforms a resolved `DesignSystemState` into a specific output format.
*   **TailwindEmitterHandler:** Produces a Tailwind CSS `theme.extend` configuration [packages/cli/src/linter/index.ts:53-53]().
*   **DtcgEmitterHandler:** Produces a W3C Design Token Community Group (DTCG) `tokens.json` file [packages/cli/src/linter/dtcg/handler.ts:22-22]().
*   **CssVarsEmitterHandler:** Maps `DesignSystemState` to CSS custom property declarations [packages/cli/src/linter/css-vars/handler.ts:22-22]().

### serializeCssVars
A pure function that takes `CssVarDeclaration[]` and produces a stringified `:root { ... }` CSS block [packages/cli/src/linter/css-vars/serialize.ts:25-28]().

### Rule Descriptor
An interface defining a linting rule, including its `name`, `severity` (error, warning, info), and the `run` function that generates findings [packages/cli/src/linter/linter/rules/types.ts:101-108]().

---

## System Mapping Diagrams

### From Markdown to Code Entities
This diagram illustrates how elements of a physical `DESIGN.md` file are mapped to specific TypeScript interfaces and classes within the linter.

**Data Mapping: Document to Internal State**
```mermaid
graph TD
    subgraph "DESIGN.md File"
        YAML["YAML Frontmatter"]
        H2["## Section Headings"]
        OMIT["omitted: [spacing]"]
    end

    subgraph "Code Entity Space"
        P["ParserHandler"]
        M["ModelHandler"]
        DSS["DesignSystemState"]
        ST["symbolTable (Map)"]
        OS["OmittedSection[]"]
    end

    YAML -->|"Parsed by"| P
    H2 -->|"Parsed by"| P
    OMIT -->|"Parsed by"| P
    P -->|"Produces"| M
    M -->|"Generates"| DSS
    DSS -->|"Contains"| ST
    DSS -->|"Contains"| OS
    
    style YAML stroke-dasharray: 5 5
    style H2 stroke-dasharray: 5 5
```
**Sources:** [docs/spec.md:17-18](), [packages/cli/src/linter/model/spec.ts:72-89](), [packages/cli/src/linter/parser/spec.ts]().

### Linter Execution Flow & Rules
This diagram maps the CLI command execution to the internal handler logic, including specific validation rules like `unknown-key` and `token-like-ignored`.

**CLI to Emitter Flow**
```mermaid
graph LR
    subgraph "CLI Command"
        CMD["lint / export"]
    end

    subgraph "Linter Rules"
        UK["unknownKeyRule"]
        TLI["tokenLikeIgnoredRule"]
        OR["omittedRule"]
    end

    subgraph "Emitters"
        CVE["CssVarsEmitterHandler"]
        SCV["serializeCssVars"]
    end

    subgraph "Output"
        JSON["Finding[]"]
        CSS[":root CSS Vars"]
    end

    CMD --> UK
    CMD --> TLI
    CMD --> OR
    CMD --> CVE
    
    UK --> JSON
    TLI --> JSON
    OR --> JSON
    CVE --> SCV
    SCV --> CSS
```
**Sources:** [packages/cli/src/linter/index.ts:48-50](), [packages/cli/src/linter/css-vars/handler.ts:22-22](), [packages/cli/src/linter/css-vars/serialize.ts:25-28](), [packages/cli/src/linter/linter/rules/unknown-key.ts:60-65]().

---

## Data Structures Reference

| Term | Code Symbol | Description |
| :--- | :--- | :--- |
| **Finding** | `Finding` | An object representing a linting issue, containing `severity`, `path`, and `message` [packages/cli/src/linter/model/spec.ts:27-32](). |
| **Resolved Color** | `ResolvedColor` | A color object with hex, RGB components, and WCAG luminance [packages/cli/src/linter/model/spec.ts:35-45](). |
| **Unknown Key** | `unknownKey` | Rule that detects typos in top-level YAML keys using Levenshtein distance [packages/cli/src/linter/linter/rules/unknown-key.ts:29-58](). |
| **Token-Like Ignored** | `tokenLikeIgnored` | Rule that warns when an unrecognized key contains data shaped like design tokens (colors/dimensions) [packages/cli/src/linter/linter/rules/token-like-ignored.ts:79-99](). |
| **Omitted Rule** | `omittedRule` | Validates the `omitted` frontmatter field for redundant or unknown section declarations [packages/cli/src/linter/index.ts:50-50](). |

**Sources:** [packages/cli/src/linter/model/spec.ts](), [packages/cli/src/linter/linter/rules/unknown-key.ts](), [packages/cli/src/linter/linter/rules/token-like-ignored.ts](), [docs/spec.md]().