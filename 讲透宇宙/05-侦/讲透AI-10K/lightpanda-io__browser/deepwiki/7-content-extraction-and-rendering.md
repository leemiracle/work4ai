<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 7 Content Extraction and Rendering · fetched 2026-11-19 -->

# Content Extraction and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/RenderTree.zig](src/browser/RenderTree.zig)
- [src/browser/clutter.zig](src/browser/clutter.zig)
- [src/browser/dump.zig](src/browser/dump.zig)
- [src/browser/markdown.zig](src/browser/markdown.zig)
- [src/browser/pdf.zig](src/browser/pdf.zig)
- [src/browser/screenshot.zig](src/browser/screenshot.zig)
- [src/browser/tests/custom_elements/built_in.html](src/browser/tests/custom_elements/built_in.html)
- [src/data/protocol.json](src/data/protocol.json)
- [src/rust/html5ever/lib.rs](src/rust/html5ever/lib.rs)
- [src/rust/html5ever/types.rs](src/rust/html5ever/types.rs)
- [src/rust/render/fonts/DejaVuSansMono-Bold.ttf](src/rust/render/fonts/DejaVuSansMono-Bold.ttf)
- [src/rust/render/lib.rs](src/rust/render/lib.rs)

</details>



This section presents a high-level overview of how Lightpanda browser extracts, analyzes, and renders content from web pages. It covers the output formats supported, the content analysis performed by core components like fetch, agent, and the Model Context Protocol (MCP), and introduces the main concepts involved in transforming the DOM and related data into usable serialized or visual representations. Detailed technical descriptions and implementation specifics are deferred to dedicated child pages linked below.

---

## Overview

Lightpanda browser functions as a headless browser engineered to support web automation, scraping, and AI agent integration. A critical part of these capabilities is the conversion of loaded web content into multiple output formats and semantic structures that are consumable by various subsystems and tools.

The key entities leveraging content extraction and rendering are:

- **fetch** mode: Used primarily for scripted content retrieval and dumps.
- **agent** mode: Powers the AI-driven agents that require semantic understanding and interaction capabilities.
- **MCP (Model Context Protocol)**: A server protocol providing AI models with structured page content and interaction endpoints.

The extraction pipeline analyzes the DOM and shadow DOM composition, prunes irrelevant or clutter parts, then outputs content in a variety of serializable formats including raw HTML, Markdown, PNG image screenshots, and PDF documents. Accessibility and semantic trees, as well as structured metadata extraction (like JSON-LD or Open Graph), further enrich this data.

---

## Output Formats for Page Content

Lightpanda supports multiple output formats for page dumps, enabling automation scripts and AI models to receive page content in the form best suited to their tasks. The primary formats are:

- **HTML**: Clean, possibly pruned or stripped HTML reflecting the rendered DOM subtree; supports serialization with or without shadow DOM and frame contents.
- **Markdown**: A text-focused representation converting key structural elements and content to a readable Markdown format.
- **PNG**: Rasterized screenshots representing the page visually using a text-flow layout and shaping engine, suitable for visual inspection.
- **PDF**: Text-driven PDF documents supporting pagination, text selection, and clickable links, ideal for printing or archiving.

The `dump.zig` module orchestrates serializing the DOM subtree into these formats, managing truncation, clutter removal, shadow DOM handling, and frame inclusion options. It applies iterative, non-recursive tree walks to avoid stack overflows and supports pruning via sets of skipped nodes representing clutter or hidden elements [src/browser/dump.zig:19-183](), [src/browser/RenderTree.zig:1-195]().

The Markdown conversion leverages `markdown.zig` to traverse the render tree, emitting appropriate block and inline markup syntax with attention to spacing and text semantics. It supports limiting output size and preserving code fences and links [src/browser/markdown.zig:1-188]().

PNG screenshots and PDF generation rely on a shared block model: a text-only, typeset representation produced by the Rust `render` crate. This crate uses font shaping and text layout libraries such as Parley, Skrifa, and Tiny-skia to create visually accurate outputs suitable for `Page.captureScreenshot` and `Page.printToPDF` CDP commands, or CLI dumping [src/browser/screenshot.zig:1-193](), [src/rust/render/lib.rs:1-207](), [src/browser/pdf.zig:1-159]().

---

## Content Analysis and Clutter Removal

Automated workflows often require isolating the "main content" of a page from extraneous UI, advertisements, headers, footers, and sidebars. Lightpanda incorporates algorithms inspired by readability.js that:

- Score paragraph-related ancestor nodes based on heuristics.
- Identify and prune nodes with high link density or clutter-like classes.
- Retain a render root that bundles significant content and dismisses noise.

This produces a set of nodes marked for skipping during rendering, configurable via the strip options in dump and rendering stages. If no sufficient content is found, fallback stripping modes apply more aggressive pruning [src/browser/clutter.zig:1-182]().

---

## Semantic and Accessibility Trees

Rendering and extraction also generate semantic models and accessibility trees that provide structured representations of the page for AI agents and assistive technologies:

- **SemanticTree** models the logical hierarchical structure facilitating AI understanding.
- **AXNode** accessibility trees expose role, state, and property information ensuring accessible UI automation.
- Interactive elements, links, and landmarks are identified and enumerated.

This data supports agent navigation, interaction, and context extraction operations. See child page 7.2 for full coverage.

---

## Structured Data and Forms Extraction

The browser harvests structured metadata embedded in pages, including:

- JSON-LD scripts delivering schema.org data.
- Open Graph protocol tags for social media previews.
- Meta tag and HTTP Link header information.
- Discovery and classification of forms with their fields for input automation.

This information plays a role in accurately extracting semantic content and supporting form-filling agents. Full details appear in child page 7.3.

---

## Relationship of Components in Content Extraction Pipeline

In the architecture, the core `Frame` holds the DOM and rendering state. The `RenderTree` abstraction classifies nodes for output and manages pruned node sets used widely to remove clutter or invisible elements.

Output serialization proceeds by walking the `RenderTree.State.root` node with configured options that dictate stripping, shadow DOM inclusion, and output size limits. Markdown rendering uses specialized walkers over this structure, PNG and PDF formats use a Rust-backed block model derived from the same tree.

The MCP server and Agent layers drive content requests specifying formats and filters, which invoke these extraction and rendering pipelines to fulfill client requests (e.g. `dump.format`, `getSemanticTree`, `getStructuredData` CDP commands) [src/browser/dump.zig:19-183](), [src/browser/markdown.zig:1-188](), [src/browser/RenderTree.zig:1-195]().

---

## Diagram: Bridging Natural Language Components to Code Entities in Content Extraction

```mermaid
graph TD
  Natural_Language["Natural Language Space"]
  Fetch["fetch mode"]
  Agent["agent mode"]
  MCP["MCP protocol"]

  RenderTree["RenderTree (src/browser/RenderTree.zig)"]
  DumpZig["dump.zig: HTML/Markdown Serialization"]
  MarkdownZig["markdown.zig: Markdown Conversion"]
  ScreenshotZig["screenshot.zig: PNG Rendering"]
  RustRender["Rust render crate (src/rust/render/lib.rs)"]
  PDFZig["pdf.zig: PDF Output"]

  Clutter["clutter.zig: Clutter Removal"]

  Natural_Language -->|uses| Fetch
  Natural_Language -->|uses| Agent
  Natural_Language -->|queries| MCP

  Fetch --> |calls| DumpZig
  Agent --> |calls| DumpZig
  MCP --> |calls| DumpZig

  DumpZig --> RenderTree
  DumpZig --> Clutter
  DumpZig --> MarkdownZig
  DumpZig --> ScreenshotZig
  DumpZig --> PDFZig

  ScreenshotZig --> RustRender
  PDFZig --> ScreenshotZig

  Clutter --> RenderTree
  MarkdownZig --> RenderTree
```

---

## Diagram: Content Flow in Lightpanda Content Extraction and Rendering

```mermaid
flowchart LR

DOM["DOM (Frame → Node trees)"]
RenderTreeSt["RenderTree.State (configurable root/prune)"]
ClutterSel["Clutter Selection (clutter.zig)"]
StripOpts["Strip options (js, css, ui, invisible, shell, clutter)"]

OutputHTML["HTML Serialization (dump.zig root/deep)"]
OutputMD["Markdown Serialization (markdown.zig)"]
OutputPNG["Screenshot (screenshot.zig → Rust render)"]
OutputPDF["PDF Serialization (pdf.zig)"]

DOM --> RenderTreeSt
ClutterSel --> RenderTreeSt
StripOpts --> RenderTreeSt

RenderTreeSt --> OutputHTML
RenderTreeSt --> OutputMD
RenderTreeSt --> OutputPNG
RenderTreeSt --> OutputPDF
```

---

## Summary and Child Page Links

The content extraction and rendering subsystems provide flexible, configurable outputs from the browser's internal representation of web pages, adapted to automated scraping, AI agent interaction, and archival needs.

For detailed information and code-level explanation on each sub-topic, please refer to the child pages:

- [Dump Formats: HTML, Markdown, PNG, PDF](#7.1) — Serialization logic, markdown conversion, clutter removal heuristics, and screenshot/PDF generation.
- [Semantic and Accessibility Trees](#7.2) — Deep dive into semantic tree generation, accessibility node modeling, and interactive element extraction.
- [Structured Data and Forms Extraction](#7.3) — Examination of methods for harvesting structured metadata and form discovery for automation.

---

**Sources:**

- `src/browser/dump.zig:1-183`  
- `src/browser/markdown.zig:1-188`  
- `src/browser/screenshot.zig:1-193`  
- `src/rust/render/lib.rs:1-207`  
- `src/browser/pdf.zig:1-159`  
- `src/browser/clutter.zig:1-182`  
- `src/browser/RenderTree.zig:1-195`  
- `src/data/protocol.json:1-36`

---

