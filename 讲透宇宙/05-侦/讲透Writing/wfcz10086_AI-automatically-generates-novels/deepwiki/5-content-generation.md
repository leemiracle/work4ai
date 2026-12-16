<!-- source: DeepWiki mcp.deepwiki.com · repo wfcz10086/AI-automatically-generates-novels · page 5 Content Generation · fetched 2026-11-12 -->

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



This document explains the core content generation system within the AI Novel Writing Assistant. The system transforms user-provided novel parameters and configurations into AI-generated novel content through a structured process. This page focuses specifically on how content is generated and processed through the AI pipeline.

For information about how prompts are structured and managed, see [Prompt Management System](#4).
For information about variables used in prompts, see [Variable System](#4.1).
For details about AI-based optimization of content, see [AI Optimizer](#7.5).

## Content Generation Architecture

The content generation architecture follows a hierarchical, step-by-step approach, starting with broad outlines and progressively generating more detailed content.

```mermaid
graph TD
    User([User]) --> |"Inputs novel\nparameters"| Settings["Basic Settings"]
    Settings --> |"Configures"| Prompts["Prompt Templates"]
    
    Prompts --> OutlinePrompt["Outline Prompt"]
    Prompts --> ChapterPrompt["Chapter Prompt"]
    Prompts --> ContentPrompt["Content Prompt"]
    
    OutlinePrompt --> |"Used by"| OutlineGen["generateOutline()"]
    ChapterPrompt --> |"Used by"| ChapterGen["generateChaptersFromOutline()"]
    ContentPrompt --> |"Used by"| ContentGen["generateContent()"]
    
    OutlineGen --> |"API Call"| AIService["/gen Endpoint"]
    ChapterGen --> |"API Call"| AIService
    ContentGen --> |"API Call"| AIService
    
    AIService --> |"Returns"| OutlineRes["Novel Outline"]
    AIService --> |"Returns"| ChaptersRes["Chapter Outlines"]
    AIService --> |"Returns"| ContentRes["Chapter Content"]
    
    OutlineRes --> |"Feeds into"| ChapterGen
    ChaptersRes --> |"Feeds into"| ContentGen
```

Sources:
- [README.md:147-209]()
- [templates/index.html:501-629]()

## Generation Types and Flow

The system supports three primary types of content generation:

| Generation Type | Function | Purpose | Input | Output |
|----------------|----------|---------|-------|--------|
| Outline Generation | `generateOutline()` | Creates the high-level novel structure | Basic settings | Novel outline |
| Chapter Generation | `generateChaptersFromOutline()` | Expands outline into detailed chapter plans | Outline + settings | Chapter outlines |
| Content Generation | `generateContent()` | Produces actual narrative content | Chapter outline + novel outline + settings | Chapter content |

### Generation Process Sequence

```mermaid
sequenceDiagram
    participant User
    participant UI as Web Interface
    participant Backend as Flask Backend
    participant AI as DeepSeek AI
    
    User->>UI: Define novel parameters
    User->>UI: Click "Generate Outline"
    
    UI->>UI: Replace variables in outline prompt
    UI->>Backend: POST /gen with outline prompt
    Backend->>AI: Forward request
    AI-->>Backend: Stream response
    Backend-->>UI: Stream response
    UI-->>User: Display generated outline
    
    User->>UI: Click "Generate Chapters"
    UI->>UI: Replace variables including outline
    UI->>Backend: POST /gen with chapter prompt
    Backend->>AI: Forward request
    AI-->>Backend: Stream response
    Backend-->>UI: Stream response
    UI-->>User: Display chapter outlines
    
    User->>UI: Click "Split Into Chapters"
    UI->>UI: Process and create chapter containers
    
    User->>UI: Click "Generate Content" for chapter
    UI->>UI: Replace variables including chapter outline
    UI->>Backend: POST /gen with content prompt
    Backend->>AI: Forward request
    AI-->>Backend: Stream response
    Backend-->>UI: Stream response
    UI-->>User: Display chapter content
```

Sources:
- [templates/index.html:501-521]() (Generate Outline)
- [templates/index.html:524-560]() (Generate Chapters)
- [templates/index.html:563-602]() (Split Into Chapters)
- [templates/index.html:605-629]() (Generate Content)

## Outline Generation

The outline generation forms the foundation of the novel creation process. It creates the high-level structure that guides subsequent chapter and content generation.

### Implementation

The `generateOutline()` function handles outline creation:

```mermaid
flowchart TD
    Start([User clicks "Generate Outline"]) --> PreparePrompt["Get outline template and replace variables"]
    PreparePrompt --> APICall["fetch('/gen', {prompt: outlinePrompt})"]
    APICall --> StreamResponse["Stream response to outline textarea"]
    StreamResponse --> SaveState["Save state"]
```

The function retrieves the outline prompt template, replaces all variables with user-provided values, and sends it to the AI service:

```javascript
// Variable substitution in outline generation
const prompt = $('#outline-prompt').val()
    .replace('${background}', $('#background').val())
    .replace('${characters}', $('#characters').val())
    .replace('${relationships}', $('#relationships').val())
    .replace('${plot}', $('#plot').val())
    .replace('${style}', $('#style').val());
```

Sources:
- [templates/index.html:501-521]()

## Chapter Generation

Chapter generation expands the novel outline into detailed chapter outlines with specific scene descriptions, character interactions, and plot developments.

### Implementation

The `generateChaptersFromOutline()` function handles chapter creation:

```mermaid
flowchart TD
    Start([User clicks "Generate Chapters"]) --> PreparePrompt["Get chapter template and replace variables"]
    PreparePrompt --> ShowTemp["Show temporary container"]
    ShowTemp --> APICall["fetch('/gen', {prompt: chapterPrompt})"]
    APICall --> StreamResponse["Stream response to temporary area"]
    StreamResponse --> SaveState["Save state"]
    SaveState --> SplitAction["User clicks 'Split Into Chapters'"]
    SplitAction --> SplitProcess["Process chapter separators (###fenge)"]
    SplitProcess --> CreateChapters["Create chapter UI containers"]
```

The chapter generation adds the outline as a variable:

```javascript
const prompt = $('#chapter-prompt').val()
    .replace('${outline}', outline)
    .replace('${background}', $('#background').val())
    // Other replacements...
```

Sources:
- [templates/index.html:524-560]()
- [templates/index.html:563-602]()

## Content Generation

Content generation produces the final narrative text for each chapter based on the chapter outlines.

### Implementation

The `generateContent()` function handles content creation:

```mermaid
flowchart TD
    Start([User clicks "Generate Content"]) --> GetContainer["Get chapter container"]
    GetContainer --> GetOutline["Get chapter outline"]
    GetOutline --> PreparePrompt["Prepare content prompt with variables"]
    PreparePrompt --> APICall["fetch('/gen', {prompt: contentPrompt})"]
    APICall --> StreamResponse["Stream response to chapter content textarea"]
    StreamResponse --> SaveState["Save state"]
```

The content generation adds both novel outline and chapter outline as variables:

```javascript
const prompt = $('#content-prompt').val()
    .replace('${chapter_outline}', chapterOutline)
    .replace('${outline}', $('#outline').val())
    // Other replacements...
```

Sources:
- [templates/index.html:605-629]()

## Streaming Response Handling

A critical component of the content generation system is the streaming response mechanism, which provides real-time feedback as the AI generates content.

```mermaid
flowchart TD
    APIResponse["API Response"] --> GetReader["response.body.getReader()"]
    GetReader --> CreateDecoder["new TextDecoder()"]
    CreateDecoder --> ReadLoop["Read Loop"]
    ReadLoop --> CheckDone{"done?"}
    CheckDone -->|"Yes"| End([End])
    CheckDone -->|"No"| DecodeValue["Decode value chunk"]
    DecodeValue --> AppendBuffer["Append to buffer"]
    AppendBuffer --> UpdateUI["Update UI with buffer"]
    UpdateUI --> ScrollToBottom["Scroll to bottom"]
    ScrollToBottom --> ReadLoop
```

The `handleStreamResponse()` function implements this pattern:

```javascript
async function handleStreamResponse(response, targetElement) {
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
        const {value, done} = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, {stream: true});
        targetElement.value = buffer;
        targetElement.scrollTop = targetElement.scrollHeight;
    }
}
```

Sources:
- [templates/index.html:632-645]()

## API Integration

The content generation system communicates with the AI through HTTP requests to the backend server.

```mermaid
flowchart LR
    subgraph "Client"
        GenOutline["generateOutline()"]
        GenChapters["generateChaptersFromOutline()"]
        GenContent["generateContent()"]
    end
    
    subgraph "Backend Server"
        GenEndpoint["/gen Endpoint"]
    end
    
    subgraph "AI Service"
        DeepSeekAPI["DeepSeek AI API"]
    end
    
    GenOutline --> |"POST {prompt}"| GenEndpoint
    GenChapters --> |"POST {prompt}"| GenEndpoint
    GenContent --> |"POST {prompt}"| GenEndpoint
    
    GenEndpoint --> |"Forward request"| DeepSeekAPI
    DeepSeekAPI --> |"Stream response"| GenEndpoint
    GenEndpoint --> |"Stream response"| Client
```

All generation functions use the same pattern for API communication:

```javascript
const response = await fetch('/gen', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({prompt})
});
```

Sources:
- [templates/index.html:510-514]() (Outline)
- [templates/index.html:536-540]() (Chapters)
- [templates/index.html:618-622]() (Content)
- [README.md:20-21]() (API Endpoints)

## Right-Click Content Optimization

A powerful feature of the content generation system is the right-click optimization menu that allows contextual refinement of generated content.

```mermaid
flowchart TD
    SelectText["User selects text and right-clicks"] --> DisplayMenu["Show context menu"]
    DisplayMenu --> SelectOption["User selects optimization option"]
    SelectOption --> PreparePrompt["Prepare optimization prompt"]
    PreparePrompt --> APICall["API Call to /gen"]
    APICall --> ShowPreview["Show preview modal"]
    ShowPreview --> ApplyChanges["User clicks 'Apply'"]
    ApplyChanges --> ReplaceText["Replace selected text with optimized version"]
```

The optimization options vary by content type:

| Content Type | Example Optimization Options |
|--------------|------------------------------|
| Outline | AI evaluation, conflict enhancement, character motivation improvement |
| Chapter Outline | Structure refinement, scene development, dialogue enhancement |
| Content | Style improvement, emotional depth, detail addition, AI trait removal |

Sources:
- [templates/index.html:201-312]() (Menu Configuration)
- [templates/index.html:790-891]() (Context Menu Implementation)
- [README.md:177-209]() (Right-click Menu System)

## Complete Generation Flow

The following diagram illustrates the complete content generation flow from user input to finished novel content:

```mermaid
graph TD
    subgraph "User Input"
        Background["background textarea"]
        Characters["characters textarea"]
        Relationships["relationships textarea"]
        Plot["plot textarea"]
        Style["style textarea"]
    end
    
    subgraph "Outline Phase"
        OutlinePrompt["outline-prompt textarea"]
        GenOutlineBtn["Generate Outline button"]
        OutlineGen["generateOutline() function"]
        OutlineResult["outline textarea"]
        OptimizeOutline["Right-click optimization"]
    end
    
    subgraph "Chapter Phase"
        ChapterPrompt["chapter-prompt textarea"]
        GenChaptersBtn["Generate Chapters button"]
        ChaptersGen["generateChaptersFromOutline() function"]
        TempContent["chapter-temp-content textarea"]
        SplitBtn["Split Into Chapters button"]
        SplitFunction["splitIntoChapters() function"]
        ChapterContainers["chapter-container elements"]
        OptimizeChapter["Right-click optimization"]
    end
    
    subgraph "Content Phase"
        ContentPrompt["content-prompt textarea"]
        GenContentBtn["Generate Content button"]
        ContentGen["generateContent() function"]
        ContentResult["chapter-content-text textarea"]
        OptimizeContent["Right-click optimization"]
    end
    
    subgraph "API Communication"
        GenAPI["/gen endpoint"]
        HandlerFunction["handleStreamResponse() function"]
    end
    
    Background --> OutlinePrompt
    Characters --> OutlinePrompt
    Relationships --> OutlinePrompt
    Plot --> OutlinePrompt
    Style --> OutlinePrompt
    
    GenOutlineBtn --> OutlineGen
    OutlinePrompt --> OutlineGen
    OutlineGen --> GenAPI
    GenAPI --> HandlerFunction
    HandlerFunction --> OutlineResult
    OutlineResult --> OptimizeOutline
    OptimizeOutline --> OutlineResult
    
    OutlineResult --> ChapterPrompt
    Background --> ChapterPrompt
    Characters --> ChapterPrompt
    Relationships --> ChapterPrompt
    Plot --> ChapterPrompt
    Style --> ChapterPrompt
    
    GenChaptersBtn --> ChaptersGen
    ChapterPrompt --> ChaptersGen
    ChaptersGen --> GenAPI
    GenAPI --> HandlerFunction
    HandlerFunction --> TempContent
    TempContent --> SplitBtn
    SplitBtn --> SplitFunction
    SplitFunction --> ChapterContainers
    ChapterContainers --> OptimizeChapter
    OptimizeChapter --> ChapterContainers
    
    ChapterContainers --> ContentPrompt
    OutlineResult --> ContentPrompt
    Background --> ContentPrompt
    Characters --> ContentPrompt
    Relationships --> ContentPrompt
    Plot --> ContentPrompt
    Style --> ContentPrompt
    
    GenContentBtn --> ContentGen
    ContentPrompt --> ContentGen
    ContentGen --> GenAPI
    GenAPI --> HandlerFunction
    HandlerFunction --> ContentResult
    ContentResult --> OptimizeContent
    OptimizeContent --> ContentResult
```

Sources:
- [templates/index.html:25-39]() (User Input)
- [templates/index.html:44-195]() (Prompt Templates)
- [templates/index.html:201-312]() (Menu Configurations)
- [templates/index.html:501-629]() (Generation Functions)
- [templates/index.html:632-645]() (Stream Handler)
- [templates/index.html:790-905]() (Optimization System)

## Technical Implementation Details

### Variable Substitution

Before sending prompts to the AI, the system replaces variables with their corresponding values:

```javascript
// Example from generateOutline()
const prompt = $('#outline-prompt').val()
    .replace('${background}', $('#background').val())
    .replace('${characters}', $('#characters').val())
    .replace('${relationships}', $('#relationships').val())
    .replace('${plot}', $('#plot').val())
    .replace('${style}', $('#style').val());
```

Sources:
- [templates/index.html:502-507]()

### API Request Format

All generation functions use the Fetch API to communicate with the backend:

```javascript
const response = await fetch('/gen', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({prompt})
});
```

Sources:
- [templates/index.html:510-514]()

### Error Handling

The system includes error handling for API requests:

```javascript
try {
    // API request code
} catch (error) {
    alert('生成大纲时出错：' + error.message);
}
```

Sources:
- [templates/index.html:518-520]()

## Integration With Other System Components

The content generation system integrates with several other components of the AI Novel Writing Assistant:

1. **Prompt Management System**: Provides the prompt templates used in generation
2. **Variable System**: Handles variable substitution in prompts
3. **Right-Click Menu System**: Enables contextual content optimization
4. **State Management**: Saves generated content automatically
5. **Mind Map Editor**: An alternative way to generate outlines (added in v5.0)
6. **AI Self-Optimization**: Uses `/gen2` endpoint for iterative improvement (added in v4.0)

Sources:
- [README.md:304-326]() (Version History)
- [templates/index.html:373-423]() (State Management)

This documentation provides a comprehensive overview of the Content Generation system, explaining its architecture, components, and implementation details to help developers understand and extend this critical functionality.

---

