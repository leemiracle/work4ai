<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 3 Terminal Emulation · fetched 2026-11-16 -->

# Terminal Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ghostty-vt/src/lib.rs](crates/ghostty-vt/src/lib.rs)
- [crates/ghostty-vt/src/test_allocations.rs](crates/ghostty-vt/src/test_allocations.rs)
- [src/pane.rs](src/pane.rs)
- [src/pane/osc.rs](src/pane/osc.rs)
- [src/pane/terminal.rs](src/pane/terminal.rs)
- [src/pane/terminal/migration_tests.rs](src/pane/terminal/migration_tests.rs)
- [src/protocol/surface_scroll.rs](src/protocol/surface_scroll.rs)
- [src/server/render_stream.rs](src/server/render_stream.rs)
- [src/terminal/runtime.rs](src/terminal/runtime.rs)
- [src/ui/panes.rs](src/ui/panes.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of `herdr`'s terminal emulation stack, centered around the Zig-based **Ghostty VT engine** (`libghostty-vt`) [crates/ghostty-vt/src/lib.rs:33-40](). It covers ANSI/VT parsing, OSC metadata extraction, Kitty graphics integration, and input encoding. 

As a parent page, this document outlines system architecture and cross-subsystem relationships. Detailed implementation specifics are delegated to dedicated child pages:
- [Ghostty VT Engine Integration](#3.1)
- [OSC Sequences and Terminal Metadata](#3.2)
- [Kitty Graphics Protocol](#3.3)
- [Input Encoding and Keyboard Protocol](#3.4)

Sources: [crates/ghostty-vt/src/lib.rs:33-40]()

---

## Overview of the Terminal Emulation Stack

At the core, `herdr` delegates terminal state management and ANSI parsing to the Ghostty VT engine [crates/ghostty-vt/src/lib.rs:33-40](). This engine maintains the onscreen grid, scrollback buffer, cursor state, and other terminal functionalities in a performant Zig library accessed through Rust FFI bindings.

Above this core emulation, `herdr` implements several layers managing:

- **OSC sequences and terminal metadata extraction**, such as current working directory, window titles, color changes, and hyperlinks [src/pane/osc.rs:1-25]().
- **Kitty graphics protocol support**, virtualizing image IDs and placements locally before projecting images via the outer terminal.
- **Input encoding and keyboard protocols**, translating user inputs (including mouse and advanced key events) into the correct escape sequences for the remote PTY subsystem [crates/ghostty-vt/src/lib.rs:153-200]().

Together, these layers produce a resilient, multiplexed terminal environment facilitating session persistence, agent detection, and high-fidelity rendering.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        PTY["PTY Output Stream"] --> VT["VT Emulation Engine"]
        VT --> Render["Grid & Render State"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        PtyIoActor["src/pty/actor.rs:PtyIoActor"] --> GhosttyPaneTerminal["src/pane/terminal.rs:GhosttyPaneTerminal"]
        GhosttyPaneTerminal --> GhosttyTerminal["crates/ghostty-vt/src/lib.rs:GhosttyTerminal"]
        GhosttyTerminal --> GhosttyRenderState["crates/ghostty-vt/src/lib.rs:GhosttyRenderState"]
    end

    classDef code font-family:monospace,font-weight:bold
```
*Figure 1: Bridging natural language terminal concepts to `PtyIoActor`, `GhosttyPaneTerminal`, and `GhosttyTerminal` code entities.*

Sources: [crates/ghostty-vt/src/lib.rs:33-40](), [src/pane/osc.rs:1-25]()

---

## Ghostty VT Engine Integration

The Ghostty VT engine (`libghostty-vt`) serves as the core parsing and state-keeping component for all terminal panes [crates/ghostty-vt/src/lib.rs:33-40](). Accessed via FFI bindings, Rust components interact with `GhosttyTerminal` through synchronized wrappers like `GhosttyPaneTerminal` [src/pane/terminal.rs:188-196]().

The engine handles escape sequence interpretation, maintains screen buffers (including alternate screens), and exposes render dirty flags via `GhosttyRenderState` [src/pane/terminal.rs:205]().

For detailed technical notes on libghostty-vt bindings, grid access mechanisms, and build orchestration via `build.rs` and Zig, see [Ghostty VT Engine Integration](#3.1).

Sources: [crates/ghostty-vt/src/lib.rs:33-40](), [src/pane/terminal.rs:188-206]()

---

## OSC Sequences and Terminal Metadata

Operating System Command (OSC) sequences provide metadata channels embedded directly within the PTY byte stream [src/pane/osc.rs:1-25](). `herdr` processes these to extract session attributes, including:

- Window and pane titles (OSC 0/2)
- Current Working Directory reporting (OSC 7 and OSC 9;9) [src/pane/osc.rs:1-15]()
- Terminal hyperlinks (OSC 8)
- Dynamic color palette configurations and queries (OSC 10/11/12) [src/pane/osc.rs:10-25]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        OSCStream["OSC Sequence Stream"] --> Tracker["Color & Metadata Trackers"]
        Tracker --> StateUpdate["State Propagation"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        RawBytes["Bytes Slice"] --> DefaultColorOscTracker["src/pane/osc.rs:DefaultColorOscTracker"]
        DefaultColorOscTracker --> HostGraphicsCache["src/pane/terminal.rs:HostGraphicsCache"]
    end

    classDef code font-family:monospace,font-weight:bold
```
*Figure 2: Bridging OSC/Graphics metadata concepts to `DefaultColorOscTracker` and `HostGraphicsCache`.*

Sources: [src/pane/osc.rs:1-58]()

For comprehensive details on OSC routing, parsing states, and capability fallbacks, see [OSC Sequences and Terminal Metadata](#3.2).

Sources: [src/pane/osc.rs:1-58]()

---

## Kitty Graphics Protocol

Inline image rendering is supported via the Kitty Graphics Protocol. `herdr` virtualizes image transmission, caching placement layouts, handling scrolling offsets, and clipping images to pane boundaries.

Image placement data and retention surfaces are managed via `HostGraphicsCache` structures, coordinating directly with the underlying Zig implementation.

For deeper coverage of streaming protocols, image IDs, and memory capping, consult [Kitty Graphics Protocol](#3.3).

Sources: [crates/ghostty-vt/src/lib.rs:205]()

---

## Input Encoding and Keyboard Protocol

User inputs from the ratatui interface are translated into byte sequences for the underlying PTY [src/pane/terminal.rs:27-32](). This subsystem handles:

- The **Kitty Keyboard Protocol**, encoding key actions with modifier bitmaps.
- Mouse tracking modes (X10, SGR, pixel reporting) [src/pane/terminal.rs:46-50]().
- Bracketed paste wrapping [crates/ghostty-vt/src/lib.rs:196]().

For implementation details on raw input parsing, PTY encoding loops, and platform input layers (including Windows VTI), refer to [Input Encoding and Keyboard Protocol](#3.4).

Sources: [crates/ghostty-vt/src/lib.rs:153-200](), [src/pane/terminal.rs:27-50]()

---

## Code Entity Reference Summary

| Concept | Code Entity | Role | Reference Location |
| :--- | :--- | :--- | :--- |
| VT Engine Handle | `ghostty::ffi::GhosttyTerminal` | Core Zig emulation interface. | [crates/ghostty-vt/src/lib.rs:33-40]() |
| OSC Color Tracker | `pane::osc::DefaultColorOscTracker` | State machine tracking color and palette updates. | [src/pane/osc.rs:40-58]() |
| Surface Codec | `protocol::surface_scroll::SurfaceScroll` | Scroll-aware diffing for remote pane communication. | [src/protocol/surface_scroll.rs:30-34]() |

Sources: [crates/ghostty-vt/src/lib.rs:33-40](), [src/pane/osc.rs:40-58](), [src/protocol/surface_scroll.rs:30-34]()

---

