<!-- source: DeepWiki mcp.deepwiki.com · repo MaoXiaoYuZ/Long-Novel-GPT · page 4 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- core/frontend.py
- frontend/index.html
- prompts/text-plot-examples.yaml

</details>



## Overview

This page documents the user interfaces provided by the Long-Novel-GPT system. The system offers two distinct interfaces for interacting with the novel generation capabilities, each with its own approach to facilitating the creation of long-form narratives.

For information about the backend API that these interfaces communicate with, see [Backend API](#6). For details on LLM integration that powers the generation, see [LLM Integration](#3).

## Interface Architecture

The Long-Novel-GPT system provides two primary user interfaces:

```mermaid
graph TD
    User["User"]
    
    subgraph "User Interfaces"
        GradioUI["Gradio Interface<br>(Python-based)"]
        WebUI["Web Interface<br>(HTML/JS-based)"]
    end
    
    subgraph "Backend Services"
        Backend["call_write/call_accept<br>Backend API"]
        Writers["Novel Writers<br>(Outline/Plot/Draft)"]
        LLM["LLM API Layer"]
    end
    
    User -->|"Interacts with"| GradioUI
    User -->|"Interacts with"| WebUI
    
    GradioUI -->|"Processes requests"| Backend
    WebUI -->|"API calls"| Backend
    
    Backend -->|"Orchestrates"| Writers
    Writers -->|"Generates content via"| LLM
```

Both interfaces support the three-stage novel generation workflow (outline, plot, draft) and provide mechanisms for user feedback and iteration, but with different interaction models and implementation approaches.

Sources: [core/frontend.py:1-434](), [frontend/index.html:1-152]()

## Gradio Interface

The Gradio interface provides a streamlined experience with real-time updates and interactive elements, implemented using the Gradio Python library.

### Components and Layout

```mermaid
graph TD
    subgraph "Gradio Interface Components"
        Idea["idea_textbox<br>Novel Idea Input"]
        Examples["gr.Examples<br>Sample Ideas"]
        ModeBtns["Mode Buttons<br>(outline_btn/chapters_btn/draft_btn)"]
        Progress["progress_md<br>Progress Display"]
        TextContent["text_md<br>Generated Content"]
        PromptPreview["Prompt Preview<br>Accordion"]
        ActionRow["Action Controls Row"]
        SuggestionInput["suggestion_textbox<br>Feedback Input"]
    end
    
    subgraph "Action Controls"
        RewriteBtn["rewrite_all_button<br>Start Writing"]
        SuggestionDD["suggestion_dropdown<br>Suggestion Templates"]
        QuoteCheckbox["quote_checkbox<br>Quote Toggle"]
        ChunkLength["chunk_length_dropdown<br>Window Size"]
        AcceptBtn["accept_button<br>Accept Changes"]
        PauseBtn["pause_button<br>Pause/Continue"]
        StopBtn["stop_button<br>Cancel"]
        FlashBtn["flash_button<br>Refresh UI"]
    end
    
    Idea -->|"Feeds into"| ModeBtns
    Examples -->|"Populates"| Idea
    ModeBtns -->|"Updates"| Progress
    ModeBtns -->|"Updates"| TextContent
    SuggestionDD -->|"Populates"| SuggestionInput
    ActionRow -->|"Contains"| RewriteBtn
    ActionRow -->|"Contains"| SuggestionDD
    ActionRow -->|"Contains"| QuoteCheckbox
    ActionRow -->|"Contains"| ChunkLength
    RewriteBtn -->|"Triggers"| TextContent
    AcceptBtn -->|"Confirms"| TextContent
```

Sources: [core/frontend.py:39-106](), [core/frontend.py:123-134]()

### Key Features

1. **Novel Idea Input**: Text area for entering the initial concept with preset examples
2. **Three-Stage Creation Process**:
   - Outline creation button: Structures the novel
   - Chapters/plot button: Develops detailed chapter contents
   - Draft generation button: Creates full prose text
3. **Interactive Content Display**: 
   - Shows generation progress in real-time
   - Provides access to prompt previews
   - Supports quoting from existing text
4. **Iterative Refinement Tools**:
   - Feedback/suggestion input area
   - Context window size selection
   - Accept/Pause/Cancel controls

Sources: [core/frontend.py:77-93](), [core/frontend.py:184-191]()

### Writer State Management

The Gradio interface maintains a complex state object that tracks the creation process:

```mermaid
graph TD
    subgraph "writer_state Structure"
        WriterState["writer_state<br>(Main State Object)"]
        CurrentW["current_w<br>Active Writer Mode"]
        OutlineW["outline_w<br>Outline Writer Data"]
        ChaptersW["chapters_w<br>Plot Writer Data"]
        DraftW["draft_w<br>Draft Writer Data"]
        ControlFlags["Control Flags<br>(pause/cancel)"]
        PromptHistory["prompt_outputs<br>Prompt History"]
    end
    
    WriterState -->|"Contains"| CurrentW
    WriterState -->|"Contains"| OutlineW
    WriterState -->|"Contains"| ChaptersW
    WriterState -->|"Contains"| DraftW
    WriterState -->|"Contains"| ControlFlags
    WriterState -->|"Contains"| PromptHistory
    
    subgraph "Writer Data Structure"
        XContent["x<br>Input Content"]
        YContent["y<br>Generated Content"]
        ChunkLength["y_chunk_length<br>Window Size"]
        ApplyChunks["apply_chunks<br>Pending Changes"]
    end
    
    OutlineW & ChaptersW & DraftW -->|"Contains"| XContent
    OutlineW & ChaptersW & DraftW -->|"Contains"| YContent
    OutlineW & ChaptersW & DraftW -->|"Contains"| ChunkLength
    OutlineW & ChaptersW & DraftW -->|"Contains"| ApplyChunks
```

This state can be persisted via save/load functionality (when enabled) to allow sessions to be resumed.

Sources: [core/frontend.py:44-76](), [core/frontend.py:53-75]()

### Interaction Flow

The interface handles user interactions through a series of event handlers:

1. **Initialization Flow**:
   - `on_init_outline()`: Sets up initial writer state when creating a new outline
   - `init_chapters_w()`: Prepares for chapter/plot creation
   - `init_draft_w()`: Prepares for draft generation

2. **Generation Flow**:
   - `_on_write_all()`: Main function that handles content generation
   - `on_auto_write_all()`: Automated generation handler
   - `on_write_all()`: Handles manual generation with user suggestions

3. **Review Flow**:
   - `on_accept_write()`: Processes acceptance of generated content
   - `on_copy_handle()`: Manages text selection for quotes
   - `toggle_pause()`: Controls pausing of generation

4. **UI Update Flow**:
   - `flash_interface()`: Updates all UI elements based on writer state
   - `on_select_suggestion()`: Updates suggestion text when template selected

Sources: [core/frontend.py:279-424]()

## Web Interface

The web interface provides a more traditional web application experience with focus on content editing and visualization.

### Structure and Components

```mermaid
graph TD
    subgraph "Web Interface Components"
        Header["Header<br>Title & Description"]
        ModeSelection["mode-tabs<br>Navigation Tabs"]
        ChapterSelection["chapter-selection<br>Chapter Dropdown"]
        PromptSection["prompt-section<br>Input Controls"]
        GuideSection["guide-section<br>User Instructions"]
        ExamplesSection["examples-section<br>Sample Ideas"]
        ContentSection["content-section<br>Main Editing Area"]
    end
    
    subgraph "Prompt Section Details"
        ActionBtn["action-btn<br>Start Creation"]
        ShowPromptBtn["show-prompt-btn<br>View Prompt"]
        BatchActions["batch-actions<br>Bulk Operations"]
        DropdownGroup["dropdown-group<br>Selection Controls"]
        PromptInput["prompt-input<br>Text Area"]
    end
    
    subgraph "Content Section Details"
        ColumnHeaders["column-headers<br>Section Labels"]
        LeftColumn["left-header<br>Input Column"]
        RightColumn["right-header<br>Output Column"]
        ChunkContainer["chunkContainer<br>Content Blocks"]
    end
    
    Header --> ModeSelection
    ModeSelection -->|"Controls visibility of"| ContentSection
    ChapterSelection -->|"Filters"| ContentSection
    PromptSection -->|"Controls"| ContentSection
    
    PromptSection --> ActionBtn
    PromptSection --> ShowPromptBtn
    PromptSection --> BatchActions
    PromptSection --> DropdownGroup
    PromptSection --> PromptInput
    
    ContentSection --> ColumnHeaders
    ColumnHeaders --> LeftColumn
    ColumnHeaders --> RightColumn
    ContentSection --> ChunkContainer
```

Sources: [frontend/index.html:1-152]()

### Key Features

1. **Mode-based Navigation**:
   - Tab interface for switching between workflow stages
   - Chapter selection for navigating novel sections

2. **Prompt Controls**:
   - Action button to start generation
   - Template selection dropdown
   - Context window size selector
   - Batch operation buttons for bulk editing

3. **Content Visualization**:
   - Two-column layout showing input and output
   - Chunk-based content display
   - Copy functionality for exporting content

4. **User Guidance**:
   - Collapsible guide with usage instructions
   - Example creative prompts

Sources: [frontend/index.html:24-57](), [frontend/index.html:58-84](), [frontend/index.html:129-146]()

### Content Editing Model

The web interface uses a chunk-based editing model that divides novel content into manageable sections:

```mermaid
sequenceDiagram
    participant User
    participant ModeTab as "Mode Tabs"
    participant ChapterSelect as "Chapter Select"
    participant PromptControls as "Prompt Controls"
    participant ChunkDisplay as "Chunk Container"
    participant Backend as "Backend API"
    
    User->>ModeTab: Select mode (outline/plot/draft)
    ModeTab->>ChunkDisplay: Update display format
    User->>ChapterSelect: Select chapter to edit
    ChapterSelect->>ChunkDisplay: Load chapter content
    
    User->>ChunkDisplay: Select content chunk(s)
    ChunkDisplay->>User: Highlight selected chunks
    User->>PromptControls: Enter feedback/suggestion
    User->>PromptControls: Click "Start Creation"
    
    PromptControls->>Backend: Send generation request
    Backend->>ChunkDisplay: Return updated content
    ChunkDisplay->>User: Show pending changes
    User->>PromptControls: Click "Accept" button
    PromptControls->>Backend: Confirm changes
    Backend->>ChunkDisplay: Apply final content
    ChunkDisplay->>User: Display updated text
```

The interface allows for:
- Selection of individual or multiple chunks
- Targeted generation for specific sections
- Batch operations on selected chunks
- Progressive refinement of content

Sources: [frontend/index.html:58-84](), [frontend/index.html:129-146]()

## Common Interface Patterns

Despite their implementation differences, both interfaces share common patterns that reflect the core workflow of Long-Novel-GPT:

### Three-Stage Novel Generation

Both interfaces implement the same progression through novel creation stages:

| Stage | Purpose | Input | Output |
|-------|---------|-------|--------|
| Outline | Define structure | Novel idea | Chapter list and summaries |
| Plot | Develop narrative | Outline | Detailed plot for each chapter |
| Draft | Generate prose | Plot elements | Full narrative text |

### Chunk-Based Processing

Both interfaces divide text into manageable chunks to:
- Maintain context within LLM token limits
- Enable selective regeneration
- Allow focused user feedback
- Support incremental acceptance

### Suggestion-Based Iteration

Both interfaces allow users to guide generation through:
- Template-based suggestions
- Custom feedback prompts
- Content quoting and references

### Progressive Visualization

Both interfaces display:
- Current stage of the novel creation process
- Generation progress in real-time
- Pending changes before acceptance
- Accepted versus draft content

Sources: [core/frontend.py:185-205](), [frontend/index.html:24-39]()

## Implementation Details

### Gradio Interface Implementation

The Gradio interface is implemented in Python using:
- `gradio` library for UI components
- Event handlers for user interactions
- State management for session persistence
- Streaming updates for real-time feedback

Key functions that coordinate the UI include:
- `flash_interface()`: Updates UI elements based on writer state
- `_on_write_all()`: Core function for content generation
- `on_accept_write()`: Processes acceptance of changes
- `process_writer_to_backend()`: Prepares data for backend API

Sources: [core/frontend.py:193-251](), [core/frontend.py:279-386]()

### Web Interface Implementation

The web interface uses:
- HTML/CSS for structure and styling
- JavaScript modules for dynamic behavior
- Browser DOM for real-time updates
- Fetch API for backend communication

Key JavaScript modules include:
- `content_section.js`: Manages content display and editing
- `prompt_section.js`: Handles prompt input and processing
- `chat_messages.js`: Displays message interactions

Sources: [frontend/index.html:148-151]()

## Summary

The Long-Novel-GPT system provides two complementary user interfaces:

1. **Gradio Interface**: A Python-based, real-time interface with integrated state management, ideal for quick iterations and seamless feedback loops.

2. **Web Interface**: A traditional web application with a more structured editing approach, supporting detailed visualization and precise content manipulation.

Both interfaces implement the core novel generation workflow while offering different interaction models to accommodate various user preferences and use cases.

---

