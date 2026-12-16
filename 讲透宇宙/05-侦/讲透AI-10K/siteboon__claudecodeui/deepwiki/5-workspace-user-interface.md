<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 5 Workspace User Interface · fetched 2026-11-19 -->

# Workspace User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [public/manifest.json](public/manifest.json)
- [src/index.css](src/index.css)
- [src/modules/project-workspace/ProjectMainRegion.tsx](src/modules/project-workspace/ProjectMainRegion.tsx)
- [src/modules/project-workspace/WorkspaceMain.tsx](src/modules/project-workspace/WorkspaceMain.tsx)
- [src/modules/project-workspace/context/ProjectsStateContext.tsx](src/modules/project-workspace/context/ProjectsStateContext.tsx)
- [src/modules/project-workspace/hooks/useSessionTitleRename.ts](src/modules/project-workspace/hooks/useSessionTitleRename.ts)
- [src/modules/project-workspace/tests/projectsStateRenameSession.test.ts](src/modules/project-workspace/tests/projectsStateRenameSession.test.ts)
- [src/modules/project-workspace/tests/workspaceTitleRename.test.tsx](src/modules/project-workspace/tests/workspaceTitleRename.test.tsx)

</details>



## Purpose and Scope

This page introduces the non-chat parts of the workspace and how they fit together: project and session state, the workspace’s feature panels, and the global styling and PWA shell. It is a high-level map; implementation details are covered in the child pages linked below.

`ProjectsStateProvider` wraps project and session state for workspace consumers, while `ProjectMainRegion` passes that state into `WorkspaceMain`. The workspace composes the chat interface with file, editor, shell, source-control, task, browser, and plugin features. [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/ProjectMainRegion.tsx:7-28](), [src/modules/project-workspace/WorkspaceMain.tsx:3-17]()

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/ProjectMainRegion.tsx:7-28](), [src/modules/project-workspace/WorkspaceMain.tsx:3-17]()

## Workspace at a Glance

The workspace brings together project/session navigation and the selected project’s main working area. `WorkspaceMain` receives the selected project, selected session, active tab, and navigation callbacks; it renders a header and feature content when a project is selected, or a loading/empty state otherwise. [src/modules/project-workspace/WorkspaceMain.tsx:19-40](), [src/modules/project-workspace/WorkspaceMain.tsx:136-168]()

### From Workspace Concepts to Code Entities

This diagram maps user-facing workspace concepts to the components and state interfaces that represent them in code.

```mermaid
flowchart LR
    User["Project and session selection"] --> Provider["ProjectsStateProvider"]
    Provider --> Hook["useProjectsState"]
    Hook --> MainContext["ProjectMainContext"]
    MainContext --> MainRegion["ProjectMainRegion"]
    MainRegion --> Workspace["WorkspaceMain"]
    Workspace --> Header["WorkspaceHeader"]
    Workspace --> Tabs["activeTab and setActiveTab"]
```

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:5-6](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:87-117](), [src/modules/project-workspace/ProjectMainRegion.tsx:7-28](), [src/modules/project-workspace/ProjectMainRegion.tsx:52-71](), [src/modules/project-workspace/WorkspaceMain.tsx:11-17](), [src/modules/project-workspace/WorkspaceMain.tsx:144-156]()

### From Workspace Tasks to Feature Panels

The selected project and `activeTab` determine which working surface is in use. The workspace imports the feature modules directly, including `FileTree`, `StandaloneShell`, `GitPanel`, `BrowserUsePanel`, and `EditorSidebar`; task and browser tab visibility also depends on their respective feature settings. [src/modules/project-workspace/WorkspaceMain.tsx:3-17](), [src/modules/project-workspace/WorkspaceMain.tsx:65-74]()

```mermaid
flowchart TD
    Workspace["WorkspaceMain"] --> TabState["activeTab"]
    TabState --> Chat["ChatInterface"]
    TabState --> Files["FileTree"]
    Files --> Editor["EditorSidebar"]
    TabState --> Shell["StandaloneShell"]
    TabState --> Git["GitPanel"]
    TabState --> Tasks["TaskMasterPanel"]
    TabState --> Browser["BrowserUsePanel"]
    TabState --> Plugin["PluginTabContent"]
    TaskSetting["tasksEnabled and isTaskMasterInstalled"] --> Tasks
    BrowserSetting["useBrowserUseEnabled"] --> Browser
```

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:3-17](), [src/modules/project-workspace/WorkspaceMain.tsx:65-74](), [src/modules/project-workspace/WorkspaceMain.tsx:144-168]()

## Project and Session Navigation

Project and session state is exposed to workspace regions through separate contexts for sidebar, main, commands, effects, and active-session data. The main context includes the selected project and session, tab controls, project selection, refresh, and session rename operations. For navigation controls and project/session interactions, see [Project and Session Navigation](#5.1). [src/modules/project-workspace/context/ProjectsStateContext.tsx:10-59](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:87-117]()

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:10-59](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:87-117]()

## Project Workspace State

`ProjectsStateProvider` invokes `useProjectsState` and distributes selected pieces of its result through memoized contexts. `ProjectMainRegion` reads the main-state context and binds it to `WorkspaceMain`, keeping state orchestration separate from the feature-panel composition. For tabs, session resolution, event updates, and header state, see [Project Workspace State](#5.2). [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:78-117](), [src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:78-117](), [src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()

## File Tree and Code Editor

The file tree and editor are integrated into the project workspace: `WorkspaceMain` imports `FileTree` and `EditorSidebar`, and its file-opening callbacks can switch to the files tab or open an editor panel while preserving the current tab. For the file-tree service, editor behavior, diffs, and related tools, see [File Tree and Code Editor](#5.3). [src/modules/project-workspace/WorkspaceMain.tsx:3-4](), [src/modules/project-workspace/WorkspaceMain.tsx:13-14](), [src/modules/project-workspace/WorkspaceMain.tsx:115-130]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:3-4](), [src/modules/project-workspace/WorkspaceMain.tsx:13-14](), [src/modules/project-workspace/WorkspaceMain.tsx:115-130]()

## Source Control: Git Panel and Worktrees

`GitPanel` is one of the feature modules available to the project workspace. The workspace also passes project-selection and project-refresh callbacks, which allow integrated features to coordinate with project state. For Git command handling, panel behavior, and worktrees, see [Source Control: Git Panel and Worktrees](#5.4). [src/modules/project-workspace/WorkspaceMain.tsx:6](), [src/modules/project-workspace/WorkspaceMain.tsx:34-36](), [src/modules/project-workspace/WorkspaceMain.tsx:52-60]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:6](), [src/modules/project-workspace/WorkspaceMain.tsx:34-36](), [src/modules/project-workspace/WorkspaceMain.tsx:52-60]()

## Terminal and Shell Integration

The workspace imports `StandaloneShell` as a project feature alongside the file, Git, and chat panels. This page identifies its place in the workspace; PTY lifecycle and shell behavior are covered in [Terminal and Shell Integration](#5.5). [src/modules/project-workspace/WorkspaceMain.tsx:3-6]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:3-6]()

## Browser Use Panel

The browser panel is integrated through `BrowserUsePanel` and `useBrowserUseEnabled`. `WorkspaceMain` derives whether the browser tab should be shown from that feature flag and returns to the chat tab if browser use becomes unavailable while that tab is active. For service routes and browser interactions, see [Browser Use Panel](#5.6). [src/modules/project-workspace/WorkspaceMain.tsx:8](), [src/modules/project-workspace/WorkspaceMain.tsx:65-66](), [src/modules/project-workspace/WorkspaceMain.tsx:73-74](), [src/modules/project-workspace/WorkspaceMain.tsx:102-106]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:8](), [src/modules/project-workspace/WorkspaceMain.tsx:65-66](), [src/modules/project-workspace/WorkspaceMain.tsx:73-74](), [src/modules/project-workspace/WorkspaceMain.tsx:102-106]()

## Styling, Theming and PWA

Global styles are defined in `src/index.css`, which declares base design tokens and dark-mode overrides, plus safe-area and mobile-navigation variables. The HTML entry point references the PWA manifest and registers `/sw.js`; the manifest configures standalone display and lists application icons. For styling tokens, theming, and PWA assets, see [Styling, Theming and PWA](#5.7). [src/index.css:24-75](), [src/index.css:87-119](), [index.html:18-24](), [index.html:41-54](), [public/manifest.json:1-10](), [public/manifest.json:11-59]()

Sources: [src/index.css:24-75](), [src/index.css:87-119](), [index.html:18-24](), [index.html:41-54](), [public/manifest.json:1-10](), [public/manifest.json:11-59]()

---

