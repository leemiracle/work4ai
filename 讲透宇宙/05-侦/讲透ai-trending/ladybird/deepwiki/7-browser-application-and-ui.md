<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 7 Browser Application and UI · fetched 2026-12-07 -->

# Browser Application and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Documentation/UI/QuietDesign.md](Documentation/UI/QuietDesign.md)
- [Libraries/LibWeb/Page/Page.cpp](Libraries/LibWeb/Page/Page.cpp)
- [Libraries/LibWeb/Page/Page.h](Libraries/LibWeb/Page/Page.h)
- [Libraries/LibWebView/Application.cpp](Libraries/LibWebView/Application.cpp)
- [Libraries/LibWebView/Application.h](Libraries/LibWebView/Application.h)
- [Libraries/LibWebView/ApplyHistoryStep.cpp](Libraries/LibWebView/ApplyHistoryStep.cpp)
- [Libraries/LibWebView/ApplyHistoryStep.h](Libraries/LibWebView/ApplyHistoryStep.h)
- [Libraries/LibWebView/CanonicalNavigable.cpp](Libraries/LibWebView/CanonicalNavigable.cpp)
- [Libraries/LibWebView/CanonicalNavigable.h](Libraries/LibWebView/CanonicalNavigable.h)
- [Libraries/LibWebView/CanonicalTraversable.cpp](Libraries/LibWebView/CanonicalTraversable.cpp)
- [Libraries/LibWebView/CanonicalTraversable.h](Libraries/LibWebView/CanonicalTraversable.h)
- [Libraries/LibWebView/SessionHistory.cpp](Libraries/LibWebView/SessionHistory.cpp)
- [Libraries/LibWebView/SessionHistory.h](Libraries/LibWebView/SessionHistory.h)
- [Libraries/LibWebView/ViewImplementation.cpp](Libraries/LibWebView/ViewImplementation.cpp)
- [Libraries/LibWebView/ViewImplementation.h](Libraries/LibWebView/ViewImplementation.h)
- [Libraries/LibWebView/WebContentClient.cpp](Libraries/LibWebView/WebContentClient.cpp)
- [Libraries/LibWebView/WebContentClient.h](Libraries/LibWebView/WebContentClient.h)
- [Libraries/LibWebView/WebContentPage.cpp](Libraries/LibWebView/WebContentPage.cpp)
- [Libraries/LibWebView/WebContentPage.h](Libraries/LibWebView/WebContentPage.h)
- [Services/Hub/Application.cpp](Services/Hub/Application.cpp)
- [Services/Hub/Application.h](Services/Hub/Application.h)
- [Services/Hub/ConnectionFromUI.cpp](Services/Hub/ConnectionFromUI.cpp)
- [Services/Hub/ConnectionFromUI.h](Services/Hub/ConnectionFromUI.h)
- [Services/Hub/HubClient.ipc](Services/Hub/HubClient.ipc)
- [Services/Hub/HubServer.ipc](Services/Hub/HubServer.ipc)
- [Services/Hub/View.cpp](Services/Hub/View.cpp)
- [Services/Hub/View.h](Services/Hub/View.h)
- [Services/WebContent/ConnectionFromClient.cpp](Services/WebContent/ConnectionFromClient.cpp)
- [Services/WebContent/ConnectionFromClient.h](Services/WebContent/ConnectionFromClient.h)
- [Services/WebContent/PageClient.cpp](Services/WebContent/PageClient.cpp)
- [Services/WebContent/PageClient.h](Services/WebContent/PageClient.h)
- [Services/WebContent/WebContentClient.ipc](Services/WebContent/WebContentClient.ipc)
- [Services/WebContent/WebContentServer.ipc](Services/WebContent/WebContentServer.ipc)
- [Tests/LibWebView/TestCanonicalBrowsingContextGroup.cpp](Tests/LibWebView/TestCanonicalBrowsingContextGroup.cpp)
- [Tests/LibWebView/TestSessionHistory.cpp](Tests/LibWebView/TestSessionHistory.cpp)
- [Tests/UI/Qt/CMakeLists.txt](Tests/UI/Qt/CMakeLists.txt)
- [UI/Qt/Application.cpp](UI/Qt/Application.cpp)
- [UI/Qt/Application.h](UI/Qt/Application.h)
- [UI/Qt/Autocomplete.cpp](UI/Qt/Autocomplete.cpp)
- [UI/Qt/Autocomplete.h](UI/Qt/Autocomplete.h)
- [UI/Qt/BrowserWindow.cpp](UI/Qt/BrowserWindow.cpp)
- [UI/Qt/BrowserWindow.h](UI/Qt/BrowserWindow.h)
- [UI/Qt/CMakeLists.txt](UI/Qt/CMakeLists.txt)
- [UI/Qt/ChromeStyle.cpp](UI/Qt/ChromeStyle.cpp)
- [UI/Qt/ChromeStyle.h](UI/Qt/ChromeStyle.h)
- [UI/Qt/HubConnection.cpp](UI/Qt/HubConnection.cpp)
- [UI/Qt/HubConnection.h](UI/Qt/HubConnection.h)
- [UI/Qt/LocationEdit.cpp](UI/Qt/LocationEdit.cpp)
- [UI/Qt/LocationEdit.h](UI/Qt/LocationEdit.h)
- [UI/Qt/MacWindow.h](UI/Qt/MacWindow.h)
- [UI/Qt/MacWindow.mm](UI/Qt/MacWindow.mm)
- [UI/Qt/Popover.cpp](UI/Qt/Popover.cpp)
- [UI/Qt/Popover.h](UI/Qt/Popover.h)
- [UI/Qt/RemoteView.cpp](UI/Qt/RemoteView.cpp)
- [UI/Qt/RemoteView.h](UI/Qt/RemoteView.h)
- [UI/Qt/Tab.cpp](UI/Qt/Tab.cpp)
- [UI/Qt/Tab.h](UI/Qt/Tab.h)
- [UI/Qt/TabBar.cpp](UI/Qt/TabBar.cpp)
- [UI/Qt/TabBar.h](UI/Qt/TabBar.h)
- [UI/Qt/WebContentView.cpp](UI/Qt/WebContentView.cpp)
- [UI/Qt/WebContentView.h](UI/Qt/WebContentView.h)
- [UI/Qt/WebContentViewLinux.cpp](UI/Qt/WebContentViewLinux.cpp)
- [UI/Qt/WebContentViewMac.mm](UI/Qt/WebContentViewMac.mm)
- [UI/Qt/WindowControlButton.cpp](UI/Qt/WindowControlButton.cpp)
- [UI/Qt/WindowControlButton.h](UI/Qt/WindowControlButton.h)
- [UI/Qt/WindowControlsReveal.cpp](UI/Qt/WindowControlsReveal.cpp)
- [UI/Qt/WindowControlsReveal.h](UI/Qt/WindowControlsReveal.h)
- [UI/Qt/WindowToolbar.cpp](UI/Qt/WindowToolbar.cpp)
- [UI/Qt/WindowToolbar.h](UI/Qt/WindowToolbar.h)

</details>



## Purpose and scope

This page outlines the browser-process layer: `LibWebView` application and view services, the Qt frontend, and the connections to settings, browser data, and the Hub service. It is a parent page; the child pages cover implementation details. `WebView::Application` is the central application-level service, while `WebView::ViewImplementation` represents a browser view and participates in settings observation [Libraries/LibWebView/Application.cpp:133-181]()[Libraries/LibWebView/ViewImplementation.h:134-151]().

Sources: [Libraries/LibWebView/Application.cpp:133-181](), [Libraries/LibWebView/ViewImplementation.h:134-151]()

## Browser-process overview

`WebView::Application` brings together services used by the browser process, including request and compositor clients, crash-report handling, storage, and WebContent clients [Libraries/LibWebView/Application.cpp:48-88](). `ViewImplementation` connects a view to its browsing session and tracks view-wide concerns such as permissions and tab indicators [Libraries/LibWebView/ViewImplementation.h:134-165]()[Libraries/LibWebView/ViewImplementation.cpp:126-150](). The Qt frontend builds browser windows and tabs around views, with `WebContentView` providing the page-facing widget [UI/Qt/Application.cpp:57-78]()[UI/Qt/Tab.cpp:172-179]()[UI/Qt/WebContentView.cpp:128-141]().

**Diagram: Browser application names and code entities**

```mermaid
flowchart LR
    QtApplication["Ladybird::Application"]
    BrowserWindow["BrowserWindow"]
    Tab["Tab"]
    WebContentView["WebContentView"]
    AppServices["WebView::Application"]
    View["WebView::ViewImplementation"]
    Page["WebView::WebContentPage"]
    QtApplication --> BrowserWindow
    BrowserWindow --> Tab
    Tab --> WebContentView
    WebContentView --> View
    View --> AppServices
    View --> Page
```

Sources: [UI/Qt/Application.cpp:57-78](), [UI/Qt/BrowserWindow.cpp:20-41](), [UI/Qt/Tab.cpp:172-179](), [UI/Qt/WebContentView.cpp:128-141](), [Libraries/LibWebView/ViewImplementation.h:134-151](), [Libraries/LibWebView/WebContentPage.cpp:163-199]()

At the boundary between browser UI and WebContent, `CanonicalTraversable` and `CanonicalNavigable` represent cross-process browsing state in `LibWebView`. A traversable owns session history and session storage; a navigable exposes its active document and navigation operations [Libraries/LibWebView/CanonicalTraversable.cpp:34-50]()[Libraries/LibWebView/CanonicalNavigable.cpp:33-61]()[Libraries/LibWebView/CanonicalNavigable.cpp:131-160](). `WebContentPage` associates a page with a client and traversable, providing a route back to the view [Libraries/LibWebView/WebContentPage.cpp:163-199]().

**Diagram: Browsing state names and code entities**

```mermaid
flowchart LR
    BrowserUI["Browser UI"]
    View["ViewImplementation"]
    Traversable["CanonicalTraversable"]
    Navigable["CanonicalNavigable"]
    History["CanonicalSessionHistoryEntry"]
    Page["WebContentPage"]
    Client["WebContentClient"]
    BrowserUI --> View
    View --> Traversable
    Traversable --> History
    Traversable --> Navigable
    Traversable --> Page
    Page --> Client
```

Sources: [Libraries/LibWebView/ViewImplementation.cpp:126-150](), [Libraries/LibWebView/CanonicalTraversable.cpp:34-38](), [Libraries/LibWebView/CanonicalNavigable.cpp:33-61](), [Libraries/LibWebView/WebContentPage.cpp:163-199]()

For details on application services and view ownership, see [Hub Service and Remote Views](#7.4). For the relationship between UI-side views and engine-side page state, see [Hub Service and Remote Views](#7.4).

Sources: [Libraries/LibWebView/Application.cpp:48-88](), [Libraries/LibWebView/ViewImplementation.h:134-165](), [Libraries/LibWebView/CanonicalTraversable.cpp:34-50](), [Libraries/LibWebView/CanonicalNavigable.cpp:33-61]()

## 7.1 Qt and Platform Frontends

The Qt frontend organizes browser UI around `BrowserWindow`, `TabBar`, and `Tab`, with each tab hosting a `WebContentView`. `WebContentView` derives from the remote-view layer and initializes it with display, theme, and tab state [UI/Qt/BrowserWindow.cpp:20-41]()[UI/Qt/TabBar.cpp:15-42]()[UI/Qt/Tab.cpp:172-179]()[UI/Qt/WebContentView.cpp:128-141](). The window and tab code also connects the interface to `HubConnection` [UI/Qt/BrowserWindow.cpp:20-27]()[UI/Qt/Tab.cpp:22-28]().

The Qt application source includes platform-specific integrations and UI components such as `MacWindow`, `X11Window`, and `ProcessManagerWindow` [UI/Qt/Application.cpp:70-101](). The repository also includes AppKit and Android frontends, but their implementation details are outside the files cited here. For frontend components, platform variants, Quiet Design, and Android, see [Qt and Platform Frontends](#7.1).

**Diagram: Qt frontend code structure**

```mermaid
flowchart TD
    Application["Ladybird::Application"]
    Window["BrowserWindow"]
    TabBar["TabBar"]
    Tab["Tab"]
    WebContentView["WebContentView"]
    HubConnection["HubConnection"]
    Application --> Window
    Window --> TabBar
    Window --> Tab
    Tab --> WebContentView
    Window --> HubConnection
    Tab --> HubConnection
```

Sources: [UI/Qt/Application.cpp:57-78](), [UI/Qt/BrowserWindow.cpp:20-41](), [UI/Qt/TabBar.cpp:15-42](), [UI/Qt/Tab.cpp:22-28](), [UI/Qt/Tab.cpp:172-179](), [UI/Qt/WebContentView.cpp:128-141]()

For details on window chrome, menus, location editing, autocomplete, platform-specific views, and frontend design, see [Qt and Platform Frontends](#7.1).

Sources: [UI/Qt/Application.cpp:57-101](), [UI/Qt/BrowserWindow.cpp:20-41](), [UI/Qt/Tab.cpp:22-28](), [UI/Qt/WebContentView.cpp:128-141]()

## 7.2 Settings, About Pages and WebUI

`ViewImplementation` is a `SettingsObserver`, and `Application.cpp` defines an application-level observer that forwards setting changes to the relevant services. For example, DNS setting changes are sent to `request_server_manager()`, while appearance and tab-setting changes are forwarded to the application [Libraries/LibWebView/ViewImplementation.h:134-136]()[Libraries/LibWebView/Application.cpp:133-181](). `Application.cpp` also includes WebUI handlers for settings and support pages [Libraries/LibWebView/Application.cpp:84-88]().

The WebContent page implementation includes `WebUI.h`, showing that the WebUI system is part of the page-facing application layer [Libraries/LibWebView/WebContentPage.cpp:19-48](). For persistence, observer propagation, internal pages, and resource packaging, see [Settings, About Pages and WebUI](#7.2).

Sources: [Libraries/LibWebView/ViewImplementation.h:134-136](), [Libraries/LibWebView/Application.cpp:133-181](), [Libraries/LibWebView/Application.cpp:84-88](), [Libraries/LibWebView/WebContentPage.cpp:19-48]()

## 7.3 Browser Data: Cookies, Storage, History and Crash Reports

Browser-process services include cookie and storage management, session history, downloading, and crash-report support. `WebContentPage.cpp` includes `CookieJar`, `StorageAreaRegistry`, `StorageJar`, and `FileDownloader`; `CanonicalTraversable` creates a `StorageJar` for session storage [Libraries/LibWebView/WebContentPage.cpp:19-48]()[Libraries/LibWebView/CanonicalTraversable.cpp:34-38](). The Qt application uses `HistoryStore`, `FaviconStore`, `CrashReportStore`, and `SessionStore` [UI/Qt/Application.cpp:27-37]()[UI/Qt/Application.cpp:70-78]().

`Application.cpp` includes crash-report storage and outbox services, while `ViewImplementation` associates each view with a browsing session and tracks view lifecycle [Libraries/LibWebView/Application.cpp:48-88]()[Libraries/LibWebView/ViewImplementation.cpp:126-150](). For data-store behavior, session history snapshots, downloads, and crash-report workflows, see [Browser Data: Cookies, Storage, History and Crash Reports](#7.3).

Sources: [Libraries/LibWebView/WebContentPage.cpp:19-48](), [Libraries/LibWebView/CanonicalTraversable.cpp:34-38](), [UI/Qt/Application.cpp:27-37](), [UI/Qt/Application.cpp:70-78](), [Libraries/LibWebView/Application.cpp:48-88](), [Libraries/LibWebView/ViewImplementation.cpp:126-150]()

## 7.4 Hub Service and Remote Views

The Qt window, tab, and page-view code references `HubConnection`, while `WebContentView` derives from `RemoteView` and passes an optional Hub view ID into its base-class initialization [UI/Qt/BrowserWindow.cpp:20-27]()[UI/Qt/Tab.cpp:22-28]()[UI/Qt/WebContentView.cpp:128-141](). These references mark the Hub integration point between frontend view objects and remote page presentation.

The Hub service and its IPC endpoints are covered in the child page. For `Hub::Application`, `ConnectionFromUI`, `Hub::View`, and how remote views consume backing stores and layers, see [Hub Service and Remote Views](#7.4).

Sources: [UI/Qt/BrowserWindow.cpp:20-27](), [UI/Qt/Tab.cpp:22-28](), [UI/Qt/WebContentView.cpp:128-141]()

## Summary

`LibWebView` provides the browser-process application and view layer, connecting browsing state and application services to frontend UI. The Qt frontend builds windows and tabs around `WebContentView`; settings, data stores, and the Hub integration are separated into focused child pages [Libraries/LibWebView/Application.cpp:48-88]()[Libraries/LibWebView/ViewImplementation.h:134-165]()[UI/Qt/Tab.cpp:172-179]()[UI/Qt/WebContentView.cpp:128-141]().

Sources: [Libraries/LibWebView/Application.cpp:48-88](), [Libraries/LibWebView/ViewImplementation.h:134-165](), [UI/Qt/Tab.cpp:172-179](), [UI/Qt/WebContentView.cpp:128-141]()

---

