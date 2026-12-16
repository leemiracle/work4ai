<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 4 User Interface · fetched 2026-11-18 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/chat-list.tsx](app/components/chat-list.tsx)
- [app/components/home.module.scss](app/components/home.module.scss)
- [app/components/home.tsx](app/components/home.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/components/sidebar.tsx](app/components/sidebar.tsx)
- [app/components/ui-lib.module.scss](app/components/ui-lib.module.scss)
- [app/components/ui-lib.tsx](app/components/ui-lib.tsx)
- [app/styles/globals.scss](app/styles/globals.scss)

</details>



This document provides a comprehensive overview of the WebLLM Chat user interface system, explaining its structure, components, theming, and responsive design. It focuses on the frontend presentation layer that users interact with, while the underlying state management and data flow are covered in [State Management](#2.2).

## 1. UI Architecture Overview

The WebLLM Chat application is built with a responsive, component-based UI architecture designed to provide a clean chat experience while maintaining flexibility across different screen sizes and devices.

### Component Structure Diagram

```mermaid
graph TD
    subgraph "Root Component"
        App["App"] --> Home["Home"]
        Home --> Router["Router"]
        Router --> Screen["Screen"]
    end

    subgraph "Main Layout"
        Screen --> SideBar["SideBar"]
        Screen --> WindowContent["WindowContent"]
    end
    
    subgraph "Content Routes"
        WindowContent --> ChatRoute["Chat Route"]
        WindowContent --> SettingsRoute["Settings Route"]
        WindowContent --> TemplatesRoute["Templates Route"]
    end

    subgraph "Sidebar Components"
        SideBar --> SidebarHeader["SidebarHeader"]
        SideBar --> ChatList["ChatList"]
        SideBar --> SidebarActions["SidebarActions"]
    end

    subgraph "UI Library"
        UILib["UI-Lib"] --> Modal["Modal"]
        UILib --> List["List"]
        UILib --> ListItem["ListItem"]
        UILib --> Input["Input"]
        UILib --> Toast["Toast"]
        UILib --> Selector["Selector"]
    end
    
    WindowContent -- "renders based on route" --> UILib
```

Sources:
- [app/components/home.tsx:6-46]()
- [app/components/home.tsx:128-162]()
- [app/components/ui-lib.tsx:19-180]()

The UI architecture follows a hierarchical structure where the App component initializes the core application, and the Home component sets up routing and global contexts. The Screen component then divides the interface into the SideBar and WindowContent areas, with different content rendered based on the current route.

## 2. Layout System

The application uses a flexible layout system with a resizable sidebar and main content area, managed through CSS variables and React components.

### Layout Structure Diagram

```mermaid
graph TD
    subgraph "Screen Component"
        Container["Container div"] --> SideBar["Sidebar"]
        Container --> WindowContent["Window Content"]
    end
    
    subgraph "CSS Variables"
        Variables["Layout Variables"] --> SidebarWidth["--sidebar-width"]
        Variables --> WindowWidth["--window-width"]
        Variables --> WindowHeight["--window-height"]
        Variables --> ContentWidth["--window-content-width"]
    end
    
    SidebarWidth --> SideBar
    ContentWidth --> WindowContent

    subgraph "Responsive Behavior"
        ResponsiveLogic["Media Queries"] --> MobileLayout["Mobile Layout"]
        ResponsiveLogic --> DesktopLayout["Desktop Layout"]
        DragBehavior["Sidebar Drag"] -- "updates" --> SidebarWidth
    end
```

Sources:
- [app/components/home.module.scss:1-42]()
- [app/components/home.tsx:128-162]()
- [app/styles/globals.scss:66-89]()

The layout is dynamically adjusted using CSS variables defined at the root level and modified based on user interactions and screen size. The main container has customizable width and height, while the sidebar width can be adjusted through dragging.

Key layout features:
- Resizable sidebar with drag functionality
- Responsive design for mobile and desktop screens
- CSS variables for dynamic layout control
- Collapsible sidebar in narrow mode

### CSS Variables System 

The application uses a comprehensive set of CSS variables to manage layout dimensions and styling properties:

```
--window-width: 90vw
--window-height: 90vh
--sidebar-width: 300px (default)
--window-content-width: calc(100% - var(--sidebar-width))
```

These variables are dynamically updated based on user interactions and screen size changes.

Sources:
- [app/styles/globals.scss:66-89]()
- [app/components/sidebar.tsx:60-126]()

## 3. Core UI Components

The application includes a reusable set of UI components that form the building blocks of the interface.

### 3.1 Base Components

```mermaid
graph TD
    subgraph "UI Library Components"
        Modal["Modal"] -- "composed of" --> ModalHeader["Modal Header"]
        Modal -- "composed of" --> ModalContent["Modal Content"]
        Modal -- "composed of" --> ModalFooter["Modal Footer"]
        
        List["List"] -- "contains" --> ListItem["ListItem"]
        
        Input["Input"] -- "variants" --> TextInput["Text Input"]
        Input -- "variants" --> PasswordInput["Password Input"]
        
        Toast["Toast"]
        
        Selector["Selector"]
    end
    
    subgraph "Usage"
        Settings["Settings Screen"] -- "uses" --> Modal
        Settings -- "uses" --> List
        Chat["Chat Screen"] -- "uses" --> Input
        App["Application"] -- "uses" --> Toast
    end
```

Sources:
- [app/components/ui-lib.tsx:19-542]()
- [app/components/ui-lib.module.scss:1-381]()

The UI library provides several core components:

1. **Modal**: Dialog windows for actions requiring user attention
2. **List/ListItem**: Structured list displays for settings and options
3. **Input**: Text input components with various styles and behaviors
4. **Toast**: Temporary notifications
5. **Selector**: Selection menus for choosing from multiple options

These components follow consistent styling patterns and are used throughout the application to maintain a cohesive user experience.

### 3.2 SideBar Component

The sidebar provides navigation and session management capabilities:

```mermaid
graph TD
    subgraph "SideBar Structure"
        SideBar["SideBar"] --> SidebarHeader["Sidebar Header"]
        SideBar --> SidebarBody["Sidebar Body"]
        SideBar --> SidebarTail["Sidebar Tail"]
        SideBar --> SidebarDrag["Sidebar Drag Handle"]
        
        SidebarHeader --> Logo["MLC Logo"]
        SidebarHeader --> Title["App Title"]
        SidebarHeader --> Subtitle["App Subtitle"]
        
        SidebarBody --> ChatList["Chat List"]
        
        SidebarTail --> Actions["Action Buttons"]
        SidebarTail --> NewChat["New Chat Button"]
        
        ChatList --> ChatItems["Chat Items"]
    end
    
    subgraph "Interactions"
        SidebarDrag -- "drag to resize" --> SideBar
        NewChat -- "creates new session" --> ChatStore["Chat Store"]
        Actions -- "theme toggle" --> ThemeSystem["Theme System"]
        ChatItems -- "select session" --> ChatStore
    end
```

Sources:
- [app/components/sidebar.tsx:134-270]()
- [app/components/home.module.scss:40-336]()
- [app/components/chat-list.tsx:23-175]()

The sidebar includes:
- Logo and application title
- List of chat sessions with drag-and-drop reordering
- Action buttons for theme switching and external links
- New chat button
- Resize handle for adjusting sidebar width

It adapts between a full-width mode and a narrow icon-only mode based on user preference or screen size.

## 4. Theming System

The application implements a flexible theming system with light, dark, and auto modes.

### Theme Management Diagram

```mermaid
graph TD
    subgraph "Theme System"
        ThemeConfig["Theme Config"] -- "stores current theme" --> ThemeState["Theme State"]
        ThemeState -- "applies" --> DocClasses["Document Body Classes"]
        ThemeState -- "updates" --> MetaTags["Meta Theme Color Tags"]
        
        UserAction["User Theme Toggle"] -- "updates" --> ThemeConfig
        SystemPreference["System Color Scheme"] -- "influences" --> AutoTheme["Auto Theme Mode"]
    end
    
    subgraph "CSS Implementation"
        LightTheme["Light Theme Variables"]
        DarkTheme["Dark Theme Variables"]
        CSSRoot["Root Variables"]
        
        DocClasses -- "selects" --> LightTheme
        DocClasses -- "selects" --> DarkTheme
        MediaQuery["@media prefers-color-scheme"] -- "influences" --> CSSRoot
    end
```

Sources:
- [app/components/home.tsx:69-98]()
- [app/styles/globals.scss:4-60]()
- [app/components/sidebar.tsx:148-155]()

The theming system works by:
1. Storing theme preference (light/dark/auto) in the application config
2. Applying appropriate CSS classes to the document body
3. Using CSS variables to define theme-specific colors and styles
4. Supporting system preference detection through media queries
5. Providing a user toggle in the sidebar for manual theme switching

### Theme CSS Variables

The application defines comprehensive sets of CSS variables for both light and dark themes:

| Category | Light Theme | Dark Theme |
|----------|-------------|------------|
| Background | `--white: white` | `--white: rgb(30, 30, 30)` |
| Text | `--black: rgb(48, 48, 48)` | `--black: rgb(187, 187, 187)` |
| Primary | `--primary: rgb(90, 96, 135)` | `--primary: rgb(60, 72, 144)` |
| Secondary | `--second: rgb(228, 229, 241)` | `--second: rgb(36, 40, 52)` |
| Borders | `--border-in-light: 1px solid rgb(222, 222, 222)` | `--border-in-light: 1px solid rgba(255, 255, 255, 0.192)` |

Sources:
- [app/styles/globals.scss:4-51]()

## 5. Main UI Screens

The application features several key screens accessed through the router.

### 5.1 Screen Routing Diagram

```mermaid
graph TD
    subgraph "Route System"
        Router["React Router"] --> Routes["Routes Component"]
        Routes --> HomeRoute["Path.Home Route"]
        Routes --> ChatRoute["Path.Chat Route"]
        Routes --> SettingsRoute["Path.Settings Route"]
        Routes --> TemplatesRoute["Path.Templates Route"]
        
        HomeRoute -- "renders" --> ChatComponent["Chat Component"]
        ChatRoute -- "renders" --> ChatComponent
        SettingsRoute -- "renders" --> SettingsComponent["Settings Component"]
        TemplatesRoute -- "renders" --> TemplateComponent["Template Component"]
    end
    
    subgraph "Navigation"
        SidebarNav["Sidebar Navigation"] -- "navigates to" --> HomeRoute
        SidebarNav -- "navigates to" --> SettingsRoute
        SidebarNav -- "navigates to" --> TemplatesRoute
    end
```

Sources:
- [app/components/home.tsx:151-158]()
- [app/components/sidebar.tsx:183-194]()

### 5.2 Settings Screen

The Settings screen provides configuration options for the application:

```mermaid
graph TD
    subgraph "Settings Screen"
        Settings["Settings Component"] --> Header["Window Header"]
        Settings --> SettingsContent["Settings Content"]
        
        SettingsContent --> ModelConfig["Model Configuration"]
        SettingsContent --> SystemPrompts["System Prompts Settings"]
        SettingsContent --> UISettings["UI Settings"]
        SettingsContent --> TemplateSettings["Template Settings"]
        SettingsContent --> PromptSettings["Prompt Settings"]
        SettingsContent --> DangerZone["Dangerous Actions"]
        
        UISettings --> ThemeSelector["Theme Selector"]
        UISettings --> LangSelector["Language Selector"]
        UISettings --> FontSize["Font Size Control"]
        
        DangerZone --> ResetConfig["Reset Config"]
        DangerZone --> ClearData["Clear Chat Data"]
    end
```

Sources:
- [app/components/settings.tsx:232-571]()

The Settings screen is organized into categorized lists of options, including:
- Model configuration (temperature, top-p, etc.)
- System prompt settings
- UI preferences (theme, language, font size)
- Template and prompt management
- Dangerous actions (reset, clear data)

### 5.3 Mobile Responsiveness

The application implements responsive design for different screen sizes:

```mermaid
graph TD
    subgraph "Responsive Design System"
        MediaQueries["Media Queries"] --> ScreenSizes["Screen Size Detection"]
        ScreenSizes -- "small screens" --> MobileLayout["Mobile Layout"]
        ScreenSizes -- "large screens" --> DesktopLayout["Desktop Layout"]
        
        MobileLayout --> FullWidthContainer["Full Width Container"]
        MobileLayout --> OverlaySidebar["Overlay Sidebar"]
        MobileLayout --> AdaptedComponents["Adapted UI Components"]
        
        useMobileScreen["useMobileScreen Hook"] -- "detects" --> ScreenSizes
        ScreenSizes -- "influences" --> SidebarBehavior["Sidebar Behavior"]
    end
```

Sources:
- [app/styles/globals.scss:77-89]()
- [app/components/home.module.scss:108-134]()

Key responsive features include:
- Media queries for detecting screen size
- Different layouts for mobile and desktop screens
- Slidable overlay sidebar on mobile
- Adjustments to component sizing and spacing
- Custom hook `useMobileScreen` for conditional rendering

## 6. UI Integration with State

The UI components are tightly integrated with the application's state management system:

```mermaid
graph TD
    subgraph "UI Components"
        Chat["Chat Component"]
        Settings["Settings Component"]
        Sidebar["Sidebar Component"]
    end
    
    subgraph "State Stores"
        ChatStore["useChatStore"]
        ConfigStore["useAppConfig"]
        PromptStore["usePromptStore"]
        TemplateStore["useTemplateStore"]
    end
    
    Chat -- "reads/updates" --> ChatStore
    Chat -- "reads" --> ConfigStore
    Chat -- "reads" --> TemplateStore
    
    Settings -- "reads/updates" --> ConfigStore
    Settings -- "reads/updates" --> PromptStore
    
    Sidebar -- "reads/updates" --> ChatStore
    Sidebar -- "reads" --> ConfigStore
    
    ChatStore -- "provides message data" --> Chat
    ConfigStore -- "provides UI settings" --> UI["UI Components"]
    PromptStore -- "provides prompt suggestions" --> Chat
```

Sources:
- [app/components/home.tsx:165-254]()
- [app/components/settings.tsx:232-236]()
- [app/components/sidebar.tsx:135-141]()

The UI components use various state stores to maintain application state:
- `useChatStore`: Manages chat sessions and messages
- `useAppConfig`: Handles application configuration including UI preferences
- `usePromptStore`: Manages available prompts
- `useTemplateStore`: Handles chat templates

UI components subscribe to these stores using hooks, reading state for rendering and dispatching updates based on user interactions.

## 7. UI Component Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Home as Home Component
    participant Router
    participant Screen
    participant Store as State Stores
    participant UI as UI Components
    
    User->>Home: Access application
    Home->>Store: Initialize stores
    Home->>Home: Apply theme
    Home->>Router: Set up routing
    Router->>Screen: Render screen
    Screen->>UI: Render UI components
    UI->>Store: Subscribe to state
    
    User->>UI: Interact with UI
    UI->>Store: Update state
    Store-->>UI: Notify of state changes
    UI-->>User: Update display
```

Sources:
- [app/components/home.tsx:338-369]()

The UI component lifecycle follows these key steps:
1. The Home component initializes core functionality and state
2. The router directs to the appropriate screen component
3. UI components render based on the current route and state
4. User interactions trigger state updates
5. State changes propagate back to the UI components
6. Components re-render to reflect the updated state

## Summary

The WebLLM Chat user interface is built with a component-based architecture that emphasizes:
- Clean, responsive design that works across devices
- Consistent styling through a shared set of UI components
- Flexible theming with light, dark, and auto modes
- Deep integration with application state
- Clear separation of layout and functionality concerns

The UI layer works in close coordination with the state management system to provide a seamless user experience for interacting with large language models in the browser.

---

