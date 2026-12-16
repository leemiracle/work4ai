# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [PHILOSOPHY.md](PHILOSOPHY.md)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)

</details>



The `design.md` project provides a format specification and a set of tools designed to describe visual identities to coding agents. It bridges the gap between human design rationale and machine-executable design tokens by combining YAML frontmatter with Markdown prose [README.md:1-10]().

## Purpose and Scope

The core philosophy of `design.md` is to provide agents with a persistent, structured understanding of a design system. While design tokens (YAML) provide exact values for colors, typography, and spacing, the prose (Markdown) explains the "why" behind those values, guiding the agent in how to apply them correctly across a UI [README.md:7-10]().

The project prioritizes clarity of intent over raw precision; a specific design reference (e.g., "A 1970s graduate lecture handout") carries more useful architectural information for an LLM than a list of adjectives [PHILOSOPHY.md:48-53]().

### The Dual-Structure Document

A standard `DESIGN.md` file is divided into two layers:
1.  **YAML Frontmatter**: Machine-readable tokens including `colors`, `typography`, `rounded`, `spacing`, and `components` [README.md:102-119](). It also supports an `omitted` key to explicitly skip standard sections [README.md:116]().
2.  **Markdown Body**: Human-readable rationale organized into canonical `##` sections (Overview, Colors, Typography, Layout, etc.) [README.md:130-143]().

For a detailed breakdown of the format, see [The DESIGN.md Format](#2).

Sources: [README.md:1-15](), [PHILOSOPHY.md:1-18](), [README.md:112-128]()

## System Architecture

The project is built as a monorepo containing the CLI tool, specification documentation, and examples. The following diagram illustrates how the CLI interacts with a `DESIGN.md` file to produce various outputs.

**Diagram: design.md Processing Pipeline**

```mermaid
graph TD
    subgraph "Natural Language & Design Space"
        Doc["DESIGN.md File"]
        Prose["Markdown Prose (Rationale)"]
    end

    subgraph "Code Entity Space (@google/design.md CLI)"
        CLI["packages/cli/src/index.ts"]
        Lint["lint command"]
        Diff["diff command"]
        Export["export command"]
        Spec["spec command"]
    end

    subgraph "Output Space"
        Findings["JSON Findings (WCAG/Structure)"]
        Tailwind["Tailwind JSON/CSS (v3 & v4)"]
        DTCG["W3C DTCG tokens.json"]
        CSSVars["CSS Variables (:root)"]
        Regressions["Regression Report"]
    end

    Doc --> CLI
    CLI --> Lint
    CLI --> Diff
    CLI --> Export
    CLI --> Spec

    Lint --> Findings
    Diff --> Regressions
    Export --> Tailwind
    Export --> DTCG
    Export --> CSSVars
```

Sources: [packages/cli/package.json:25-38](), [README.md:52-88](), [packages/cli/src/commands/export-exit-code.test.ts:35-45]()

## Monorepo Organization

The project uses a monorepo structure managed by `Turbo` and `Bun` (version ≥ 1.3.9) [package.json:4-19]().

| Directory | Description |
| :--- | :--- |
| `packages/cli` | The primary `@google/design.md` package containing the linter, exporter, and CLI binary. Supports `design.md` and `designmd` bin aliases [packages/cli/package.json:1-28](). |
| `docs/` | Contains the generated format specification (`spec.md`) [README.md:99](). |
| `examples/` | Sample design systems (e.g., Atmospheric Glass, Paws and Paths) used for testing and demonstration [README.md:11-48](). |
| `.agents/` | Skill definitions and DX rubrics for AI agents interacting with the codebase. |

**Diagram: Monorepo Dependency Graph**

```mermaid
graph LR
    subgraph "Root Workspace [design-monorepo]"
        Root["package.json"]
        Turbo["turbo.json"]
    end

    subgraph "Packages"
        CLI["@google/design.md (packages/cli)"]
        Linter["linter/ (Internal API)"]
    end

    subgraph "Runtimes & Distribution"
        Bun["Bun (Runtime/Test/Build)"]
        Node["Node.js >= 18.0.0"]
        NPM["NPM Registry"]
    end

    Root --> CLI
    Turbo --> CLI
    CLI --> Bun
    CLI --> Node
    CLI --> NPM
```

For a deeper dive into the folder structure and build pipeline, see [Repository Structure](#1.2).

Sources: [package.json:1-19](), [packages/cli/package.json:1-40](), [bun.lock:1-41]()

## Key Capabilities

The `design.md` toolset provides four primary commands accessible via the CLI:

*   **`lint`**: Validates structural correctness, catches broken token references, and checks WCAG contrast ratios. It returns a non-zero exit code if errors are found [README.md:56-71](), [packages/cli/src/commands/export-exit-code.test.ts:41-44]().
*   **`diff`**: Compares two versions of a design system to detect token-level changes and findings regressions [README.md:75-95]().
*   **`export`**: Transforms tokens into formats like Tailwind (v3/v4), W3C DTCG, or CSS Variables. Export succeeds (exit code 0) even if lint findings are present, provided the output can be generated [packages/cli/src/commands/export-exit-code.test.ts:35-39]().
*   **`spec`**: Outputs the format specification or the active linting rules table for use in agent prompts [README.md:200-210]().

For installation and quick-start instructions, see [Getting Started](#1.1).

Sources: [packages/cli/package.json:25-38](), [README.md:52-88](), [packages/cli/src/commands/export-exit-code.test.ts:1-45]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [turbo.json](turbo.json)

</details>



This page provides the technical requirements and procedures for setting up the `design.md` monorepo, installing dependencies, and utilizing the CLI tool. `design.md` is a format specification and toolset designed to bridge the gap between design tokens and human-readable design rationale [README.md:1-8]().

## Prerequisites

To develop or run the `design.md` toolset from source, the following environment is required:

*   **Bun ≥ 1.3.9**: Used as the primary package manager and test runner [package.json:7](), [bun.lock:9]().
*   **Node.js ≥ 22.0.0**: Recommended for runtime compatibility, though the package supports Node ≥ 18.0.0 [packages/cli/package.json:22-24]().
*   **TypeScript**: The codebase is written in TypeScript and requires version 5.x or later [packages/cli/package.json:68]().

Sources: [package.json:7-20](), [packages/cli/package.json:22-24](), [packages/cli/package.json:62-68](), [bun.lock:1-13]()

## Monorepo Setup

The project is structured as a monorepo using **Turbo** to manage the build pipeline and task graph [package.json:9-11](), [turbo.json:1-14]().

### Installation Steps

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/google-labs-code/design.md.git
    cd design.md
    ```

2.  **Install dependencies**:
    Use Bun to install all workspace dependencies and link packages.
    ```bash
    bun install
    ```

3.  **Build the CLI**:
    The build process uses `bun build` to target Node.js, `tsc` to emit type declarations, and copies the `spec-config.yaml` and `spec.md` files into the distribution folder [packages/cli/package.json:44]().
    ```bash
    bun run build
    ```

### Repository Execution Flow

The following diagram illustrates how the monorepo setup connects the high-level project structure to the specific code entities used during the build and execution process.

**Monorepo Build and Execution Flow**
```mermaid
graph TD
  subgraph "Project_Root"
    "ROOT[design-monorepo]" -- "manages" --> "TURBO[Turbo Task Graph]"
    "ROOT" -- "configures" --> "LOCK[bun.lock]"
  end

  subgraph "Package_google_design_md"
    "CLI_PKG[packages/cli/package.json]" -- "defines bin" --> "BIN[design.md / designmd]"
    "CLI_PKG" -- "script build" --> "BUILD_PROC[bun build + tsc]"
    "BUILD_PROC" -- "outputs" --> "DIST[packages/cli/dist/index.js]"
  end

  "TURBO" -- "triggers" --> "BUILD_PROC"
  "DIST" -- "entry point for" --> "BIN"
```
Sources: [package.json:4-19](), [packages/cli/package.json:25-28](), [packages/cli/package.json:44](), [turbo.json:1-14]()

## Quick-Start CLI Commands

The `@google/design.md` package provides a CLI for validating, comparing, and exporting design systems. On Windows, use the `designmd` alias to avoid file association conflicts [README.md:203-214]().

### 1. Linting
Validates a `DESIGN.md` file against the specification, checking for broken references, contrast ratios, and structural issues [README.md:52-54]().
```bash
npx @google/design.md lint DESIGN.md
```
The `lint` command returns a JSON report containing a `findings` array and a `summary` [README.md:60-71]().

### 2. Diffing
Compares two versions of a design system to detect regressions or token changes [README.md:73-77]().
```bash
npx @google/design.md diff DESIGN.md DESIGN-v2.md
```

### 3. Exporting
Generates code-ready tokens in various formats including Tailwind (v3/v4), DTCG, and CSS Variables.
```bash
# Tailwind v3 JSON
npx @google/design.md export --format json-tailwind DESIGN.md

# CSS Variables
npx @google/design.md export --format css-vars DESIGN.md
```
Note: `export` exits with code `0` on successful generation even if lint findings exist, whereas `lint` exits with `1` on findings [packages/cli/src/commands/export-exit-code.test.ts:35-44]().

### CLI Implementation Map

This diagram bridges the natural language commands to the internal implementation details within the `packages/cli` source.

**CLI Command to Code Mapping**
```mermaid
graph LR
  subgraph "User_Space_CLI"
    "CMD_LINT[lint]"
    "CMD_DIFF[diff]"
    "CMD_EXPORT[export]"
    "CMD_SPEC[spec]"
  end

  subgraph "Code_Entity_Space"
    "INDEX[packages/cli/src/index.ts]" -- "routes via" --> "CITTY[citty]"
    "CITTY" -- "invokes" --> "LINTER_API[linter/index.ts: lint]"
    "LINTER_API" -- "orchestrates" --> "PARSER[ParserHandler]"
    "LINTER_API" -- "orchestrates" --> "MODEL[ModelHandler]"
    "LINTER_API" -- "orchestrates" --> "RULES[runLinter]"
  end

  "CMD_LINT" --> "INDEX"
  "CMD_DIFF" --> "INDEX"
  "CMD_EXPORT" --> "INDEX"
  "CMD_SPEC" --> "INDEX"
```
Sources: [packages/cli/package.json:25-28](), [packages/cli/package.json:52](), [packages/cli/src/commands/export-exit-code.test.ts:22-25](), [README.md:183-214]()

## Development Workflow

To run the CLI in development mode without building:
```bash
# From root
bun run cli lint examples/atmospheric-glass/DESIGN.md
```
This executes `packages/cli/src/index.ts` directly using Bun's runtime [package.json:12](), [packages/cli/package.json:45]().

### Running Tests
Tests are executed using the Bun test runner across the workspace [package.json:10](), [packages/cli/package.json:46]().
```bash
bun test
```

Sources: [package.json:8-12](), [packages/cli/package.json:43-50](), [.github/workflows/test.yml:39-40]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [tsconfig.base.json](tsconfig.base.json)
- [turbo.json](turbo.json)

</details>



This page provides a technical map of the `design.md` monorepo. It details the layout of the workspace, the configuration of the build pipeline, and how the various packages and assets interact to form the project ecosystem.

## Monorepo Layout

The project is organized as a monorepo using **Bun Workspaces** and **Turborepo** to manage dependencies and task execution.

### Root Directory Structure

| Path | Purpose |
| :--- | :--- |
| `packages/cli` | The primary codebase containing the Linter logic, CLI commands, and Emitters [packages/cli/package.json:2-4](). |
| `examples/` | Sample design systems (e.g., `atmospheric-glass`, `paws-and-paths`) used for testing and demonstration [.github/workflows/test.yml:46-46](). |
| `.agents/skills/` | Reusable skill definitions for AI agents to assist in development (TDD, Typed Contracts, etc.). |
| `.github/workflows/` | CI/CD pipeline definitions for automated testing and smoke tests [.github/workflows/test.yml:15-15](). |
| `package.json` | Root workspace configuration defining member packages and global scripts [package.json:4-6](). |
| `turbo.json` | Task runner configuration for build, test, and lint orchestration [turbo.json:1-13](). |
| `tsconfig.base.json` | Shared TypeScript compiler settings for all packages [tsconfig.base.json:1-14](). |

### Logical Component Mapping

The following diagram maps the high-level system concepts to their specific implementation locations within the repository.

**Diagram: System Concept to Code Entity Mapping**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'The Linter'"]
    B["'The CLI'"]
    C["'The Specification'"]
    D["'Design Examples'"]
  end

  subgraph "Code Entity Space"
    A --> E["packages/cli/src/linter/"]
    B --> F["packages/cli/src/index.ts"]
    C --> G["docs/spec.md"]
    D --> H["examples/atmospheric-glass/DESIGN.md"]
  end
  
  style E stroke-dasharray: 5 5
  style F stroke-dasharray: 5 5
```
Sources: [package.json:4-6](), [package.json:12-12](), [.github/workflows/test.yml:46-46](), [packages/cli/package.json:44-44]()

## Build Pipeline & Task Graph

The repository uses **Turborepo** to manage the dependency graph between tasks. The pipeline is defined in `turbo.json`.

### Task Dependencies
- **build**: Compiles TypeScript source into the `dist/` directory. It depends on the successful build of any upstream dependencies [turbo.json:4-7]().
- **test**: Runs the test suite using the Bun test runner. This task requires a fresh build to ensure integration tests run against the latest artifacts [turbo.json:8-10]().
- **lint**: Executes code quality checks (TypeScript `noEmit`) across the workspace [turbo.json:11-11](), [packages/cli/package.json:47-47]().

**Diagram: Turbo Task Graph**
```mermaid
graph LR
  subgraph "Task Execution Flow"
    direction LR
    "lint"
    "build" --> "test"
  end

  subgraph "CLI Build Specifics"
    "packages/cli/src/index.ts" -- "bun build" --> "packages/cli/dist/index.js"
    "packages/cli/src/linter/spec-config.yaml" -- "cp" --> "packages/cli/dist/linter/"
  end
```
Sources: [turbo.json:1-13](), [package.json:9-11](), [packages/cli/package.json:44-44]()

## Package: @google/design.md (CLI)

The core logic resides in `packages/cli`. This package is responsible for both the programmatic API and the command-line interface.

- **Source Root**: `packages/cli/src/` [packages/cli/tsconfig.json:9-9]()
- **Build Output**: `packages/cli/dist/` [packages/cli/package.json:18-18](), [packages/cli/tsconfig.json:8-8]()
- **Entry Points**: 
    - `design.md` and `designmd` binaries point to `./dist/index.js` [packages/cli/package.json:25-28]().
    - Programmatic exports for `@google/design.md` and `@google/design.md/linter` [packages/cli/package.json:29-38]().

The build script uses `bun build` for bundling and `tsc` for generating type declarations [packages/cli/package.json:44-44]().

## Continuous Integration (CI)

The CI pipeline, defined in `.github/workflows/test.yml`, ensures repository health through several stages of validation:

1.  **Environment Setup**: Installs Bun (v1.3.9) and project dependencies [ .github/workflows/test.yml:29-34]().
2.  **Linting**: Runs `bun run lint` (Turbo-orchestrated) [ .github/workflows/test.yml:36-37]().
3.  **Unit & Integration Tests**: Runs `bun run test` [ .github/workflows/test.yml:39-40]().
4.  **CLI Compilation**: Builds the CLI package via `bun run build` [ .github/workflows/test.yml:42-43]().
5.  **Node.js Smoke Test**: Verifies that the compiled `dist/index.js` can be executed by Node.js to lint an example [ .github/workflows/test.yml:45-46]().
6.  **Tarball Smoke Test**: Simulates a production environment by packing the CLI into a `.tgz` file, installing it in a temporary directory, and running both the binary and the programmatic API [ .github/workflows/test.yml:48-57]().
7.  **Windows Smoke Test**: Verifies the package works on Windows using standard Node.js [ .github/workflows/test.yml:59-75]().

**Diagram: CI Validation Flow**
```mermaid
sequenceDiagram
    participant CI as "GitHub Actions"
    participant Bun as "Bun Runtime"
    participant Node as "Node.js Runtime"
    
    CI->>Bun: bun install
    CI->>Bun: bun run test
    CI->>Bun: bun run build
    CI->>Node: node packages/cli/dist/index.js lint examples/atmospheric-glass/DESIGN.md
    CI->>CI: npm pack (packages/cli)
    CI->>Node: npx design.md lint DESIGN.md
    CI->>Node: node -e "import('@google/design.md/linter')"
```
Sources: [.github/workflows/test.yml:23-77]()

## Development Environment

- **Bun**: Used as the primary runtime (v1.3.9), package manager, and test runner [package.json:7-11]().
- **TypeScript**: Configured with strict type checking. The `tsconfig.base.json` enables `exactOptionalPropertyTypes` and `noUncheckedIndexedAccess` for increased safety [tsconfig.base.json:6-8]().
- **Workspaces**: Defined in the root `package.json` to include all directories under `packages/*` [package.json:4-6]().

Sources: [package.json:1-20](), [tsconfig.base.json:1-14](), [bun.lock:4-13]()

---

# Page: The DESIGN.md Format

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

# Page: YAML Frontmatter Schema

# YAML Frontmatter Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [packages/cli/src/linter/spec-config.ts](packages/cli/src/linter/spec-config.ts)
- [packages/cli/src/linter/spec-config.yaml](packages/cli/src/linter/spec-config.yaml)
- [packages/cli/src/linter/spec-gen/spec.mdx](packages/cli/src/linter/spec-gen/spec.mdx)

</details>



The YAML frontmatter of a `DESIGN.md` file serves as the machine-readable source of truth for design tokens. It allows AI agents, CLI tools, and build pipelines to programmatically extract and transform design decisions into code artifacts like Tailwind configurations, CSS Variables, or W3C Design Token JSON (DTCG) files [docs/spec.md:12-15]().

The frontmatter is defined as a YAML block at the very beginning of the document, delimited by triple dashes (`---`) [docs/spec.md:17-18]().

## Top-Level Keys

The schema consists of several top-level keys that categorize the design system's tokens.

| Key | Type | Description |
| :--- | :--- | :--- |
| `version` | `string` | The version of the DESIGN.md spec (currently "alpha") [docs/spec.md:44](). |
| `name` | `string` | The human-readable name of the design system [docs/spec.md:45](). |
| `description` | `string` | (Optional) A brief description of the design system [docs/spec.md:46](). |
| `omitted` | `string[] \| OmittedSection[]` | (Optional) Sections intentionally left out to suppress linter warnings [docs/spec.md:47](). |
| `colors` | `map<string, Color>` | Key-value pairs of color tokens [docs/spec.md:48-49](). |
| `typography` | `map<string, Typography>` | Key-value pairs of typography style objects [docs/spec.md:50-51](). |
| `rounded` | `map<string, Dimension>` | Scale levels for border radii (e.g., `sm`, `md`, `full`) [docs/spec.md:52-53](). |
| `spacing` | `map<string, Dimension \| number>` | Scale levels for layout spacing and margins [docs/spec.md:54-55](). |
| `components` | `map<string, Component>` | Component-specific token overrides and mappings [docs/spec.md:56-59](). |

**Sources:** [docs/spec.md:43-61](), [packages/cli/src/linter/spec-config.ts:49-70]()

## Primitive Type Definitions

### Color
A `Color` value is any valid CSS color string. Supported formats include Hex (`#RRGGBB`), Named colors, functional notation (`rgb()`, `oklch()`), and mixing (`color-mix`) [docs/spec.md:63-69](). Hex notation is the recommended default [docs/spec.md:73]().
*   **Internal Handling**: All color values are internally converted to sRGB for WCAG contrast checking [docs/spec.md:71]().
*   **Example:** `primary: "#1A1C1E"` [docs/spec.md:26]()

### Dimension
A `Dimension` is a string consisting of a numeric value and a unit suffix. Valid units are `px`, `em`, and `rem` [docs/spec.md:85]().
*   **Example:** `fontSize: 16px` [packages/cli/src/linter/spec-config.yaml:151]()

### Typography
A `Typography` token is an object containing properties that define a text style.

| Property | Type | Description |
| :--- | :--- | :--- |
| `fontFamily` | `string` | The name of the font family [docs/spec.md:75](). |
| `fontSize` | `Dimension` | The size of the text [docs/spec.md:76](). |
| `fontWeight` | `number` | Numeric weight (e.g., `400`, `700`). Can be bare number or quoted string [docs/spec.md:77](). |
| `lineHeight` | `Dimension \| number` | Unitless numbers (e.g., `1.6`) are multipliers of `fontSize` [docs/spec.md:78](). |
| `letterSpacing`| `Dimension` | Spacing between characters [docs/spec.md:79](). |
| `fontFeature` | `string` | Maps to CSS `font-feature-settings` [docs/spec.md:80-81](). |
| `fontVariation`| `string` | Maps to CSS `font-variation-settings` [docs/spec.md:82-83](). |

**Sources:** [docs/spec.md:75-85](), [packages/cli/src/linter/spec-config.yaml:65-83]()

## Omitted Sections

The `omitted` key allows authors to explicitly declare that certain sections are not part of the design system. This suppresses `missing-sections` linter warnings [docs/spec.md:87-88]().

Entries can be simple strings or objects with a reason:
```yaml
omitted:
  - spacing
  - section: rounded
    reason: "No rounded corners defined in brand book"
```
**Sources:** [docs/spec.md:87-96](), [packages/cli/src/linter/spec-config.ts:53-61]()

## Token Reference Syntax

Tokens can reference other tokens using the `{path.to.token}` syntax [docs/spec.md:13]().

1.  **Primitive References:** In most sections (colors, rounded, spacing), a reference must point to a primitive value (e.g., a specific hex code) [docs/spec.md:98]().
    *   `backgroundColor: "{colors.primary-60}"`
2.  **Composite References:** Within the `components` section, references can point to entire objects, such as a typography style [docs/spec.md:98]().
    *   `typography: "{typography.label-md}"`

**Sources:** [docs/spec.md:98](), [packages/cli/src/linter/spec-config.yaml:162-164]()

## Data Flow and Implementation

The schema is governed by a single source of truth: `spec-config.yaml` [packages/cli/src/linter/spec-config.ts:24-25](). This configuration is loaded by the `ConfigSchema` (a Zod object) to ensure runtime type safety during parsing and linting [packages/cli/src/linter/spec-config.ts:49-70]().

### Schema Loading and Validation
The following diagram illustrates how the YAML configuration is transformed into code entities used by the system.

**Title: Configuration to Code Entity Mapping**
```mermaid
graph TD
  subgraph "Natural Language / Spec Space"
    [SpecConfigYAML] -- "Defines" --> [TypographyProps]
    [SpecConfigYAML] -- "Defines" --> [SectionNames]
    [SpecConfigYAML] -- "Defines" --> [Units]
  end

  subgraph "Code Entity Space (packages/cli/src/linter/)"
    [spec-config.yaml] --> [loadSpecConfig]
    [loadSpecConfig] --> [ConfigSchema]
    [ConfigSchema] -- "Validates" --> [ParsedConfig]
    [ParsedConfig] --> [getSpecConfig]
    
    [getSpecConfig] -- "populates" --> [VALID_TYPOGRAPHY_PROPS]
    [getSpecConfig] -- "populates" --> [CANONICAL_ORDER]
    [getSpecConfig] -- "populates" --> [STANDARD_UNITS]
  end

  style [spec-config.yaml] stroke-dasharray: 5 5
```
**Sources:** [packages/cli/src/linter/spec-config.ts:35-79](), [packages/cli/src/linter/spec-config.ts:89-95](), [packages/cli/src/linter/spec-config.ts:141-193]()

### Token Resolution Flow
When the CLI processes a `DESIGN.md` file, it passes the YAML through a model handler that resolves references and validates types against the schema.

**Title: Frontmatter Token Resolution Pipeline**
```mermaid
graph LR
  subgraph "Input Space"
    [DESIGN.md] -- "extract frontmatter" --> [RawYAML]
  end

  subgraph "Processing Space"
    [RawYAML] -- "ParserHandler" --> [ParsedDesignSystem]
    [ParsedDesignSystem] -- "ModelHandler" --> [DesignSystemState]
    [DesignSystemState] -- "resolve references" --> [ResolvedTokens]
  end

  subgraph "Output Space"
    [ResolvedTokens] -- "TailwindEmitterHandler" --> [tailwind.config.json]
    [ResolvedTokens] -- "CssVarsEmitterHandler" --> [vars.css]
    [ResolvedTokens] -- "DtcgEmitterHandler" --> [tokens.json]
  end
```
**Sources:** [docs/spec.md:12-15](), [packages/cli/src/linter/spec-config.ts:177-186]()

## Component Sub-Tokens

The `components` key allows for granular control over UI elements. The schema restricts the properties (sub-tokens) allowed within a component definition to ensure consistency [packages/cli/src/linter/spec-config.yaml:85]().

Valid sub-tokens include:
*   `backgroundColor` (Color) [packages/cli/src/linter/spec-config.yaml:86]()
*   `textColor` (Color) [packages/cli/src/linter/spec-config.yaml:88]()
*   `typography` (Typography object or reference) [packages/cli/src/linter/spec-config.yaml:90]()
*   `rounded` (Dimension) [packages/cli/src/linter/spec-config.yaml:92]()
*   `padding` (Dimension) [packages/cli/src/linter/spec-config.yaml:94]()
*   `size`, `height`, `width` (Dimension) [packages/cli/src/linter/spec-config.yaml:96-101]()

**Sources:** [packages/cli/src/linter/spec-config.yaml:85-101](), [packages/cli/src/linter/spec-config.ts:161]()

---

# Page: Markdown Section Structure

# Markdown Section Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [packages/cli/src/linter/spec-config.yaml](packages/cli/src/linter/spec-config.yaml)
- [packages/cli/src/linter/spec-gen/spec.mdx](packages/cli/src/linter/spec-gen/spec.mdx)

</details>



The `DESIGN.md` format enforces a specific structure for the Markdown body to ensure consistency across different design systems and compatibility with automated tooling. While the YAML frontmatter contains machine-readable tokens, the Markdown sections provide the human-readable rationale, brand voice, and usage guidelines.

## Purpose and Scope

This page defines the canonical ordering and semantics of the eight standard `<h2>` sections in a `DESIGN.md` file. It details how the system handles section aliases, duplicate headings, and unknown content during parsing and linting.

## Canonical Section Order

Every `DESIGN.md` document follows a predefined sequence. While sections can be omitted if not relevant to a specific project, those that are present must appear in the order listed below [docs/spec.md:102-104]().

| Order | Canonical Name | Aliases | Purpose |
| :--- | :--- | :--- | :--- |
| 1 | **Overview** | Brand & Style | Holistic description of look, feel, personality, and target audience [docs/spec.md:117-121](). |
| 2 | **Colors** | - | Definition of color palettes and semantic roles (primary, secondary, etc.) [docs/spec.md:123-130](). |
| 3 | **Typography** | - | Strategy for font families, weights, and semantic levels (headline, body, etc.) [docs/spec.md:114-121](). |
| 4 | **Layout** | Layout & Spacing | Grid strategies, spacing scales, and micro-adjustment rules [docs/spec.md:148-152](). |
| 5 | **Elevation & Depth** | Elevation | Rules for shadows, layering, and Z-axis hierarchy [docs/spec.md:110-110](). |
| 6 | **Shapes** | - | Corner radius strategies and geometric language [docs/spec.md:111-111](). |
| 7 | **Components** | - | Specific styling for UI elements like buttons and inputs [docs/spec.md:112-112](). |
| 8 | **Do's and Don'ts** | - | Visual examples or prose regarding correct and incorrect usage [docs/spec.md:113-113](). |

**Sources:** [docs/spec.md:102-113](), [packages/cli/src/linter/spec-config.yaml:49-63]()

## Alias Resolution and Validation

The system uses a configuration-driven approach to identify sections. This allows for flexibility in naming (e.g., using "Brand & Style" instead of "Overview") while maintaining a strict internal model.

### Resolution Logic
The system identifies sections based on the `sections` configuration in `spec-config.yaml` [packages/cli/src/linter/spec-config.yaml:49-63](). The linter uses these definitions to resolve user-provided headings to their canonical names.

### Implementation Flow
The `spec-config.yaml` acts as the single source of truth [packages/cli/src/linter/spec-config.yaml:16-17](). It is used to generate constants that the linter and documentation generator consume.

**Data Flow: From Config to Runtime Constants**
```mermaid
graph TD
    subgraph "Natural Language Space"
        H2["## Brand & Style"]
        H2_2["## Layout & Spacing"]
    end

    subgraph "Configuration Space (spec-config.yaml)"
        YAML["sections list"]
    end

    subgraph "Code Entity Space"
        CANONICAL["CANONICAL_ORDER"]
        ALIASES["SECTION_ALIASES"]
        Parser["ParserHandler"]
    end

    YAML -- "defines" --> CANONICAL
    YAML -- "defines" --> ALIASES
    H2 -- "parsed by" --> Parser
    Parser -- "resolves via" --> ALIASES
    ALIASES -- "returns" --> CanonicalName["Overview"]
```
**Sources:** [packages/cli/src/linter/spec-config.yaml:16-63](), [packages/cli/src/linter/spec-gen/spec.mdx:64-70]()

## Consumer Behavior Rules

The `design.md` linter and parser apply specific rules when encountering structural anomalies in the Markdown body.

### 1. Duplicate Headings
If multiple `<h2>` headings resolve to the same canonical section (e.g., a document contains both `## Overview` and `## Brand & Style`), the parser identifies this as a structural error. The `ParserHandler` extracts H2 section headings and partitions the document [packages/cli/src/linter/spec-gen/spec.mdx:66-67]().

### 2. Unknown Sections
Headings that do not match the canonical list or any registered aliases are preserved. During a reordering operation, unknown sections are typically appended to the end of the document to avoid data loss while maintaining the integrity of the canonical structure.

### 3. Out-of-Order Sections
The `section-order` lint rule validates that the headings appear in the sequence defined in the specification [docs/spec.md:104-113](). If they are misplaced, the `fixSectionOrder` utility can programmatically rewrite the file to restore the correct sequence while preserving the content within each section.

**Code Interaction: Section Reordering**
```mermaid
sequenceDiagram
    participant CLI as "CLI / Linter"
    participant Parser as "ParserHandler"
    participant Spec as "spec-config.yaml"
    participant Fixer as "fixSectionOrder"

    CLI->>Parser: Parse DESIGN.md
    Parser->>Spec: Lookup canonical name/alias
    Spec-->>Parser: Return canonical identity
    Parser-->>CLI: ParsedDesignSystem
    CLI->>Fixer: Apply fixSectionOrder
    Fixer->>Spec: Reference sections order
    Fixer-->>CLI: Reordered Markdown Content
```
**Sources:** [docs/spec.md:102-113](), [packages/cli/src/linter/spec-config.yaml:49-63]()

## Technical Details

### Typography Properties
Within the `## Typography` section, the Markdown often describes properties that must align with the YAML schema. The system validates these against the `typography_properties` defined in the spec [packages/cli/src/linter/spec-config.yaml:65-83]().
* Supported properties include: `fontFamily`, `fontSize`, `fontWeight`, `lineHeight`, `letterSpacing`, `fontFeature`, and `fontVariation`.

### Component Sub-tokens
Similarly, the `## Components` section prose relates to tokens validated against the `component_sub_tokens` registry [packages/cli/src/linter/spec-config.yaml:85-101]().
* Supported sub-tokens include: `backgroundColor`, `textColor`, `typography`, `rounded`, `padding`, `size`, `height`, and `width`.

### Omitted Sections
The `omitted` field in YAML frontmatter allows users to explicitly declare that a section is missing. This suppresses linter warnings for that specific section [docs/spec.md:87-96](). It accepts either a simple string or an object containing a `reason` [packages/cli/src/linter/spec-gen/spec.mdx:53-61]().

**Sources:** [packages/cli/src/linter/spec-config.yaml:65-101](), [docs/spec.md:87-96](), [packages/cli/src/linter/spec-gen/spec.mdx:53-61]()

---

# Page: Design Token Types

# Design Token Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [packages/cli/src/linter/model/color-parser.ts](packages/cli/src/linter/model/color-parser.ts)
- [packages/cli/src/linter/model/spec.test.ts](packages/cli/src/linter/model/spec.test.ts)
- [packages/cli/src/linter/model/spec.ts](packages/cli/src/linter/model/spec.ts)
- [packages/cli/src/linter/spec-gen/spec.mdx](packages/cli/src/linter/spec-gen/spec.mdx)

</details>



Design tokens in the `DESIGN.md` format are machine-readable constants defined within the YAML frontmatter. These tokens represent the visual atoms of a design system, ensuring consistency across different platforms and tools. The system adopts a typed approach inspired by the [W3C Design Token JSON spec](https://www.designtokens.org/tr/2025.10/format/#abstract), supporting cross-referencing via a `{path.to.token}` syntax [docs/spec.md:12-13]().

## Core Token Types

The `DESIGN.md` specification defines four primary primitive types and a composite object type.

### 1. Color
Colors are defined as strings representing valid CSS color values [docs/spec.md:63-63]().
*   **Supported Formats**: Hex (`#RRGGBB`, `#RGB`, `#RRGGBBAA`), Named colors (e.g., `cornflowerblue`), Functional notations (`rgb`, `hsl`, `hwb`), and Wide-gamut spaces (`oklch`, `lab`) [docs/spec.md:65-69]().
*   **Processing**: All colors are internally converted to sRGB and calculated for WCAG relative luminance [docs/spec.md:71-71]().
*   **Implementation**: Handled by `parseCssColor` in [packages/cli/src/linter/model/color-parser.ts:68-68]().

### 2. Dimension
Dimensions represent sizes, distances, or radii. They consist of a numeric value followed by a unit suffix [docs/spec.md:85-85]().
*   **Standard Units**: `px`, `em`, `rem` [packages/cli/src/linter/model/spec.ts:177-180]().
*   **Extended Support**: The parser recognizes all standard CSS units (e.g., `vh`, `vw`, `cqi`, `%`) but non-standard units may be flagged by the linter [packages/cli/src/linter/model/spec.ts:129-144]().
*   **Validation**: Values are capped at 64 characters to prevent regex backtracking issues [packages/cli/src/linter/model/spec.ts:151-165]().

### 3. Typography Object
Typography is a composite type containing multiple properties that define text styles [docs/spec.md:50-51]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `fontFamily` | `string` | The name of the font family. |
| `fontSize` | `Dimension` | The size of the text (e.g., `16px`). |
| `fontWeight` | `number` | Numeric weight (e.g., `400`). Accepts bare numbers or strings [docs/spec.md:77-77](). |
| `lineHeight` | `Dimension \| number` | Dimension or unitless multiplier (e.g., `1.2`) [docs/spec.md:78-78](). |
| `letterSpacing` | `Dimension` | Spacing between characters. |
| `fontFeature` | `string` | Maps to CSS `font-feature-settings` [docs/spec.md:80-81](). |
| `fontVariation` | `string` | Maps to CSS `font-variation-settings` [docs/spec.md:82-83](). |

Sources: [packages/cli/src/linter/model/spec.ts:54-63](), [docs/spec.md:75-83]()

### 4. Scale Levels
For `rounded` (corner radii) and `spacing`, the system uses named scale levels. While any descriptive string is valid, common level names include `xs`, `sm`, `md`, `lg`, `xl`, and `full` [docs/spec.md:61-61]().

*   **Spacing**: Accepts `Dimension` or bare `number` (which emitters typically treat as pixels or scale multipliers) [docs/spec.md:54-55]().

## Color Role Vocabulary

The specification encourages a semantic vocabulary for colors. At least the `primary` color palette must be defined [docs/spec.md:127-127]().

### Semantic Roles
Common conventions for naming palettes include:
*   **Primary**: The core brand color.
*   **Secondary**: Utilitarian elements (borders, captions).
*   **Tertiary**: Interaction drivers and highlights.
*   **Neutral**: Foundation colors (backgrounds, surfaces).

Sources: [docs/spec.md:129-146]()

## Component Sub-tokens

Component tokens allow for specific overrides of UI elements. They are defined as a `map<string, ComponentDef>` [packages/cli/src/linter/model/spec.ts:80-80]().

*   **References**: Components are unique in that they can reference composite values (e.g., `{typography.h1}`) in addition to primitives [docs/spec.md:98-98]().
*   **Structure**: Each component definition tracks its resolved properties and any `unresolvedRefs` encountered during the model build [packages/cli/src/linter/model/spec.ts:91-95]().

## Implementation Data Flow

The `ModelHandler` transforms raw YAML from the `ParsedDesignSystem` into a `DesignSystemState` containing `ResolvedValue` objects.

**Token Resolution Process**
```mermaid
graph TD
    subgraph "Natural Language Space (YAML Frontmatter)"
        ["'#1A1C1E'"]
        ["'1.5rem'"]
        ["'{colors.primary}'"]
    end

    subgraph "Code Entity Space (packages/cli/src/linter/model/)"
        PARSER_COLOR["parseCssColor()"]
        PARSER_DIM["parseDimensionParts()"]
        STATE["DesignSystemState"]
        SYMBOL_TABLE["symbolTable (Flat Lookup)"]
    end

    ["'#1A1C1E'"] --> PARSER_COLOR
    ["'1.5rem'"] --> PARSER_DIM
    ["'{colors.primary}'"] --> SYMBOL_TABLE
    
    PARSER_COLOR --> STATE
    PARSER_DIM --> STATE
    SYMBOL_TABLE --> STATE
```
Sources: [packages/cli/src/linter/model/spec.ts:72-89](), [packages/cli/src/linter/model/color-parser.ts:68-68](), [packages/cli/src/linter/model/spec.ts:158-165]()

## Token Reference Syntax

Tokens reference other values using the `{path.to.token}` syntax. The linter performs cycle detection and nesting depth validation during resolution [packages/cli/src/linter/model/spec.ts:103-105]().

*   **Syntax**: Must match the regex `/^\{[a-zA-Z0-9._-]+\}$/` [packages/cli/src/linter/model/spec.ts:199-201]().
*   **Scope**: References must generally point to primitive values, except within the `components` block [docs/spec.md:98-98]().

**Reference Resolution Logic**
```mermaid
graph LR
    subgraph "YAML Structure"
        ["colors.primary: '#000'"]
        ["components.btn.bg: '{colors.primary}'"]
    end

    subgraph "Code Entity Space (ModelHandler)"
        IS_REF["isTokenReference()"]
        LOOKUP["symbolTable.get()"]
        VAL_TYPE["ResolvedValue Type Check"]
    end

    ["components.btn.bg: '{colors.primary}'"] --> IS_REF
    IS_REF -- "true" --> LOOKUP
    LOOKUP -- "finds colors.primary" --> VAL_TYPE
    VAL_TYPE -- "ResolvedColor" --> FINAL["Component Property Set"]
```
Sources: [packages/cli/src/linter/model/spec.ts:199-201](), [packages/cli/src/linter/model/spec.ts:82-82](), [docs/spec.md:97-98]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/linter/spec-gen/spec-helpers.ts](packages/cli/src/linter/spec-gen/spec-helpers.ts)
- [packages/cli/src/version.test.ts](packages/cli/src/version.test.ts)
- [packages/cli/src/version.ts](packages/cli/src/version.ts)

</details>



The `@google/design.md` CLI is an agent-first tool designed to act as the "hands and eyes" for design system work within a codebase [packages/cli/src/index.ts:27-27](). It provides a suite of commands to validate, compare, and transform `DESIGN.md` files into machine-readable formats like Tailwind configurations, CSS Variables, or W3C Design Tokens.

The CLI is built using the `citty` framework and supports standard I/O conventions, including reading from `stdin` and outputting structured JSON or Markdown [packages/cli/src/index.ts:16-16]().

### Command Architecture
The CLI is organized into four primary sub-commands, each handling a specific stage of the design system lifecycle.

| Command | Purpose | Primary Output |
| :--- | :--- | :--- |
| `lint` | Validates `DESIGN.md` against the specification and design best practices. | JSON Finding Report |
| `diff` | Compares two design systems to identify added, removed, or modified tokens. | Change Delta (JSON/Text) |
| `export` | Transforms the design system into platform-specific configurations. | Tailwind / CSS / DTCG |
| `spec` | Provides introspection into the `DESIGN.md` format and active rules. | Markdown/JSON Spec |

**Sources:** [packages/cli/src/index.ts:23-35](), [README.md:52-95]()

---

### Shared Conventions

#### Installation and Windows Aliasing
The CLI is published as `@google/design.md`. On Windows, the `.md` suffix can conflict with file associations. Users should use the `designmd` alias when running via `npx` to ensure reliable execution [README.md:185-214]().

```bash
# Cross-platform safe execution
npx -p @google/design.md designmd lint DESIGN.md
```

#### Input Handling
All commands that require a file path (e.g., `lint`, `diff`, `export`) support reading from `stdin` by passing `-` as the file argument. If a file cannot be read, the CLI exits with code `2`.

#### Output Formats and Exit Codes
The CLI defaults to JSON output to ensure compatibility with LLM agents and automated pipelines. 
- **Success:** Commands return exit code `0`. Notably, `export` returns `0` even if the source file has lint findings, provided the transformation itself succeeds [packages/cli/src/commands/export-exit-code.test.ts:35-39]().
- **Validation Failure:** `lint` returns `1` if any errors are found [packages/cli/src/commands/export-exit-code.test.ts:41-44]().
- **Regression:** `diff` returns `1` if the `--regression` flag is used and findings have worsened [README.md:76-95]().

**Sources:** [README.md:203-214](), [packages/cli/src/commands/export-exit-code.test.ts:27-45]()

---

### Sub-Commands

#### lint
The `lint` command parses a `DESIGN.md` file and runs it through the internal rule runner. It checks for broken references, missing required sections, and accessibility issues like contrast ratios [README.md:52-71](). For details, see [lint command](#3.1).

#### diff
The `diff` command calculates the delta between two `DESIGN.md` states. It identifies changes in colors, typography, spacing, and shapes, outputting a summary of added, removed, or modified tokens [README.md:73-95](). For details, see [diff command](#3.2).

#### export
The `export` command converts the resolved design system into downstream formats. Supported formats include `--format tailwind` (v3 JSON), `--format css-tailwind` (v4 CSS), `--format dtcg` (W3C tokens.json), and `--format css-vars` (CSS custom properties) [README.md:169-172](). For details, see [export command](#3.3).

#### spec
The `spec` command serves as a self-documenting interface. It can print the full format specification or a table of the currently active linting rules by appending the `--rules` flag [packages/cli/src/linter/spec-gen/spec-helpers.ts:73-82](). For details, see [spec command](#3.4).

**Sources:** [packages/cli/src/index.ts:18-21](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-71]()

---

### Data Flow & Entity Mapping

#### CLI Command Routing
This diagram shows how `citty` routes the `main` entry point to specific command handlers.

```mermaid
graph TD
  subgraph "CLI Entry Space"
    BIN["bin: design.md / designmd"] -- "invokes" --> MAIN["packages/cli/src/index.ts: main"]
  end

  subgraph "Command Entity Space"
    MAIN -- "subCommands" --> LINT["commands/lint.ts: lintCommand"]
    MAIN -- "subCommands" --> DIFF["commands/diff.ts: diffCommand"]
    MAIN -- "subCommands" --> EXPORT["commands/export.ts: exportCommand"]
    MAIN -- "subCommands" --> SPEC["commands/spec.ts: specCommand"]
  end

  subgraph "Internal Logic"
    LINT -- "calls" --> RL["linter/index.ts: lint()"]
    EXPORT -- "uses" --> EMIT["linter/emitters/: EmitterHandlers"]
    SPEC -- "loads" --> HELP["linter/spec-gen/spec-helpers.ts: getSpecContent"]
  end
```
**Sources:** [packages/cli/src/index.ts:23-35](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-40]()

#### Version and Spec Resolution
The CLI resolves its own version and the `spec.md` definition using deterministic path strategies to work across development and bundled environments.

```mermaid
graph LR
  subgraph "Natural Language Space"
    VER["CLI Version"]
    SPEC_MD["Format Specification"]
  end

  subgraph "Code Entity Space"
    VERSION_TS["version.ts: VERSION"] -- "reads" --> PKG_JSON["package.json"]
    PKG_JSON --> VER
    
    HELPERS["spec-helpers.ts: getSpecContent"] -- "Strategy 1: Bundled" --> BUNDLE["dist/spec.md"]
    HELPERS -- "Strategy 2: Dev" --> DOCS["docs/spec.md"]
    BUNDLE & DOCS --> SPEC_MD
  end
```
**Sources:** [packages/cli/src/version.ts:31-40](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-71]()

---

# Page: lint command

# lint command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/cli/src/commands/diff.test.ts](packages/cli/src/commands/diff.test.ts)
- [packages/cli/src/commands/diff.ts](packages/cli/src/commands/diff.ts)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/commands/lint.ts](packages/cli/src/commands/lint.ts)
- [packages/cli/src/utils.test.ts](packages/cli/src/utils.test.ts)
- [packages/cli/src/utils.ts](packages/cli/src/utils.ts)

</details>



The `lint` command is the primary validation tool for `DESIGN.md` files. It performs a comprehensive analysis of the document, spanning structural markdown parsing, design token resolution, and logical rule enforcement. It is designed to be used both as a local development utility and as a gatekeeper in Continuous Integration (CI) pipelines.

### Purpose and Scope
The `lint` command validates that a `DESIGN.md` file adheres to the specification by:
1.  **Parsing** the dual-structure (YAML + Markdown) [packages/cli/src/commands/lint.ts:48-48]().
2.  **Resolving** design tokens, including cross-references and color contrast calculations.
3.  **Executing** a suite of rules to detect missing sections, broken references, accessibility issues, or unknown YAML keys [packages/cli/src/commands/lint.ts:48-48]().
4.  **Reporting** findings in a machine-readable format to facilitate automated tooling [packages/cli/src/commands/lint.ts:50-53]().

---

### Usage

The command is invoked via the `@google/design.md` CLI.

```bash
# Lint a specific file
designmd lint path/to/DESIGN.md

# Lint from stdin
cat DESIGN.md | designmd lint -

# Output in human-readable markdown format
designmd lint DESIGN.md --format markdown
```

#### Arguments
| Argument | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `file` | Positional | Path to the `DESIGN.md` file. Use `-` to read from standard input. | (Required) |
| `--format` | String | Output format: `json` or `markdown` (alias `md`). | `json` |

Sources: [packages/cli/src/commands/lint.ts:24-35](), [packages/cli/src/utils.ts:64-69]()

---

### Data Flow and Execution

The `lint` command follows a linear pipeline that transforms raw markdown text into a structured report. The command logic utilizes the core `lint()` function exported by the linter package [packages/cli/src/commands/lint.ts:48-48]().

#### Linting Pipeline Diagram
This diagram illustrates how the `lint` command bridges natural language markdown into code-ready entities.

"Lint Command Execution Flow"
```mermaid
graph TD
  subgraph "Input Space"
    RAW["Raw DESIGN.md Content"]
  end

  subgraph "Processing Space (Code Entities)"
    readInput["readInput()"]
    lintFn["lint() Core Function"]
    formatOutput["formatOutput()"]
  end

  subgraph "Output Space"
    LR["findings & summary"]
    STDOUT["STDOUT (JSON/Markdown)"]
  end

  RAW --> readInput
  readInput -- "string content" --> lintFn
  lintFn -- "LintReport" --> formatOutput
  formatOutput -- "Formatted String" --> LR
  LR --> STDOUT
```
Sources: [packages/cli/src/commands/lint.ts:36-57](), [packages/cli/src/utils.ts:42-59]()

#### Execution Steps
1.  **Input Reading**: The CLI reads the file content using `readInput()`. If the path is `-`, it reads from `stdin` [packages/cli/src/utils.ts:42-52]().
2.  **Parsing & Validation**: The core `lint()` function parses the YAML frontmatter and Markdown body.
3.  **Rule Execution**: The engine runs the `DEFAULT_RULES` registry, checking for semantic errors like `broken-ref`, `unknown-key`, or `contrast-ratio`.
4.  **Formatting**: `formatOutput()` converts the raw results into the requested format (JSON by default, or Markdown if specified) [packages/cli/src/utils.ts:64-69]().
5.  **Exit Code Determination**: The process exits with code `1` if the summary contains one or more errors, and `0` otherwise [packages/cli/src/commands/lint.ts:56-56]().

---

### Output Format

The default output is a JSON object containing `findings` and a `summary`.

#### JSON Schema
```json
{
  "findings": [
    {
      "severity": "error | warning | info",
      "path": "colors.primary",
      "message": "Description of the issue"
    }
  ],
  "summary": {
    "errors": 1,
    "warnings": 2,
    "infos": 0
  }
}
```
Sources: [packages/cli/src/commands/lint.ts:50-53](), [packages/cli/src/utils.ts:101-111]()

#### Markdown Format
When using `--format markdown`, the CLI produces a structured report suitable for human reading or posting as a PR comment [packages/cli/src/utils.ts:122-138]().

*   **Header**: `# Lint Report`
*   **Summary Line**: Bold counts of errors, warnings, and infos.
*   **Findings List**: A bulleted list of findings, including severity and token path [packages/cli/src/utils.ts:131-134]().

---

### Implementation Details

The `lint` command serves as a thin wrapper around the linter's programmatic API, handling I/O and CLI-specific formatting.

#### CLI to Linter Mapping
This diagram maps the CLI logic to the internal utility and library functions.

"CLI to Linter Handler Mapping"
```mermaid
classDiagram
    class CLI_Lint_Command {
        +run(args)
    }
    class Utils {
        +readInput(path)
        +formatOutput(data, args)
    }
    class LinterCore {
        +lint(content) LintReport
    }

    CLI_Lint_Command --> Utils : calls readInput
    CLI_Lint_Command --> LinterCore : calls lint()
    CLI_Lint_Command --> Utils : calls formatOutput
```
Sources: [packages/cli/src/commands/lint.ts:19-58](), [packages/cli/src/utils.ts:42-69]()

#### Error Handling
If the input file cannot be read (e.g., file not found or permission denied), the command throws a `FileReadError` [packages/cli/src/utils.ts:19-24](). The CLI catches this, prints a `friendlyMessage` to `stderr`, and exits with code `2` [packages/cli/src/commands/lint.ts:41-46]().

Sources: [packages/cli/src/utils.ts:26-35](), [packages/cli/src/commands/lint.ts:40-47]()

---

# Page: diff command

# diff command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/cli/src/commands/diff.test.ts](packages/cli/src/commands/diff.test.ts)
- [packages/cli/src/commands/diff.ts](packages/cli/src/commands/diff.ts)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/commands/lint.ts](packages/cli/src/commands/lint.ts)
- [packages/cli/src/utils.test.ts](packages/cli/src/utils.test.ts)
- [packages/cli/src/utils.ts](packages/cli/src/utils.ts)

</details>



The `diff` sub-command is a diagnostic tool used to compare two `DESIGN.md` files. It identifies changes at the token level (colors, typography, spacing, rounded corners, and components) and calculates the delta in linting findings between the two versions. It is primarily used in CI/CD pipelines to detect design regressions.

## Usage

The command requires two positional arguments representing the "before" and "after" states of the design system.

```bash
design.md diff <before.md> <after.md> [options]
```

### Arguments
| Argument | Type | Description |
| :--- | :--- | :--- |
| `before` | Positional | Path to the baseline `DESIGN.md` file. [packages/cli/src/commands/diff.ts:26-30]() |
| `after` | Positional | Path to the updated `DESIGN.md` file. [packages/cli/src/commands/diff.ts:31-35]() |
| `--format` | String | Output format: `json` (default) or `text`. [packages/cli/src/commands/diff.ts:36-40]() |

**Sources:** [packages/cli/src/commands/diff.ts:20-41]()

## Execution Flow

The `diff` command follows a linear pipeline: reading inputs, parsing/linting both files to extract their internal models, and then performing a structural comparison of the resulting token maps.

### Data Flow Diagram

The following diagram illustrates how the CLI processes the two files into a comparison report.

"CLI Data Flow: File to Diff Report"
```mermaid
graph TD
    subgraph "Input Processing"
        B_FILE["before.md"] --> B_READ["readInput()"]
        A_FILE["after.md"] --> A_READ["readInput()"]
    end

    subgraph "State Extraction"
        B_READ --> B_LINT["lint()"]
        A_READ --> A_LINT["lint()"]
        B_LINT --> B_DS["DesignSystemState (Before)"]
        A_LINT --> A_DS["DesignSystemState (After)"]
    end

    subgraph "Comparison Logic"
        B_DS -- "Map Comparison" --> DIFF_MAPS["diffMaps()"]
        A_DS -- "Map Comparison" --> DIFF_MAPS
        B_LINT -- "Summary Comparison" --> DELTA["Delta Calculation"]
    end

    DIFF_MAPS --> REPORT["Diff Object"]
    DELTA --> REPORT
    REPORT --> OUTPUT["formatOutput()"]
```
**Sources:** [packages/cli/src/commands/diff.ts:42-82](), [packages/cli/src/utils.ts:42-59]()

## Token-Level Diffing

The core of the command is the `diffMaps` utility function. It compares two `Map` objects by iterating through keys and checking for existence and value equality.

### Comparison Logic (`diffMaps`)
The function categorizes changes into three buckets:
1.  **Added**: Keys present in the `after` map but missing in `before`. [packages/cli/src/utils.ts:187-189]()
2.  **Removed**: Keys present in the `before` map but missing in `after`. [packages/cli/src/utils.ts:194-198]()
3.  **Modified**: Keys present in both, but where `JSON.stringify` of the values differs. [packages/cli/src/utils.ts:189-191]()

The `diff` command applies this logic to the following token categories:
*   `colors` [packages/cli/src/commands/diff.ts:61-61]()
*   `typography` [packages/cli/src/commands/diff.ts:62-62]()
*   `rounded` [packages/cli/src/commands/diff.ts:63-63]()
*   `spacing` [packages/cli/src/commands/diff.ts:64-64]()
*   `components`: Unlike other tokens, components are first processed by `serializeComponents` to convert `ComponentDef` maps into plain objects for comparison. [packages/cli/src/commands/diff.ts:65-68]()

**Sources:** [packages/cli/src/utils.ts:178-201](), [packages/cli/src/commands/diff.ts:59-69](), [packages/cli/src/commands/diff.ts:87-93]()

## Finding Delta and Regressions

Beyond token values, the command tracks the health of the design system by comparing the `LintReport` summaries.

### Delta Computation
The command calculates the difference in the number of errors and warnings:
*   `delta.errors`: `afterReport.summary.errors - beforeReport.summary.errors` [packages/cli/src/commands/diff.ts:74-74]()
*   `delta.warnings`: `afterReport.summary.warnings - beforeReport.summary.warnings` [packages/cli/src/commands/diff.ts:75-75]()

### Regression Flag
A **regression** is defined as any increase in the total count of errors or warnings.
*   If `regression` is `true`, the process exits with **code 1**. [packages/cli/src/commands/diff.ts:78-79](), [packages/cli/src/commands/diff.ts:83-83]()
*   If no regression is detected, the process exits with **code 0**. [packages/cli/src/commands/diff.ts:83-83]()

This behavior allows the `diff` command to be used as a gate in Pull Requests to prevent the introduction of new linting violations.

**Sources:** [packages/cli/src/commands/diff.ts:70-84]()

## Implementation Details

### Internal Logic Mapping
The following diagram maps the logical concepts of the `diff` command to the specific functions and structures in the codebase.

"Code Entity Mapping: Diff Implementation"
```mermaid
classDiagram
    class DiffCommand {
        +run(args)
    }
    class LinterAPI {
        +lint(content) LintReport
    }
    class Utils {
        +readInput(path)
        +diffMaps(before, after)
        +formatOutput(data, args)
    }
    class DiffResult {
        +tokens: Object
        +findings: Object
        +regression: boolean
    }

    DiffCommand --> Utils : "calls readInput()"
    DiffCommand --> LinterAPI : "calls lint()"
    DiffCommand --> Utils : "calls diffMaps()"
    DiffCommand ..> DiffResult : "constructs"
    Utils --> DiffResult : "formats"
```

### Key Functions
| Function | File | Description |
| :--- | :--- | :--- |
| `lint()` | [packages/cli/src/linter/index.ts:16-16]() | Processes the markdown content into a `DesignSystemState` and `LintReport`. |
| `readInput()` | [packages/cli/src/utils.ts:42-59]() | Handles reading from the filesystem or `stdin` (using `-`). |
| `diffMaps()` | [packages/cli/src/utils.ts:178-201]() | Generic Map differ used for token comparison. |
| `formatOutput()` | [packages/cli/src/utils.ts:64-69]() | Serializes the diff result to JSON or a human-readable text tree. |
| `serializeComponents()` | [packages/cli/src/commands/diff.ts:87-93]() | Helper to flatten component property maps for diffing. |

### Exit Codes
*   **0**: Success, no regressions found. [packages/cli/src/commands/diff.ts:83-83]()
*   **1**: Regression detected (increased error or warning count). [packages/cli/src/commands/diff.ts:83-83]()
*   **2**: File read failure (e.g., file not found). [packages/cli/src/commands/diff.ts:50-50]()

**Sources:** [packages/cli/src/commands/diff.ts:15-94](), [packages/cli/src/utils.ts:1-201]()

---

# Page: export command

# export command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/commands/export.test.ts](packages/cli/src/commands/export.test.ts)
- [packages/cli/src/commands/export.ts](packages/cli/src/commands/export.ts)
- [packages/cli/src/linter/css-vars/handler.test.ts](packages/cli/src/linter/css-vars/handler.test.ts)
- [packages/cli/src/linter/css-vars/handler.ts](packages/cli/src/linter/css-vars/handler.ts)
- [packages/cli/src/linter/css-vars/serialize.ts](packages/cli/src/linter/css-vars/serialize.ts)
- [packages/cli/src/linter/css-vars/spec.ts](packages/cli/src/linter/css-vars/spec.ts)

</details>



The `export` sub-command transforms a `DESIGN.md` file into machine-readable configuration formats for frontend development. It supports multiple formats including **Tailwind CSS** (v3 and v4), the **W3C Design Tokens Community Group (DTCG)** specification, and **CSS Custom Properties**.

## Usage

The command requires a path to a `DESIGN.md` file (or `-` for stdin) and a `--format` argument [packages/cli/src/commands/export.ts:28-38]().

```bash
# Export to Tailwind v4 CSS @theme
designmd export DESIGN.md --format css-tailwind

# Export to Tailwind v3 theme.extend JSON
designmd export DESIGN.md --format json-tailwind

# Export to W3C Design Tokens (DTCG) JSON
designmd export DESIGN.md --format dtcg

# Export to CSS Custom Properties with a prefix
designmd export DESIGN.md --format css-vars --prefix ds
```

### Command Execution Flow

The command validates the `--format` against a supported list: `css-tailwind`, `json-tailwind`, `tailwind` (alias for `json-tailwind`), `dtcg`, and `css-vars` [packages/cli/src/commands/export.ts:20-21](). It reads the file content via `readInput` [packages/cli/src/commands/export.ts:61]() and invokes `lint()` to resolve tokens into a `DesignSystemState` [packages/cli/src/commands/export.ts:70]().

**Data Flow: Document to Export**

Title: Export Command Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        MD["DESIGN.md File"]
    end

    subgraph "Code Entity Space (packages/cli)"
        CLI["export.ts (Command)"]
        LINT["lint() (linter/index.js)"]
        STATE["DesignSystemState (linter/model/spec.ts)"]
        TW_H["TailwindEmitterHandler"]
        TW4_H["TailwindV4EmitterHandler"]
        DT_H["DtcgEmitterHandler"]
        CV_H["CssVarsEmitterHandler"]
    end

    subgraph "Output Formats"
        TW_OUT["Tailwind v3 JSON"]
        TW4_OUT["Tailwind v4 CSS"]
        DT_OUT["W3C tokens.json"]
        CV_OUT["CSS :root block"]
    end

    MD -->|"readInput()"| CLI
    CLI -->|"invokes"| LINT
    LINT -->|"produces"| STATE
    STATE -->|"execute(state)"| TW_H
    STATE -->|"execute(state)"| TW4_H
    STATE -->|"execute(state)"| DT_H
    STATE -->|"execute(state)"| CV_H
    TW_H -->|"JSON.stringify()"| TW_OUT
    TW4_H -->|"serializeTailwindV4()"| TW4_OUT
    DT_H -->|"JSON.stringify()"| DT_OUT
    CV_H -->|"serializeCssVars()"| CV_OUT
```
Sources: [packages/cli/src/commands/export.ts:70-116](), [packages/cli/src/linter/css-vars/handler.ts:22-37](), [packages/cli/src/linter/css-vars/serialize.ts:25-36]()

## Supported Formats

### Tailwind CSS (`--format tailwind` / `json-tailwind`)
Produces a JSON object compatible with Tailwind v3 `theme.extend`. It maps `colors`, `fontFamily`, `fontSize`, `borderRadius` (from `rounded`), and `spacing` [packages/cli/src/commands/export.ts:83-93]().

### Tailwind v4 CSS (`--format css-tailwind`)
Uses `TailwindV4EmitterHandler` and `serializeTailwindV4` to emit a CSS `@theme` block [packages/cli/src/commands/export.ts:72-82]().

### W3C DTCG (`--format dtcg`)
Uses `DtcgEmitterHandler` to produce a JSON file adhering to the W3C Design Tokens Format Module. Colors are encoded with `colorSpace: 'srgb'` and decimal components [packages/cli/src/commands/export.ts:94-104]().

### CSS Custom Properties (`--format css-vars`)
Uses `CssVarsEmitterHandler` to generate a `:root` CSS block. Token names are made "CSS safe" by flattening dots to hyphens (e.g., `background.light` becomes `--color-background-light`) [packages/cli/src/linter/css-vars/handler.ts:61-63]().

**Entity Mapping: DesignSystemState to CSS Variables**

Title: CSS Vars Emitter Internal Mapping
```mermaid
graph LR
    subgraph "Input: DesignSystemState"
        STATE["DesignSystemState"]
        COLOR["state.colors"]
        SPACE["state.spacing"]
        ROUND["state.rounded"]
    end

    subgraph "Processing: CssVarsEmitterHandler"
        SAFE["cssSafe(name)"]
        DIM["dimToString(dim)"]
    end

    subgraph "Output: serializeCssVars"
        PRE["options.prefix"]
        DECL["CssVarDeclaration"]
    end

    COLOR --> SAFE
    SPACE --> DIM
    ROUND --> DIM
    SAFE --> DECL
    DIM --> DECL
    PRE -->|"--prefix-name"| DECL
```
Sources: [packages/cli/src/linter/css-vars/handler.ts:23-64](), [packages/cli/src/linter/css-vars/serialize.ts:25-36](), [packages/cli/src/linter/css-vars/spec.ts:18-23]()

## Exit Codes

The command uses specific exit codes to signal the result of the operation:

| Code | Meaning | Description |
| :--- | :--- | :--- |
| **0** | Success | Export succeeded. This code is returned even if the source file has lint findings, provided the emitter produced output [packages/cli/src/commands/export.ts:121](), [packages/cli/src/commands/export-exit-code.test.ts:35-39](). |
| **1** | Error | Invalid `--format` provided [packages/cli/src/commands/export.ts:55](), or an internal emitter error occurred (e.g., failure in `execute()`) [packages/cli/src/commands/export.ts:78](). |
| **2** | File Failure | Failed to read the input file (e.g., file not found) [packages/cli/src/commands/export.ts:65](). |

Sources: [packages/cli/src/commands/export.ts:45-122](), [packages/cli/src/commands/export-exit-code.test.ts:27-46](), [packages/cli/src/commands/export.test.ts:58-71]()

---

# Page: spec command

# spec command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/scripts/check-package.ts](packages/cli/scripts/check-package.ts)
- [packages/cli/src/commands/spec.test.ts](packages/cli/src/commands/spec.test.ts)
- [packages/cli/src/commands/spec.ts](packages/cli/src/commands/spec.ts)
- [packages/cli/src/linter/dtcg/handler.test.ts](packages/cli/src/linter/dtcg/handler.test.ts)

</details>



The `spec` sub-command is a utility for retrieving the formal definition of the DESIGN.md format and the active linting rules enforced by the CLI. It serves as a self-documentation tool, allowing users and automated systems to inspect the specification without leaving the terminal.

## Overview

The `spec` command provides access to two primary pieces of information:
1.  **The DESIGN.md Specification**: The full Markdown document describing the format, schema, and sections [packages/cli/src/commands/spec.ts:22-22]().
2.  **Linting Rules**: A registry of all built-in rules, including their names, default severities, and descriptions [packages/cli/src/commands/spec.ts:25-32]().

The command supports both human-readable Markdown and machine-readable JSON output modes [packages/cli/src/commands/spec.ts:33-37]().

### Data Flow: Spec Retrieval

The following diagram illustrates how the `spec` command retrieves content from the filesystem and the internal rule registry.

**Spec Command Data Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        [spec_command] --> [args_parsing]
    end

    subgraph "Content Retrieval"
        [args_parsing] -- "getSpecContent()" --> [spec_md_FS]
        [args_parsing] -- "DEFAULT_RULE_DESCRIPTORS" --> [Rule_Registry]
    end

    subgraph "Processing"
        [Rule_Registry] --> [getRulesTable]
        [spec_md_FS] --> [Output_Formatter]
        [getRulesTable] --> [Output_Formatter]
    end

    subgraph "Output"
        [Output_Formatter] -- "format: markdown" --> [Stdout_Text]
        [Output_Formatter] -- "format: json" --> [Stdout_JSON]
    end
```
Sources: [packages/cli/src/commands/spec.ts:39-78](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-65]()

---

## Implementation Details

### Content Resolution
The specification content is retrieved via `getSpecContent()`. This function employs two deterministic strategies to locate `spec.md` across different environments:
*   **Strategy 1 (Bundle)**: Looks for `spec.md` in the same directory as the executing module. This is used when the CLI is distributed as a built bundle [packages/cli/src/linter/spec-gen/spec-helpers.ts:42-49]().
*   **Strategy 2 (Development)**: Resolves the path relative to the source tree (`../../../../../docs/spec.md`) to support running directly from the repository via `bun run` [packages/cli/src/linter/spec-gen/spec-helpers.ts:51-64]().

### Rule Table Generation
The `getRulesTable()` function iterates over the `RuleDescriptor` array and constructs a Markdown table. It extracts the `name`, `severity`, and `description` from each rule object [packages/cli/src/linter/spec-gen/spec-helpers.ts:67-76]().

**Entity Mapping: Logic to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Format Specification"]
        ["Linting Rules"]
        ["Markdown Table"]
    end

    subgraph "Code Entity Space"
        [getSpecContent_fn]
        [DEFAULT_RULE_DESCRIPTORS_const]
        [getRulesTable_fn]
        [specCommand_run_method]
    end

    ["Format Specification"] --> [getSpecContent_fn]
    ["Linting Rules"] --> [DEFAULT_RULE_DESCRIPTORS_const]
    ["Markdown Table"] --> [getRulesTable_fn]
    [getSpecContent_fn] --> [specCommand_run_method]
    [DEFAULT_RULE_DESCRIPTORS_const] --> [specCommand_run_method]
    [getRulesTable_fn] --> [specCommand_run_method]
```
Sources: [packages/cli/src/commands/spec.ts:16-17](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:1-77]()

---

## Usage and Arguments

The command behavior is controlled by flags that determine which parts of the specification to include and how to format the result.

| Argument | Type | Description |
| :--- | :--- | :--- |
| `--rules` | boolean | Appends the active linting rules table to the end of the specification [packages/cli/src/commands/spec.ts:25-28](). |
| `--rules-only` | boolean | Skips the format specification and only outputs the rules table [packages/cli/src/commands/spec.ts:29-32](). |
| `--format` | string | Output format: `markdown` (default) or `json` [packages/cli/src/commands/spec.ts:33-37](). |

### Output Examples

#### Markdown Mode (Default)
When running without arguments, it returns the raw content of the `spec.md` file [packages/cli/src/commands/spec.ts:71-77]().
```bash
design.md spec
# Returns: # DESIGN.md Format ...
```

#### JSON Mode
When `--format json` is used, the command returns a JSON object. If `--rules` is also present, the rules are returned as an array of objects rather than a Markdown string [packages/cli/src/commands/spec.ts:42-64](). As of the current version, the JSON output includes 11 active rules [packages/cli/src/commands/spec.test.ts:92-92]().

```json
{
  "spec": "# DESIGN.md Format...",
  "rules": [
    {
      "name": "broken-ref",
      "severity": "error",
      "description": "Checks for design token references that cannot be resolved."
    }
  ]
}
```
Sources: [packages/cli/src/commands/spec.ts:42-64](), [packages/cli/src/commands/spec.test.ts:79-93]()

---

## Technical Summary of Components

| Component | File | Role |
| :--- | :--- | :--- |
| `specCommand` | [packages/cli/src/commands/spec.ts]() | Orchestrates argument handling and output selection via `citty`. |
| `getSpecContent` | [packages/cli/src/linter/spec-gen/spec-helpers.ts]() | Handles filesystem resolution of the specification document. |
| `getRulesTable` | [packages/cli/src/linter/spec-gen/spec-helpers.ts]() | Transforms the internal `RuleDescriptor` objects into Markdown. |
| `DEFAULT_RULE_DESCRIPTORS` | [packages/cli/src/linter/linter/rules/index.js]() | The source of truth for all active linter rules. |

Sources: [packages/cli/src/commands/spec.ts:15-17](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-76]()

---

# Page: Linter Architecture

# Linter Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/index.ts](packages/cli/src/linter/index.ts)
- [packages/cli/src/linter/lint.ts](packages/cli/src/linter/lint.ts)

</details>



The `design.md` linter architecture is built as a sequential transformation pipeline that converts raw Markdown/YAML text into a structured design system model, validates it against design constraints, and exports it to various consumer formats. This process is orchestrated by the `lint()` API, which serves as the primary entry point for both the CLI and programmatic usage.

## The Pipeline Overview

The pipeline operates in four distinct stages, moving from "Natural Language Space" (Markdown) to "Code Entity Space" (Resolved Tokens).

### Data Flow Diagram

The following diagram illustrates how a `DESIGN.md` file is processed through the system handlers.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Input["DESIGN.md File"]
  end

  subgraph "Processing Pipeline"
    P["ParserHandler"]
    M["ModelHandler"]
    R["runLinter()"]
  end

  subgraph "Code Entity Space"
    DS["DesignSystemState"]
    Findings["LintReport.findings"]
    TW["TailwindEmitterHandler"]
    DTCG["DtcgEmitterHandler"]
    CV["CssVarsEmitterHandler"]
  end

  Input --> P
  P -- "ParsedDesignSystem" --> M
  M -- "DesignSystemState" --> R
  M -- "DesignSystemState" --> TW
  M -- "DesignSystemState" --> DTCG
  M -- "DesignSystemState" --> CV
  R -- "Finding[]" --> Findings
```

**Sources:**
- [packages/cli/src/linter/lint.ts:56-111]() (Implementation of the `lint` pipeline)
- [packages/cli/src/linter/index.ts:16-51]() (Public API exports)

---

## Core Components

### 1. Parser
The `ParserHandler` is responsible for the initial ingestion of the document. It uses the `unified` and `remark` ecosystem to strip Markdown syntax and isolate the design tokens. It can extract YAML from both frontmatter and fenced code blocks.

*   **Output:** `ParsedDesignSystem` (Raw, unresolved YAML data and section metadata).
*   **Key Logic:** Partitioning the document into sections based on H2 headings.
*   **For details, see [Parser](#4.1).**

**Sources:**
- [packages/cli/src/linter/lint.ts:57-61]()
- [packages/cli/src/linter/lint.ts:117-150]()

### 2. Model (Token Resolution)
The `ModelHandler` takes the raw parsed data and transforms it into a `DesignSystemState`. This is where the "magic" of `design.md` happens: it resolves token references (e.g., `{colors.primary}`), calculates WCAG contrast ratios, and validates units for dimensions.

*   **Output:** `DesignSystemState` (Fully typed and resolved maps of colors, typography, and components).
*   **Key Logic:** Chained reference resolution and cycle detection.
*   **For details, see [Model (Token Resolution)](#4.2).**

**Sources:**
- [packages/cli/src/linter/lint.ts:58-91]()
- [packages/cli/src/linter/index.ts:21-28]()

### 3. Rule Runner
The `runLinter` function executes a suite of `LintRule` objects against the `DesignSystemState`. Rules are decoupled from the model resolution, allowing them to focus on design logic (e.g., "Is a primary color defined?" or "Are there enough typography levels?").

*   **Output:** An array of `Finding` objects (errors, warnings, or info).
*   **Key Logic:** Executing `DEFAULT_RULES` or custom rules provided in `LintOptions`.
*   **For details, see [Lint Rules](#4.3).**

**Sources:**
- [packages/cli/src/linter/lint.ts:92-95]()
- [packages/cli/src/linter/index.ts:34-46]()

### 4. Emitters
Emitters are the final stage of the pipeline. They translate the internal `DesignSystemState` into formats that developers can use in their build tools.

*   **Tailwind:** `TailwindEmitterHandler` generates a `theme.extend` object. `TailwindV4EmitterHandler` produces CSS variables for Tailwind v4.
*   **DTCG:** `DtcgEmitterHandler` generates a W3C-compliant `tokens.json`.
*   **CSS Variables:** `CssVarsEmitterHandler` generates a standard `:root` CSS block.
*   **For details, see [Emitters (Tailwind, DTCG & CSS Vars)](#4.4).**

**Sources:**
- [packages/cli/src/linter/lint.ts:93-106]()
- [packages/cli/src/linter/index.ts:53-58]()

---

## Integration and API

The `lint()` function ties all handlers together into a single call. It is designed to be resilient; if parsing fails in a recoverable way (e.g., missing YAML), it still attempts to extract Markdown sections to provide as much feedback as possible.

### Pipeline Entity Mapping

This diagram maps the programmatic classes and functions to the data structures they produce.

```mermaid
graph LR
  subgraph "Functions & Handlers"
    L["lint()"]
    PH["ParserHandler.execute()"]
    MH["ModelHandler.execute()"]
    RL["runLinter()"]
  end

  subgraph "Data Entities"
    PDS["ParsedDesignSystem"]
    DSS["DesignSystemState"]
    LR["LintReport"]
  end

  L --> PH
  PH --> PDS
  PDS --> MH
  MH --> DSS
  DSS --> RL
  RL --> LR
  DSS --> LR
```

| Component | Class/Function | Primary Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `lint()` | Manages the flow between handlers and aggregates results into a `LintReport`. |
| **Parser** | `ParserHandler` | Extracts YAML and Markdown sections from raw string input. |
| **Model** | `ModelHandler` | Resolves token references and computes derived design values. |
| **Linter** | `runLinter()` | Evaluates the resolved model against a set of `LintRule` descriptors. |
| **Fixer** | `fixSectionOrder()` | A utility to programmatically correct document structure issues. |

**Sources:**
- [packages/cli/src/linter/lint.ts:25-53]()
- [packages/cli/src/linter/lint.ts:56-111]()
- [packages/cli/src/linter/index.ts:59-60]() (Fixer exports)

---

# Page: Parser

# Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/linter/rules/token-like-ignored.test.ts](packages/cli/src/linter/linter/rules/token-like-ignored.test.ts)
- [packages/cli/src/linter/parser/handler.test.ts](packages/cli/src/linter/parser/handler.test.ts)
- [packages/cli/src/linter/parser/handler.ts](packages/cli/src/linter/parser/handler.ts)
- [packages/cli/src/linter/parser/spec.test.ts](packages/cli/src/linter/parser/spec.test.ts)
- [packages/cli/src/linter/parser/spec.ts](packages/cli/src/linter/parser/spec.ts)

</details>



The **Parser** is the first stage of the design.md linting and transformation pipeline. Its primary responsibility is to ingest raw Markdown content and extract the structured design tokens embedded within, while simultaneously mapping the physical structure of the Markdown document (headings and sections).

The parser is implemented in `ParserHandler` [packages/cli/src/linter/parser/handler.ts:28-28](), which adheres to the `ParserSpec` interface [packages/cli/src/linter/parser/spec.ts:93-95]().

## Core Logic and Data Flow

The `ParserHandler` uses the `unified` ecosystem, specifically `remark-parse` and `remark-frontmatter`, to convert the Markdown string into a Markdown Abstract Syntax Tree (MDAST). It then performs a single-pass traversal of this tree to collect YAML data and H2 section headings.

### Document Parsing Process

The `execute` method [packages/cli/src/linter/parser/handler.ts:29-134]() follows these steps:

1.  **AST Generation**: Parses the input string into an MDAST using `remark-parse` [packages/cli/src/linter/parser/handler.ts:32-34]().
2.  **Node Visitation**: Uses `unist-util-visit` to find three specific node types:
    *   `yaml`: Extracts content from standard Jekyll-style frontmatter `---` [packages/cli/src/linter/parser/handler.ts:43-50]().
    *   `code`: Extracts content from fenced code blocks tagged with `yaml` or `yml` [packages/cli/src/linter/parser/handler.ts:52-62]().
    *   `heading`: Identifies H2 (depth 2) headings to build a map of document sections [packages/cli/src/linter/parser/handler.ts:64-73]().
3.  **Section Partitioning**: Slices the original content into discrete strings based on the line numbers of detected H2 headings [packages/cli/src/linter/parser/handler.ts:76-110]().
4.  **YAML Merging**: Combines data from all detected YAML blocks into a single `ParsedDesignSystem` object via `mergeCodeBlocks` [packages/cli/src/linter/parser/handler.ts:140-187]().

### Parser Data Flow Diagram

The following diagram illustrates how the `ParserHandler` transforms "Natural Language" Markdown into structured "Code Entity" objects.

**Parser Logic Flow**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace (Markdown File)"
    MD_FILE["DESIGN.md Content"]
    FM["Frontmatter (---)"]
    H2["## Heading"]
    CB["```yaml Code Block"]
  end

  subgraph "CodeEntitySpace (ParserHandler)"
    PROC["unified() processor"]
    AST["MDAST (Root)"]
    VISIT["visit(ast, node)"]
    BLOCKS["blocks: Array<{yaml, block, startLine}>"]
    SECTS["headingsWithLines: Array<{text, line}>"]
    MERGE["mergeCodeBlocks()"]
    PDS["ParsedDesignSystem"]
  end

  MD_FILE --> PROC
  PROC --> AST
  AST --> VISIT
  VISIT -- "node.type === 'yaml'" --> BLOCKS
  VISIT -- "node.type === 'code'" --> BLOCKS
  VISIT -- "node.type === 'heading' (depth: 2)" --> SECTS
  BLOCKS --> MERGE
  SECTS --> MERGE
  MERGE --> PDS
```
Sources: [packages/cli/src/linter/parser/handler.ts:29-134](), [packages/cli/src/linter/parser/spec.ts:46-63]()

## Extraction Modes

The parser supports two ways of embedding design tokens, allowing for both machine-centric and human-centric documentation styles.

| Mode | Syntax | Use Case |
| :--- | :--- | :--- |
| **Frontmatter** | `---` delimiters at top of file | Global metadata and primary token definitions. |
| **Fenced Blocks** | ` ```yaml ` code blocks | Colocating token definitions with their prose descriptions in specific sections. |

### Merging and Conflict Detection

If multiple YAML blocks are present, `ParserHandler` merges them into a single tree. However, it enforces a strict "no-overlap" rule for top-level keys.

*   **Duplicate Detection**: If a top-level key (e.g., `colors`) appears in both the frontmatter and a code block, or in two different code blocks, the parser returns a `DUPLICATE_SECTION` error [packages/cli/src/linter/parser/handler.ts:161-178]().
*   **Source Mapping**: For every top-level key, the parser records the `SourceLocation` (line number and block index) in a `Map` [packages/cli/src/linter/parser/spec.ts:34-38]() to allow subsequent linting rules to point back to the exact location in the source file [packages/cli/src/linter/parser/handler.ts:177-177]().
*   **Omitted Sections**: The parser specifically handles the `omitted` key in frontmatter, extracting it into an array of `OmittedSection` objects [packages/cli/src/linter/parser/spec.ts:40-43]() which are used to suppress warnings for intentionally missing sections [packages/cli/src/linter/parser/spec.test.ts:46-85]().

**Entity Mapping: Source to Parsed Object**
```mermaid
graph LR
  subgraph "SourceDocument"
    SRC_FM["Frontmatter (Block: 'frontmatter')"]
    SRC_CB["Code Block (Block: 0)"]
  end

  subgraph "ParsedDesignSystem (Object)"
    direction TB
    PDS_DATA["rawValues: Record<string, unknown>"]
    PDS_MAP["sourceMap: Map<string, SourceLocation>"]
  end

  SRC_FM -- "colors: ..." --> PDS_DATA
  SRC_FM -- "Line 1" --> PDS_MAP
  SRC_CB -- "typography: ..." --> PDS_DATA
  SRC_CB -- "Line 45" --> PDS_MAP
```
Sources: [packages/cli/src/linter/parser/handler.ts:140-181](), [packages/cli/src/linter/parser/spec.ts:46-63]()

## Error Handling

The parser is designed to be "non-throwing." All expected errors are caught and returned as a `ParserResult` with `success: false` and a specific `ParserErrorCode` [packages/cli/src/linter/parser/spec.ts:25-31]().

| Error Code | Trigger | Recoverable |
| :--- | :--- | :--- |
| `NO_YAML_FOUND` | Document contains no frontmatter and no yaml code blocks [packages/cli/src/linter/parser/handler.ts:112-121](). | Yes |
| `YAML_PARSE_ERROR` | Syntax error within a YAML block [packages/cli/src/linter/parser/handler.ts:150-159](). | Yes |
| `DUPLICATE_SECTION` | A top-level key (e.g., `spacing`) is defined in multiple blocks [packages/cli/src/linter/parser/handler.ts:161-178](). | Yes |
| `EMPTY_CONTENT` | Input string is empty [packages/cli/src/linter/parser/spec.test.ts:19-22](). | No |

Sources: [packages/cli/src/linter/parser/spec.ts:25-31](), [packages/cli/src/linter/parser/handler.ts:112-121](), [packages/cli/src/linter/parser/handler.ts:150-159]()

## Section Partitioning

Beyond token extraction, the parser identifies "Document Sections" based on H2 headings. This is used by the **Fixer** to reorder the physical Markdown document and by the **Linter** to verify that all required sections (like "Overview" or "Do's and Don'ts") are present in the prose.

The `documentSections` array [packages/cli/src/linter/parser/spec.ts:60-60]() contains objects with:
*   `heading`: The text of the H2 heading (or empty string for the prelude) [packages/cli/src/linter/parser/handler.ts:85-88]().
*   `content`: The full raw text including the heading itself and all content until the next H2 [packages/cli/src/linter/parser/handler.ts:99-102]().

Sources: [packages/cli/src/linter/parser/handler.ts:76-110](), [packages/cli/src/linter/parser/spec.ts:57-60]()

---

# Page: Model (Token Resolution)

# Model (Token Resolution)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/model/color-parser.ts](packages/cli/src/linter/model/color-parser.ts)
- [packages/cli/src/linter/model/handler.test.ts](packages/cli/src/linter/model/handler.test.ts)
- [packages/cli/src/linter/model/handler.ts](packages/cli/src/linter/model/handler.ts)
- [packages/cli/src/linter/model/spec.test.ts](packages/cli/src/linter/model/spec.test.ts)
- [packages/cli/src/linter/model/spec.ts](packages/cli/src/linter/model/spec.ts)

</details>



The **Model** layer is the second stage of the `design.md` linting pipeline. It is responsible for transforming the raw, unstructured YAML data produced by the [Parser](./4.1-Parser) into a fully resolved, type-safe `DesignSystemState`. This process includes calculating color luminance (supporting hex, RGB, HSL, and Lab), parsing CSS dimensions with unit validation, constructing typography objects, and resolving chained token references with cycle detection.

## Overview of ModelHandler

The `ModelHandler` class implements the `ModelSpec` interface [packages/cli/src/linter/model/handler.ts:45](). Its primary entry point is the `execute` method, which takes a `ParsedDesignSystem` and returns a `ModelResult` containing the resolved state and any diagnostic findings [packages/cli/src/linter/model/handler.ts:46]().

### Data Flow

The resolution process follows a three-phase execution strategy to ensure that tokens can reference each other regardless of their definition order in the source file.

| Phase | Responsibility | Key Functions |
| :--- | :--- | :--- |
| **1. Primitives** | Parses literal values for colors, typography, spacing, and rounded corners. Populates the `symbolTable` with resolved objects or raw reference strings. | `parseColor`, `parseTypography`, `parseDimension` |
| **2. Chained Refs** | Iterates through the `symbolTable` to resolve `{section.token}` references in primitive sections (e.g., a color referencing another color). | `resolveReference` |
| **3. Components** | Maps component properties to resolved values from the `symbolTable`. Identifies any remaining unresolved or circular references. | `ModelHandler.execute` (Phase 3 block) |

**Sources:** [packages/cli/src/linter/model/handler.ts:45-180](), [packages/cli/src/linter/model/spec.ts:110-118]()

## Token Resolution Logic

### Color Parsing & Luminance
Colors are processed by `parseCssColor`, which supports hex codes (`#RGB`, `#RGBA`, `#RRGGBB`, `#RRGGBBAA`), named CSS colors, and functional notations like `rgb()`, `hsl()`, `hwb()`, `lab()`, and `oklch()` [packages/cli/src/linter/model/color-parser.ts:68-158](). 

The `parseColor` function (internal to `ModelHandler`) normalizes these values into a `ResolvedColor` object containing sRGB components and **WCAG relative luminance** [packages/cli/src/linter/model/spec.ts:35-45](). This luminance value is critical for downstream contrast ratio linting rules.

### Dimension Parsing
The model distinguishes between **Standard Units** (px, rem, em) and **Parseable Units** (any valid CSS unit like vh, %, cqi).
- `isStandardDimension`: Validates against the spec-approved units [packages/cli/src/linter/model/spec.ts:177-180]().
- `isParseableDimension`: Checks if the string matches a known CSS unit list including Level 4 units like `dvh` or `cqi` [packages/cli/src/linter/model/spec.ts:186-189]().
- `parseDimensionParts`: Uses regex to separate the numeric value from the unit suffix, supporting leading-zero-free decimals like `.5rem` and enforcing a `MAX_DIMENSION_LENGTH` to prevent regex backtracking attacks [packages/cli/src/linter/model/spec.ts:158-165]().

### Reference Resolution & Cycle Detection
Token references use the `{path.to.token}` syntax [packages/cli/src/linter/model/spec.ts:199-201](). The `resolveReference` function recursively follows these paths through the `symbolTable` [packages/cli/src/linter/model/handler.ts:257-260]().

To prevent infinite loops and resource exhaustion, the system implements:
1.  **Depth Limiting**: A `MAX_REFERENCE_DEPTH` of 10 [packages/cli/src/linter/model/handler.ts:260]().
2.  **Cycle Detection**: A `Set` of visited paths is passed through the recursion. If a path is revisited, it is flagged as a circular reference [packages/cli/src/linter/model/handler.ts:262-265]().

**Sources:** [packages/cli/src/linter/model/handler.ts:257-285](), [packages/cli/src/linter/model/spec.ts:158-201](), [packages/cli/src/linter/model/color-parser.ts:68-158]()

## Code Entity Space: Model Architecture

The following diagram illustrates how the `ModelHandler` interacts with the internal specifications and the resulting state objects.

### Model Execution Structure
Title: Model Execution Structure
```mermaid
graph TD
    subgraph "ModelHandler Logic [handler.ts]"
        MH["ModelHandler.execute()"] -- "calls" --> PC["parseColor()"]
        MH -- "calls" --> PT["parseTypography()"]
        MH -- "calls" --> PD["parseDimension()"]
        MH -- "calls" --> RR["resolveReference()"]
    end

    subgraph "Data Structures [spec.ts]"
        DSS["DesignSystemState"]
        ST["symbolTable: Map<string, ResolvedValue>"]
        CD["ComponentDef"]
    end

    MH -- "produces" --> DSS
    DSS -- "contains" --> ST
    DSS -- "contains" --> CD
    RR -- "looks up in" --> ST
```
**Sources:** [packages/cli/src/linter/model/handler.ts:45-180](), [packages/cli/src/linter/model/spec.ts:72-89]()

## Natural Language to Code Mapping

This table and diagram bridge the concepts found in a `DESIGN.md` file to the specific TypeScript entities that handle them.

| DESIGN.md Concept | Code Entity / Function | Implementation Detail |
| :--- | :--- | :--- |
| `oklch(0.6 0.2 240)` | `parseCssColor()` | Parsed into `ResolvedColor` with `luminance` [packages/cli/src/linter/model/color-parser.ts:154-157]() |
| `1.5rem` | `ResolvedDimension` | Stores `value` (1.5) and `unit` ("rem") [packages/cli/src/linter/model/spec.ts:47-52]() |
| `{colors.primary}` | `isTokenReference()` | Regex: `/^\{[a-zA-Z0-9._-]+\}$/` [packages/cli/src/linter/model/spec.ts:199-201]() |
| `button-primary` | `ComponentDef` | Map of properties to `ResolvedValue` [packages/cli/src/linter/model/spec.ts:91-95]() |

### Token Resolution Flow
Title: Token Resolution Flow
```mermaid
graph LR
    subgraph "Natural Language (DESIGN.md)"
        InputColor["'#abc'"]
        InputRef["'{colors.brand}'"]
        InputComp["'padding: {spacing.md}'"]
    end

    subgraph "Code Entity Space (ModelHandler)"
        isValidColor["isValidColor()"]
        isTokenReference["isTokenReference()"]
        resolveReference["resolveReference()"]
        SymbolTable["symbolTable"]
    end

    InputColor --> isValidColor
    InputRef --> isTokenReference
    isTokenReference --> resolveReference
    resolveReference --> SymbolTable
    InputComp --> resolveReference
```
**Sources:** [packages/cli/src/linter/model/handler.ts:162-180](), [packages/cli/src/linter/model/spec.ts:170-201]()

## Component Property Mapping

During Phase 3, the `ModelHandler` processes the `components` section. Unlike primitive tokens (colors, dimensions), component properties are not added to the global `symbolTable` to prevent components from referencing other components' internal properties [packages/cli/src/linter/model/handler.ts:162-180]().

If a component property uses a token reference that cannot be resolved (due to a typo or a circular dependency), the reference is added to the `unresolvedRefs` array within the `ComponentDef` [packages/cli/src/linter/model/handler.ts:188-190](). This allows the `broken-ref` linting rule to later report these issues to the user.

**Sources:** [packages/cli/src/linter/model/handler.ts:162-194](), [packages/cli/src/linter/model/spec.ts:91-95]()

---

# Page: Lint Rules

# Lint Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/linter/handler.ts](packages/cli/src/linter/linter/handler.ts)
- [packages/cli/src/linter/linter/rules/index.ts](packages/cli/src/linter/linter/rules/index.ts)
- [packages/cli/src/linter/linter/rules/missing-sections.test.ts](packages/cli/src/linter/linter/rules/missing-sections.test.ts)
- [packages/cli/src/linter/linter/rules/missing-sections.ts](packages/cli/src/linter/linter/rules/missing-sections.ts)
- [packages/cli/src/linter/linter/rules/types.ts](packages/cli/src/linter/linter/rules/types.ts)
- [packages/cli/src/linter/linter/runner.ts](packages/cli/src/linter/linter/runner.ts)
- [packages/cli/src/linter/linter/spec.ts](packages/cli/src/linter/linter/spec.ts)

</details>



The linting system in `design.md` validates the `DesignSystemState` against a set of structural, semantic, and design-best-practice rules. The linter operates on the resolved model, allowing it to check for issues like broken token references, contrast ratio failures, and missing required sections.

## Rule Architecture

The linting logic is decoupled into individual rule modules that adhere to a standard interface. This allows for easy composition and testing of rules in isolation.

### Rule Interfaces
Rules are defined using two primary structures:
*   **`RuleDescriptor`**: A rich object containing metadata (name, description, default severity) and a `run` function that returns `RuleFinding[]` [packages/cli/src/linter/linter/rules/types.ts:30-35]().
*   **`LintRule`**: A simplified function type `(state: DesignSystemState) => Finding[]` where severity has already been injected [packages/cli/src/linter/linter/rules/types.ts:28-28]().

### Severity Levels
Findings are categorized into three severity levels [packages/cli/src/linter/linter/spec.ts:16-16]():
1.  **Error**: Critical issues like broken references or circular dependencies that prevent valid exports.
2.  **Warning**: Best-practice violations like low contrast or missing primary colors.
3.  **Info**: Informational summaries or suggestions.

### Rule Composition Diagram
The following diagram illustrates how `RuleDescriptors` are transformed into `LintRules` and executed by the `runLinter` function.

**Linter Execution Flow**
```mermaid
graph TD
    subgraph "Registry: DEFAULT_RULE_DESCRIPTORS"
        RD1["RuleDescriptor: brokenRefRule"]
        RD2["RuleDescriptor: contrastCheckRule"]
        RD3["RuleDescriptor: ..."]
    end

    subgraph "Rule Conversion: toLintRule()"
        LR1["LintRule (Function)"]
        LR2["LintRule (Function)"]
    end

    RD1 -->|Inject Severity| LR1
    RD2 -->|Inject Severity| LR2

    subgraph "Execution: runLinter()"
        DS["DesignSystemState"]
        RR["runner.ts: runLinter()"]
        LR1 --> RR
        LR2 --> RR
        DS --> RR
        RR --> RES["LintResult"]
    end

    RES -->|findings| F["Finding[]"]
    RES -->|summary| S["Summary: {errors, warnings, infos}"]
```
Sources: [packages/cli/src/linter/linter/rules/index.ts:31-57](), [packages/cli/src/linter/linter/runner.ts:29-48]()

---

## Built-in Rules

The system includes eleven built-in rules by default, registered in the `DEFAULT_RULE_DESCRIPTORS` array [packages/cli/src/linter/linter/rules/index.ts:31-43]().

| Rule Name | Severity | Purpose |
| :--- | :--- | :--- |
| `broken-ref` | Error | Detects references to non-existent tokens or circular references. |
| `missing-primary` | Warning | Ensures a `primary` color is defined in the color palette. |
| `contrast-ratio` | Warning | Checks WCAG contrast for component `backgroundColor`/`textColor` pairs. |
| `orphaned-tokens` | Warning | Identifies tokens defined in YAML but never used in Markdown or components. |
| `token-summary` | Info | Provides a count of colors, typography, and other tokens. |
| `missing-sections` | Info | Flags missing optional sections like `spacing` or `rounded` [packages/cli/src/linter/linter/rules/missing-sections.ts:42-47](). |
| `missing-typography` | Warning | Checks for the absence of required typography tokens. |
| `section-order` | Warning | Validates that H2 sections follow the canonical specification order. |
| `unknown-key` | Warning | Detects typos in top-level YAML keys using Levenshtein distance. |
| `token-like-ignored` | Warning | Warns when design-token-shaped maps are placed under unrecognized keys. |
| `omitted` | Warning | Validates the `omitted` frontmatter field for redundant or unknown sections. |

For detailed documentation on each rule, see [Built-in Rules Reference](#4.3.1).

---

## Linter Execution

The `runLinter` function is the primary entry point for executing rules. It accepts a `DesignSystemState` and an optional array of rules to run [packages/cli/src/linter/linter/runner.ts:29-32]().

### Grading Findings
The `preEvaluate` function takes the flat list of findings and groups them into a "graded menu" for easier consumption by user interfaces or AI agents [packages/cli/src/linter/linter/runner.ts:53-70]():
*   **Fixes**: Derived from `error` findings [packages/cli/src/linter/linter/spec.ts:34-34]().
*   **Improvements**: Derived from `warning` findings [packages/cli/src/linter/linter/spec.ts:36-36]().
*   **Suggestions**: Derived from `info` findings [packages/cli/src/linter/linter/spec.ts:38-38]().

**Rule to Finding Mapping**
```mermaid
graph LR
    subgraph "Input Space (Code Entities)"
        DSS["DesignSystemState"]
        R_BR["brokenRefRule"]
        R_MS["missingSectionsRule"]
    end

    subgraph "Logic: runLinter()"
        DSS --> R_BR
        DSS --> R_MS
    end

    subgraph "Output Space (Findings)"
        E["Severity: error"]
        I["Severity: info"]
        F1["Finding: 'Token does not resolve'"]
        F2["Finding: 'No spacing section defined'"]
    end

    R_BR --> E
    E --> F1
    R_MS --> I
    I --> F2
```
Sources: [packages/cli/src/linter/linter/runner.ts:29-48](), [packages/cli/src/linter/linter/rules/missing-sections.ts:21-40]()

---

## Writing Custom Rules

To implement a custom rule, create a `RuleDescriptor` and add it to the linter execution call. A rule should be a pure function that takes a `DesignSystemState` and returns an array of `RuleFinding` objects.

```typescript
import { RuleDescriptor } from './rules/types.js';

export const myCustomRule: RuleDescriptor = {
  name: 'my-custom-rule',
  severity: 'warning',
  description: 'Ensures specific project constraints',
  run: (state) => {
    const findings = [];
    // Logic: inspect state.colors, state.spacing, etc.
    if (state.colors.size > 50) {
      findings.push({ 
        path: 'colors',
        message: 'Too many colors defined' 
      });
    }
    return findings;
  }
};
```
Sources: [packages/cli/src/linter/linter/rules/types.ts:30-35](), [packages/cli/src/linter/linter/rules/missing-sections.ts:21-47]()

---

# Page: Built-in Rules Reference

# Built-in Rules Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/linter/rules/broken-ref.ts](packages/cli/src/linter/linter/rules/broken-ref.ts)
- [packages/cli/src/linter/linter/rules/contrast-ratio.ts](packages/cli/src/linter/linter/rules/contrast-ratio.ts)
- [packages/cli/src/linter/linter/rules/levenshtein.test.ts](packages/cli/src/linter/linter/rules/levenshtein.test.ts)
- [packages/cli/src/linter/linter/rules/levenshtein.ts](packages/cli/src/linter/linter/rules/levenshtein.ts)
- [packages/cli/src/linter/linter/rules/missing-typography.test.ts](packages/cli/src/linter/linter/rules/missing-typography.test.ts)
- [packages/cli/src/linter/linter/rules/missing-typography.ts](packages/cli/src/linter/linter/rules/missing-typography.ts)
- [packages/cli/src/linter/linter/rules/omitted.ts](packages/cli/src/linter/linter/rules/omitted.ts)
- [packages/cli/src/linter/linter/rules/orphaned-tokens.test.ts](packages/cli/src/linter/linter/rules/orphaned-tokens.test.ts)
- [packages/cli/src/linter/linter/rules/orphaned-tokens.ts](packages/cli/src/linter/linter/rules/orphaned-tokens.ts)
- [packages/cli/src/linter/linter/rules/section-order.ts](packages/cli/src/linter/linter/rules/section-order.ts)
- [packages/cli/src/linter/linter/rules/token-like-ignored.ts](packages/cli/src/linter/linter/rules/token-like-ignored.ts)
- [packages/cli/src/linter/linter/rules/token-summary.ts](packages/cli/src/linter/linter/rules/token-summary.ts)
- [packages/cli/src/linter/linter/rules/unknown-key.test.ts](packages/cli/src/linter/linter/rules/unknown-key.test.ts)
- [packages/cli/src/linter/linter/rules/unknown-key.ts](packages/cli/src/linter/linter/rules/unknown-key.ts)

</details>



This page provides a detailed technical reference for the eleven built-in linting rules provided by the `@google/design.md` CLI. These rules are executed during the `lint` command to validate the structural integrity, accessibility, and completeness of a `DESIGN.md` file.

The linter operates on the `DesignSystemState` produced by the `ModelHandler` [packages/cli/src/linter/model/handler.ts](). Each rule is defined as a `RuleDescriptor` [packages/cli/src/linter/linter/rules/types.ts]() containing a `run` function that returns an array of `RuleFinding` objects.

## Rule Execution Pipeline

The following diagram illustrates how rules interact with the resolved design system state and the symbol table to generate findings.

**Linter Rule Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space: Model"
        A["DesignSystemState"] --> B["colors: Map"]
        A --> C["typography: Map"]
        A --> D["components: Map"]
        A --> E["symbolTable: Map"]
        A --> U["unknownKeys: string[]"]
    end

    subgraph "Natural Language Space: Built-in Rules"
        F["broken-ref"]
        G["contrast-ratio"]
        H["orphaned-tokens"]
        I["missing-primary"]
        UK["unknown-key"]
        TLI["token-like-ignored"]
        OM["omitted"]
    end

    B & D & E --> F
    B & D --> G
    E & D --> H
    B --> I
    U --> UK
    U --> TLI
    A --> OM

    F --> J["RuleFinding (Error)"]
    G --> K["RuleFinding (Warning)"]
    H --> L["RuleFinding (Warning)"]
    I --> M["RuleFinding (Warning)"]
    UK --> N["RuleFinding (Warning)"]
    TLI --> O["RuleFinding (Warning)"]
    OM --> P["RuleFinding (Info/Warning)"]

    style J stroke-dasharray: 5 5
    style K stroke-dasharray: 5 5
```
Sources: [packages/cli/src/linter/linter/rules/types.ts:1-56](), [packages/cli/src/linter/model/spec.ts:1-100]()

---

## 1. broken-ref
**Default Severity:** `error` (for unresolved refs) / `warning` (for unknown sub-tokens)

Checks for references within component definitions that do not resolve to a valid token in the design system. It also validates that the keys used in component definitions are recognized sub-tokens.

*   **Logic:** Iterates through `state.components` and checks the `unresolvedRefs` list populated by the `ModelHandler` [packages/cli/src/linter/linter/rules/broken-ref.ts:24-31]().
*   **Sub-token Validation:** Compares component property keys against `VALID_COMPONENT_SUB_TOKENS` [packages/cli/src/linter/linter/rules/broken-ref.ts:34-42]().

| Finding Type | Path | Message Example |
| :--- | :--- | :--- |
| **Error** | `components.button` | "Reference {colors.accent} does not resolve to any defined token." |
| **Warning** | `components.card.padding` | "'padding' is not a recognized component sub-token." |

Sources: [packages/cli/src/linter/linter/rules/broken-ref.ts:1-53](), [packages/cli/src/linter/linter/rules/broken-ref.test.ts:19-55]()

---

## 2. contrast-ratio
**Default Severity:** `warning`

Validates that `backgroundColor` and `textColor` pairs defined within components meet the WCAG AA minimum contrast ratio of **4.5:1**.

*   **Implementation:** For every component, it extracts `backgroundColor` and `textColor`. It uses the `contrastRatio` utility [packages/cli/src/linter/model/handler.ts]() to calculate the luminance difference between the two resolved colors [packages/cli/src/linter/linter/rules/contrast-ratio.ts:25-44]().

**Contrast Check Logic**
```mermaid
graph LR
    subgraph "Code Entity Space: contrast-ratio.ts"
        A["contrastCheck()"] --> B["resolveToColor()"]
        B --> C["contrastRatio(bg, text)"]
        C --> D{"ratio < 4.5?"}
        D -- "Yes" --> E["RuleFinding"]
    end
```
Sources: [packages/cli/src/linter/linter/rules/contrast-ratio.ts:1-60](), [packages/cli/src/linter/linter/rules/contrast-ratio.test.ts:19-42]()

---

## 3. orphaned-tokens
**Default Severity:** `warning`

Identifies color tokens that are defined in the `colors` section but never referenced by any component. This helps maintain a lean design system.

*   **MD3 Family Awareness:** The rule avoids flagging tokens that belong to a referenced Material Design 3 family. For example, if `primary` is used, its siblings like `on-primary` or `primary-container` are considered "in-use" [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:76-85]().
*   **Logic:** 
    1.  Aggregates all values used in `state.components`.
    2.  Looks up those values in the `state.symbolTable` to find their canonical paths [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:63-74]().
    3.  Filters out standard MD3 families (`primary`, `secondary`, `surface`, etc.) [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:46-54]().
    4.  Compares remaining used paths against the keys in `state.colors` [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:88-98]().

Sources: [packages/cli/src/linter/linter/rules/orphaned-tokens.ts:1-108](), [packages/cli/src/linter/linter/rules/orphaned-tokens.test.ts:37-134]()

---

## 4. missing-primary
**Default Severity:** `warning`

Ensures that if a `colors` section exists, a token named `primary` is defined. The `primary` color is critical for downstream agents to generate themed variants (e.g., primary-container, on-primary).

Sources: [packages/cli/src/linter/linter/rules/missing-primary.ts:1-37]()

---

## 5. missing-typography
**Default Severity:** `warning`

Warns when a design system defines colors but lacks a `typography` section. Without explicit typography, implementation agents will fall back to default fonts, losing design intent.

*   **Logic:** Checks if `state.typography.size === 0` while `state.colors.size > 0`. The rule stays silent if `typography` is explicitly listed in the `omitted` frontmatter field [packages/cli/src/linter/linter/rules/missing-typography.ts:23-35]().

Sources: [packages/cli/src/linter/linter/rules/missing-typography.ts:1-44](), [packages/cli/src/linter/linter/rules/missing-typography.test.ts:44-50]()

---

## 6. missing-sections
**Default Severity:** `info`

Notes when optional YAML sections like `spacing` or `rounded` are absent. This is treated as `info` rather than a `warning` because design systems may intentionally omit these.

Sources: [packages/cli/src/linter/linter/rules/missing-sections.ts:1-44]()

---

## 7. section-order
**Default Severity:** `warning`

Validates that the Markdown H2 sections follow the canonical order defined in the specification.

Sources: [packages/cli/src/linter/linter/rules/section-order.ts]()

---

## 8. token-summary
**Default Severity:** `info`

Provides a high-level count of all tokens defined in the system.

Sources: [packages/cli/src/linter/linter/rules/token-summary.ts]()

---

## 9. unknown-key
**Default Severity:** `warning`

Detects potential typos in top-level YAML frontmatter keys by comparing unknown keys against the official schema (`colors`, `typography`, `spacing`, etc.).

*   **Algorithm:** Uses the **Levenshtein distance** algorithm [packages/cli/src/linter/linter/rules/levenshtein.ts:16-30]() to calculate the edit distance between strings.
*   **Threshold:** Only warns if the distance is $\le 2$ (e.g., `colours` $\rightarrow$ `colors` is distance 1) [packages/cli/src/linter/linter/rules/unknown-key.ts:21-54]().
*   **Performance:** Short-circuits the calculation if the length difference between the two strings already exceeds the threshold [packages/cli/src/linter/linter/rules/unknown-key.ts:41]().

Sources: [packages/cli/src/linter/linter/rules/unknown-key.ts:1-66](), [packages/cli/src/linter/linter/rules/unknown-key.test.ts:23-61]()

---

## 10. token-like-ignored
**Default Severity:** `warning`

Warns when an unrecognized top-level key contains data that looks like design tokens (e.g., hex colors, CSS dimensions). These keys are ignored by exporters and should be moved under a valid schema key.

*   **Token-like Heuristics:** A map is "token-like" if it contains leaf values matching `HEX_COLOR_RE` or `CSS_DIMENSION_RE`, or if it uses typography property keys like `fontFamily` or `fontSize` [packages/cli/src/linter/linter/rules/token-like-ignored.ts:40-72]().
*   **Logic:** Iterates through `state.unknownKeys` and inspects their values using `isTokenLikeMap` [packages/cli/src/linter/linter/rules/token-like-ignored.ts:79-98]().

Sources: [packages/cli/src/linter/linter/rules/token-like-ignored.ts:1-108]()

---

## 11. omitted
**Default Severity:** `info` / `warning`

Validates the `omitted` frontmatter field, which allows authors to explicitly declare that a section is missing.

*   **Findings:**
    *   **Info:** Emitted when a section is correctly declared as omitted [packages/cli/src/linter/linter/rules/omitted.ts:55-62]().
    *   **Warning (unknown-omission):** Emitted if the section name in the `omitted` list is not a valid schema section [packages/cli/src/linter/linter/rules/omitted.ts:30-37]().
    *   **Warning (redundant-omission):** Emitted if a section is listed as omitted but tokens for that section are actually defined in the YAML [packages/cli/src/linter/linter/rules/omitted.ts:41-54]().

Sources: [packages/cli/src/linter/linter/rules/omitted.ts:1-74]()

---

# Page: Emitters (Tailwind, DTCG & CSS Vars)

# Emitters (Tailwind, DTCG & CSS Vars)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/export.test.ts](packages/cli/src/commands/export.test.ts)
- [packages/cli/src/linter/css-vars/handler.test.ts](packages/cli/src/linter/css-vars/handler.test.ts)
- [packages/cli/src/linter/css-vars/handler.ts](packages/cli/src/linter/css-vars/handler.ts)
- [packages/cli/src/linter/css-vars/serialize.ts](packages/cli/src/linter/css-vars/serialize.ts)
- [packages/cli/src/linter/css-vars/spec.ts](packages/cli/src/linter/css-vars/spec.ts)
- [packages/cli/src/linter/dtcg/conformance.test.ts](packages/cli/src/linter/dtcg/conformance.test.ts)
- [packages/cli/src/linter/dtcg/handler.ts](packages/cli/src/linter/dtcg/handler.ts)
- [packages/cli/src/linter/dtcg/spec.ts](packages/cli/src/linter/dtcg/spec.ts)
- [packages/cli/src/linter/index.test.ts](packages/cli/src/linter/index.test.ts)
- [packages/cli/src/linter/tailwind/handler.ts](packages/cli/src/linter/tailwind/handler.ts)
- [packages/cli/src/linter/tailwind/v4/fixture.test.ts](packages/cli/src/linter/tailwind/v4/fixture.test.ts)
- [packages/cli/src/linter/tailwind/v4/handler.test.ts](packages/cli/src/linter/tailwind/v4/handler.test.ts)
- [packages/cli/src/linter/tailwind/v4/handler.ts](packages/cli/src/linter/tailwind/v4/handler.ts)
- [packages/cli/src/linter/tailwind/v4/serialize.test.ts](packages/cli/src/linter/tailwind/v4/serialize.test.ts)
- [packages/cli/src/linter/tailwind/v4/serialize.ts](packages/cli/src/linter/tailwind/v4/serialize.ts)
- [packages/cli/src/linter/tailwind/v4/spec.ts](packages/cli/src/linter/tailwind/v4/spec.ts)

</details>



Emitters represent the final stage of the `design.md` linter pipeline. They are responsible for transforming the fully resolved `DesignSystemState`—produced by the `ModelHandler`—into industry-standard machine-readable formats. The system supports Tailwind CSS (v3 and v4), W3C Design Tokens Community Group (DTCG) JSON, and CSS Custom Properties.

### Overview of the Emitter Pipeline

The emitters are implemented as pure functions within classes that adhere to specific "Spec" interfaces. They do not perform I/O themselves; instead, they take a `DesignSystemState` and return a structured result object containing the serialized data or error details.

#### Emitter Data Flow

This diagram illustrates how the `DesignSystemState` is consumed by the different emitter handlers to produce specific output formats.

**Emitter Data Flow Diagram**
```mermaid
graph TD
    subgraph "ModelSpace"
        DSS["DesignSystemState"]
    end

    subgraph "EmitterSpace"
        THE["TailwindEmitterHandler"]
        TV4E["TailwindV4EmitterHandler"]
        DTCGE["DtcgEmitterHandler"]
        CVHE["CssVarsEmitterHandler"]
    end

    subgraph "OutputSpace"
        TW_JSON["Tailwind v3 theme.extend JSON"]
        TW_V4_CSS["Tailwind v4 @theme CSS"]
        DTCG_JSON["W3C tokens.json"]
        CSS_VARS["CSS :root Custom Properties"]
    end

    DSS -->|execute| THE
    DSS -->|execute| TV4E
    DSS -->|execute| DTCGE
    DSS -->|execute| CVHE
    
    TV4E -->|serializeToCss| TW_V4_CSS
    CVHE -->|serializeCssVars| CSS_VARS
```
Sources: [packages/cli/src/linter/tailwind/handler.ts:22-38](), [packages/cli/src/linter/tailwind/v4/handler.ts:25-86](), [packages/cli/src/linter/dtcg/handler.ts:24-47](), [packages/cli/src/linter/css-vars/handler.ts:22-37]()

---

### Tailwind Emitters

#### Tailwind v3 (JSON)
The `TailwindEmitterHandler` maps tokens to a Tailwind CSS `theme.extend` configuration object.
*   **Colors**: Hex codes normalized to lowercase [packages/cli/src/linter/tailwind/handler.ts:40-46]().
*   **Typography**: Maps `fontFamily` to an array and `fontSize` to a tuple including `lineHeight`, `letterSpacing`, and `fontWeight` [packages/cli/src/linter/tailwind/handler.ts:58-70]().
*   **Dimensions**: `rounded` and `spacing` are converted to combined strings (e.g., `4px`) [packages/cli/src/linter/tailwind/handler.ts:72-78]().

#### Tailwind v4 (@theme CSS)
The `TailwindV4EmitterHandler` produces data for the Tailwind v4 `@theme` block. Unlike v3, it validates all token names against the regex `/^[a-zA-Z0-9][a-zA-Z0-9-]*$/` to ensure they are valid CSS identifiers [packages/cli/src/linter/tailwind/v4/handler.ts:18-46]().

*   **Serialization**: The `serializeToCss` function generates a CSS block using specific prefixes: `--color-`, `--font-`, `--text-` (fontSize), `--leading-` (lineHeight), `--tracking-` (letterSpacing), `--font-weight-`, `--radius-`, and `--spacing-` [packages/cli/src/linter/tailwind/v4/serialize.ts:30-50]().
*   **Font Handling**: Font family values are wrapped in double quotes via `cssStringLiteral`, with internal quotes and line terminators escaped (e.g., `\a ` for newlines) [packages/cli/src/linter/tailwind/v4/handler.ts:107-112]().

**Tailwind Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "InternalModel"
        RC["ResolvedColor"]
        RD["ResolvedDimension"]
        RT["ResolvedTypography"]
    end

    subgraph "TailwindV4EmitterHandler"
        MC["execute() - colors"]
        MD["mapDimensions()"]
        MT["execute() - typography"]
    end

    subgraph "TailwindV4ThemeData"
        TC["theme.colors"]
        TB["theme.borderRadius"]
        TS["theme.fontSize"]
    end

    RC --> MC --> TC
    RD --> MD --> TB
    RT --> MT --> TS
```
Sources: [packages/cli/src/linter/tailwind/v4/handler.ts:48-83](), [packages/cli/src/linter/tailwind/v4/spec.ts:21-30]()

---

### CSS Custom Properties Emitter

The `CssVarsEmitterHandler` generates standard CSS custom properties. It is used by the `export --format css-vars` command [packages/cli/src/commands/export.test.ts:37-56]().

*   **Identifier Safety**: The `cssSafe` method flattens dotted token paths (e.g., `background.light`) into hyphens (`background-light`) to prevent browsers from dropping declarations with literal dots [packages/cli/src/linter/css-vars/handler.ts:61-63]().
*   **Namespacing**: The `serializeCssVars` function accepts an optional `prefix` (e.g., `ds`), resulting in variables like `--ds-color-primary` [packages/cli/src/linter/css-vars/serialize.ts:25-32]().
*   **Output**: Produces a `:root { ... }` block [packages/cli/src/linter/css-vars/serialize.ts:34-35]().

Sources: [packages/cli/src/linter/css-vars/handler.ts:1-64](), [packages/cli/src/linter/css-vars/serialize.ts:1-36]()

---

### DTCG Emitter

The `DtcgEmitterHandler` produces a JSON file compliant with the **W3C Design Tokens Format Module (2025.10)**.

*   **Schema**: Uses `https://www.designtokens.org/schemas/2025.10/format.json` [packages/cli/src/linter/dtcg/handler.ts:18]().
*   **Color Encoding**: Encoded in `srgb` space with channels converted to 0.0-1.0 floats [packages/cli/src/linter/dtcg/handler.ts:60-70]().
*   **Dimensions**: Exported as composite objects with `value` and `unit` [packages/cli/src/linter/dtcg/handler.ts:83-85]().
*   **Typography**: Exported as a composite `$type: "typography"` token [packages/cli/src/linter/dtcg/handler.ts:105-110]().

**DTCG Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "DesignSystemState"
        C["colors Map"]
        S["spacing Map"]
        T["typography Map"]
    end

    subgraph "DtcgEmitterHandler"
        CTV["colorToValue()"]
        DTV["dimToValue()"]
        TTV["typographyToValue()"]
    end

    subgraph "tokens.json"
        CV["$value: { colorSpace: 'srgb', ... }"]
        DV["$value: { value, unit }"]
        TV["$value: { fontFamily, fontSize, ... }"]
    end

    C --> CTV --> CV
    S --> DTV --> DV
    T --> TTV --> TV
```
Sources: [packages/cli/src/linter/dtcg/handler.ts:60-112](), [packages/cli/src/linter/dtcg/spec.ts:20-37]()

---

### Implementation Summary

| Feature | Tailwind v3 | Tailwind v4 | CSS Vars | DTCG |
| :--- | :--- | :--- | :--- | :--- |
| **Output Format** | JSON Object | CSS `@theme` | CSS `:root` | W3C JSON |
| **Typography** | Split/Tuple | Split Categories | N/A | Composite |
| **Dimension** | String (`16px`) | String (`16px`) | String (`16px`) | Object (`{value, unit}`) |
| **Identifier** | Any string | Strict CSS | Hyphen-flattened | Any string |
| **Prefixing** | N/A | Fixed Category | Optional custom | N/A |

Sources: [packages/cli/src/linter/tailwind/v4/serialize.ts:30-50](), [packages/cli/src/linter/css-vars/serialize.ts:29-32](), [packages/cli/src/linter/dtcg/handler.ts:83-85]()

---

# Page: Fixer

# Fixer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/fixer/handler.test.ts](packages/cli/src/linter/fixer/handler.test.ts)
- [packages/cli/src/linter/fixer/handler.ts](packages/cli/src/linter/fixer/handler.ts)
- [packages/cli/src/linter/fixer/spec.ts](packages/cli/src/linter/fixer/spec.ts)

</details>



The **Fixer** is a specialized utility within the `design.md` linter pipeline designed to automatically correct structural issues in a `DESIGN.md` file. Its primary responsibility is the `fixSectionOrder` function, which reorders document sections to align with the canonical specification while preserving non-standard content.

## Overview

The Fixer operates on a collection of parsed sections and applies a deterministic sorting algorithm based on the `CANONICAL_ORDER` defined in the system configuration. It handles three distinct types of content:
1.  **Prelude**: Content appearing before the first H2 heading (e.g., YAML frontmatter and introductory text).
2.  **Known Sections**: H2 sections that match canonical names or recognized aliases (e.g., "Brand & Style" mapping to "Overview").
3.  **Unknown Sections**: Custom H2 sections that are not part of the standard specification.

### Data Flow and Logic

The following diagram illustrates how the `fixSectionOrder` function processes an out-of-order document into a compliant structure.

**Section Reordering Logic**
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown Document)"
        InputMD["Out-of-Order DESIGN.md"]
    end

    subgraph "Code Entity Space (FixerHandler)"
        InputMD --> |"Parsed by ParserHandler"| Input["FixerInput"]
        
        subgraph "fixSectionOrder() [packages/cli/src/linter/fixer/handler.ts]"
            Input --> Split["Split sections"]
            Split --> P["Identify Prelude (heading: '')"]
            Split --> K["Identify Known Sections (CANONICAL_ORDER)"]
            Split --> U["Identify Unknown Sections"]
            
            K --> Sort["Sort Known via resolveAlias()"]
            
            P --> Join["Combine: Prelude + Sorted Known + Unknown"]
            Sort --> Join
            U --> Join
            
            Join --> Result["FixerResult"]
        end
    end

    Result --> |"fixedContent"| OutputMD["Ordered DESIGN.md"]
```
Sources: [packages/cli/src/linter/fixer/handler.ts:18-49](), [packages/cli/src/linter/fixer/spec.ts:17-23]()

## Key Implementation Details

### Data Structures

The Fixer uses strictly typed inputs and outputs defined in the `spec.ts` file to ensure consistency across the linter pipeline.

| Type | Definition | Purpose |
| :--- | :--- | :--- |
| `FixerInput` | `content: string`, `sections: Array<{heading, content}>` | The raw document content and its partitioned sections. [packages/cli/src/linter/fixer/spec.ts:17-23]() |
| `FixerResult` | `success: boolean`, `fixedContent: string`, `details: {beforeOrder, afterOrder}` | The result of the fix operation, including the new string and metadata for reporting. [packages/cli/src/linter/fixer/spec.ts:27-29]() |

Sources: [packages/cli/src/linter/fixer/spec.ts:17-30]()

### Sorting and Alias Resolution

The Fixer does not just look for exact string matches. It utilizes `resolveAlias` to identify sections that use permitted alternative names. For example, a section titled "Brand & Style" is recognized as the "Overview" section and placed at the top of the "Known Sections" block.

**Section Sorting Priority:**
1.  **Prelude**: Always remains at the top [packages/cli/src/linter/fixer/handler.ts:21-21]().
2.  **Canonical Sections**: Sorted according to the order defined in `CANONICAL_ORDER` [packages/cli/src/linter/fixer/handler.ts:34-36]().
3.  **Unknown Sections**: Appended to the end of the document in their original relative order [packages/cli/src/linter/fixer/handler.ts:41-41]().

The final `fixedContent` is generated by joining the reordered sections with a newline character [packages/cli/src/linter/fixer/handler.ts:49-49]().

Sources: [packages/cli/src/linter/fixer/handler.ts:23-41](), [packages/cli/src/linter/fixer/handler.test.ts:73-89]()

## Component Interactions

The Fixer acts as a bridge between the `ParserHandler` (which provides the sections) and the final output emitter. It returns a `FixerResult` containing the `beforeOrder` and `afterOrder` arrays to allow the caller to report exactly what was changed [packages/cli/src/linter/fixer/handler.ts:51-61]().

**Fixer Interaction Diagram**
```mermaid
sequenceDiagram
    participant P as ParserHandler
    participant F as FixerHandler (fixSectionOrder)
    participant R as resolveAlias (section-order.js)

    P->>F: Provide FixerInput (sections)
    Note over F: Identify Prelude
    F->>R: resolveAlias(heading)
    R-->>F: Canonical Name (or original)
    Note over F: Sort Known Sections
    Note over F: Collect Unknown Sections
    F->>F: Join content with '\n'
    F-->>P: Return FixerResult
```
Sources: [packages/cli/src/linter/fixer/handler.ts:18-62](), [packages/cli/src/linter/fixer/handler.test.ts:20-35]()

## Usage in Tests

The Fixer's behavior is verified through a suite of tests that ensure content integrity is maintained during reordering.

*   **Canonical Reordering**: Ensures "Overview" comes before "Colors" regardless of input position [packages/cli/src/linter/fixer/handler.test.ts:20-35]().
*   **Prelude Preservation**: Verifies that text before the first heading (like frontmatter) is never moved [packages/cli/src/linter/fixer/handler.test.ts:37-53]().
*   **Unknown Sections**: Confirms that non-standard H2 sections are moved to the end of the document rather than being deleted [packages/cli/src/linter/fixer/handler.test.ts:55-71]().
*   **Alias Handling**: Validates that sections like "Layout & Spacing" are correctly identified and sorted based on their canonical mapping [packages/cli/src/linter/fixer/handler.test.ts:91-107]().
*   **Complex Reordering**: A full real-world test case verifies that a mix of canonical names and aliases (e.g., "Brand & Style", "Layout & Spacing") are correctly interleaved [packages/cli/src/linter/fixer/handler.test.ts:109-135]().

Sources: [packages/cli/src/linter/fixer/handler.test.ts:1-136]()

---

# Page: Spec Configuration & Generation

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

# Page: spec-config.yaml Schema

# spec-config.yaml Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/spec-config.test.ts](packages/cli/src/linter/spec-config.test.ts)
- [packages/cli/src/linter/spec-config.ts](packages/cli/src/linter/spec-config.ts)
- [packages/cli/src/linter/spec-config.yaml](packages/cli/src/linter/spec-config.yaml)

</details>



The `spec-config.yaml` file is the central source of truth for the DESIGN.md format specification [packages/cli/src/linter/spec-config.ts:24-25](). It defines the structural requirements, valid property names, and canonical ordering used by both the linter for validation and the documentation generator for creating `docs/spec.md` [packages/cli/src/linter/spec-config.yaml:16-17]().

## Data Flow and Implementation

The configuration is managed through a layered approach: a YAML file for data, a Zod schema for validation, and a lazy-loading singleton in TypeScript to provide types and derived constants to the rest of the application.

### Configuration Loading Pipeline
The `loadSpecConfig` function reads the YAML file from disk, parses it, and validates it against the `ConfigSchema` [packages/cli/src/linter/spec-config.ts:74-79](). To optimize performance, the system uses a lazy singleton pattern via `getSpecConfig()`, ensuring the file is read exactly once upon first access [packages/cli/src/linter/spec-config.ts:90-95]().

Data Flow Diagram: Config Resolution
```mermaid
graph TD
  subgraph "File System"
    YAML["spec-config.yaml"]
  end

  subgraph "packages/cli/src/linter/spec-config.ts"
    Load["loadSpecConfig()"]
    Schema["Zod ConfigSchema"]
    Cache["_cachedConfig (Lazy Singleton)"]
    Derived["Derived Constants"]
  end

  YAML --> Load
  Load --> Schema
  Schema --> Cache
  Cache --> Derived
  Derived --> Linter["Linter Rules"]
  Derived --> SpecGen["Spec Generator"]
```
Sources: [packages/cli/src/linter/spec-config.ts:35-95](), [packages/cli/src/linter/spec-config.ts:141-185]()

## Schema Definition

The configuration is validated using `ConfigSchema`, a Zod object that enforces the presence and types of all critical specification fields [packages/cli/src/linter/spec-config.ts:49-70]().

### 1. Version, Limits, and Units
*   `version`: A string representing the current spec iteration (e.g., "alpha") [packages/cli/src/linter/spec-config.yaml:19]().
*   `limits`: Performance and safety thresholds for the `ModelHandler`, such as `max_token_nesting_depth` (default 20) and `max_reference_depth` (default 10) [packages/cli/src/linter/spec-config.yaml:22-24]().
*   `units`: An array of strings defining valid dimension units (e.g., `px`, `em`, `rem`) [packages/cli/src/linter/spec-config.yaml:26-29]().

### 2. Sections
Defines the mandatory `<h2>` headings for a DESIGN.md file.
*   `canonical`: The primary name of the section used for internal identification and sorting [packages/cli/src/linter/spec-config.yaml:50]().
*   `aliases`: Optional alternative names that the parser should treat as the canonical section (e.g., "Brand & Style" resolves to "Overview") [packages/cli/src/linter/spec-config.yaml:51-52]().

### 3. Types
Defines the primitive data types supported by the format [packages/cli/src/linter/spec-config.yaml:31-47]().
*   `Color`: Supports Hex, Named, Functional (rgb, hsl), Wide-gamut (oklch), and Mixing [packages/cli/src/linter/spec-config.yaml:32-39]().
*   `Dimension`: Numeric values with unit suffixes [packages/cli/src/linter/spec-config.yaml:42-47]().

### 4. Typography Properties
Defines valid keys within a `typography` token object [packages/cli/src/linter/spec-config.yaml:65-83]().
*   `name`: The YAML key (e.g., `fontSize`, `fontWeight`).
*   `type`: The expected value type (e.g., `Dimension`, `number`, `string`).
*   `description`: Human-readable explanation used in the generated spec documentation.

### 5. Component Sub-Tokens
Defines the allowed properties within the `components` frontmatter section [packages/cli/src/linter/spec-config.yaml:85-101]().
*   Validates properties like `backgroundColor`, `textColor`, `padding`, and `rounded`.
*   Maps these to high-level types like `Color` or `Dimension`.

### 6. Color Roles and Recommended Tokens
*   `color_roles`: A list of core semantic roles (primary, secondary, tertiary, neutral) [packages/cli/src/linter/spec-config.yaml:103-107]().
*   `recommended_tokens`: A map of categories to arrays of token names that the linter uses to suggest "best practice" coverage [packages/cli/src/linter/spec-config.yaml:109-134]().

Sources: [packages/cli/src/linter/spec-config.ts:35-70](), [packages/cli/src/linter/spec-config.yaml:19-134]()

## Derived Constants and Utilities

The module exports several derived constants and utility functions used extensively by the `ParserHandler` and `ModelHandler`.

| Constant / Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `CANONICAL_ORDER` | Array of section names in the required order. | `SECTIONS.map(s => s.canonical)` [packages/cli/src/linter/spec-config.ts:178]() |
| `SECTION_ALIASES` | Map of alias string to canonical string. | `flatMap` of section aliases [packages/cli/src/linter/spec-config.ts:181-185]() |
| `resolveAlias(heading)` | Function to normalize any heading to its canonical name. | Uses `SECTION_ALIASES` lookup [packages/cli/src/linter/spec-config.ts:188-190]() |
| `VALID_TYPOGRAPHY_PROPS` | List of allowed keys in typography objects. | Extracted from `TYPOGRAPHY_PROPERTIES` [packages/cli/src/linter/spec-config.ts:193]() |
| `VALID_COMPONENT_SUB_TOKENS` | List of allowed keys in component objects. | Extracted from `COMPONENT_SUB_TOKENS` [packages/cli/src/linter/spec-config.ts:196]() |

### Code Mapping: Spec Config to Linter Validation
This diagram illustrates how YAML configuration fields map to specific validation logic within the linter codebase.

```mermaid
graph LR
  subgraph "spec-config.yaml Entities"
    SEC["sections.canonical"]
    TYP["typography_properties"]
    COMP["component_sub_tokens"]
  end

  subgraph "Code Entity Space"
    CO["CANONICAL_ORDER"]
    VTP["VALID_TYPOGRAPHY_PROPS"]
    VCST["VALID_COMPONENT_SUB_TOKENS"]
    RA["resolveAlias()"]
  end

  subgraph "Linter Logic"
    OrderRule["section-order rule"]
    Model["ModelHandler.resolveTypography()"]
    CompCheck["ModelHandler.resolveComponents()"]
  end

  SEC --> CO
  SEC --> RA
  TYP --> VTP
  COMP --> VCST

  CO --> OrderRule
  VTP --> Model
  VCST --> CompCheck
```
Sources: [packages/cli/src/linter/spec-config.ts:175-196](), [packages/cli/src/linter/spec-config.test.ts:188-210]()

## Example Data
The `examples` block in `spec-config.yaml` provides the normative examples used in the `docs/spec.md` file. This ensures that the documentation always displays valid YAML that matches the current schema [packages/cli/src/linter/spec-config.yaml:136-168]().

*   **Colors**: Demonstrates hex codes for `primary`, `secondary`, etc. [packages/cli/src/linter/spec-config.yaml:137-141]().
*   **Typography**: Shows full objects for `h1` and `body-md` including `lineHeight` and `letterSpacing` [packages/cli/src/linter/spec-config.yaml:142-159]().
*   **Components**: Illustrates token references using the `{path.to.token}` syntax (e.g., `{colors.primary-60}`) [packages/cli/src/linter/spec-config.yaml:160-168]().

Sources: [packages/cli/src/linter/spec-config.yaml:136-168](), [packages/cli/src/linter/spec-config.ts:169-170]()

---

# Page: Spec Generation Pipeline

# Spec Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/linter/spec-gen/compiler.test.ts](packages/cli/src/linter/spec-gen/compiler.test.ts)
- [packages/cli/src/linter/spec-gen/compiler.ts](packages/cli/src/linter/spec-gen/compiler.ts)
- [packages/cli/src/linter/spec-gen/generate.ts](packages/cli/src/linter/spec-gen/generate.ts)
- [packages/cli/src/linter/spec-gen/renderers.test.ts](packages/cli/src/linter/spec-gen/renderers.test.ts)
- [packages/cli/src/linter/spec-gen/renderers.ts](packages/cli/src/linter/spec-gen/renderers.ts)
- [packages/cli/src/linter/spec-gen/spec-helpers.ts](packages/cli/src/linter/spec-gen/spec-helpers.ts)
- [packages/cli/src/version.test.ts](packages/cli/src/version.test.ts)
- [packages/cli/src/version.ts](packages/cli/src/version.ts)

</details>



The Spec Generation Pipeline is a build-time process that produces the authoritative `docs/spec.md` file. It synchronizes the human-readable documentation with the machine-readable configuration defined in `spec-config.ts`. This ensures that as the linter's rules or token schemas evolve, the documentation remains a perfect reflection of the system's capabilities.

## Pipeline Overview

The pipeline transforms an MDX source file into a standard Markdown file by evaluating embedded JavaScript expressions and injecting data from the system configuration.

### Data Flow

The generation follows a linear path from source configuration to the final Markdown output:

"Code Entity Space" to "Documentation Space"
```mermaid
graph TD
  subgraph "CodeEntitySpace"
    CONFIG["SPEC_CONFIG[spec-config.ts]"]
    MDX_SRC["spec.mdx"]
    RENDER["renderers.ts"]
    COMPILER["compiler.ts[compileMdx]"]
  end

  subgraph "GenerationProcess"
    GEN_SCRIPT["generate.ts[main]"]
    SCOPE["EvaluationScope"]
  end

  subgraph "Output"
    SPEC_MD["docs/spec.md"]
  end

  CONFIG -->|ProvidesConstants| SCOPE
  RENDER -->|ProvidesFunctions| SCOPE
  MDX_SRC -->|SourceTemplate| GEN_SCRIPT
  SCOPE -->|InjectedInto| COMPILER
  GEN_SCRIPT -->|Calls| COMPILER
  COMPILER -->|Writes| SPEC_MD
```

**Sources:** [packages/cli/src/linter/spec-gen/generate.ts:36-58](), [packages/cli/src/linter/spec-gen/compiler.ts:22-60]()

## Key Components

### 1. The MDX Compiler (`compileMdx`)
The core of the pipeline is a custom compiler built on the `unified` ecosystem. Unlike standard MDX compilers that target React or JSX, this compiler targets plain Markdown.

*   **Remark Pipeline**: Uses `remark-parse`, `remark-mdx`, and `remark-stringify` to process the document [packages/cli/src/linter/spec-gen/compiler.ts:23-26]().
*   **Expression Evaluation**: It visits `mdxTextExpression` and `mdxFlowExpression` nodes. It uses the `new Function` constructor to evaluate the expression within a provided `scope` [packages/cli/src/linter/spec-gen/compiler.ts:29-33]().
*   **Node Transformation**:
    *   `mdxTextExpression` (inline) is replaced with a `text` node [packages/cli/src/linter/spec-gen/compiler.ts:35-38]().
    *   `mdxFlowExpression` (block) is replaced with an `html` node to preserve multi-line formatting [packages/cli/src/linter/spec-gen/compiler.ts:39-43]().
*   **Cleanup**: It explicitly removes `mdxjsEsm` nodes (import/export statements) so the final `.md` file contains only content [packages/cli/src/linter/spec-gen/compiler.ts:48-53]().

### 2. Renderer Functions
Renderers are pure functions in `renderers.ts` that transform `SpecConfig` data into Markdown fragments. These are injected into the MDX scope so the template can call them cleanly.

| Function | Role |
| :--- | :--- |
| `frontmatterExample` | Generates a sample YAML block using `SPEC_VERSION` and example tokens [packages/cli/src/linter/spec-gen/renderers.ts:47-62](). |
| `typeDefinitions` | Renders definitions for primitive types like `Color` and `Dimension` [packages/cli/src/linter/spec-gen/renderers.ts:99-121](). |
| `sectionOrderList` | Creates a numbered list of canonical sections and their aliases [packages/cli/src/linter/spec-gen/renderers.ts:124-131](). |
| `typographyPropertyList` | Lists valid typography keys (e.g., `fontSize`, `fontWeight`) [packages/cli/src/linter/spec-gen/renderers.ts:90-96](). |
| `componentSubTokenList` | Lists valid sub-tokens for component definitions [packages/cli/src/linter/spec-gen/renderers.ts:134-138](). |
| `recommendedTokens` | Groups recommended token names by category [packages/cli/src/linter/spec-gen/renderers.ts:141-148](). |

### 3. Execution Script (`generate.ts`)
The `generate.ts` script acts as the orchestrator. It resolves paths relative to the repository root and prepares the evaluation scope.

*   **Scope Preparation**: It merges the raw `SPEC_CONFIG` constants with pre-bound renderer functions [packages/cli/src/linter/spec-gen/generate.ts:41-53]().
*   **Header Injection**: It prepends a warning comment to the output file to discourage manual editing [packages/cli/src/linter/spec-gen/generate.ts:57-58]().

**Sources:** [packages/cli/src/linter/spec-gen/compiler.ts:15-60](), [packages/cli/src/linter/spec-gen/renderers.ts:1-149](), [packages/cli/src/linter/spec-gen/generate.ts:30-58]()

## CI Integration and Validation

The pipeline supports a `--check` mode used in Continuous Integration to prevent the documentation from drifting out of sync with the code.

### Check Logic
When run with `bun run spec:gen --check`, the script:
1.  Generates the content in memory [packages/cli/src/linter/spec-gen/generate.ts:55]().
2.  Reads the existing `docs/spec.md` [packages/cli/src/linter/spec-gen/generate.ts:62]().
3.  Strips the auto-generated header comments from both versions to compare only the body [packages/cli/src/linter/spec-gen/generate.ts:65-67]().
4.  Exits with code `1` and prints a line-by-line diff if a mismatch is found [packages/cli/src/linter/spec-gen/generate.ts:72-86]().

### Path Resolution
To ensure the script works across different environments (local dev vs. CI), it uses `import.meta.dir` to locate the source MDX and resolves the output path to the repository root [packages/cli/src/linter/spec-gen/generate.ts:30-32](). The `getSpecContent` helper in `spec-helpers.ts` provides additional robust resolution strategies for loading the spec in different contexts [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-71]().

"Natural Language" to "Code Entity" Mapping
```mermaid
graph LR
  subgraph "NaturalLanguageConcepts"
    DOCS["docs/spec.md"]
    CHECK["CICheckMode"]
    TEMPLATE["MDXTemplate"]
  end

  subgraph "CodeEntities"
    OUTPUT_PATH["OUTPUT_PATH_constant"]
    IS_CHECK["isCheck_flag"]
    MDX_PATH["MDX_PATH_constant"]
    MAIN["main_function"]
  end

  DOCS --- OUTPUT_PATH
  CHECK --- IS_CHECK
  TEMPLATE --- MDX_PATH
  MAIN -->|Reads| MDX_PATH
  MAIN -->|Validates| IS_CHECK
  MAIN -->|Writes| OUTPUT_PATH
```

**Sources:** [packages/cli/src/linter/spec-gen/generate.ts:30-93](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-71]()

---

# Page: Programmatic API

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

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/atmospheric-glass/DESIGN.md](examples/atmospheric-glass/DESIGN.md)
- [examples/paws-and-paths/DESIGN.md](examples/paws-and-paths/DESIGN.md)
- [examples/totality-festival/DESIGN.md](examples/totality-festival/DESIGN.md)

</details>



The `design.md` repository includes three bundled example design systems. These examples serve as both functional test cases for the CLI and as reference implementations for developers looking to adopt the `DESIGN.md` format. Each example demonstrates a unique aesthetic and technical configuration, showcasing how the format handles different color roles, typography scales, and component token resolutions.

Each example directory typically contains a `DESIGN.md` file, a generated `design_tokens.json` (W3C DTCG format), and a `tailwind.config.js` or CSS-based configuration.

## Example Ecosystem

The following diagram illustrates how the example systems bridge the gap between high-level design concepts (Natural Language Space) and concrete technical artifacts (Code Entity Space).

### Design to Artifact Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        A1["'Atmospheric Glass'"]
        A2["'Paws & Paths'"]
        A3["'Totality Festival'"]
    end

    subgraph "Code Entity Space (Files & Tokens)"
        B1["examples/atmospheric-glass/DESIGN.md"]
        B2["examples/paws-and-paths/DESIGN.md"]
        B3["examples/totality-festival/DESIGN.md"]
        
        C1["glass-card-standard"]
        C2["card-profile"]
        C3["card-glass-level-2"]
        
        D1["design_tokens.json"]
        D2["tailwind.config.js"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    
    B1 --> D1
    B1 --> D2
    B2 --> D1
    B3 --> D1
```
Sources: [examples/atmospheric-glass/DESIGN.md:2-142](), [examples/paws-and-paths/DESIGN.md:2-157](), [examples/totality-festival/DESIGN.md:2-146]()

## Bundled Systems

### Atmospheric Glass
Atmospheric Glass is a glassmorphism-driven weather application design system. It demonstrates a "vibrant-minimalist" approach where UI elements act as frosted crystalline lenses over abstract gradients [examples/atmospheric-glass/DESIGN.md:146-148]().

*   **Key Feature:** Extensive use of `rgba` values in component tokens like `glass-card-standard` to simulate transparency [examples/atmospheric-glass/DESIGN.md:99-103]().
*   **Typography:** Uses the **Inter** font family with weights adjusted to counteract background blur [examples/atmospheric-glass/DESIGN.md:53-84](), [examples/atmospheric-glass/DESIGN.md:161-165]().
*   **Color Strategy:** A monochromatic white palette for primary elements (`#ffffff`) with varying alpha channels for luminosity [examples/atmospheric-glass/DESIGN.md:19-28](), [examples/atmospheric-glass/DESIGN.md:152-157]().

For details, see [Atmospheric Glass](#7.1).

### Paws and Paths
Paws and Paths is a warm, friendly design system for a pet care platform. It represents a "Modern Corporate" style with a human-centric twist, utilizing significant whitespace and soft shadows [examples/paws-and-paths/DESIGN.md:161-163]().

*   **Key Feature:** Demonstrates complex token referencing, such as `button-primary` pulling from `{colors.primary}` and `{rounded.lg}` [examples/paws-and-paths/DESIGN.md:112-117]().
*   **Typography:** Utilizes **Plus Jakarta Sans** for its approachable, rounded terminals [examples/paws-and-paths/DESIGN.md:53-94](), [examples/paws-and-paths/DESIGN.md:176-177]().
*   **Spacing:** Follows a strict 8px base scale with semantic naming like `gutter` and `margin` [examples/paws-and-paths/DESIGN.md:102-110]().

For details, see [Paws and Paths](#7.2).

### Totality Festival
Totality Festival is a high-contrast, dark-mode system designed for a solar eclipse music festival. It showcases a "Cosmic Premium" aesthetic blending deep-space obsidian with explosive corona gold [examples/totality-festival/DESIGN.md:150-152]().

*   **Key Feature:** A dual-font strategy using **Space Grotesk** for cinematic headers and **Inter** for utility body text [examples/totality-festival/DESIGN.md:53-87](), [examples/totality-festival/DESIGN.md:167-171]().
*   **Component Tokens:** Includes specialized tokens like `badge-celestial` and `hero-headline` [examples/totality-festival/DESIGN.md:137-145]().
*   **Elevation:** Replaces traditional shadows with light-based layering and `1px` inner strokes [examples/totality-festival/DESIGN.md:182-185]().

For details, see [Totality Festival](#7.3).

## Technical Artifacts

Every example demonstrates the output of the CLI `export` command. The relationship between the source `DESIGN.md` and the generated entities is consistent across all examples:

| Artifact | Source | Role |
| :--- | :--- | :--- |
| `DESIGN.md` | Author-written | Single source of truth (YAML + Markdown) |
| `design_tokens.json` | `export --format dtcg` | Machine-readable W3C tokens for Figma/Style Dictionary |
| `tailwind.config.js` | `export --format tailwind` | Theme extension for Tailwind CSS v3 projects |

### Entity Relationship Diagram
```mermaid
graph LR
    subgraph "Input"
        MD["DESIGN.md"]
    end

    subgraph "CLI Processing"
        LINT["lint()"]
        EXP["export()"]
    end

    subgraph "Output Entities"
        DTCG["design_tokens.json"]
        TW["tailwind.config.js"]
        CSS["tailwind.css (v4)"]
    end

    MD --> LINT
    MD --> EXP
    EXP --> DTCG
    EXP --> TW
    EXP --> CSS
```
Sources: [examples/atmospheric-glass/DESIGN.md:1-142](), [examples/paws-and-paths/DESIGN.md:1-157](), [examples/totality-festival/DESIGN.md:1-146]()

---

# Page: Atmospheric Glass

# Atmospheric Glass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/atmospheric-glass/DESIGN.md](examples/atmospheric-glass/DESIGN.md)
- [examples/atmospheric-glass/README.md](examples/atmospheric-glass/README.md)
- [examples/atmospheric-glass/design_tokens.json](examples/atmospheric-glass/design_tokens.json)
- [examples/atmospheric-glass/tailwind.config.js](examples/atmospheric-glass/tailwind.config.js)

</details>



Atmospheric Glass is a design system example demonstrating a high-fidelity **Glassmorphism** aesthetic. It is specifically tailored for a weather application, featuring frosted crystalline panels that float over vibrant, multi-colored gradients [examples/atmospheric-glass/README.md:1-3](). This example showcases the `design.md` format's ability to handle complex Material Design 3 (M3) color roles, precise typography scales, and component-level token referencing.

## System Architecture & Data Flow

The Atmospheric Glass example demonstrates a unidirectional data flow where the `DESIGN.md` file acts as the single source of truth. The CLI tools process this file to generate platform-specific artifacts.

### Data Flow Diagram

Title: Atmospheric Glass Token Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        ["DESIGN.md"]
    end

    subgraph "Code Entity Space (Processing)"
        ["Linter Engine"]
        ["TailwindEmitterHandler"]
        ["DtcgEmitterHandler"]
    end

    subgraph "Implementation Space (Output)"
        ["tailwind.config.js"]
        ["design_tokens.json"]
    end

    ["DESIGN.md"] -->|"Parsed by ParserHandler"| ["Linter Engine"]
    ["Linter Engine"] -->|"Maps to theme.extend"| ["TailwindEmitterHandler"]
    ["Linter Engine"] -->|"Maps to W3C DTCG"| ["DtcgEmitterHandler"]
    ["TailwindEmitterHandler"] --> ["tailwind.config.js"]
    ["DtcgEmitterHandler"] --> ["design_tokens.json"]
```
Sources: [examples/atmospheric-glass/README.md:5-12](), [examples/atmospheric-glass/DESIGN.md:1-142]()

## Design Tokens

### Dark-Mode M3 Color Palette
The system uses a comprehensive Material Design 3 color palette optimized for dark mode. The surface colors are anchored at `#0b1326` [examples/atmospheric-glass/DESIGN.md:4-5](), while the primary interaction color is pure white `#ffffff` [examples/atmospheric-glass/DESIGN.md:19]().

| Role | Hex Code | Purpose |
| :--- | :--- | :--- |
| `surface` | `#0b1326` | Main background color [examples/atmospheric-glass/DESIGN.md:4]() |
| `primary` | `#ffffff` | Primary actions and text [examples/atmospheric-glass/DESIGN.md:19]() |
| `secondary` | `#adc9eb` | Secondary accents (Rain Blue) [examples/atmospheric-glass/DESIGN.md:24]() |
| `on-surface` | `#dae2fd` | High-contrast text on surfaces [examples/atmospheric-glass/DESIGN.md:12]() |
| `outline` | `#8e9192` | Decorative borders and dividers [examples/atmospheric-glass/DESIGN.md:16]() |

Sources: [examples/atmospheric-glass/DESIGN.md:3-50](), [examples/atmospheric-glass/tailwind.config.js:20-68]()

### Inter Typography Scale
The typography is built on the **Inter** font family to provide geometric clarity against blurred backgrounds [examples/atmospheric-glass/DESIGN.md:161]().

| Level | Size | Weight | Line Height | Letter Spacing |
| :--- | :--- | :--- | :--- | :--- |
| `display-lg` | 84px | 700 | 90px | -0.04em |
| `headline-lg` | 32px | 600 | 40px | -0.02em |
| `body-md` | 16px | 400 | 24px | N/A |
| `label-sm` | 12px | 600 | 16px | 0.05em |

Sources: [examples/atmospheric-glass/DESIGN.md:51-84](), [examples/atmospheric-glass/tailwind.config.js:77-123]()

## Component Tokens

Component tokens in Atmospheric Glass demonstrate the use of **token referencing** (aliasing). Instead of hardcoding values, components point to the primitive tokens defined in the `colors`, `typography`, and `spacing` sections [examples/atmospheric-glass/DESIGN.md:98-142]().

### Token Reference Mapping

Title: Component Token Resolution
```mermaid
graph LR
    subgraph "Component Definitions"
        ["button-primary"]
        ["glass-card-standard"]
        ["input-field"]
    end

    subgraph "Primitive Tokens"
        ["{colors.primary}"]
        ["{colors.on-primary}"]
        ["{rounded.lg}"]
        ["{spacing.glass-padding}"]
        ["{typography.label-sm}"]
    end

    ["button-primary"] --> ["{colors.primary}"]
    ["button-primary"] --> ["{colors.on-primary}"]
    ["button-primary"] --> ["{typography.label-sm}"]
    ["glass-card-standard"] --> ["{colors.primary}"]
    ["glass-card-standard"] --> ["{rounded.lg}"]
    ["glass-card-standard"] --> ["{spacing.glass-padding}"]
    ["input-field"] --> ["{rounded.lg}"]
```
Sources: [examples/atmospheric-glass/DESIGN.md:99-129]()

Key component implementations include:
- **glass-card-standard**: Uses `rgba(255, 255, 255, 0.1)` for transparency and references `{rounded.lg}` for its corner radius [examples/atmospheric-glass/DESIGN.md:99-103]().
- **button-primary**: References `{colors.primary}` for background and `{typography.label-sm}` for its text style [examples/atmospheric-glass/DESIGN.md:109-115]().

## Implementation Artifacts

### Tailwind Configuration
The `tailwind.config.js` is generated by the `TailwindEmitterHandler`. It maps the `design.md` tokens into the `theme.extend` object. Note that component-level tokens are excluded from the Tailwind config as they are intended to be composed using utility classes [examples/atmospheric-glass/README.md:10]().

- **Colors**: Mapped directly to the `colors` key [examples/atmospheric-glass/tailwind.config.js:20-68]().
- **Typography**: Mapped to `fontFamily` and `fontSize` (including complex objects for line-height and letter-spacing) [examples/atmospheric-glass/tailwind.config.js:69-123]().
- **Spacing & Border Radius**: Mapped to `spacing` and `borderRadius` respectively [examples/atmospheric-glass/tailwind.config.js:124-138]().

### Design Tokens JSON (DTCG)
The `design_tokens.json` file follows the W3C Design Tokens Community Group specification. It includes the full resolved values for all tokens, including component tokens.

- **Color Encoding**: Colors are stored with both their hex value and their sRGB components [examples/atmospheric-glass/design_tokens.json:6-18]().
- **Interoperability**: This file allows the Atmospheric Glass system to be imported into design tools like Figma or transformed via Style Dictionary [examples/atmospheric-glass/README.md:11]().

Sources: [examples/atmospheric-glass/design_tokens.json:1-150](), [examples/atmospheric-glass/tailwind.config.js:1-141]()

---

# Page: Paws and Paths

# Paws and Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/paws-and-paths/DESIGN.md](examples/paws-and-paths/DESIGN.md)
- [examples/paws-and-paths/README.md](examples/paws-and-paths/README.md)
- [examples/paws-and-paths/design_tokens.json](examples/paws-and-paths/design_tokens.json)
- [examples/paws-and-paths/tailwind.config.js](examples/paws-and-paths/tailwind.config.js)
- [examples/totality-festival/tailwind.config.js](examples/totality-festival/tailwind.config.js)

</details>



Paws and Paths is a comprehensive example design system within the `design.md` repository, modeling a friendly and professional pet care platform. It demonstrates a warm Material Design 3 (M3) palette, approachable typography using **Plus Jakarta Sans**, and a "Modern Corporate" aesthetic characterized by generous whitespace and rounded shapes [examples/paws-and-paths/DESIGN.md:159-164]().

## Design Philosophy

The system is engineered to balance joyful energy with professional reliability. It utilizes tonal shifts and soft shadows instead of heavy borders to create a "best-in-class" digital environment for pet owners [examples/paws-and-paths/DESIGN.md:161-163]().

### Visual Characteristics
*   **Palette:** "Golden Retriever" orange for primary actions and "Sky Walk" blue for secondary/administrative tasks [examples/paws-and-paths/DESIGN.md:167-168]().
*   **Typography:** Plus Jakarta Sans, chosen for its rounded terminals and legibility [examples/paws-and-paths/DESIGN.md:176]().
*   **Shapes:** Significant rounding (up to `1.5rem` for extra-large elements) to reinforce the approachable brand personality [examples/paws-and-paths/DESIGN.md:100]().

---

## Technical Implementation

The example consists of three primary artifacts generated from the source `DESIGN.md` file: the specification itself, a Tailwind configuration, and a W3C-compliant tokens file [examples/paws-and-paths/README.md:5-12]().

### Data Flow and Transformation

The following diagram illustrates how the `DESIGN.md` frontmatter is processed into different engineering formats.

**Token Transformation Pipeline**
```mermaid
graph TD
  subgraph "Source Space"
    DM["examples/paws-and-paths/DESIGN.md"]
  end

  subgraph "Logic Space"
    CLI["@google/design.md CLI"]
    Parser["ParserHandler"]
    Model["ModelHandler"]
    TWEmitter["TailwindEmitterHandler"]
    DTCGEmitter["DtcgEmitterHandler"]
  end

  subgraph "Output Space"
    TW["examples/paws-and-paths/tailwind.config.js"]
    DTCG["examples/paws-and-paths/design_tokens.json"]
  end

  DM -->|Read| CLI
  CLI --> Parser
  Parser -->|ParsedDesignSystem| Model
  Model -->|DesignSystemState| TWEmitter
  Model -->|DesignSystemState| DTCGEmitter
  TWEmitter --> TW
  DTCGEmitter --> DTCG
```
**Sources:** [examples/paws-and-paths/README.md:5-12](), [examples/paws-and-paths/DESIGN.md:1-157]()

---

## Design Tokens Reference

### Colors (M3 Role Mapping)
The system defines a full suite of M3 color roles. Primary colors are centered around `#855300` (Orange) and secondary around `#0058be` (Blue) [examples/paws-and-paths/DESIGN.md:19-24]().

| Role | Hex Value | Purpose |
| :--- | :--- | :--- |
| `primary` | `#855300` | Main actions and active states |
| `secondary` | `#0058be` | Trust indicators and navigation accents |
| `surface` | `#f9f9ff` | Main background |
| `surface-container` | `#e7eefe` | Card and section backgrounds |
| `on-surface` | `#151c27` | Primary text (Deep Charcoal) |

**Sources:** [examples/paws-and-paths/DESIGN.md:3-50](), [examples/paws-and-paths/DESIGN.md:165-172]()

### Typography
Typography is standardized on **Plus Jakarta Sans** across all scales [examples/paws-and-paths/DESIGN.md:51-94]().

| Level | Size | Weight | Line Height |
| :--- | :--- | :--- | :--- |
| `display` | `44px` | `800` | `52px` |
| `headline-lg` | `32px` | `700` | `40px` |
| `title-lg` | `20px` | `600` | `28px` |
| `body-md` | `16px` | `400` | `24px` |
| `label-sm` | `12px` | `500` | `16px` |

**Sources:** [examples/paws-and-paths/DESIGN.md:52-94](), [examples/paws-and-paths/tailwind.config.js:79-139]()

---

## Component Tokens and Resolution

Paws and Paths demonstrates the `design.md` reference syntax `{path.to.token}` to create semantic component tokens. This allows components to stay in sync with global theme changes automatically.

**Component to Primitive Mapping**
```mermaid
graph LR
  subgraph "Component Tokens"
    BP["button-primary"]
    CP["card-profile"]
    BS["badge-status"]
  end

  subgraph "Global Primitives"
    C_PRI["colors.primary"]
    C_SURF["colors.surface-container-lowest"]
    C_TERT["colors.tertiary-container"]
    R_LG["rounded.lg"]
    R_XL["rounded.xl"]
  end

  BP -->|backgroundColor| C_PRI
  BP -->|rounded| R_LG
  CP -->|backgroundColor| C_SURF
  CP -->|rounded| R_XL
  BS -->|backgroundColor| C_TERT
```

**Implementation Detail:**
The `button-primary` component token is defined using multiple references:
*   `backgroundColor`: `{colors.primary}` [examples/paws-and-paths/DESIGN.md:113]()
*   `rounded`: `{rounded.lg}` (which resolves to `1rem`) [examples/paws-and-paths/DESIGN.md:116]()
*   `padding`: `{spacing.md}` (which resolves to `24px`) [examples/paws-and-paths/DESIGN.md:117]()

**Sources:** [examples/paws-and-paths/DESIGN.md:111-157](), [examples/paws-and-paths/DESIGN.md:99-106]()

---

## Tailwind Configuration

The `tailwind.config.js` file is a direct consumer of the `DESIGN.md` tokens. It maps the custom token names into the Tailwind `theme.extend` object.

*   **Border Radius:** Maps `rounded` tokens to `borderRadius`, including a `DEFAULT` key of `0.5rem` [examples/paws-and-paths/tailwind.config.js:140-147]().
*   **Spacing:** Defines a semantic scale (xs, sm, md, lg, xl) based on an 8px base [examples/paws-and-paths/tailwind.config.js:148-157]().
*   **Font Families:** Consolidates all typography levels under the "Plus Jakarta Sans" family [examples/paws-and-paths/tailwind.config.js:69-78]().

**Sources:** [examples/paws-and-paths/tailwind.config.js:16-160]()

---

# Page: Totality Festival

# Totality Festival

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/paws-and-paths/tailwind.config.js](examples/paws-and-paths/tailwind.config.js)
- [examples/totality-festival/DESIGN.md](examples/totality-festival/DESIGN.md)
- [examples/totality-festival/README.md](examples/totality-festival/README.md)
- [examples/totality-festival/design_tokens.json](examples/totality-festival/design_tokens.json)
- [examples/totality-festival/tailwind.config.js](examples/totality-festival/tailwind.config.js)

</details>



The Totality Festival example demonstrates a high-contrast, immersive design system tailored for a "Cosmic Premium" aesthetic. It captures the visceral tension of a solar eclipse by combining deep-space dark modes with high-energy accents. This example serves as a reference for implementing complex component tokens, unit-based spacing, and dual-font typography scales within the `DESIGN.md` framework.

### System Overview

The design system is defined primarily in `examples/totality-festival/DESIGN.md`, which contains both the machine-readable YAML tokens and the human-readable design guidance. The system is exported into two primary formats for developer consumption: a Tailwind CSS configuration and a W3C-compliant Design Tokens Community Group (DTCG) JSON file.

| Artifact | File Path | Role |
| :--- | :--- | :--- |
| **Source** | [examples/totality-festival/DESIGN.md]() | Single source of truth (Tokens + Docs) |
| **Tailwind Config** | [examples/totality-festival/tailwind.config.js]() | Utility-first primitive mapping |
| **DTCG Tokens** | [examples/totality-festival/design_tokens.json]() | Interoperable JSON for Figma/Style Dictionary |

**Sources:** [examples/totality-festival/README.md:1-12]()

---

### Visual Identity & Color Palette

The color strategy, termed "Cosmic Premium," utilizes a near-black obsidian foundation to allow vibrant primary and secondary accents to pop.

*   **Primary (`#fff6df`):** Represents the solar corona; used for critical CTAs [examples/totality-festival/DESIGN.md:19,158]().
*   **Secondary (`#bdf4ff`):** Represents atmospheric glow; used for interactive states [examples/totality-festival/DESIGN.md:24,159]().
*   **Surface Foundation:** Uses a dark palette starting at `surface` (`#121318`) up to `surface-container-highest` (`#34343a`) [examples/totality-festival/DESIGN.md:4-11]().

#### Data Flow: Color Tokens to Tailwind
The following diagram illustrates how the `colors` defined in the `DESIGN.md` frontmatter are mapped into the `tailwind.config.js` `theme.extend.colors` object.

**Color Token Mapping**
```mermaid
graph TD
  subgraph "DESIGN.md [examples/totality-festival/DESIGN.md]"
    A["colors.primary: #fff6df"]
    B["colors.surface: #121318"]
    C["colors.secondary: #bdf4ff"]
  end

  subgraph "TailwindEmitterHandler"
    D["Map Hex to Theme Key"]
  end

  subgraph "tailwind.config.js [examples/totality-festival/tailwind.config.js]"
    E["theme.extend.colors.primary"]
    F["theme.extend.colors.surface"]
    G["theme.extend.colors.secondary"]
  end

  A --> D
  B --> D
  C --> D
  D --> E
  D --> F
  D --> G
```
**Sources:** [examples/totality-festival/DESIGN.md:3-50](), [examples/totality-festival/tailwind.config.js:20-68]()

---

### Typography

Totality Festival employs a dual-font strategy:
1.  **Space Grotesk:** A geometric sans-serif used for headers and labels to provide a futuristic, astronomical tone [examples/totality-festival/DESIGN.md:169]().
2.  **Inter:** A highly legible sans-serif used for body text and long-form content [examples/totality-festival/DESIGN.md:170]().

The typography scale includes specific properties like `letterSpacing` and `lineHeight` to maintain a "locked" and monumental feel for large headings.

| Token | Font Family | Size | Weight | Letter Spacing |
| :--- | :--- | :--- | :--- | :--- |
| `headline-xl` | Space Grotesk | 72px | 700 | -0.04em |
| `body-lg` | Inter | 18px | 400 | 0em |
| `label-md` | Space Grotesk | 14px | 500 | 0.1em |

**Sources:** [examples/totality-festival/DESIGN.md:51-87](), [examples/totality-festival/tailwind.config.js:69-126]()

---

### Spacing and Layout

The system uses a 12-column grid anchored by an 8px base unit. Unlike systems that use relative scales (sm, md, lg), Totality Festival defines specific layout dimensions:

*   **`unit`**: 8px (Base spacing increment) [examples/totality-festival/DESIGN.md:96]().
*   **`gutter`**: 24px (Column separation) [examples/totality-festival/DESIGN.md:98]().
*   **`margin-desktop`**: 64px (Outer page padding) [examples/totality-festival/DESIGN.md:100]().

In the Tailwind configuration, these are mapped to the `spacing` key, allowing developers to use classes like `p-unit` or `m-margin-desktop` [examples/totality-festival/tailwind.config.js:135-141]().

---

### Component Tokens and Resolution

The `components` section in `DESIGN.md` demonstrates advanced token referencing. Components do not just use raw values; they reference colors, typography, and rounded tokens defined earlier in the document.

#### Implementation Example: Primary Button
The `button-primary` component aggregates multiple tokens:
*   `backgroundColor`: References `{colors.primary}` [examples/totality-festival/DESIGN.md:103]().
*   `typography`: References `{typography.label-md}` [examples/totality-festival/DESIGN.md:105]().
*   `rounded`: References `{rounded.lg}` [examples/totality-festival/DESIGN.md:106]().

#### Data Flow: Token Resolution
The `ModelHandler` in the linter resolves these bracketed strings into concrete values before they are exported to `design_tokens.json`.

**Component Resolution Logic**
```mermaid
graph LR
  subgraph "Input: DESIGN.md [examples/totality-festival/DESIGN.md]"
    Comp["components.button-primary"]
    Ref["{colors.primary}"]
  end

  subgraph "ModelHandler (Pre-evaluation)"
    Resolve["resolveTokenReference()"]
    State["DesignSystemState"]
  end

  subgraph "Output: design_tokens.json [examples/totality-festival/design_tokens.json]"
    Val["$value: #fff6df"]
  end

  Comp --> Resolve
  Ref --> Resolve
  Resolve --> State
  State --> Val
```

**Sources:** [examples/totality-festival/DESIGN.md:101-146](), [examples/totality-festival/design_tokens.json:1-17]() (for general structure reference).

---

### Export Formats

#### 1. Tailwind Configuration
The `tailwind.config.js` is generated using the `export --format tailwind` command. It flattens the `DESIGN.md` hierarchy into a structure Tailwind understands. Notably, component tokens are excluded from the Tailwind export, as Tailwind favors utility-first primitive composition over pre-defined component classes [examples/totality-festival/README.md:10]().

#### 2. DTCG JSON
The `design_tokens.json` file follows the W3C DTCG specification. It includes:
*   **Metadata:** `$type` and `$value` for every token [examples/totality-festival/design_tokens.json:3-4]().
*   **Color Space:** Explicit `srgb` components and `hex` values [examples/totality-festival/design_tokens.json:10-16]().
*   **Typography Objects:** Full objects containing `fontFamily`, `fontWeight`, etc.

**Sources:** [examples/totality-festival/design_tokens.json:1-102](), [examples/totality-festival/tailwind.config.js:1-144]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/linter/dtcg/conformance.test.ts](packages/cli/src/linter/dtcg/conformance.test.ts)
- [packages/cli/src/linter/fixture.test.ts](packages/cli/src/linter/fixture.test.ts)
- [packages/cli/src/linter/index.test.ts](packages/cli/src/linter/index.test.ts)

</details>



This page provides an overview of the quality assurance strategy for the `design.md` project. The codebase employs a multi-layered testing approach, ranging from granular unit tests for internal handlers to high-level smoke tests that verify the integrity of the published NPM package. All tests are executed via a unified CI pipeline powered by GitHub Actions and the Bun runtime.

## Test Strategy Overview

The testing architecture is designed to ensure that the linter correctly parses the `DESIGN.md` format, resolves design tokens accurately, and generates valid output for downstream consumers like Tailwind CSS.

| Test Level | Scope | Tools |
| :--- | :--- | :--- |
| **Unit Tests** | Individual modules (Parser, Model, Rules, Emitters) | `bun:test` |
| **Integration Tests** | Full pipeline execution using real-world Markdown fixtures | `bun:test` |
| **CLI Smoke Tests** | Verification of the compiled binary and `dist` output | `node`, `npm pack` |
| **CI Pipeline** | Automated execution on every push and PR | GitHub Actions |

Sources: [.github/workflows/test.yml:15-21](), [packages/cli/src/linter/index.test.ts:18-132]()

## Test Runner & Framework

The project uses the **Bun test runner** (`bun test`) for its speed and native support for TypeScript and ESM [packages/cli/package.json:46](). Tests are co-located with the source code, typically using the `.test.ts` suffix.

### Integration Pipeline
The primary integration test is found in `packages/cli/src/linter/index.test.ts`. It exercises the `lint()` function, which orchestrates the entire lifecycle:
1.  **Parsing**: Extracting YAML from frontmatter or code blocks [packages/cli/src/linter/index.test.ts:83-100]().
2.  **Resolution**: Mapping raw YAML to a `DesignSystemState` with resolved token references [packages/cli/src/linter/index.test.ts:102-113]().
3.  **Validation**: Running the rule engine to identify errors like broken references or invalid colors [packages/cli/src/linter/index.test.ts:115-131](). It also validates new rules like `unknown-key` using Levenshtein distance [packages/cli/src/linter/index.test.ts:133-148]().
4.  **Emission**: Verifying the generated Tailwind configuration [packages/cli/src/linter/index.test.ts:72-80]().

### Emitter Conformance
The project includes specialized tests to ensure generated outputs conform to external standards. For example, `packages/cli/src/linter/dtcg/conformance.test.ts` contains a suite (currently skipped due to upstream dependency issues) that verifies if the `DtcgEmitterHandler` output can be parsed by the Terrazzo CLI [packages/cli/src/linter/dtcg/conformance.test.ts:23-53]().

Sources: [packages/cli/src/linter/index.test.ts:18-166](), [packages/cli/src/linter/dtcg/conformance.test.ts:23-53]()

## Test Fixtures

Integration tests rely on a suite of "fixtures"—canonical and edge-case `DESIGN.md` files—to ensure consistent behavior across different design system structures. These fixtures are stored in `packages/cli/src/linter/fixtures/`.

The `fixture.test.ts` file specifically validates the linter against `DESIGN-test.md`, checking for:
*   Correct parsing of complex typography scales (e.g., `display-lg` with `px` units and numeric `fontWeight`) [packages/cli/src/linter/fixture.test.ts:39-50]().
*   Resolution of color roles like `surface` [packages/cli/src/linter/fixture.test.ts:33-37]().
*   Absence of false-positive errors for valid units like `em` [packages/cli/src/linter/fixture.test.ts:52-56]().

For a detailed catalog of available fixtures and the scenarios they cover, see **[Test Fixtures](#8.1)**.

Sources: [packages/cli/src/linter/fixture.test.ts:20-61]()

## CI Pipeline & Smoke Testing

The GitHub Actions workflow ensures that the codebase remains stable and that the distribution package is functional across environments.

### The `test.yml` Workflow
The workflow performs the following sequence:
1.  **Environment Setup**: Installs Bun (version 1.3.9) and project dependencies [.github/workflows/test.yml:29-34]().
2.  **Lint & Test**: Runs `bun run lint` (TSC check) and `bun run test` [.github/workflows/test.yml:36-40]().
3.  **Build**: Compiles the CLI to the `dist/` directory using the `build` script [.github/workflows/test.yml:42-43]().
4.  **Smoke Tests**:
    *   **Node.js Check**: Verifies the compiled `dist/index.js` can lint a real example using standard Node.js [.github/workflows/test.yml:45-46]().
    *   **Tarball Check**: Simulates an NPM installation. It runs `npm pack`, installs the resulting `.tgz` in a temporary directory, and verifies both the `design.md` binary and the programmatic `@google/design.md/linter` export [.github/workflows/test.yml:48-57]().
    *   **Windows Registry Smoke**: A separate job verifies that the `@latest` version of the package can be installed and run on `windows-latest` using standard Node.js [.github/workflows/test.yml:59-76]().

### Package Verification
The `check-package.ts` script (invoked via `bun run check-package`) is used to audit the package structure before publication [packages/cli/package.json:49](). It verifies that the `exports` map for `@google/design.md` and `@google/design.md/linter` correctly points to the built artifacts [packages/cli/package.json:29-38]().

For details on the specific CI steps and environment variables, see **[CI Pipeline](#8.2)**.

Sources: [.github/workflows/test.yml:23-76](), [packages/cli/package.json:29-50]()

## System Testing Map

The following diagrams illustrate how testing entities relate to the codebase structure.

### Integration Test Flow
This diagram shows how the `lint()` function bridges the gap between raw Markdown and the internal state used for assertions.

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        MD["DESIGN.md Fixture"]
    end

    subgraph "Code Entity Space (packages/cli/src/linter/)"
        LT["lint() function"]
        PH["ParserHandler"]
        MH["ModelHandler"]
        RR["RuleRunner"]
        DS["DesignSystemState"]
    end

    MD -->|content string| LT
    LT --> PH
    PH -->|ParsedDesignSystem| MH
    MH -->|DesignSystemState| RR
    RR -->|Findings| LT
    MH --> DS
    
    subgraph "Test Assertions (fixture.test.ts)"
        A1["expect(DS.colors.get('surface'))"]
        A2["expect(DS.typography.get('display-lg'))"]
    end

    DS --> A1
    DS --> A2
```
Sources: [packages/cli/src/linter/fixture.test.ts:21-50](), [packages/cli/src/linter/index.test.ts:58-81]()

### CI Smoke Test Pipeline
This diagram maps the CI workflow steps to the physical files and artifacts they validate.

```mermaid
graph LR
    subgraph "Source"
        SRC["packages/cli/src/"]
    end

    subgraph "Build Artifacts"
        DIST["packages/cli/dist/index.js"]
        TGZ["google-design.md-x.y.z.tgz"]
    end

    subgraph "Verification Commands"
        NODE["node index.js lint"]
        NPX["npx design.md lint"]
        API["import('@google/design.md/linter')"]
    end

    SRC -->|"bun run build"| DIST
    DIST -->|"npm pack"| TGZ
    DIST --> NODE
    TGZ --> NPX
    TGZ --> API
```
Sources: [.github/workflows/test.yml:39-57](), [packages/cli/package.json:25-38]()

---

# Page: Test Fixtures

# Test Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/fixtures/ALPINE_OBSERVATORY.md](packages/cli/src/linter/fixtures/ALPINE_OBSERVATORY.md)
- [packages/cli/src/linter/fixtures/CARTOGRAPHERS_ATLAS.md](packages/cli/src/linter/fixtures/CARTOGRAPHERS_ATLAS.md)
- [packages/cli/src/linter/fixtures/DESIGN-test.md](packages/cli/src/linter/fixtures/DESIGN-test.md)
- [packages/cli/src/linter/fixtures/HERITAGE.md](packages/cli/src/linter/fixtures/HERITAGE.md)
- [packages/cli/src/linter/fixtures/MERIDIAN.md](packages/cli/src/linter/fixtures/MERIDIAN.md)
- [packages/cli/src/linter/fixtures/NEO_ESOTERIC_MONUMENT.md](packages/cli/src/linter/fixtures/NEO_ESOTERIC_MONUMENT.md)
- [packages/cli/src/linter/fixtures/NO_FRONTMATTER.md](packages/cli/src/linter/fixtures/NO_FRONTMATTER.md)
- [packages/cli/src/linter/fixtures/OUT_OF_ORDER.md](packages/cli/src/linter/fixtures/OUT_OF_ORDER.md)
- [packages/cli/src/linter/fixtures/TRACKS_OF_DC.md](packages/cli/src/linter/fixtures/TRACKS_OF_DC.md)

</details>



Test fixtures in the `design.md` project are canonical examples of `.md` files used to exercise the linter, parser, and model resolution logic. These files reside in the `packages/cli/src/linter/fixtures/` directory and represent a diverse range of design system scenarios, from valid high-complexity systems to intentionally malformed documents.

The primary integration test suite, `fixture.test.ts`, loads these files to verify that the `lint()` function correctly populates the `DesignSystemState` and identifies the expected number of findings [packages/cli/src/linter/fixture.test.ts:20-61]().

### Data Flow: Fixture to Result

The following diagram illustrates how a fixture file is processed through the system during an integration test.

**Fixture Processing Pipeline**

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["Fixture File (.md)"] --> B["YAML Frontmatter"]
        A --> C["Markdown Prose (H2 Sections)"]
    end

    subgraph "Code Entity Space"
        B --> D["ParserHandler"]
        C --> D
        D --> E["ParsedDesignSystem"]
        E --> F["ModelHandler"]
        F --> G["DesignSystemState"]
        G --> H["RuleRunner"]
        H --> I["LintReport"]
    end

    style A stroke-dasharray: 5 5
    style I stroke-width: 4px
```
Sources: [packages/cli/src/linter/fixture.test.ts:23-26](), [packages/cli/src/linter/index.ts:1-50]()

---

### Catalog of Fixtures

#### 1. DESIGN-test.md
The primary "Goldilocks" fixture used for general functional testing. It defines a complete system for "Pacific Mint Dental" [packages/cli/src/linter/fixtures/DESIGN-test.md:2]().
*   **Scenario:** Exercises standard token resolution for colors, typography, and spacing [packages/cli/src/linter/fixture.test.ts:29-51]().
*   **Key Features:** Includes a full M3-style color palette, multiple font families (Manrope, Inter), and a `rounded` scale [packages/cli/src/linter/fixtures/DESIGN-test.md:3-103]().

#### 2. ALPINE_OBSERVATORY.md
A high-complexity dark mode system themed around "Scientific Alpinism" [packages/cli/src/linter/fixtures/ALPINE_OBSERVATORY.md:2-91]().
*   **Scenario:** Tests the system's ability to handle specific font families (Marcellus, Newsreader, IBM Plex Mono) and strict 0px border radius requirements [packages/cli/src/linter/fixtures/ALPINE_OBSERVATORY.md:52-81,123]().
*   **Key Features:** Heavy use of `letterSpacing` in `em` units and a rigid 1rem panel gap [packages/cli/src/linter/fixtures/ALPINE_OBSERVATORY.md:57,83]().

#### 3. CARTOGRAPHERS_ATLAS.md & MERIDIAN.md
These fixtures represent editorial, minimalist systems for long-form storytelling [packages/cli/src/linter/fixtures/CARTOGRAPHERS_ATLAS.md:2-105]().
*   **Scenario:** Exercises large-scale typography (84px hero displays) and deep tonal layering without shadows [packages/cli/src/linter/fixtures/CARTOGRAPHERS_ATLAS.md:54,132]().
*   **Key Features:** Focuses on high-contrast serif pairings (Newsreader) and all-caps labels (Work Sans) [packages/cli/src/linter/fixtures/CARTOGRAPHERS_ATLAS.md:53,83]().

#### 4. HERITAGE.md
A system built for athletic heritage brands [packages/cli/src/linter/fixtures/HERITAGE.md:110]().
*   **Scenario:** Tests "Color Stacking" logic and the use of technical fonts (Space Grotesk) for numerical data [packages/cli/src/linter/fixtures/HERITAGE.md:80,140]().
*   **Key Features:** Uses "Boston Clay" as a singular interactive accent color [packages/cli/src/linter/fixtures/HERITAGE.md:120]().

#### 5. NEO_ESOTERIC_MONUMENT.md
An experimental "ancient monumentalism" aesthetic [packages/cli/src/linter/fixtures/NEO_ESOTERIC_MONUMENT.md:91]().
*   **Scenario:** Tests the handling of physical metaphors like "Etch" depth and "Inlay" active states using 1px offsets instead of shadows [packages/cli/src/linter/fixtures/NEO_ESOTERIC_MONUMENT.md:115-120]().

#### 6. TRACKS_OF_DC.md
A "Brutalist-Minimalism" system for an editorial publication [packages/cli/src/linter/fixtures/TRACKS_OF_DC.md:94]().
*   **Scenario:** Exercises asymmetrical split-grid layouts (3/5 vs 2/5 ratios) and strict 0px radius enforcement [packages/cli/src/linter/fixtures/TRACKS_OF_DC.md:113,126]().

#### 7. Error & Edge Case Fixtures
*   **NO_FRONTMATTER.md:** A document containing only Markdown prose without the required YAML block [packages/cli/src/linter/fixtures/NO_FRONTMATTER.md:1-40](). Used to verify parser resilience and the `missing-sections` rule.
*   **OUT_OF_ORDER.md:** A document where the `## Overview` section appears after `## Colors`, and the YAML is inside a fenced code block rather than frontmatter [packages/cli/src/linter/fixtures/OUT_OF_ORDER.md:1-11](). Used to test the `section-order` rule and the `fixSectionOrder` utility.

---

### Implementation Details

The fixtures are utilized by the `lint()` function which orchestrates the `ParserHandler` and `ModelHandler`.

**Token Resolution Mapping**

```mermaid
classDiagram
    class FixtureFile {
        +String frontmatter
        +String markdown
    }
    class ParsedDesignSystem {
        +Map colors
        +Map typography
        +List sections
    }
    class DesignSystemState {
        +String name
        +Map ResolvedColors
        +Map ResolvedTypography
    }
    FixtureFile --|> ParsedDesignSystem : "Parsed by ParserHandler"
    ParsedDesignSystem --|> DesignSystemState : "Resolved by ModelHandler"
```
Sources: [packages/cli/src/linter/fixture.test.ts:26-31](), [packages/cli/src/linter/index.ts:25-45]()

### Fixture Usage in Tests

The `fixture.test.ts` file performs deep assertions on the resolved state of `DESIGN-test.md`.

| Token Category | Target Key | Expected Value | Source File |
| :--- | :--- | :--- | :--- |
| **Color** | `surface` | `#f9f9ff` | [packages/cli/src/linter/fixture.test.ts:36]() |
| **Typography** | `display-lg` font | `Manrope` | [packages/cli/src/linter/fixture.test.ts:41]() |
| **Typography** | `display-lg` size | `48px` | [packages/cli/src/linter/fixture.test.ts:42-43]() |
| **Typography** | `display-lg` weight| `700` (number) | [packages/cli/src/linter/fixture.test.ts:46]() |
| **Rounded** | `md` | `0.75rem` | [packages/cli/src/linter/fixtures/DESIGN-test.md:93]() |

Sources: [packages/cli/src/linter/fixture.test.ts:21-60](), [packages/cli/src/linter/fixtures/DESIGN-test.md:1-103]()

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-package.ts](packages/cli/scripts/check-package.ts)
- [packages/cli/src/commands/spec.ts](packages/cli/src/commands/spec.ts)
- [packages/cli/src/linter/dtcg/handler.test.ts](packages/cli/src/linter/dtcg/handler.test.ts)

</details>



The `design.md` project utilizes a robust CI pipeline powered by GitHub Actions to ensure code quality, build stability, and package integrity. The pipeline validates the monorepo across multiple environments, ranging from unit tests in the development environment to smoke tests in a clean, production-like consumer environment.

## Pipeline Architecture

The CI workflow is defined in [.github/workflows/test.yml:1-78](). It triggers on every push to any branch and on all pull requests [.github/workflows/test.yml:17-20](). The pipeline uses **Bun** as the primary runtime for installation and testing, while also utilizing **Node.js** for final package verification to ensure cross-runtime compatibility.

### Workflow Stages

The following diagram illustrates the data flow and execution stages within the CI pipeline:

**CI Execution Flow**
```mermaid
graph TD
    subgraph "Environment Setup"
        A["actions/checkout@v6"] --> B["oven-sh/setup-bun@v2"]
        B --> C["bun install"]
    end

    subgraph "Validation Phase"
        C --> D["bun run lint"]
        D --> E["bun run test"]
        E --> F["bun run build"]
    end

    subgraph "Smoke Test Phase"
        F --> G["Node.js Smoke Test"]
        G --> H["Tarball Smoke Test"]
        H --> I["npm-registry-smoke-windows"]
    end
```
Sources: [.github/workflows/test.yml:23-78]()

---

## Dependency Management and Testing

The pipeline leverages Bun's high-performance package manager and test runner.

### 1. Installation
The workflow uses `oven-sh/setup-bun@v2` with version `1.3.9` to match the root `package.json` [.github/workflows/test.yml:29-31](). Dependencies are installed via `bun install` [.github/workflows/test.yml:34]().

### 2. Linting and Test Execution
*   **Linting:** The pipeline runs `bun run lint` [.github/workflows/test.yml:37](), which triggers `tsc --noEmit` to verify type safety across the monorepo [packages/cli/package.json:47]().
*   **Test Execution:** The `bun run test` command [.github/workflows/test.yml:40]() executes the test suite. This includes unit tests for emitters like `DtcgEmitterHandler` [packages/cli/src/linter/dtcg/handler.test.ts:39-191]() and integration tests against design system fixtures.

### 3. CLI Build
The CLI is compiled using `bun build` targeting Node.js [.github/workflows/test.yml:43](). The build process transpiles `src/index.ts` and `src/linter/index.ts` to the `dist/` directory and copies necessary assets like `spec-config.yaml` and `spec.md` [packages/cli/package.json:44]().

Sources: [.github/workflows/test.yml:26-43](), [packages/cli/package.json:43-50](), [packages/cli/src/linter/dtcg/handler.test.ts:1-191]()

---

## Smoke Testing Strategy

The pipeline performs three distinct smoke tests to verify that the CLI and the programmatic API function correctly across different runtimes and OS environments.

### Node.js Smoke Test
The first smoke test executes the freshly built CLI directly using the Node.js runtime [.github/workflows/test.yml:45-46](). This verifies that the transpiled JavaScript in `packages/cli/dist/index.js` is compatible with Node.js and can successfully execute the `lint` command on the Atmospheric Glass example.

### Tarball Smoke Test
This step simulates a user installing the package from a local archive [.github/workflows/test.yml:48-57]():
1.  **Packaging:** Runs `npm pack` in `packages/cli` [.github/workflows/test.yml:50]().
2.  **Isolation:** Creates a temporary directory `/tmp/designmd-smoke` and initializes a new project [.github/workflows/test.yml:51-52]().
3.  **Installation:** Installs the generated `.tgz` tarball [.github/workflows/test.yml:53]().
4.  **Verification:** Validates the binary via `npx design.md lint` [.github/workflows/test.yml:55]() and verifies the programmatic API by importing `@google/design.md/linter` [.github/workflows/test.yml:57]().

### Windows Registry Smoke Test
A specialized job `npm-registry-smoke-windows` runs on `windows-latest` [.github/workflows/test.yml:59-60](). It installs the `@latest` version of the package from the public registry to ensure that the Windows-friendly alias `designmd` (required due to `.md` file association collisions) works correctly on PowerShell/CMD [.github/workflows/test.yml:67-76]().

**Smoke Test Entity Mapping**
```mermaid
graph LR
    subgraph "Build Artifacts"
        DIST_INDEX["packages/cli/dist/index.js"]
        TARBALL["google-design.md-*.tgz"]
    end

    subgraph "Verification Commands"
        NODE_EXEC["node packages/cli/dist/index.js lint"]
        NPX_EXEC["npx design.md lint"]
        API_IMPORT["import('@google/design.md/linter')"]
        WIN_ALIAS["node node_modules/@google/design.md/dist/index.js spec"]
    end

    DIST_INDEX --> NODE_EXEC
    TARBALL --> NPX_EXEC
    TARBALL --> API_IMPORT
    TARBALL --> WIN_ALIAS
```
Sources: [.github/workflows/test.yml:45-76](), [packages/cli/scripts/check-package.ts:112-124]()

---

## Package Integrity Checks

The repository includes a specialized script `packages/cli/scripts/check-package.ts` for deep inspection of the package structure before publication [packages/cli/scripts/check-package.ts:17-23]().

### Verification Phases
The script runs 17 checks across 4 phases:

| Phase | Description | Key Checks |
| :--- | :--- | :--- |
| **1a: Configuration** | Validates `package.json` | Checks for `files`, `exports`, `main`, `types`, and the Windows-friendly `designmd` bin alias [packages/cli/scripts/check-package.ts:80-124](). |
| **1b: Paths** | Path resolution | Ensures `exports["."].import` and `types` resolve to actual files [packages/cli/scripts/check-package.ts:126-148](). |
| **2: Clean Build** | Build hygiene | Verifies `dist/` is cleaned and contains no `.test.*` or `fixtures` files [packages/cli/scripts/check-package.ts:152-183](). |
| **3: Pack Audit** | Tarball inspection | Uses `npm pack --dry-run` to ensure only intended files are included in the final package [packages/cli/scripts/check-package.ts:187-205](). |

**Check Package Logic**
```mermaid
graph TD
    subgraph "check-package.ts"
        P1["phase1_config()"] --> P1B["phase1_paths()"]
        P1B --> P2["phase2()"]
        P2 --> P3["phase3()"]
    end

    subgraph "Entities Validated"
        PKG_JSON["package.json"]
        DIST_DIR["dist/"]
        BIN_ALIAS["bin: designmd"]
    end

    P1 -.-> PKG_JSON
    P1 -.-> BIN_ALIAS
    P1B -.-> DIST_DIR
    P2 -.-> DIST_DIR
```
Sources: [packages/cli/scripts/check-package.ts:80-205](), [packages/cli/package.json:25-28]()

---

# Page: Agent Skills

# Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/agent-dx-cli-scale/SKILL.md](.agents/skills/agent-dx-cli-scale/SKILL.md)
- [.agents/skills/ink/SKILL.md](.agents/skills/ink/SKILL.md)
- [.agents/skills/tdd/SKILL.md](.agents/skills/tdd/SKILL.md)
- [.agents/skills/typed-service-contracts/SKILL.md](.agents/skills/typed-service-contracts/SKILL.md)

</details>



The `.agents/skills` directory contains reusable skill files that define the operational standards, architectural patterns, and specialized rendering capabilities for AI agents working within the `design.md` codebase. These skills ensure that both human contributors and AI agents maintain high-quality, verifiable code through disciplined workflows and standardized interfaces.

The project uses a `skills-lock.json` file to manage external skill dependencies from GitHub sources [skills-lock.json:1-21]().

## Agent DX CLI Scale

The **Agent DX CLI Scale** is a 7-axis scoring rubric used to evaluate how well a CLI is designed for AI agents. Unlike Human DX, which optimizes for discoverability, Agent DX optimizes for predictability and defense-in-depth [.agents/skills/agent-dx-cli-scale/SKILL.md:6-12]().

The CLI in this repository is designed to score highly on this scale by providing:
*   **Machine-Readable Output**: Consistent JSON output for all commands and errors [.agents/skills/agent-dx-cli-scale/SKILL.md:18-28]().
*   **Raw Payload Input**: Support for stdin and structured JSON input [.agents/skills/agent-dx-cli-scale/SKILL.md:29-39]().
*   **Input Hardening**: Defenses against hallucination patterns like path traversals [.agents/skills/agent-dx-cli-scale/SKILL.md:62-72]().

For a full reference of the 7-axis rubric and the `design.md` evaluation, see [Agent DX CLI Scale](#9.1).

**Sources:** [.agents/skills/agent-dx-cli-scale/SKILL.md:6-72](), [skills-lock.json:4-8]()

## Development Skills

The codebase mandates two primary development skills to ensure reliability and type safety.

### TDD Red-Green-Refactor
This skill enforces a disciplined workflow for all feature development and bug fixes [.agents/skills/tdd/SKILL.md:1-7]().
1.  **Red**: Write one failing test to establish the need for logic [.agents/skills/tdd/SKILL.md:15-20]().
2.  **Green**: Write the minimal code necessary to pass the test [.agents/skills/tdd/SKILL.md:21-26]().
3.  **Refactor**: Clean up the implementation while maintaining a passing state [.agents/skills/tdd/SKILL.md:27-31]().

### Typed Service Contracts
The "Spec and Handler" pattern is used to build robust TypeScript services. It treats application logic as a **Vertical Slice Architecture** [.agents/skills/typed-service-contracts/SKILL.md:6-9]().
*   **`spec.ts`**: Defines the contract using Zod schemas for Input, Output, and Error types [.agents/skills/typed-service-contracts/SKILL.md:19-25]().
*   **`handler.ts`**: Implements the logic. Handlers are "impure" classes that manage side effects but **never throw exceptions**, instead returning a Result union [.agents/skills/typed-service-contracts/SKILL.md:27-32]().

For details on these workflows, see [Development Skills (TDD & Typed Contracts)](#9.2).

**Sources:** [.agents/skills/tdd/SKILL.md:1-31](), [.agents/skills/typed-service-contracts/SKILL.md:6-32]()

## Ink Rendering Skill

The `ink` skill provides a terminal renderer for `json-render`. It allows agents to convert JSON specifications into interactive terminal UIs [.agents/skills/ink/SKILL.md:1-8]().

### UI Component Mapping
The following diagram bridges the Natural Language UI concepts to the specific `Ink` code entities used for rendering.

**Ink UI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Layout Container"]
        B["Text Output"]
        C["User Input"]
        D["Data Display"]
    end

    subgraph "Code Entity Space (Ink)"
        A --> E["Box"]
        B --> F["Text"]
        B --> G["Heading"]
        C --> H["TextInput"]
        C --> I["Select"]
        D --> J["Table"]
        D --> K["BarChart"]
    end

    E["Box"] --- L[".agents/skills/ink/SKILL.md:82"]
    F["Text"] --- M[".agents/skills/ink/SKILL.md:83"]
    H["TextInput"] --- N[".agents/skills/ink/SKILL.md:105"]
    J["Table"] --- O[".agents/skills/ink/SKILL.md:95"]
```

### Spec Structure and Binding
Ink uses a flat element map where components are linked via a `root` key [.agents/skills/ink/SKILL.md:52-77](). It supports dynamic data binding using special keys like `"$state"` and `"$bindState"` [.agents/skills/ink/SKILL.md:115-127]().

**State Binding Flow**
```mermaid
sequenceDiagram
    participant S as "StateStore"
    participant R as "Renderer"
    participant C as "Component (e.g. TextInput)"

    Note over R, C: "Render with $bindState"
    R->>C: "Pass resolved value from JSON Pointer"
    C->>C: "User edits value"
    C->>R: "emit('change', newValue)"
    R->>S: "Action: setState(path, newValue)"
```

**Service Contract Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Input Data"]
        Logic["Business Logic"]
        Failure["Error Handling"]
    end

    subgraph "Code Entity Space (Service Contract)"
        Input --> InputSchema["MyTaskInputSchema"]
        Logic --> HandlerClass["MyTaskHandler"]
        Failure --> ErrorSchema["MyTaskErrorCode"]
    end

    InputSchema --- S1[".agents/skills/typed-service-contracts/SKILL.md:50"]
    HandlerClass --- S2[".agents/skills/typed-service-contracts/SKILL.md:98"]
    ErrorSchema --- S3[".agents/skills/typed-service-contracts/SKILL.md:57"]
```

**Sources:** [.agents/skills/ink/SKILL.md:52-127](), [.agents/skills/typed-service-contracts/SKILL.md:50-98](), [skills-lock.json:9-13]()

---

# Page: Agent DX CLI Scale

# Agent DX CLI Scale

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/agent-dx-cli-scale/SKILL.md](.agents/skills/agent-dx-cli-scale/SKILL.md)
- [.agents/skills/ink/SKILL.md](.agents/skills/ink/SKILL.md)
- [.agents/skills/tdd/SKILL.md](.agents/skills/tdd/SKILL.md)
- [.agents/skills/typed-service-contracts/SKILL.md](.agents/skills/typed-service-contracts/SKILL.md)

</details>



The **Agent DX CLI Scale** is a 7-axis scoring rubric used to evaluate how effectively a Command Line Interface (CLI) serves AI agents. While traditional Human DX (Developer Experience) focuses on discoverability and forgiveness, Agent DX focuses on **predictability, machine-readability, and defense-in-depth** [ .agents/skills/agent-dx-cli-scale/SKILL.md:10-12]().

The `design.md` CLI is designed specifically with these principles in mind, ensuring that agents can lint, diff, and export design systems with high reliability and minimal "token waste."

## Scoring Rubric Overview

The scale evaluates a CLI across seven axes, with scores ranging from 0 (Human-only) to 3 (Agent-optimized) [ .agents/skills/agent-dx-cli-scale/SKILL.md:8-9]().

### 1. Machine-Readable Output
Measures if an agent can parse the CLI's output without complex heuristics or regex.
*   **Design.md Implementation:** All commands support a `--json` flag. For example, the `lint` command returns a structured `LintReport` containing findings with precise line/column coordinates.
*   **Score:** 2 (Consistent JSON across all commands) [ .agents/skills/agent-dx-cli-scale/SKILL.md:26-26]().

### 2. Raw Payload Input
Measures if an agent can send structured data directly without translating it into bespoke CLI flags.
*   **Design.md Implementation:** The CLI consumes `.md` files containing structured YAML. The `ParserHandler` extracts this payload directly, allowing agents to manipulate the raw YAML schema rather than just passing flat flags [ .agents/skills/typed-service-contracts/SKILL.md:49-54]().
*   **Score:** 2.

### 3. Schema Introspection
Measures if an agent can discover valid parameters and types at runtime.
*   **Design.md Implementation:** The `spec --rules` command outputs the full machine-readable specification of the design system format and the active linting rules, including Zod-derived constraints [ .agents/skills/typed-service-contracts/SKILL.md:21-23]().
*   **Score:** 2.

### 4. Context Window Discipline
Measures how the CLI helps agents manage token limits by controlling response size.
*   **Design.md Implementation:** The CLI provides granular commands (e.g., `lint` vs `diff`) so agents only request the delta or the errors. The `spec --rules-only` flag allows agents to fetch just the validation logic without the full format spec [ .agents/skills/agent-dx-cli-scale/SKILL.md:58-59]().
*   **Score:** 2.

### 5. Input Hardening
Measures defense against agent-specific failure modes like hallucinations or path traversals.
*   **Design.md Implementation:** The system uses a strict "Spec and Handler" pattern. The `SafePathSchema` and `MyTaskInputSchema` examples demonstrate how inputs are refined to prevent traversal and invalid characters [ .agents/skills/typed-service-contracts/SKILL.md:44-54]().
*   **Score:** 2.

### 6. Safety Rails
Measures the ability to validate actions before execution and sanitize responses.
*   **Design.md Implementation:** The `lint` command acts as a non-destructive validation layer. The "Spec and Handler" architecture ensures that handlers never throw, returning explicit `Result` objects that an agent can safely inspect [ .agents/skills/typed-service-contracts/SKILL.md:31-31]().
*   **Score:** 2.

### 7. Agent Knowledge Packaging
Measures if the CLI provides "skills" or "system prompts" that can be injected into an agent's context.
*   **Design.md Implementation:** The repository includes a `.agents/skills` directory containing `SKILL.md` files for the CLI scale, TDD workflows, and Ink rendering. These files include server-side prompt generation capabilities [ .agents/skills/ink/SKILL.md:184-191]().
*   **Score:** 3.

---

## Data Flow: CLI to Agent-Readable Output

The following diagram illustrates how the CLI transforms a raw `DESIGN.md` file into the structured JSON output that agents consume, following the **Typed Service Contracts** pattern.

**CLI Execution Pipeline (Vertical Slice)**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        A["Agent Plan"]
        B["DESIGN.md Update"]
    end

    subgraph "Code Entity Space (packages/cli)"
        C["Command: lint / diff / export"]
        D["Input Schema (Zod)"]
    end

    subgraph "Service Contract Space (packages/linter)"
        E["ParserHandler"]
        F["ModelHandler"]
        G["RuleRunner"]
        H["Result Object (Success | Failure)"]
    end

    subgraph "Output Space (Agent DX)"
        I["JSON LintReport"]
        J["DTCG / Tailwind JSON"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F["DesignSystemState"]
    F --> G
    G --> H
    H --> I
    H --> J
```
**Sources:** [ .agents/skills/typed-service-contracts/SKILL.md:19-32](), [ .agents/skills/agent-dx-cli-scale/SKILL.md:18-27]()

---

## Technical Axis: Input Hardening & Validation

The CLI protects against "hallucinated" design tokens by routing all inputs through handlers that implement the `Spec` interface. This ensures that even if an agent generates a syntactically correct YAML block, the logical relationships (like path traversal or broken references) are strictly validated.

**Service Contract Validation Flow**
```mermaid
graph TD
    subgraph "Validation Logic (Spec & Handler)"
        direction TB
        V1["InputSchema.safeParse()"]
        V2["Business Logic (Handler)"]
        V3["Result Type Construction"]
    end

    subgraph "Entities"
        Input["Raw CLI Input"]
        Success["Success Object"]
        Failure["Failure Object (Error Codes)"]
    end

    Input --> V1
    V1 -- "Valid" --> V2
    V1 -- "Invalid" --> Failure
    V2 -- "Success" --> Success
    V2 -- "Error" --> Failure
```
**Sources:** [ .agents/skills/typed-service-contracts/SKILL.md:98-132](), [ .agents/skills/typed-service-contracts/SKILL.md:44-81]()

---

## Evaluation Summary Table

| Axis | Score | Implementation Detail |
| :--- | :---: | :--- |
| **Machine-Readable Output** | 2 | Consistent JSON across all commands; `LintReport` is agent-parsable. |
| **Raw Payload Input** | 2 | Accepts structured YAML/JSON; uses Zod for direct schema mapping. |
| **Schema Introspection** | 2 | `spec` command exposes machine-readable rules and format specs. |
| **Context Discipline** | 2 | Granular commands and `--rules-only` flags to minimize token usage. |
| **Input Hardening** | 2 | `SafePathSchema` and strict parsing prevent traversal and hallucinations. |
| **Safety Rails** | 2 | Result Pattern (Success/Failure) replaces throwing; side-effect-free linting. |
| **Knowledge Packaging** | 3 | Dedicated `.agents/skills` directory with `SKILL.md` files and prompt generation. |
| **Total Score** | **15/21** | **Grade: Agent-Ready** |

**Sources:** [ .agents/skills/agent-dx-cli-scale/SKILL.md:8-100](), [ .agents/skills/typed-service-contracts/SKILL.md:7-32](), [ .agents/skills/ink/SKILL.md:184-191]()

---

# Page: Development Skills (TDD & Typed Contracts)

# Development Skills (TDD & Typed Contracts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/agent-dx-cli-scale/SKILL.md](.agents/skills/agent-dx-cli-scale/SKILL.md)
- [.agents/skills/ink/SKILL.md](.agents/skills/ink/SKILL.md)
- [.agents/skills/tdd/SKILL.md](.agents/skills/tdd/SKILL.md)
- [.agents/skills/typed-service-contracts/SKILL.md](.agents/skills/typed-service-contracts/SKILL.md)

</details>



This page details the core engineering methodologies used to build and maintain the `design.md` codebase. Contributions to this project are guided by two primary technical skills: the **Red-Green-Refactor TDD workflow** and the **Typed Service Contracts (Spec & Handler)** pattern. These practices ensure that the CLI and linter logic remain verifiable, type-safe, and robust against runtime failures.

---

## 1. Red-Green-Refactor (TDD)

The codebase follows a disciplined Test-Driven Development (TDD) cycle to ensure every line of code is purposeful and verifiable. This approach prevents "horizontal splurging" (writing large amounts of untested code) and uses TypeScript's type system as backpressure for quality.

### The Three-Phase Cycle

1.  **Phase 1: Red (Establish Failure)**: Write a single test case for the next small piece of behavior. Execute the test and confirm it fails specifically due to the missing logic (e.g., a `ReferenceError` or an assertion failure) [[.agents/skills/tdd/SKILL.md:15-19]]().
2.  **Phase 2: Green (Minimal Pass)**: Write the simplest possible code to satisfy the test. The goal is to reach a passing state as quickly as possible without building for future requirements [[.agents/skills/tdd/SKILL.md:21-25]]().
3.  **Phase 3: Refactor (Clean Up)**: Improve the code structure, naming, and optimization while keeping the tests green. Rerun tests after every change to ensure no regressions [[.agents/skills/tdd/SKILL.md:27-31]]().

### Operational Rules
*   **Incremental Loops**: Only one test is written at a time [[.agents/skills/tdd/SKILL.md:37-39]]().
*   **Integrity**: Existing tests are never modified to accommodate a failing implementation unless the requirements themselves have changed [[.agents/skills/tdd/SKILL.md:44-46]]().

**Sources:**
*   [[.agents/skills/tdd/SKILL.md:1-82]]()

---

## 2. Typed Service Contracts (Spec & Handler)

The "Spec and Handler" pattern is a **Vertical Slice Architecture** used throughout the `design.md` linter and CLI. It separates the definition of a capability (the Contract) from its implementation (the Handler). This pattern relies heavily on **Zod** for "parsing, not just validating" inputs [[.agents/skills/typed-service-contracts/SKILL.md:6-8]]().

### Architecture Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| **The Spec** | `spec.ts` | Defines the **What**. Contains Input/Output/Error schemas, Result types, and the Interface [[.agents/skills/typed-service-contracts/SKILL.md:19-25]](). |
| **The Handler** | `handler.ts` | Defines the **How**. Implements the interface, manages side effects (FS, APIs), and converts exceptions into Result values [[.agents/skills/typed-service-contracts/SKILL.md:27-31]](). |

### Data Flow and Result Pattern
Handlers in this codebase **never throw exceptions**. Instead, they return a `Result` object, which is a discriminated union of `Success` and `Failure` [[.agents/skills/typed-service-contracts/SKILL.md:31]]().

#### Service Contract Data Flow
The following diagram illustrates how raw input is transformed through the Spec and Handler boundary.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User Intent / CLI Command"]
    end

    subgraph "Code Entity Space: The Spec (spec.ts)"
    B["Input Schema (Zod)"]
    C["Result Type (Discriminated Union)"]
    D["Error Codes (Enum)"]
    end

    subgraph "Code Entity Space: The Handler (handler.ts)"
    E["Handler Class"]
    F["Business Logic / Side Effects"]
    G["Try/Catch Safety Net"]
    end

    A -->|"Raw Input"| B
    B -->|"Parsed DTO"| E
    E --> F
    F --> G
    G -->|"Failure (Error Value)"| C
    F -->|"Success (Data)"| C
    D -.->|"Provides Codes"| C
```
**Sources:**
*   [[.agents/skills/typed-service-contracts/SKILL.md:19-32]]()
*   [[.agents/skills/typed-service-contracts/SKILL.md:41-88]]()

---

## 3. Implementation Details

### Defining the Contract (`spec.ts`)
A typical spec file defines the boundary of a unit of work. It uses Zod to enforce strict input requirements, such as path traversal prevention [[.agents/skills/typed-service-contracts/SKILL.md:45-53]]().

Key elements include:
*   **Input DTO**: Inferred from a Zod schema [[.agents/skills/typed-service-contracts/SKILL.md:54]]().
*   **Error Object**: Includes a machine-readable `code`, a human-readable `message`, and a `recoverable` boolean [[.agents/skills/typed-service-contracts/SKILL.md:69-77]]().
*   **Interface**: A standard TypeScript interface (e.g., `MyTaskSpec`) that the handler must satisfy [[.agents/skills/typed-service-contracts/SKILL.md:84-86]]().

### Implementing the Logic (`handler.ts`)
The handler implements the spec interface. It wraps its logic in a `try/catch` block to ensure that even unexpected runtime errors are caught and returned as a `Failure` result with an `UNKNOWN_ERROR` code [[.agents/skills/typed-service-contracts/SKILL.md:120-130]]().

#### Logic Flow within a Handler
```mermaid
sequenceDiagram
    participant C as Caller
    participant S as Spec (Zod)
    participant H as Handler Instance
    participant E as External System (FS/API)

    C->>S: safeParse(rawInput)
    S-->>C: Parsed DTO
    C->>H: execute(dto)
    activate H
    H->>E: Perform Side Effect
    E-->>H: Response / Error
    alt is Successful
        H-->>C: { success: true, data: ... }
    else is Handled Error
        H-->>C: { success: false, error: { code: 'KNOWN_ERR', ... } }
    else is Unexpected Exception
        H-->>C: { success: false, error: { code: 'UNKNOWN_ERROR', ... } }
    end
    deactivate H
```
**Sources:**
*   [[.agents/skills/typed-service-contracts/SKILL.md:98-132]]()

---

## 4. Agent-First Design (Agent DX)

Beyond standard developer skills, this codebase prioritizes **Agent DX (Developer Experience for AI Agents)**. This is measured via the **Agent DX CLI Scale**, which evaluates how predictable and machine-readable the system is for automated tools [[.agents/skills/agent-dx-cli-scale/SKILL.md:6-8]]().

Key Agent DX principles implemented include:
*   **Machine-Readable Output**: Preference for structured JSON or NDJSON over human-only tables [[.agents/skills/agent-dx-cli-scale/SKILL.md:18-27]]().
*   **Input Hardening**: Defending against agent-specific failure modes like path traversals or hallucinations [[.agents/skills/agent-dx-cli-scale/SKILL.md:62-71]]().
*   **Safety Rails**: Implementation of `--dry-run` modes to allow agents to validate actions before execution [[.agents/skills/agent-dx-cli-scale/SKILL.md:73-82]]().

**Sources:**
*   [[.agents/skills/agent-dx-cli-scale/SKILL.md:1-90]]()

---

## 5. Testing Strategy

Tests are split into two distinct categories to isolate validation logic from business logic [[.agents/skills/typed-service-contracts/SKILL.md:137-138]().

### Contract (Schema) Tests
These tests target the `spec.ts` file. They use data-driven (table) tests to ensure the Zod schemas correctly reject invalid inputs and apply refinements (like `min(1)` or path safety) [[.agents/skills/typed-service-contracts/SKILL.md:140-159]]().

### Logic (Handler) Tests
These tests target the `handler.ts` file. They mock external dependencies (such as the file system) and assert that the handler returns the correct `Result` object for various scenarios [[.agents/skills/typed-service-contracts/SKILL.md:163-188]]().

**Sources:**
*   [[.agents/skills/typed-service-contracts/SKILL.md:136-190]]()

---

# Page: Glossary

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