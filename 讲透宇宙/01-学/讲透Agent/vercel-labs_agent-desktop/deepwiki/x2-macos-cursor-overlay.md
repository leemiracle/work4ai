<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · extra page macOS Cursor Overlay · fetched 2026-11-13 -->

# macOS Cursor Overlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/macos/examples/ax_probe.rs](crates/macos/examples/ax_probe.rs)
- [crates/macos/src/system/cursor_overlay/child.rs](crates/macos/src/system/cursor_overlay/child.rs)
- [crates/macos/src/system/cursor_overlay/child_tests.rs](crates/macos/src/system/cursor_overlay/child_tests.rs)
- [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m](crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m)
- [skills/agent-desktop/references/commands-system.md](skills/agent-desktop/references/commands-system.md)

</details>



## Purpose and Scope

The macOS cursor overlay subsystem provides visual feedback for agent-driven desktop interactions (such as pointer movement, clicking, dragging, and speech bubbles) on macOS. It runs as an independent child process communicating over an isolated Unix domain socket, decouples rendering from the core engine, samples fluid motion paths into discrete animation frames, and bridges Rust logic to native Objective-C CoreGraphics and Cocoa window layers.

Sources: [crates/macos/src/system/cursor_overlay/child.rs:1-124](), [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:1-200]()

---

## Child Process Architecture and Lifecycle

The cursor overlay operates as a separate helper process spawned by the macOS platform adapter. It detects its execution environment via an environment marker (`AGENT_DESKTOP_CURSOR_OVERLAY_CHILD`) and verifies the protocol version [crates/macos/src/system/cursor_overlay/child.rs:14-36]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Agent Action (Click/Move/Drag)"] --> B["macOS Platform Adapter"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["entry_from_env() in child.rs"]
        C --> D["run() loop in child.rs"]
        D --> E["UnixListener::bind() on SOCKET_ENV"]
        E --> F["bridge::apply_style() & bridge::show()"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Sources: [crates/macos/src/system/cursor_overlay/child.rs:28-62]()

---

## Unix Socket Protocol and Request Handling

Once initialized, the child process listens on a secure Unix domain socket whose path is communicated via environment variables (`AGENT_DESKTOP_CURSOR_OVERLAY_SOCKET`) [crates/macos/src/system/cursor_overlay/child.rs:15-56](). 

The event loop uses non-blocking socket configuration combined with `libc::poll` to wake immediately upon receiving control instructions or fall back to idle states [crates/macos/src/system/cursor_overlay/child.rs:57-138]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        S1["Control Request Sent"] --> S2["Socket Connection Established"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        S2 --> L["listener.accept() in child.rs"]
        L --> P["prepare_stream() in child.rs"]
        P --> R["read_control() in child.rs"]
        R --> V["control.validate() in child.rs"]
        V --> H["handle() in child.rs"]
        H --> B["bridge functions in cursor_overlay_bridge.m"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Incoming controls validate session identifiers and agent IDs [crates/macos/src/system/cursor_overlay/child.rs:78-84](). Explicit disable commands tear down the listener, clean up socket files, and exit gracefully [crates/macos/src/system/cursor_overlay/child.rs:85-90](). When idle for longer than `CURSOR_IDLE_REST_MS`, the bridge triggers resting states [crates/macos/src/system/cursor_overlay/child.rs:104-114]().

Sources: [crates/macos/src/system/cursor_overlay/child.rs:49-138]()

---

## Motion Frames and Sampling

Cursor movement instructions are transformed into sampled motion paths. Tests in `child_tests.rs` verify that paths end precisely at requested destinations without exceeding visual step thresholds, and that click commands append ripple frames [crates/macos/src/system/cursor_overlay/child_tests.rs:54-110]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        M1["Destination Coordinate Requested"] --> M2["Sampled Animation Path"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        M2 --> F["motion_frames() in child_tests.rs"]
        F --> P["CursorPose generation"]
        P --> R["Ripple Frame Injection on Click"]
        R --> L["Landing Memory Update via apply_landing_memory()"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Landing memory tracks cursor positions across travel, drag, hide, and show phases to ensure continuous trajectory planning [crates/macos/src/system/cursor_overlay/child_tests.rs:141-197]().

Sources: [crates/macos/src/system/cursor_overlay/child_tests.rs:54-197]()

---

## Objective-C CoreGraphics and Cocoa Bridge

The low-level rendering is implemented in Objective-C via `cursor_overlay_bridge.m`. It manages overlay windows and CALayers (`ADCursorWindow`, `ADPointer`, `ADRipple`, `ADBubbleWindow`, `ADBubbleText`) [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:38-42]().

- `ADMoveCursor()` translates logical points into window origins accounting for main display height [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:156-158]().
- `ADDragPoll()` polls global button states via CoreGraphics event source APIs (`CGEventSourceButtonState`) to maintain active drag trails and bubble tracking during drag operations [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:58-106]().
- `agent_desktop_cursor_overlay_idle()` pumps the shared application run loop (`NSApplication.sharedApplication`) and polls drag state [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:175-180]().
- `agent_desktop_cursor_overlay_stop()` deactivates and releases all window resources and layers [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:182-194]().

Sources: [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:38-194]()

---

