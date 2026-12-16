<!-- source: DeepWiki mcp.deepwiki.com · repo wfcz10086/AI-automatically-generates-novels · page 4 Prompt Management System · fetched 2026-11-12 -->

# Prompt Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/knowledge-base.js
- static/prompt-editor.js

</details>



The Prompt Management System is a core component of the AI Novel Writing Assistant that handles the creation, storage, and execution of prompts used to guide AI text generation. This document describes how prompts are structured, managed, and used throughout the application to generate novel content, from outlines to chapters to detailed text.

For information about the variable substitution mechanism used in prompts, see [Variable System](#4.1). For knowledge base integration, see [Knowledge Base](#4.2).

## System Overview

The Prompt Management System provides a structured approach to AI prompt engineering specifically tailored for novel writing. It organizes prompts by content type and generation context, manages variable substitution, and provides tools for prompt editing and refinement.

```mermaid
graph TD
    User["User"] --> WebUI["Web Interface"]
    WebUI --> PromptSystem["Prompt Management System"]
    PromptSystem --> FlaskBackend["Flask Backend"]
    FlaskBackend --> AIAPI["DeepSeek AI API"]
    
    subgraph "PromptManagementComponents"
        PromptTemplates["Prompt Templates Repository"]
        VariableSystem["Variable Substitution System"]
        PromptEditor["Prompt Editor Interface"]
        RightClickMenus["Context-Sensitive Menus"]
    end
    
    PromptSystem --> PromptTemplates
    PromptSystem --> VariableSystem
    PromptSystem --> PromptEditor
    PromptSystem --> RightClickMenus
    
    KnowledgeBase["Knowledge Base"] --> VariableSystem
```

Sources: [README.md:146-167]()</file>, [static/prompt-editor.js:1-60]()

## Prompt Hierarchy

The system maintains a multi-level hierarchy of prompts designed for different stages of the novel creation process:

```mermaid
graph TD
    PromptSystem["Prompt Management System"] --> OutlinePrompts["Outline Prompts"]
    PromptSystem --> ChapterPrompts["Chapter Prompts"]
    PromptSystem --> ContentPrompts["Content Prompts"]
    
    OutlinePrompts --> OutlineGeneration["generateOutline() function"]
    ChapterPrompts --> ChapterGeneration["generateChaptersFromOutline() function"]
    ContentPrompts --> ContentGeneration["generateContent() function"]
    
    subgraph "TemplateStorage"
        OutlinePromptConfig["#outline-prompt textarea"]
        ChapterPromptConfig["#chapter-prompt textarea"]
        ContentPromptConfig["#content-prompt textarea"]
    end
    
    OutlinePrompts --> OutlinePromptConfig
    ChapterPrompts --> ChapterPromptConfig
    ContentPrompts --> ContentPromptConfig
```

Sources: [README.md:148-176]()</file>, [static/prompt-editor.js:240-276]()

### Outline Prompts

Outline prompts are crafted to guide the AI in developing a comprehensive novel structure from a professional planning perspective. These prompts focus on story architecture, character development, and plot progression.

**Example Outline Prompt Structure:**
```
作为一名专业的网络小说策划，基于背景、人物、关系等信息设计...
1. 提炼核心冲突，设计多重矛盾
2. 设计3-5个重大转折点
3. 人物塑造要立体，性格鲜明
...
```

When a user clicks "Generate Outline", the `generateOutline()` function retrieves the outline prompt template, substitutes variables, and sends it to the AI.

Sources: [README.md:150-156]()</file>, [static/prompt-editor.js:240-245]()

### Chapter Prompts

Chapter prompts guide the AI in developing detailed structures for individual chapters based on the overall outline. These prompts focus on chapter-specific elements and progression.

**Example Chapter Prompt Structure:**
```
每章节包含：
- 核心看点
- 情节线索
- 感情线发展
- 伏笔设置
...
```

The `generateChaptersFromOutline()` function handles the process of retrieving chapter prompts, replacing variables (including the outline), and sending them to the AI.

Sources: [README.md:158-165]()</file>, [static/prompt-editor.js:254-258]()

### Content Prompts

Content prompts direct the AI in generating the actual narrative text for each chapter. These prompts emphasize writing techniques, sensory details, and narrative quality.

**Example Content Prompt Structure:**
```
多感官描写要求：
- 视觉：场景细节、人物表情
- 听觉：环境声音、语气语调
- 触觉：物理感受、温度变化
...
```

The `generateContent()` function manages content prompt processing, incorporating chapter-specific information before sending to the AI.

Sources: [README.md:167-175]()</file>, [static/prompt-editor.js:261-267]()

## Context Menu System

The Prompt Management System includes a sophisticated right-click menu system that provides context-specific operations for different content areas:

```mermaid
graph TD
    ContextMenuSystem["Right-Click Menu System"] --> OutlineMenu["Outline Menu"]
    ContextMenuSystem --> ChapterMenu["Chapter Menu"]
    ContextMenuSystem --> ContentMenu["Content Menu"]
    
    OutlineMenu --> OutlineMenuConfig["#outline-menu-config"]
    ChapterMenu --> ChapterMenuConfig["#chapter-menu-config"]
    ContentMenu --> ContentMenuConfig["#content-menu-config"]
    
    OutlineMenu --> OutlineOperations["Outline Operations"]
    ChapterMenu --> ChapterOperations["Chapter Operations"]
    ContentMenu --> ContentOperations["Content Operations"]
    
    subgraph "OutlineOptimizationOptions"
        O1["AI评分"]
        O2["深化冲突"]
        O3["增加伏笔"]
        O4["完善人物动机"]
        O5["强化感情线"]
        O6["优化节奏"]
        O7["扩充细节"]
        O8["提升高潮"]
    end
    
    subgraph "ChapterOptimizationOptions"
        C1["章节评分"]
        C2["深化情节"]
        C3["强化冲突"]
        C4["优化结构"]
        C5["增加细节"]
        C6["完善对话"]
        C7["设置伏笔"]
        C8["强化感情"]
    end
    
    subgraph "ContentOptimizationOptions"
        T1["文字评分"]
        T2["优化文笔"]
        T3["扩写对话"]
        T4["强化情感"]
        T5["添加细节"]
        T6["改写视角"]
        T7["去除说教"]
        T8["润色升华"]
    end
    
    OutlineOperations --> OutlineOptimizationOptions
    ChapterOperations --> ChapterOptimizationOptions
    ContentOperations --> ContentOptimizationOptions
```

When text is selected in a textarea, a right-click opens a context menu with optimization options. Each option uses a specific prompt template with the selected text inserted as a variable.

Sources: [README.md:177-209]()</file>, [static/prompt-editor.js:182-228]()

### Menu Configuration

Each context menu has a separate configuration that defines available operations and their corresponding prompts. These configurations are stored in hidden textarea elements in the HTML:

- Outline Menu: `#outline-menu-config`
- Chapter Menu: `#chapter-menu-config`
- Content Menu: `#content-menu-config`

When a menu action is selected, the `handleContextMenuAction()` function is called with the selected item information, which includes the operation name and prompt template.

Sources: [static/prompt-editor.js:233-237]()

### Menu Binding

The system automatically binds context menus to textarea elements in the DOM:

1. Static binding for the outline textarea
2. Dynamic binding for chapter outline and content textareas using a MutationObserver

This ensures that all textareas, including dynamically created ones, have access to the right-click menu functionality.

Sources: [static/prompt-editor.js:182-228]()

## Prompt Editor Interface

The Prompt Editor provides an intermediate UI layer that allows users to view and modify prompts before they are sent to the AI:

```mermaid
classDiagram
    class PromptEditor {
        +static currentTarget
        +static currentOperation
        +static selectedText
        +static modal
        +static initialized
        +static init()
        +static bindEventHandlers()
        +static bindTextAreaContextMenu()
        +static getVariableValues()
        +static show(operationType, promptTemplate, hasSelectedText)
        +static sendToGen()
        +static close()
    }
    
    class GenerationFunctions {
        generateOutline()
        regenerateOutline()
        generateChaptersFromOutline()
        generateContent()
        regenerateContent()
        handleContextMenuAction()
    }
    
    class BackendAPI {
        "/gen POST endpoint"
    }
    
    PromptEditor --> GenerationFunctions : "Overrides"
    PromptEditor --> BackendAPI : "Sends requests to"
```

The Prompt Editor intercepts all content generation requests, allowing users to review and edit prompts before they are sent to the AI.

Sources: [static/prompt-editor.js:1-383]()

### Component Structure

The Prompt Editor consists of:

1. A modal dialog with HTML structure for displaying and editing prompts
2. CSS styles for the modal interface
3. JavaScript functionality for handling events and managing the editor

Sources: [static/prompt-editor.js:11-159]()

### Editor Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant PE as "PromptEditor"
    participant VS as "Variable System"
    participant AI as "AI Backend"
    
    User->>UI: "Click generate button or menu item"
    UI->>PE: "Call show() with operation type and template"
    PE->>VS: "Call getVariableValues()"
    VS-->>PE: "Return variable values"
    PE->>PE: "Substitute variables in template"
    PE->>User: "Display editor with final prompt"
    User->>PE: "Edit prompt if needed"
    User->>PE: "Click 'Send to AI'"
    PE->>AI: "Send POST request to /gen endpoint"
    AI-->>PE: "Stream response"
    PE->>UI: "Update appropriate textarea"
    UI-->>User: "Show generated content"
```

Sources: [static/prompt-editor.js:292-382]()

### Key Functions

1. `init()`: Initializes the editor, adds HTML/CSS to the document, and binds events
2. `bindEventHandlers()`: Overrides default generation functions to intercept prompt requests
3. `show()`: Displays the editor with the current operation and prompt
4. `getVariableValues()`: Retrieves current values for variable substitution
5. `sendToGen()`: Sends the final prompt to the AI and handles the streaming response

Sources: [static/prompt-editor.js:161-377]()

## Variable System

The variable substitution system enables dynamic prompt creation by replacing placeholders with actual content from the novel:

| Variable | Description | Source |
|----------|-------------|--------|
| `${background}` | Novel background setting | `#background` textarea |
| `${characters}` | Character definitions | `#characters` textarea |
| `${relationships}` | Character relationships | `#relationships` textarea |
| `${plot}` | Plot structure | `#plot` textarea |
| `${style}` | Writing style | `#style` textarea |
| `${outline}` | Current outline | `#outline` textarea |
| `${chapter_outline}` | Current chapter outline | Chapter's `.chapter-outline` textarea |
| `${selected_text}` | Text selected for context menu | Selected text in textareas |

Variables are replaced in prompt templates before they are sent to the AI, allowing for context-aware prompts that incorporate information from other parts of the novel.

Sources: [README.md:210-219]()</file>, [static/prompt-editor.js:278-290]()

### Variable Replacement Process

```mermaid
flowchart TD
    PromptTemplate["Prompt Template with Variables"] --> VariableSystem["getVariableValues() Function"]
    VariableSystem --> PromptWithValues["Prompt with Values Substituted"]
    PromptWithValues --> FinalEditing["User Editing in Prompt Editor"]
    FinalEditing --> AIRequest["AI Request"]
    
    subgraph "VariableSources"
        TextAreas["Textarea Elements"]
        KnowledgeBase["Knowledge Base Data"]
        SelectedText["User Selected Text"]
    end
    
    VariableSystem --> VariableSources
```

The `getVariableValues()` function in the PromptEditor class retrieves the current values of all variables from their respective sources, which are then used to replace placeholders in the prompt template.

Sources: [static/prompt-editor.js:278-290](), [static/prompt-editor.js:305-313]()

## Knowledge Base Integration

The Knowledge Base provides structured storage for novel information and integrates with the Prompt Management System through the variable system:

```mermaid
graph TD
    KnowledgeBase["NovelKnowledgeBase Class"] --> KBData["Knowledge Base Data"]
    KBData --> Characters["Characters Array"]
    KBData --> WorldSettings["WorldSettings Array"]
    KBData --> Timeline["Timeline Array"]
    KBData --> PlotLines["PlotLines Array"]
    KBData --> Locations["Locations Array"]
    
    KnowledgeBase --> UpdatePlotTextArea["updatePlotTextArea() Function"]
    UpdatePlotTextArea --> PlotVariable["#plot Textarea"]
    PlotVariable --> VariableSystem["Variable System"]
    VariableSystem --> PromptTemplates["Prompt Templates"]
```

The Knowledge Base system stores structured information about novel elements and makes this information available to the Prompt Management System through the `#plot` textarea, which serves as a bridge between the two systems.

Sources: [static/knowledge-base.js:1-738]()

### Data Flow

1. Users create and edit entries in the Knowledge Base interface
2. The Knowledge Base updates the `#plot` textarea with the serialized data
3. When prompts are generated, the `${plot}` variable is replaced with the contents of the `#plot` textarea
4. This makes all Knowledge Base information available within prompts

Sources: [static/knowledge-base.js:724-733]()

## Usage Workflow

A typical workflow using the Prompt Management System proceeds as follows:

1. Configure base information (background, characters, relationships, etc.)
2. Generate an outline using the outline prompts
3. Create chapters from the outline using chapter prompts
4. Generate detailed content for each chapter using content prompts
5. Use right-click menus to optimize and refine specific sections of text

At each stage, the Prompt Management System handles prompt preparation, variable substitution, and interfacing with the AI backend.

Sources: [README.md:242-269]()

## Technical Implementation

The Prompt Management System is primarily implemented in client-side JavaScript with the following key components:

1. The `PromptEditor` class in [static/prompt-editor.js]() - Handles prompt editing and interaction
2. HTML textarea elements that store prompt templates
3. Context menu configurations for right-click operations
4. Integration with the `NovelKnowledgeBase` class for knowledge management

The system communicates with the backend through fetch requests to the `/gen` endpoint, which processes prompts and streams AI-generated content back to the client.

Sources: [static/prompt-editor.js:1-390]()

---

