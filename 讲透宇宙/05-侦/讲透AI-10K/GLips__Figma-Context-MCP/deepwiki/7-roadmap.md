<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 7 Roadmap · fetched 2026-11-19 -->

# Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [src/extractors/README.md](src/extractors/README.md)

</details>



## Purpose

This document outlines the planned improvements and future development priorities for the figma-developer-mcp project. It provides a comprehensive view of upcoming features, technical improvements, and research initiatives organized by development phase and priority level. The roadmap tracks enhancements to the MCP tools, data processing pipeline, enterprise features, and developer experience improvements.

For information about the current system architecture, see [Architecture](). For details on the existing extraction system, see [Extraction System](). For contribution guidelines, see [Development Guide]().

---

## Development Phases Overview

The roadmap is organized into six major development phases, each with distinct goals and priorities:

```mermaid
graph TB
    subgraph Phase1["Core Feature Enhancements 🚀"]
        P1A["Component & Prototype Support"]
        P1B["Image & Asset Handling"]
        P1C["Layout Improvements"]
        P1D["Advanced Styling"]
        P1E["Text & Typography"]
        P1F["Parsing Logic"]
    end
    
    subgraph Phase2["Enterprise Features 🏢"]
        P2A["Variable System Enhancements"]
        P2B["Design Tokens"]
    end
    
    subgraph Phase3["Developer Experience 🛠️"]
        P3A["Performance & Reliability"]
        P3B["Documentation & Testing"]
    end
    
    subgraph Phase4["Quick Wins 🎪"]
        P4A["Text Overflow Handling"]
        P4B["Blend Modes"]
    end
    
    subgraph Phase5["Technical Debt 🧹"]
        P5A["Code Cleanup"]
        P5B["Error Handling"]
    end
    
    subgraph Phase6["Research & Exploration 🔬"]
        P6A["Figma Plugin Companion"]
        P6B["Design System Integration"]
    end
    
    Phase1 -->|"Foundation for"| Phase2
    Phase1 -->|"Enables"| Phase6
    Phase3 -->|"Supports"| Phase1
    Phase4 -.->|"Quick improvements"| Phase1
    Phase5 -.->|"Maintains quality"| Phase3
```

**Sources:** [ROADMAP.md:1-126]()

---

## Roadmap Categories and Impact

The following table summarizes the major categories, their impact levels, and affected code modules:

| Category | Priority | Impact | Primary Code Modules |
|----------|----------|--------|---------------------|
| Component & Prototype Support | High | High | `src/mcp/tools/`, `src/extractors/`, `src/services/figma.ts` |
| Image & Asset Handling | High | Medium | `src/mcp/tools/download-figma-images/`, `src/utils/` |
| Layout Improvements | Medium | Medium | `src/transformers/layout.ts`, `src/extractors/builtin.ts` |
| Advanced Styling | Medium | Medium | `src/transformers/style.ts`, `src/extractors/builtin.ts` |
| Text & Typography | Medium | High | `src/extractors/builtin.ts`, `src/transformers/style.ts` |
| Enterprise Support | Medium | High | `src/services/figma.ts`, `src/services/variable-deduction.ts` |
| Performance & Reliability | High | High | `src/utils/fetch-with-retry.ts`, `src/server.ts` |
| Testing | Medium | Medium | `src/tests/` directory |
| Technical Debt | Low | Medium | Various modules |
| Research & Exploration | Low | Unknown | New modules |

**Sources:** [ROADMAP.md:3-126]()

---

## Core Feature Enhancements

### Component & Prototype Support

The highest priority roadmap item focuses on improving component and prototype data extraction:

```mermaid
graph LR
    subgraph Current["Current State"]
        GetData["get_figma_data tool<br/>(src/mcp/tools/get-figma-data/)"]
        CompExt["componentExtractor<br/>(src/extractors/builtin.ts)"]
    end
    
    subgraph Planned["Planned Enhancements"]
        NewTool["get_figma_components tool<br/>(new)"]
        InstImprove["Enhanced INSTANCE handling<br/>(src/extractors/builtin.ts)"]
        ProtoSupport["Prototype extraction<br/>(new extractor)"]
    end
    
    subgraph ImpactedAreas["Impacted Areas"]
        FigmaService["FigmaService<br/>(src/services/figma.ts)"]
        SimplifyFn["simplifyRawFigmaObject<br/>(src/utils/serialize-tree.ts)"]
    end
    
    GetData -.->|"Will coexist with"| NewTool
    CompExt -->|"Will enhance"| InstImprove
    CompExt -->|"Will add"| ProtoSupport
    
    NewTool --> FigmaService
    InstImprove --> SimplifyFn
    ProtoSupport --> SimplifyFn
```

**Planned improvements:**

1. **New `get_figma_components` tool** ([issue #124](https://github.com/GLips/Figma-Context-MCP/issues/124))
   - Dedicated tool for fetching full component/component set design data.
   - Support for component variants and properties.
   - Affects: `src/mcp/tools/` (new file), `src/mcp/index.ts` (tool registration).

2. **Enhanced INSTANCE support**
   - Return only overridden values instead of full node tree.
   - Hide children of `INSTANCE` nodes except slot-type children.
   - Add explicit parameter to request full `INSTANCE` data.
   - Affects: [src/extractors/builtin.ts:155-180]() (`componentExtractor`).

3. **Prototype support**
   - Extract interactivity data (actions on hover, click, etc.).
   - Return animation and transition data.
   - Potential state management hints.
   - Affects: [src/extractors/builtin.ts]() (new extractor function).

**Sources:** [ROADMAP.md:13-23]()

---

### Parsing Logic Improvements

**Enhancement:** Inline variables that only appear once, keeping global variables only for reused values.

This optimization affects the tree simplification logic and the global variables system:

```mermaid
graph TB
    subgraph Current["Current Behavior"]
        AllVars["All variables extracted<br/>to globalVars"]
        VarRefs["Variable references<br/>in node properties"]
    end
    
    subgraph Planned["Planned Behavior"]
        Analysis["Variable usage analysis"]
        Inline["Inline single-use variables"]
        Keep["Keep only reused variables<br/>in globalVars"]
    end
    
    subgraph CodeImpact["Code Impact"]
        SerializeFn["simplifyRawFigmaObject<br/>(src/utils/serialize-tree.ts)"]
        VarTracker["Variable tracking logic<br/>(new utility)"]
    end
    
    AllVars -->|"Analyze"| Analysis
    Analysis -->|"Single use"| Inline
    Analysis -->|"Multiple uses"| Keep
    
    SerializeFn --> VarTracker
    VarTracker --> Analysis
```

**Sources:** [ROADMAP.md:25-27]()

---

### Image & Asset Handling

The image handling system requires significant improvements to support masked/cropped images and better SVG handling:

```mermaid
graph TB
    subgraph CurrentIssues["Current Issues"]
        MaskedImages["Masked/cropped image exports<br/>incorrect (issue #162)"]
        SVGDetection["Limited SVG detection"]
    end
    
    subgraph PlannedFixes["Planned Fixes"]
        FixMasks["Correct cropped image export"]
        IconDetect["Smart icon identification"]
        SVGFrame["Full frame SVG export<br/>when all children are VECTORs"]
    end
    
    subgraph ImpactedCode["Impacted Code"]
        DownloadTool["download_figma_images tool<br/>(src/mcp/tools/download-figma-images/)"]
        CommonUtils["downloadFigmaImage<br/>(src/utils/common.ts:114-158)"]
        ImageProc["Image processing with Jimp<br/>(src/mcp/tools/download-figma-images/index.ts)"]
    end
    
    MaskedImages --> FixMasks
    SVGDetection --> IconDetect
    SVGDetection --> SVGFrame
    
    FixMasks --> ImageProc
    IconDetect --> DownloadTool
    SVGFrame --> DownloadTool
```

**Planned improvements:**

1. **Fix masked/cropped image exports** ([issue #162](https://github.com/GLips/Figma-Context-MCP/issues/162))
   - Correctly export cropped images.
   - Support complex mask shapes and transformations.
   - Consider pulling image fills/vectors to top level for better AI visibility.
   - Affects: [src/mcp/tools/download-figma-images/index.ts](), [src/utils/common.ts:114-158]().

2. **Improve SVG handling**
   - Better icon identification (e.g., if all children are `VECTOR` nodes, download entire frame as SVG).
   - Potential support for raw path data in response.
   - Affects: [src/mcp/tools/download-figma-images/index.ts]().

**Sources:** [ROADMAP.md:29-37]()

---

### Layout Improvements

```mermaid
graph LR
    subgraph CurrentSystem["Current Layout System"]
        LayoutExt["layoutExtractor<br/>(src/extractors/builtin.ts:24-80)"]
        LayoutTrans["Layout transformers<br/>(src/transformers/layout.ts)"]
        ConvertAlign["convertAlign function<br/>(src/transformers/layout.ts:14-61)"]
    end
    
    subgraph PlannedFeatures["Planned Features"]
        WrapDetect["Smart wrapped layout detection"]
        FlexWrap["Better flexbox wrap support"]
        GridDetect["Grid layout detection"]
        NewGrid["Figma's new grid autolayout"]
    end
    
    LayoutExt -->|"Enhance"| WrapDetect
    LayoutTrans -->|"Add"| FlexWrap
    LayoutTrans -->|"Add"| GridDetect
    LayoutTrans -->|"Add"| NewGrid
    
    ConvertAlign -.->|"Technical debt"| LayoutTrans
```

**Planned improvements:**

1. **Smart wrapped layout detection**
   - Detect and convert fixed-width children to percentage-based widths.
   - Better flexbox wrap support.
   - Grid layout detection for wrapped items.
   - Support for Figma's new grid layout feature.
   - Affects: [src/transformers/layout.ts](), [src/extractors/builtin.ts:24-80]().

2. **Technical debt**: Refactor `convertAlign` function.
   - Affects: [src/transformers/layout.ts:14-61]().

**Sources:** [ROADMAP.md:39-45](), [ROADMAP.md:103]()

---

### Advanced Styling

**Planned improvements:**

1. **Enhanced gradient support** ([issue #152](https://github.com/GLips/Figma-Context-MCP/issues/152))
   - Ensure gradients are exported correctly in CSS syntax.
   - Affects: [src/transformers/style.ts]().

2. **Grid system support**
   - Support for Figma's new grid autolayout.
   - Legacy "layout guide" grids.
   - Affects: [src/extractors/builtin.ts](), [src/transformers/layout.ts]().

3. **Named styles extraction**
   - Export style names associated with layouts, colors, text, etc.
   - Use `/v1/styles/:key` endpoint.
   - Easier identification by LLMs.
   - Affects: [src/services/figma.ts]() (new method), [src/extractors/builtin.ts]() (new extractor).

**Sources:** [ROADMAP.md:47-55]()

---

### Text & Typography

```mermaid
graph TB
    subgraph CurrentState["Current Text Handling"]
        TextExt["textExtractor<br/>(src/extractors/builtin.ts:82-100)"]
        StyleTrans["Style transformers<br/>(src/transformers/style.ts)"]
    end
    
    subgraph Issues["Known Issues"]
        Issue159["Formatted text support<br/>(issue #159)"]
        Issue140["Mixed text styles<br/>(issue #140)"]
    end
    
    subgraph PlannedFeatures["Planned Features"]
        FormattedText["Support for formatted text in text fields"]
        MixedStyles["Support for multiple colors/styles in single text node"]
    end
    
    TextExt -.->|"Missing"| Issue159
    TextExt -.->|"Missing"| Issue140
    
    Issue159 --> FormattedText
    Issue140 --> MixedStyles
    
    FormattedText --> TextExt
    MixedStyles --> TextExt
```

**Planned improvements:**

1. **Formatted text support** ([issue #159](https://github.com/GLips/Figma-Context-MCP/issues/159))
   - Add support for formatted text in text fields.
   - Affects: [src/extractors/builtin.ts:82-100]() (`textExtractor`).

2. **Mixed text styles** ([issue #140](https://github.com/GLips/Figma-Context-MCP/issues/140))
   - Support for multiple colors and styles within a single text node.
   - Affects: [src/extractors/builtin.ts:82-100]() (`textExtractor`).

**Sources:** [ROADMAP.md:57-61]()

---

## Enterprise & Advanced Features

### Variable System Enhancements

```mermaid
graph TB
    subgraph CurrentLimitation["Current Limitation"]
        NoVarAPI["No variable API for<br/>non-Enterprise users"]
    end
    
    subgraph Community["Community Solutions"]
        Fork["tothienbao6a0's fork<br/>deduceVariablesFromTokens"]
    end
    
    subgraph PlannedFeatures["Planned Features"]
        PortDeduction["Port deduceVariablesFromTokens<br/>for non-Enterprise users"]
        EnterpriseAPI["Add getFigmaVariables<br/>for Enterprise plans"]
        TokenExport["Export design tokens<br/>in standard formats"]
    end
    
    subgraph ImpactedCode["Impacted Code"]
        VarService["Variable deduction service<br/>(src/services/variable-deduction.ts)"]
        FigmaService["FigmaService<br/>(src/services/figma.ts)"]
    end
    
    NoVarAPI -.->|"Community workaround"| Fork
    Fork -->|"Inspiration"| PortDeduction
    
    PortDeduction --> VarService
    EnterpriseAPI --> FigmaService
    TokenExport --> VarService
```

**Planned improvements:**

1. **Port `deduceVariablesFromTokens`** for non-Enterprise users
   - Inspiration from community forks to support design token resolution without Enterprise API access.
   - Affects: `src/services/variable-deduction.ts` (new file).

2. **Add `getFigmaVariables`** for Enterprise plans
   - Native variable API support for retrieving collection and variable data.
   - Affects: [src/services/figma.ts]() (new method).

3. **Export design tokens** in standard formats
   - Token export functionality for integration with style dictionaries.
   - Affects: `src/services/variable-deduction.ts`.

**Sources:** [ROADMAP.md:67-72]()

---

## Developer Experience

### Performance & Reliability

**Current state:** Basic retry logic implemented via `fetchWithRetry` utility.

**Planned improvements:**

1. **Better error handling**
   - ✅ Retry logic for API failures (completed via [src/utils/fetch-with-retry.ts]()).
   - Detailed error messages that LLMs can expand on for users to provide actionable feedback.
   - Affects: [src/server.ts](), [src/services/figma.ts](), [src/mcp/index.ts]().

**Sources:** [ROADMAP.md:78-82]()

---

### Documentation & Testing

```mermaid
graph TB
    subgraph CurrentState["Current Testing State"]
        LimitedTests["Limited test coverage"]
    end
    
    subgraph PlannedTests["Planned Test Improvements"]
        UnitTests["Unit tests for all transformers<br/>(src/transformers/)"]
        IntTests["Integration tests with mock Figma API<br/>(src/tests/)"]
        E2ETests["E2E tests with LLM coding agents"]
    end
    
    subgraph TestFramework["Test Framework Requirements"]
        MockAPI["Mock Figma API responses"]
        VisualChecks["Visual implementation checks"]
        AgentRunner["Custom test framework<br/>to run Claude Code"]
    end
    
    LimitedTests --> UnitTests
    LimitedTests --> IntTests
    LimitedTests --> E2ETests
    
    IntTests --> MockAPI
    E2ETests --> VisualChecks
    E2ETests --> AgentRunner
```

**Planned improvements:**

1. **Unit tests for all transformers**
   - Test coverage for [src/transformers/layout.ts]() and [src/transformers/style.ts]().
   - Affects: `src/tests/` (new unit tests).

2. **Integration tests with mock Figma API**
   - Mock Figma API responses to test data processing pipeline without network dependency.
   - Affects: `src/tests/` (integration patterns).

3. **E2E tests to visually check LLM coding agent implementation**
   - Custom test framework to run Claude Code in background and verify design-to-code output.
   - Affects: `src/tests/` (new E2E suite).

**Sources:** [ROADMAP.md:84-89]()

---

## Quick Wins

Low effort, high impact improvements:

| Item | Description | Affected Code |
|------|-------------|---------------|
| Text overflow handling | Better handling of auto width, auto height, fixed width + truncate text setting | [src/extractors/builtin.ts:82-100]() |
| Blend modes | Double check blend modes are forwarded properly in simplified response | [src/extractors/builtin.ts:102-153]() (`visualsExtractor`) |

**Sources:** [ROADMAP.md:91-96]()

---

## Technical Debt

Code quality and maintenance items:

```mermaid
graph LR
    subgraph TechnicalDebt["Technical Debt Items"]
        ImageCleanup["Clean up image download code<br/>(noted in mcp.ts)"]
        RefactorAlign["Refactor convertAlign function<br/>(src/transformers/layout.ts)"]
        ErrorStandard["Standardize error handling<br/>across services"]
    end
    
    subgraph ImpactedFiles["Impacted Files"]
        MCPFile["src/mcp/index.ts"]
        LayoutFile["src/transformers/layout.ts:14-61"]
        ServicesDir["src/services/"]
    end
    
    ImageCleanup --> MCPFile
    RefactorAlign --> LayoutFile
    ErrorStandard --> ServicesDir
```

**Sources:** [ROADMAP.md:98-104]()

---

## Research & Exploration

Exploratory initiatives with unknown feasibility or value:

### High Priority Research

**Figma Plugin Companion** 🚀🚀🚀
- Direct integration with Figma UI to provide context directly from the design tool.
- Would require a new companion package.
- No code impact yet (exploratory).

### Design System Integration

1. **Design System Integration**
   - Token extraction and mapping.
   - Component dependency graphs.
   - Affects: `src/services/tokens.ts` (potential new file).

2. **Figma File Metadata**
   - Investigate "Ready for Dev" frame markers.
   - Investigate annotations and "Dev Resources" links via Figma API.
   - Affects: `src/services/metadata.ts` (potential new file).

**Sources:** [ROADMAP.md:106-117]()

---

## Priority Matrix

The following diagram maps roadmap items by effort and impact:

```mermaid
quadrantChart
    title Roadmap Priority Matrix
    x-axis "Low Effort" --> "High Effort"
    y-axis "Low Impact" --> "High Impact"
    quadrant-1 "Plan Carefully"
    quadrant-2 "Do First"
    quadrant-3 "Consider Later"
    quadrant-4 "Quick Wins"
    "Component tool": [0.7, 0.9]
    "INSTANCE improvements": [0.5, 0.8]
    "Prototype support": [0.6, 0.7]
    "Masked images fix": [0.6, 0.7]
    "SVG handling": [0.4, 0.6]
    "Layout wrapping": [0.5, 0.6]
    "Grid support": [0.6, 0.7]
    "Gradient fix": [0.3, 0.5]
    "Named styles": [0.5, 0.6]
    "Formatted text": [0.4, 0.7]
    "Variable deduction": [0.6, 0.8]
    "Enterprise vars": [0.4, 0.9]
    "Better errors": [0.5, 0.7]
    "Unit tests": [0.6, 0.6]
    "E2E tests": [0.8, 0.7]
    "Text overflow": [0.2, 0.5]
    "Blend modes": [0.2, 0.4]
    "Code cleanup": [0.4, 0.3]
    "Figma plugin": [0.9, 0.9]
    "Token export": [0.7, 0.6]
```

**Sources:** [ROADMAP.md:1-126]()

---

## Contributing to the Roadmap

The roadmap welcomes community contributions. For contribution guidelines, see [Development Guide]().

**Getting started:**
- Check issues labeled "good first issue" or "help wanted".
- For major features, open an issue first to discuss implementation approach.
- Reference the [Project Structure]() to understand where new code should live.

**Last updated:** June 2025

**Sources:** [ROADMAP.md:119-125]()

---

