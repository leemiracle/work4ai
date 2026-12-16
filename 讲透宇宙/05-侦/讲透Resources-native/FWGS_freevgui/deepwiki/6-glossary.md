<!-- source: DeepWiki mcp.deepwiki.com · repo FWGS/freevgui · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/table.h](controls/table.h)
- [font.h](font.h)
- [image.h](image.h)
- [panel.h](panel.h)
- [platform/xash3d-fwgs/app.cpp](platform/xash3d-fwgs/app.cpp)
- [platform/xash3d-fwgs/clip.cpp](platform/xash3d-fwgs/clip.cpp)
- [platform/xash3d-fwgs/input.cpp](platform/xash3d-fwgs/input.cpp)
- [platform/xash3d-fwgs/support.h](platform/xash3d-fwgs/support.h)
- [platform/xash3d-fwgs/surface.cpp](platform/xash3d-fwgs/surface.cpp)
- [signals.h](signals.h)
- [vgui.h](vgui.h)

</details>



## Purpose and Scope
This page defines the core FreeVGUI/VGUI terms, classes, data structures, macros, and rendering concepts. Each entry includes its technical role, implementation details, and direct citations to the codebase.

---

## Dar
`vgui::Dar<T>` is a custom dynamic array template used extensively throughout the FreeVGUI codebase to ensure binary compatibility with Valve's original VGUI library ABI [vgui.h:67-212](). It manages internal memory reallocation (`capacity` doubling) [vgui.h:87-112]() and supports element insertion, removal, and iterator methods (`begin()`, `end()`) [vgui.h:139-211](). Explicit template instantiations for primitive types and pointers are exported to match the original library interface [vgui.h:234-251]().

Sources: [vgui.h:67-252]()

---

## Panel
`vgui::Panel` is the base class for all UI widgets and layout containers in FreeVGUI [panel.h:26-226](). It encapsulates positioning, sizing bounds, parenting hierarchies, input and repaint signal dispatching, focus navigation, and rendering traverse functions (`paintTraverse`, `paintBackground`, `paint`) [panel.h:32-163]().

Sources: [panel.h:26-192]()

---

## SurfaceBase
`vgui::SurfaceBase` is the abstract rendering and window-management interface that isolates platform-agnostic UI code from low-level graphics subsystems (such as Win32 GDI or the Xash3D-FWGS engine rendering pipeline). It defines drawing primitives, texture allocation, cursor configuration, and viewport current-state management.

Sources: [platform/xash3d-fwgs/support.h:60-95]()

---

## BaseFontPlat & StubFontPlat
`BaseFontPlat` serves as the platform-specific implementation base for font rasterization (such as Win32 GDI font loading). `StubFontPlat` acts as a fallback implementation when native font backends are unavailable or when operating under headless/minimal POSIX environments.

Sources: [font.h:11-20]()

---

## SchemeColor & SchemeFont
`Scheme::SchemeColor` and `Scheme::SchemeFont` are enumerated identifiers used to look up theme-dependent colors and fonts from active scheme configuration tables, decoupling hardcoded aesthetic choices from widget definitions [image.h:20-21]().

Sources: [image.h:15-139]()

---

## ABC widths
ABC widths refer to the font metric system (`a`, `b`, `c` spacing values) used for precise glyph layout and spacing calculations [font.h:32](). `a` represents the offset before drawing the glyph, `b` is the actual width of the glyph bitmap, and `c` is the trailing spacing offset [platform/xash3d-fwgs/surface.cpp:231-237]().

Sources: [font.h:32](), [platform/xash3d-fwgs/surface.cpp:230-238]()

---

## insets
Insets define the inner padding bounds (left, top, right, bottom) of a widget or border, ensuring that child panels and text rendering do not overlap structural borders [image.h:146-156](), [panel.h:91]().

Sources: [image.h:141-161](), [panel.h:91]()

---

## PaintState
`XashSurface::PaintState` is an internal tracking structure used by the Xash3D-FWGS backend to maintain rendering state—including panel validation pointers, coordinate translation offsets, and clipping rectangles—across recursive paint stack pushes and pops [platform/xash3d-fwgs/support.h:116-121]().

Sources: [platform/xash3d-fwgs/support.h:116-121]()

---

## Scissor
`vgui::Scissor` is a rectangular clipping helper used in environments (like the Xash3D-FWGS 2D drawing pipeline) where native scissor testing must be simulated or managed manually [platform/xash3d-fwgs/support.h:27-43](). It intersects bounding quads and adjusts texture coordinate coordinates (`vpoint_t`) dynamically [platform/xash3d-fwgs/clip.cpp:37-84]().

Sources: [platform/xash3d-fwgs/support.h:27-45](), [platform/xash3d-fwgs/clip.cpp:9-84]()

---

## FontCache
`XashSurface::FontCache` is an atlas caching structure managed by the Xash3D engine backend [platform/xash3d-fwgs/support.h:106-114](). It packs rendered character glyphs into multi-page texture atlases (`MAX_FONT_PAGES`) to optimize text rendering performance [platform/xash3d-fwgs/surface.cpp:213-260]().

Sources: [platform/xash3d-fwgs/support.h:106-114](), [platform/xash3d-fwgs/surface.cpp:213-260]()

---

## MiniApp
`MiniApp` represents lightweight window and application context management structures utilized within the desktop environment framework for taskbar and window interaction.

Sources: [vgui.h:221]()

---

## BuildGroup
`BuildGroup` provides visual editing, layout debugging, and property persistence support for panels at runtime, allowing interactive manipulation of widget hierarchies [panel.h:98]().

Sources: [panel.h:98]()

---

## vguiapi_t
`vguiapi_t` is the C-compatible function pointer structure exported by the Xash3D-FWGS game engine to bind engine lifecycle events, input handlers, and drawing callbacks to the FreeVGUI runtime [platform/xash3d-fwgs/app.cpp:85-98]().

```mermaid
graph TD
    A["vguiapi_t"] --> B["Startup"]
    A --> C["Shutdown"]
    A --> D["GetPanel"]
    A --> E["Paint"]
    A --> F["Mouse & Key Input"]
```
Sources: [platform/xash3d-fwgs/app.cpp:85-98]()

---

## INTERNAL_VGUI_SUPPORT & USE_STATIC_FREEVGUI
`INTERNAL_VGUI_SUPPORT` is a preprocessor definition used when FreeVGUI is compiled statically inside the engine client library to adjust initialization entrypoint symbols (`InitVGUISupportAPI` vs `InitAPI`) [platform/xash3d-fwgs/app.cpp:78-83](). `USE_STATIC_FREEVGUI` dictates static library linking configurations in build scripts.

Sources: [platform/xash3d-fwgs/app.cpp:78-83]()

---

## CHECK_STRUCT_SIZE
`CHECK_STRUCT_SIZE` is a compilation assertion macro (`static_assert`) used to verify that exported VGUI classes maintain exact binary layouts across ILP32, LP64, and LLP64 architectures for strict ABI compatibility [vgui.h:31-37]().

Sources: [vgui.h:31-37]()

---

## popup
Popups are transient modal or floating window panels managed via surface creation calls (`createPopup`) to ensure they render above standard panel hierarchies and receive independent input routing [platform/xash3d-fwgs/surface.cpp:64-67]().

Sources: [platform/xash3d-fwgs/surface.cpp:64-67]()

---

## paintTraverse
`Panel::paintTraverse()` is the core recursive traversal method responsible for evaluating layout, setting up surface clipping contexts, drawing backgrounds, child panels, and borders in the correct Z-order [panel.h:123]().

Sources: [panel.h:123]()

---

## signals
Signals represent observer-pattern interfaces (such as `ActionSignal`, `ChangeSignal`, `InputSignal`, `FocusChangeSignal`, and `TickSignal`) implemented by components to subscribe to user interactions and state changes [signals.h:15-64](). Lambda adapters are provided as modern C++ extensions [signals.h:68-192]().

```mermaid
graph TD
    A["Panel"] --> B["InputSignal"]
    A --> C["ActionSignal"]
    A --> D["ChangeSignal"]
    A --> E["FocusChangeSignal"]
    B --> F["Lambda Helpers"]
    C --> F
    D --> F
    E --> F
```
Sources: [signals.h:15-192]()

---

## FREEVGUI_PLATFORM
`FREEVGUI_PLATFORM` is a build configuration identifier specifying the target platform backend layer (`posix`, `win32`, or `xash3d-fwgs`) selected during CMake or Waf configuration.

Sources: [platform/xash3d-fwgs/support.h:4-14]()