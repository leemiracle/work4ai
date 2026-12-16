<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 9 Sample Applications · fetched 2026-11-12 -->

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/main.cpp
- samples/sample.cpp
- samples/sample.h
- samples/sample_benchmark.cpp

</details>



## Purpose and Scope

The Sample Applications subsystem provides an interactive demonstration framework for Box2D features. This framework consists of a windowed application that hosts 30+ physics demonstrations, each showcasing different aspects of the engine including rigid body dynamics, joints, collision detection, continuous collision, and performance scenarios.

This page provides an overview of the sample application architecture and how the framework integrates with Box2D. For details on creating custom samples, the performance profiling UI, and the fuzzy sample picker, see [Sample Framework](#9.1). For descriptions of individual demonstrations, see [Available Demonstrations](#9.2). For information about the physics engine itself, see [Core Architecture](#2).

**Sources:** [samples/main.cpp](), [samples/sample.h]()

---

## Architecture Overview

The sample application uses a three-tier architecture: the application shell manages windowing and UI via GLFW and ImGui, the sample framework provides physics integration infrastructure through the `Sample` base class, and individual sample implementations demonstrate specific features.

Title: Sample Application Architecture
```mermaid
graph TB
    subgraph ApplicationShell["Application Shell (main.cpp)"]
        MainLoop["Main Loop<br/>glfwPollEvents()<br/>ImGui Frame"]
        GLFWWindow["GLFW Window<br/>OpenGL 3.3 Context"]
        ImGuiUI["ImGui UI Layer<br/>Controls & Sample List"]
        InputHandler["Input Handler<br/>Keyboard/Mouse Callbacks"]
    end
    
    subgraph SampleFramework["Sample Framework"]
        SampleContext["SampleContext (sample.h)<br/>Global Settings<br/>Camera & UI State"]
        SampleBase["Sample (sample.h)<br/>Virtual Interface<br/>Step/DrawControls/Input"]
        DrawSystem["Draw System (draw.h)<br/>OpenGL Backend<br/>b2DebugDraw"]
    end
    
    subgraph ConcreteSamples["Concrete Sample Implementations"]
        JointSamples["Joint Samples<br/>Revolute/Prismatic/etc"]
        CollisionSamples["Collision Samples<br/>RayCast/ShapeCast"]
        BenchmarkSamples["Benchmark Samples<br/>Performance Tests"]
        OtherSamples["30+ Total Samples<br/>Various Features"]
    end
    
    subgraph Box2DEngine["Box2D Physics Engine"]
        WorldAPI["b2WorldId<br/>Physics Simulation"]
        DebugDrawAPI["b2DebugDraw<br/>Visualization Interface"]
    end
    
    MainLoop --> GLFWWindow
    MainLoop --> ImGuiUI
    MainLoop --> InputHandler
    MainLoop --> SampleBase
    
    InputHandler --> SampleContext
    SampleContext --> SampleBase
    
    SampleBase --> JointSamples
    SampleBase --> CollisionSamples
    SampleBase --> BenchmarkSamples
    SampleBase --> OtherSamples
    
    SampleBase --> WorldAPI
    DrawSystem --> DebugDrawAPI
    
    ImGuiUI --> SampleContext
```

**Sources:** [samples/main.cpp:55-543](), [samples/sample.h:15-146]()

---

## Application Entry Point

The `main()` function in [samples/main.cpp:545-771]() serves as the application entry point. It performs the following initialization sequence:

| Initialization Step | Code Location | Purpose |
|---------------------|---------------|---------|
| Memory hooks | [samples/main.cpp:635-636]() | Custom allocator for Box2D via `b2SetAllocator` |
| Context loading | [samples/main.cpp:642]() | Load persisted settings from `settings.ini` |
| Sample sorting | [samples/main.cpp:645]() | Alphabetize sample list by category and name |
| GLFW initialization | [samples/main.cpp:571-621]() | Create window and OpenGL context |
| ImGui setup | [samples/main.cpp:646]() | Initialize UI system |
| Initial sample | [samples/main.cpp:649-650]() | Create first sample instance via `g_sampleEntries` |

The main loop [samples/main.cpp:656-754]() runs at 60Hz and executes the following steps each frame:

Title: Main Loop Execution Flow
```mermaid
flowchart TD
    Start["Frame Start<br/>glfwGetTime()"] --> Input["Process Input<br/>Z/X for zoom<br/>glfwPollEvents()"]
    Input --> ImGuiSetup["ImGui Frame Setup<br/>ImGui_ImplOpenGL3_NewFrame()"]
    ImGuiSetup --> SampleCheck{"s_context.sample<br/>Exists?"}
    SampleCheck -->|No| CreateSample["Create Sample<br/>g_sampleEntries[i].createFcn()"]
    SampleCheck -->|Yes| ResetText
    CreateSample --> ResetText["Sample::ResetText()"]
    ResetText --> StepSample["Sample::Step()<br/>Physics Simulation"]
    StepSample --> DrawHUD["Sample::DrawHud()<br/>Stats Display"]
    DrawHUD --> UpdateUI["DrawUI()<br/>Controls & Sample List"]
    UpdateUI --> Render["ImGui::Render()<br/>ImGui_ImplOpenGL3_RenderDrawData()"]
    Render --> Swap["glfwSwapBuffers()<br/>Present Frame"]
    Swap --> SampleChange{"s_context.restart?"}
    SampleChange -->|Yes| DeleteOld["delete s_context.sample<br/>Create new sample"]
    SampleChange -->|No| End
    DeleteOld --> End["Frame End"]
```

**Sources:** [samples/main.cpp:656-754](), [samples/sample.cpp:60-73]()

---

## Sample Framework Components

### SampleContext Structure

The `SampleContext` structure [samples/sample.h:15-76]() holds global state shared across all samples, including window handles, simulation parameters, and UI visibility flags. It also manages persistence of settings like the currently selected sample, debug draw options, and replay keyframe policies through `SampleContext::Save()` [samples/sample.cpp:59-72]() and `SampleContext::Load()` [samples/sample.cpp:147-224]().

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `window` | `GLFWwindow*` | Window handle for input and context [samples/sample.h:20]() |
| `camera` | `Camera` | View transformation (pan/zoom) [samples/sample.h:21]() |
| `draw` | `Draw*` | OpenGL rendering backend [samples/sample.h:22]() |
| `hertz` | `float` | Simulation frequency (default 60Hz) [samples/sample.h:27]() |
| `subStepCount` | `int` | Substeps per frame (default 4) [samples/sample.h:29]() |
| `workerCount` | `int` | Physics solver threads [samples/sample.h:30]() |
| `debugDraw` | `b2DebugDraw` | Debug visualization function pointers [samples/sample.h:25]() |
| `sampleIndex` | `int` | Index of the currently selected sample, persisted [samples/sample.h:69]() |
| `replayKeyframeBudgetMB` | `int` | Maximum memory for replay keyframes, persisted [samples/sample.h:74]() |

**Sources:** [samples/sample.h:15-76](), [samples/sample.cpp:148-164](), [samples/sample.cpp:59-72](), [samples/sample.cpp:147-224]()

### Sample Base Class

The `Sample` class [samples/sample.h:78-180]() provides the interface that all demonstrations implement. It manages the `b2WorldId` and provides hooks for input and UI.

**Virtual Methods:**

- **`Step()`** - Called each frame to advance simulation and render [samples/sample.h:95]()
- **`DrawControls()`** - Optional ImGui controls specific to the sample [samples/sample.h:97]()
- **`Keyboard(int)`** - Handle sample-specific keyboard input [samples/sample.h:122]()
- **`MouseDown/MouseUp/MouseMove`** - Handle mouse interaction [samples/sample.h:129-131]()
- **`HasSolverControls()`** - Indicates if the sample uses solver controls [samples/sample.h:103]()
- **`HasProfile()`** - Indicates if the sample has a profile to display [samples/sample.h:109]()
- **`InfoPanelWidthEm()`** - Returns the width of the info panel in font units [samples/sample.h:115]()
- **`DrawMetricsTab()`** - Allows samples to add extra tabs to the metrics window [samples/sample.h:120]()
- **`FocusHome()`** - Resets the camera to the sample's default view [samples/sample.h:127]()

**Sources:** [samples/sample.h:78-180](), [samples/sample.cpp:705-757]()

### Sample Registration System

Samples register themselves using a global array `g_sampleEntries` [samples/sample.h:206]() and registration functions like `RegisterSample` [samples/sample.h:183](), `RegisterSampleWithCapacity` [samples/sample.h:184](), and `RegisterReplay` [samples/sample.h:185](). The `SelectSample` function [samples/sample.h:186]() is used to switch between demonstrations. The `CompareSamples` function [samples/main.cpp:106-117]() and `SortSamples` function [samples/main.cpp:120-136]() ensure samples are sorted alphabetically by category and name.

Title: Sample Registration and Selection
```mermaid
graph LR
    subgraph Registration["Registration (sample.h)"]
        Entry["SampleEntry struct<br/>category, name, createFcn"]
        GlobalArray["g_sampleEntries[MAX_SAMPLES]"]
        RegisterFcn["RegisterSample()<br/>RegisterSampleWithCapacity()<br/>RegisterReplay()"]
    end
    
    subgraph Selection["Selection (sample.cpp)"]
        SelectSample["SelectSample()<br/>Updates s_context.sampleIndex"]
        Load["SampleContext::Load()<br/>Restores persisted index"]
        SortSamples["SortSamples()<br/>Alphabetizes g_sampleEntries"]
    end
    
    Entry --> GlobalArray
    RegisterFcn --> GlobalArray
    GlobalArray --> SelectSample
    Load --> SelectSample
    SortSamples --> GlobalArray
```

**Sources:** [samples/sample.h:151-163](), [samples/sample.cpp:148-240](), [samples/sample.h:183-186](), [samples/sample.h:206](), [samples/main.cpp:106-117](), [samples/main.cpp:120-136]()

---

## Integration with Box2D

Samples create and manage their own physics worlds. The base class constructor typically calls `CreateWorld()` [samples/sample.h:86](), which initializes a `b2WorldId` with settings from the `SampleContext`.

**Stepping Pattern:**
The `Sample::Step()` method [samples/sample_benchmark.cpp:2090-2157]() advances the simulation:
1. **Advance simulation**: Calls `b2World_Step(m_worldId, timeStep, subStepCount)` [samples/sample_benchmark.cpp:2119]().
2. **Debug visualization**: Calls `b2World_Draw(m_worldId, &m_context->debugDraw)` [samples/sample_benchmark.cpp:2149](). The `b2DebugDraw` structure is populated with function pointers in `SampleContext::Load()` [samples/sample.cpp:150-162]() to bridge Box2D's drawing requests to the sample's OpenGL rendering backend.
3. **Event handling**: Retrieves and processes events like `b2World_GetSensorEvents` or `b2World_GetContactEvents`.

**Sources:** [samples/sample_benchmark.cpp:2090-2157](), [samples/sample.h:86](), [samples/sample.cpp:150-162]()

---

## User Interface and Controls

### ImGui Layout
The UI is organized into a sidebar containing:
- **Simulation Controls**: Hertz, sub-steps, and multi-threading worker count [samples/main.cpp:409-428]().
- **Debug Draw Options**: Toggles for shapes, joints, AABBs, and contact information [samples/main.cpp:430-466]().
- **Sample List**: A tree-based list for selecting demonstrations [samples/main.cpp:513-539]().
The UI style is customized in `ApplyUIStyle()` [samples/main.cpp:138-214]() to provide a consistent look and feel.

### Keyboard and Mouse Controls
- **`P`**: Pause simulation [samples/main.cpp:276]().
- **`R`**: Restart current sample [samples/main.cpp:267]().
- **`O`**: Single step simulation [samples/main.cpp:272]().
- **Mouse Drag**: Left-click to interact with bodies via `m_mouseJointId` [samples/sample.cpp:886-932]().
- **`M`**: Toggles metrics panel visibility (`showMetrics`) [samples/sample.h:43]()
- **`I`**: Toggles profile panel visibility (`showProfile`) [samples/sample.h:46]()
- **`?`**: Toggles controls help window visibility (`showControls`) [samples/sample.h:49]()
- **`Esc`**: Closes controls help window [samples/sample.h:49]()
- **`Ctrl+O`**: Sets `openSamplePicker` to true, consumed by `UpdateSampleUI` to open the fuzzy sample picker [samples/sample.h:55]()

**Sources:** [samples/main.cpp:194-308](), [samples/sample.cpp:886-932](), [samples/main.cpp:138-214](), [samples/sample.h:43](), [samples/sample.h:46](), [samples/sample.h:49](), [samples/sample.h:55]()

---

## Performance Monitoring

The framework includes a sophisticated profiling system using `b2Profile` [samples/sample.h:173](). It tracks:
- **Step Time**: Total time spent in `b2World_Step`.
- **Solver Time**: Time spent in the constraint solver.
- **Broad-phase/Narrow-phase**: Collision detection overhead.

These metrics are displayed in the "Diagnostics" panel, which can be toggled with the **`M`** key [samples/sample.h:43](). The `Sample::DrawProfile()` method [samples/sample.cpp:549-696]() is responsible for rendering the profile data, including flame strips. For details on the profiling UI and flame strips, see [Sample Framework](#9.1).

**Sources:** [samples/sample.h:173-177](), [samples/sample.cpp:549-696](), [samples/sample.h:43]()

---

