<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 11 Session Export, HTML Rendering, and Media · fetched 2026-11-19 -->

# Session Export, HTML Rendering, and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/src/core/export-html/ansi-to-html.ts](packages/coding-agent/src/core/export-html/ansi-to-html.ts)
- [packages/coding-agent/src/core/export-html/index.ts](packages/coding-agent/src/core/export-html/index.ts)
- [packages/coding-agent/src/core/export-html/template.css](packages/coding-agent/src/core/export-html/template.css)
- [packages/coding-agent/src/core/export-html/template.html](packages/coding-agent/src/core/export-html/template.html)
- [packages/coding-agent/src/core/export-html/template.js](packages/coding-agent/src/core/export-html/template.js)
- [packages/coding-agent/src/core/export-html/tool-renderer.ts](packages/coding-agent/src/core/export-html/tool-renderer.ts)
- [packages/coding-agent/src/core/export-html/vendor/marked-cjk-friendly.min.js](packages/coding-agent/src/core/export-html/vendor/marked-cjk-friendly.min.js)
- [packages/coding-agent/src/core/export-html/vendor/marked.min.js](packages/coding-agent/src/core/export-html/vendor/marked.min.js)
- [packages/coding-agent/test/export-html-ansi-links.test.ts](packages/coding-agent/test/export-html-ansi-links.test.ts)
- [packages/coding-agent/test/export-html-cjk.test.ts](packages/coding-agent/test/export-html-cjk.test.ts)
- [packages/coding-agent/test/export-html-skill-block.test.ts](packages/coding-agent/test/export-html-skill-block.test.ts)
- [packages/coding-agent/test/export-html-system-messages.test.ts](packages/coding-agent/test/export-html-system-messages.test.ts)
- [packages/coding-agent/test/export-html-whitespace.test.ts](packages/coding-agent/test/export-html-whitespace.test.ts)
- [packages/coding-agent/test/export-html-xss.test.ts](packages/coding-agent/test/export-html-xss.test.ts)

</details>



This page provides a high-level overview of session HTML export and the related media-handling topics. The export subsystem combines session data, theme-derived styles, and browser-side rendering in a single HTML document. Image processing and clipboard handling are covered by the related child page; the files cited here do not establish those implementation details. [packages/coding-agent/src/core/export-html/index.ts:130-174]()

Sources: [packages/coding-agent/src/core/export-html/index.ts:130-174](), [packages/coding-agent/src/core/export-html/template.html:1-56]()

## High-Level Flow: Session Export Pipeline

At a high level, export data is represented as a session header, entries, a selected leaf ID, and optional system prompt, tool definitions, and pre-rendered tool HTML. `generateHtml` loads the HTML, CSS, and JavaScript templates and vendored rendering libraries, encodes the session data as Base64 JSON, and inserts the data and assets into the document. [packages/coding-agent/src/core/export-html/index.ts:130-174]()

In the browser, `template.js` decodes and parses the embedded data, then uses entry IDs and parent IDs to prepare conversation-tree structures. The HTML shell supplies the sidebar, message area, and image modal. This page describes the export subsystem; command-level `/export` and `/share` behavior is not detailed in the files cited here. [packages/coding-agent/src/core/export-html/template.js:8-15](), [packages/coding-agent/src/core/export-html/template.js:35-39](), [packages/coding-agent/src/core/export-html/template.js:73-109](), [packages/coding-agent/src/core/export-html/template.html:14-42]()

### Code Entity Mapping for Export Flow

**Diagram: Embedded session data to browser-rendered export**

```mermaid
flowchart LR
  User["User views exported session"] --> Document["template.html"]
  Generator["generateHtml"] --> Document
  Generator --> Data["Base64 session JSON"]
  Generator --> Styles["template.css with theme variables"]
  Generator --> Script["template.js"]
  Document --> Data
  Document --> Styles
  Document --> Script
  Script --> Tree["buildTree and session entries"]
  Tree --> View["Sidebar and messages"]
```

Sources: [packages/coding-agent/src/core/export-html/index.ts:130-174](), [packages/coding-agent/src/core/export-html/template.html:14-53](), [packages/coding-agent/src/core/export-html/template.js:8-15](), [packages/coding-agent/src/core/export-html/template.js:73-109]()

### Code Entity Mapping for Tool Rendering

**Diagram: Custom tool renderers to exported HTML**

```mermaid
flowchart LR
  User["User views tool output"] --> Export["generateHtml session payload"]
  Renderer["createToolHtmlRenderer"] --> ToolRenderer["Tool renderCall or renderResult"]
  ToolRenderer --> Component["TUI Component render(width)"]
  Component --> Convert["ansiLinesToHtml"]
  Convert --> Rendered["Pre-rendered tool HTML"]
  Rendered --> Export
  Export --> Browser["template.js renders session"]
```

Sources: [packages/coding-agent/src/core/export-html/index.ts:130-138](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:39-44](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:101-117](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:124-173]()

## HTML Export Subsystem

The `export-html` module has a server-side generation path and a client-side template. `generateHtml` reads the template assets, derives theme variables, and injects the session payload. The HTML shell contains the export’s main DOM regions, while `template.js` decodes the payload and prepares entry and tree data for rendering. [packages/coding-agent/src/core/export-html/index.ts:140-174](), [packages/coding-agent/src/core/export-html/template.html:1-56](), [packages/coding-agent/src/core/export-html/template.js:8-15](), [packages/coding-agent/src/core/export-html/template.js:73-109]()

For details on template rendering, tool output rendering, ANSI conversion, syntax highlighting, whitespace, escaping, skill blocks, and sharing, see [Export HTML Architecture](#11.1).

Sources: [packages/coding-agent/src/core/export-html/index.ts:140-174](), [packages/coding-agent/src/core/export-html/template.html:1-56](), [packages/coding-agent/src/core/export-html/template.js:8-15]()

## Tool Output Rendering in Export

The export API accepts an optional `ToolHtmlRenderer` for custom tool rendering. `createToolHtmlRenderer` looks up registered renderers, calls their `renderCall` or `renderResult` methods, renders the returned TUI components, and converts their ANSI output to HTML. If a custom renderer is absent or throws, it returns `undefined`, allowing the export to use its fallback rendering path. [packages/coding-agent/src/core/export-html/index.ts:12-26](), [packages/coding-agent/src/core/export-html/index.ts:35-40](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:39-44](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:101-121](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:124-173]()

For details on tool-renderer behavior and ANSI conversion, see [Export HTML Architecture](#11.1).

Sources: [packages/coding-agent/src/core/export-html/index.ts:12-26](), [packages/coding-agent/src/core/export-html/index.ts:35-40](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:101-121](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:124-173]()

## Security and XSS Mitigations in HTML Export

The export template includes protections for dynamic content: tests check that markdown links and images use URL-scheme sanitization, HTML attributes and session-derived fields are escaped, and skill wrappers are rendered as structured blocks. These tests document expected safeguards; see the child page for the implementation details. [packages/coding-agent/test/export-html-xss.test.ts:4-67](), [packages/coding-agent/test/export-html-skill-block.test.ts:4-39]()

For details on escaping and sanitization, see [Export HTML Architecture](#11.1).

Sources: [packages/coding-agent/test/export-html-xss.test.ts:4-67](), [packages/coding-agent/test/export-html-skill-block.test.ts:4-39]()

## Media Handling: Images and Clipboard Integration

The export HTML shell includes an image modal, and the tool renderer accepts result content containing text or image items. The files cited here do not show the image-processing utilities or platform-specific clipboard capture implementation, so this page treats those as a related subsystem rather than describing their mechanics. [packages/coding-agent/src/core/export-html/template.html:37-39](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:8-13](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:124-143]()

For image resizing and conversion, EXIF orientation, clipboard capture, and tool-result media handling, see [Image Processing and Clipboard](#11.2).

Sources: [packages/coding-agent/src/core/export-html/template.html:37-39](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:8-13](), [packages/coding-agent/src/core/export-html/tool-renderer.ts:124-143]()

## `/export` and `/share`

This page’s source files cover HTML generation and rendering, but do not show the `/export` or `/share` command handlers or upload flow. For the export renderer’s architecture and the sharing topic, see [Export HTML Architecture](#11.1).

Sources: [packages/coding-agent/src/core/export-html/index.ts:140-174]()

## Child Pages

- [Export HTML Architecture](#11.1) — Template generation and rendering, tool output, ANSI conversion, syntax highlighting, whitespace, escaping, skill blocks, and session sharing. [packages/coding-agent/src/core/export-html/index.ts:140-174]()
- [Image Processing and Clipboard](#11.2) — Image conversion and resizing, EXIF orientation, clipboard capture, and media handling. [packages/coding-agent/src/core/export-html/template.html:37-39]()

Sources: [packages/coding-agent/src/core/export-html/index.ts:140-174](), [packages/coding-agent/src/core/export-html/template.html:37-39]()

---

