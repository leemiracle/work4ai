<!-- source: DeepWiki mcp.deepwiki.com · repo wfcz10086/AI-automatically-generates-novels · page 7 Enhancement Tools · fetched 2026-11-12 -->

# Enhancement Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This page provides an overview of the enhancement tools in the AI Novel Writing Assistant. These tools extend the core functionality of the system, providing additional features that improve the novel writing experience. For detailed information on specific tools, see their dedicated pages: [Book Splitter](#7.1), [Prompt Editor](#7.2), [Mind Map Editor](#7.3), [Book Info Generator](#7.4), and [AI Optimizer](#7.5).

## Overview and Architecture

The enhancement tools are supplementary components that integrate with the core novel writing system to provide specialized functionality. They augment the primary writing workflow while maintaining a cohesive user experience.

### Enhancement Tools Integration Diagram

```mermaid
flowchart TD
    subgraph "Core System"
        PromptMgmt["Prompt Management System"]
        NovelStruct["Novel Structure Management"]
        ContentGen["Content Generation"]
        Backend["Flask Backend"]
    end

    subgraph "Enhancement Tools"
        ThemeSwitcher["Theme Switcher"]
        BookSplitter["Book Splitter"]
        ModeShortcuts["UI Mode & Shortcuts"]
        MindMap["Mind Map Editor"]
        KnowledgeBase["Knowledge Base"]
        PromptEditor["Prompt Editor"]
        BookInfo["Book Info Generator"]
    end

    User(["User"]) <--> UI["Web Interface"]
    UI <--> Backend
    UI <--> ThemeSwitcher
    UI <--> BookSplitter
    UI <--> ModeShortcuts
    UI <--> MindMap
    UI <--> KnowledgeBase
    UI <--> PromptEditor
    UI <--> BookInfo

    ThemeSwitcher -- "UI Appearance" --> UI
    ModeShortcuts -- "Interface Configuration" --> UI
    
    MindMap -- "Visual Structure Creation" --> NovelStruct
    BookInfo -- "Title & Summary Generation" --> NovelStruct
    
    PromptEditor -- "Prompt Preview & Editing" --> PromptMgmt
    KnowledgeBase -- "Reference Data" --> PromptMgmt
    
    BookSplitter -- "Text Analysis & Processing" --> ContentGen
```

Sources: README.md

## Key Enhancement Tools Overview

The system includes several enhancement tools that serve different purposes in the novel writing process:

| Tool | Purpose | Key Features |
|------|---------|--------------|
| Theme Switcher | Customize UI appearance | Light/dark themes, eye protection mode, custom colors |
| Book Splitter | Divide and analyze text | Split by sentence, paragraph, character count; preview |
| UI Mode & Shortcuts | Simplify interface and speed workflow | Professional/simple modes, keyboard shortcuts (Shift+L) |
| Mind Map Editor | Visual outline creation | Draggable mind map for outline/chapter generation |
| Knowledge Base | Store reference information | JSON storage, long text memory support |
| Prompt Editor | Review and modify prompts | Preview and edit all prompts before submission |
| Book Info Generator | Create book metadata | AI-powered title and summary generation |

Sources: README.md (lines 220-235)

## Enhancement Tools Data Flow

This diagram illustrates how data flows between enhancement tools and the core system:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Tools as "Enhancement Tools"
    participant Core as "Core System"
    participant AI as "AI API (DeepSeek)"

    User->>UI: Access enhancement tool
    
    alt Theme Switcher
        User->>Tools: Change theme setting
        Tools->>UI: Update CSS variables
        UI->>Tools: Store preference in localStorage
    else Book Splitter
        User->>Tools: Input text & splitting parameters
        Tools->>Core: Process text chunks
        Core->>AI: Submit for analysis/improvement
        AI->>Core: Return processed text
        Core->>Tools: Display results
        Tools->>User: Show split preview
    else Mind Map Editor
        User->>Tools: Create/modify mind map nodes
        Tools->>Core: Generate novel structure
        Core->>UI: Update outline/chapters
    else Knowledge Base
        User->>Tools: Add/edit knowledge entries
        Tools->>Core: Store in knowledge database
        Core->>Core: Include in prompt context
    else Prompt Editor
        User->>Tools: Modify prompt templates
        Tools->>Core: Update prompt system
        Core->>AI: Use in content generation
    else Book Info Generator
        User->>Tools: Request title/summary
        Tools->>Core: Prepare specialized prompt
        Core->>AI: Submit generation request
        AI->>Core: Return generated metadata
        Core->>Tools: Display results
        Tools->>User: Show title/summary options
    end
```

Sources: README.md

## Detailed Tool Descriptions

### Theme Switcher

The Theme Switcher allows customization of the application's appearance to match user preferences and improve readability during long writing sessions.

**Features:**
- Toggle between light and dark themes
- Eye protection mode with reduced blue light
- Custom theme color selection
- Automatic preference saving using localStorage

Sources: README.md (lines 230-234)

### Book Splitter

The Book Splitter tool provides intelligent text processing capabilities for analyzing and dividing existing content.

**Features:**
- Smart text segmentation by sentence, paragraph, or character count
- Preview functionality showing segment boundaries
- AI-powered analysis of text structure
- Support for batch processing of large documents

The tool is particularly useful for analyzing existing novels or breaking down large sections of generated content for further refinement.

Sources: README.md (lines 122-126)

### UI Mode & Shortcuts

This enhancement provides interface customization and workflow acceleration through different UI modes and keyboard shortcuts.

**Features:**
- Professional mode with all features visible
- Simple mode with reduced interface complexity
- Shift+L shortcut for quick access to frequently used terms
- Customizable keyboard shortcuts for common operations

The Shift+L functionality is especially useful for accessing predefined terms or phrases without interrupting the writing flow.

Sources: README.md (lines 13-14, 228)

### Mind Map Editor

The Mind Map Editor offers a visual approach to novel planning and outlining through an interactive node-based interface.

**Features:**
- Draggable mind map nodes for visual organization
- Hierarchical structure representation
- Direct generation of outlines and chapters from mind map
- Integration with the prompt system for AI-powered expansion

This tool provides an alternative to text-based outlining, making it easier to visualize complex story structures and relationships.

Sources: README.md (lines 8, 118-120)

### Knowledge Base

The Knowledge Base serves as a structured repository for story-related information that can be referenced throughout the writing process.

**Features:**
- JSON-based storage of reference information
- Support for long-text memory across chapters
- Integration with the prompt variable system
- Easy access during any stage of writing

The Knowledge Base helps maintain consistency across complex stories by providing a centralized location for world-building details, character information, and plot elements.

Sources: README.md (lines 10, 23-24)

### Prompt Editor

The Prompt Editor allows fine-grained control over the AI prompting system through template preview and modification.

**Features:**
- Preview of all prompts before submission to AI
- Template editing capabilities
- Integration with variable substitution system
- Version management for prompt templates

The editor gives users visibility into exactly what instructions are being sent to the AI model, allowing for better control and customization of the generation process.

Sources: README.md (lines 130-132)

### Book Info Generator

The Book Info Generator creates professional titles and summaries using AI assistance.

**Features:**
- Intelligent title generation based on novel content
- Summary/blurb creation that captures key selling points
- Multiple options to choose from
- Integration with novel metadata

This tool helps authors market their work by creating compelling book descriptions without requiring specialized copywriting skills.

Sources: README.md (lines 138-142)

## Technical Implementation Details

### Storage and Data Persistence

Enhancement tools store their data primarily using browser localStorage, with key prefixes that identify the specific tool:

```mermaid
graph TD
    subgraph "localStorage Keys"
        themePrefs["theme_preferences"]
        splitterSettings["splitter_settings"]
        uiMode["ui_mode"]
        mindMapData["mind_map_data"]
        knowledgeBase["knowledge_base"]
        promptTemplates["prompt_templates"]
        bookInfoHistory["book_info_history"]
    end

    subgraph "Core System Storage"
        novelData["novel_data"]
        configSettings["config_settings"]
    end

    themePrefs --> UI["UI Rendering"]
    splitterSettings --> BookSplitter["Book Splitter Tool"]
    uiMode --> UI
    mindMapData --> MindMap["Mind Map Editor"]
    knowledgeBase --> PromptSystem["Prompt System"]
    promptTemplates --> PromptSystem
    bookInfoHistory --> MetadataSystem["Metadata System"]
    
    novelData --> ContentSystem["Content Management"]
    configSettings --> SystemConfig["System Configuration"]
```

Sources: README.md (lines 236-240)

### User Workflow Integration

The enhancement tools are designed to integrate smoothly into different stages of the novel writing workflow:

```mermaid
flowchart TD
    Start([Start]) --> Settings["Configure Settings"]
    Settings --> CreateNovel["Create Novel"]
    CreateNovel --> GenerateMetadata["Generate Title/Summary"]
    GenerateMetadata --> CreateOutline["Create Outline"]
    CreateOutline --> CreateChapters["Create Chapters"]
    CreateChapters --> WriteContent["Write Content"]
    WriteContent --> Optimize["Optimize Content"]
    Optimize --> Export["Export Novel"]
    
    ThemeSwitcher["Theme Switcher"] -..-> Settings
    UIMode["UI Mode & Shortcuts"] -..-> Settings
    
    BookInfo["Book Info Generator"] -..-> GenerateMetadata
    
    MindMap["Mind Map Editor"] -..-> CreateOutline
    
    KBase["Knowledge Base"] -..-> CreateOutline
    KBase -..-> CreateChapters
    KBase -..-> WriteContent
    
    PromptEd["Prompt Editor"] -..-> CreateOutline
    PromptEd -..-> CreateChapters
    PromptEd -..-> WriteContent
    
    BookSplit["Book Splitter"] -..-> Optimize
```

Sources: README.md (lines 242-262)

## Best Practices for Enhancement Tools

To maximize the effectiveness of the enhancement tools:

1. **Configure the Knowledge Base** before starting a new novel to ensure consistent reference information is available throughout the writing process.

2. **Customize the UI mode** based on your experience level - professional mode for advanced users, simple mode for beginners.

3. **Use the Mind Map Editor** for initial brainstorming before moving to more structured outline creation.

4. **Configure keyboard shortcuts** (especially Shift+L) for frequently used terms to accelerate writing.

5. **Preview and customize prompts** via the Prompt Editor before generating critical content.

6. **Use the Book Splitter** to analyze existing novels in your genre to understand structural patterns.

7. **Generate multiple title and summary options** with the Book Info Generator and select the most compelling ones.

Sources: README.md

## Conclusion

The enhancement tools significantly extend the capabilities of the AI Novel Writing Assistant, providing specialized functionality for different aspects of the novel creation process. By leveraging these tools, authors can customize their experience, streamline their workflow, and produce higher quality content more efficiently.

For detailed information on specific enhancement tools, see their dedicated pages: [Book Splitter](#7.1), [Prompt Editor](#7.2), [Mind Map Editor](#7.3), [Book Info Generator](#7.4), and [AI Optimizer](#7.5).

Sources: README.md

---

