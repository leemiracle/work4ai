<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 2 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.ui](Dockerfile.ui)
- [cvat-core/src/annotations-collection.ts](cvat-core/src/annotations-collection.ts)
- [cvat-core/src/annotations.ts](cvat-core/src/annotations.ts)
- [cvat-core/src/api-implementation.ts](cvat-core/src/api-implementation.ts)
- [cvat-core/src/api.ts](cvat-core/src/api.ts)
- [cvat-core/src/enums.ts](cvat-core/src/enums.ts)
- [cvat-core/src/frames.ts](cvat-core/src/frames.ts)
- [cvat-core/src/index.ts](cvat-core/src/index.ts)
- [cvat-core/src/object-state.ts](cvat-core/src/object-state.ts)
- [cvat-core/src/server-proxy.ts](cvat-core/src/server-proxy.ts)
- [cvat-core/src/server-response-types.ts](cvat-core/src/server-response-types.ts)
- [cvat-core/src/session-implementation.ts](cvat-core/src/session-implementation.ts)
- [cvat-core/src/session.ts](cvat-core/src/session.ts)
- [cvat-ui/src/actions/annotation-actions.ts](cvat-ui/src/actions/annotation-actions.ts)
- [cvat-ui/src/actions/auth-actions.ts](cvat-ui/src/actions/auth-actions.ts)
- [cvat-ui/src/actions/plugins-actions.ts](cvat-ui/src/actions/plugins-actions.ts)
- [cvat-ui/src/components/cvat-app.tsx](cvat-ui/src/components/cvat-app.tsx)
- [cvat-ui/src/components/header/header.tsx](cvat-ui/src/components/header/header.tsx)
- [cvat-ui/src/components/login-page/login-page.tsx](cvat-ui/src/components/login-page/login-page.tsx)
- [cvat-ui/src/components/project-page/details.tsx](cvat-ui/src/components/project-page/details.tsx)
- [cvat-ui/src/components/project-page/styles.scss](cvat-ui/src/components/project-page/styles.scss)
- [cvat-ui/src/components/register-page/register-page.tsx](cvat-ui/src/components/register-page/register-page.tsx)
- [cvat-ui/src/components/reset-password-confirm-page/reset-password-confirm-page.tsx](cvat-ui/src/components/reset-password-confirm-page/reset-password-confirm-page.tsx)
- [cvat-ui/src/components/reset-password-page/reset-password-page.tsx](cvat-ui/src/components/reset-password-page/reset-password-page.tsx)
- [cvat-ui/src/components/task-page/details.tsx](cvat-ui/src/components/task-page/details.tsx)
- [cvat-ui/src/components/task-page/job-list.tsx](cvat-ui/src/components/task-page/job-list.tsx)
- [cvat-ui/src/components/task-page/styles.scss](cvat-ui/src/components/task-page/styles.scss)
- [cvat-ui/src/components/task-page/user-selector.tsx](cvat-ui/src/components/task-page/user-selector.tsx)
- [cvat-ui/src/components/tasks-page/styles.scss](cvat-ui/src/components/tasks-page/styles.scss)
- [cvat-ui/src/components/tasks-page/task-item.tsx](cvat-ui/src/components/tasks-page/task-item.tsx)
- [cvat-ui/src/cvat-core-wrapper.ts](cvat-ui/src/cvat-core-wrapper.ts)
- [cvat-ui/src/index.tsx](cvat-ui/src/index.tsx)
- [cvat-ui/src/reducers/annotation-reducer.ts](cvat-ui/src/reducers/annotation-reducer.ts)
- [cvat-ui/src/reducers/auth-reducer.ts](cvat-ui/src/reducers/auth-reducer.ts)
- [cvat-ui/src/reducers/index.ts](cvat-ui/src/reducers/index.ts)
- [cvat-ui/src/reducers/notifications-reducer.ts](cvat-ui/src/reducers/notifications-reducer.ts)
- [cvat-ui/src/reducers/plugins-reducer.ts](cvat-ui/src/reducers/plugins-reducer.ts)
- [cvat-ui/src/reducers/root-reducer.ts](cvat-ui/src/reducers/root-reducer.ts)
- [cvat-ui/src/utils/hooks.ts](cvat-ui/src/utils/hooks.ts)
- [cvat-ui/webpack.config.js](cvat-ui/webpack.config.js)

</details>



## Purpose and Scope

This document describes the frontend architecture of CVAT, including the multi-package structure, state management, component organization, canvas rendering system, and data flow patterns. It covers the React application (`cvat-ui`), core business logic (`cvat-core`), and rendering layers (`cvat-canvas`, `cvat-canvas3d`).

For details on specific subsystems, see the following child pages:
- [Application Structure](#2.1) — Detailed Redux state, routing, and component organization.
- [Canvas System](#2.2) — MVC architecture of 2D and 3D annotation engines.
- [Build and Deployment](#2.3) — Webpack build process and Docker/Nginx configuration.

---

## Architecture Overview

CVAT's frontend follows a **strict layered architecture** where UI components interact with business logic through Redux state management, which in turn communicates with the backend via the `cvat-core` library. This separation ensures clean boundaries and testability.

```mermaid
graph TB
    subgraph "Presentation Layer (cvat-ui)"
        [ReactComponents] -->|dispatch actions| [ReduxStore]
        [ReduxStore] -->|select state| [ReactComponents]
    end
    
    subgraph "Business Logic Layer (cvat-core)"
        [CVATCore] --> [AnnotationsManager]
        [CVATCore] --> [FrameProvider]
    end
    
    subgraph "Rendering Layer"
        [Canvas2D]
        [Canvas3D]
    end
    
    subgraph "Data Layer"
        [CVATData]
        [ServerProxy]
    end
    
    [ReduxStore] -->|call methods| [CVATCore]
    [ReactComponents] --> [Canvas2D]
    [ReactComponents] --> [Canvas3D]
    [FrameProvider] --> [CVATData]
    [CVATCore] --> [ServerProxy]
    
    [ReactComponents] --- [cvat-ui/src/components/cvat-app.tsx]
    [ReduxStore] --- [cvat-ui/src/reducers/index.ts]
    [CVATCore] --- [cvat-core/src/api-implementation.ts]
    [ServerProxy] --- [cvat-core/src/server-proxy.ts]
```

Sources: [cvat-ui/src/components/cvat-app.tsx:6-90](), [cvat-ui/src/reducers/index.ts:1-17]()

---

## Multi-Package Structure

CVAT is managed as a **Yarn workspace** with five interdependent packages. Each package has a specific responsibility and dependency hierarchy defined in `Dockerfile.ui` [Dockerfile.ui:12-16]().

| Package | Location | Purpose |
|---------|----------|---------|
| **cvat-ui** | `cvat-ui/` | React application, Redux state, and UI components. |
| **cvat-core** | `cvat-core/` | Business logic, API client, and session management. |
| **cvat-canvas** | `cvat-canvas/` | 2D annotation canvas (Fabric.js based). |
| **cvat-canvas3d** | `cvat-canvas3d/` | 3D point cloud annotation canvas. |
| **cvat-data** | `cvat-data/` | Frame decoding and chunk management. |

Sources: [Dockerfile.ui:12-16](), [cvat-ui/webpack.config.js:104-115]()

---

## cvat-core: Business Logic Layer

The `cvat-core` package provides a unified API for interacting with the CVAT backend. It abstracts away HTTP communication via `server-proxy.ts` [cvat-core/src/server-proxy.ts:72-112]() and manages client-side sessions.

### Core Entities
- **Session**: Base class for `Task` and `Job`, managing annotations and frames [cvat-core/src/session.ts:33-192]().
- **ObjectState**: Represents the state of an annotation object at a specific frame [cvat-core/src/cvat-core-wrapper.ts:86]().
- **FramesMetaData**: Manages metadata for video/image sequences, including deleted frames and chunks [cvat-core/src/frames.ts:107-130]().

For details on core integration, see [Application Structure](#2.1).

Sources: [cvat-core/src/session.ts:33-192](), [cvat-core/src/frames.ts:107-130](), [cvat-core/src/server-proxy.ts:7-26]()

---

## State Management

CVAT uses **Redux** for global state management. The `CombinedState` [cvat-ui/src/reducers/index.ts:280-300]() interface defines the structure of the application state.

### Key State Slices
- **Auth**: User authentication status and API tokens [cvat-ui/src/reducers/index.ts:52-63]().
- **Annotation**: The most complex slice, managing the current `Job` instance, `Canvas` state, and annotation `history` [cvat-ui/src/reducers/annotation-reducer.ts:68-193]().
- **Tasks/Projects/Jobs**: Lists and query parameters for resource management [cvat-ui/src/reducers/index.ts:98-182]().
- **Notifications**: Centralized error and message handling [cvat-ui/src/reducers/notifications-reducer.ts:57-216]().

```mermaid
graph TD
    [CombinedState] --> [AuthState]
    [CombinedState] --> [AnnotationState]
    [CombinedState] --> [TasksState]
    [CombinedState] --> [NotificationsState]
    
    [AnnotationState] --> [JobInstance]
    [AnnotationState] --> [CanvasInstance]
    [AnnotationState] --> [PlayerState]
    
    [JobInstance] --- [cvat-core/src/session.ts]
    [CanvasInstance] --- [cvat-canvas-wrapper]
```

Sources: [cvat-ui/src/reducers/index.ts:280-300](), [cvat-ui/src/reducers/annotation-reducer.ts:68-193](), [cvat-ui/src/actions/annotation-actions.ts:85-172]()

---

## Component Organization and Routing

The `CVATApplication` component [cvat-ui/src/components/cvat-app.tsx:143]() acts as the root, managing high-level routing via `react-router`.

### Major Routes
- `/tasks`: `TasksPageContainer` [cvat-ui/src/components/cvat-app.tsx:38]()
- `/projects`: `ProjectsPageComponent` [cvat-ui/src/components/cvat-app.tsx:42]()
- `/tasks/:tid/jobs/:jid`: `AnnotationPageContainer` [cvat-ui/src/components/cvat-app.tsx:64]()
- `/models`: `ModelsPageComponent` [cvat-ui/src/components/cvat-app.tsx:36]()

For details on the component tree, see [Application Structure](#2.1).

Sources: [cvat-ui/src/components/cvat-app.tsx:18-91]()

---

## Canvas and Rendering

The annotation interface relies on specialized canvas packages. Both 2D and 3D canvases use an MVC pattern to handle complex interactions like drawing, editing, and AI-assisted annotation.

- **cvat-canvas**: Handles 2D shapes (rectangles, polygons, masks) using Fabric.js.
- **cvat-canvas3d**: Handles point cloud visualization and cuboid placement.

For details on the rendering pipeline and interaction handlers, see [Canvas System](#2.2).

Sources: [cvat-ui/src/reducers/annotation-reducer.ts:72-91](), [cvat-ui/src/actions/annotation-actions.ts:9-17]()

---

## Build and Deployment

CVAT uses **Webpack** for bundling and **Yarn** for dependency management. The build process is containerized using a multi-stage `Dockerfile.ui` [Dockerfile.ui:1-40]().

- **Webpack**: Configured to handle TypeScript, SCSS, and a dynamic plugin system [cvat-ui/webpack.config.js:46-66]().
- **Nginx**: Serves the static assets and provides a reverse proxy for the API [Dockerfile.ui:35-40]().

For details on build configurations and environment variables, see [Build and Deployment](#2.3).

Sources: [cvat-ui/webpack.config.js:13-66](), [Dockerfile.ui:1-40]()

---

