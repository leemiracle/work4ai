<!-- source: DeepWiki mcp.deepwiki.com · repo tisfeng/Easydict · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/EasydictApp.swift](Easydict/App/EasydictApp.swift)
- [Easydict/Swift/Feature/Markdown/MarkdownLabel.swift](Easydict/Swift/Feature/Markdown/MarkdownLabel.swift)
- [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift](Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift)
- [Easydict/Swift/Feature/Markdown/MarkdownToggleButton.swift](Easydict/Swift/Feature/Markdown/MarkdownToggleButton.swift)
- [Easydict/Swift/Feature/Markdown/markdown-architecture.svg](Easydict/Swift/Feature/Markdown/markdown-architecture.svg)
- [Easydict/Swift/Feature/Markdown/markdown-overview.html](Easydict/Swift/Feature/Markdown/markdown-overview.html)
- [Easydict/Swift/Service/Model/QueryResult.swift](Easydict/Swift/Service/Model/QueryResult.swift)
- [Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift](Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift)
- [Easydict/Swift/View/MenuView/MainMenuCommand.swift](Easydict/Swift/View/MenuView/MainMenuCommand.swift)
- [Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift](Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift)
- [Easydict/Swift/View/SettingView/SettingView.swift](Easydict/Swift/View/SettingView/SettingView.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift)
- [Easydict/Swift/View/Window/HostWindowManager.swift](Easydict/Swift/View/Window/HostWindowManager.swift)
- [Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.h](Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.h)
- [Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.m](Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.m)
- [Easydict/objc/ViewController/View/CustomButton/EZAudioButton/EZAudioButton.m](Easydict/objc/ViewController/View/CustomButton/EZAudioButton/EZAudioButton.m)
- [Easydict/objc/ViewController/View/CustomButton/EZCopyButton/EZCopyButton.m](Easydict/objc/ViewController/View/CustomButton/EZCopyButton/EZCopyButton.m)
- [Easydict/objc/ViewController/View/CustomButton/EZHoverButton/EZHoverButton.m](Easydict/objc/ViewController/View/CustomButton/EZHoverButton/EZHoverButton.m)
- [Easydict/objc/ViewController/View/EZLabel/EZLabel.h](Easydict/objc/ViewController/View/EZLabel/EZLabel.h)
- [Easydict/objc/ViewController/View/EZLabel/EZLabel.m](Easydict/objc/ViewController/View/EZLabel/EZLabel.m)
- [Easydict/objc/ViewController/View/QueryView/EZQueryView.m](Easydict/objc/ViewController/View/QueryView/EZQueryView.m)
- [Easydict/objc/ViewController/View/ResultView/EZResultView.m](Easydict/objc/ViewController/View/ResultView/EZResultView.m)
- [Easydict/objc/ViewController/View/TextView/EZTextView.m](Easydict/objc/ViewController/View/TextView/EZTextView.m)
- [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m](Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m)
- [EasydictTests/Feature/Markdown/MarkdownRendererTests.swift](EasydictTests/Feature/Markdown/MarkdownRendererTests.swift)

</details>



This document provides a detailed overview of Easydict's user interface architecture, components, and interaction patterns. It covers the window system, input/output views, and the SwiftUI settings system.

## UI Architecture Overview

Easydict's user interface is a hybrid system utilizing **AppKit (Objective-C)** for the high-performance translation windows and **SwiftUI** for the modern settings and menu bar interfaces.

```mermaid
graph TD
    subgraph "Window Management System [EZWindowManager]"
        WM["EZWindowManager"]
        MW["EZMainQueryWindow"]
        FW["EZFixedQueryWindow"]
        MiW["EZMiniQueryWindow"]
        PB["EZPopButton"]
    end

    subgraph "Content Controllers"
        QVC["EZQueryViewController"]
        CV["Content Views"]
    end

    subgraph "Input Components"
        QV["EZQueryView"]
        QTV["EZTextView"]
        LB["EZDetectLanguageButton"]
    end

    subgraph "Output Components"
        RV["EZResultView"]
        WRV["EZWordResultView"]
        ML["MarkdownLabel"]
    end

    WM --> MW
    WM --> FW
    WM --> MiW
    WM --> PB
    
    MW --> QVC
    FW --> QVC
    MiW --> QVC
    
    QVC --> CV
    
    CV --> QV
    CV --> RV
    
    QV --> QTV
    QV --> LB
    
    RV --> WRV
    RV --> ML
```

The application entry point is `EasydictApp.swift`, which defines the `MenuBarExtra` and the `Settings` scene [Easydict/App/EasydictApp.swift:41-86]().

Sources: [Easydict/App/EasydictApp.swift:41-86](), [Easydict/objc/ViewController/View/ResultView/EZResultView.m:17-29]()

## Window Types and Components

Easydict supports multiple window types to accommodate different user workflows, managed by `EZWindowManager`.

### Titlebar and Navigation
The `EZTitlebar` provides common controls across query windows, including the "pin" (always on top) toggle and quick action menus [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m:153-187](). It includes a `quickActionMenu` for text processing tasks like "Replace newline with space" or "Remove code comment symbols" [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m:200-221]().

### Query View (Input)
`EZQueryView` is the primary input area. It contains an `EZTextView` for text entry and several functional buttons:
*   **Audio Button**: Triggers TTS for the input text [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:120-137]().
*   **Detect Language Button**: Displays the detected language and allows manual override [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:156-174]().
*   **Clear Button**: Wipes the current input [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:176-194]().

### Result View (Output)
`EZResultView` renders individual service results. Each panel includes a `topBarView` with the service icon, name, and status controls like `stopButton` (for streaming AI results) and `retryButton` [Easydict/objc/ViewController/View/ResultView/EZResultView.m:148-179]().

Sources: [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m:18-23](), [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:76-85](), [Easydict/objc/ViewController/View/ResultView/EZResultView.m:17-29]()

## Markdown and AI Rendering

For AI-powered translation services, Easydict uses a custom Markdown rendering pipeline to display rich text (headings, code blocks, lists) in real-time.

*   **MarkdownRenderer**: A lightweight converter that transforms Markdown strings into `NSAttributedString`. It is "streaming-safe," meaning it can handle unterminated markers (like an open code fence ```) without crashing, rendering the partial content through to the end of the buffer [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:19-32]().
*   **MarkdownLabel**: A specialized view that uses `MarkdownRenderer` to display LLM outputs with proper styling for dark mode and specific font scales for headings [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:165-175]().

Sources: [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:12-19](), [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:32-104]()

## Settings System

The settings interface is built entirely in SwiftUI and managed by `HostWindowManager` to ensure proper AppKit window lifecycle behavior [Easydict/Swift/View/Window/HostWindowManager.swift:17-59]().

```mermaid
graph LR
    subgraph "SettingView [SwiftUI]"
        SV["SettingView"] --> GT["GeneralTab"]
        SV --> ST["ServiceTab"]
        SV --> FT["FavoritesTab"]
        SV --> DT["DisabledAppTab"]
        SV --> SHT["ShortcutTab"]
        SV --> AT["AdvancedTab"]
        SV --> ABT["AboutTab"]
    end
    
    SV -- "Managed By" --> HWM["HostWindowManager"]
    HWM -- "Wraps" --> NHV["NSHostingView"]
```

The `SettingView` uses a `TabView` to organize different configuration sections [Easydict/Swift/View/SettingView/SettingView.swift:30-62](). It dynamically resizes the window frame based on the selected tab to maintain a clean layout [Easydict/Swift/View/SettingView/SettingView.swift:74-103]().

For details on configuration options, see **[Settings and Preferences](#4.1)** and **[Service Configuration](#4.2)**.

Sources: [Easydict/Swift/View/SettingView/SettingView.swift:13-22](), [Easydict/Swift/View/Window/HostWindowManager.swift:75-89]()

## Appearance and Theming

Easydict features a robust dark mode implementation. It uses the `DarkModeCapable` protocol extension on `NSObject` to provide reactive UI updates when the system theme changes [Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift:19-35]().

Components like `EZLabel` and `EZResultView` use `executeLight:dark:` or `executeOnAppearanceChange:` to update colors and background layers dynamically [Easydict/objc/ViewController/View/EZLabel/EZLabel.m:32-35](), [Easydict/objc/ViewController/View/ResultView/EZResultView.m:41-48]().

Sources: [Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift:47-65](), [Easydict/objc/ViewController/View/EZLabel/EZLabel.m:64-84]()

---

