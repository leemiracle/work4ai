<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 9 Streaming, Transcript & RLHF · fetched 2026-11-16 -->

# Streaming, Transcript & RLHF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/chat_edit_manager.py](src/controllers/chat_edit_manager.py)
- [src/services/document_chat_tool.py](src/services/document_chat_tool.py)
- [src/services/models/rlhf_models.py](src/services/models/rlhf_models.py)
- [src/services/rlhf_service.py](src/services/rlhf_service.py)
- [src/services/streaming/__init__.py](src/services/streaming/__init__.py)
- [src/services/streaming/block_boundary.py](src/services/streaming/block_boundary.py)
- [src/services/streaming/reasoning_filter.py](src/services/streaming/reasoning_filter.py)
- [src/services/streaming/render_update.py](src/services/streaming/render_update.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/services/transcript_renderer.py](src/services/transcript_renderer.py)
- [src/services/transcript_service.py](src/services/transcript_service.py)
- [src/views/streaming_markdown_browser.py](src/views/streaming_markdown_browser.py)

</details>



This section covers the technologies BinAssist uses to provide a responsive, interactive, and data-driven chat experience. This includes the incremental markdown rendering pipeline for real-time LLM responses, the structured transcript system for logging complex agentic workflows, and the Reinforcement Learning from Human Feedback (RLHF) service for capturing user quality signals.

## Streaming Markdown Rendering

BinAssist implements a high-performance streaming pipeline to display LLM output as it is generated. This pipeline minimizes UI flicker and ensures that complex markdown structures (like tables and code blocks) render correctly even when the underlying text is incomplete.

### Rendering Pipeline Architecture

The pipeline consists of several specialized components that transform a raw character stream into rich HTML:

1.  **`ReasoningFilter`**: Intercepts the stream to strip `<reasoning>` tags (used by models like DeepSeek or O1) and emits a "Thinking..." signal to the UI [src/services/streaming/reasoning_filter.py:13-31]().
2.  **`BlockBoundaryDetector`**: Analyzes the incoming markdown to find "stable" boundaries (e.g., completed paragraphs or closed code fences) [src/services/streaming/block_boundary.py:14-17]().
3.  **`StreamingMarkdownRenderer`**: Uses the boundaries to perform incremental HTML conversion, ensuring that the `markdown` library only processes complete blocks to avoid malformed HTML [src/services/streaming/streaming_renderer.py:189-202]().
4.  **`StreamingMarkdownBrowser`**: A specialized `QTextBrowser` that uses `QTextCursor.insertHtml()` for incremental updates, maintaining the user's scroll position and allowing for markdown-aware copy operations [src/views/streaming_markdown_browser.py:58-81]().

### Component Interaction

The following diagram illustrates how a raw chunk from an LLM provider flows through the rendering system to the user's screen.

**Streaming Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Stream (Chunks)"] --> B["ReasoningFilter"]
        B -->|"Content Only"| C["StreamingMarkdownRenderer"]
        B -->|"Signal"| D["UI Thinking Indicator"]
    end

    subgraph "Code Entity Space"
        C --> E["BlockBoundaryDetector"]
        E -->|"Stable Text"| F["RenderUpdate (INCREMENTAL)"]
        F --> G["StreamingMarkdownBrowser"]
        G -->|"QTextCursor.insertHtml()"| H["User View"]
    end

    subgraph "Persistence"
        G --> I["AnalysisDBService"]
    end
```
Sources: [src/services/streaming/reasoning_filter.py:13-31](), [src/services/streaming/streaming_renderer.py:189-215](), [src/views/streaming_markdown_browser.py:157-185]().

For details, see [Streaming Markdown Rendering](#9.1).

## Transcript System & RLHF Feedback

The Transcript System provides a structured audit log of all interactions, including user messages, assistant responses, tool calls, and agentic internal thoughts. The RLHF service complements this by allowing users to provide quality feedback on these interactions.

### Transcript Service & Rendering
The `TranscriptService` manages the persistence of `TranscriptEvent` objects in the `BNChatTranscriptEvents` table [src/services/transcript_service.py:24-31](). Unlike raw chat history, transcripts support complex event kinds:
*   `TOOL_CALL_REQUESTED` / `TOOL_CALL_COMPLETED`: Captures tool execution details [src/services/models/transcript_models.py:18-22]().
*   `TODO_UPDATED`: Tracks the ReAct agent's internal task list [src/services/transcript_renderer.py:71-72]().
*   `ARTIFACT_REF`: Handles large tool outputs by storing them as external files and providing a preview in the UI [src/services/transcript_service.py:129-135]().

The `TranscriptRenderer` converts these events into a rich HTML view, utilizing "Tool Cards" with expandable arguments and results [src/services/transcript_renderer.py:83-110]().

### RLHF Feedback Collection
The `RLHFService` provides a mechanism for users to upvote or downvote LLM responses. This feedback is stored in the `feedback` table within `analysis.db` along with the prompt, system message, and binary metadata [src/services/rlhf_service.py:25-51]().

**Transcript & RLHF Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["User Query"]
        AsstMsg["Assistant Response"]
        Feedback["Upvote/Downvote"]
    end

    subgraph "Code Entity Space"
        UserMsg --> TS["TranscriptService.append_event()"]
        AsstMsg --> TS
        TS --> T_DB[("BNChatTranscriptEvents Table")]
        
        Feedback --> RS["RLHFService.store_feedback()"]
        RS --> R_DB[("feedback Table")]
        
        TR["TranscriptRenderer"] --> T_DB
        TR --> UI["StreamingMarkdownBrowser"]
    end
```
Sources: [src/services/transcript_service.py:122-152](), [src/services/rlhf_service.py:101-136](), [src/services/transcript_renderer.py:16-34]().

### Document Integration
BinAssist supports a specialized tool, `ga_add_document`, which allows the LLM to generate standalone reports or summaries [src/services/document_chat_tool.py:11-27](). These documents are treated as new chat sessions and are integrated into the transcript and SymGraph synchronization workflows.

For details, see [Transcript System & RLHF Feedback](#9.2).

## Related Pages
*   **[Query Tab & ReAct Agent](#2.2)**: Describes the primary consumer of the streaming and transcript systems.
*   **[Analysis Database (analysis.db)](#7.1)**: Details the schema for transcript events and RLHF feedback storage.
*   **[SymGraph Collaboration Service](#8)**: Explains how documents generated via transcripts are shared.

---

