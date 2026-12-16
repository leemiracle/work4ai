<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 9 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- imconfig.h
- imgui.cpp
- imgui.h
- imgui_internal.h

</details>



This document covers advanced features and optimization techniques for experienced Dear ImGui users who need to push the library's performance limits, implement custom rendering, or leverage internal APIs. These topics assume familiarity with basic Dear ImGui usage and immediate mode GUI concepts.

Related pages: [Integration Examples](#5), [Configuration and Customization](#6), [Backend System](#3), [Font System](#4).

## Multi-Context Support

Dear ImGui allows the creation and management of multiple independent contexts. Each `ImGuiContext` instance holds its own complete state, including window data, input state, font atlas, and style settings. This is useful for scenarios where you need to render multiple independent ImGui UIs within the same application, perhaps for different viewports or separate tools.

Using multiple contexts requires careful management of context switching to ensure that API calls operate on the intended UI state.

For details, see [Multi-Context Support](#9.1).

Sources: [imgui.cpp:67-68](), [imgui.h:48]()

## Texture Management

The `ImTextureData` system, introduced in v1.92+, provides a robust mechanism for backends to manage GPU textures dynamically. This system is crucial for features like dynamic font sizing and allows for efficient uploading, updating, and destruction of textures on the GPU. It bridges the gap between Dear ImGui's CPU-side pixel data and the graphics API's texture objects.

Backends that support `ImGuiBackendFlags_RendererHasTextures` are expected to implement handlers for `ImTextureData` lifecycle events, ensuring that textures are created, updated, and destroyed on the GPU as needed. This system also facilitates the integration of custom textures into the font atlas.

For details, see [Texture Management](#9.2).

Sources: [imgui.h:35](), [imgui.h:53]()

## Custom Draw Commands

Dear ImGui's rendering is driven by `ImDrawList` and `ImDrawData`, which contain a sequence of `ImDrawCmd` objects. While Dear ImGui provides a rich set of drawing primitives, advanced users can insert custom draw commands into this sequence. This allows for highly specialized rendering, such as integrating custom shaders, drawing complex geometry not directly supported by ImGui's primitives, or performing post-processing effects.

Custom draw commands are typically implemented using `ImDrawList::AddCallback()`, which allows you to inject arbitrary rendering code that will be executed by your backend at a specific point in the draw stream. This provides a powerful way to extend Dear ImGui's rendering capabilities without modifying its core.

For details, see [Custom Draw Commands](#9.3).

Sources: [imgui.h:52]()

## Performance Optimization

Dear ImGui is designed for efficiency, but complex UIs or demanding applications can always benefit from optimization. This section covers techniques to minimize CPU and GPU overhead, including efficient memory management, leveraging built-in culling mechanisms, and understanding the frame execution pipeline.

Optimizations range from controlling memory allocations and pre-sizing buffers to utilizing `ImGuiListClipper` for large lists and minimizing draw calls. Understanding how Dear ImGui processes frames and renders items is key to identifying and addressing performance bottlenecks.

For details, see [Performance Optimization](#9.4).

Sources: [imgui.cpp:115-122]()

## Debugging Tools and Introspection

Dear ImGui provides built-in debugging tools for diagnosing issues, analyzing performance, and understanding internal state. These tools are essential for complex applications and custom backend development.

**Debug Windows Overview**

```mermaid
graph TB
    subgraph "Debug Window Functions"
        ShowMetricsWindow["ImGui::ShowMetricsWindow()<br/>Primary debug interface"]
        ShowDebugLogWindow["ImGui::ShowDebugLogWindow()<br/>Event logging"]
        ShowIDStackToolWindow["ImGui::ShowIDStackToolWindow()<br/>ID debugging"]
        ShowStyleEditor["ImGui::ShowStyleEditor()<br/>Style customization"]
        ShowAboutWindow["ImGui::ShowAboutWindow()<br/>Version info"]
    end
    
    subgraph "Metrics Window Sections"
        WindowsSection["Windows<br/>Active/focus state, flags"]
        DrawDataSection["Draw Data<br/>Vertices, indices, commands"]
        FontsSection["Fonts<br/>Atlas, glyphs, sizes"]
        TablesSection["Tables<br/>Columns, sorting, settings"]
        InputRoutingSection["Input Routing<br/>Shortcut owners"]
        SettingsSection["Settings<br/>.ini persistence"]
    end
    
    subgraph "Debug Log Categories"
        EventActiveId["EventActiveId<br/>Widget activation"]
        EventFocus["EventFocus<br/>Focus changes"]
        EventPopup["EventPopup<br/>Popup lifecycle"]
        EventNav["EventNav<br/>Keyboard navigation"]
        EventIO["EventIO<br/>Input events"]
        EventSelection["EventSelection<br/>Multi-select"]
        EventFont["EventFont<br/>Font loading"]
    end
    
    subgraph "Tools and Utilities"
        ItemPicker["Item Picker<br/>Click to inspect"]
        BreakOnID["Break on ID<br/>Debugger integration"]
        FlashID["Flash ID<br/>Visual highlight"]
        HoverInfo["Hover tooltips<br/>Detailed state"]
    end
    
    ShowMetricsWindow --> WindowsSection
    ShowMetricsWindow --> DrawDataSection
    ShowMetricsWindow --> FontsSection
    ShowMetricsWindow --> TablesSection
    ShowMetricsWindow --> ItemPicker
    
    ShowDebugLogWindow --> EventActiveId
    ShowDebugLogWindow --> EventFocus
    ShowDebugLogWindow --> EventPopup
    ShowDebugLogWindow --> EventNav
    ShowDebugLogWindow --> EventIO
    
    ItemPicker --> BreakOnID
    ItemPicker --> FlashID
    WindowsSection --> HoverInfo
```

**ShowMetricsWindow() - Primary Debug Interface**

Access comprehensive system information:
```cpp
ImGui::ShowMetricsWindow();  // Call once per frame
```

Key sections:
- **Dear ImGui**: Version, frame time, IO metrics, memory allocator info
- **Windows**: Lists all windows with properties (size, position, flags, scroll, active/focused state)
- **DrawLists**: Analyzes draw data (vertex/index count, draw calls, textures)
- **Fonts**: Shows font atlas, loaded fonts, glyph coverage, texture preview
- **Tables**: Inspects active tables with column configuration and state
- **Input Routing**: Displays shortcut ownership and input routing state
- **Settings**: Shows .ini persistence data

Metrics can be queried programmatically:
```cpp
ImGuiIO& io = ImGui::GetIO();
int active_windows = io.MetricsActiveWindows;  // Number of active windows
int render_windows = io.MetricsRenderWindows;  // Number of windows rendered
int render_vertices = io.MetricsRenderVertices;  // Total vertices this frame
int render_indices = io.MetricsRenderIndices;  // Total indices this frame
```

**ShowDebugLogWindow() - Event Logging**

Enable selective event logging for debugging:
```cpp
ImGui::ShowDebugLogWindow();
```

Configure categories via the UI or programmatically:
```cpp
ImGuiContext& g = *ImGui::GetCurrentContext();
g.DebugLogFlags |= ImGuiDebugLogFlags_EventActiveId;  // Log activation changes
g.DebugLogFlags |= ImGuiDebugLogFlags_EventFocus;     // Log focus changes
g.DebugLogFlags |= ImGuiDebugLogFlags_EventNav;       // Log navigation
g.DebugLogFlags |= ImGuiDebugLogFlags_EventIO;        // Log input events
g.DebugLogFlags |= ImGuiDebugLogFlags_EventSelection; // Log multi-select
```

The debug log can output to the debugger on Windows (useful when ImGui window is not visible).

**ShowIDStackToolWindow() - Widget ID Debugging**

Identify which widget has a specific ID or diagnose ID conflicts:
```cpp
ImGui::ShowIDStackToolWindow();
```

Use the "Item Picker" tool:
1. Click the target icon
2. Click any widget in your application
3. The tool shows the ID stack and source location

**Item Picker Tool**

The most useful debugging feature. Activate via Metrics window or keyboard:
```cpp
// Enable item picker programmatically
ImGuiContext& g = *ImGui::GetCurrentContext();
ImGui::DebugStartItemPicker();  // Or press Ctrl+Pause in Metrics window
```

When active, click any widget to:
- See its ID, ID stack, source location
- Set a debugger breakpoint on the widget's code
- Flash the widget visually for identification

To integrate with debugger breakpoints, define `IM_DEBUG_BREAK()` appropriately for your platform.

**Breaking on Specific Widgets**

Set a watch on a specific widget ID:
```cpp
// In Metrics window, enter widget ID in "Break on ID" field
// Or programmatically:
ImGuiContext& g = *ImGui::GetCurrentContext();
g.DebugBreakInWindow = window_id;  // Break when this window is processed
```

**Analyzing Draw Data**

Examine rendering efficiency in the DrawLists section:
- Vertex/index buffer sizes
- Number of draw commands (`ImDrawCmd` count)
- Texture changes (each texture change = new draw call)
- Clipping rectangles

Minimize draw calls by:
- Reducing texture changes
- Using `ChannelsSplit()` for out-of-order rendering
- Packing custom textures into the font atlas

**Font System Inspection**

The Fonts section shows:
- Atlas texture dimensions and format
- Texture preview with zoom
- List of loaded fonts with sizes
- Glyph coverage and ranges
- Per-font statistics (glyph count, fallback data)

In v1.92+, use "Input Glyphs Overlap Detection Tool" to find duplicate glyphs across merged fonts.

**Table Debugging**

For `BeginTable()` users, the Tables section displays:
- Column configuration (width, flags, stretch weight)
- Current sort specifications
- Display order vs declaration order
- Clipping rectangles per column
- Settings persistence state

**Custom Debug Visualization**

Add custom debug info using the internal `DebugTextEncoding()` function or by querying context state:
```cpp
#include "imgui_internal.h"

ImGuiContext& g = *ImGui::GetCurrentContext();
ImGui::Text("Active ID: 0x%08X", g.ActiveId);
ImGui::Text("Hovered ID: 0x%08X", g.HoveredId);
ImGui::Text("Focused Window: %s", g.NavWindow ? g.NavWindow->Name : "NULL");
```

**Enabling Debug Features**

Some debug features are only available with specific defines:
- `IMGUI_DEBUG_PARANOID` - Enable aggressive assertions for development
- `IM_DEBUG_BREAK()` - Customize debugger break behavior
- Define in imconfig.h or build system

Sources: [imgui.cpp:99-101](), [imgui.cpp:12500-13500](), [imgui.cpp:13600-13800](), [imgui_internal.h:243-252](), [imgui_demo.cpp:9700-9800]()

## Multi-Viewport and Docking (Docking Branch Only)

**Note:** Multi-viewport and docking features are only available in the `docking` branch, not in `master`. The docking branch is stable, maintained in parallel with master, and used by many production applications.

### Multi-Viewport System

Multi-viewport allows Dear ImGui windows to be undocked into separate OS windows, essential for multi-monitor workflows and professional tools.

**Viewport Architecture**

```mermaid
graph TB
    subgraph "Core Structures"
        ImGuiViewport["ImGuiViewport<br/>ID Flags Pos Size WorkPos WorkSize<br/>DpiScale DrawData PlatformHandle"]
        MainViewport["GetMainViewport()<br/>Primary application window"]
        SecondaryViewports["Secondary viewports<br/>Created when windows undocked"]
    end
    
    subgraph "ImGuiPlatformIO Platform Handlers"
        Platform_CreateWindow["Platform_CreateWindow"]
        Platform_DestroyWindow["Platform_DestroyWindow"]
        Platform_ShowWindow["Platform_ShowWindow"]
        Platform_SetWindowPos["Platform_SetWindowPos"]
        Platform_SetWindowSize["Platform_SetWindowSize"]
        Platform_SetWindowFocus["Platform_SetWindowFocus"]
        Platform_SetWindowTitle["Platform_SetWindowTitle"]
        Platform_SetWindowAlpha["Platform_SetWindowAlpha"]
        Platform_GetWindowDpiScale["Platform_GetWindowDpiScale"]
        Platform_UpdateWindow["Platform_UpdateWindow"]
    end
    
    subgraph "ImGuiPlatformIO Renderer Handlers"
        Renderer_CreateWindow["Renderer_CreateWindow"]
        Renderer_DestroyWindow["Renderer_DestroyWindow"]
        Renderer_SetWindowSize["Renderer_SetWindowSize"]
        Renderer_RenderWindow["Renderer_RenderWindow"]
        Renderer_SwapBuffers["Renderer_SwapBuffers"]
    end
    
    ImGuiViewport --> MainViewport
    ImGuiViewport --> SecondaryViewports
    
    SecondaryViewports --> Platform_CreateWindow
    SecondaryViewports --> Platform_DestroyWindow
    SecondaryViewports --> Platform_ShowWindow
    SecondaryViewports --> Platform_SetWindowPos
    SecondaryViewports --> Platform_SetWindowSize
    
    SecondaryViewports --> Renderer_CreateWindow
    SecondaryViewports --> Renderer_RenderWindow
    SecondaryViewports --> Renderer_SwapBuffers
```

**Enabling Multi-Viewports**

Both the application and backends must opt-in:

```cpp
ImGuiIO& io = ImGui::GetIO();
io.ConfigFlags |= ImGuiConfigFlags_ViewportsEnable;  // Enable in docking branch
io.ConfigFlags |= ImGuiConfigFlags_DockingEnable;    // Usually enabled together

// Backend must set these flags during initialization
io.BackendFlags |= ImGuiBackendFlags_PlatformHasViewports;  // Platform backend supports viewports
io.BackendFlags |= ImGuiBackendFlags_RendererHasViewports;  // Renderer backend supports viewports
```

**Backend Implementation Requirements**

Platform backends must populate `ImGuiPlatformIO` function pointers:
- `Platform_CreateWindow()` - Create OS window for viewport
- `Platform_DestroyWindow()` - Destroy OS window
- `Platform_ShowWindow()` - Show/hide window
- `Platform_SetWindowPos()`, `Platform_GetWindowPos()` - Window positioning
- `Platform_SetWindowSize()`, `Platform_GetWindowSize()` - Window sizing
- `Platform_SetWindowFocus()`, `Platform_GetWindowFocus()` - Focus management
- `Platform_SetWindowTitle()` - Title bar text
- `Platform_GetWindowDpiScale()` - Per-monitor DPI (optional, defaults to 1.0f)

Renderer backends must handle:
- `Renderer_CreateWindow()` - Create graphics context for viewport
- `Renderer_DestroyWindow()` - Destroy graphics context
- `Renderer_SetWindowSize()` - Resize render targets
- `Renderer_RenderWindow()` - Render viewport's `DrawData`
- `Renderer_SwapBuffers()` - Present rendered frame

**ImGuiViewport Members**

Key fields of `ImGuiViewport`:
- `ID` (ImGuiID) - Unique identifier
- `Flags` (ImGuiViewportFlags) - Configuration flags
- `Pos`, `Size` (ImVec2) - Window position and size
- `WorkPos`, `WorkSize` (ImVec2) - Available area excluding title bar, menu bar
- `DpiScale` (float) - Per-monitor DPI scaling
- `DrawData` (ImDrawData*) - Rendering commands for this viewport
- `PlatformHandle` (void*) - OS window handle
- `PlatformHandleRaw` (void*) - Additional platform handle (e.g., HWND on Win32)
- `RendererUserData` (void*) - Renderer-specific data

**Accessing Viewports**

```cpp
ImGuiViewport* main_vp = ImGui::GetMainViewport();
ImGuiViewport* window_vp = ImGui::GetWindowViewport();

// Query viewport properties
ImVec2 pos = main_vp->Pos;
ImVec2 work_size = main_vp->WorkSize;  // Excludes OS decorations
float dpi = main_vp->DpiScale;
```

**Rendering Multi-Viewport Frame**

```cpp
// After ImGui::Render()
ImGui::UpdatePlatformWindows();  // Create/update platform windows
ImGui::RenderPlatformWindowsDefault();  // Render secondary viewports

// Or manually render per viewport:
ImGuiPlatformIO& platform_io = ImGui::GetPlatformIO();
for (int i = 1; i < platform_io.Viewports.Size; i++) {
    ImGuiViewport* viewport = platform_io.Viewports[i];
    if (viewport->Flags & ImGuiViewportFlags_Minimized)
        continue;
    platform_io.Renderer_RenderWindow(viewport, NULL);
    platform_io.Platform_RenderWindow(viewport, NULL);
    platform_io.Renderer_SwapBuffers(viewport, NULL);
}
```

Sources: [imgui.h:3400-3480]() (docking branch), [imgui.cpp:11500-12000]() (docking branch), [backends/imgui_impl_glfw.cpp:450-550]() (example implementation)

## Using Internal APIs

The internal API (`imgui_internal.h`) exposes implementation details for custom widget development, deep integration, and accessing low-level state. Use with caution as these APIs are not guaranteed stable across versions.

**Accessing ImGuiContext**

```mermaid
graph TB
    subgraph "Context Access"
        GImGui["GImGui<br/>Global ImGuiContext* pointer"]
        GetCurrentContext["ImGui::GetCurrentContext()<br/>Returns ImGuiContext*"]
        CreateContext["ImGui::CreateContext()<br/>Returns new ImGuiContext*"]
        SetCurrentContext["ImGui::SetCurrentContext(ctx)"]
    end
    
    subgraph "Core Context State"
        IO["g.IO<br/>ImGuiIO"]
        Style["g.Style<br/>ImGuiStyle"]
        DrawData["g.DrawData<br/>ImDrawData"]
        Font["g.Font<br/>Current ImFont*"]
        FontSize["g.FontSize<br/>Current size"]
        FrameCount["g.FrameCount<br/>Frame counter"]
        Time["g.Time<br/>Accumulated time"]
    end
    
    subgraph "Window Management"
        Windows["g.Windows<br/>ImVector<ImGuiWindow*>"]
        WindowsById["g.WindowsById<br/>ImGuiStorage"]
        CurrentWindow["g.CurrentWindow<br/>ImGuiWindow*"]
        NavWindow["g.NavWindow<br/>Keyboard focused"]
        HoveredWindow["g.HoveredWindow<br/>Mouse hover"]
        MovingWindow["g.MovingWindow<br/>Being dragged"]
    end
    
    subgraph "Widget Interaction State"
        ActiveId["g.ActiveId<br/>ImGuiID of active widget"]
        ActiveIdWindow["g.ActiveIdWindow<br/>ImGuiWindow*"]
        HoveredId["g.HoveredId<br/>ImGuiID under mouse"]
        HoveredIdTimer["g.HoveredIdTimer<br/>Hover duration"]
        LastItemData["g.LastItemData<br/>ImGuiLastItemData"]
        NextItemData["g.NextItemData<br/>ImGuiNextItemData"]
    end
    
    subgraph "Navigation State"
        NavId["g.NavId<br/>ImGuiID keyboard target"]
        NavLayer["g.NavLayer<br/>ImGuiNavLayer"]
        NavInputSource["g.NavInputSource<br/>ImGuiInputSource"]
        NavActivateId["g.NavActivateId<br/>Activated this frame"]
    end
    
    GImGui --> GetCurrentContext
    GetCurrentContext --> IO
    GetCurrentContext --> Style
    GetCurrentContext --> DrawData
    GetCurrentContext --> Font
    
    GetCurrentContext --> Windows
    GetCurrentContext --> CurrentWindow
    GetCurrentContext --> NavWindow
    GetCurrentContext --> HoveredWindow
    
    GetCurrentContext --> ActiveId
    GetCurrentContext --> HoveredId
    GetCurrentContext --> LastItemData
    GetCurrentContext --> NextItemData
    
    GetCurrentContext --> NavId
    GetCurrentContext --> NavLayer
```

**Context Access Pattern**

```cpp
#include "imgui_internal.h"

ImGuiContext& g = *ImGui::GetCurrentContext();
// Or use extern GImGui directly:
// ImGuiContext& g = *GImGui;

ImGuiWindow* window = g.CurrentWindow;
ImGuiID active_id = g.ActiveId;
ImGuiLastItemData& last_item = g.LastItemData;
```

**Custom Widget Development**

Internal functions enable custom widget creation following Dear ImGui patterns:

```cpp
bool MyCustomWidget(const char* label, float* value) {
    ImGuiWindow* window = ImGui::GetCurrentWindow();
    if (window->SkipItems)
        return false;
    
    ImGuiContext& g = *GImGui;
    const ImGuiStyle& style = g.Style;
    const ImGuiID id = window->GetID(label);
    
    // 1. Calculate bounding box
    const ImVec2 label_size = ImGui::CalcTextSize(label, NULL, true);
    const ImVec2 pos = window->DC.CursorPos;
    const ImVec2 size(100.0f, g.FontSize + style.FramePadding.y * 2.0f);
    const ImRect bb(pos, pos + size);
    
    // 2. Register item with layout system
    ImGui::ItemSize(size, style.FramePadding.y);
    if (!ImGui::ItemAdd(bb, id))
        return false;
    
    // 3. Handle interaction
    bool hovered, held;
    bool pressed = ImGui::ButtonBehavior(bb, id, &hovered, &held, 0);
    
    // 4. Render
    const ImU32 col = ImGui::GetColorU32(
        (held && hovered) ? ImGuiCol_FrameBgActive :
        hovered ? ImGuiCol_FrameBgHovered : ImGuiCol_FrameBg
    );
    ImGui::RenderFrame(bb.Min, bb.Max, col, true, style.FrameRounding);
    ImGui::RenderText(bb.Min + style.FramePadding, label);
    
    return pressed;
}
```

**Core Internal Functions**

| Function | Signature | Purpose |
|----------|-----------|---------|
| `ItemSize` | `(ImVec2 size, float text_baseline_y = -1.0f)` | Advance cursor, update content size |
| `ItemAdd` | `(ImRect bb, ImGuiID id, ImRect* nav_bb = NULL, ImGuiItemFlags extra_flags = 0)` | Register item, test clipping, handle navigation |
| `ButtonBehavior` | `(ImRect bb, ImGuiID id, bool* out_hovered, bool* out_held, ImGuiButtonFlags flags = 0)` | Mouse/keyboard interaction logic |
| `RenderFrame` | `(ImVec2 p_min, ImVec2 p_max, ImU32 fill_col, bool border = true, float rounding = 0.0f)` | Draw framed background |
| `RenderText` | `(ImVec2 pos, const char* text, const char* text_end = NULL, bool hide_text_after_hash = true)` | Render text at position |
| `RenderTextClipped` | `(ImVec2 pos_min, ImVec2 pos_max, const char* text, const char* text_end, const ImVec2* text_size_if_known, ImVec2 align = ImVec2(0,0), ImRect* clip_rect = NULL)` | Render text with clipping |
| `GetColorU32` | `(ImGuiCol idx, float alpha_mul = 1.0f)` or `(ImU32 col)` or `(ImVec4 col)` | Convert to RGBA32 |

**ImGuiLastItemData - Previous Widget State**

Query last submitted widget:

```cpp
ImGuiContext& g = *GImGui;
ImGuiLastItemData& item = g.LastItemData;

ImGuiID id = item.ID;                          // Widget ID
ImRect rect = item.Rect;                        // Bounding box
ImGuiItemStatusFlags status = item.StatusFlags; // State flags

// Flag checks
bool hovered = (status & ImGuiItemStatusFlags_HoveredRect) != 0;
bool active = (status & ImGuiItemStatusFlags_HasDeactivated) != 0;
bool focused = (status & ImGuiItemStatusFlags_FocusedByTabbing) != 0;
```

Key `ImGuiItemStatusFlags` values:
- `ImGuiItemStatusFlags_HoveredRect` - Mouse hovering bounding box
- `ImGuiItemStatusFlags_HasDisplayRect` - Has been rendered this frame
- `ImGuiItemStatusFlags_Edited` - Value changed this frame
- `ImGuiItemStatusFlags_HasDeactivated` - Was active, now inactive
- `ImGuiItemStatusFlags_FocusedByTabbing` - Focused via Tab navigation

**ImGuiWindow - Direct Window Access**

```cpp
ImGuiWindow* window = ImGui::GetCurrentWindow();

// Layout state
ImVec2 cursor_pos = window->DC.CursorPos;       // Current position
ImVec2 cursor_max = window->DC.CursorMaxPos;    // Content bounds
float indent = window->DC.Indent.x;              // Indentation level
float item_width = window->DC.ItemWidth;         // Current item width
ImRect clip_rect = window->ClipRect;             // Active clipping

// Window state
bool skip_items = window->SkipItems;             // Collapsed/clipped
bool appearing = window->Appearing;              // First frame visible
ImGuiID id = window->ID;                         // Window ID
ImVec2 size = window->Size;                      // Window size
ImVec2 scroll = window->Scroll;                  // Scroll position
```

**Input Ownership and Routing**

Query which widgets own input:

```cpp
ImGuiContext& g = *GImGui;

// Active widget
ImGuiID active_id = g.ActiveId;                  // Widget with mouse capture
ImGuiWindow* active_window = g.ActiveIdWindow;   // Window of active widget
ImGuiInputSource active_source = g.ActiveIdSource; // Mouse/Nav/Shortcut

// Hover state
ImGuiID hovered_id = g.HoveredId;                // Widget under mouse
float hovered_timer = g.HoveredIdTimer;          // Hover duration

// Navigation
ImGuiID nav_id = g.NavId;                        // Keyboard focus
ImGuiWindow* nav_window = g.NavWindow;           // Focused window
ImGuiNavLayer nav_layer = g.NavLayer;            // Main or Menu layer

// Shortcuts
ImGuiKeyChord chord = ImGuiMod_Ctrl | ImGuiKey_S;
bool pressed = ImGui::IsKeyChordPressed(chord);
ImGuiID owner = ImGui::GetKeyOwner(ImGuiKey_Space);
```

**Multi-Context Support**

Manage multiple independent Dear ImGui contexts:

```cpp
// Create separate contexts
ImGuiContext* ctx1 = ImGui::CreateContext();
ImGuiContext* ctx2 = ImGui::CreateContext();

// Use context 1
ImGui::SetCurrentContext(ctx1);
ImGui::NewFrame();
ImGui::Text("Context 1");
ImGui::Render();

// Switch to context 2
ImGui::SetCurrentContext(ctx2);
ImGui::NewFrame();
ImGui::Text("Context 2");
ImGui::Render();

// Cleanup
ImGui::DestroyContext(ctx1);
ImGui::DestroyContext(ctx2);
```

Each context maintains separate:
- Window state and layout
- Font atlas and loaded fonts
- Style and color settings
- Input state and ownership
- Settings (.ini file data)

**Best Practices**

- Call `window->SkipItems` check first in custom widgets
- Always call `ItemSize()` before `ItemAdd()`
- Check `ItemAdd()` return value before rendering
- Use `GetColorU32()` for consistent style application
- Cache context/window pointers in tight loops
- Minimize internal API surface - prefer public API
- Test across Dear ImGui versions when using internals

Sources: [imgui_internal.h:1950-2150](), [imgui_internal.h:2730-2930](), [imgui_internal.h:2350-2450](), [imgui.cpp:8800-9000](), [imgui_widgets.cpp:479-650]()

---

