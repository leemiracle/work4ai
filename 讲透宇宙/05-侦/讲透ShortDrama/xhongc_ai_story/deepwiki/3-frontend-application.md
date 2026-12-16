<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 3 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/views/projects/ProjectDetail.vue
- frontend/src/views/projects/ProjectList.vue

</details>



## Purpose and Scope

This document provides an overview of the Vue 2 Single Page Application (SPA) that serves as the user interface for the AI Story Platform. The frontend runs on `localhost:3000` and communicates with the Django backend at `localhost:8000` via REST API and WebSocket connections. 

For detailed information about specific view components and workflows, see [Project Management Views](#3.1). For the draft generation UI component, see [JianyingDraftButton Component](#3.2). For backend API endpoint details, see [Backend API](#4).

---

## Technology Stack

The frontend application is built with the following technologies:

| Technology | Purpose | Version |
|------------|---------|---------|
| Vue.js | Core frontend framework | 2.x |
| Vuex | Centralized state management | 3.x |
| Vue Router | Client-side routing | 3.x |
| Axios | HTTP client for REST API calls | Latest |
| WebSocket | Real-time bidirectional communication | Native |
| DaisyUI | Tailwind CSS component library | Latest |
| Tailwind CSS | Utility-first CSS framework | 3.x |

The application follows Vue.js 2 best practices with Options API syntax, modular component architecture, and centralized state management via Vuex store modules.

---

## Application Architecture

The frontend follows a layered architecture with clear separation of concerns:

### Frontend Architecture Layers

```mermaid
graph TB
    subgraph "Presentation Layer"
        Views["Views<br/>ProjectList.vue<br/>ProjectDetail.vue<br/>ProjectDetailNew.vue"]
        Components["Reusable Components<br/>StageContent.vue<br/>JianyingDraftButton.vue<br/>StatusBadge.vue"]
    end
    
    subgraph "State Management Layer"
        Vuex["Vuex Store"]
        ProjectsModule["projects module<br/>state/actions/mutations"]
    end
    
    subgraph "Service Layer"
        API["api.js<br/>HTTP Client<br/>Axios Instance"]
        WebSocket["websocketClient.js<br/>WebSocket Handler"]
    end
    
    subgraph "Routing Layer"
        Router["Vue Router<br/>router/index.js"]
    end
    
    subgraph "Utility Layer"
        Helpers["helpers.js<br/>formatDate/etc"]
        Constants["Constants<br/>STAGE_TYPES"]
    end
    
    Views --> Components
    Views --> Vuex
    Views --> WebSocket
    Views --> Router
    
    Components --> Vuex
    Components --> WebSocket
    
    Vuex --> ProjectsModule
    ProjectsModule --> API
    
    WebSocket --> Backend["Django Backend<br/>localhost:8000"]
    API --> Backend
    
    Views --> Helpers
    Components --> Helpers
    
    style Views fill:#f9f9f9
    style Vuex fill:#f9f9f9
    style API fill:#f9f9f9
    style WebSocket fill:#f9f9f9
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:1-433](), [frontend/src/views/projects/ProjectList.vue:1-274]()

---

## Component Hierarchy

The application's component tree reflects a clear parent-child relationship with data flowing down through props and events bubbling up:

### Component Tree Structure

```mermaid
graph TB
    App["App.vue<br/>Root Component"]
    
    App --> Router["router-view"]
    
    Router --> ProjectList["ProjectList.vue<br/>/projects"]
    Router --> ProjectDetail["ProjectDetail.vue<br/>/projects/:id"]
    Router --> ProjectNew["ProjectDetailNew.vue<br/>/projects/create"]
    
    ProjectList --> PageCard1["PageCard"]
    ProjectList --> LoadingContainer1["LoadingContainer"]
    ProjectList --> StatusBadge1["StatusBadge<br/>×N instances"]
    ProjectList --> JYButton1["JianyingDraftButton<br/>×N instances"]
    
    ProjectDetail --> LoadingContainer2["LoadingContainer"]
    ProjectDetail --> StatusBadge2["StatusBadge<br/>×2 instances"]
    ProjectDetail --> JYButton2["JianyingDraftButton"]
    ProjectDetail --> StageContent["StageContent<br/>×5 instances<br/>rewrite/storyboard/<br/>image_generation/<br/>camera_movement/<br/>video_generation"]
    
    StageContent --> StatusBadge3["StatusBadge"]
    StageContent --> StageDisplay["Stage-specific<br/>Display Components"]
    
    style ProjectDetail fill:#f9f9f9
    style StageContent fill:#f9f9f9
```

The `ProjectDetail` component is the most complex view, instantiating five separate `StageContent` components, one for each stage of the video generation pipeline. Each `StageContent` receives stage-specific data via props and emits events for user actions.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:232-237](), [frontend/src/views/projects/ProjectList.vue:166-171]()

---

## Routing Configuration

The application uses Vue Router for client-side navigation. The routing structure maps directly to the project management workflow:

### Route Definitions

| Path | Component | Purpose |
|------|-----------|---------|
| `/projects` | `ProjectList.vue` | Display paginated list of all projects |
| `/projects/create` | `ProjectDetailNew.vue` | Create new project form |
| `/projects/:id` | `ProjectDetail.vue` | View/edit project and execute stages |

The `:id` parameter in the detail route is used throughout the component to fetch project data and establish WebSocket connections.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:272-273](), [frontend/src/views/projects/ProjectList.vue:223-228]()

---

## State Management with Vuex

The application uses Vuex for centralized state management, with a dedicated `projects` module handling all project-related state:

### Vuex Store Architecture

```mermaid
graph LR
    subgraph "Component Layer"
        Component["Vue Component<br/>ProjectList/ProjectDetail"]
    end
    
    subgraph "Vuex Store"
        State["State<br/>projects: []<br/>pagination: {}<br/>currentProject: null"]
        Actions["Actions<br/>fetchProjects()<br/>fetchProject(id)<br/>fetchProjectStages(id)<br/>executeStage()<br/>updateProject()<br/>updateStageData()<br/>deleteProject()"]
        Mutations["Mutations<br/>SET_PROJECTS<br/>SET_PAGINATION<br/>SET_CURRENT_PROJECT"]
    end
    
    subgraph "Backend"
        API["Django REST API<br/>/api/projects/"]
    end
    
    Component -->|"dispatch('fetchProjects')"| Actions
    Component -->|"commit('SET_PROJECTS')"| Mutations
    Component -->|"mapState"| State
    
    Actions -->|"HTTP Request"| API
    API -->|"Response"| Actions
    Actions -->|"commit"| Mutations
    Mutations -->|"Update"| State
    State -->|"Reactive"| Component
```

### Key Vuex Actions

The `projects` module exposes these primary actions:

- **`fetchProjects(params)`** - Fetches paginated project list with optional filters (search, status)
- **`fetchProject(id)`** - Fetches single project details by ID
- **`fetchProjectStages(id)`** - Fetches all stage data for a project
- **`executeStage({ projectId, stageName, inputData })`** - Triggers stage execution via Celery
- **`updateProject({ id, data })`** - Updates project metadata (name, description, original_topic)
- **`updateStageData({ projectId, stageName, data })`** - Saves stage input/output data
- **`deleteProject(id)`** - Deletes a project

These actions are imported using `mapActions` in components and called as local methods.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:261](), [frontend/src/views/projects/ProjectList.vue:192]()

---

## Real-Time Communication

The frontend implements WebSocket-based real-time updates to provide immediate feedback during long-running AI processing operations:

### WebSocket Integration Flow

```mermaid
sequenceDiagram
    participant Component as "ProjectDetail.vue"
    participant WS as "websocketClient.js"
    participant Backend as "Django Channels"
    participant Celery as "Celery Worker"
    
    Component->>Component: "created() lifecycle"
    Component->>WS: "connect(projectId)"
    WS->>Backend: "WebSocket Connect<br/>ws://localhost:8000/ws/projects/{id}/"
    Backend-->>WS: "Connection Established"
    
    Component->>WS: "on('stage_update', handler)"
    Component->>WS: "on('project_update', handler)"
    
    Note over Backend,Celery: "User executes stage"
    
    Celery->>Backend: "Publish Event<br/>Redis Pub/Sub"
    Backend->>WS: "stage_update event"
    WS->>Component: "Call handler"
    Component->>Component: "fetchData(true)<br/>Preserve scroll position"
    
    Celery->>Backend: "Stage Complete Event"
    Backend->>WS: "project_update event"
    WS->>Component: "Call handler"
    Component->>Component: "Update project state"
    
    Component->>Component: "beforeDestroy() lifecycle"
    Component->>WS: "disconnect()"
    WS->>Backend: "WebSocket Close"
```

### WebSocket Event Handlers

The `ProjectDetail` component establishes WebSocket connection on mount and registers two event handlers:

1. **`stage_update`** - Triggered when stage status changes (processing → completed/failed)
   - Calls `fetchData(true)` to refresh stage data while preserving scroll position
   - Updates stage status badges in real-time

2. **`project_update`** - Triggered when project-level changes occur
   - Updates local `project` data object directly
   - Reflects status changes in project header

The WebSocket connection is project-scoped, meaning each client only receives updates for the project they are viewing.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:302-319]()

---

## Project List View

The `ProjectList` component provides the entry point for project management with filtering, pagination, and bulk operations:

### ProjectList Component Structure

```mermaid
graph TB
    subgraph "ProjectList.vue"
        Template["Template<br/>Project Table UI"]
        Script["Script<br/>Vuex Integration"]
        Data["data()<br/>loading: bool<br/>filters: {search, status}<br/>deletingProject: object"]
    end
    
    subgraph "UI Components"
        PageCard["PageCard<br/>Container with header"]
        Table["HTML Table<br/>Project rows"]
        StatusBadge["StatusBadge<br/>Visual status indicator"]
        Pagination["Pagination Controls<br/>Prev/Next buttons"]
        DeleteModal["Dialog Modal<br/>Confirm deletion"]
    end
    
    subgraph "Vuex Interactions"
        State["mapState<br/>projects, pagination"]
        Actions["mapActions<br/>fetchProjects<br/>deleteProject"]
    end
    
    Template --> PageCard
    PageCard --> Table
    Table --> StatusBadge
    PageCard --> Pagination
    Template --> DeleteModal
    
    Script --> Data
    Script --> State
    Script --> Actions
    
    Actions --> API["Backend API"]
```

### Key Features

**Filtering & Search:**
- Text search on project name [frontend/src/views/projects/ProjectList.vue:14-20]()
- Status dropdown filter (draft/processing/completed/failed/paused) [frontend/src/views/projects/ProjectList.vue:39-50]()
- Real-time filter application via `handleFilter()` method

**Pagination:**
- Server-side pagination with configurable page size
- Current page / total pages display
- Previous/Next navigation buttons [frontend/src/views/projects/ProjectList.vue:113-133]()

**Actions:**
- View project details (navigates to `ProjectDetail`)
- Delete project with confirmation modal [frontend/src/views/projects/ProjectList.vue:234-256]()
- Create new project button in header [frontend/src/views/projects/ProjectList.vue:5-7]()

**Sources:** [frontend/src/views/projects/ProjectList.vue:1-274]()

---

## Project Detail View

The `ProjectDetail` component is the core interface for managing project execution through the five-stage pipeline. It implements a tabbed interface with real-time updates:

### ProjectDetail Tabbed Interface

```mermaid
graph LR
    subgraph "Tab Navigation"
        Tab0["项目信息<br/>Project Info"]
        Tab1["文案改写<br/>Rewrite"]
        Tab2["分镜输出<br/>Storyboard"]
        Tab3["文生图<br/>Image Generation"]
        Tab4["运镜输出<br/>Camera Movement"]
        Tab5["图生视频<br/>Video Generation"]
    end
    
    subgraph "Tab Content"
        Info["Project Metadata Form<br/>name/description/<br/>original_topic"]
        Stage1["StageContent<br/>stage_type='rewrite'"]
        Stage2["StageContent<br/>stage_type='storyboard'"]
        Stage3["StageContent<br/>stage_type='image_generation'"]
        Stage4["StageContent<br/>stage_type='camera_movement'"]
        Stage5["StageContent<br/>stage_type='video_generation'"]
    end
    
    Tab0 -.-> Info
    Tab1 -.-> Stage1
    Tab2 -.-> Stage2
    Tab3 -.-> Stage3
    Tab4 -.-> Stage4
    Tab5 -.-> Stage5
```

### Tab Implementation

The component uses native HTML radio inputs with DaisyUI tab styling for tab navigation [frontend/src/views/projects/ProjectDetail.vue:17-215](). The `activeTab` data property tracks the currently selected tab. Each tab panel contains either:

1. **Project Info Tab** - Editable form fields for project metadata with save button
2. **Stage Tabs** - Five instances of `StageContent` component, each bound to specific stage type

### Data Management

**Local State:**
```javascript
data() {
  return {
    loading: false,
    saving: false,
    project: null,
    stages: [],
    activeTab: 'info',
    editForm: { name, description, original_topic },
    savedScrollPosition: 0
  }
}
```

**Lifecycle Hooks:**
- `created()` - Fetches project data and establishes WebSocket connection [frontend/src/views/projects/ProjectDetail.vue:253-256]()
- `beforeDestroy()` - Disconnects WebSocket to prevent memory leaks [frontend/src/views/projects/ProjectDetail.vue:257-259]()

### Event Handling

The component acts as an event hub, receiving events from child `StageContent` components and coordinating actions:

| Event | Handler | Purpose |
|-------|---------|---------|
| `@execute` | `handleExecuteStage()` | Dispatches Vuex action to execute stage via Celery [frontend/src/views/projects/ProjectDetail.vue:325-337]() |
| `@save` | `handleSaveStage()` | Saves stage input/output data [frontend/src/views/projects/ProjectDetail.vue:339-355]() |
| `@stage-updated` | `handleStageUpdated()` | Refreshes data when stage updates via SSE [frontend/src/views/projects/ProjectDetail.vue:357-361]() |
| `@stage-completed` | `handleStageCompleted()` | Refreshes data when stage completes [frontend/src/views/projects/ProjectDetail.vue:363-369]() |
| `@generated` | `handleDraftGenerated()` | Refreshes after JianyingPro draft generation [frontend/src/views/projects/ProjectDetail.vue:404-409]() |

### Scroll Position Preservation

To maintain user context during real-time updates, the component implements scroll position preservation:

```javascript
async fetchData(preserveScroll = false) {
  if (preserveScroll) {
    this.savedScrollPosition = window.pageYOffset;
  }
  // ... fetch data ...
  if (preserveScroll) {
    this.$nextTick(() => {
      window.scrollTo(0, this.savedScrollPosition);
    });
  }
}
```

This prevents jarring scroll jumps when WebSocket events trigger data refreshes during stage execution.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:1-433]()

---

## StageContent Component Integration

Each of the five stage tabs uses the shared `StageContent` component with stage-specific props:

### StageContent Props Interface

```javascript
// Example usage in ProjectDetail.vue
<stage-content
  stage-type="rewrite"              // Stage identifier
  :stage="getStage('rewrite')"      // Stage data from API
  :all-stages="stages"              // All stages for dependency checking
  :project-id="project.id"          // Project context
  :original-topic="project?.original_topic"  // Initial input for rewrite
  @execute="handleExecuteStage"     // Execute stage event
  @save="handleSaveStage"           // Save stage data event
  @stage-updated="handleStageUpdated"     // Real-time update event
  @stage-completed="handleStageCompleted" // Completion event
/>
```

The `stage-type` prop determines which stage processor will be invoked on the backend. The component uses `getStage(stageType)` helper method to find the corresponding stage data from the `stages` array [frontend/src/views/projects/ProjectDetail.vue:321-323]().

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:115-126]()

---

## Form Validation and Error Handling

The application implements client-side validation for critical user inputs:

### Project Info Validation

```javascript
async handleSaveProjectInfo() {
  // Validate required fields
  if (!this.editForm.name || !this.editForm.name.trim()) {
    this.$message.error('项目名称不能为空');
    return;
  }
  
  if (!this.editForm.original_topic || !this.editForm.original_topic.trim()) {
    this.$message.error('原始文案不能为空');
    return;
  }
  
  // Trim whitespace before submission
  await this.updateProject({
    id: this.project.id,
    data: {
      name: this.editForm.name.trim(),
      description: this.editForm.description?.trim() || '',
      original_topic: this.editForm.original_topic.trim(),
    },
  });
}
```

The validation ensures that projects always have a name and original topic before they can be saved, preventing incomplete data from reaching the backend.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:371-402]()

---

## UI Feedback Patterns

The application uses consistent patterns for providing user feedback:

### Loading States

```javascript
// Component-level loading state
<loading-container :loading="loading">
  <!-- Content rendered when loading=false -->
</loading-container>

// Button-level loading state
<button :disabled="saving">
  <span v-if="saving" class="loading loading-spinner loading-sm"></span>
  {{ saving ? '保存中...' : '保存' }}
</button>
```

### Status Badges

The `StatusBadge` component provides visual indicators for project and stage status:

```javascript
<status-badge :status="project.status" type="project" />
<status-badge :status="stage.status" type="stage" />
```

Badge colors and labels automatically adapt based on status values (draft/processing/completed/failed/paused).

### Toast Messages

The application uses a global `$message` service for notifications:

```javascript
this.$message.success('保存成功');
this.$message.error('执行失败');
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:92-99](), [frontend/src/views/projects/ProjectList.vue:54-134]()

---

## API Communication Layer

The frontend communicates with the backend through a centralized Axios instance configured in the service layer:

### API Request Patterns

```mermaid
graph LR
    Component["Vue Component"]
    Action["Vuex Action"]
    API["api.js<br/>Axios Instance"]
    Django["Django REST API<br/>localhost:8000"]
    
    Component -->|"dispatch"| Action
    Action -->|"HTTP Request"| API
    API -->|"With JWT Token"| Django
    Django -->|"JSON Response"| API
    API -->|"Data"| Action
    Action -->|"commit"| Component
```

### Base URL Configuration

The Axios instance is configured with:
- Base URL: `http://localhost:8000/api/`
- Authorization header with JWT token from localStorage
- Request/response interceptors for error handling
- Timeout configuration

All API requests include the JWT authentication token obtained during login, enabling the backend to identify and authorize the current user.

**Sources:** Referenced in [frontend/src/views/projects/ProjectDetail.vue:261](), [frontend/src/views/projects/ProjectList.vue:192]()

---

## Utility Functions

The application includes helper utilities for common operations:

### Date Formatting

```javascript
import { formatDate } from '@/utils/helpers';

// Usage in template
{{ formatDate(project.created_at) }}
// Output: "2024-01-15 14:30:25"
```

The `formatDate` function provides consistent date/time display across the application, handling timezone conversion and locale formatting.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:227](), [frontend/src/views/projects/ProjectList.vue:162]()

---

