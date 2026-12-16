<!-- source: DeepWiki mcp.deepwiki.com · repo wfcz10086/AI-automatically-generates-novels · page 2 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/cs.css
- static/fix.js
- templates/index.html

</details>



This page documents the main web interface components and layout of the AI Novel Writing Assistant. The interface provides an integrated environment for authors to generate, edit, and optimize novel content using AI assistance.

For information about theme customization, see [Theme Customization](#2.1). For information about keyboard shortcuts, see [Mode Shortcuts](#2.2).

## Overview

The web interface of the AI Novel Writing Assistant follows a two-panel design optimized for a novel writing workflow. The interface provides authors with control over the AI generation process while maintaining an organized structure for content management.

```mermaid
graph TB
    User([User]) --- UI["Web Interface"]
    
    subgraph "Main Interface Panels"
        UI --> Settings["Settings Panel"]
        UI --> Content["Content Panel"]
    end
    
    subgraph "Settings Panel Components"
        Settings --> BasicSettings["Basic Settings"]
        Settings --> PromptConfig["Prompt Configuration"]
        Settings --> MenuConfig["Right-Click Menu Configuration"]
    end
    
    subgraph "Content Panel Components"
        Content --> OutlineSection["Outline Section"]
        Content --> ChapterGen["Chapter Generation Area"]
        Content --> ChaptersContainer["Chapters Container"]
    end
    
    subgraph "Enhancement Tools"
        UI --> ContextMenus["Context Menu System"]
        UI --> ThemeSwitcher["Theme Switcher"]
        UI --> BookSplitter["Book Splitter"]
        UI --> ModeShortcut["Mode Shortcuts"]
        UI --> KnowledgeBase["Knowledge Base"]
        UI --> PromptEditor["Prompt Editor"]
        UI --> MindMap["Mind Map Editor"]
        UI --> BookInfo["Book Info Generator"]
    end
```

Sources: [templates/index.html:21-359]()

## Interface Layout

The interface is divided into two primary panels:

1. **Settings Panel (Left)**: Contains all configuration options that control how the AI generates content
2. **Content Panel (Right)**: Where content is displayed, edited, and managed in a hierarchical structure

### Settings Panel

The Settings Panel includes three collapsible sections:

| Section | Purpose | HTML Element IDs |
|---------|---------|------------------|
| Basic Settings | Provides context to the AI about the novel | `background`, `characters`, `relationships`, `plot`, `style` |
| Prompt Configuration | Contains template prompts for content generation | `outline-prompt`, `chapter-prompt`, `content-prompt` |
| Right-Click Menu Configuration | Defines context menus for optimizing content | `outline-menu-config`, `chapter-menu-config`, `content-menu-config` |

```mermaid
graph TB
    Settings["Settings Panel"] --> BasicSettings["Basic Settings"]
    Settings --> PromptConfig["Prompt Configuration"] 
    Settings --> MenuConfig["Right-Click Menu Configuration"]
    
    BasicSettings --> Background["Novel Background<br/>(id: background)"]
    BasicSettings --> Characters["Character Settings<br/>(id: characters)"]
    BasicSettings --> Relationships["Character Relationships<br/>(id: relationships)"]
    BasicSettings --> KnowledgeBase["Knowledge Base<br/>(id: plot)"]
    BasicSettings --> Style["Writing Style<br/>(id: style)"]
    
    PromptConfig --> OutlinePrompt["Outline Prompt<br/>(id: outline-prompt)"]
    PromptConfig --> ChapterPrompt["Chapter Prompt<br/>(id: chapter-prompt)"]
    PromptConfig --> ContentPrompt["Content Prompt<br/>(id: content-prompt)"]
    
    MenuConfig --> OutlineMenu["Outline Menu Config<br/>(id: outline-menu-config)"]
    MenuConfig --> ChapterMenu["Chapter Menu Config<br/>(id: chapter-menu-config)"]
    MenuConfig --> ContentMenu["Content Menu Config<br/>(id: content-menu-config)"]
```

Sources: [templates/index.html:22-313]()

### Content Panel

The Content Panel follows a hierarchical structure that mirrors the novel creation process:

| Section | Purpose | HTML Element IDs |
|---------|---------|------------------|
| Outline Section | Contains the novel's overall structure | `outline` |
| Chapter Generation Area | Temporary area for processing AI-generated chapter outlines | `chapter-temp-container`, `chapter-temp-content` |
| Chapters Container | Holds individual chapter sections with outlines and content | `chapters-container`, `chapters` |

Sources: [templates/index.html:317-358]()

## Key Components

### Basic Settings

The Basic Settings section contains five textarea fields that provide context to the AI:

```mermaid
graph LR
    BasicSettings["Basic Settings Section"] --> Background["Novel Background"]
    BasicSettings --> Characters["Character Settings"]
    BasicSettings --> Relationships["Character Relationships"]
    BasicSettings --> KnowledgeBase["Knowledge Base"]
    BasicSettings --> Style["Writing Style"]
```

Each field stores information that will be substituted into prompts using variables like `${background}` or `${characters}`.

Sources: [templates/index.html:24-39]()

### Prompt Configuration

The Prompt Configuration section contains templates that guide the AI in generating different types of content:

| Prompt Type | Purpose | Variable Substitution |
|-------------|---------|------------------------|
| Outline Prompt | Generates the novel's overall structure | `${background}`, `${characters}`, `${relationships}`, `${plot}`, `${style}` |
| Chapter Prompt | Creates detailed chapter outlines | All basic settings + `${outline}` |
| Content Prompt | Generates narrative text for chapters | All basic settings + `${outline}` + `${chapter_outline}` |

Sources: [templates/index.html:42-195]()

### Right-Click Menu Configuration

This section contains JSON configurations that define context-sensitive menus for different content types:

```mermaid
graph TB
    RightClick["Right-Click Menu System"] --> OutlineMenu["Outline Menu"]
    RightClick --> ChapterMenu["Chapter Menu"]
    RightClick --> ContentMenu["Content Menu"]
    
    OutlineMenu --> OutlineMenuItems["Menu Items:<br/>- AI Scoring<br/>- Deepen Conflict<br/>- Add Foreshadowing<br/>- Improve Character Motivation<br/>- Strengthen Emotional Arc<br/>- Optimize Pacing<br/>- Add Details<br/>- Enhance Climax"]
    
    ChapterMenu --> ChapterMenuItems["Menu Items:<br/>- AI Scoring<br/>- Deepen Plot<br/>- Strengthen Conflict<br/>- Optimize Structure<br/>- Add Details<br/>- Improve Dialogue<br/>- Add Foreshadowing<br/>- Strengthen Emotions"]
    
    ContentMenu --> ContentMenuItems["Menu Items:<br/>- AI Scoring<br/>- Improve Prose<br/>- Expand Dialogue<br/>- Strengthen Emotions<br/>- Add Details<br/>- Rewrite Perspective<br/>- Remove Exposition<br/>- Enhance Literary Quality"]
```

Each menu item is defined with a name and a prompt template that's used when the user selects that option.

Sources: [templates/index.html:198-312]()

### Outline Section

The Outline Section displays the AI-generated novel outline and provides buttons for key actions:

| Button | Function | JavaScript Function |
|--------|----------|---------------------|
| Generate Outline | Creates a new outline | `generateOutline()` |
| Rewrite Outline | Regenerates the outline | `regenerateOutline()` |
| Generate Chapters from Outline | Creates chapter outlines | `generateChaptersFromOutline()` |
| Reset All Content | Clears all content | `resetAll()` |

Sources: [templates/index.html:319-328](), [templates/index.html:500-521](), [templates/index.html:523-560]()

### Chapter Generation Area

This area is initially hidden and shows temporary chapter generation output:

| Button | Function | JavaScript Function |
|--------|----------|---------------------|
| Split into Chapters | Divides content into chapters | `splitIntoChapters()` |
| Clear Content | Removes all content | `clearTempContent()` |
| Hide Area | Collapses this section | `hideTempContainer()` |

Sources: [templates/index.html:331-347](), [templates/index.html:562-602]()

### Chapters Container

This section displays individual chapters with controls for each:

| Button | Function | JavaScript Function |
|--------|----------|---------------------|
| New Chapter | Adds an empty chapter | `addChapter()` |
| Reset All Chapters | Removes all chapters | `resetChapters()` |
| Generate Content | Creates content for a chapter | `generateContent()` |
| Rewrite Content | Regenerates chapter content | `regenerateContent()` |
| Reset Content | Clears a chapter's content | `resetChapterContent()` |
| Delete Chapter | Removes a specific chapter | `deleteChapter()` |

Sources: [templates/index.html:349-357](), [templates/index.html:654-688](), [templates/index.html:605-630]()

## Context Menu System

The right-click menu system provides context-sensitive AI optimization options:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface Elements"
    participant CM as "Context Menu (context-menu)"
    participant PM as "Preview Modal (preview-modal)"
    participant Backend as "Flask Backend"
    
    User->>UI: Right-click on selected text
    UI->>CM: Call showContextMenu(event, config, target)
    CM->>UI: Display menu options
    User->>CM: Select optimization option
    CM->>PM: Call handleContextMenuAction(item)
    PM->>UI: Display "generating content" message
    PM->>Backend: Send optimization prompt
    Backend->>PM: Stream response
    PM->>UI: Update preview content
    User->>PM: Click "Apply" or "Cancel"
    alt User clicks "Apply"
        PM->>UI: Replace selected text with optimized version
        UI->>UI: Call saveState()
    else User clicks "Cancel"
        PM->>UI: Close preview modal
    end
```

The right-click menu system is implemented through several key JavaScript functions:

| Function | Purpose |
|----------|---------|
| `showContextMenu()` | Displays the context menu at the cursor position |
| `handleContextMenuAction()` | Processes the selected optimization option |
| `applyChanges()` | Replaces the selected text with the optimized version |
| `closePreview()` | Closes the preview modal without applying changes |

Sources: [templates/index.html:788-891](), [templates/index.html:1038-1074]()

## User Workflow

The typical workflow for creating a novel with this interface follows these steps:

```mermaid
graph TD
    A["1. Enter basic settings<br/>(background, characters, etc.)"] --> B["2. Customize prompts if needed"]
    B --> C["3. Generate novel outline"]
    C --> D["4. Review and edit outline"]
    D --> E["5. Generate chapter outlines"]
    E --> F["6. Split into individual chapters"]
    F --> G["7. Generate content for each chapter"]
    G --> H["8. Use right-click menu to optimize content"]
    H --> I["9. Edit and finalize novel"]
```

This workflow is supported by the hierarchical structure of the interface, which guides users through the novel creation process from outline to finished content.

Sources: [templates/index.html:500-911]()

## Enhancement Tools

The interface includes several enhancement tools that extend its functionality:

| Tool | JavaScript File | Purpose |
|------|-----------------|---------|
| Theme Switcher | `theme-switcher.js` | Customizes the appearance of the interface |
| Book Splitter | `book-splitter.js` | Divides large blocks of text into chapters |
| Mode Shortcuts | `mode-shortcut.js` | Provides keyboard shortcuts for common actions |
| Prompt Editor | `prompt-editor.js` | Allows advanced editing of AI prompts |
| Knowledge Base | `knowledge-base.js` | Manages reference information for the novel |
| Mind Map Editor | `mind.js` | Visually organizes novel elements |
| Book Info Generator | `bookinfo.js` | Creates book titles and summaries |

These tools are loaded as JavaScript modules that integrate with the main interface.

Sources: [templates/index.html:1076-1085]()

## Local Storage and State Management

The interface automatically saves all content and settings to the browser's localStorage:

| Function | Purpose |
|----------|---------|
| `saveState()` | Stores current UI state in localStorage |
| `loadState()` | Retrieves and applies saved state from localStorage |
| `debouncedSave()` | Optimized version that prevents excessive saving |

This allows users to:
- Continue working across sessions
- Recover from accidental closures
- Synchronize content across multiple tabs

Sources: [templates/index.html:373-423](), [templates/index.html:426-498](), [templates/index.html:987-997]()

## Responsive Design

The interface includes responsive design features to adapt to different screen sizes:

- Flexible two-panel layout
- Collapsible sections for settings
- Responsive buttons and controls
- Mobile-friendly adjustments for smaller screens

CSS media queries handle layout changes for different viewport sizes.

Sources: [static/cs.css:32-36](), [static/cs.css:178-192](), [static/cs.css:561-571]()

## UI Enhancement Features

The interface includes several enhancements for usability:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Collapsible Textareas | `fix.js` | Reduces visual clutter by allowing textareas to be collapsed |
| Auto-resize Textareas | JavaScript event handlers | Automatically adjusts textarea height to content |
| Save Indicators | `showSavedIndicator()` | Provides visual feedback when content is saved |
| Error Handling | `handleError()` | Displays user-friendly error messages |

Sources: [static/fix.js:3-136](), [templates/index.html:971-974](), [templates/index.html:976-985](), [templates/index.html:964-968]()

## Summary

The User Interface of the AI Novel Writing Assistant provides a comprehensive environment for novel creation with AI assistance. Its two-panel design, hierarchical content structure, and context-sensitive optimization tools guide users through the novel writing process from initial concept to finished content.

The interface balances powerful AI generation capabilities with user control, allowing authors to leverage AI assistance while maintaining creative direction over their work.

---

