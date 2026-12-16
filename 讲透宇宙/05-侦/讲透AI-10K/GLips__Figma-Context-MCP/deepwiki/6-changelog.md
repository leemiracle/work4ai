<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 6 Changelog · fetched 2026-11-19 -->

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a detailed technical history of all releases for the `figma-developer-mcp` package. It tracks the evolution of the server from its initial HTTP foundation to the current high-performance extraction pipeline. Key milestones documented here include the transition to modular extractors, the introduction of CSS Grid support, style deduplication, and the experimental tree output format.

For information about planned future features, see [Roadmap](). For details on the release process and version management, see [Release Process]().

---

## Version History Overview

The project follows semantic versioning (MAJOR.MINOR.PATCH) and uses `release-please` for automated changelog management and versioning.

### System Evolution Map

This diagram illustrates how core code entities and architectural patterns have evolved across major release cycles.

```mermaid
graph TD
    subgraph "Early Foundation (v0.2.x - v0.4.x)"
        V_HTTP["HTTP Transport<br/>(Express-based)"]
        V_AUTH["Auth: PAT & OAuth"]
        V_CURL["Curl Fallback<br/>(undici/fetch)"]
    end

    subgraph "Architecture Overhaul (v0.5.x - v0.10.x)"
        V_EXTRACT["Modular Extractor System<br/>(src/extractors/index.ts)"]
        V_JIMP["Jimp Image Processing<br/>(src/services/download-figma-images.ts)"]
        V_TELE["PostHog Telemetry<br/>(src/telemetry/posthog.ts)"]
    end

    subgraph "Performance & Modernization (v0.11.x - v0.13.x)"
        V_GRID["CSS Grid Support<br/>(src/transformers/layout.ts)"]
        V_DEDUPE["Style Deduplication<br/>(src/extractors/index.ts)"]
        V_TREE["Tree Output Format<br/>(src/utils/serialize-tree.ts)"]
    end

    V_HTTP --> V_EXTRACT
    V_EXTRACT --> V_GRID
```

**Sources**: [package.json:2-3](), [CHANGELOG.md:1-139](), [src/extractors/index.ts:1-50]()

---

## Current Release: v0.13.2

**Type**: Patch Release (2026-06-18)

### Technical Improvements
*   **Gradient Opacity Fix**: Correctly applies paint-level opacity to gradient fills during transformation.
*   **Output Optimization**: Dropped redundant and auto-generated node names (e.g., "Frame 1", "Rectangle 5") from serialized output to save tokens. [CHANGELOG.md:15-15]()
*   **CSS Grid Support**: Introduced full support for Figma Grid layouts, mapping them to CSS Grid properties. [CHANGELOG.md:22-22]()
*   **Style Deduplication**: Implemented logic to detect and deduplicate repeated styles and subtrees, significantly shrinking the context sent to LLMs. [CHANGELOG.md:23-23]()

**Sources**: [CHANGELOG.md:3-35](), [package.json:3-3]()

---

## Major Release Series

### v0.13.x Series - Optimization & Layout
This series focused on reducing the token footprint of Figma data while increasing layout fidelity.

| Version | Feature | Technical Implementation |
| :--- | :--- | :--- |
| **0.13.0** | **CSS Grid** | Maps `layoutMode: "GRID"` to CSS Grid in `transformLayout`. |
| **0.13.0** | **Style Hoisting** | `extractDesign` now identifies repeated `fills` and `effects` to deduplicate them. |
| **0.13.0** | **Tree Format** | Defaulted output to the new `tree` format instead of `yaml`. |
| **0.13.1** | **Name Filtering** | Filters out default Figma names like "Vector" or "Group". |

**Sources**: [CHANGELOG.md:17-36]()

### v0.12.x Series - Token Efficiency & API Flexibility
Introduced experimental features for high-density design context.

*   **Experimental Tree Format**: Added `serialize-tree.ts` to provide a more compact representation of the design hierarchy compared to standard YAML. [CHANGELOG.md:41-41]()
*   **Per-Request Auth**: Supported passing Figma API keys or OAuth tokens on a per-request basis via the MCP tool parameters. [CHANGELOG.md:42-42]()
*   **Section Positioning**: Fixed a bug where children of `SECTION` nodes were losing their relative positions. [CHANGELOG.md:48-48]()

**Sources**: [CHANGELOG.md:37-54]()

### v0.10.x - v0.11.x Series - Rich Text & Telemetry
*   **Rich Text Support**: Added extraction for multi-styled text nodes, capturing varied font weights and colors within a single text block. [CHANGELOG.md:59-59]()
*   **Telemetry**: Integrated anonymous PostHog telemetry to track tool usage and error rates. [CHANGELOG.md:76-76]()
*   **Component Properties**: Added support for Figma Component Properties (BOOLEAN and TEXT types). [CHANGELOG.md:82-82]()

**Sources**: [CHANGELOG.md:55-84]()

---

## Technical Feature Deep Dive

### Data Flow Evolution (v0.5.0 vs v0.13.0)
The extraction pipeline moved from a monolithic walker to a single-pass traversal with specialized extractors.

```mermaid
sequenceDiagram
    participant LLM as AI Client
    participant MCP as McpServer
    participant FS as FigmaService
    participant EX as ExtractionSystem

    LLM->>MCP: call_tool(get_figma_data)
    MCP->>FS: getRawNode(nodeId)
    FS-->>MCP: Figma JSON
    
    rect gray
    Note right of EX: v0.13.0 Optimization Phase
    MCP->>EX: walk(node, extractors)
    EX->>EX: deduplicateStyles()
    EX->>EX: simplifyLayout(CSS_GRID)
    end

    EX-->>MCP: SimplifiedDesign
    MCP->>LLM: Tree/YAML Output
```

**Sources**: [src/extractors/index.ts:10-100](), [src/transformers/layout.ts:1-50](), [CHANGELOG.md:22-25]()

### Major Technical Milestones

#### 1. The Modular Extractor Architecture (v0.5.0)
Introduced the `ExtractorFn` type and the `walk` utility. This allowed the system to be extended without modifying the core traversal logic.
*   **Files**: `src/extractors/index.ts`
*   **Impact**: Enabled independent development of `layout`, `text`, and `visual` extractors.

#### 2. Image Processing Pipeline (v0.5.0)
Switched to a robust image processing system to handle Figma's complex fill modes (Fill, Fit, Crop, Tile).
*   **Files**: `src/services/download-figma-images.ts`
*   **Library**: Switched from Sharp to Jimp for better environment compatibility. [package.json:54-57]()

#### 3. Tree Serialization (v0.12.0)
Developed a custom serialization format to solve the "context window" problem. Standard YAML was too verbose for large components.
*   **Files**: `src/utils/serialize-tree.ts`
*   **Result**: ~30-50% reduction in token usage for complex hierarchies. [CHANGELOG.md:41-41]()

**Sources**: [CHANGELOG.md:47-59](), [package.json:52-69]()

---

## Historical Breaking Changes

| Version | Change | Mitigation |
| :--- | :--- | :--- |
| **v0.5.0** | **Internal Refactor** | Restructured `src/mcp/` directory; internal API consumers had to update import paths. |
| **v0.13.0** | **Default Format** | Output format changed from YAML to Tree. Users requiring YAML must now specify it in config or tool calls. |

**Sources**: [CHANGELOG.md:25-25](), [CHANGELOG.md:47-59]()

---

## Version Control Integration
The project utilizes `changesets` for granular change tracking. Every feature mentioned in this changelog is linked to a specific GitHub Pull Request and a corresponding changeset in the repository history.

**Sources**: [package.json:80-80](), [CHANGELOG.md:1-139]()

---

