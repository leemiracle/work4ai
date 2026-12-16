<!-- source: DeepWiki mcp.deepwiki.com · repo zy-zmc/tianming-novel-ai-writer · page 3 Framework Layer · fetched 2026-11-12 -->

# Framework Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Build.props
- Core/App/Build/Framework.props

</details>



The **Framework Layer** provides the foundational infrastructure and reusable UI components that support the entire application. It is designed to be domain-agnostic, handling cross-cutting concerns such as theme management, standardized UI controls, notification dispatching, user authentication, and system-level configurations.

By abstracting these low-level details, the Framework layer allows the [Services Layer](#4) and [Feature Modules](#5) to focus on novel-writing logic while maintaining a consistent user experience and robust operational environment.

## Architecture Overview

The Framework layer is organized into specialized sub-systems, each responsible for a specific aspect of the application's infrastructure.

### Bridge: System Names to Code Entities

The following diagram maps high-level framework responsibilities to their primary implementation classes and file locations.

**Framework Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Framework Layer"
        [AppearanceSubsystem] --> ThemeManager["ThemeManager.cs"]
        [AppearanceSubsystem] --> FontManager["FontManager.cs"]
        
        [UIWorkspace] --> WorkspaceLayout["WorkspaceLayout.xaml"]
        [UIWorkspace] --> PanelComm["PanelCommunicationService.cs"]
        
        [UserSecurity] --> LoginService["LoginService.cs"]
        [UserSecurity] --> AppLock["AppLockSettings.cs"]
        
        [NotificationStack] --> NotifMgmt["NotificationManagement.cs"]
        [NotificationStack] --> SoundLib["SoundLibrary.cs"]
        
        [SystemSettings] --> ProxyChain["ProxyChain.cs"]
        [SystemSettings] --> LogRotation["LogRotation.cs"]
    end

    style ThemeManager stroke-dasharray: 5 5
    style WorkspaceLayout stroke-dasharray: 5 5
```
**Sources:** [Core/App/Build/Framework.props:66-95](), [Core/App/Build/Framework.props:122-150]()

## Sub-System Overviews

### 3.1 Appearance: Themes, Animations & Fonts
This sub-system manages the visual identity of the application. It includes the `ThemeManager` for runtime switching between built-in and custom themes, and the `AutoTheme` system which uses `SunCalculator` and `SystemThemeMonitor` to synchronize the UI with environmental factors. It also handles complex font requirements, including ligature detection and monospace support for the editor.
*   **Key Entities:** `ThemeManager`, `ThemeTransitionService`, `FontManager`, `AIColorSchemeService`.
*   **For details, see [Appearance: Themes, Animations & Fonts](#3.1).**

### 3.2 Common Controls, Converters & Helpers
The application utilizes a library of 78+ standardized reusable components located in `Framework/Common`. This includes specialized UI controls like `SearchTextBox` and `TwoColumnEditorLayout`, as well as MVVM primitives like `RelayCommand` and `ObservableObject` that are globally available via `Build.props`.
*   **Key Entities:** `StandardDialog`, `ToastNotification`, `RelayCommand`, `StoragePathHelper`.
*   **Sources:** [Core/App/Build/Build.props:4-16](), [Core/App/Build/Framework.props:100-115]()
*   **For details, see [Common Controls, Converters & Helpers](#3.2).**

### 3.3 ViewModel Base Classes
To ensure architectural consistency and reduce boilerplate, the framework provides a hierarchy of ViewModel base classes. `DataManagementViewModelBase` alone provides a 70% reduction in code for standard tree-based data management (characters, locations, etc.), while the `AIGenerationConfig` system provides a unified way to handle AI input/output field mapping.
*   **Key Entities:** `DataManagementViewModelBase`, `TreeDataViewModelBase`, `SmartFieldExtractor`.
*   **For details, see [ViewModel Base Classes](#3.3).**

### 3.4 UI Workspace: Panels & Editor
The `ThreeColumnLayout` defines the primary interaction model. The framework manages the orchestration between the `LeftPanel` (navigation), `CenterPanel` (Chapter Editor/Dashboard), and `RightPanel` (AI Conversation). The `PanelCommunicationService` enables decoupled messaging between these distinct UI regions.
*   **Key Entities:** `WorkspaceLayout`, `EditorTabManager`, `ChapterMarkdownEditorViewModel`, `PanelCommunicationService`.
*   **Sources:** [Core/App/Build/Framework.props:26-56]()
*   **For details, see [UI Workspace: Panels & Editor](#3.4).**

### 3.5 Notifications System
A multi-channel notification stack that supports UI toasts, system-level Windows notifications (via `Microsoft.Toolkit.Uwp.Notifications`), and an audio sub-system. It includes features for notification history and a "Do Not Disturb" mode to prevent interruptions during writing sessions.
*   **Key Entities:** `NotificationManagement`, `SoundLibrary`, `VoiceBroadcast` (TTS).
*   **Sources:** [Core/App/Build/Framework.props:122-140]()
*   **For details, see [Notifications System](#3.5).**

### 3.6 System Settings
This sub-system handles technical configurations including network proxy management (PAC scripts, `ProxyChain`), diagnostic logging with rotation, and application health monitoring. It also manages SSL certificate updates and data cleanup routines.
*   **Key Entities:** `ProxyChain`, `LogRotation`, `AppInfoSettings`.
*   **Sources:** [Core/App/Build/Framework.props:142-155]()
*   **For details, see [System Settings](#3.6).**

### 3.7 User Account & Security
Manages the user lifecycle from splash screen and login to profile management. It supports OAuth integration (GitHub, Google, WeChat, etc.) and provides high-security features like `AppLockSettings` (auto-lock on inactivity) and `zxcvbn` password strength validation.
*   **Key Entities:** `LoginService`, `UserProfileService`, `AppLockSettings`, `LoginHistory`.
*   **Sources:** [Core/App/Build/Framework.props:158-185]()
*   **For details, see [User Account & Security](#3.7).**

## Core Framework Relationships

The diagram below illustrates how framework services interact to support a typical UI operation (e.g., opening a protected project).

**Framework Service Interaction Flow**
```mermaid
sequenceDiagram
    participant UI as WorkspaceLayout
    participant Sec as AppLockSettings
    participant User as LoginService
    participant Notif as NotificationManagement
    participant Theme as ThemeManager

    UI->>Sec: Check Lock Status [AppLockSettings.cs]
    Sec-->>UI: Locked
    UI->>User: Request Auth [LoginService.cs]
    User-->>UI: Auth Success
    UI->>Theme: Apply User Preference [ThemeManager.cs]
    UI->>Notif: Notify "Welcome Back" [NotificationManagement.cs]
```
**Sources:** [Core/App/Build/Framework.props:78-80](), [Core/App/Build/Framework.props:158-165]()

---

