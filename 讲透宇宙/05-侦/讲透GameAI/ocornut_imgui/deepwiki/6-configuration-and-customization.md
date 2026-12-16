<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 6 Configuration and Customization · fetched 2026-11-12 -->

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- imconfig.h
- imgui.cpp
- imgui.h
- imgui_internal.h

</details>



This page documents Dear ImGui's configuration and customization systems, covering how to adapt the library's behavior, appearance, and features to your application's needs. Configuration happens at two distinct levels: **compile-time** through preprocessor definitions and **runtime** through configuration structures.

- For backend-specific configuration (platform/renderer integration), see [Backend System](#3)
- For font loading and rendering configuration, see [Font System](#4)
- For build system integration, see [Build System](#7)

---

## Configuration Architecture Overview

Dear ImGui provides a layered configuration system that allows customization at different stages of integration:

```mermaid
graph TB
    subgraph "Compile-time Layer"
        imconfig["imconfig.h<br/>Preprocessor Defines"]
        userconfig["IMGUI_USER_CONFIG<br/>Custom Config File"]
        defines["Project-level<br/>#defines"]
    end
    
    subgraph "Initialization Layer"
        context["ImGui::CreateContext()"]
        io["ImGuiIO Structure"]
        style["ImGuiStyle Structure"]
        allocators["Custom Allocators"]
    end
    
    subgraph "Runtime Layer"
        configflags["io.ConfigFlags"]
        backendflags["io.BackendFlags"]
        callbacks["io Callbacks"]
        stylecolors["style.Colors[]"]
        stylevars["style Variables"]
    end
    
    imconfig --> context
    userconfig --> context
    defines --> context
    context --> io
    context --> style
    context --> allocators
    io --> configflags
    io --> backendflags
    io --> callbacks
    style --> stylecolors
    style --> stylevars
    
    configflags --> behavior["Runtime Behavior"]
    backendflags --> behavior
    callbacks --> behavior
    stylecolors --> appearance["Visual Appearance"]
    stylevars --> appearance
```

**Sources:** [imgui.cpp:1-103](), [imgui.h:47-57](), [imconfig.h:1-148]()

---

## Compile-time Configuration

Compile-time configuration allows you to enable or disable features, change internal types, and override default behaviors using preprocessor definitions. These settings are typically defined in `imconfig.h` or a user-defined configuration file. For details, see [Compile-time Configuration](#6.1).

### Configuration File Hierarchy

Dear ImGui uses a multi-level configuration system to allow flexible customization without modifying library files:

| Configuration Method | Priority | Use Case | File Modified |
|---------------------|----------|----------|---------------|
| `IMGUI_USER_CONFIG` define | Highest | Project-wide customization | Your custom file |
| `imconfig.h` (local copy) | Medium | Per-project modifications | `imconfig.h` in your tree |
| Project preprocessor defines | Varies | Build-specific options | Build system |
| Default configuration | Lowest | Standard behavior | Built-in defaults |

```mermaid
graph LR
    build["Build System<br/>-DIMGUI_USER_CONFIG"]
    userfile["my_imgui_config.h"]
    imconfig["imconfig.h"]
    imgui_h["imgui.h"]
    
    build -->|"defines path"| userfile
    userfile -->|"#include"| imgui_h
    imconfig -->|"default #include"| imgui_h
    
    imgui_h -->|"uses config"| library["Dear ImGui<br/>Compilation"]
```

**Recommended Approach:** Use `#define IMGUI_USER_CONFIG "my_imgui_config.h"` in your build system rather than modifying `imconfig.h` directly. This keeps library files pristine and facilitates updates.

**Sources:** [imgui.h:63-68](), [imconfig.h:1-14]()

### Key Compile-time Options

Compile-time options cover a wide range of settings, from assertion handling to feature flags and platform-specific integrations.

#### Assertion Handling

```cpp
// Default: uses standard assert()
#define IM_ASSERT(_EXPR)  assert(_EXPR)

// Custom assertion handler
#define IM_ASSERT(_EXPR)  MyAssert(_EXPR)

// Disable asserts (NOT recommended)
#define IM_ASSERT(_EXPR)  ((void)(_EXPR))
```

**Warning:** Dear ImGui relies heavily on assertions to catch programming errors. Disabling them is strongly discouraged during development.

**Sources:** [imconfig.h:17-21](), [imgui.h:94-97]()

#### Feature Control Flags

| Define | Effect | Use Case |
|--------|--------|----------|
| `IMGUI_DISABLE` | Disables entire library | Conditional compilation |
| `IMGUI_DISABLE_DEMO_WINDOWS` | Removes demo/style editor | Shipping builds |
| `IMGUI_DISABLE_DEBUG_TOOLS` | Removes metrics/debugger | Shipping builds |
| `IMGUI_DISABLE_OBSOLETE_FUNCTIONS` | Enforces modern API | Code modernization |
| `IMGUI_DISABLE_DEFAULT_FONT` | Removes embedded fonts (~23 KB) | Custom font workflows |
| `IMGUI_DISABLE_SSE` | Disables SSE optimizations | ARM/compatibility |

**Example workflow for shipping builds:**
```cpp
// In your release imconfig.h or build system
#define IMGUI_DISABLE_DEMO_WINDOWS
#define IMGUI_DISABLE_DEBUG_TOOLS
#define IMGUI_DISABLE_OBSOLETE_FUNCTIONS
```

**Sources:** [imconfig.h:31-53](), [imgui_internal.h:62-74]()

#### Platform Integration Options

```cpp
// Windows-specific
#define IMGUI_DISABLE_WIN32_DEFAULT_CLIPBOARD_FUNCTIONS  // Don't link user32.lib
#define IMGUI_DISABLE_WIN32_DEFAULT_IME_FUNCTIONS         // Don't link imm32.lib
#define IMGUI_DISABLE_WIN32_FUNCTIONS                     // Full Win32 isolation

// macOS-specific  
#define IMGUI_ENABLE_OSX_DEFAULT_CLIPBOARD_FUNCTIONS      // Link ApplicationServices

// Cross-platform
#define IMGUI_DISABLE_DEFAULT_SHELL_FUNCTIONS             // No ShellExecute/system()
#define IMGUI_DISABLE_DEFAULT_FORMAT_FUNCTIONS            // Custom printf replacement
#define IMGUI_DISABLE_DEFAULT_MATH_FUNCTIONS              // Custom math functions
#define IMGUI_DISABLE_FILE_FUNCTIONS                      // No file I/O at all
```

**Sources:** [imconfig.h:40-51]()

#### Type and Math Customization

```cpp
// Use 32-bit characters for full Unicode support (default is 16-bit)
#define IMGUI_USE_WCHAR32

// Use 32-bit vertex indices for large meshes (default is 16-bit)
#define ImDrawIdx unsigned int

// Define math operators for ImVec2/ImVec4
#define IMGUI_DEFINE_MATH_OPERATORS

// Integrate with your own math types
#define IM_VEC2_CLASS_EXTRA \
    constexpr ImVec2(const MyVec2& f) : x(f.x), y(f.y) {} \
    operator MyVec2() const { return MyVec2(x,y); }

#define IM_VEC4_CLASS_EXTRA \
    constexpr ImVec4(const MyVec4& f) : x(f.x), y(f.y), z(f.z), w(f.w) {} \
    operator MyVec4() const { return MyVec4(x,y,z,w); }
```

**Sources:** [imconfig.h:69-115](), [imgui.h:7](), [imgui_internal.h:115-117]()

#### Font Rasterizer Selection

```cpp
// Enable FreeType font rasterizer (requires linking FreeType)
#define IMGUI_ENABLE_FREETYPE

// Enable SVG font support with FreeType + plutosvg
#define IMGUI_ENABLE_FREETYPE_PLUTOSVG

// Enable SVG font support with FreeType + lunasvg  
#define IMGUI_ENABLE_FREETYPE_LUNASVG

// Force STB TrueType backend (normally automatic)
#define IMGUI_ENABLE_STB_TRUETYPE
```

**Note:** FreeType generally produces higher quality glyphs with better hinting, especially for small text. See [Font System](#4) for details.

**Sources:** [imconfig.h:85-101](), [imgui_internal.h:129-131]()

---

## Runtime Configuration (ImGuiIO)

The `ImGuiIO` structure is the primary interface for configuring Dear ImGui's behavior at runtime. It manages input, display properties, and various flags that control how the UI interacts with your application. For details, see [Runtime Configuration](#6.2).

### ImGuiIO Structure Overview

The `ImGuiIO` structure is the primary runtime configuration interface, accessed via `ImGui::GetIO()`:

```mermaid
graph TB
    subgraph "ImGuiIO Configuration Areas"
        config["Configuration Flags"]
        backend["Backend Capabilities"]
        input["Input Configuration"]
        callbacks["Function Callbacks"]
        display["Display Properties"]
        timing["Frame Timing"]
        misc["Miscellaneous Settings"]
    end
    
    config --> ConfigFlags["io.ConfigFlags<br/>ImGuiConfigFlags_XXX"]
    backend --> BackendFlags["io.BackendFlags<br/>ImGuiBackendFlags_XXX"]
    input --> MouseConfig["Mouse/Keyboard/Gamepad<br/>Settings"]
    callbacks --> UserCallbacks["Clipboard/IME/File<br/>Callbacks"]
    display --> DisplaySize["DisplaySize<br/>DisplayFramebufferScale"]
    timing --> DeltaTime["DeltaTime<br/>Frame timing info"]
    misc --> Fonts["io.Fonts<br/>Font atlas pointer"]
```

**Sources:** [imgui.h:2253-2561]()

### Configuration Flags (ImGuiConfigFlags)

Set via `io.ConfigFlags` to control core behavior:

| Flag | Effect | Default |
|------|--------|---------|
| `ImGuiConfigFlags_NavEnableKeyboard` | Enable keyboard navigation | Disabled |
| `ImGuiConfigFlags_NavEnableGamepad` | Enable gamepad navigation | Disabled |
| `ImGuiConfigFlags_NavEnableSetMousePos` | Instruct backend to move OS mouse cursor | Disabled |
| `ImGuiConfigFlags_NavNoCaptureKeyboard` | Don't set `io.WantCaptureKeyboard` flag | Disabled |
| `ImGuiConfigFlags_NoMouse` | Disable mouse input entirely | Disabled |
| `ImGuiConfigFlags_NoMouseCursorChange` | Don't change mouse cursor shape | Disabled |
| `ImGuiConfigFlags_NoKeyboard` | Disable keyboard input entirely | Disabled |
| `ImGuiConfigFlags_IsSRGB` | Enable sRGB-aware rendering | Disabled |
| `ImGuiConfigFlags_IsTouchScreen` | Touch input available | Disabled |

**Example initialization:**
```cpp
ImGuiIO& io = ImGui::GetIO();
io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;  // Enable keyboard controls
io.ConfigFlags |= ImGuiConfigFlags_NavEnableGamepad;   // Enable gamepad controls
```

**Sources:** [imgui.h:1849-1881]()

### Backend Flags (ImGuiBackendFlags)

Set by backend implementations to declare capabilities via `io.BackendFlags`:

| Flag | Meaning | Set By |
|------|---------|--------|
| `ImGuiBackendFlags_HasGamepad` | Backend can provide gamepad input | Platform backend |
| `ImGuiBackendFlags_HasMouseCursors` | Backend can honor `GetMouseCursor()` | Platform backend |
| `ImGuiBackendFlags_HasSetMousePos` | Backend can reposition OS mouse | Platform backend |
| `ImGuiBackendFlags_RendererHasVtxOffset` | Renderer supports `ImDrawCmd::VtxOffset` | Renderer backend |
| `ImGuiBackendFlags_RendererHasTextures` | Renderer supports texture management | Renderer backend |

**Note:** Applications should not set these flags directly; they are managed by backend implementations.

**Sources:** [imgui.h:1888-1904]()

### Behavioral Configuration Options

The `ImGuiIO` structure provides numerous `Config*` fields for fine-tuning behavior:

```mermaid
graph LR
    subgraph "Input Behavior"
        ConfigInputTrickleEventQueue["ConfigInputTrickleEventQueue<br/>Event queue timing"]
        ConfigInputTextCursorBlink["ConfigInputTextCursorBlink<br/>Cursor blinking"]
        ConfigInputTextEnterKeepActive["ConfigInputTextEnterKeepActive<br/>Keep InputText active"]
        MouseDoubleClickTime["MouseDoubleClickTime<br/>Double-click timing"]
        MouseDoubleClickMaxDist["MouseDoubleClickMaxDist<br/>Max pixel distance"]
        MouseDragThreshold["MouseDragThreshold<br/>Drag start threshold"]
    end
    
    subgraph "Window Behavior"
        ConfigWindowsResizeFromEdges["ConfigWindowsResizeFromEdges<br/>Resize from edges"]
        ConfigWindowsMoveFromTitleBarOnly["ConfigWindowsMoveFromTitleBarOnly<br/>Title bar only move"]
    end
    
    subgraph "Navigation Behavior"
        ConfigNavSwapGamepadButtons["ConfigNavSwapGamepadButtons<br/>A/B button swap"]
        ConfigNavMoveSetMousePos["ConfigNavMoveSetMousePos<br/>Mouse follows nav"]
        ConfigNavCursorVisibleAuto["ConfigNavCursorVisibleAuto<br/>Auto cursor visibility"]
        ConfigNavCursorVisibleAlways["ConfigNavCursorVisibleAlways<br/>Always show cursor"]
    end
    
    subgraph "Miscellaneous"
        ConfigMacOSXBehaviors["ConfigMacOSXBehaviors<br/>macOS shortcuts"]
        ConfigDebugIsDebuggerPresent["ConfigDebugIsDebuggerPresent<br/>Debugger detection"]
        ConfigDebugHighlightIdConflicts["ConfigDebugHighlightIdConflicts<br/>ID conflict detection"]
    end
```

**Common configuration example:**
```cpp
ImGuiIO& io = ImGui::GetIO();
io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;
io.ConfigWindowsResizeFromEdges = true;
io.ConfigWindowsMoveFromTitleBarOnly = true;
io.MouseDoubleClickTime = 0.30f;  // 300ms for double-click
io.MouseDragThreshold = 6.0f;      // 6 pixels to start drag
```

**Sources:** [imgui.h:2302-2390]()

### Callback Functions

`ImGuiIO` provides callback hooks for platform integration:

| Callback | Purpose | Set By |
|----------|---------|--------|
| `GetClipboardTextFn` | Read clipboard text | Application/Platform backend |
| `SetClipboardTextFn` | Write clipboard text | Application/Platform backend |
| `ClipboardUserData` | User data for clipboard callbacks | Application |
| `PlatformSetImeDataFn` | Set IME composition position | Platform backend |
| `PlatformLocaleDecimalPoint` | Locale decimal point character | Platform backend |

**Example callback setup (typically done by backends):**
```cpp
io.SetClipboardTextFn = ImGui_ImplWin32_SetClipboardText;
io.GetClipboardTextFn = ImGui_ImplWin32_GetClipboardText;
io.ClipboardUserData = NULL;
```

**Sources:** [imgui.h:2448-2462]()

---

## Visual Styling (ImGuiStyle)

The `ImGuiStyle` structure controls all visual aspects of Dear ImGui, including colors, sizes, spacing, and rounding. It allows for comprehensive customization of the UI's appearance. For details, see [Styling and Theming](#6.3).

### ImGuiStyle Structure

The `ImGuiStyle` structure controls all visual appearance aspects, accessed via `ImGui::GetStyle()`:

```mermaid
graph TB
    subgraph "Style Components"
        sizing["Size Parameters"]
        spacing["Spacing & Padding"]
        borders["Borders & Rounding"]
        colors["Color Palette"]
        text["Text Alignment"]
        misc["Misc Visual"]
    end
    
    sizing --> Alpha["Alpha<br/>Global opacity"]
    sizing --> WindowPadding["WindowPadding<br/>Window content margins"]
    sizing --> FramePadding["FramePadding<br/>Widget padding"]
    sizing --> ItemSpacing["ItemSpacing<br/>Space between items"]
    sizing --> ItemInnerSpacing["ItemInnerSpacing<br/>Space within compound items"]
    
    spacing --> IndentSpacing["IndentSpacing<br/>TreeNode indent width"]
    spacing --> ScrollbarSize["ScrollbarSize<br/>Scrollbar width"]
    spacing --> GrabMinSize["GrabMinSize<br/>Slider/scrollbar grab"]
    
    borders --> WindowBorderSize["WindowBorderSize<br/>Border thickness"]
    borders --> ChildBorderSize["ChildBorderSize"]
    borders --> PopupBorderSize["PopupBorderSize"]
    borders --> FrameBorderSize["FrameBorderSize"]
    borders --> WindowRounding["WindowRounding<br/>Corner radius"]
    borders --> FrameRounding["FrameRounding"]
    borders --> ScrollbarRounding["ScrollbarRounding"]
    borders --> GrabRounding["GrabRounding"]
    borders --> TabRounding["TabRounding"]
    
    colors --> ColorsArray["Colors[ImGuiCol_COUNT]<br/>58 color definitions"]
    
    text --> ButtonTextAlign["ButtonTextAlign<br/>Button text alignment"]
    text --> SelectableTextAlign["SelectableTextAlign<br/>Selectable text alignment"]
    
    misc --> DisplayWindowPadding["DisplayWindowPadding<br/>Screen edge padding"]
    misc --> DisplaySafeAreaPadding["DisplaySafeAreaPadding<br/>Console safe area"]
    misc --> AntiAliasedLines["AntiAliasedLines<br/>Smooth lines"]
    misc --> AntiAliasedFill["AntiAliasedFill<br/>Smooth shapes"]
    misc --> CurveTessellationTol["CurveTessellationTol<br/>Curve quality"]
```

**Sources:** [imgui.h:2003-2115]()

### Color Scheme Configuration

Dear ImGui defines 58 color slots (`ImGuiCol_` enum) for complete visual customization:

| Color Category | Key Colors | Usage |
|----------------|------------|-------|
| **Text** | `ImGuiCol_Text`, `ImGuiCol_TextDisabled` | All text rendering |
| **Windows** | `ImGuiCol_WindowBg`, `ImGuiCol_ChildBg`, `ImGuiCol_PopupBg` | Window backgrounds |
| **Borders** | `ImGuiCol_Border`, `ImGuiCol_BorderShadow` | Window/widget borders |
| **Frames** | `ImGuiCol_FrameBg`, `ImGuiCol_FrameBgHovered`, `ImGuiCol_FrameBgActive` | Input widgets |
| **Title Bar** | `ImGuiCol_TitleBg`, `ImGuiCol_TitleBgActive`, `ImGuiCol_TitleBgCollapsed` | Window titles |
| **Scrollbar** | `ImGuiCol_ScrollbarBg`, `ImGuiCol_ScrollbarGrab`, `ImGuiCol_ScrollbarGrabHovered`, `ImGuiCol_ScrollbarGrabActive` | Scrollbars |
| **Widgets** | `ImGuiCol_Button`, `ImGuiCol_CheckMark`, `ImGuiCol_SliderGrab` | Interactive elements |
| **Tables** | `ImGuiCol_TableHeaderBg`, `ImGuiCol_TableBorderStrong`, `ImGuiCol_TableRowBg` | Table styling |
| **Tabs** | `ImGuiCol_Tab`, `ImGuiCol_TabSelected`, `ImGuiCol_TabDimmed` | Tab bars |

**Accessing and modifying colors:**
```cpp
ImGuiStyle& style = ImGui::GetStyle();

// Direct modification
style.Colors[ImGuiCol_Text] = ImVec4(1.0f, 1.0f, 1.0f, 1.0f);
style.Colors[ImGuiCol_WindowBg] = ImVec4(0.06f, 0.06f, 0.06f, 0.94f);

// Runtime modification (stacked)
ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(1.0f, 0.0f, 0.0f, 1.0f));
ImGui::Button("Red Button");
ImGui::PopStyleColor();
```

**Sources:** [imgui.h:1438-1517]()

### Pre-built Color Themes

Dear ImGui provides three built-in color themes accessible via convenience functions:

| Function | Theme | Characteristics |
|----------|-------|-----------------|
| `ImGui::StyleColorsDark()` | Dark (Default) | Dark backgrounds, blue accents |
| `ImGui::StyleColorsLight()` | Light | Light backgrounds, darker accents |
| `ImGui::StyleColorsClassic()` | Classic | Original ImGui appearance |

**Usage:**
```cpp
ImGui::StyleColorsDark();    // Apply dark theme
ImGui::StyleColorsLight();   // Apply light theme  
ImGui::StyleColorsClassic(); // Apply classic theme

// Or to a specific style instance
ImGuiStyle my_style;
ImGui::StyleColorsDark(&my_style);
```

**Implementation locations:**
- `ImGui::StyleColorsDark()` at [imgui.cpp:1310-1404]()
- `ImGui::StyleColorsLight()` at [imgui.cpp:1406-1488]()
- `ImGui::StyleColorsClassic()` at [imgui.cpp:1490-1584]()

**Sources:** [imgui.h:787-789](), [imgui.cpp:1310-1584]()

### Style Variable Modification

For temporary style changes, use the style stack system:

```cpp
// Size modification
ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(20.0f, 20.0f));
ImGui::PushStyleVar(ImGuiStyleVar_FrameRounding, 5.0f);
ImGui::Begin("Styled Window");
// Window has custom padding and frame rounding
ImGui::End();
ImGui::PopStyleVar(2);  // Pop both style vars

// Color modification
ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(1.0f, 0.0f, 0.0f, 1.0f));
ImGui::PushStyleColor(ImGuiCol_ButtonHovered, ImVec4(1.0f, 0.3f, 0.3f, 1.0f));
ImGui::Button("Custom Button");
ImGui::PopStyleColor(2);  // Pop both colors
```

**Available style variables** (`ImGuiStyleVar_` enum):
- Sizing: `WindowPadding`, `FramePadding`, `ItemSpacing`, `ItemInnerSpacing`, `IndentSpacing`
- Dimensions: `ScrollbarSize`, `GrabMinSize`, `WindowMinSize`
- Borders: `WindowBorderSize`, `ChildBorderSize`, `PopupBorderSize`, `FrameBorderSize`
- Rounding: `WindowRounding`, `ChildRounding`, `FrameRounding`, `PopupRounding`, `ScrollbarRounding`, `GrabRounding`, `TabRounding`
- Alignment: `WindowTitleAlign`, `ButtonTextAlign`, `SelectableTextAlign`
- Misc: `Alpha`, `DisabledAlpha`, `CellPadding`, `SeparatorTextPadding`

**Sources:** [imgui.h:1636-1676]()

### Scaling and DPI Awareness

```mermaid
graph TB
    subgraph "DPI Scaling System"
        fontbase["style.FontSizeBase<br/>Base font size"]
        fontscalemain["style.FontScaleMain<br/>Main content scale"]
        fontscaledpi["style.FontScaleDpi<br/>DPI-aware scale"]
        scaleallfont["ScaleAllFontSizes()"]
        scalealldim["ScaleAllSizes()"]
    end
    
    fontbase --> finalfont["Final Font Size<br/>= Base × Main × DPI"]
    fontscalemain --> finalfont
    fontscaledpi --> finalfont
    
    scaleallfont --> fontbase
    scalealldim --> dimensions["Style dimensions<br/>Padding, spacing, etc."]
```

**DPI-aware setup example:**
```cpp
ImGuiStyle& style = ImGui::GetStyle();

// Method 1: Scale everything uniformly
float dpi_scale = 2.0f;  // For 2x displays
style.ScaleAllSizes(dpi_scale);
ImGui::GetIO().Fonts->AddFontDefault();  // Or load at scaled size

// Method 2: Use font scaling
style.FontScaleMain = 1.0f;    // Main content scale
style.FontScaleDpi = 2.0f;     // DPI scale factor
// Fonts will automatically scale based on these values

// Method 3: For legacy backends, use deprecated method
// ImGuiIO& io = ImGui::GetIO();
// io.DisplayFramebufferScale = ImVec2(2.0f, 2.0f);  // Deprecated in 1.92+
```

**Note:** As of version 1.92, the font and scaling system has been significantly redesigned. See [Font System](#4) for complete details on modern scaling approaches.

**Sources:** [imgui.h:2121-2139]()

---

## Advanced Customization

Beyond the core configuration, Dear ImGui offers advanced customization points for memory management, texture handling, and debugging. For details, see [Helper Libraries and Debugging Tools](#6.4).

### Custom Memory Allocators

Override memory allocation functions before creating any ImGui contexts:

```cpp
// Define your allocator functions
void* MyAllocFunc(size_t size, void* user_data) {
    return my_custom_malloc(size);
}

void MyFreeFunc(void* ptr, void* user_data) {
    my_custom_free(ptr);
}

// Set allocators BEFORE CreateContext()
ImGui::SetAllocatorFunctions(MyAllocFunc, MyFreeFunc, my_user_data);
ImGui::CreateContext();
```

**Important:** Allocator functions must be set before any Dear ImGui contexts are created and apply globally to all contexts in the same memory space.

**Sources:** [imgui.h:813-815]()

### FreeType-Specific Allocators

When using the FreeType font backend, you can specify separate allocators for FreeType operations:

```cpp
#ifdef IMGUI_ENABLE_FREETYPE
ImGuiFreeType::SetAllocatorFunctions(
    MyFreeTypeAllocFunc,
    MyFreeTypeFreeFunc,
    my_freetype_user_data
);
#endif
```

**Use case:** Redirecting FreeType allocations to a separate memory heap for better memory tracking or allocation performance.

**Sources:** [imgui_internal.h:129-131]()

### Custom Texture ID Types

By default, `ImTextureID` is a 64-bit value (`ImU64`), but you can customize it:

```cpp
// In imconfig.h or via IMGUI_USER_CONFIG

// Example: Use a pointer type
#define ImTextureID MyTextureHandle*

// Example: Use a struct
struct MyTextureID {
    uint64_t handle;
    uint32_t sampler;
    bool operator==(const MyTextureID& other) const {
        return handle == other.handle && sampler == other.sampler;
    }
    bool operator!=(const MyTextureID& other) const {
        return !(*this == other);
    }
};
#define ImTextureID MyTextureID
```

**Note:** If you customize `ImTextureID`, you must implement `==` and `!=` operators if it's a struct/class type.

**Sources:** [imgui.h:323-346]()

### Debug and Development Options

#### Debug Breakpoint Configuration

```cpp
// In imconfig.h
#define IM_DEBUG_BREAK  __debugbreak()  // MSVC
#define IM_DEBUG_BREAK  __builtin_trap() // GCC/Clang
```

Use with the Item Picker tool (`Metrics/Debugger->Tools->Item Picker`) to break into code at widget creation.

**Sources:** [imconfig.h:129-132]()

#### Debug Logging

Enable specific debug log categories:

```cpp
ImGuiContext& g = *ImGui::GetCurrentContext();
g.DebugLogFlags |= ImGuiDebugLogFlags_EventActiveId;  // Log active ID changes
g.DebugLogFlags |= ImGuiDebugLogFlags_EventFocus;     // Log focus changes
g.DebugLogFlags |= ImGuiDebugLogFlags_EventNav;       // Log navigation events
g.DebugLogFlags |= ImGuiDebugLogFlags_EventIO;        // Log input events
```

View logs via `ImGui::ShowDebugLogWindow()`.

**Sources:** [imgui_internal.h:244-254]()

#### ID Conflict Detection

```cpp
// In imconfig.h (development builds only - this is slow!)
#define IMGUI_DEBUG_HIGHLIGHT_ALL_ID_CONFLICTS

// Or enable at runtime
ImGuiIO& io = ImGui::GetIO();
io.ConfigDebugHighlightIdConflicts = true;
```

Highlights widgets with conflicting IDs, helping debug the ID stack system.

**Sources:** [imconfig.h:134-136](), [imgui.h:2383-2384]()

---

## Configuration Patterns and Best Practices

### Initialization Order

Proper initialization sequence for maximum compatibility:

```mermaid
sequenceDiagram
    participant App
    participant Allocators
    participant Context
    participant IO
    participant Style
    participant Backends
    participant Fonts
    
    App->>Allocators: SetAllocatorFunctions()
    App->>Context: CreateContext()
    Context->>IO: Initialize ImGuiIO
    Context->>Style: Initialize ImGuiStyle
    
    App->>IO: Set ConfigFlags
    App->>IO: Set backend callbacks
    
    App->>Backends: Platform backend Init()
    Backends->>IO: Set BackendFlags
    Backends->>IO: Set backend name
    
    App->>Backends: Renderer backend Init()
    Backends->>IO: Set BackendFlags
    Backends->>IO: Set backend name
    
    App->>Fonts: AddFont() / Build()
    Fonts->>IO: Set io.Fonts->TexRef
    
    Note over App,Fonts: Now ready for NewFrame()
```

**Sources:** [imgui.h:388-396]()

### Multi-DLL Boundaries

When using Dear ImGui across DLL boundaries (not recommended but sometimes necessary):

```cpp
// In each DLL that uses ImGui:
ImGui::SetCurrentContext(shared_context);
ImGui::SetAllocatorFunctions(shared_alloc, shared_free);

// Why: Heaps and globals are not shared across DLL boundaries
```

**Sources:** [imgui.h:84-90]()

### Configuration Presets

Example configuration presets for common scenarios:

#### Console/TV Interface
```cpp
ImGuiIO& io = ImGui::GetIO();
io.ConfigFlags |= ImGuiConfigFlags_NavEnableGamepad;
io.ConfigFlags |= ImGuiConfigFlags_NavEnableSetMousePos;
io.ConfigNavMoveSetMousePos = true;  // Move cursor with navigation

ImGuiStyle& style = ImGui::GetStyle();
style.ScaleAllSizes(1.5f);  // Larger for TV viewing distance
style.TouchExtraPadding = ImVec2(4.0f, 4.0f);
```

#### Keyboard-Only Application
```cpp
ImGuiIO& io = ImGui::GetIO();
io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;
io.ConfigFlags |= ImGuiConfigFlags_NoMouse;
```

#### Touch Screen Device
```cpp
ImGuiIO& io = ImGui::GetIO();
io.ConfigFlags |= ImGuiConfigFlags_IsTouchScreen;

ImGuiStyle& style = ImGui::GetStyle();
style.TouchExtraPadding = ImVec2(8.0f, 8.0f);  // Extra padding for fingers
style.ScrollbarSize = 18.0f;  // Larger scrollbar
```

**Sources:** [imgui.h:2302-2390]()

---

## Configuration Reference Tables

### Complete ImGuiConfigFlags Reference

| Flag | Effect | Notes |
|------|--------|-------|
| `ImGuiConfigFlags_None` | Default state | No flags set |
| `ImGuiConfigFlags_NavEnableKeyboard` | Master keyboard navigation enable | Set to use Tab/Arrow keys |
| `ImGuiConfigFlags_NavEnableGamepad` | Master gamepad navigation enable | Requires backend support |
| `ImGuiConfigFlags_NavEnableSetMousePos` | Request backend to move OS cursor | For gamepad cursor emulation |
| `ImGuiConfigFlags_NavNoCaptureKeyboard` | Disable `io.WantCaptureKeyboard` flag | Let app handle all keys |
| `ImGuiConfigFlags_NoMouse` | Instruct ImGui to clear mouse state | Mouse input ignored |
| `ImGuiConfigFlags_NoMouseCursorChange` | Instruct backend to not alter cursor | Keep OS cursor unchanged |
| `ImGuiConfigFlags_NoKeyboard` | Instruct ImGui to clear keyboard state | Keyboard input ignored |
| `ImGuiConfigFlags_IsSRGB` | Application uses sRGB framebuffer | For color correction |
| `ImGuiConfigFlags_IsTouchScreen` | Touch input available | Enables touch-specific behavior |

**Sources:** [imgui.h:1849-1881]()

### Style Variable Quick Reference

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `Alpha` | float | 1.0 | Global alpha multiplier |
| `DisabledAlpha` | float | 0.6 | Alpha multiplier when disabled |
| `WindowPadding` | ImVec2 | 8,8 | Padding inside windows |
| `WindowRounding` | float | 0.0 | Window corner radius (0 = square) |
| `WindowBorderSize` | float | 1.0 | Window border thickness |
| `WindowMinSize` | ImVec2 | 32,32 | Minimum resizable window size |
| `FramePadding` | ImVec2 | 4,3 | Padding inside framed widgets |
| `FrameRounding` | float | 0.0 | Widget corner radius |
| `FrameBorderSize` | float | 0.0 | Widget border thickness |
| `ItemSpacing` | ImVec2 | 8,4 | Horizontal, vertical spacing between items |
| `ItemInnerSpacing` | ImVec2 | 4,4 | Spacing within compound widgets |
| `IndentSpacing` | float | 21.0 | TreeNode indentation width |
| `ScrollbarSize` | float | 14.0 | Scrollbar width/height |
| `ScrollbarRounding` | float | 9.0 | Scrollbar corner radius |
| `GrabMinSize` | float | 12.0 | Minimum slider/scrollbar grab size |
| `GrabRounding` | float | 0.0 | Slider/scrollbar grab corner radius |
| `TabRounding` | float | 4.0 | Tab corner radius |

**Sources:** [imgui.h:2003-2115]()

---

## Summary

Dear ImGui's configuration system provides comprehensive control over library behavior and appearance through:

1.  **Compile-time configuration** via `imconfig.h` and preprocessor defines for structural decisions (feature enabling/disabling, type customization)
2.  **Runtime configuration** via `ImGuiIO` for behavioral settings (input handling, navigation, callbacks)
3.  **Visual styling** via `ImGuiStyle` for all appearance aspects (colors, sizes, spacing, rounding)

The recommended approach is:
-   Use `IMGUI_USER_CONFIG` for compile-time customization instead of modifying `imconfig.h`
-   Configure `ImGuiIO` during initialization before the first `NewFrame()`
-   Modify `ImGuiStyle` once during initialization or allow runtime theme switching
-   Use the style stack (`PushStyleVar`/`PushStyleColor`) for temporary modifications

For platform-specific concerns, see [Backend System](#3). For font configuration, see [Font System](#4).

**Sources:** [imgui.cpp:1-144](), [imgui.h:1-111](), [imconfig.h:1-68]()

---

