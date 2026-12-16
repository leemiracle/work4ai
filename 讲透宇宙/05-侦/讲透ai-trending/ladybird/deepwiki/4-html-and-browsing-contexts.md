<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 4 HTML and Browsing Contexts · fetched 2026-12-07 -->

# HTML and Browsing Contexts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibWeb/DOM/Document.cpp](Libraries/LibWeb/DOM/Document.cpp)
- [Libraries/LibWeb/DOM/Document.h](Libraries/LibWeb/DOM/Document.h)
- [Libraries/LibWeb/HTML/BrowsingContext.cpp](Libraries/LibWeb/HTML/BrowsingContext.cpp)
- [Libraries/LibWeb/HTML/BrowsingContext.h](Libraries/LibWeb/HTML/BrowsingContext.h)
- [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp](Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp)
- [Libraries/LibWeb/HTML/EventLoop/EventLoop.h](Libraries/LibWeb/HTML/EventLoop/EventLoop.h)
- [Libraries/LibWeb/HTML/EventLoop/TaskQueue.cpp](Libraries/LibWeb/HTML/EventLoop/TaskQueue.cpp)
- [Libraries/LibWeb/HTML/EventLoop/TaskQueue.h](Libraries/LibWeb/HTML/EventLoop/TaskQueue.h)
- [Libraries/LibWeb/HTML/HistoryExecutor.cpp](Libraries/LibWeb/HTML/HistoryExecutor.cpp)
- [Libraries/LibWeb/HTML/HistoryExecutor.h](Libraries/LibWeb/HTML/HistoryExecutor.h)
- [Libraries/LibWeb/HTML/LocalNavigable.cpp](Libraries/LibWeb/HTML/LocalNavigable.cpp)
- [Libraries/LibWeb/HTML/LocalNavigable.h](Libraries/LibWeb/HTML/LocalNavigable.h)
- [Libraries/LibWeb/HTML/Navigable.cpp](Libraries/LibWeb/HTML/Navigable.cpp)
- [Libraries/LibWeb/HTML/Navigable.h](Libraries/LibWeb/HTML/Navigable.h)
- [Libraries/LibWeb/HTML/NavigableContainer.cpp](Libraries/LibWeb/HTML/NavigableContainer.cpp)
- [Libraries/LibWeb/HTML/RemoteNavigable.cpp](Libraries/LibWeb/HTML/RemoteNavigable.cpp)
- [Libraries/LibWeb/HTML/RemoteNavigable.h](Libraries/LibWeb/HTML/RemoteNavigable.h)
- [Libraries/LibWeb/Internals/Internals.cpp](Libraries/LibWeb/Internals/Internals.cpp)
- [Libraries/LibWeb/Internals/Internals.h](Libraries/LibWeb/Internals/Internals.h)
- [Libraries/LibWeb/Internals/Internals.idl](Libraries/LibWeb/Internals/Internals.idl)
- [Libraries/LibWeb/Page/EventHandler.cpp](Libraries/LibWeb/Page/EventHandler.cpp)
- [Libraries/LibWeb/Page/EventHandler.h](Libraries/LibWeb/Page/EventHandler.h)
- [Libraries/LibWebCommon/HTML/ReplicatedNavigableState.cpp](Libraries/LibWebCommon/HTML/ReplicatedNavigableState.cpp)
- [Libraries/LibWebCommon/HTML/ReplicatedNavigableState.h](Libraries/LibWebCommon/HTML/ReplicatedNavigableState.h)
- [Libraries/LibWebCommon/Page/InputEvent.cpp](Libraries/LibWebCommon/Page/InputEvent.cpp)
- [Libraries/LibWebCommon/Page/InputEvent.h](Libraries/LibWebCommon/Page/InputEvent.h)
- [Libraries/LibWebCommon/Page/InputEvent.ipc](Libraries/LibWebCommon/Page/InputEvent.ipc)
- [Libraries/LibWebView/CanonicalBrowsingContext.cpp](Libraries/LibWebView/CanonicalBrowsingContext.cpp)
- [Libraries/LibWebView/CanonicalBrowsingContext.h](Libraries/LibWebView/CanonicalBrowsingContext.h)
- [Tests/LibWeb/Text/data/nested-iframe-with-distinct-url.html](Tests/LibWeb/Text/data/nested-iframe-with-distinct-url.html)
- [Tests/LibWeb/Text/expected/HTML/iframe-nesting-depth-limit.txt](Tests/LibWeb/Text/expected/HTML/iframe-nesting-depth-limit.txt)
- [Tests/LibWeb/Text/expected/wpt-import/webmessaging/message-channels/worker-post-after-close.any.txt](Tests/LibWeb/Text/expected/wpt-import/webmessaging/message-channels/worker-post-after-close.any.txt)
- [Tests/LibWeb/Text/expected/wpt-import/workers/WorkerGlobalScope-close.txt](Tests/LibWeb/Text/expected/wpt-import/workers/WorkerGlobalScope-close.txt)
- [Tests/LibWeb/Text/expected/wpt-import/workers/interfaces/WorkerGlobalScope/close/incoming-message.txt](Tests/LibWeb/Text/expected/wpt-import/workers/interfaces/WorkerGlobalScope/close/incoming-message.txt)
- [Tests/LibWeb/Text/expected/wpt-import/workers/interfaces/WorkerGlobalScope/close/setInterval.txt](Tests/LibWeb/Text/expected/wpt-import/workers/interfaces/WorkerGlobalScope/close/setInterval.txt)
- [Tests/LibWeb/Text/expected/wpt-import/workers/interfaces/WorkerGlobalScope/close/setTimeout.txt](Tests/LibWeb/Text/expected/wpt-import/workers/interfaces/WorkerGlobalScope/close/setTimeout.txt)
- [Tests/LibWeb/Text/input/HTML/iframe-nesting-depth-limit.html](Tests/LibWeb/Text/input/HTML/iframe-nesting-depth-limit.html)

</details>



## Purpose and scope

This page maps the HTML-level subsystems in `Libraries/LibWeb/HTML/` and related directories: navigation and session history, event loops and scripting, form controls, and rich text editing. It stays at overview level; follow the child-page links for implementation details. [Libraries/LibWeb/HTML/LocalNavigable.h:31-44]()

Sources: [Libraries/LibWeb/HTML/LocalNavigable.h:31-44]()

---

## 4.1 Navigation, Navigables and Session History

A `LocalNavigable` connects an active document to its browsing context, window, and session-history entries. It also exposes child navigables and operations for activating history entries. These concepts provide the HTML-level structure for top-level documents and embedded content. [Libraries/LibWeb/HTML/LocalNavigable.h:76-80] [Libraries/LibWeb/HTML/LocalNavigable.h:94-105] [Libraries/LibWeb/HTML/LocalNavigable.h:124-143]()

`HistoryExecutor` coordinates history operations with the page client: it allocates an operation identifier, sends the request to the UI side, and handles completion or application of the UI history step. For details on navigable types, snapshots, loaders, and the Navigation API, see [Navigation, Navigables and Session History](#4.1). [Libraries/LibWeb/HTML/HistoryExecutor.cpp:68-71] [Libraries/LibWeb/HTML/HistoryExecutor.cpp:102-112] [Libraries/LibWeb/HTML/HistoryExecutor.cpp:121-165]()

Sources: [Libraries/LibWeb/HTML/LocalNavigable.h:76-80] [Libraries/LibWeb/HTML/LocalNavigable.h:94-105] [Libraries/LibWeb/HTML/LocalNavigable.h:124-143] [Libraries/LibWeb/HTML/HistoryExecutor.cpp:68-71] [Libraries/LibWeb/HTML/HistoryExecutor.cpp:102-112] [Libraries/LibWeb/HTML/HistoryExecutor.cpp:121-165]()

**From navigation concepts to code entities**

```mermaid
flowchart LR
    Navigation["HTML navigation"] --> Navigable["Navigable"]
    Navigable --> LocalNavigable["LocalNavigable"]
    LocalNavigable --> HistoryEntries["SessionHistoryEntry"]
    HistoryEntries --> HistoryExecutor["HistoryExecutor"]
    HistoryExecutor --> UIRequest["page_did_request_history_operation"]
    UIRequest --> Completion["complete_ui_history_operation"]
```

Sources: [Libraries/LibWeb/HTML/LocalNavigable.h:76-80] [Libraries/LibWeb/HTML/LocalNavigable.h:124-133] [Libraries/LibWeb/HTML/HistoryExecutor.cpp:102-112] [Libraries/LibWeb/HTML/HistoryExecutor.cpp:121-165]()

For details, see [Navigation, Navigables and Session History](#4.1).

---

## 4.2 Event Loop, Window and Scripting Environments

`EventLoop` has distinct `Window`, `Worker`, and `Worklet` types. It owns a `TaskQueue`, provides a microtask queue and checkpoint operation, and exposes rendering-update scheduling. Its implementation schedules processing through a timer and invokes the rendering update as a queued task. [Libraries/LibWeb/HTML/EventLoop/EventLoop.h:97-127] [Libraries/LibWeb/HTML/EventLoop/EventLoop.h:142-155] [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp:127-143] [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp:74-78]()

The event loop also ties together documents, navigables, rendering, and scripting environments. For details on `Window` and `WindowProxy`, settings objects, workers, storage, serialization, and the rendering clock, see [Event Loop, Window and Scripting Environments](#4.2). [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp:26-48]()

Sources: [Libraries/LibWeb/HTML/EventLoop/EventLoop.h:97-127] [Libraries/LibWeb/HTML/EventLoop/EventLoop.h:142-155] [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp:26-48] [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp:74-78] [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp:127-143]()

**From event-loop concepts to code entities**

```mermaid
flowchart LR
    WindowLoop["Window event loop"] --> EventLoop["EventLoop"]
    WorkerLoop["Worker event loop"] --> EventLoop
    EventLoop --> TaskQueue["TaskQueue"]
    EventLoop --> Microtasks["enqueue_microtask"]
    EventLoop --> Checkpoint["perform_a_microtask_checkpoint"]
    EventLoop --> Rendering["request_rendering_update"]
    Rendering --> ClockPlan["ClockPlan"]
```

Sources: [Libraries/LibWeb/HTML/EventLoop/EventLoop.h:97-127] [Libraries/LibWeb/HTML/EventLoop/EventLoop.h:150-155] [Libraries/LibWeb/HTML/EventLoop/EventLoop.cpp:26-31]()

For details, see [Event Loop, Window and Scripting Environments](#4.2).

---

## 4.3 Form Controls and Input Elements

Form-related behavior is represented by `FormAssociatedElement` and element-specific implementations including `HTMLInputElement`, `HTMLSelectElement`, `HTMLTextAreaElement`, and `HTMLButtonElement`. These elements are connected to event handling; the event-handler implementation includes their definitions and routes user input through HTML-level handling. [Libraries/LibWeb/Page/EventHandler.cpp:42-55]()

For details on input type states, value sanitization, submission, validation, text selection, and collections, see [Form Controls and Input Elements](#4.3). [Libraries/LibWeb/Page/EventHandler.cpp:42-55] [Libraries/LibWeb/Internals/Internals.cpp:80-94]()

Sources: [Libraries/LibWeb/Page/EventHandler.cpp:42-55] [Libraries/LibWeb/Internals/Internals.cpp:80-94]()

For details, see [Form Controls and Input Elements](#4.3).

---

## 4.4 Rich Text Editing

Editing is integrated with DOM ranges, selection, clipboard handling, and input-event processing. `EventHandler` includes the internal editing algorithms and uses editing-host checks when handling pointer input; `LocalNavigable.cpp` also brings together editing algorithms, editing history, and clipboard serialization. [Libraries/LibWeb/Page/EventHandler.cpp:30-35] [Libraries/LibWeb/Page/EventHandler.cpp:100-148] [Libraries/LibWeb/HTML/LocalNavigable.cpp:38-43]()

For details on `execCommand`, command dispatch, editing algorithms, `contenteditable`, style cleanup, and clipboard serialization, see [Rich Text Editing](#4.4). [Libraries/LibWeb/Page/EventHandler.cpp:30-35] [Libraries/LibWeb/HTML/LocalNavigable.cpp:38-43]()

Sources: [Libraries/LibWeb/Page/EventHandler.cpp:30-35] [Libraries/LibWeb/Page/EventHandler.cpp:100-148] [Libraries/LibWeb/HTML/LocalNavigable.cpp:38-43]()

---

