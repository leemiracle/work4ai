<!-- source: DeepWiki mcp.deepwiki.com · repo lencx/ChatGPT · page 6 Features · fetched 2026-11-19 -->

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/core/cmd.rs](src-tauri/src/core/cmd.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src/view/Ask.tsx](src/view/Ask.tsx)
- [src/view/Titlebar.tsx](src/view/Titlebar.tsx)

</details>



This document provides a comprehensive overview of the key features of the ChatGPT desktop application. This Tauri-based desktop wrapper for the ChatGPT service offers enhanced functionality beyond what's available in the standard web interface. For information about the overall system architecture, see [System Architecture](#2).

## Multi-Webview Architecture

The ChatGPT desktop application utilizes a unique multi-webview approach instead of a traditional single webview. This architecture provides a more native-like user experience with specialized interface components.

```mermaid
graph TB
    subgraph "MainWindow"["Core Window (tauri::Window)"]
        MainView["main_view (WebviewBuilder)
        URL: https://chatgpt.com"]
        TitlebarView["titlebar_view (WebviewBuilder)
        URL: index.html"]
        AskView["ask_view (WebviewBuilder)
        URL: index.html"]
    end
    
    SetupInit["setup::init()"] -->|creates| MainWindow
    MainWindow -->|contains| MainView
    MainWindow -->|contains| TitlebarView
    MainWindow -->|contains| AskView
    
    TitlebarView -->|navigates| MainView
    TitlebarView -->|"invoke('view_reload')"| MainView
    AskView -->|"invoke('ask_send')"| MainView
```

The application organizes these webviews differently based on the operating system:
- On macOS: The titlebar view is at the top, main content in the middle, and ask view at the bottom
- On Windows/Linux: The main content is at the top, ask view in the middle, and titlebar at the bottom

This layout is managed during window resizing to maintain proper proportions and positions.

Sources: [src-tauri/src/core/setup.rs:56-167](), [src-tauri/src/core/cmd.rs:106-191]()

## User Interface Components

### Custom Titlebar

The application implements a custom titlebar that provides navigation controls and application settings.

```mermaid
graph LR
    subgraph "Titlebar Component"
        UrlDisplay["URL Display"]
        BackButton["Back Button"] 
        ForwardButton["Forward Button"]
        ReloadButton["Reload Button"]
        AskToggle["Ask Mode Toggle"]
        ThemeToggle["Theme Toggle"]
        PinToggle["Pin Toggle"]
        SettingsButton["Settings Button"]
    end
    
    BackButton -->|"invoke('view_go_back')"| TauriCmd["Tauri Commands"]
    ForwardButton -->|"invoke('view_go_forward')"| TauriCmd
    ReloadButton -->|"invoke('view_reload')"| TauriCmd
    AskToggle -->|"invoke('set_view_ask')"| TauriCmd
    PinToggle -->|"invoke('window_pin')"| TauriCmd
    ThemeToggle -->|"invoke('set_theme')"| TauriCmd
    UrlDisplay -->|"open(url)"| WebBrowser["Web Browser"]
    SettingsButton -->|"invoke('open_settings')"| TauriCmd
```

Key features of the titlebar include:
- URL display with clickable hostname for opening in external browser
- Back and forward navigation controls
- Reload button for refreshing the ChatGPT webview
- Toggle for enabling/disabling the Ask interface
- Pin/unpin window button for keeping the app window on top
- Theme switcher (system/light/dark)
- Settings button

The titlebar automatically hides on macOS when not hovered, providing a cleaner interface that follows platform conventions.

Sources: [src/view/Titlebar.tsx:20-177]()

### Ask Interface

The Ask interface provides a dedicated text input area for sending messages to ChatGPT without interacting with the standard web interface.

```mermaid
sequenceDiagram
    participant User
    participant AskComponent as "Ask Component"
    participant TauriCmd as "Tauri Commands"
    participant ChatGPTWeb as "ChatGPT Webview"
    
    User->>AskComponent: Type message
    AskComponent->>TauriCmd: invoke('ask_sync', {message})
    TauriCmd->>ChatGPTWeb: ChatAsk.sync()
    
    User->>AskComponent: Press Send button or Cmd/Ctrl+Enter
    AskComponent->>TauriCmd: invoke('ask_send')
    TauriCmd->>ChatGPTWeb: ChatAsk.submit()
    ChatGPTWeb->>AskComponent: Focus back to input
```

Key features of the Ask interface:
- Text input area for composing messages
- Real-time syncing of message content with the main webview
- Keyboard shortcuts for sending messages (Cmd+Enter on macOS, Ctrl+Enter on Windows/Linux)
- Send button with tooltip showing the keyboard shortcut
- Automatic focus management

Sources: [src/view/Ask.tsx:8-70](), [src-tauri/src/core/cmd.rs:62-87]()

## Theming System

The application supports three theme options: system, light, and dark. The theme can be changed through the titlebar UI.

```mermaid
graph TB
    ThemeIcon["themeIcon (determined by current theme)"]
    TauriCmd["cmd::set_theme()"]
    AppConf["AppConf JSON"]
    AppRestart["App.restart()"]
    
    ThemeIcon -->|onClick| HandleTheme["handleTheme(theme)"]
    HandleTheme -->|"invoke('set_theme', {theme})"| TauriCmd
    TauriCmd -->|"conf.amend({'theme': theme})"| AppConf
    TauriCmd -->|"app.restart()"| AppRestart
    AppRestart -->|reloads with new theme| ThemeIcon
```

The theme system works by:
1. Storing the current theme in the application configuration
2. Applying the theme to the application window
3. Cycling through themes when the theme icon is clicked (system → light → dark → system)
4. Restarting the application to apply the theme change

The theme affects the appearance of all webviews, providing a consistent visual experience.

Sources: [src/view/Titlebar.tsx:98-109](), [src-tauri/src/core/cmd.rs:89-98]()

## Window Management

The application includes several window management features to enhance usability:

### Pin to Top

The window can be pinned to stay on top of other applications, which is useful for referencing ChatGPT responses while working in other applications.

```mermaid
graph LR
    PinIcon["PinIcon/UnPinIcon"]
    HandlePin["handlePin(isPin)"]
    TauriCmd["cmd::window_pin()"]
    AppConf["AppConf"]
    Window["Window"]
    
    PinIcon -->|onClick| HandlePin
    HandlePin -->|"invoke('window_pin', {pin})"| TauriCmd
    TauriCmd -->|"conf.amend({'stay_on_top': pin})"| AppConf
    TauriCmd -->|"window.set_always_on_top(pin)"| Window
```

Sources: [src/view/Titlebar.tsx:84-87](), [src-tauri/src/core/cmd.rs:48-60]()

### Cross-Platform Layout

The application adjusts its layout based on the operating system to provide the most native-like experience:

```mermaid
graph TB
    subgraph "Initial Setup"
        Setup["setup::init()"]
    end
    
    subgraph "Platform-Specific Layout"
        MacLayout["macOS Layout
        - Titlebar at top
        - Main content in middle
        - Ask at bottom"]
        
        OtherLayout["Windows/Linux Layout
        - Main content at top
        - Ask in middle
        - Titlebar at bottom"]
    end
    
    Setup -->|"#[cfg(target_os = 'macos')]"| MacLayout
    Setup -->|"#[cfg(not(target_os = 'macos'))]"| OtherLayout
```

The layout is preserved during window resizing through the `on_window_event` handler, which recalculates the position and size of each webview.

Sources: [src-tauri/src/core/setup.rs:111-251]()

## File Download Handling

The application provides built-in handling for files downloaded through the ChatGPT interface:

```mermaid
sequenceDiagram
    participant User
    participant MainView as "Main Webview"
    participant DownloadHandler as "Download Event Handler"
    participant FileSystem as "File System"
    participant Shell as "Shell"
    
    User->>MainView: Initiate download
    MainView->>DownloadHandler: DownloadEvent::Requested
    DownloadHandler->>FileSystem: Get download directory
    DownloadHandler->>FileSystem: Create file path
    FileSystem-->>DownloadHandler: Path created
    
    Note over DownloadHandler: Download in progress...
    
    DownloadHandler->>DownloadHandler: DownloadEvent::Finished
    alt success
        DownloadHandler->>Shell: Open file
    end
```

When a file is downloaded:
1. The application determines the appropriate download directory
2. The file is saved to the specified location
3. Upon successful download, the file is automatically opened using the system's default application

Sources: [src-tauri/src/core/setup.rs:58-94]()

## Configuration System

User preferences and application settings are managed through a configuration system that persists between sessions:

```mermaid
graph TB
    AppConf["AppConf struct"]
    JsonFile["Configuration JSON file"]
    TauriCommands["Tauri Commands"]
    UI["User Interface"]
    
    AppConf -->|"load()"| JsonFile
    JsonFile -->|deserialized to| AppConf
    UI -->|user changes setting| TauriCommands
    TauriCommands -->|"conf.amend()"| AppConf
    AppConf -->|"save()"| JsonFile
```

The configuration includes settings for:
- Theme preference (system/light/dark)
- Window pin status (stay on top)
- Ask mode status (enabled/disabled)
- macOS titlebar visibility

These settings are loaded when the application starts and updated when the user changes preferences through the UI.

Sources: [src-tauri/src/core/cmd.rs:48-60](), [src-tauri/src/core/cmd.rs:89-111]()

## Cross-Platform Support

The application is designed to run on Windows, macOS, and Linux, with platform-specific adaptations:

```mermaid
graph TD
    subgraph "Platform Detection"
        PlatformCheck["Platform detection
        #[cfg(target_os = '...')]"]
    end
    
    subgraph "Platform-Specific Features"
        MacOS["macOS:
        - Title bar overlay style
        - Hidden native title
        - Different webview layout"]
        
        WindowsLinux["Windows/Linux:
        - Standard window style
        - Alternative webview layout"]
    end
    
    PlatformCheck -->|is macOS| MacOS
    PlatformCheck -->|is Windows/Linux| WindowsLinux
```

The application adapts to each platform by:
- Using platform-specific window styling (overlay titlebar on macOS)
- Adjusting the layout of webviews based on the platform
- Providing appropriate keyboard shortcuts (Cmd vs Ctrl)
- Handling platform-specific behaviors for features like file downloads

Sources: [src-tauri/src/core/setup.rs:32-38](), [src-tauri/capabilities/desktop.json:12-16]()

---

