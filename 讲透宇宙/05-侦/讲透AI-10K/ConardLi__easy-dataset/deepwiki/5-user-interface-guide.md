<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 5 User Interface Guide · fetched 2026-11-19 -->

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js](app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js)
- [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js](app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js)
- [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js](app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js)
- [app/projects/[projectId]/settings/components/PromptDetail.js](app/projects/[projectId]/settings/components/PromptDetail.js)
- [app/projects/[projectId]/tasks/page.js](app/projects/[projectId]/tasks/page.js)
- [components/Navbar/DesktopMenus.js](components/Navbar/DesktopMenus.js)
- [components/Navbar/MobileDrawer.js](components/Navbar/MobileDrawer.js)
- [components/Navbar/NavigationTabs.js](components/Navbar/NavigationTabs.js)
- [components/Navbar/index.js](components/Navbar/index.js)
- [components/TaskIcon.js](components/TaskIcon.js)
- [components/datasets/EditableField.js](components/datasets/EditableField.js)
- [components/tasks/TaskFilters.js](components/tasks/TaskFilters.js)
- [components/text-split/ChunkViewDialog.js](components/text-split/ChunkViewDialog.js)
- [components/text-split/DomainAnalysis.js](components/text-split/DomainAnalysis.js)
- [components/text-split/MarkdownViewDialog.js](components/text-split/MarkdownViewDialog.js)

</details>



This comprehensive guide covers all user-facing interfaces in Easy Dataset, documenting the components, interactions, and workflows that users encounter throughout the application. The UI is built with Material-UI (MUI) v5, Next.js 14 App Router, and React 18, providing a responsive and accessible experience across desktop and mobile devices.

The application supports internationalization (i18n) with English, Chinese, and Turkish languages and includes both light and dark theme modes [components/Navbar/index.js:35-36]().

For detailed information about specific interfaces, see the subsections:
- **Navigation & Project Management** ([Navigation & Project Management](#5.1)) - Project switching, navbar, and mobile drawer.
- **File Upload Interface** ([File Upload Interface](#5.2)) - Document upload, file list, and PDF processing.
- **Text Splitting & Chunk Management** ([Text Splitting & Chunk Management](#5.3)) - Chunk viewing, editing, and batch operations.
- **Question Management Interface** ([Question Management Interface](#5.4)) - Question lists, templates, and tree views.
- **Dataset Management Interface** ([Dataset Management Interface](#5.5)) - Dataset review, editing, and export.
- **Multi-Turn Conversation Interface** ([Multi-Turn Conversation Interface](#5.6)) - Multi-turn conversation list view and export.

## Application Structure Overview

Easy Dataset uses a project-centric interface where all features are accessed within a project context. The main entry point is the home page showing the project list, and each project provides access to a suite of data creation and management tools.

### Application Routes and Pages

The application follows this route structure:

| Route | Component | Purpose |
|-------|-----------|---------|
| `/` | `app/page.js` | Home page with project list |
| `/projects/[projectId]/text-split` | [components/Navbar/DesktopMenus.js:64]() | File upload and text processing |
| `/projects/[projectId]/images` | [components/Navbar/DesktopMenus.js:80]() | Image data source management |
| `/projects/[projectId]/datasets` | [components/Navbar/DesktopMenus.js:121]() | Single-turn dataset management |
| `/projects/[projectId]/multi-turn` | [components/Navbar/DesktopMenus.js:139]() | Multi-turn conversation management |
| `/projects/[projectId]/tasks` | [app/projects/[projectId]/tasks/page.js:13]() | Background task monitoring |
| `/projects/[projectId]/blind-test-tasks` | [components/Navbar/DesktopMenus.js:218]() | Side-by-side model comparison (Arena) |

### User Journey Flow

The following diagram maps user intent to specific code entities and routes:

```mermaid
flowchart TB
    Start["User Starts App"] --> Home["app/page.js<br/>(Project List)"]
    Home --> Create["CreateProjectDialog<br/>(POST /api/projects)"]
    
    subgraph "Project Workspace"
        Nav["components/Navbar/index.js<br/>(Navigation Hub)"]
        Source["app/projects/[id]/text-split/page.js<br/>(Ingest Data)"]
        QA["app/projects/[id]/questions/page.js<br/>(Manage Q&A)"]
        Data["app/projects/[id]/datasets/page.js<br/>(Final Dataset)"]
        Eval["app/projects/[id]/blind-test-tasks/page.js<br/>(Model Evaluation)"]
    end

    Home --> Nav
    Nav --> Source
    Source --> QA
    QA --> Data
    Nav --> Eval
```
Sources: [components/Navbar/index.js:30-36](), [components/Navbar/DesktopMenus.js:62-230](), [app/projects/[projectId]/tasks/page.js:13]()

## Main UI Components

### Navigation Components

The navigation system consists of three main components providing desktop and mobile experiences:

**Navbar Structure (Desktop):**
The `Navbar` component serves as the global header. It includes a `Logo`, `NavigationTabs` for primary routing, and `ActionButtons` for theme/language switching [components/Navbar/index.js:159-207]().

**Component Breakdown:**

| Component | File | Description |
|-----------|------|-------------|
| Logo | `components/Navbar/Logo.js` | Clickable logo linking to home page. |
| DesktopMenus | [components/Navbar/DesktopMenus.js:23]() | Hover menus for Data Source, Datasets, and Evaluation. |
| NavigationTabs | `components/Navbar/NavigationTabs.js` | Desktop tabs for quick switching between project modules. |
| MobileDrawer | [components/Navbar/MobileDrawer.js:44]() | Mobile slide-out navigation drawer with collapsed menus. |
| TaskIcon | [components/TaskIcon.js:18]() | Displays active background tasks and provides a quick-action menu for batch generation [components/TaskIcon.js:135-223](). |

**Mobile Navigation:**
The mobile interface uses a drawer that slides in from the left, providing expandable menu sections for Data Sources, Datasets, and Evaluation [components/Navbar/MobileDrawer.js:101-204]().

Sources: [components/Navbar/index.js:149-207](), [components/Navbar/DesktopMenus.js:36-172](), [components/Navbar/MobileDrawer.js:60-143](), [components/TaskIcon.js:181-223]()

### Background Task Monitoring

Users can monitor long-running operations (like question generation or PDF parsing) via the `TasksPage`. This page provides:
- **Global Progress**: A linear progress bar showing overall completion for active tasks [app/projects/[projectId]/tasks/page.js:152-160]().
- **Filtering**: Ability to filter tasks by status (Processing, Completed, Failed, Aborted) and type [app/projects/[projectId]/tasks/page.js:142-150]().
- **Task Management**: Actions to abort or delete specific background tasks [app/projects/[projectId]/tasks/page.js:78-114]().

Sources: [app/projects/[projectId]/tasks/page.js:25-28](), [components/tasks/TaskFilters.js:1-10]()

## Specialized Evaluation Interfaces

### Blind Test (Arena) Interface
The `BlindTestInProgress` component provides a side-by-side comparison interface for evaluating two models [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:35]().
- **Streaming Responses**: Real-time display of model outputs [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:168-182]().
- **Reasoning Display**: Support for visualizing `<think>` tags or reasoning processes [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:97-162]().
- **Voting**: Interface for users to vote "Left Better", "Right Better", "Both Good", or "Both Bad" [app/projects/[projectId]/blind-test-tasks/components/ResultDetailList.js:158-182]().

### Automated Evaluation Review
The `QuestionCard` component displays results from automated evaluation tasks, including:
- **Scoring**: Visual indicators for correct/incorrect answers [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:142-144]().
- **Judge Feedback**: AI-generated reasoning for the assigned score [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:121-137]().

Sources: [app/projects/[projectId]/blind-test-tasks/components/BlindTestInProgress.js:189-203](), [app/projects/[projectId]/eval-tasks/[taskId]/components/QuestionCard.js:31-43]()

## Common UI Patterns

### Data Editing and Visualization
- **EditableField**: A reusable component supporting Markdown preview, raw text editing, and AI-powered optimization [components/datasets/EditableField.js:95-108](). It includes character and token counts [components/datasets/EditableField.js:174-214]().
- **DomainAnalysis**: A tree-based interface for managing project taxonomies (tags) [components/text-split/DomainAnalysis.js:55-171]().
- **MarkdownViewDialog**: A dialog for viewing document content with a "Custom Split Mode" that allows users to manually define chunk boundaries by selecting text [components/text-split/MarkdownViewDialog.js:27-124]().

### Feedback and Notifications
- **Toasts**: Uses `sonner` for immediate feedback on actions like task creation or deletion [components/TaskIcon.js:109-116]().
- **Progress Indicators**: Integrated `CircularProgress` within task icons to indicate active background processing [components/TaskIcon.js:138-144]().

```mermaid
graph TD
    subgraph "UI Component Entities"
        Editable["EditableField.js"]
        TaskBtn["TaskIcon.js"]
        Markdown["MarkdownViewDialog.js"]
        Arena["BlindTestInProgress.js"]
    end

    subgraph "Logic & State"
        Jotai["lib/store.js (selectedModelInfoAtom)"]
        Hook["useFileProcessingStatus.js"]
        API["/api/projects/[id]/tasks"]
    end

    TaskBtn --> Jotai
    TaskBtn --> Hook
    TaskBtn --> API
    Arena --> Editable
```
Sources: [components/datasets/EditableField.js:23-90](), [components/text-split/DomainAnalysis.js:184-212](), [components/TaskIcon.js:25-26]()

---

