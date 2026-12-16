<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 5 Message Rendering · fetched 2026-11-13 -->

# Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/chat/ContentRenderer/FloatingButtons.svelte](src/lib/components/chat/ContentRenderer/FloatingButtons.svelte)
- [src/lib/components/chat/Messages/CodeBlock.svelte](src/lib/components/chat/Messages/CodeBlock.svelte)
- [src/lib/components/chat/Messages/ContentRenderer.svelte](src/lib/components/chat/Messages/ContentRenderer.svelte)
- [src/lib/components/chat/Messages/Markdown.svelte](src/lib/components/chat/Messages/Markdown.svelte)
- [src/lib/components/chat/Messages/Markdown/AlertRenderer.svelte](src/lib/components/chat/Messages/Markdown/AlertRenderer.svelte)
- [src/lib/components/chat/Messages/Markdown/ConsecutiveDetailsGroup.svelte](src/lib/components/chat/Messages/Markdown/ConsecutiveDetailsGroup.svelte)
- [src/lib/components/chat/Messages/Markdown/MarkdownTokens.svelte](src/lib/components/chat/Messages/Markdown/MarkdownTokens.svelte)
- [src/lib/components/chat/Messages/StructuredOutputRenderer.svelte](src/lib/components/chat/Messages/StructuredOutputRenderer.svelte)
- [src/lib/components/chat/Messages/structuredOutput.ts](src/lib/components/chat/Messages/structuredOutput.ts)
- [src/lib/components/common/ToolCallDisplay.svelte](src/lib/components/common/ToolCallDisplay.svelte)
- [src/lib/utils/selectionToolbar.ts](src/lib/utils/selectionToolbar.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the message rendering pipeline in Open WebUI, which transforms raw chat data into interactive message trees, rich markdown documents, tool call displays, and multi-model comparison views. 

Detailed technical explanations for each sub-system are maintained in the respective child pages:
- **5.1 Response Message Component** — For details on `ResponseMessage.svelte` rendering, citations, code execution, and feedback integration, see [Response Message Component](#5.1).
- **5.2 Content Rendering Pipeline** — For details on `ContentRenderer.svelte`, `StructuredOutputRenderer.svelte`, artifacts, and structured outputs, see [Content Rendering Pipeline](#5.2).
- **5.3 Markdown Processing** — For details on GFM, KaTeX, mention/citation extensions, and code blocks using `Markdown.svelte` and `MarkdownTokens.svelte`, see [Markdown Processing](#5.3).
- **5.4 Code Block Execution** — For details on Pyodide/Jupyter execution and code editor components via `CodeBlock.svelte`, see [Code Block Execution](#5.4).
- **5.5 Multi-Model Response Display** — For details on side-by-side responses and merging, see [Multi-Model Response Display](#5.5).
- **5.6 Interactive Text Actions** — For details on text-to-speech, copying, editing, floating actions, and feedback interactions, see [Interactive Text Actions](#5.6).

---

## Architecture Overview

The message rendering pipeline starts when conversation history is processed into a message list. It delegates individual message rendering to routing components that handle user roles, model counts, and structured outputs [src/lib/components/chat/Messages/ContentRenderer.svelte:1-25](), [src/lib/components/chat/Messages/StructuredOutputRenderer.svelte:1-30]().

### Component Hierarchy and Code Entities

```mermaid
graph TB
    ContentRenderer["ContentRenderer.svelte"]
    Markdown["Markdown.svelte"]
    StructuredOutputRenderer["StructuredOutputRenderer.svelte"]
    ToolCallDisplay["ToolCallDisplay.svelte"]
    CodeBlock["CodeBlock.svelte"]
    
    ContentRenderer -->|"renders text"| Markdown
    ContentRenderer -->|"renders structured output"| StructuredOutputRenderer
    StructuredOutputRenderer -->|"renders tool calls"| ToolCallDisplay
    Markdown -->|"renders code snippets"| CodeBlock
```
Sources: `[src/lib/components/chat/Messages/ContentRenderer.svelte:22-25](), [src/lib/components/chat/Messages/StructuredOutputRenderer.svelte:12-14]()`

---

## Message History and Data Flow

The chat history is structured as a tree where messages reference their parent IDs (`parentId`). Structured output items and markdown lexer tokens are mapped into display items via helper utilities such as `buildOutputDisplayItems` [src/lib/components/chat/Messages/structuredOutput.ts:76-78]() before being rendered by `ContentRenderer.svelte` and `StructuredOutputRenderer.svelte` [src/lib/components/chat/Messages/ContentRenderer.svelte:80-82]().

### Message Parsing and Display Flow

```mermaid
graph TD
    RawContent["Raw Message Content"]
    StructuredOutput["OutputItem[] (structuredOutput.ts)"]
    BuildDisplay["buildOutputDisplayItems()"]
    Renderer["StructuredOutputRenderer.svelte"]
    Markdown["Markdown.svelte / CodeBlock.svelte"]
    
    RawContent --> StructuredOutput
    StructuredOutput --> BuildDisplay
    BuildDisplay --> Renderer
    Renderer -->|"markdown"| Markdown
```
Sources: `[src/lib/components/chat/Messages/structuredOutput.ts:76-78](), [src/lib/components/chat/Messages/StructuredOutputRenderer.svelte:76-76]()`

---

## Sub-Topics Overview

### 1. Response Message Component
Assistant replies are managed by response components that handle real-time streaming updates, tool call states, status histories, and user feedback buttons [src/lib/components/common/ToolCallDisplay.svelte:151-160](). 
For details, see [Response Message Component](#5.1).

### 2. Content Rendering Pipeline
The content rendering engine parses assistant outputs into structured elements via `ContentRenderer.svelte` and `StructuredOutputRenderer.svelte`, handling artifacts, structured tool results, and context compactions [src/lib/components/chat/Messages/ContentRenderer.svelte:32-76](), [src/lib/components/chat/Messages/structuredOutput.ts:97-104](). 
For details, see [Content Rendering Pipeline](#5.2).

### 3. Markdown Processing
Markdown rendering combines GitHub Flavored Markdown with KaTeX math rendering, mention parsing, custom footnote/citation extensions, and alert blocks configured in `Markdown.svelte` and `MarkdownTokens.svelte` [src/lib/components/chat/Messages/Markdown.svelte:1-31](), [src/lib/components/chat/Messages/Markdown/MarkdownTokens.svelte:36-49](). 
For details, see [Markdown Processing](#5.3).

### 4. Code Block Execution
Code blocks support syntax highlighting via `CodeBlock.svelte` and execution environments (such as Pyodide worker threads or Jupyter endpoints) directly inside the chat interface [src/lib/components/chat/Messages/CodeBlock.svelte:1-17], [src/lib/components/chat/Messages/CodeBlock.svelte:144-156](). 
For details, see [Code Block Execution](#5.4).

### 5. Multi-Model Response Display
When multiple models generate responses simultaneously, responses are organized for side-by-side comparison, branch navigation, and response merging. 
For details, see [Multi-Model Response Display](#5.5).

### 6. Interactive Text Actions
Users can perform various actions on rendered text, including text selection toolbars (`FloatingButtons.svelte`), copying to clipboard, text-to-speech synthesis, editing messages, and submitting feedback [src/lib/components/chat/ContentRenderer/FloatingButtons.svelte:32-46](). 
For details, see [Interactive Text Actions](#5.6).

**Sources:**  
`[src/lib/components/chat/Messages/CodeBlock.svelte:1-24]()`,  
`[src/lib/components/chat/Messages/Markdown/MarkdownTokens.svelte:36-49]()`,  
`[src/lib/components/chat/Messages/ContentRenderer.svelte:32-82]()`,  
`[src/lib/components/chat/Messages/Markdown.svelte:1-31]()`,  
`[src/lib/components/chat/ContentRenderer/FloatingButtons.svelte:32-46]()`,  
`[src/lib/components/common/ToolCallDisplay.svelte:151-160]()`,  
`[src/lib/components/chat/Messages/structuredOutput.ts:76-104]()`,  
`[src/lib/components/chat/Messages/StructuredOutputRenderer.svelte:76-76]()`

---

