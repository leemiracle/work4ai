<!-- source: DeepWiki mcp.deepwiki.com · repo FWGS/freevgui · page 2 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.cpp](app.cpp)
- [panel.cpp](panel.cpp)

</details>



## Purpose and Scope

The **Core Framework** provides the foundational runtime architecture of FreeVGUI. It coordinates application lifecycles, event dispatching, hierarchical UI composition via panels, event-driven communication through signals, and skinning/layout management. 

As a parent page, this section offers a high-level conceptual summary of the core subsystems. For detailed technical specifications, low-level algorithms, and complete API usages, refer to the individual child pages linked below.

Sources: `app.cpp:121-144`, `panel.cpp:17-20`

---

## 2.1. App and Event Loop

The application runtime is anchored by the `App` class (`app.cpp`), which manages the main loop, global input state tracking, keyboard/mouse focus, cursor overrides, and clipboard interactions. The loop can operate in an autonomous mode via `App::start()` or synchronize with an external host environment through `App::externalTick()` [app.cpp:134-154].

`App` maintains global pointer references to the active focus targets, such as key focus (`App::getFocus()`, `app.cpp:249-252`) and mouse capture (`App::setMouseCapture()`, `app.cpp:223-231`). It dispatches raw platform events into VGUI `KeyCode` and `MouseCode` states, mapping them against panels.

For details, see [App and Event Loop](#2.1).

```mermaid
graph TD
    A["App"] --> B["SurfaceBase"]
    A --> C["keyFocusPanel"]
    A --> D["mouseCapturePanel"]
    A --> E["TickSignals"]
    B --> F["Panel Tree Root"]
```
*Figure 1: Core application control flow and focus management pointers.*

Sources: `app.cpp:121-316`, `app.h`

---

## 2.2. Panel Hierarchy and Painting

The visual backbone of FreeVGUI is the `Panel` class (`panel.cpp`), which implements a composite tree pattern where each panel can maintain arbitrary child panels (`Panel::addChild()`, `panel.cpp:147-155`). Panels track local bounds, screen origins, clipping rectangles, and visibility states (`Panel::setVisible()`, `panel.cpp:79-82`).

Repainting is handled hierarchically: calling `Panel::repaint()` flags the panel, updates its parent `SurfaceBase`, and propagates repaint notifications to subscribed listeners (`Panel::repaint()`, `panel.cpp:99-111`). Hit-testing traverses the panel hierarchy in reverse draw order via `Panel::isWithinTraverse()` [panel.cpp:244-259].

For details, see [Panel Hierarchy and Painting](#2.2).

```mermaid
graph TD
    PNL["Panel"] -->|Contains| CH["Children Panels"]
    PNL -->|Managed By| SB["SurfaceBase"]
    PNL -->|Triggers| RP["Panel::repaint()"]
    RP --> SB
```
*Figure 2: Panel hierarchy relationship to surfaces and repaint routines.*

Sources: `panel.cpp:17-337`, `panel.h`

---

## 2.3. Signals and Event Handlers

FreeVGUI decouples event handling from rigid subclassing by utilizing signal interfaces. Components subscribe to asynchronous notification channels such as `InputSignal`, `RepaintSignal`, and `TickSignal` [panel.cpp:217-235, app.cpp:208-211]. 

Panels maintain internal dynamic arrays (`Dar<T>`) of registered signal observers, invoking them when relevant state changes occur (e.g., `Panel::repaint()` iterating over `repaintSignals` [panel.cpp:109-110]).

For details, see [Signals and Event Handlers](#2.3).

Sources: `panel.cpp:217-235`, `app.cpp:208-211`, `signals.h`

---

## 2.4. Layout, Scheme and BuildGroup

Dynamic arrangement and visual styling are delegated to specialized layout managers and scheme definitions. A `Panel` can assign a `Layout` instance via `Panel::setLayout()` to automatically compute and resize child bounds when invalidation occurs (`Panel::invalidateLayout()`, `panel.cpp:330-337`).

Simultaneously, the global `Scheme` instance (managed via `App::setScheme()`, `app.cpp:265-272`) supplies fonts, colors, and border metrics to controls. BuildGroup support enables interactive runtime layout editing and widget tree inspection.

For details, see [Layout, Scheme and BuildGroup](#2.4).

Sources: `panel.cpp:330-337`, `app.cpp:265-276`

---

