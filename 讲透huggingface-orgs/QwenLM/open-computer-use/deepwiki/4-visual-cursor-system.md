<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 4 Visual Cursor System · fetched 2026-11-18 -->

# Visual Cursor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.swift](Package.swift)
- [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift](apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift)
- [docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md](docs/histories/2026-04/20260420-2033-integrate-set-value-visual-cursor.md)
- [experiments/CursorMotion/README.md](experiments/CursorMotion/README.md)
- [experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift](experiments/CursorMotion/Sources/CursorMotion/SynthesizedCursorGlyphView.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift)
- [scripts/run-tool-smoke-tests.sh](scripts/run-tool-smoke-tests.sh)

</details>



The **Visual Cursor System** provides a non-intrusive software-based cursor overlay that simulates natural human-like movement during automation tasks. Unlike standard hardware cursor jumps, this system renders a procedural or asset-based cursor glyph that follows complex motion paths, providing visual feedback and better alignment with GUI state expectations during `click` and `set_value` operations.

## Overview

The system is designed to bridge the gap between discrete tool calls (like "click at 100, 200") and the continuous visual experience of a user-driven interface. It integrates directly into the `ComputerUseService` to ensure that before an action is performed, the visual state of the cursor matches the intent of the agent.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| **`SoftwareCursorOverlay`** | A high-level manager using an `NSPanel` to display the cursor across the screen without stealing focus. |
| **`ComputerUseService`** | The integration point that resolves pixel coordinates into `VisualCursorTarget` points and triggers motion. |
| **`CursorMotionModel`** | Calculates heading-driven paths (direct, turn, orbit, etc.) and applies spring physics for realistic acceleration. |
| **`SoftwareCursorGlyphRenderer`** | Handles the visual representation, including rotation, motion blur (fog), and click animations. |

### Architecture and Integration

The visual cursor is triggered primarily within `ComputerUseService.swift`. When a `click` or `set_value` tool is invoked, the service converts the target into a `VisualCursorTarget` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:6-9](). This target includes both the global AppKit point and the specific `targetWindowID` to ensure the overlay is ordered correctly in the window stack [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-76]().

The following diagram illustrates the flow from a tool request to the visual rendering:

**Visual Cursor Request Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent: 'Click the button'"]
    end

    subgraph "Code Entity Space"
        Dispatcher["ComputerUseToolDispatcher"]
        Service["ComputerUseService"]
        Overlay["SoftwareCursorOverlay (NSPanel)"]
        Renderer["SoftwareCursorGlyphRenderer"]
        
        Service -- "makeVisualCursorTarget()" --> Service
        Service -- "moveCursor(to:in:)" --> Overlay
        Overlay -- "draw(in:context:state:)" --> Renderer
    end

    User --> Dispatcher
    Dispatcher --> Service
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-76](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:186-201](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:58-65]()

## Core Subsystems

### 1. Overlay Management
The system uses an `NSPanel`-based overlay managed by the `SoftwareCursorOverlay` enum [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:186](). It is enabled by default but can be toggled via the `OPEN_COMPUTER_USE_VISUAL_CURSOR` environment variable [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:27-33]().

### 2. Coordinate Transformation
Because macOS uses different coordinate systems for screen capture (Y-down) and AppKit window placement (Y-up), the system includes a robust mapping pipeline:
* **`VisualCursorScreenMapping`**: Stores the relationship between display bounds and AppKit frames [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:11-14]().
* **`screenStatePointToAppKitGlobalPoint`**: Converts coordinates to ensure the cursor appears exactly where the agent intended [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:29-44]().

### 3. Motion and Dynamics
The cursor does not simply move in a straight line. It utilizes a **Heading-Driven Motion Model** that selects from various path candidates (e.g., "turn", "brake", "orbit") based on the starting orientation and target destination.
* **Physics**: Uses a spring-based animator with a default response of `1.4` and damping fraction of `0.9` to mimic official computer-use behaviors.
* **Idle Behavior**: When not moving, the cursor performs a subtle "wobble" or rotation amplitude of `0.09` to remain visually "alive" [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:75-77]().

For details, see [SoftwareCursorOverlay and Motion Model](#4.1).

### 4. Glyph Rendering
The visual appearance of the cursor is handled by the `SoftwareCursorGlyphRenderer`. It supports:
* **Procedural Rendering**: Drawing the pointer and "fog" (motion blur) using Core Graphics [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:88-103]().
* **Asset Support**: Loading a reference 252x252 PNG asset for high-fidelity reproduction [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:44-50]().
* **Dynamics**: Adjusting rotation based on movement heading and scaling the "pulse" during clicks [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:111-124]().

For details, see [Cursor Glyph Rendering](#4.2).

## Experimental Labs
The project includes standalone "labs" for testing cursor behavior outside of the main automation runtime:
* **`experiments/CursorMotion`**: A SwiftUI-based lab for tuning arc sizes, spring constants, and path flow [experiments/CursorMotion/README.md:1-20]().
* **`experiments/StandaloneCursor`**: Focuses on direct Python-to-Swift reconstruction of reverse-engineered motion patterns.

For details, see [CursorMotion Experiments](#4.3).

## Data Flow and State
The cursor's state is encapsulated in `CursorVisualDynamicsState`, which tracks its position, rotation, and visual effects like fog opacity.

**Cursor State Transformation**
```mermaid
graph LR
    subgraph "Input"
        Target["VisualCursorTarget (CGPoint)"]
    end

    subgraph "Processing"
        Model["Motion Model (Spring Physics)"]
        Dynamics["CursorVisualDynamicsState"]
    end

    subgraph "Output"
        View["SoftwareCursorView"]
        Screen["macOS Screen Overlay"]
    end

    Target --> Model
    Model --> Dynamics
    Dynamics --> View
    View --> Screen
```
Sources: [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:191-195](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorGlyphRenderer.swift:5-12]()

---

## Child Pages
- [SoftwareCursorOverlay and Motion Model](#4.1)
- [Cursor Glyph Rendering](#4.2)
- [CursorMotion Experiments](#4.3)

---

