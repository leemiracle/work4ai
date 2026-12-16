<!-- source: DeepWiki mcp.deepwiki.com · repo wfcz10086/AI-automatically-generates-novels · page 6 Right-Click Menu System · fetched 2026-11-12 -->

# Right-Click Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



The Right-Click Menu System provides context-sensitive optimization options for writers throughout the novel creation process. This system enables users to select text in various areas of the application and access AI-powered enhancement tools through a customizable right-click menu. Each writing context (outline, chapter, and content) has its own specialized set of optimization options that help improve quality and coherence.

For information about overall AI integration, see [Backend System](#3), and for details about prompt management, see [Prompt Management System](#4).

## System Overview

The Right-Click Menu System consists of three primary components:

1. **Menu Configuration**: JSON-based configurations that define available actions for each context
2. **Context Menu Interface**: The UI element that appears on right-click with text selection
3. **Action Processing**: Handling menu selections, generating AI responses, and applying changes

```mermaid
flowchart TB
    subgraph "User Actions"
        TextSelection["Text Selection"]
        RightClick["Right-Click Event"]
        SelectMenuItem["Select Menu Item"]
        PreviewResponse["Preview AI Response"]
        ApplyChanges["Apply or Cancel Changes"]
    end

    subgraph "System Components"
        MenuConfig["Menu Configuration"]
        ContextMenu["Context Menu"]
        AIActionHandler["AI Action Handler"]
        PreviewModal["Preview Modal"]
    end

    subgraph "External Systems"
        AIBackend["AI Backend (/gen endpoint)"]
        StateStorage["Local Storage"]
    end

    TextSelection --> RightClick
    RightClick --> ContextMenu
    MenuConfig --> ContextMenu
    SelectMenuItem --> AIActionHandler
    AIActionHandler --> AIBackend
    AIBackend --> PreviewModal
    PreviewModal --> PreviewResponse
    PreviewResponse --> ApplyChanges
    ApplyChanges --> StateStorage

    class MenuConfig,ContextMenu,AIActionHandler,PreviewModal primary
```

Sources: [templates/index.html:361-369](), [templates/index.html:788-893]()

## Menu Configuration System

The Right-Click Menu System uses three separate JSON configurations for different writing contexts. Each configuration defines a set of menu items that appear when users right-click on selected text in specific areas.

### Configuration Structure

Each menu configuration follows this JSON structure:

```
{
    "menu": [
        {
            "name": "Menu Item Name",
            "prompt": "AI prompt template with ${variables}"
        },
        ...
    ]
}
```

The menu items appear in the order defined, and each item includes:
- A `name` displayed in the context menu
- A `prompt` template that supports variable substitution to communicate with the AI

### Context-Specific Menus

The system defines three separate menu configurations for different writing contexts:

| Context | Element ID | Purpose |
|---------|------------|---------|
| Outline | `outline-menu-config` | Optimize story structure and major plot elements |
| Chapter | `chapter-menu-config` | Enhance chapter-level narrative and scene planning |
| Content | `content-menu-config` | Improve prose quality, dialogue, and descriptions |

Each context has different optimization options tailored to that specific level of writing.

Sources: [templates/index.html:197-313]()

## Menu Configuration Details

### Outline Menu Options

The outline menu provides tools for improving the overall story structure:

| Option | Purpose | Prompt Variables Used |
|--------|---------|------------------------|
| AI评分 (AI Scoring) | Evaluate outline quality (100-point scale) | `${selected_text}`, `${background}` |
| 深化冲突 (Deepen Conflict) | Enhance dramatic tension | `${background}`, `${characters}`, `${selected_text}` |
| 增加伏笔 (Add Foreshadowing) | Create subtle plot hints | `${plot}`, `${selected_text}` |
| 完善人物动机 (Improve Character Motivations) | Strengthen character reasoning | `${characters}`, `${relationships}`, `${selected_text}` |
| 强化感情线 (Strengthen Emotional Arcs) | Enhance relationship development | `${relationships}`, `${selected_text}` |
| 优化节奏 (Optimize Pacing) | Balance story rhythm | `${selected_text}` |
| 扩充细节 (Expand Details) | Add rich world-building elements | `${background}`, `${selected_text}` |
| 提升高潮 (Enhance Climax) | Make pivotal moments more impactful | `${selected_text}` |

### Chapter Menu Options

The chapter menu focuses on improving individual chapter structure:

| Option | Purpose | Prompt Variables Used |
|--------|---------|------------------------|
| AI评分 (AI Scoring) | Evaluate chapter quality | `${selected_text}`, `${outline}` |
| 深化情节 (Deepen Plot) | Enhance chapter events | `${outline}`, `${relationships}`, `${selected_text}` |
| 强化冲突 (Strengthen Conflict) | Create more dramatic tension | `${characters}`, `${selected_text}` |
| 优化结构 (Optimize Structure) | Improve chapter organization | `${selected_text}` |
| 增加细节 (Add Details) | Enhance scene descriptions | `${background}`, `${selected_text}` |
| 完善对话 (Improve Dialogue) | Make conversations more natural | `${relationships}`, `${selected_text}` |
| 设置伏笔 (Set Foreshadowing) | Add subtle hints for future events | `${plot}`, `${selected_text}` |
| 强化感情 (Strengthen Emotions) | Enhance emotional impact | `${relationships}`, `${selected_text}` |

### Content Menu Options

The content menu provides tools for improving prose quality:

| Option | Purpose | Prompt Variables Used |
|--------|---------|------------------------|
| AI评分 (AI Scoring) | Evaluate writing quality | `${selected_text}`, `${style}` |
| 优化文笔 (Optimize Writing) | Improve prose quality | `${style}`, `${selected_text}` |
| 扩写对话 (Expand Dialogue) | Enhance conversations | `${characters}`, `${relationships}`, `${selected_text}` |
| 强化情感 (Strengthen Emotions) | Make emotions more vivid | `${relationships}`, `${selected_text}` |
| 添加细节 (Add Details) | Enhance sensory descriptions | `${background}`, `${selected_text}` |
| 改写视角 (Rewrite Perspective) | Change narrative viewpoint | `${selected_text}` |
| 去除说教 (Remove Exposition) | Make text more natural | `${selected_text}` |
| 润色升华 (Polish and Elevate) | Improve literary quality | `${plot}`, `${selected_text}` |

Sources: [templates/index.html:200-236](), [templates/index.html:238-274](), [templates/index.html:276-312]()

## Technical Implementation

### Right-Click Event Handling

The right-click menu system is initialized by binding context menu events to the appropriate text areas:

```mermaid
sequenceDiagram
    participant User
    participant DOM as "DOM Elements"
    participant EventHandlers as "Event Handlers"
    participant UIComponents as "UI Components"
    participant AI as "AI Backend"
    
    User->>DOM: Right-click on text with selection
    DOM->>EventHandlers: Trigger contextmenu event
    EventHandlers->>DOM: preventDefault() (block browser menu)
    EventHandlers->>UIComponents: Call showContextMenu()
    UIComponents->>DOM: Position and display context menu
    User->>UIComponents: Click menu item
    UIComponents->>EventHandlers: Trigger handleContextMenuAction()
    EventHandlers->>UIComponents: Show preview modal with loading message
    EventHandlers->>AI: Send request to /gen endpoint
    AI-->>EventHandlers: Stream response
    EventHandlers-->>UIComponents: Update preview content
    User->>UIComponents: Click "Apply" or "Cancel"
    alt Apply Changes
        UIComponents->>DOM: Replace selected text with AI response
    else Cancel
        UIComponents->>DOM: Close preview modal
    end
```

Sources: [templates/index.html:1006-1074]()

### Menu Display Logic

When a user right-clicks with text selected, the system:

1. Prevents default browser context menu
2. Captures the selected text and target element
3. Parses the appropriate menu configuration
4. Creates and positions menu items
5. Sets up event listeners for menu interactions

The `showContextMenu` function handles these operations:

```javascript
function showContextMenu(e, config, target) {
    selectedText = window.getSelection().toString();
    if (!selectedText) return;
    
    currentTarget = target;
    const menu = $('#context-menu');
    menu.empty();
    
    // Parse menu configuration and create menu items
    // Position the menu at mouse location
    // Setup event handlers for menu items
}
```

Sources: [templates/index.html:790-830](), [templates/index.html:1039-1074]()

### AI Action Processing

When a menu item is selected, the system:

1. Constructs an AI prompt using the menu item's template
2. Substitutes variables in the prompt with actual content
3. Sends the prompt to the backend via the `/gen` endpoint
4. Streams the AI response to a preview modal
5. Allows the user to apply or cancel the changes

```mermaid
flowchart LR
    subgraph "Menu Action Processing"
        direction TB
        MenuItemClick["Menu Item Click"] --> PromptConstruction["Prompt Construction"]
        PromptConstruction --> VariableSubstitution["Variable Substitution"]
        VariableSubstitution --> AIRequest["AI Request"]
        AIRequest --> ResponseStreaming["Response Streaming"]
        ResponseStreaming --> PreviewDisplay["Preview Display"]
    end
    
    subgraph "User Decision"
        direction TB
        PreviewDisplay --> ApplyChanges["Apply Changes"]
        PreviewDisplay --> Cancel["Cancel"]
    end
    
    subgraph "Text Replacement"
        ApplyChanges --> ReplaceSelectedText["Replace Selected Text"]
        ReplaceSelectedText --> SaveState["Save State"]
    end
    
    Cancel --> ClosePreview["Close Preview"]
```

Sources: [templates/index.html:852-891](), [templates/index.html:894-900]()

## Variable Substitution System

A key feature of the Right-Click Menu System is its ability to include contextual information in AI prompts through variable substitution. The system replaces variables in the prompt templates with actual content from the writing interface.

### Supported Variables

| Variable | Source | Description |
|----------|--------|-------------|
| `${selected_text}` | User selection | The text selected by the user |
| `${background}` | Background textarea | Novel's background setting |
| `${characters}` | Characters textarea | Character descriptions |
| `${relationships}` | Relationships textarea | Character relationship details |
| `${plot}` | Plot textarea | Core story elements |
| `${style}` | Style textarea | Writing style preferences |
| `${outline}` | Outline textarea | Overall novel outline |

### Implementation

The variable substitution occurs in the `handleContextMenuAction` function:

```javascript
let prompt = item.prompt
    .replace('${selected_text}', selectedText)
    .replace('${background}', $('#background').val())
    .replace('${characters}', $('#characters').val())
    .replace('${relationships}', $('#relationships').val())
    .replace('${plot}', $('#plot').val())
    .replace('${style}', $('#style').val())
    .replace('${outline}', $('#outline').val());
```

This enriches the AI prompt with relevant context from the entire novel project, enabling more targeted and effective optimization suggestions.

Sources: [templates/index.html:860-867]()

## Preview System

The preview system allows users to evaluate AI-generated improvements before applying them:

1. The preview modal displays the AI response in real-time as it streams in
2. Users can see exactly how the selected text will change if applied
3. Apply and Cancel buttons provide clear options for proceeding

### Preview Modal Structure

```html
<div id="preview-modal" class="preview-modal">
    <h3>预览</h3>
    <div id="preview-content"></div>
    <div class="chapter-buttons">
        <button onclick="applyChanges()">应用</button>
        <button onclick="closePreview()">取消</button>
    </div>
</div>
```

### Applying Changes

When the user chooses to apply changes, the `applyChanges` function replaces the selected text with the AI-generated content:

```javascript
function applyChanges() {
    const previewContent = $('#preview-content').text();
    const newContent = currentTarget.value.replace(selectedText, previewContent);
    currentTarget.value = newContent;
    closePreview();
    saveState();
}
```

Sources: [templates/index.html:362-369](), [templates/index.html:894-900]()

## System Integration

The Right-Click Menu System integrates with several other components of the application:

### Backend Communication

The system communicates with the AI backend through the `/gen` endpoint, sending prompts and receiving streamed responses. This uses the same endpoint as other generation features, maintaining consistency across the application.

### State Management

After applying changes, the system calls `saveState()` to persist the updated content to localStorage, ensuring changes are not lost if the page is refreshed or closed.

### Event Binding

The system registers event handlers for right-click events on text areas across the interface:

```javascript
// For the main outline
$('#outline').on('contextmenu', function(e) {
    showContextMenu(e, $('#outline-menu-config').val(), this);
});

// For chapter outlines
$(document).on('contextmenu', '.chapter-outline', function(e) {
    showContextMenu(e, $('#chapter-menu-config').val(), this);
});

// For chapter content
$(document).on('contextmenu', '.chapter-content-text', function(e) {
    showContextMenu(e, $('#content-menu-config').val(), this);
});
```

This event binding occurs during page initialization and after adding new chapters to ensure all text areas have the right-click functionality.

Sources: [templates/index.html:919-921](), [templates/index.html:1006-1024]()

## Customizing the Right-Click Menu

Users can customize the right-click menu options by modifying the JSON configurations in the "Right-Click Menu Configuration" section of the settings panel. This allows for:

1. Adding new optimization options
2. Modifying existing prompts
3. Reordering menu items
4. Customizing prompts to match specific writing styles or needs

To add a new menu item, users simply need to add a new object to the appropriate menu configuration:

```json
{
    "name": "New Option Name",
    "prompt": "Custom prompt with ${variables}"
}
```

Any changes to the menu configurations are automatically saved to localStorage and will persist across sessions.

Sources: [templates/index.html:198-313]()

## Summary

The Right-Click Menu System is a powerful tool that enables writers to leverage AI for targeted content optimization at various stages of the novel writing process. By providing context-sensitive options through an intuitive right-click interface, the system makes it easy to enhance outlines, chapters, and prose content without disrupting the creative flow.

The system's key strengths include:
- Context-aware optimization options
- Live preview of AI suggestions
- Variable substitution for contextually relevant AI responses
- Customizable menu configurations
- Seamless integration with the rest of the application

This combination of features makes the Right-Click Menu System a central component of the AI Novel Writing Assistant's content enhancement capabilities.

---

