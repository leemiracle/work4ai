<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · extra page Bundling Process · fetched 2026-11-13 -->

# Bundling Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)
- [artifacts-builder/scripts/bundle-artifact.sh](artifacts-builder/scripts/bundle-artifact.sh)

</details>



## Purpose and Scope

This document details the bundling mechanism implemented in `bundle-artifact.sh` that transforms a multi-file React project into a single self-contained HTML artifact suitable for Claude.ai's artifact viewer. The bundling process uses Parcel for compilation and html-inline for asset embedding, producing a `bundle.html` file with all JavaScript, CSS, and dependencies inlined.

For information about project initialization, see [Project Initialization](#4.1.2). For an overview of the artifacts-builder system, see [Overview and Design Philosophy](#4.1.1).

**Sources**: [artifacts-builder/SKILL.md:1-74](), [artifacts-builder/scripts/bundle-artifact.sh:1-54]()

---

## Script Architecture

The `bundle-artifact.sh` script orchestrates a multi-stage bundling pipeline that addresses Claude.ai's constraint that artifacts cannot reference external resources. The script executes five distinct phases: validation, dependency installation, configuration, compilation, and inlining.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:1-54](), [artifacts-builder/SKILL.md:46-61]()

---

## Bundling Pipeline

The following diagram illustrates the complete transformation from source files to a self-contained HTML artifact:

```mermaid
flowchart TD
    SRC["Source Files<br/>(src/, index.html, tsconfig.json)"]
    
    VAL["Validation Phase<br/>bundle-artifact.sh:7-17"]
    VAL_PKG["Check package.json existence"]
    VAL_HTML["Check index.html in root"]
    
    DEPS["Dependency Installation<br/>bundle-artifact.sh:19-21"]
    DEP_PARCEL["parcel"]
    DEP_CONFIG["@parcel/config-default"]
    DEP_TSPATH["parcel-resolver-tspaths"]
    DEP_INLINE["html-inline"]
    
    CONFIG["Configuration Phase<br/>bundle-artifact.sh:23-32"]
    PARCELRC[".parcelrc<br/>(tspaths resolver config)"]
    
    BUILD["Build Phase<br/>bundle-artifact.sh:34-40"]
    PARCEL_CMD["pnpm exec parcel build<br/>--dist-dir dist<br/>--no-source-maps"]
    DIST["dist/index.html<br/>+ JS/CSS assets"]
    
    INLINE["Inlining Phase<br/>bundle-artifact.sh:42-44"]
    INLINE_CMD["pnpm exec html-inline<br/>dist/index.html"]
    
    OUTPUT["bundle.html<br/>(single self-contained file)"]
    
    SRC --> VAL
    VAL --> VAL_PKG
    VAL --> VAL_HTML
    VAL_PKG --> DEPS
    VAL_HTML --> DEPS
    
    DEPS --> DEP_PARCEL
    DEPS --> DEP_CONFIG
    DEPS --> DEP_TSPATH
    DEPS --> DEP_INLINE
    
    DEP_PARCEL --> CONFIG
    DEP_CONFIG --> CONFIG
    DEP_TSPATH --> CONFIG
    CONFIG --> PARCELRC
    
    PARCELRC --> BUILD
    BUILD --> PARCEL_CMD
    PARCEL_CMD --> DIST
    
    DIST --> INLINE
    DEP_INLINE --> INLINE
    INLINE --> INLINE_CMD
    INLINE_CMD --> OUTPUT
```

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:1-54](), [artifacts-builder/SKILL.md:56-61]()

---

## Prerequisites and Validation

The script enforces two mandatory prerequisites before proceeding with bundling:

| Validation Check | File Reference | Error Condition | Exit Code |
|-----------------|----------------|-----------------|-----------|
| Project Context | [bundle-artifact.sh:7-10]() | No `package.json` in current directory | 1 |
| Entry Point | [bundle-artifact.sh:13-17]() | No `index.html` in project root | 1 |

The validation phase ensures the script is executed from a properly initialized project directory created by `init-artifact.sh`. The requirement for `index.html` at the root level is architectural—Parcel uses this as the entry point for dependency graph traversal.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:6-17]()

---

## Dependency Installation

The bundling process requires four npm packages installed as development dependencies via pnpm:

```mermaid
graph LR
    PNPM["pnpm add -D<br/>(bundle-artifact.sh:21)"]
    
    PARCEL["parcel<br/>(zero-config bundler)"]
    CONFIG["@parcel/config-default<br/>(base configuration)"]
    TSPATH["parcel-resolver-tspaths<br/>(TypeScript path alias resolution)"]
    INLINE["html-inline<br/>(asset inliner)"]
    
    PNPM --> PARCEL
    PNPM --> CONFIG
    PNPM --> TSPATH
    PNPM --> INLINE
    
    PARCEL -.depends on.-> CONFIG
    CONFIG -.extends from.-> TSPATH
```

### Dependency Roles

- **`parcel`**: Primary build tool that performs module resolution, transpilation, and asset optimization. Chosen over Vite (used in development) because Parcel produces a simpler output structure for the inlining phase.

- **`@parcel/config-default`**: Baseline Parcel configuration providing sensible defaults for React/TypeScript projects.

- **`parcel-resolver-tspaths`**: Custom resolver that enables Parcel to understand TypeScript path aliases defined in `tsconfig.json`, specifically the `@/*` alias mapping to `./src/*` configured during initialization.

- **`html-inline`**: Post-processing tool that parses HTML and embeds external resources (JavaScript, CSS, images) as inline data URIs or script/style tags.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:19-21](), [artifacts-builder/SKILL.md:58-60]()

---

## Parcel Configuration

The script dynamically generates a `.parcelrc` configuration file if one does not exist:

```json
{
  "extends": "@parcel/config-default",
  "resolvers": ["parcel-resolver-tspaths", "..."]
}
```

This configuration is written by [bundle-artifact.sh:24-31]() and serves two critical functions:

1. **Inheritance**: Extends `@parcel/config-default` to retain standard bundling behavior for React, TypeScript, and Tailwind CSS.

2. **Path Alias Resolution**: Prepends `parcel-resolver-tspaths` to the resolver chain (the `"..."` spread operator includes default resolvers). This ensures imports like `import { Button } from "@/components/ui/button"` are correctly resolved to `src/components/ui/button.tsx`.

The `.parcelrc` file is created only if it doesn't already exist, allowing developers to manually customize the configuration if needed.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:24-31](), [artifacts-builder/SKILL.md:38]()

---

## Build Phase

The compilation step invokes Parcel with specific flags optimized for artifact generation:

```bash
pnpm exec parcel build index.html --dist-dir dist --no-source-maps
```

### Build Configuration Analysis

| Flag | Purpose | Rationale |
|------|---------|-----------|
| `index.html` | Entry point for dependency graph traversal | Parcel analyzes `<script>` and `<link>` tags to discover all dependencies |
| `--dist-dir dist` | Output directory for compiled assets | Creates `dist/index.html` and associated JS/CSS bundles |
| `--no-source-maps` | Disables source map generation | Source maps are unnecessary for production artifacts and increase file size |

The build phase performs:
- **TypeScript Transpilation**: Converts `.tsx` and `.ts` files to JavaScript
- **JSX Transformation**: Compiles React JSX syntax to `React.createElement()` calls
- **CSS Processing**: Processes Tailwind directives and PostCSS transformations
- **Tree Shaking**: Removes unused code to minimize bundle size
- **Minification**: Compresses JavaScript and CSS for production

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:34-40](), [artifacts-builder/SKILL.md:59]()

---

## Inlining Phase

The final transformation uses html-inline to create a truly self-contained artifact:

```bash
pnpm exec html-inline dist/index.html > bundle.html
```

### Asset Inlining Strategy

```mermaid
graph TD
    DIST_HTML["dist/index.html<br/>(with external references)"]
    
    PARSER["html-inline parser<br/>bundle-artifact.sh:44"]
    
    subgraph "External References Detected"
        JS_REF["&lt;script src='app.js'&gt;"]
        CSS_REF["&lt;link href='styles.css'&gt;"]
        IMG_REF["&lt;img src='logo.png'&gt;"]
    end
    
    subgraph "Inlined Equivalents"
        JS_INLINE["&lt;script&gt;...code...&lt;/script&gt;"]
        CSS_INLINE["&lt;style&gt;...css...&lt;/style&gt;"]
        IMG_INLINE["&lt;img src='data:image/png;base64,...'&gt;"]
    end
    
    BUNDLE["bundle.html<br/>(fully self-contained)"]
    
    DIST_HTML --> PARSER
    
    PARSER --> JS_REF
    PARSER --> CSS_REF
    PARSER --> IMG_REF
    
    JS_REF --> JS_INLINE
    CSS_REF --> CSS_INLINE
    IMG_REF --> IMG_INLINE
    
    JS_INLINE --> BUNDLE
    CSS_INLINE --> BUNDLE
    IMG_INLINE --> BUNDLE
```

The html-inline tool performs the following transformations:

1. **JavaScript Inlining**: Reads `<script src="...">` references, loads the file content, and replaces with `<script>...content...</script>` tags.

2. **CSS Inlining**: Converts `<link rel="stylesheet" href="...">` to `<style>...content...</style>` tags.

3. **Image/Media Embedding**: Transforms image sources to data URIs (e.g., `data:image/png;base64,iVBORw0KGgoAAAANS...`).

The output `bundle.html` contains no external dependencies and can be directly rendered in Claude.ai's artifact viewer without network requests.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:42-44](), [artifacts-builder/SKILL.md:52-53](), [artifacts-builder/SKILL.md:60]()

---

## Output Characteristics

The `bundle.html` file produced by the bundling process exhibits the following properties:

### File Structure

```mermaid
graph TB
    BUNDLE["bundle.html"]
    
    HTML_HEAD["&lt;head&gt;"]
    INLINE_CSS["&lt;style&gt;...Tailwind + Component CSS...&lt;/style&gt;"]
    
    HTML_BODY["&lt;body&gt;"]
    ROOT_DIV["&lt;div id='root'&gt;&lt;/div&gt;"]
    INLINE_JS["&lt;script&gt;...React + App Code...&lt;/script&gt;"]
    
    BUNDLE --> HTML_HEAD
    BUNDLE --> HTML_BODY
    
    HTML_HEAD --> INLINE_CSS
    HTML_BODY --> ROOT_DIV
    HTML_BODY --> INLINE_JS
```

### Technical Properties

| Property | Description | Implementation Reference |
|----------|-------------|-------------------------|
| **Self-Containment** | No external HTTP requests required | html-inline embeds all assets |
| **Single File** | Entire application in one HTML document | [bundle-artifact.sh:44]() |
| **Minified** | JavaScript and CSS are compressed | Parcel's default production mode |
| **No Source Maps** | Debug information removed | `--no-source-maps` flag |
| **Browser Compatibility** | Modern ES modules transpiled to ES5 | Parcel's default target |

The script outputs file size information [bundle-artifact.sh:47-54]() to help developers assess bundle optimization.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:42-54](), [artifacts-builder/SKILL.md:52-53]()

---

## Clean Build Guarantee

Before each build, the script performs cleanup to ensure reproducible builds:

```bash
rm -rf dist bundle.html
```

This operation [bundle-artifact.sh:35-36]() removes:
- `dist/`: Previous Parcel build artifacts
- `bundle.html`: Previous bundled artifact

The cleanup prevents stale files from interfering with the new build and ensures that failed builds don't leave partial artifacts that could be mistaken for successful builds.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:34-36]()

---

## Usage Pattern

The typical invocation sequence following project development:

```bash
# From project root directory (created by init-artifact.sh)
bash ../scripts/bundle-artifact.sh
```

The script must be executed from within the project directory (where `package.json` exists) but references the `scripts/` directory one level up. This is the expected structure created by the initialization process documented in [Project Initialization](#4.1.2).

**Post-Bundling Workflow**: After successful bundling, the `bundle.html` file is typically shared directly in the Claude conversation as an artifact [SKILL.md:62-64](). Optional testing [SKILL.md:66-71]() can be performed using other skills or built-in tools like Playwright.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:1-54](), [artifacts-builder/SKILL.md:46-71]()

---

