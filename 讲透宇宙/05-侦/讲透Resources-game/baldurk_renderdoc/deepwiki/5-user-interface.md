<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.h](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.h)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.cpp](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.cpp)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.h](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.h)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerWrapper.cpp](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerWrapper.cpp)
- [qrenderdoc/Code/CaptureContext.cpp](qrenderdoc/Code/CaptureContext.cpp)
- [qrenderdoc/Code/CaptureContext.h](qrenderdoc/Code/CaptureContext.h)
- [qrenderdoc/Code/Interface/Extensions.h](qrenderdoc/Code/Interface/Extensions.h)
- [qrenderdoc/Code/Interface/PersistantConfig.cpp](qrenderdoc/Code/Interface/PersistantConfig.cpp)
- [qrenderdoc/Code/Interface/PersistantConfig.h](qrenderdoc/Code/Interface/PersistantConfig.h)
- [qrenderdoc/Code/Interface/QRDInterface.h](qrenderdoc/Code/Interface/QRDInterface.h)
- [qrenderdoc/Code/Interface/ShaderProcessingTool.cpp](qrenderdoc/Code/Interface/ShaderProcessingTool.cpp)
- [qrenderdoc/Code/MiniQtHelper.cpp](qrenderdoc/Code/MiniQtHelper.cpp)
- [qrenderdoc/Code/MiniQtHelper.h](qrenderdoc/Code/MiniQtHelper.h)
- [qrenderdoc/Code/pyrenderdoc/interface_check.h](qrenderdoc/Code/pyrenderdoc/interface_check.h)
- [qrenderdoc/Styles/RDStyle/RDStyle.cpp](qrenderdoc/Styles/RDStyle/RDStyle.cpp)
- [qrenderdoc/Styles/RDStyle/RDStyle.h](qrenderdoc/Styles/RDStyle/RDStyle.h)
- [qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.cpp](qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.cpp)
- [qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.h](qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.h)
- [qrenderdoc/Widgets/CustomPaintWidget.cpp](qrenderdoc/Widgets/CustomPaintWidget.cpp)
- [qrenderdoc/Widgets/CustomPaintWidget.h](qrenderdoc/Widgets/CustomPaintWidget.h)
- [qrenderdoc/Widgets/Extended/RDLabel.cpp](qrenderdoc/Widgets/Extended/RDLabel.cpp)
- [qrenderdoc/Widgets/Extended/RDLabel.h](qrenderdoc/Widgets/Extended/RDLabel.h)
- [qrenderdoc/Widgets/RangeHistogram.cpp](qrenderdoc/Widgets/RangeHistogram.cpp)
- [qrenderdoc/Widgets/ResourcePreview.cpp](qrenderdoc/Widgets/ResourcePreview.cpp)
- [qrenderdoc/Widgets/ResourcePreview.h](qrenderdoc/Widgets/ResourcePreview.h)
- [qrenderdoc/Widgets/ThumbnailStrip.cpp](qrenderdoc/Widgets/ThumbnailStrip.cpp)
- [qrenderdoc/Windows/Dialogs/SettingsDialog.cpp](qrenderdoc/Windows/Dialogs/SettingsDialog.cpp)
- [qrenderdoc/Windows/Dialogs/SettingsDialog.h](qrenderdoc/Windows/Dialogs/SettingsDialog.h)
- [qrenderdoc/Windows/Dialogs/SettingsDialog.ui](qrenderdoc/Windows/Dialogs/SettingsDialog.ui)
- [qrenderdoc/Windows/MainWindow.cpp](qrenderdoc/Windows/MainWindow.cpp)
- [qrenderdoc/Windows/MainWindow.h](qrenderdoc/Windows/MainWindow.h)
- [qrenderdoc/Windows/MainWindow.ui](qrenderdoc/Windows/MainWindow.ui)
- [qrenderdoc/Windows/PythonShell.cpp](qrenderdoc/Windows/PythonShell.cpp)

</details>



The RenderDoc User Interface (UI) is a Qt-based system that provides tools for visualizing, analyzing, and debugging graphics captures. The UI is organized around a modular, dockable window system, with each tool window specialized for a particular aspect of graphics inspection.

For details on the remote replay system, see page [4.2]. For the overall architecture, see [1.1].

## UI System Architecture

The UI is implemented in C++ using Qt, with the `CaptureContext` class acting as the central coordinator between UI components and the core replay system. The main window (`MainWindow`) manages the application lifecycle, global actions, and the docking system for tool windows via the `ToolWindowManager`.

### UI System and Code Entity Mapping

**Diagram: High-Level UI System and Code Entities**

```mermaid
graph TD
    "User" --> "MainWindow[qrenderdoc/Windows/MainWindow.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]"
    "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]" --> "ReplayManager[qrenderdoc/Code/ReplayManager.h]"
    "ReplayManager[qrenderdoc/Code/ReplayManager.h]" --> "IReplayController"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "TextureViewer[qrenderdoc/Windows/TextureViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "BufferViewer[qrenderdoc/Windows/BufferViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "ShaderViewer[qrenderdoc/Windows/ShaderViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "PipelineStateViewer[qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "PythonShell[qrenderdoc/Windows/PythonShell.cpp]"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" -.-> "DockableWindows"
```

Sources:
- [qrenderdoc/Code/CaptureContext.cpp:71-102]()
- [qrenderdoc/Windows/MainWindow.cpp:112-173]()
- [qrenderdoc/Code/CaptureContext.h:61-163]()
- [qrenderdoc/Windows/PythonShell.cpp:25-35]()

## Main UI Components

### MainWindow and Capture Context

The `MainWindow` class ([qrenderdoc/Windows/MainWindow.cpp:112-113]()) is the entry point and main container for the application. It manages the menu bar, status bar, and the docking area for tool windows. The `CaptureContext` class ([qrenderdoc/Code/CaptureContext.cpp:71]()) acts as the central model, implementing `ICaptureContext` to provide access to capture data, configuration ([qrenderdoc/Code/Interface/PersistantConfig.h:232-239]()), and mediating between UI and replay systems.

For details, see [Main Window and Capture Context](#5.1).

**Diagram: MainWindow and Docking Structure**

```mermaid
graph TD
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "MenuBar"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "StatusBar"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "TextureViewer"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "BufferViewer"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "ShaderViewer"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "PipelineStateViewer"
    "StatusBar" --> "contextChooser[qrenderdoc/Windows/MainWindow.cpp:178]()"
    "StatusBar" --> "ProgressBar"
```

Sources:
- [qrenderdoc/Windows/MainWindow.cpp:112-180]()
- [qrenderdoc/Code/CaptureContext.cpp:71-101]()
- [qrenderdoc/Windows/MainWindow.h:72-108]()

### Shader Viewer

The `ShaderViewer` provides facilities for viewing, editing, and debugging shaders. It supports multiple shader languages, source/disassembly views, and step-through debugging. It utilizes the `ScintillaEdit` widget for code display ([qrenderdoc/Windows/PythonShell.cpp:34]()) and integrates with `ShaderProcessingTool` ([qrenderdoc/Code/Interface/PersistantConfig.h:57]()) for compilation and disassembly.

For details, see [Shader Viewer](#5.2).

Sources:
- [qrenderdoc/Windows/ShaderViewer.cpp:1-50]()
- [qrenderdoc/Code/Interface/PersistantConfig.h:121-150]()

### Buffer and Texture Viewers

The `TextureViewer` is responsible for displaying and analyzing textures and render targets. It provides tools for pixel inspection and channel selection. The `BufferViewer` displays buffer contents in raw and structured formats and can visualize vertex buffers as 3D meshes using `BufferFormatter` ([qrenderdoc/Windows/Dialogs/SettingsDialog.cpp:149-152]()).

For details, see [Buffer and Texture Viewers](#5.3).

Sources:
- [qrenderdoc/Code/CaptureContext.h:45-46]()
- [qrenderdoc/Windows/Dialogs/SettingsDialog.cpp:192-198]()

### Pipeline State Viewer

The `PipelineStateViewer` ([qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp]()) displays the full graphics pipeline state at a selected event. It provides API-specific views for Vulkan, D3D12, D3D11, and OpenGL, mapping core state structures (e.g., `m_CurVulkanPipelineState`) to the UI ([qrenderdoc/Code/CaptureContext.cpp:82-86]()).

For details, see [Pipeline State Viewer](#5.4).

Sources:
- [qrenderdoc/Code/CaptureContext.cpp:82-86]()
- [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:1-50]()

### Pixel History View

The `PixelHistoryView` provides a detailed breakdown of all modifications to a specific pixel throughout a frame. It integrates with the core pixel history system to show which draws passed or failed various tests (depth, stencil, etc.).

For details, see [Pixel History View](#5.5).

Sources:
- [qrenderdoc/Code/CaptureContext.h:56-56]()
- [qrenderdoc/Code/CaptureContext.cpp:56-56]()

## UI Data Flow

UI interactions use Qt's signal-slot mechanism, with `CaptureContext` mediating between UI components and the replay system via the `GUIInvoke` utility to ensure thread safety when interacting with the UI thread from Python or background tasks ([qrenderdoc/Windows/PythonShell.cpp:51-60]()).

**Diagram: UI Data Flow and Code Entities**

```mermaid
sequenceDiagram
    participant "User"
    participant "UIComponent"
    participant "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]"
    participant "ReplayManager[qrenderdoc/Code/ReplayManager.h]"
    participant "IReplayController"
    "User"->>"UIComponent": User interaction
    "UIComponent"->>"CaptureContext[qrenderdoc/Code/CaptureContext.cpp]": Request data/SetEventID
    "CaptureContext[qrenderdoc/Code/CaptureContext.cpp] Barb"->>"ReplayManager[qrenderdoc/Code/ReplayManager.h]": Async Invoke
    "ReplayManager[qrenderdoc/Code/ReplayManager.h] Barb"->>"IReplayController": Query API state
    "IReplayController"-->>"ReplayManager[qrenderdoc/Code/ReplayManager.h]": Results
    "ReplayManager[qrenderdoc/Code/ReplayManager.h]"-->>"CaptureContext[qrenderdoc/Code/CaptureContext.cpp]": Callback
    "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]"->>"UIComponent": RefreshUIStatus
    "UIComponent"-->>"User": Updated display
```

Sources:
- [qrenderdoc/Code/CaptureContext.cpp:103-112]()
- [qrenderdoc/Code/CaptureContext.h:121-130]()
- [qrenderdoc/Windows/PythonShell.cpp:37-83]()

## Extension and Python System

RenderDoc features a Python-based extension system defined in `IExtensionManager` ([qrenderdoc/Code/CaptureContext.h:61]()). Extensions can register menu items ([qrenderdoc/Code/CaptureContext.h:82-87]()) and interact with the UI via `IMiniQtHelper` ([qrenderdoc/Code/CaptureContext.h:94]()). The `PythonShell` provides an interactive environment for executing scripts that control the UI and replay core ([qrenderdoc/Windows/PythonShell.cpp:85-100]()).

Sources:
- [qrenderdoc/Code/Interface/Extensions.h:34-170]()
- [qrenderdoc/Code/CaptureContext.h:76-109]()
- [qrenderdoc/Windows/PythonShell.cpp:85-150]()

## Styling and Theming

RenderDoc uses a custom styling system, `RDStyle` ([qrenderdoc/Styles/RDStyle/RDStyle.cpp]()), which provides "Light" and "Dark" color schemes ([qrenderdoc/Styles/RDStyle/RDStyle.cpp:177-192]()). It tweaks native Qt styles via `RDTweakedNativeStyle` to provide a consistent cross-platform look, especially for complex widgets like sliders and scrollbars ([qrenderdoc/Styles/RDStyle/RDStyle.cpp:38-60]()).

Sources:
- [qrenderdoc/Styles/RDStyle/RDStyle.cpp:148-200]()
- [qrenderdoc/Windows/Dialogs/SettingsDialog.cpp:52-61]()
- [qrenderdoc/Code/Interface/PersistantConfig.cpp:31-32]()

---

