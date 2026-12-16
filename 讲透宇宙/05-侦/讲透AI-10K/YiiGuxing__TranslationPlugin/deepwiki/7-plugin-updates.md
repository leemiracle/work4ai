<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 7 Plugin Updates · fetched 2026-11-19 -->

# Plugin Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/HelpTopic.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/HelpTopic.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/GettingStartedAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/GettingStartedAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/SupportAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/SupportAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/WhatsNewAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/WhatsNewAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/BaseStartupActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/BaseStartupActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ActionLink.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ActionLink.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/ITP.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/ITP.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebView.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebViewProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebViewProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefLocalResourceRequestHandler.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefLocalResourceRequestHandler.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/JsQueryDispatcher.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/JsQueryDispatcher.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt)
- [src/main/resources/web/error.html](src/main/resources/web/error.html)
- [src/main/resources/web/loading.html](src/main/resources/web/loading.html)
- [src/main/resources/web/release-notes.html](src/main/resources/web/release-notes.html)

</details>



This page documents the update management system in the Translation Plugin. It explains how the plugin detects new versions, notifies users, and provides information about updates. The system ensures users are informed about new features, improvements, and changes to the plugin.

## Overview

The Plugin Updates system automatically detects when the plugin has been updated to a new version and shows appropriate notifications to users. It provides links to documentation, release notes, and support resources to help users understand what's new in each version.

The system is particularly focused on:
- Detecting first-time installations vs. upgrades.
- Highlighting major feature updates.
- Providing access to relevant documentation and support.

```mermaid
flowchart TD
    subgraph "Update Logic Space"
        UM["UpdateManager"]
        VS["Version"]
        WN["WhatsNew"]
    end
    
    subgraph "Natural Language Space"
        UpdateCheck["Check for new version"]
        NotifyUser["Notify User of changes"]
        ShowNotes["Show Release Notes"]
    end
    
    subgraph "Code Entity Space"
        UM_Run["onRunActivity(Project)"]
        VS_IsFeature["isFeatureUpdateOf(Version)"]
        WN_Browse["WhatsNew.browse(Project, Version)"]
    end
    
    UpdateCheck --- UM_Run
    NotifyUser --- UM
    ShowNotes --- WN_Browse
    
    UM_Run --> VS_IsFeature
    VS_IsFeature --> WN_Browse
```
*Bridging Update Logic to Code Entities*

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:65-96](), [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:64-72](), [src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt:13-20]()

## Version Management

The plugin uses semantic versioning via the `Version` class [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:12](). A version has the format: `major.minor.patch[-prerelease][+buildMetadata]`.

The `Version` class provides methods to:
- Parse version strings using a regex [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:158-159]().
- Compare versions via `Comparable<Version>` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:93-107]().
- Check if a version is a feature update (Major or Minor change) [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:64-72]().
- Detect pre-releases [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:43]().

The system tracks the last known plugin version in the IDE's `PropertiesComponent` storage using the key `${TranslationPlugin.PLUGIN_ID}.version` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:57]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:12-179](), [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:72-73]()

## Update Detection Process

The update detection process is implemented as a `BaseStartupActivity` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:52](). It runs when a project is opened.

```mermaid
flowchart TD
    Start(["UpdateManager.onRunActivity"]) --> GetCurrent["Get plugin.version"]
    GetCurrent --> GetStored["Load version from PropertiesComponent"]
    GetStored --> Compare{"Current == Stored?"}
    
    Compare -->|"Yes"| PostUpdateNo["onPostUpdate(false)"]
    Compare -->|"No"| FeatureCheck{"isFeatureUpdate?"}
    
    FeatureCheck -->|"Yes"| WebViewCheck{"WebPages.browseReleaseNotesPage?"}
    WebViewCheck -->|"Success"| PostUpdateYes["onPostUpdate(true)"]
    WebViewCheck -->|"Fail/Disabled"| Notify["showUpdateNotification"]
    
    FeatureCheck -->|"No (Patch)"| Notify
    
    Notify --> Save["Store current version in PropertiesComponent"]
    Save --> PostUpdateYes
```
*Update Detection Data Flow*

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:65-96]()

The system distinguishes between:
- **First-time installations**: Detected when the stored version is `0.0.0` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:86]().
- **Feature updates**: When `isFeatureUpdateOf` returns true [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:87]().
- **Regular updates**: Patch or pre-release changes.

## Update Notifications and Balloon Positioning

When an update is detected and cannot be shown via a full-page web view, the plugin shows a notification.

### Notification Content
The notification includes:
- **Milestone Links**: Generated for stable releases to point to GitHub milestones [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:111-119]().
- **Change Notes**: Extracted from the plugin descriptor [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:125]().
- **Actions**: `MyGettingStartedAction`, `SupportAction`, and optionally `WhatsNew.Action` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:132-146]().

### Balloon Positioning Logic
The plugin attempts to show the notification as a `Balloon` using `notifyByBalloon(project)` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:165]().
1. It finds the `IdeFrame` for the project [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:167]().
2. It calculates the `RelativePoint` for the balloon, typically targeting the bottom-right of the frame [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:182-192]().
3. It handles specific offsets for macOS and different IDE UI versions (Experimental vs Classic) [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:45-46]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:98-204]()

## Release Notes and Web Views

The plugin can render release notes using JCEF (Java Chromium Embedded Framework).

```mermaid
flowchart TD
    subgraph "Web Content Space"
        RN_HTML["release-notes.html"]
        CSS["CefStylesheetHelper"]
    end
    
    subgraph "UI Space"
        WV["WebView"]
        WVP["WebViewProvider"]
    end
    
    subgraph "Code Entity Space"
        WVP_Open["WebViewProvider.open"]
        RN_Path["/web/release-notes.html"]
        CefStyle["CefStylesheetHelper.buildBaseStyle()"]
    end
    
    RN_HTML --- RN_Path
    CSS --- CefStyle
    WV --- WVP_Open
```
*Web Rendering Code Entities*

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt:104-130](), [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebView.kt:41](), [src/main/resources/web/release-notes.html:1](), [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt:16]()

- **Resource Handling**: Local resources like `release-notes.html` are served via `CefStreamResourceHandler` [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt:120-122]().
- **Theming**: `CefStylesheetHelper` generates CSS variables (e.g., `--base-color`, `--base-background-color`) that match the current IDE theme (Darcula vs Light) [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt:28-40]().

## Update Listener and Message Bus

The plugin defines an `UpdateListener` topic for the IntelliJ `MessageBus` to notify other components of update events.

| Component | Role |
| :--- | :--- |
| `UpdateListener` | Topic interface defining `onPostUpdate(boolean)` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:207](). |
| `UpdateManager` | Fires the event after update checks are complete [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:216-218](). |
| `MessageBus` | Orchestrates the delivery of the `onPostUpdate` event to all subscribers. |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:207-221]()

---

