<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · extra page Markdown, Math & Reasoning Rendering · fetched 2026-11-13 -->

# Markdown, Math & Reasoning Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [components/ai-elements/message.tsx](components/ai-elements/message.tsx)
- [components/ai-elements/reasoning.tsx](components/ai-elements/reasoning.tsx)
- [components/artifacts/svg-image.tsx](components/artifacts/svg-image.tsx)
- [components/md-blocks.tsx](components/md-blocks.tsx)
- [components/phase-divider.tsx](components/phase-divider.tsx)
- [components/session-overlay.tsx](components/session-overlay.tsx)
- [src/core/math-delims.ts](src/core/math-delims.ts)
- [src/core/tool-parts.ts](src/core/tool-parts.ts)
- [tests/katex-security.test.ts](tests/katex-security.test.ts)
- [tests/keyboard-toggle-sidebar.test.ts](tests/keyboard-toggle-sidebar.test.ts)
- [tests/render-markdown.test.tsx](tests/render-markdown.test.tsx)
- [tests/render-md-blocks.test.tsx](tests/render-md-blocks.test.tsx)
- [tests/render-phase-divider.test.tsx](tests/render-phase-divider.test.tsx)
- [tests/render-streaming-math.test.tsx](tests/render-streaming-math.test.tsx)
- [tests/repair-math-display.test.tsx](tests/repair-math-display.test.tsx)
- [tests/svg-image.test.tsx](tests/svg-image.test.tsx)
- [tests/tool-parts.test.ts](tests/tool-parts.test.ts)

</details>



This page documents the presentation and rendering layer for markdown, mathematical delimiters, mermaid graphs, and reasoning/tool-part UI elements in LearnHarness.

## Purpose and Scope
Section 5.3.3 covers how assistant and user outputs are parsed, normalized, and transformed into the client application. This subsystem integrates the `Streamdown` renderer library with custom math preprocessing (`src/core/math-delims.ts`), UI block overrides (`components/md-blocks.tsx`), reasoning block accordions (`components/ai-elements/reasoning.tsx`), and tool-part parsing pipelines (`src/core/tool-parts.ts`).

---

## 1. Streamdown Overrides & Markdown Architecture

LearnHarness leverages `Streamdown` for parsing and rendering markdown streams. To eliminate heavy visual chrome (such as double frames, boxed containers, and redundant toolbars), the codebase supplies custom component maps and plugins in `components/ai-elements/message.tsx` [components/ai-elements/message.tsx:15-38]() and `components/md-blocks.tsx` [components/md-blocks.tsx:1-472]().

### Core Overrides
- **Tables**: Strips streamdown's default boxed wrappers, rendering as clean prose tables with hairline borders and top-right copy affordances provided by `CopyCorner` [components/md-blocks.tsx:86-119]().
- **Code Fences**: Relies on Shiki-backed `CodeBlock` plumbing while melting outer container borders and headers, adding a hover-reveal copy icon via `codeSource` [components/md-blocks.tsx:125-133]().
- **Mermaid Fences**: Intercepts mermaid code blocks to render the bare chart through app-owned SVG generation pipelines (`components/mermaid-render.ts`), bypassing raw text leakage and enabling session overlay expansions.

```mermaid
graph TD
    UserMessage["User / Assistant Markdown"] --> MessageResponse["MessageResponse (components/ai-elements/message.tsx)"]
    MessageResponse --> StreamdownEngine["Streamdown Renderer Engine"]
    StreamdownEngine --> mdComponents["mdComponents (components/md-blocks.tsx)"]
    mdComponents --> Tables["Plain Prose Tables + CopyCorner"]
    mdComponents --> CodeFences["CodeBlock + codeSource"]
    mdComponents --> MermaidFences["MermaidInline + renderMermaid"]
```

Sources: `components/md-blocks.tsx:1-120()`, `components/ai-elements/message.tsx:15-38()`

---

## 2. KaTeX Math Delimiters & Normalization

To support both modern authoring (`$...$` inline, `$$...$$` display) and legacy backslash-delimited syntax (`\(...\)` inline, `\[...\]` display), LearnHarness runs a pure string preprocessing pass via `transformMathDelimiters` (`src/core/math-delims.ts`).

### Rules & Data Flow
1. **Fenced Code & Inline Spans**: Protected from transformations; raw code blocks preserve literals.
2. **Legacy Substitution**: Converts `\(...\)` to `$$...$$` and `\[...\]` to block-level display math [src/core/math-delims.ts:39-55]().
3. **Escaped Delimiters**: Skips odd-backslash-preceded delimiters.
4. **Deep Escape Restoration**: Recovers single-backslash LaTeX commands and overescaped structures via `restoreMathEscapes` and `healOverescapedCommands` (`src/core/math-delims.ts`) [src/core/math-delims.ts:67-115]().

```mermaid
graph TD
    RawMarkdown["Raw Markdown Text (Legacy \( / \))"] --> transformMathDelimiters["transformMathDelimiters (src/core/math-delims.ts)"]
    transformMathDelimiters --> StandardizedMD["Standardized Markdown ($...$ / $$...$$)"]
    StandardizedMD --> repairMathForDisplay["repairMathForDisplay (src/core/math-delims.ts)"]
    repairMathForDisplay --> KatexEngine["KaTeX Engine / Streamdown Render"]
```

Sources: `src/core/math-delims.ts:1-121()`, `tests/render-markdown.test.tsx:25-95()`

---

## 3. Mermaid Overlays & Diagram Architecture

Mermaid diagrams operate in two modes: inline within the message stream (`MermaidInline` in `components/md-blocks.tsx`) and full-context interactive overlays (`MermaidOverlay` in `components/session-overlay.tsx`).

- **Inline Mermaid**: Renders a capped SVG respecting chat column bounds and font-size parity. Displays a hover-reveal copy icon for chart source and an expand button if session context is active [components/md-blocks.tsx:141-156]().
- **Overlay Mermaid**: Mounts inside session bounds, offering zoom/pan controls and clean dialog semantics.

```mermaid
graph TD
    MermaidFence["Markdown Mermaid Fence"] --> MermaidInline["MermaidInline (components/md-blocks.tsx)"]
    MermaidInline --> renderMermaid["renderMermaid (components/mermaid-render.ts)"]
    renderMermaid --> SVGOutput["SVG Render Output"]
    MermaidInline -->|Expand Action| MermaidOverlay["MermaidOverlay (components/session-overlay.tsx)"]
```

Sources: `components/md-blocks.tsx:141-156()`, `components/mermaid-render.ts:1-50()`

---

## 4. Reasoning & Tool-Part Rendering

Assistant reasoning traces and interactive tool executions follow strict component contracts designed around focus hygiene, streaming states, and robust parsing.

### Reasoning Blocks (`components/ai-elements/reasoning.tsx`)
- Default to **collapsed** states [components/ai-elements/reasoning.tsx:72]().
- Automatically close 1 second after streaming completes (`AUTO_CLOSE_DELAY`) if opened during generation [components/ai-elements/reasoning.tsx:54]().
- Features a `BrailleSpinner` during active streaming alongside a static "AGENT’S THINKING" uppercase mono label via `ReasoningTrigger` [components/ai-elements/reasoning.tsx:137-191]().

### Tool Input Parsing (`src/core/tool-parts.ts`)
- **Model Input Parsing**: Uses strict TypeBox boundary parsers (`parseQuizInput`, `parseAskInput`, `parseExplainInput`, `parseQuestionInput`) combined with `Value.Convert` and argument heals (`healEncodedArguments`) to prevent client crashes on malformed model payloads [src/core/tool-parts.ts:45-125]().

```mermaid
graph TD
    RawArguments["Raw Model Arguments"] --> healEncodedArguments["healEncodedArguments (src/core/argument-heal.ts)"]
    healEncodedArguments --> boundaryParse["boundaryParse (src/core/tool-parts.ts)"]
    boundaryParse --> ValueConvert["Value.Convert"]
    ValueConvert --> ValueCheck["Value.Check"]
    ValueCheck -->|Valid| ParsedInput["Parsed ToolInput (parseQuizInput / parseAskInput)"]
    ValueCheck -->|Invalid| QuietFallback["Quiet Fallback (No Client Crash)"]
    ParsedInput --> UIComponents["ProblemCard / PracticeDock / MessageResponse"]
```

Sources: `components/ai-elements/reasoning.tsx:1-222()`, `src/core/tool-parts.ts:1-130()`, `tests/tool-parts.test.ts:1-124()`

---

