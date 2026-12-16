<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 6 Programmatic API · fetched 2026-11-19 -->

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/linter/index.ts](packages/cli/src/linter/index.ts)
- [packages/cli/src/linter/lint.ts](packages/cli/src/linter/lint.ts)
- [packages/cli/src/linter/linter/runner.ts](packages/cli/src/linter/linter/runner.ts)

</details>



The `@google/design.md` package provides a comprehensive programmatic API for parsing, validating, and transforming `DESIGN.md` files within TypeScript or JavaScript environments. This allows developers to integrate design system linting into CI/CD pipelines, custom build tools, or documentation sites.

## Entry Points and Subpath Exports

The package is structured to support both a high-level "one-call" API and advanced access to internal handlers and rule sets. It uses modern Node.js exports to provide clean subpaths.

| Export Path | Purpose |
| :--- | :--- |
| `.` | Main entry point for CLI and general utilities. |
| `./linter` | The primary programmatic API for linting, model resolution, and emitters. [packages/cli/src/linter/index.ts:1-61]() |

Sources: [packages/cli/src/linter/index.ts:1-61]()

## Primary API: `lint()`

The `lint()` function is the recommended entry point for most consumers. It encapsulates the entire pipeline: parsing the Markdown/YAML, resolving token references, running the lint rules, and generating a Tailwind configuration. [packages/cli/src/linter/lint.ts:56-111]()

### Function Signature
```typescript
function lint(content: string, options?: LintOptions): LintReport;
```

### Data Flow Diagram
This diagram illustrates how the `lint()` function orchestrates the internal handlers to transform raw text into a structured report.

**Internal Pipeline Flow**
```mermaid
graph TD
    subgraph "Input Space"
        RAW["Raw Markdown String"]
    end

    subgraph "Code Entity Space (packages/cli/src/linter/)"
        LH["lint() function"]
        PH["ParserHandler"]
        MH["ModelHandler"]
        RL["runLinter()"]
        TH["TailwindEmitterHandler"]
    end

    RAW --> LH
    LH --> PH
    PH -- "ParsedDesignSystem" --> MH
    MH -- "DesignSystemState" --> RL
    MH -- "DesignSystemState" --> TH
    
    RL -- "Findings" --> REPORT["LintReport"]
    TH -- "TailwindConfig" --> REPORT
    MH -- "Resolved Model" --> REPORT
```
Sources: [packages/cli/src/linter/lint.ts:56-111](), [packages/cli/src/linter/index.ts:16-51]()

### Usage Example
```typescript
import { lint } from '@google/design.md/linter';

const content = `---
name: My System
colors:
  primary: "#0000ff"
---
# My System`;

const report = lint(content);

console.log(report.designSystem.name); // "My System"
console.log(report.summary.errors);     // 0
```
Sources: [packages/cli/src/linter/lint.ts:56-111]()

## The `LintReport` Object

The `LintReport` interface provides the complete state of the design system after processing.

| Property | Type | Description |
| :--- | :--- | :--- |
| `designSystem` | `DesignSystemState` | The fully resolved model including colors, typography, and components. [packages/cli/src/linter/lint.ts:32]() |
| `findings` | `Finding[]` | Array of all errors, warnings, and info messages. [packages/cli/src/linter/lint.ts:34]() |
| `summary` | `{ errors, warnings, infos }` | Aggregate counts for quick status checks. [packages/cli/src/linter/lint.ts:36]() |
| `tailwindConfig` | `TailwindEmitterResult` | Ready-to-use Tailwind CSS theme extension object. [packages/cli/src/linter/lint.ts:38]() |
| `sections` | `string[]` | List of H2 headings found in the document. [packages/cli/src/linter/lint.ts:40]() |
| `documentSections` | `Array<{heading, content}>` | The partitioned document sections. [packages/cli/src/linter/lint.ts:42]() |

Sources: [packages/cli/src/linter/lint.ts:30-43]()

## Advanced Exports

For specialized use cases, the library exports internal handlers, specific rule functions, and serialization utilities.

### Linter Runner and Rules
You can run the linter independently of the parser if you already have a `DesignSystemState` object.
*   `runLinter(state, rules?)`: Executes the linting suite. [packages/cli/src/linter/index.ts:36]()
*   `preEvaluate(state, rules?)`: Groups findings into a graded edit menu (fixes/improvements/suggestions). [packages/cli/src/linter/linter/runner.ts:53-70]()
*   `DEFAULT_RULES`: An array of the standard rules used by the CLI. [packages/cli/src/linter/index.ts:37]()
*   **Individual Rules**: The library exports specific rule functions for granular control, including newer rules:
    *   `unknownKey`: Typos in YAML keys. [packages/cli/src/linter/index.ts:48]()
    *   `tokenLikeIgnored`: Unrecognized keys that look like tokens. [packages/cli/src/linter/index.ts:49]()
    *   `omitted`: Validation of the `omitted` frontmatter field. [packages/cli/src/linter/index.ts:50]()
    *   `brokenRef`, `missingPrimary`, `contrastCheck`, `orphanedTokens`, `tokenSummary`, `missingSections`, `missingTypography`. [packages/cli/src/linter/index.ts:41-47]()

### Emitters and Serializers
Beyond the standard `lint()` output, you can use specific emitters for different formats:
*   `TailwindEmitterHandler`: Generates Tailwind v3 theme objects. [packages/cli/src/linter/index.ts:53]()
*   `TailwindV4EmitterHandler` & `serializeTailwindV4`: Generates Tailwind v4 `@theme` CSS. [packages/cli/src/linter/index.ts:54-55]()
*   `DtcgEmitterHandler`: Generates W3C Design Token Community Group (DTCG) JSON. [packages/cli/src/linter/index.ts:56]()
*   `CssVarsEmitterHandler` & `serializeCssVars`: Generates a `:root` CSS custom properties block. [packages/cli/src/linter/index.ts:57-58]()

### The Fixer
The API provides a utility to programmatically correct section ordering in a `DESIGN.md` file.
*   `fixSectionOrder(input: FixerInput): FixerResult`: Reorders Markdown sections to match the canonical specification. [packages/cli/src/linter/index.ts:59]()

## Type Definitions

The library exports comprehensive TypeScript types for the resolved model. This is essential for building tools that consume design tokens with type safety.

**Model Entity Mapping**
```mermaid
classDiagram
    class DesignSystemState {
        +String name
        +Map~String, ResolvedColor~ colors
        +Map~String, ResolvedTypography~ typography
        +Map~String, ResolvedDimension~ spacing
        +Map~String, ComponentDef~ components
    }
    class ResolvedColor {
        +String hex
        +Number luma
    }
    class ResolvedTypography {
        +String fontFamily
        +ResolvedDimension fontSize
        +Number fontWeight
    }
    class ResolvedDimension {
        +Number value
        +String unit
    }
    DesignSystemState --> ResolvedColor
    DesignSystemState --> ResolvedTypography
    ResolvedTypography --> ResolvedDimension
```
Sources: [packages/cli/src/linter/model/spec.ts:21-28](), [packages/cli/src/linter/index.ts:21-28]()

### Key Interfaces
*   `DesignSystemState`: The root container for all resolved tokens. [packages/cli/src/linter/index.ts:22]()
*   `ResolvedColor`: Includes the hex code and calculated luminance for contrast checks. [packages/cli/src/linter/index.ts:23]()
*   `Finding`: Represents a single linter issue, including `severity` and `message`. [packages/cli/src/linter/index.ts:29]()

Sources: [packages/cli/src/linter/index.ts:20-33](), [packages/cli/src/linter/lint.ts:25-43]()

---

