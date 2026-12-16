<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 3 User Guide · fetched 2026-11-12 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- LICENSE
- README.md
- README_EN.md
- README_JA.md
- components/Sidebar.tsx
- images/qrcode.jpg

</details>



This document provides comprehensive instructions for using BigBanana AI Director to create motion comics and short dramas. It covers initial setup, project management, navigation through the four-phase workflow, and common operations.

For detailed technical architecture information, see [Technical Architecture](#4). For advanced features like asset library management and batch operations, see [Advanced Features](#5). For API-level documentation, see [API Reference](#8).

## Scope

This guide assumes you have already installed BigBanana AI Director (see [Installation & Deployment](#1.2)) and focuses on:
- Initial configuration and API key setup
- Creating and managing projects
- Navigating through the four workflow phases
- Understanding the user interface and common operations
- Troubleshooting basic issues

Detailed walkthroughs of each individual phase are covered in their respective sections: [Phase 01](#3.1), [Phase 02](#3.2), [Phase 03](#3.3), and [Phase 04](#3.4).

---

## Initial Setup

### First Launch and Onboarding

When you first launch BigBanana AI Director, you will encounter the onboarding flow if no prior configuration exists. The onboarding system is controlled by the `Onboarding` component and checks whether setup is needed using `shouldShowOnboarding()`.

```mermaid
graph TB
    AppStart["App.tsx mount"]
    CheckOnboard["shouldShowOnboarding()<br/>localStorage check"]
    ShowOnboard["Display Onboarding modal"]
    ShowDash["Display Dashboard"]
    
    AppStart --> CheckOnboard
    CheckOnboard -->|"First time"| ShowOnboard
    CheckOnboard -->|"Already completed"| ShowDash
    
    ShowOnboard --> ConfigAPI["Configure API Key"]
    ConfigAPI --> CompleteOnboard["handleOnboardingComplete()"]
    CompleteOnboard --> ShowDash
```

**Onboarding Flow Steps:**

1. **Welcome Screen**: Introduction to BigBanana AI Director and the Script-to-Asset-to-Keyframe philosophy
2. **API Key Configuration**: Enter your AntSK API key or other provider keys
3. **Quick Start Options**: Choose to start with a new script or explore example projects

Sources: [App.tsx:9-9](), [App.tsx:46-76](), [README.md:219-226]()

### API Key Configuration

BigBanana AI Director requires API keys to generate content using AI models. The system supports multiple providers and a 3-tier API key resolution system (see [AI Model System](#2.4) for details).

**To configure API keys:**

| Method | Access Point | Description |
|--------|--------------|-------------|
| **Onboarding Flow** | First launch | Enter global API key during initial setup |
| **Model Config Modal** | Sidebar → "模型配置" button | Configure per-provider or per-model keys |
| **Dashboard Settings** | Dashboard → Settings icon | Access model configuration from project list |

The global API key is stored in `localStorage` under the key `antsk_api_key` and is automatically loaded on subsequent application launches.

```mermaid
graph LR
    User["User"]
    OnboardModal["Onboarding Modal"]
    ModelConfigModal["ModelConfigModal"]
    LocalStorage[("localStorage<br/>antsk_api_key")]
    GeminiService["geminiService<br/>setGlobalApiKey()"]
    
    User -->|"First launch"| OnboardModal
    User -->|"Settings button"| ModelConfigModal
    
    OnboardModal -->|"handleSaveApiKey()"| LocalStorage
    ModelConfigModal -->|"save"| LocalStorage
    LocalStorage -->|"load on mount"| GeminiService
```

**API Key Priority**: When making API calls, the system resolves keys in this order:
1. Model-specific API key (configured in ModelConfigModal)
2. Provider-specific API key
3. Global API key

If no API key is available when generation is attempted, the system will automatically open the ModelConfigModal to prompt for configuration.

Sources: [App.tsx:46-56](), [App.tsx:78-93](), [App.tsx:96-126](), [components/Sidebar.tsx:90-98]()

---

## Project Management

### Dashboard Overview

The Dashboard is the main entry point for project management. It displays when no project is currently open and provides access to all project operations.

**Dashboard Layout:**

```mermaid
graph TB
    subgraph Dashboard["Dashboard Component"]
        Header["Header<br/>(Logo + Settings buttons)"]
        ProjectGrid["Project Grid<br/>(Existing projects)"]
        CreateBtn["Create New Project button"]
        ImportBtn["Import/Export buttons"]
    end
    
    Header --> OnboardBtn["Onboarding button"]
    Header --> ModelConfigBtn["Model Config button"]
    
    CreateBtn --> NewProj["Create empty ProjectState"]
    ProjectGrid --> OpenProj["onOpenProject()"]
    
    NewProj --> AppSetProject["App.setProject()"]
    OpenProj --> AppSetProject
    
    AppSetProject --> Sidebar["Sidebar navigation"]
    AppSetProject --> StageView["Stage component rendering"]
```

Sources: [App.tsx:260-282](), [components/Sidebar.tsx:1-104]()

### Creating a New Project

**Step 1**: From the Dashboard, click the "Create New Project" button

**Step 2**: A new `ProjectState` object is created with:
- Unique `id` (generated using timestamp-based ID generation)
- Default `title` ("未命名项目" / "Untitled Project")
- Initial `stage` set to `'script'`
- Empty data structures for `rawScript`, `scriptData`, `shots`, etc.
- Timestamps for `createdAt` and `lastModified`

**Step 3**: The project automatically opens in Phase 01 (Script & Storyboard)

The new project is immediately persisted to IndexedDB through the auto-save mechanism.

Sources: [App.tsx:19-19](), [App.tsx:204-206]()

### Opening an Existing Project

Projects are loaded from IndexedDB and displayed in the Dashboard grid. Each project card shows:
- Project title
- Last modified timestamp
- Current phase indicator
- Thumbnail preview (if available)

**To open a project:**
1. Click on any project card in the Dashboard
2. The `onOpenProject` callback loads the full `ProjectState` from IndexedDB
3. The application transitions to the project workspace view

The project data model is documented in detail in [Data Model](#2.2).

Sources: [App.tsx:204-214]()

### Auto-Save System

BigBanana AI Director automatically saves all project changes with a 1-second debounce to prevent excessive disk writes.

**Auto-Save Mechanism:**

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant App
    participant SaveTimeout
    participant StorageService
    participant IndexedDB
    
    User->>Component: Edit project data
    Component->>App: updateProject(changes)
    App->>App: setSaveStatus('unsaved')
    App->>SaveTimeout: clearTimeout + setTimeout(1000ms)
    
    Note over SaveTimeout: Wait 1 second...
    
    SaveTimeout->>App: setSaveStatus('saving')
    App->>StorageService: saveProjectToDB(project)
    StorageService->>IndexedDB: Put project data
    IndexedDB-->>StorageService: Success
    StorageService-->>App: Save complete
    App->>App: setSaveStatus('saved')
```

**Save Status Indicator**: A small status badge appears in the top-right corner showing:
- **"保存中..."** (Saving): While write operation is in progress
- **"已保存"** (Saved): After successful save (auto-hides after 2 seconds)

The save status indicator is implemented in [App.tsx:300-314]() and uses the `saveStatus` state variable managed by the auto-save effect.

Sources: [App.tsx:148-168](), [App.tsx:171-185](), [App.tsx:300-314]()

### Exiting a Project

**To exit the current project and return to Dashboard:**

1. Click the "返回项目列表" (Back to Project List) button in the Sidebar
2. The system performs a final forced save via `saveProjectToDB(project)`
3. The `project` state is set to `null`, triggering a return to Dashboard view

Any unsaved changes are automatically persisted before exit to prevent data loss.

Sources: [App.tsx:208-214](), [components/Sidebar.tsx:40-46]()

---

## Workspace Navigation

### Application Layout

When a project is open, the workspace consists of two main areas:

```mermaid
graph LR
    subgraph Workspace["Full Application Window"]
        SidebarArea["Sidebar<br/>(Fixed left, 72 width)"]
        MainArea["Main Content Area<br/>(ml-72 flex-1)"]
    end
    
    SidebarArea --> Nav["Phase Navigation"]
    SidebarArea --> ProjInfo["Project Info"]
    SidebarArea --> Actions["Action Buttons"]
    
    MainArea --> StageScript["StageScript"]
    MainArea --> StageAssets["StageAssets"]
    MainArea --> StageDirector["StageDirector"]
    MainArea --> StageExport["StageExport"]
    MainArea --> StagePrompts["StagePrompts"]
```

**Layout Structure:**
- **Sidebar**: Fixed 288px width (`w-72`), positioned at left edge
- **Main Content**: Takes remaining space with left margin (`ml-72 flex-1`)
- **Z-Index Management**: Sidebar uses `z-50` to stay above content

Sources: [App.tsx:286-315](), [components/Sidebar.tsx:24-101]()

### Sidebar Components

The Sidebar is implemented in [components/Sidebar.tsx]() and provides three key sections:

**1. Header Section** (Top):
- BigBanana logo and branding (links to https://tree456.com/)
- "Back to Project List" button
- Uses hover effects for visual feedback

**2. Project Status** (Middle-Top):
```
当前项目
<project-title>
```
Displays the current project name from `ProjectState.title`

**3. Navigation Menu** (Middle):

| Phase | Label | Icon | Identifier |
|-------|-------|------|------------|
| Phase 01 | 剧本与故事 | `FileText` | `'script'` |
| Phase 02 | 角色与场景 | `Users` | `'assets'` |
| Phase 03 | 导演工作台 | `Clapperboard` | `'director'` |
| Phase 04 | 成片与导出 | `Film` | `'export'` |
| Advanced | 提示词管理 | `ListTree` | `'prompts'` |

**4. Footer Section** (Bottom):
- "新手引导" (Onboarding) button - reopens the onboarding flow
- "模型配置" (Model Config) button - opens ModelConfigModal

The active phase is indicated by:
- White left border (`border-white`)
- Highlighted background (`bg-zinc-900/50`)
- White text color

Sources: [components/Sidebar.tsx:14-101]()

### Phase Switching

Phase switching is controlled by the `setStage` function passed from App to Sidebar:

```mermaid
graph TB
    User["User clicks phase button"]
    Sidebar["Sidebar component"]
    SetStage["setStage(phaseId)"]
    UpdateProject["updateProject({stage})"]
    AppProject["App.project.stage updated"]
    RenderStage["renderStage() switch"]
    MountComponent["Mount appropriate Stage component"]
    
    User --> Sidebar
    Sidebar --> SetStage
    SetStage --> UpdateProject
    UpdateProject --> AppProject
    AppProject --> RenderStage
    RenderStage --> MountComponent
```

**Phase ID to Component Mapping** (implemented in [App.tsx:216-232]()):

| Stage ID | Component | Purpose |
|----------|-----------|---------|
| `'script'` | `StageScript` | Script input and storyboard generation |
| `'assets'` | `StageAssets` | Character and scene asset creation |
| `'director'` | `StageDirector` | Shot keyframe and video generation |
| `'export'` | `StageExport` | Timeline preview and export |
| `'prompts'` | `StagePrompts` | Advanced prompt management |

Each Stage component receives:
- `project`: Current `ProjectState` object (read-only reference)
- `updateProject`: Callback function to update project data

Sources: [App.tsx:200-202](), [App.tsx:216-232](), [components/Sidebar.tsx:56-77]()

---

## The Four-Phase Workflow

BigBanana AI Director follows a linear four-phase workflow designed to maintain consistency from script to final video. This workflow is detailed in [The Four-Phase Workflow](#2.1).

### Workflow Overview Diagram

```mermaid
graph TB
    subgraph Phase01["Phase 01: Script & Storyboard"]
        Input["Raw script input"]
        ParseScript["parseScriptToData()"]
        GenShots["generateShotList()"]
        
        Input --> ParseScript
        ParseScript --> ScriptData["scriptData<br/>(Characters, Scenes, Paragraphs)"]
        ScriptData --> GenShots
        GenShots --> Shots["shots[]<br/>(Shot definitions)"]
    end
    
    subgraph Phase02["Phase 02: Assets & Casting"]
        ScriptData --> GenCharPrompts["generateVisualPrompts()<br/>for characters"]
        ScriptData --> GenScenePrompts["generateVisualPrompts()<br/>for scenes"]
        
        GenCharPrompts --> CharImages["generateImage()<br/>Character refs"]
        GenScenePrompts --> SceneImages["generateImage()<br/>Scene concepts"]
        
        CharImages --> CharAssets["scriptData.characters[]<br/>with imageUrl"]
        SceneImages --> SceneAssets["scriptData.scenes[]<br/>with imageUrl"]
    end
    
    subgraph Phase03["Phase 03: Director Workbench"]
        Shots --> KeyframeGen["Keyframe generation"]
        CharAssets --> KeyframeGen
        SceneAssets --> KeyframeGen
        
        KeyframeGen --> StartFrame["shot.startKeyframe.imageUrl"]
        KeyframeGen --> EndFrame["shot.endKeyframe.imageUrl"]
        
        StartFrame --> VideoGen["generateVideo()"]
        EndFrame --> VideoGen
        VideoGen --> VideoInterval["shot.videoIntervals[0].videoUrl"]
    end
    
    subgraph Phase04["Phase 04: Export & Timeline"]
        VideoInterval --> Timeline["Timeline assembly"]
        CharAssets --> AssetExport["Asset export"]
        SceneAssets --> AssetExport
        Timeline --> FinalVideo["Final video compilation"]
    end
```

Sources: [README.md:46-80](), High-level system diagrams

### Phase Dependencies

Each phase depends on completion of previous phases:

| Phase | Prerequisites | Produces | Next Action |
|-------|---------------|----------|-------------|
| Phase 01 | Raw script text | `scriptData`, initial `shots[]` | Generate character/scene assets |
| Phase 02 | `scriptData.characters/scenes` | Reference images (base64) | Generate keyframes for shots |
| Phase 03 | Assets + `shots[]` | Keyframe images + video intervals | Review and export |
| Phase 04 | Complete `shots[]` with videos | Timeline preview, exports | N/A (final phase) |

**Progressive Enhancement**: You can iterate within phases (e.g., regenerate specific character images in Phase 02) without affecting other phases until you explicitly move forward.

Sources: [README.md:39-45](), README sections

### Quick Navigation Guide

**Typical User Journey:**

1. **Start**: Dashboard → Create New Project
2. **Phase 01**: 
   - Paste or type script in text area
   - Click "生成分镜脚本" to generate story structure and shots
   - Review and edit story paragraphs and shot list
3. **Phase 02**:
   - Review auto-generated character and scene lists
   - Generate reference images for each asset
   - Optionally create character variations (wardrobe)
4. **Phase 03**:
   - For each shot, generate start keyframe
   - Optionally generate end keyframe
   - Generate video interpolation between keyframes
5. **Phase 04**:
   - Preview timeline
   - Export assets and final video

Each phase has a detailed guide: [Phase 01](#3.1), [Phase 02](#3.2), [Phase 03](#3.3), [Phase 04](#3.4).

Sources: [README.md:219-226]()

---

## Common Operations

### Project State Updates

All project modifications follow the same pattern:

```mermaid
sequenceDiagram
    participant StageComp as Stage Component
    participant UpdateProject as updateProject()
    participant App as App.setProject()
    participant AutoSave as Auto-save Effect
    participant DB as IndexedDB
    
    StageComp->>UpdateProject: Call with partial updates
    UpdateProject->>App: Merge updates into project
    App->>App: Trigger re-render
    App->>AutoSave: Detect project change
    AutoSave->>AutoSave: Start 1s debounce timer
    Note over AutoSave: User continues editing...
    AutoSave->>DB: saveProjectToDB() after debounce
```

**Update Methods:**

1. **Object spread updates**:
```typescript
updateProject({ rawScript: newText })
```

2. **Functional updates** (for complex state logic):
```typescript
updateProject(prev => ({
  ...prev,
  shots: prev.shots.map(shot => 
    shot.id === targetId ? { ...shot, status: 'generating' } : shot
  )
}))
```

The functional update pattern is particularly important for operations that depend on reading current state to compute new state.

Sources: [App.tsx:188-198]()

### Understanding Generation States

Most AI-generated content (images, videos) goes through a state machine:

| Status | Meaning | UI Indication | User Actions |
|--------|---------|---------------|---------------|
| `'idle'` | Not started | Empty placeholder | Click "Generate" button |
| `'generating'` | API call in progress | Loading spinner, disabled controls | Wait for completion |
| `'success'` | Generation completed | Display image/video | Can regenerate or edit |
| `'failed'` | Generation failed | Error message, retry button | Click "Retry" to regenerate |

**State Recovery**: Components include mount-time checks to detect "stuck" generation states (e.g., status is `'generating'` but no content was actually generated). These are automatically reset to `'failed'` to allow retry.

Sources: Error handling patterns discussed in high-level diagrams

### Error Handling

When operations fail, the application provides multiple recovery mechanisms:

**1. Automatic Retry with Exponential Backoff**:
- Transient errors (rate limits, timeouts) are automatically retried
- Backoff schedule: 2s → 4s → 8s
- Implemented in `retryOperation()` wrapper

**2. API Key Error Detection**:
- Missing or invalid API keys trigger automatic ModelConfigModal display
- Global error handlers catch `ApiKeyError` exceptions
- Implemented in [App.tsx:96-126]()

**3. User-Facing Error Messages**:
- 400 errors: "Content blocked by moderation filters"
- 429 errors: "Rate limited, retrying..."
- 500 errors: "Server busy, please retry later"

For comprehensive error handling details, see [Error Handling & Resilience](#7.4).

Sources: [App.tsx:96-126](), High-level error handling diagram

### Render Logs and Usage Tracking

Every AI generation operation is logged to `ProjectState.renderLogs` for tracking and debugging:

```mermaid
graph LR
    GeminiCall["geminiService API call"]
    RenderLogSvc["renderLogService callback"]
    LogCallback["logCallback() in App"]
    ProjectState["project.renderLogs[]"]
    
    GeminiCall -->|"After completion"| RenderLogSvc
    RenderLogSvc --> LogCallback
    LogCallback --> ProjectState
```

**RenderLog Fields**:
- `timestamp`: ISO 8601 timestamp
- `operation`: Type of operation (e.g., "generateImage", "generateVideo")
- `model`: Model ID used
- `status`: `'success'` or `'failed'`
- `tokensUsed`: Token count (for text operations)
- `error`: Error message (if failed)

Logs can be viewed and analyzed in development tools or exported with project data.

Sources: [App.tsx:129-145]()

---

## Mobile Device Warning

BigBanana AI Director requires a desktop environment and is not supported on mobile devices. When accessed from a mobile browser, the application displays a warning screen:

**Detection Criteria**:
- User agent matches mobile device pattern, OR
- Window width < 1024px

**Warning Screen Contents**:
- BigBanana logo
- Message: "为了获得最佳体验,请使用 PC 端浏览器访问"
- Link to product homepage

This check is performed on mount and on window resize events.

Sources: [App.tsx:32-43](), [App.tsx:235-257]()

---

## Data Persistence

### IndexedDB Storage

All project data is stored locally in the browser's IndexedDB under the database name `BigBananaDB`. This provides:
- **Offline functionality**: No server required
- **Privacy**: Data never leaves the user's machine
- **Performance**: Fast access to large binary data (base64 images/videos)

**Storage Stores**:
- `projects`: Project data (see `ProjectState` schema in [Data Model](#2.2))
- `assetLibrary`: Reusable character and scene assets (see [Asset Library System](#5.2))

### Data Import/Export

Projects can be exported and imported as JSON files:

**Export**: 
- Exports entire `ProjectState` including embedded base64 media
- File format: JSON with `.json` extension
- May be large (>50MB) for projects with many videos

**Import**:
- Validates JSON structure
- Assigns new project ID to avoid conflicts
- Updates timestamps

For technical details on storage architecture, see [Storage & Persistence](#4.3).

Sources: [README.md:88-88]()

---

## Next Steps

After completing initial setup and understanding navigation:

1. **Create Your First Project**: See [Phase 01: Script & Storyboard](#3.1) to start with script input
2. **Generate Assets**: See [Phase 02: Assets & Casting](#3.2) for character and scene creation
3. **Direct Your Shots**: See [Phase 03: Director Workbench](#3.3) for keyframe and video generation
4. **Export Results**: See [Phase 04: Export & Timeline](#3.4) for final output

For advanced features like asset library management, batch operations, and shot splitting, see [Advanced Features](#5).

For troubleshooting and debugging, see [Testing & Debugging](#7.5).

---

