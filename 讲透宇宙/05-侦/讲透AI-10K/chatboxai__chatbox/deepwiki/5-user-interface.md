<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 5 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/Sidebar.tsx](src/renderer/Sidebar.tsx)
- [src/renderer/components/common/MessageLayoutPreview.tsx](src/renderer/components/common/MessageLayoutPreview.tsx)
- [src/renderer/components/settings/provider/ProviderList.tsx](src/renderer/components/settings/provider/ProviderList.tsx)
- [src/renderer/modals/SessionSettings.tsx](src/renderer/modals/SessionSettings.tsx)
- [src/renderer/routes/about.tsx](src/renderer/routes/about.tsx)
- [src/renderer/routes/index.tsx](src/renderer/routes/index.tsx)
- [src/renderer/routes/session/$sessionId.tsx](src/renderer/routes/session/$sessionId.tsx)
- [src/renderer/routes/settings/chat.tsx](src/renderer/routes/settings/chat.tsx)
- [src/renderer/routes/settings/route.tsx](src/renderer/routes/settings/route.tsx)
- [src/renderer/utils/feature-flags.ts](src/renderer/utils/feature-flags.ts)

</details>



This document provides a high-level overview of Chatbox's user interface architecture, component system, and design patterns. It covers the React-based UI architecture, the layout system, and how the interface adapts across different platforms.

For detailed information about specific UI components like `Sidebar`, `MessageList`, and `InputBox`, see [Core Interface Components](#5.1). For configuration panels and settings dialogs, see [Settings and Configuration UI](#5.2). For the theme system and design tokens, see [Theme System](#5.3). For multi-language support and localization, see [Internationalization (i18n)](#5.4). For keyboard navigation and accessibility, see [Keyboard Shortcuts and Navigation](#5.5). For markdown and media rendering, see [Message Rendering and Display](#5.6).

## UI Architecture Overview

Chatbox uses a React-based renderer process, combining **Material-UI (MUI)** and **Mantine** component libraries. The application utilizes **TanStack Router** for navigation and **NiceModal** for imperative modal management.

### UI Architecture Diagram

```mermaid
graph TB
    subgraph "Root Layout & Providers"
        MantineProvider["MantineProvider"]
        MUIThemeProvider["MUI ThemeProvider"]
        NiceModalProvider["NiceModal.Provider"]
        Router["TanStack Router (Outlet)"]
    end
    
    subgraph "Main Application Shell"
        AppShell["Flex Container (h-full)"]
        Sidebar["Sidebar.tsx (SwipeableDrawer)"]
        MainContent["Main Content Area (flex-col)"]
    end
    
    subgraph "Primary Routes"
        IndexRoute["/ (Index.tsx)"]
        SessionRoute["/session/$sessionId ($sessionId.tsx)"]
        SettingsRoute["/settings (route.tsx)"]
        AboutRoute["/about (about.tsx)"]
    end
    
    subgraph "Key UI Entities"
        SessionList["SessionList.tsx"]
        MessageList["MessageList.tsx"]
        InputBox["InputBox.tsx"]
        SessionSettings["SessionSettings.tsx (Modal)"]
    end
    
    NiceModalProvider --> AppShell
    AppShell --> Sidebar
    AppShell --> MainContent
    MainContent --> Router
    
    Router --> IndexRoute
    Router --> SessionRoute
    Router --> SettingsRoute
    Router --> AboutRoute
    
    Sidebar --> SessionList
    SessionRoute --> MessageList
    SessionRoute --> InputBox
    SessionRoute --> SessionSettings
```

Sources: [src/renderer/Sidebar.tsx:121-145](), [src/renderer/routes/index.tsx:35-44](), [src/renderer/routes/session/$sessionId.tsx:170-193](), [src/renderer/routes/settings/route.tsx:105-125]()

## Component Hierarchy and Layout Structure

The UI is organized into a sidebar for navigation and a main content area that dynamically switches based on the active route.

### Sidebar and Navigation
The `Sidebar` component [src/renderer/Sidebar.tsx:36]() uses a `SwipeableDrawer` from MUI to manage navigation. It features a responsive width [src/renderer/Sidebar.tsx:49]() and supports a "Chat" vs "Task" mode toggle via `SegmentedControl` [src/renderer/Sidebar.tsx:183-186]().

*   **Session Management**: Displays conversation history via `SessionList` [src/renderer/Sidebar.tsx:20]().
*   **Action Triggers**: Provides buttons for creating new chat sessions [src/renderer/Sidebar.tsx:59](), image creation sessions [src/renderer/Sidebar.tsx:68](), and tasks [src/renderer/Sidebar.tsx:76]().

### Chat Interface
The core chat experience is handled in the session route [src/renderer/routes/session/$sessionId.tsx:25](). It orchestrates the `Header`, `MessageList`, and `InputBox` components.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Message Display** | `MessageList` | Renders the conversation history for a specific session [src/renderer/routes/session/$sessionId.tsx:174](). |
| **Input Area** | `InputBox` | Handles user text input, file attachments, and model selection [src/renderer/routes/session/$sessionId.tsx:178-190](). |
| **Configuration** | `SessionSettings` | A modal for adjusting session-specific parameters like system prompts and temperature [src/renderer/modals/SessionSettings.tsx:53](). |

## Settings and Configuration Layout

The settings interface [src/renderer/routes/settings/route.tsx:98]() uses a split-view layout. On desktop, it shows a vertical navigation bar on the left and content on the right. On mobile, it transitions to a full-screen drill-down list.

```mermaid
graph LR
    subgraph "Settings Navigation (ITEMS)"
        ChatboxAI["Chatbox AI"]
        Provider["Model Provider"]
        Models["Default Models"]
        Shortcuts["Keyboard Shortcuts"]
        General["General Settings"]
    end

    subgraph "Settings Components"
        ProviderList["ProviderList.tsx"]
        ChatSettings["/settings/chat (RouteComponent)"]
    end

    ChatboxAI --> ChatSettings
    Provider --> ProviderList
```

Sources: [src/renderer/routes/settings/route.tsx:29-92](), [src/renderer/components/settings/provider/ProviderList.tsx:38](), [src/renderer/routes/settings/chat.tsx:25]()

## Responsive Design and Platform Adaptations

Chatbox dynamically adjusts its interface based on screen size and target platform:

*   **Screen Adaptation**: The `useIsSmallScreen` hook [src/renderer/hooks/useScreenChange.ts]() is used extensively to switch between persistent sidebars and temporary drawers [src/renderer/Sidebar.tsx:123]().
*   **Platform Specifics**: 
    *   **macOS/Windows**: Reserved space for window controls is handled by `useNeedRoomForWinControls` [src/renderer/Sidebar.tsx:153]().
    *   **iOS**: Swipe-to-open functionality is enabled specifically for iOS [src/renderer/Sidebar.tsx:144]().
    *   **Mobile**: Certain desktop-only features like keyboard shortcuts are hidden [src/renderer/routes/settings/route.tsx:78-86]().
*   **RTL Support**: The UI layout is flipped for Arabic (`ar`) language support, affecting drawer anchors and text direction [src/renderer/Sidebar.tsx:122-142]().

## User Interaction Patterns

*   **Imperative Modals**: Using `@ebay/nice-modal-react`, complex UIs like `SessionSettingsModal` [src/renderer/modals/SessionSettings.tsx:53]() can be invoked from business logic without prop-drilling.
*   **Message Layouts**: Users can choose between "Classic" (left-aligned) and "Bubble" message layouts [src/renderer/components/common/MessageLayoutPreview.tsx:15-22]().
*   **Real-time Updates**: The UI reflects generation states (e.g., `generating` flag) to show/hide stop buttons and scroll to bottom automatically [src/renderer/routes/session/$sessionId.tsx:187-189]().

Sources: [src/renderer/routes/session/$sessionId.tsx:148-157](), [src/renderer/modals/SessionSettings.tsx:156-169](), [src/renderer/components/common/MessageLayoutPreview.tsx:24-52]()

---

