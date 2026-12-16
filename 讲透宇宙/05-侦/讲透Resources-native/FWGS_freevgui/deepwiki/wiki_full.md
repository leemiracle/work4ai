# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [platform/posix/app.cpp](platform/posix/app.cpp)
- [vgui.h](vgui.h)

</details>



FreeVGUI is an independent, clean-room, ABI-compatible reimplementation of Valve's VGUI1 graphical user interface library `[README.md:1-4()]`. Its primary purpose is to provide cross-platform VGUI1 support within the Xash3D FWGS engine, while remaining fully compatible with original VGUI1 binaries and potentially serving as a drop-in replacement for GoldSrc mods `[README.md:3-7()]`. 

FreeVGUI shares no code with the original library or any other proprietary implementations `[README.md:11-13()]`. It was engineered by compiling a detailed behavioral and structural specification from shipped debug information, export lists, layout dumps (`pahole`), and third-party research, followed by clean-room implementation `[README.md:13-25()]`.

Sources: `[README.md:1-25()]`

## Repository Structure and Core Subsystems

The codebase is organized into distinct functional domains, spanning core application logic, a rich widget control library, a rendering abstraction layer, and target platform backends.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Core["Core Framework"]
        Controls["Controls Library"]
        Rendering["Rendering & Resources"]
        Platform["Platform Backends"]
    end

    subgraph "Code Entity Space"
        VGUIHeader["vgui.h & Dar<T>"] --> Core
        AppLifecycle["App & Event Loop"] --> Core
        WidgetTaxonomy["Button, Label, TextEntry"] --> Controls
        SurfaceSystem["SurfaceBase & Surface"] --> Rendering
        PlatformGlues["posix/app.cpp & Win32/Xash"] --> Platform
    end
```
**Figure 1**: High-level system architecture mapping conceptual subsystems to core code entities.

Sources: `[vgui.h:56-253()]`, `[platform/posix/app.cpp:5-27()]`, `[README.md:1-8()]`

## Sub-Topics and Child Pages

This parent page introduces the project scope and high-level architecture. Detailed technical specifications are documented in the following child pages:

- **Building FreeVGUI**: For details on compilation flows using CMake and Waf, static vs. shared builds, option flags like `USE_STATIC_FREEVGUI` and `FREEVGUI_XASH_SUPPORT`, and library output naming rules (`vgui.so`), see [Building FreeVGUI](#1.1).
- **ABI Compatibility and Core Utilities**: For details on header exports (`EXPORT`, `CLASSEXPORT`), strict binary layout assertions (`CHECK_STRUCT_SIZE`), the dynamic array container (`Dar<T>`), string utilities, custom memory allocators, and runtime versioning, see [ABI Compatibility and Core Utilities](#1.2).

Sources: `[vgui.h:1-259()`, `[README.md:27-30()]`

---

# Page: Building FreeVGUI

# Building FreeVGUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [wscript](wscript)

</details>



This section details the build infrastructure of FreeVGUI, covering both the CMake and Waf build systems. FreeVGUI requires an ABI-compatible reimplementation of Valve's VGUI1 library, which introduces specific constraints on output naming (`vgui.so` without the standard `lib` prefix on POSIX systems) and conditional compilation support for Xash3D-FWGS (`INTERNAL_VGUI_SUPPORT`).

---

## Build Systems Overview

FreeVGUI provides two parallel build system configurations: a **CMake** script (`CMakeLists.txt`) and a **Waf** script (`wscript`). Both systems gather source files depending on the target platform (`win32` or `posix`), evaluate whether a static or shared library should be compiled, and apply platform-specific compiler flags and link settings.

- **CMake Configuration**: Defined in `[CMakeLists.txt:23-75]()`, utilizing target properties, compile features, and file globs to assemble the target.
- **Waf Configuration**: Defined in `[wscript:1-73]()`, leveraging custom tasks, environment configurations, and link fixup routines (`[wscript:21-28]()`).

Sources: `[CMakeLists.txt:23-75]()`, `[wscript:1-73]()`

---

## Configuration Variables and Build Modes

The build process is controlled via specific configuration options and preprocessor definitions:

- `USE_STATIC_FREEVGUI`: When enabled, FreeVGUI compiles as a static library (`.a` / `.lib`) instead of a shared library (`.so` / `.dll`) [CMakeLists.txt:38-48](), [wscript:16-17](). Enabling `USE_STATIC_FREEVGUI` automatically forces `FREEVGUI_XASH_SUPPORT` to true in Waf [wscript:16-18]().
- `FREEVGUI_XASH_SUPPORT`: Pulls in Xash3D-FWGS platform integration source files located in `platform/വിടxash3d-fwgs/` and adds engine include paths (`../engine`, `../../engine`) [CMakeLists.txt:58-65](), [wscript:44-50]().
- `INTERNAL_VGUI_SUPPORT`: When compiling statically with Xash3D support, this preprocessor macro is defined to adapt entry points for the engine client library [CMakeLists.txt:62-64](), [wscript:48-50]().

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    StaticBuildFlag["Static Build Flag"] -->|CMakeOption| CMakeVar1["USE_STATIC_FREEVGUI"]
    StaticBuildFlag2["Static Build Flag"] -->|WafOption| WafVar1["USE_STATIC_FREEVGUI"]
    XashSupport["Xash3D Support Mode"] -->|BuildToggle| XashFlag["FREEVGUI_XASH_SUPPORT"]
    InternalEngineSupport["Internal Engine Symbol"] -->|PreprocessorDefine| DefMacro["INTERNAL_VGUI_SUPPORT"]
    TargetOutput["Target Library Output"] -->|SharedFilename| OutputName["vgui.so"]
```
Sources: `[CMakeLists.txt:38-65]()`, `[wscript:16-50]()`

---

## Source Collection and Target Compilation Flow

Both build scripts dynamically evaluate the host operating system to determine whether to compile `win32` or `posix` platform-specific files, alongside common sources and control components.

```mermaid
graph TD
    PlatformDetect["Platform Detection"] -->|Win32| WinSrc["platform/win32/*.cpp"]
    PlatformDetect -->|POSIX| PosixSrc["platform/posix/*.cpp"]
    
    CommonSrc["*.cpp, controls/*.cpp, platform/common/*.cpp"] --> SourceCollection["FREEVGUI_SOURCES"]
    WinSrc --> SourceCollection
    PosixSrc --> SourceCollection
    
    XashCheck["FREEVGUI_XASH_SUPPORT Check"] -->|Enabled| XashSrc["platform/xash3d-fwgs/*.cpp"]
    XashSrc --> SourceCollection
    
    SourceCollection --> LibraryTypeDecision{"USE_STATIC_FREEVGUI?"}
    LibraryTypeDecision -->|Yes| StaticBuild["add_library/stlib vgui STATIC"]
    LibraryTypeDecision -->|No| SharedBuild["add_library/shlib vgui SHARED"]
```
Sources: `[CMakeLists.txt:26-48]`, `[wscript:29-53]()`

---

## Output Naming and Linker Flags

Original VGUI client libraries expect to link against `vgui.so` directly (relying on a `DT_NEEDED` entry for `vgui.so`). Standard toolchain conventions prepend `lib` to shared libraries (e.g., `libvgui.so`), which breaks compatibility unless adjusted.

1. **Prefix Stripping**: CMake explicitly clears the target library prefix when building shared objects on non-Windows platforms (`SET_TARGET_PROPERTIES(vgui PROPERTIES PREFIX "")`) [CMakeLists.txt:72-75](). Waf similarly adjusts `cxxshlib_PATTERN` by stripping the leading `lib` characters (`[wscript:12-14]()`).
2. **SONAME Injection**: Waf inserts an explicit `SONAME` link flag to ensure preloaded engine resolution works correctly without relying on non-transitive runpaths (`[wscript:56-60]()`).
3. **Linker Fixups**: Waf implements a post-processing feature `fix_freevgui_link` that rewrites `-lvgui` references to `-Wl,:vgui.so` equivalents (`[wscript:21-28]()`).

Sources: `[CMakeLists.txt:67-75]()`, `[wscript:12-28]`, `[wscript:56-60]()`

---

# Page: ABI Compatibility and Core Utilities

# ABI Compatibility and Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image.cpp](image.cpp)
- [vgui.cpp](vgui.cpp)
- [vgui.h](vgui.h)
- [vgui_internal.h](vgui_internal.h)
- [vgui_string.cpp](vgui_string.cpp)
- [vgui_string.h](vgui_string.h)

</details>



## Purpose and Scope
FreeVGUI is designed as a drop-in, ABI-compatible reimplementation of Valve's VGUI1 library (`vgui.dll`/`vgui.so`). To ensure binary compatibility with legacy binaries and mods expecting the exact layout and export symbols of the original VGUI, `vgui.h` [vgui.h:1-260]() and `vgui.cpp` [vgui.cpp:1-161]() establish strict export contracts, compile-time structure size validations, custom dynamic arrays (`Dar<T>`), string utilities, and configurable memory allocation hooks.

Sources: `vgui.h` [vgui.h:1-260](), `vgui.cpp` [vgui.cpp:1-161]()

---

## Export Macros and ABI Stability
Depending on the target compiler (`__GNUC__` or `_MSC_VER`), FreeVGUI configures symbol visibility to match the expected export table. On GCC, functions and classes are decorated with `__attribute__((visibility("default")))`, with an extra `force_align_arg_pointer` on 32-bit x86 targets to handle calling convention mismatches. On MSVC, `EXPORT` maps to `__declspec(dllexport)`.

```cpp
#if defined( __GNUC__ )
	#if defined( __i386__ )
		#define EXPORT __attribute__(( visibility( "default" ), force_align_arg_pointer ))
	#else
		#define EXPORT __attribute__(( visibility ( "default" )))
	#endif
	#define FORMAT_CHECK( x ) __attribute__(( format( printf, x, x + 1 )))
#elif defined( _MSC_VER )
	#define EXPORT __declspec( dllexport )
#endif
```

Additionally, `FORMAT_CHECK` binds GCC printf-style format string verification to functions like `vgui_printf` [vgui.h:58-60](). `CLASSEXPORT` ensures classes are exported correctly across compiler platforms [vgui.h:42-46]().

Sources: `vgui.h` [vgui.h:12-46]()

---

## Compile-Time Size Assertions (`CHECK_STRUCT_SIZE`)
To prevent ABI breakage resulting from data layout shifts across architectures (ILP32, LP64, LLP64), FreeVGUI employs preprocessor-guarded static assertions via `CHECK_STRUCT_SIZE` [vgui.h:31-37](). For classes that only override virtual functions and must maintain identical sizing to their bases, `CHECK_STRUCT_SIZE_EQ` is used [vgui.h:40]().

```mermaid
graph TD
    sub:Check["CHECK_STRUCT_SIZE(type, ilp32, lp64, llp64)"] -->|__LP64__ or _LP64 or _WIN64| Assert64["static_assert(sizeof(type) == llp64 / lp64)"]
    sub:Check -->|Other / 32-bit| Assert32["static_assert(sizeof(type) == ilp32)"]
    EqCheck["CHECK_STRUCT_SIZE_EQ(type, other)"] --> AssertEq["static_assert(sizeof(type) == sizeof(other))"]
```
*Figure 1: Compile-Time Structure Size Validation Logic*

Sources: `vgui.h` [vgui.h:31-41]()

---

## Dynamic Array Container (`Dar<T>`)
The `Dar<T>` template class [vgui.h:66-212]() is VGUI's custom dynamic array implementation, replacing `std::vector` to preserve binary compatibility with VGUI1 interfaces. 

### Internal Layout and Operations
`Dar<T>` manages a contiguous heap buffer tracking `count`, `capacity`, and a pointer to `T data` [vgui.h:69-72](). Growth occurs geometrically via `ensureCapacity(int wanted)` [vgui.h:87-112](), doubling capacity when exhausted and zero-initializing newly allocated memory blocks using `memset` [vgui.h:105]().

```mermaid
graph TD
    sub:DarOp["Dar<T> Container Operations"] --> ensureCap["Dar::ensureCapacity(int wanted) [vgui.h:87]"]
    ensureCap -->|wanted > capacity| alloc["Allocate new T[newCapacity] [vgui.h:97]"]
    alloc --> memZero["memset new buffer [vgui.h:105]"]
    memZero --> copyData["Copy existing elements [vgui.h:106]"]
    copyData --> freeOld["delete[] data [vgui.h:109]"]
    
    sub:DarOp --> addElem["Dar::addElement(T element) [vgui.h:114]"]
    addElem --> ensureCap
    addElem --> store["data[count++] = element [vgui.h:117]"]
```
*Figure 2: `Dar<T>` Capacity Management and Element Insertion*

### Explicit Instantiations
To export necessary instantiations from the DLL for MSVC and GCC ABI compatibility, explicit template declarations are provided for primitive types and core pointer types [vgui.h:234-252]():
* `Dar<char>`, `Dar<char*>` [vgui.h:234-235]()
* `Dar<Dar<char>>` [vgui.h:236]()
* `Dar<int>` [vgui.h:237]()
* Pointer lists for framework classes such as `Dar<Panel*>`, `Dar<Button*>`, `Dar<Frame*>`, and `Dar<SurfaceBase*>` [vgui.h:238-252]()

Sources: `vgui.h` [vgui.h:66-252]()

---

## String Handling and Print Utilities
FreeVGUI provides lightweight string wrappers and formatted output functions designed to operate independently of standard C++ container libraries.

* **`vgui::String`**: A non-polymorphic, pointer-sized string class defined in `vgui_string.h` [vgui_string.h:14-38]() that manages internal character buffers without virtual tables. It implements concatenation, equality operators, and character access [vgui_string.cpp:45-79](). Note that the destructor does not free the internal text pointer in compatibility with original behaviors [vgui_string.cpp:30-33]().
* **Formatting Helpers**: `vgui_printf`, `vgui_dprintf`, and `vgui_dprintf2` wrap standard variadic printing functions (`vprintf`, `vfprintf`) with `FORMAT_CHECK` attributes [vgui.h:58-60](), [vgui.cpp:58-92]().
* **Safe String Operations**: `vgui_strcpy` enforces bounds-checked copying with null termination [vgui.cpp:94-107](), and `vgui_strdup` allocates duplicated strings utilizing FreeVGUI's memory pathways [vgui.cpp:109-117]().

Sources: `vgui.h` [vgui.h:58-62](), `vgui.cpp` [vgui.cpp:58-117](), `vgui_string.h` [vgui_string.h:1-41](), `vgui_string.cpp` [vgui_string.cpp:1-88]()

---

## Custom Memory Management Hooks
FreeVGUI allows host applications (such as game engines or loaders) to override internal memory allocations via `vgui_setMalloc` and `vgui_setFree` [vgui.h:63-64](), [vgui.cpp:119-131]().

```mermaid
graph TD
    sub:Mem["Memory Allocation Routing"] --> NewOp["operator new(size_t) [vgui.cpp:138]"]
    NewOp --> CheckEnv{"useInstalledAllocators() [vgui.cpp:44]"}
    CheckEnv -->|Enabled / FREEVGUI_NO_CUSTOM_ALLOCATORS != 0| UseStatic["staticMalloc(size) [vgui.cpp:39]"]
    CheckEnv -->|Disabled / CRT fallback| UseCRT["malloc(size) [vgui.cpp:140]"]
    
    sub:Mem --> DelOp["operator delete(void*) [vgui.cpp:148]"]
    DelOp --> CheckEnvDel{"useInstalledAllocators() [vgui.cpp:44]"}
    CheckEnvDel -->|Enabled| UseFree["staticFree(p) [vgui.cpp:40]"]
    CheckEnvDel -->|Disabled| UseCRTFree["free(p) [vgui.cpp:152]"]
```
*Figure 3: Global Allocator Hook Flow (`operator new`/`delete`)*

As a debugging aid, setting the environment variable `FREEVGUI_NO_CUSTOM_ALLOCATORS` to a non-zero value bypasses installed hooks and directs global `new`/`delete` operators straight to the standard CRT `malloc`/`free` [vgui.cpp:42-56]().

Sources: `vgui.h` [vgui.h:63-64](), `vgui.cpp` [vgui.cpp:39-160]()

---

## Versioning
Runtime version querying is exposed via an `extern "C"` linkage function [vgui.h:256-258](), [vgui.cpp:133-136]():

```cpp
extern "C" const char *freevgui_version( void )
{
	return "FreeVGUI 0.1";
}
```

Sources: `vgui.h` [vgui.h:256-258](), `vgui.cpp` [vgui.cpp:133-136]()

---

# Page: Core Framework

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

# Page: App and Event Loop

# App and Event Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.cpp](app.cpp)
- [app.h](app.h)
- [input.h](input.h)

</details>



## Purpose and Scope
This page details the application lifecycle, event dispatching, input routing, focus management, ticking, clipboard integration, and cursor handling provided by the `App` class and related input structures in FreeVGUI. 

Sources: `app.h:17-110`, `app.cpp:121-354`

---

## 1. App Lifecycle and Main Loop Architecture

The `App` class acts as the central singleton manager for a FreeVGUI application [app.cpp:13-132, app.h:17-24]. It controls whether the runtime executes an internal standalone main loop or integrates into an external host loop (such as Xash3D-FWGS).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Start["App::App(bool externalMain)"] --> CheckMode{"externalMainLoop?"}
    CheckMode -- "False" --> RunLoop["App::start() -> run()"]
    CheckMode -- "True" --> ExtLoop["App::externalTick()"]
    RunLoop --> InternalTick["App::internalTick()"]
    ExtLoop --> InternalTick
    InternalTick --> PlatTick["App::platTick()"]
    RunLoop --> Stop["App::stop()"]
```

* `App::App(bool externalMain)`: Initializes the application instance and records whether the main loop is external [app.cpp:121-125, app.h:21].
* `App::start()`: Initiates execution. If `externalMainLoop` is false, it executes `run()` and restores windowed mode on all active `SurfaceBase` instances upon exit [app.cpp:134-144].
* `App::stop()`: Terminates the running loop by setting the `running` flag to false [app.cpp:146-149, app.h:86].
* `App::externalTick()`: Allows embedding hosts to drive the internal update tick manually [app.cpp:151-154, app.h:27].

Sources: `app.h:17-86`, `app.cpp:121-154`

---

## 2. Event Dispatch and Input Routing

Input events originate from window surface backends (`SurfaceBase`) and are dispatched through `App` internal hooks [app.h:65-72]. These functions update internal event state arrays (`mousePressed`, `keyPressed`, etc.) and route actions to active panels.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Surface["SurfaceBase"] -->|Internal Event| Dispatch["App::internalMousePressed / internalKeyPressed"]
    Dispatch --> StateUpdate["Update internal arrays (mousePressed, keyDown)"]
    StateUpdate --> FocusCheck{"Target Panel / Focus Valid?"}
    FocusCheck -->|Mouse Capture Set| Capture["mouseCapturePanel"]
    FocusCheck -->|Key Focus Valid| KeyTarget["keyFocusPanel"]
    Capture --> PanelEvent["Panel::internalMousePressed"]
    KeyTarget --> PanelKey["Panel::internalKeyPressed"]
```

* Mouse and key event handlers: `internalCursorMoved`, `internalMousePressed`, `internalMouseDoublePressed`, `internalMouseReleased`, `internalMouseWheeled`, `internalKeyPressed`, `internalKeyTyped`, `internalKeyReleased` [app.h:65-72].
* Mouse Capture: `App::setMouseCapture(Panel *p)` forces input routing to a specific panel and informs its `surfaceBase` [app.cpp:223-231, app.h:39].
* Mouse Arenas: `App::setMouseArena` restricts cursor movement bounds within specified coordinates or panel boundaries [app.cpp:233-242, app.h:40-41, 55].

Sources: `app.h:39-41, 55, 65-72`, `app.cpp:156-242`

---

## 3. Focus and Keyboard/Mouse Queries

The framework tracks keyboard focus, mouse focus, and capture states across panels [app.h:88-92].

* `App::requestFocus(Panel *p)`: Requests keyboard focus shift for the specified panel by setting `keyFocusPanelRequested` [app.cpp:244-247, app.h:42].
* `App::getFocus()`: Returns the current `keyFocusPanel` [app.cpp:249-252, app.h:43].
* Query helpers like `wasKeyPressed(KeyCode code, Panel *p)` and `isKeyDown(KeyCode code, Panel *p)` validate that the querying panel holds key focus before returning state [app.cpp:176-190, app.h:32-33].

Sources: `app.h:32-35, 42-43, 88-92`, `app.cpp:176-206, 244-252`

---

## 4. Ticking and Signal Management

Timed updates and periodic background operations are managed via `TickSignal` objects registered with the application [app.h:15, 101].

* `App::addTickSignal(TickSignal *s)`: Registers a tick subscriber into the `tickSignals` dynamic array (`Dar<TickSignal*>`) [app.cpp:208-211, app.h:36, 101].
* Minimum Tick Interval: `App::setMinimumTickMillisInterval(int i)` and `nextTickMillis` throttle tick processing frequency [app.cpp:348-351, app.h:62, 108-109].

Sources: `app.h:36, 62, 83, 101, 108-109`, `app.cpp:208-211, 348-351`

---

## 5. Cursors and Clipboard

Platform-agnostic cursor management and clipboard access are exposed through virtual methods on `App` and the `Cursor` class [app.h:51-61, input.h:129-153].

* `Cursor`: Defined in `input.h`, supports default cursor types (`Cursor::DefaultCursor` enum: `DC_ARROW`, `DC_IBEAM`, `DC_HAND`, etc.) or custom `Bitmap` allocations with custom hotspot coordinates [input.h:129-153].
* Cursor Overrides: `App::setCursorOveride(Cursor *c)` and `App::getCursorOveride()` allow overriding the active system cursor globally [app.cpp:338-346, app.h:60-61].
* Clipboard: `App::getClipboardTextCount()`, `App::setClipboardText()`, and `App::getClipboardText()` provide system clipboard interfacing hooks [app.cpp:294-306, app.h:51-53].

Sources: `input.h:129-153`, `app.h:51-61, 105-106`, `app.cpp:294-306, 338-346`

---

# Page: Panel Hierarchy and Painting

# Panel Hierarchy and Painting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panel.cpp](panel.cpp)
- [panel.h](panel.h)

</details>



This page documents the core panel model in FreeVGUI, covering hierarchical parenting, coordinate systems, bounds and insets, the painting and traversal lifecycle (`paintTraverse`), repaint scheduling, and input routing (`isWithinTraverse`).

---

## Panel Model and Parenting

The fundamental building block of the FreeVGUI UI framework is the `Panel` class (`[panel.h:26-192]()`). Panels are organized into a tree structure via parent-child relationships. Each `Panel` maintains a pointer to its parent `Panel *parent` and a dynamic array of child pointers `Dar<Panel*> children` (`[panel.h:170-171]()`).

Parenting operations allow dynamic assembly and restructuring of the UI tree at runtime:
- `setParent(Panel *newParent)`: Detaches the panel from its current parent (if any) and attaches it to `newParent`, updating its surface base traversal reference (`[panel.cpp:134-145]()`).
- `addChild(Panel *child)`: Appends a child panel to the children list and assigns this panel as its parent (`[panel.cpp:147-155]()`).
- `insertChildAt(Panel *child, int i)`: Inserts a child at a specific index `i` (`[panel.cpp:157-168]()`).
- `removeChild(Panel *child)`: Clears the child's parent and surface base references, removing it from the children array (`[panel.cpp:170-175]()`).

```mermaid
graph TD
    Root["Panel (Root)"] --> ChildA["Panel (Child A)"]
    Root --> ChildB["Panel (Child B)"]
    ChildA --> Grandchild["Panel (Grandchild)"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style ChildA fill:none,stroke:#000,stroke-width:2px
    style ChildB fill:none,stroke:#000,stroke-width:2px
    style Grandchild fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Panel Tree Hierarchy mapping to `Panel::parent` and `Panel::children`.*

**Sources:**
- `panel.h` [panel.h:26-192]()
- `panel.cpp` [panel.cpp:17-175]()

---

## Bounds, Extents, and Coordinate Spaces

Each `Panel` operates in local coordinates relative to its parent, while also tracking absolute screen positions and clipping boundaries:
- **Local Origin & Size**: Managed via `origin[2]` (x, y) and `size[2]` (width, height) (`[panel.h:164-165]()`). Methods like `setPos`, `setSize`, and `setBounds` update these values (`[panel.cpp:24-62]()`). Minimum constraints are enforced via `minimumSize[2]` (`[panel.cpp:38-39]()`).
- **Screen Extents**: `screenOrigin[2]` stores the absolute screen coordinates (`[panel.h:166]()`). Transformation helpers `localToScreen(int &x, int &y)` and `screenToLocal(int &x, int &y)` convert coordinates between local panel space and absolute screen space (`[panel.cpp:261-271]()`).
- **Clipping**: `clipRect[4]` holds the active clipping rectangle (`x0, y0, x1, y1`) used during rendering (`[panel.h:177]()`, `[panel.cpp:126-132]()`).

```mermaid
graph LR
    LocalSpace["Local Coordinates (origin)"] -->|"localToScreen()"| ScreenSpace["Absolute Screen Space (screenOrigin)"]
    ScreenSpace -->|"screenToLocal()"| LocalSpace

    style LocalSpace fill:none,stroke:#000,stroke-width:2px
    style ScreenSpace fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Coordinate Space Transformation in `Panel`.*

**Sources:**
- `panel.h` [panel.h:164-178]()
- `panel.cpp` [panel.cpp:24-72](), [panel.cpp:118-132](), [panel.cpp:261-271]()

---

Bruh, wait, let's keep going with Repaint Scheduling and Painting Traversal.

## Repaint Scheduling and Painting Traversal (`paintTraverse`)

Painting and layout are driven by recursive traversal methods on the `Panel` class (`[panel.h:122-124]`, `[panel.h:146-149]()`).

- **Repaint Scheduling**: Calling `repaint()` sets `pendingRepaint = true`, notifies the associated `SurfaceBase` via `surfaceBase->invalidate(this)`, and fires any registered `RepaintSignal` listeners (`[panel.cpp:99-111]()`). `repaintAll()` triggers a repaint from the root panel of the surface (`[panel.cpp:113-116]`).
- **Traversal Lifecycle**:
  - `solveTraverse()`: Resolves layout and updates positions recursively before rendering (`[panel.h:122]()`).
  - `paintTraverse()` / `paintTraverse(bool repaint)`: Handles visibility checks, background painting (`paintBackground()`), border rendering, child traversal, and foreground painting (`paint()`) (`[panel.h:123-124]`, `[panel.h:146-149]()`).

```mermaid
graph TD
    Start["Panel::repaint()"] --> SetFlag["pendingRepaint = true"]
    SetFlag --> Invalidate["surfaceBase->invalidate(this)"]
    Invalidate --> Signal["fire RepaintSignals"]

    Traverse["SurfaceBase Render Loop"] --> Solve["Panel::solveTraverse()"]
    Solve --> Paint["Panel::paintTraverse()"]
    Paint --> CheckVis{isVisible?}
    CheckVis -- Yes --> PaintBg["paintBackground()"]
    PaintBg --> PaintSelf["paint()"]
    PaintSelf --> PaintChildren["Traverse & Paint Children"]
    CheckVis -- No --> Skip["Skip Rendering"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style SetFlag fill:none,stroke:#000,stroke-width:2px
    style Invalidate fill:none,stroke:#000,stroke-width:2px
    style Signal fill:none,stroke:#000,stroke-width:2px
    style Traverse fill:none,stroke:#000,stroke-width:2px
    style Solve fill:none,stroke:#000,stroke-width:2px
    style Paint fill:none,stroke:#000,stroke-width:2px
    style CheckVis fill:none,stroke:#000,stroke-width:2px
    style PaintBg fill:none,stroke:#000,stroke-width:2px
    style PaintSelf fill:none,stroke:#000,stroke-width:2px
    style PaintChildren fill:none,stroke:#000,stroke-width:2px
    style Skip fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Repaint Scheduling and `paintTraverse` Execution Flow.*

**Sources:**
- `panel.h` [panel.h:122-124](), [panel.h:146-149]()
- `panel.cpp` [panel.cpp:99-116]()

---

## Input Routing and Hit Testing

Input events (mouse clicks, movement, keypresses) are routed through the panel hierarchy using hit testing routines:
- `isWithin(int x, int y)`: Converts screen coordinates to local space and checks if they fall within the panel's dimensions (`[panel.cpp:237-242]()`).
- `isWithinTraverse(int x, int y)`: Recursively checks child panels in reverse order (top-most children first) to determine which visible panel encapsulates the given coordinate (`[panel.cpp:244-259]()`).
- `InputSignal` objects can be attached to panels via `addInputSignal()` to intercept input events independently of subclass overrides (`[panel.cpp:217-225]()`).

```mermaid
graph TD
    InputEvent["App Mouse Event / Hit Test"] --> RootTest["Panel::isWithinTraverse(x, y)"]
    RootTest --> CheckVisible{isVisible & isWithin?}
    CheckVisible -- Yes --> CheckChildren["Iterate children backwards (top-most first)"]
    CheckChildren --> ChildHit{Child hit?}
    ChildHit -- Yes --> ReturnChild["Return Child Panel"]
    ChildHit -- No --> ReturnSelf["Return Current Panel"]
    CheckVisible -- No --> ReturnNull["Return nullptr"]

    style InputEvent fill:none,stroke:#000,stroke-width:2px
    style RootTest fill:none,stroke:#000,stroke-width:2px
    style CheckVisible fill:none,stroke:#000,stroke-width:2px
    style CheckChildren fill:none,stroke:#000,stroke-width:2px
    style ChildHit fill:none,stroke:#000,stroke-width:2px
    style ReturnChild fill:none,stroke:#000,stroke-width:2px
    style ReturnSelf fill:none,stroke:#000,stroke-width:2px
    style ReturnNull fill:none,stroke:#000,stroke-width:2px
```
*Figure 4: Input Hit Testing via `Panel::isWithinTraverse`.*

**Sources:**
- `panel.h` [panel.h:66-67](), [panel.h:174]()
- `panel.cpp` [panel.cpp:217-225](), [panel.cpp:237-259]()

---

# Page: Signals and Event Handlers

# Signals and Event Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [signals.cpp](signals.cpp)
- [signals.h](signals.h)

</details>



## Purpose and Scope

The Signals and Event Handlers module establishes the decoupled event-subscription architecture in FreeVGUI. Defined primarily in `[signals.h]`, this subsystem provides abstract interface contracts—such as `ActionSignal`, `InputSignal`, and `TickSignal`—allowing UI components, panels, and frames to broadcast user interactions, state changes, and lifecycle events to registered observers without creating hard dependencies between senders and receivers. Additionally, FreeVGUI introduces modern C++ lambda adapters and helper factory functions to reduce boilerplate when subscribing to these events.

Sources: `[signals.h:4-211]()`

---

## Core Signal Interfaces

FreeVGUI defines a variety of abstract base classes representing different categories of events. Implementers inherit from these interfaces and override their pure virtual methods to handle specific notifications.

- **`ActionSignal`**: Notifies listeners when a command action is triggered by a panel (e.g., clicking a button). Contains the pure virtual function `actionPerformed( Panel * )`. [signals.h:15-18]()
- **`ChangeSignal`**: Signals general value modifications within a widget, exposing `valueChanged( Panel * )`. [signals.h:20-23]()
- **`FocusChangeSignal`**: Tracks focus acquisition or loss via `focusChanged( bool, Panel * )`. [signals.h:25-28]()
- **`FrameSignal`**: Handles window-level lifecycle events like closing or minimizing through `closing( Frame * )` and `minimizing( Frame *, bool )`. [signals.h:30-34]()
- **`InputSignal`**: Comprehensive input handling interface covering mouse motion, clicks, wheel scrolling, key presses, text typing, and key focus ticking. [signals.h:36-49]()
- **`IntChangeSignal`**: Specialized change notification for integer-valued controls using `intChanged( int, Panel * )`. [signals.h:51-54]()
- **`RepaintSignal`**: Internal notification interface (`panelRepainted( Panel * )`) referenced via dynamic arrays (`Dar<>`) for rendering updates. [signals.h:56-59]()
- **`TickSignal`**: Periodic update notification via `ticked()`. [signals.h:61-64]()

```mermaid
graph TD
    BaseSignal["Signal Interfaces"] --> ActionSignal["ActionSignal: actionPerformed"]
    BaseSignal --> ChangeSignal["ChangeSignal: valueChanged"]
    BaseSignal --> FocusSignal["FocusChangeSignal: focusChanged"]
    BaseSignal --> FrameSignal["FrameSignal: closing / minimizing"]
    BaseSignal --> InputSignal["InputSignal: mouse & key events"]
    BaseSignal --> IntSignal["IntChangeSignal: intChanged"]
    BaseSignal --> RepaintSignal["RepaintSignal: panelRepainted"]
    BaseSignal --> TickSignal["TickSignal: ticked"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Taxonomy of core signal interfaces mapping to their respective virtual methods.*

Sources: `[signals.h:15-64]()`

---

## FreeVGUI Lambda Extensions and Adapters

To bridge traditional VGUI pointer-to-interface patterns with modern C++ lambdas, FreeVGUI provides templated adapter classes and inline factory functions. These templates wrap arbitrary callables (`F`) into concrete signal implementations.

- **Lambda Wrappers**: `LambdaActionSignal`, `LambdaChangeSignal`, `LambdaIntChangeSignal`, `LambdaFocusChangeSignal`, `LambdaRepaintSignal`, and `LambdaTickSignal` inherit from their respective signal base classes and forward incoming callbacks to stored function objects or lambdas. [signals.h:68-192]()
- **Factory Functions**: Helper functions such as `makeActionHandler()`, `makeChangeHandler()`, `makeIntChangeHandler()`, `makeFocusChangeHandler()`, `makeRepaintHandler()`, and `makeTickHandler()` instantiate and return heap-allocated lambda signal adapters. [signals.h:68-192]()
- **`InputSignalAdapter`**: A convenience base class that provides empty default implementations for all methods in `InputSignal`, allowing developers to override only the specific input events they care about without writing stubs for every virtual callback. [signals.h:194-208]()

```mermaid
graph TD
    ClientCode["Client Code / Lambda"] -->|Calls| Factory["makeActionHandler(F func)"]
    Factory -->|Instantiates| LambdaAdapter["LambdaActionSignal<F>"]
    LambdaAdapter -->|Inherits| ActionSignal["ActionSignal"]
    ActionSignal -->|Dispatches via| Panel["Panel Event Routing"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Data flow and instantiation path for lambda-based signal handling.*

Sources: `[signals.h:68-208]()`

---

# Page: Layout, Scheme and BuildGroup

# Layout, Scheme and BuildGroup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buildgroup.cpp](buildgroup.cpp)
- [buildgroup.h](buildgroup.h)
- [controls/frame.h](controls/frame.h)
- [controls/header.h](controls/header.h)
- [controls/image.h](controls/image.h)
- [controls/list.h](controls/list.h)
- [layout.cpp](layout.cpp)
- [layout.h](layout.h)
- [scheme.cpp](scheme.cpp)
- [scheme.h](scheme.h)

</details>



## Purpose and Scope
This page details the architectural design and implementation of layout managers, color/font schemes, and the interactive editing support system within FreeVGUI. It covers the layout hierarchy (`layout.h` and `layout.cpp`), the centralized theme and lookup mechanism (`scheme.h` and `scheme.cpp`), and the runtime UI editing and prototyping framework provided by `BuildGroup` (`buildgroup.h` and `buildgroup.cpp`).

---

## 1. Layout Managers

FreeVGUI uses layout manager classes derived from the base `Layout` class to automate the positioning and sizing of child panels within parent containers.

### Core Layout Classes
* **`Layout`**: The abstract base class defining the standard interface for layout calculators [layout.h:13-18](). Its virtual method `performLayout()` accepts a pointer to a `Panel` [layout.h:17]() and performs no operations by default [layout.cpp:151-158]().
* **`LayoutInfo`**: An abstract interface providing layout-specific metadata for individual panels via `getThis()` [layout.h:21-25]().
* **`BorderLayout`**: Arranges child panels along four borders (`TOP`, `BOTTOM`, `LEFT`, `RIGHT`) and a remaining `CENTER` area [layout.h:28-38](). It utilizes a private subclass `BorderLayoutInfo` to store alignment rules per child [layout.cpp:10-19](). `BorderLayout::performLayout()` computes maximum dimensions along each boundary and distributes available space accordingly [layout.cpp:35-99]().
* **`FlowLayout`**: Arranges child panels in a single horizontal sequence separated by a specified horizontal gap (`horizontalGap`) [layout.h:41-49](), [layout.cpp:101-119]().
* **`StackLayout`**: Arranges child panels vertically in a stack separated by a vertical gap (`verticalGap`), optionally adjusting child widths to match the parent via `fitWide` [layout.h:52-61](), [layout.cpp:121-149]().

```mermaid
graph TD
  Panel["Panel"] -->|"{has layout}"| LayoutBase["Layout"]
  LayoutBase --> BorderLayout["BorderLayout"]
  LayoutBase --> FlowLayout["FlowLayout"]
  LayoutBase --> StackLayout["StackLayout"]
  BorderLayout -->|"{uses}"| BorderLayoutInfo["BorderLayoutInfo"]
```
Sources: [layout.h:13-61](), [layout.cpp:10-149]()

---

## 2. Schemes (Colors, Fonts, Cursors)

The `Scheme` class provides centralized management and lookup for color palettes, font configurations, and cursor references across the application UI [scheme.h:14-59]().

### Scheme Categories
* **`SchemeColor`**: Defines standard color identifiers including `SC_BLACK`, `SC_WHITE`, primary ramps (`SC_PRIMARY1` through `SC_PRIMARY3`), secondary ramps (`SC_SECONDARY1` through `SC_SECONDARY3`), and user-defined colors [scheme.h:17-29]().
* **`SchemeFont`**: Defines font slots such as `SF_PRIMARY1`, `SF_PRIMARY2`, `SF_PRIMARY3`, and `SF_SECONDARY` [scheme.h:31-39]().
* **`SchemeCursor`**: Maps cursor requirements directly to default system cursor types (`Cursor::DefaultCursor`) [scheme.h:41-45]().

The default constructor initializes standard desktop colors, maps `Arial`, `FixedSys`, and `Marlett` fonts to scheme font slots, and sets up cursor bindings [scheme.cpp:10-33](). Mutators and accessors (`setColor()`, `getColor()`, `setFont()`, `getFont()`, `setCursor()`, `getCursor()`) manage internal arrays for these resources [scheme.cpp:35-71]().

```mermaid
graph TD
  SchemeManager["Scheme"] --> Colors["colors[SC_COUNT][4]"]
  SchemeManager --> Fonts["fonts[SF_COUNT]"]
  SchemeManager --> Cursors["cursors[SCU_COUNT]"]
  Colors --> SchemeColorEnum["SchemeColor"]
  Fonts --> SchemeFontEnum["SchemeFont"]
  Cursors --> SchemeCursorEnum["SchemeCursor"]
```
Sources: [scheme.h:14-59](), [scheme.cpp:10-71]()

---

## 3. BuildGroup and Interactive Editing

`BuildGroup` provides interactive layout editing, resizing, snapping, and property serialization support for panels at runtime [buildgroup.h:16-57]().

### Key Mechanisms
* **Snapping**: `applySnap( Panel *p )` aligns panel positions and dimensions to grid boundaries defined by `snapX` and `snapY` [buildgroup.cpp:75-88]().
* **Clipboard Serialization**: `copyPropertiesToClipboard()` iterates over registered panels, gathers persistence text via `getPersistanceText()`, concatenates them, and pushes the payload to the system clipboard [buildgroup.cpp:56-73]().
* **Input Routing & Dragging**: `mousePressed()`, `cursorMoved()`, and `mouseReleased()` handle resizing and moving panels interactively while updating mouse capture states (`App::setMouseCapture()`) [buildgroup.cpp:102-165](). Right-clicking creates new child `Label` widgets dynamically [buildgroup.cpp:125-136]().
* **Keyboard Adjustments**: `keyTyped()` handles nudge commands using arrow keys (with or without `SHIFT` for resizing) and triggers clipboard copying on `Ctrl+C` [buildgroup.cpp:172-215]().
* **Cursor Selection**: `getCursor()` evaluates relative mouse coordinates inside a panel bounds to return appropriate sizing cursors (`sizeNwSeCursor`, `sizeWeCursor`, etc.) [buildgroup.cpp:217-236]().

```mermaid
graph TD
  UserEvent["User Input"] -->|mousePressed| HandlePress["BuildGroup::mousePressed"]
  UserEvent -->|cursorMoved| HandleMove["BuildGroup::cursorMoved"]
  UserEvent -->|keyTyped| HandleKey["BuildGroup::keyTyped"]
  HandleMove --> Snap["BuildGroup::applySnap"]
  HandleKey --> Snap
  HandlePress --> Capture["App::setMouseCapture"]
  HandleKey -->|Ctrl+C| Clipboard["BuildGroup::copyPropertiesToClipboard"]
```
Sources: [buildgroup.h:16-57](), [buildgroup.cpp:13-236]()

---

# Page: Rendering and Resources

# Rendering and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image.cpp](image.cpp)
- [input.cpp](input.cpp)
- [surface.cpp](surface.cpp)
- [surface.h](surface.h)
- [vgui.cpp](vgui.cpp)

</details>



## Purpose and Scope

The Rendering and Resources subsystem forms the graphics and asset pipeline of FreeVGUI. It bridges abstract UI components with underlying platform display contexts, managing drawing primitives, windows, framebuffers, textures, font rasterization, and binary asset streams. 

As a parent page, this section provides a high-level architectural overview of the drawing stack. For deeper technical details, consult the following child pages:
- [Surface Abstraction](#3.1) — Details on `SurfaceBase`/`Surface`, texture tables, video modes, emulated software cursors, and drawing primitives.
- [Images, Bitmaps and Borders](#3.2) — Details on `Color`, `Image`, `Bitmap`, TGA decoding, text wrapping, and borders.
- [Font System](#3.3) — Details on font wrappers, platform font backends, font caching, and ABC metrics.
- [Streams and File Images](#3.4) — Details on stream abstractions (`InputStream`, `DataInputStream`, `FileInputStream`) and file loaders.

---

## Rendering Stack Architecture

The rendering pipeline is split into platform-agnostic management and platform-specific drawing surfaces. Panels invoke drawing commands through a current `Surface` or `SurfaceBase` context, which handles clipping, scissoring, and texture binding.

```mermaid
graph TD
    Panel[Panel] -->|draws via| SurfaceBase[SurfaceBase]
    SurfaceBase -->|implemented by| Surface[Surface]
    Surface -->|uses| TextureTable[Texture Table]
    Panel -->|renders| Image[Image / Bitmap]
    Bitmap -->|uploads via| Surface
    Font[Font] -->|rasterizes via| BaseFontPlat[BaseFontPlat]
    
    subclass SurfaceBase,Surface,Bitmap,BaseFontPlat codeEntity;
```
*Sources: [surface.h:18-69](), [surface.cpp:16-145](), [image.cpp:80-269]()*

---

## 3.1 Surface Abstraction

The surface abstraction layer defines the contract between the VGUI panel tree and the native or emulated windowing environment. `SurfaceBase` provides common utility routines, such as mode enumeration buffers and emulated software cursor management [surface.h:18-69](). Concrete subclasses like `Surface` implement platform-dependent behavior, window manipulation, and context switching [surface.h:72-114]().

Surfaces also maintain a texture cache and handle primitive drawing operations such as filled rectangles, outlined boxes, and textured quads [surface.h:52-61](). When native hardware acceleration or specific platform integrations (such as Xash3D-FWGS) are active, `Surface` translates these high-level drawing requests into native graphics calls.

For details, see [Surface Abstraction](#3.1).

Sources: [surface.h:18-114](), [surface.cpp:16-318]()

---

## 3.2 Images, Bitmaps and Borders

Visual assets and color definitions are managed through the `Color`, `Image`, and `Bitmap` classes [image.cpp:15-294](). The `Color` class encapsulates RGBA values and supports dynamic color lookups via the application scheme [image.cpp:15-65](). 

The base `Image` class provides a positioning and transformation context for rendering primitives relative to an origin [image.cpp:80-230](). Inheriting from `Image`, the `Bitmap` class manages raw pixel buffers (`rgbaData`), automatically uploading them as hardware textures on demand via the active surface interface [image.cpp:231-269](). Additionally, `BitmapTGA` provides direct parsing of Truevision TGA files from input streams [image.cpp:296-332]().

For details, see [Images, Bitmaps and Borders](#3.2).

Sources: [image.cpp:15-332]()

---

## 3.3 Font System

Text rendering relies on a robust font wrapper and platform-specific backends (`BaseFontPlat`). Fonts manage character metrics—including ABC widths for proper kerning and spacing—and maintain glyph caches to optimize text drawing performance. 

When native platform font rasterization is unavailable or disabled, fallback implementations like `StubFontPlat` ensure graceful degradation, alongside support for legacy bitmap fonts.

For details, see [Font System](#3.3).

Sources: [surface.cpp:10-12]()

---

## 3.4 Streams and File Images

Asset loading throughout FreeVGUI—including fonts, TGA images, and configuration data—is decoupled from direct filesystem access by an input stream hierarchy. `InputStream` defines the abstract stream interface, extended by `DataInputStream` for endian-aware primitive reading and `FileInputStream` for disk access. 

`FileImage` and associated loaders utilize these streams to instantiate bitmaps and resource data uniformly across all platforms.

For details, see [Streams and File Images](#3.4).

Sources: [image.cpp:9-10](), [image.cpp:296-306]()

---

# Page: Surface Abstraction

# Surface Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input.cpp](input.cpp)
- [surface.cpp](surface.cpp)
- [surface.h](surface.h)

</details>



### Purpose and Scope
This page documents the surface abstraction layer in FreeVGUI, which serves as the core bridge between the framework's panel hierarchy and platform-specific windowing and rendering contexts. It covers the abstract base class `SurfaceBase`, the concrete implementation `Surface`, video mode enumeration, the static texture management table, the emulated software cursor mechanism, and drawing primitives.

Sources: `surface.h:1-118`, `surface.cpp:1-318`

---

### Class Hierarchy and Core Structures

The surface abstraction separates platform-independent window/surface management from concrete windowing backends through two primary classes:
- `SurfaceBase`: An abstract base class defined in `surface.h:18-69` that manages the root panel (`rootPanel`), pending buffer swaps (`pendingSwap`), video modes (`modes`), and the emulated software cursor (`softwareCursor`).
- `Surface`: A concrete subclass defined in `surface.h:72-114` that implements platform-dependent operations such as popups, window titles, full-screen toggles, texture binding, and context creation via `SurfacePlat`.

Structure sizes are statically asserted using `CHECK_STRUCT_SIZE` macros to ensure ABI compatibility with VGUI1 layouts (`surface.h:70`, `surface.h:115`).

```mermaid
classDiagram
    direction TB
    class SurfaceBase {
        #bool pendingSwap
        #App* app
        #Panel* rootPanel
        #Dar<char*> modes
        #ImagePanel* softwareCursor
        #Cursor* cursor
        +getPanel() Panel*
        +requestSwap() void
        +resetModeInfo() void
        +getModeInfoCount() int
        +getModeInfo(int i, int &w, int &h, int &bpp) bool
        +setEmulatedCursorVisible(bool visible) void
        +setEmulatedCursorPos(int x, int y) void
        +setTitle(const char*)* void
        +setFullscreenMode(int, int, int)* bool
        +createPopup(Panel*)* void
    }
    class Surface {
        -SurfacePlat* impl
        -bool ownPendingSwap
        -Panel* ownRootPanel
        -Dar<char*> ownModes
        +setTitle(const char*) override
        +setFullscreenMode(int w, int h, int bpp) override
        +setWindowedMode() override
        +createNewTextureID() override
        +drawFilledRect(int, int, int, int) override
        +drawSetTexture(int id) override
        +createPlat() bool
        +recreateContext() bool
    }
    SurfaceBase <|-- Surface : inherits
    Surface --> SurfacePlat : uses
```
*Figure 1: Class hierarchy bridging abstract interface `SurfaceBase` to concrete implementation `Surface` and platform structure `SurfacePlat`.*

Sources: `surface.h:18-116`, `surface.cpp:16-145`

---

### Video Mode Management

`SurfaceBase` maintains an internal dynamic array of mode strings (`modes`) using the `Dar<char *>` container (`surface.h:45`). Video modes are parsed and queried via standard helper methods:
- `resetModeInfo()` clears existing entries (`surface.cpp:38-41`).
- `addModeInfo(int w, int h, int bpp)` formats resolution and bit-depth strings (`640x480x16`) and stores them (`surface.cpp:63-69`).
- `getModeInfo(int i, int &w, int &h, int &bpp)` parses stored entries using `sscanf` (`surface.cpp:48-56`).
- `Surface::getModeInfoCount()` prepopulates standard resolutions before returning the count (`surface.cpp:153-160`).

Sources: `surface.h:45`, `surface.cpp:38-69`, `surface.cpp:153-160`

---

### Texture Table Management

FreeVGUI implements a static texture caching mechanism inside `surface.cpp` to track texture identifiers, widths, and heights without relying on direct hardware context bindings in the base stubs.

- `Texture`: Internal class holding `id`, `wide`, and `tall` (`surface.cpp:113-117`).
- `staticTexture`: A fixed-size array of 128 `Texture` elements (`surface.cpp:120`).
- `staticTextureCurrent`: Pointer tracking the currently bound texture (`surface.cpp:119`).
- `staticGetTextureById(int id)`: Looks up a texture by its integer ID, optimizing for consecutive access to the current texture (`surface.cpp:123-137`).
- `Surface::createNewTextureID()`: Generates unique texture handles starting from a magic base index (`0xa8c`) (`surface.cpp:204-208`).
- `Surface::drawSetTextureRGBA(int id, const char *rgba, int w, int h)`: Allocates or updates a texture entry in `staticTexture` (`surface.cpp:243-258`).
- `Surface::drawSetTexture(int id)`: Updates `staticTextureCurrent` (`surface.cpp:260-263`).

```mermaid
flowchart TD
    A["Surface::createNewTextureID"] --> B["StaticBindIndexIncrement"]
    C["Surface::drawSetTextureRGBA"] --> D["staticGetTextureById"]
    D -->|Found| E["Update Texture wide/tall"]
    D -->|Not Found| F["Allocate new Texture in staticTexture[]"]
    G["Surface::drawSetTexture"] --> H["Set staticTextureCurrent pointer"]
```
*Figure 2: Data flow for texture creation, lookup, and binding in the static texture table.*

Sources: `surface.cpp:113-137`, `surface.cpp:204-208`, `surface.cpp:243-263`

---

### Emulated Software Cursor

When hardware cursor capabilities are bypassed or unsupported, `SurfaceBase` manages an emulated software cursor using an internal `ImagePanel` instance (`surface.h:46`).

- Initialization: `softwareCursor` is created as a child of the root panel and initialized as invisible (`surface.cpp:19-26`).
- Cursor Shape: `Surface::setCursor(Cursor *newCursor)` retrieves the `Bitmap` from the given `Cursor` object and assigns it to `softwareCursor` (`surface.cpp:296-309`). `Cursor` objects encapsulate either default system shapes or user-defined bitmaps with hotspot offsets (`input.cpp:9-46`).
- Positioning: `SurfaceBase::setEmulatedCursorPos(int x, int y)` converts screen coordinates to local panel coordinates, accounts for cursor hotspot offsets, brings `softwareCursor` to the front of the child list, and updates its position (`surface.cpp:81-97`).

Sources: `surface.h:46`, `surface.cpp:19-26`, `surface.cpp:76-97`, `surface.cpp:296-309`, `input.cpp:9-46`

---

### Drawing Primitives

`SurfaceBase` defines a comprehensive set of pure virtual drawing hooks that are stubbed or implemented in `Surface` (`surface.h:52-68`). These primitives handle color configuration, geometric rendering, text output, and clipping matrices:

- Color and State: `drawSetColor` (`surface.cpp:210`), `drawSetTextColor` (`surface.cpp:231`), `drawSetTextFont` (`surface.cpp:226-229`).
- Geometry: `drawFilledRect` (`surface.cpp:214`), `drawOutlinedRect` (composed using filled rectangle segments) (`surface.cpp:218-224`), `drawTexturedRect` (`surface.cpp:265`).
- Text Rendering: `drawSetTextPos` (`surface.cpp:235`), `drawPrintText` (`surface.cpp:239`).
- Context Matrix and Insets: `pushMakeCurrent` and `popMakeCurrent` manage panel rendering contexts and clipping rectangles (`surface.cpp:315`).

Sources: `surface.h:52-68`, `surface.cpp:210-267`, `surface.cpp:315-318`

---

# Page: Images, Bitmaps and Borders

# Images, Bitmaps and Borders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/image.cpp](controls/image.cpp)
- [controls/table.h](controls/table.h)
- [font.h](font.h)
- [image.cpp](image.cpp)
- [image.h](image.h)
- [vgui.cpp](vgui.cpp)

</details>



## Purpose and Scope
This document covers the technical implementation of FreeVGUI's visual primitives, including color resolution, base image rendering abstractions, bitmap management, TGA decoding, text-image wrapping, and border variants used for panel styling and decorations. 

Sources: `[image.h:1-222]()`, `[image.cpp:1-332]()`

---

## 1. Color Management & Scheme Resolution (`Color`)

The `Color` class manages RGBA color values either directly through explicit user channels or indirectly via theme-dependent scheme color enumeration references (`Scheme::SchemeColor`) [image.h:15-35](). 

When a `Color` is initialized with a `Scheme::SchemeColor`, the actual color components are dynamically resolved at draw time by querying the active application scheme via `App::getInstance()->getScheme()->getColor(...)` [image.cpp:26-64]().

```mermaid
classDiagram
    direction TB
    class Color {
        -unsigned char rgba[4]
        -Scheme::SchemeColor schemeColor
        +Color()
        +Color(int r, int g, int b, int a)
        +Color(Scheme::SchemeColor sc)
        +setColor(int r, int g, int b, int a)
        +setColor(Scheme::SchemeColor sc)
        +getColor(int &r, int &g, int &b, int &a)
        +operator[](int i) int
    }
```
*Diagram 1: The `Color` class structure and scheme-resolution mechanics.*

Sources: `[image.h:15-36]()`, `[image.cpp:15-78]()`

---

## 2. Base Image Abstraction (`Image`)

`Image` serves as the abstract base class for all renderable graphic components within FreeVGUI [image.h:38-80](). It tracks an internal coordinate origin (`origin[2]`), dimensions (`size[2]`), an associated drawing `Panel*`, and an overlay `Color` [image.h:75-78]().

The rendering lifecycle is initiated by calling `doPaint(Panel *p)`, which sets the active panel context, invokes the virtual `paint(Panel *p)` method, and safely clears the panel context upon completion [image.cpp:224-229](). `Image` proxies low-level drawing commands (such as `drawFilledRect`, `drawOutlinedRect`, and `drawPrintText`) directly to the target `Panel`, automatically translating local coordinates by the image's `origin` offset [image.cpp:121-217]().

```mermaid
graph TD
    A["Panel::paint()"] --> B["Image::doPaint(Panel *p)"]
    B --> C["Image::paint(Panel *p)"]
    C --> D["Image::drawFilledRect()"]
    D --> E["Panel::drawFilledRect()"]
```
*Diagram 2: Image rendering data flow and panel command forwarding.*

Sources: `[image.h:38-80]`, `[image.cpp:80-230]()`

---

## 3. Raster Bitmaps and TGA Decoding (`Bitmap`, `BitmapTGA`)

`Bitmap` inherits from `Image` and manages raw uncompressed RGBA pixel buffers (`rgbaData`) [image.h:82-98](). 

During the paint phase, `Bitmap` lazily allocates a texture ID via the panel's `SurfaceBase` interface if one has not yet been assigned (`createNewTextureID()`) [image.cpp:244-248](). It uploads the raw buffer data to the rendering backend once via `drawSetTextureRGBA` and caches the `uploaded` state [image.cpp:250-254](). Subsequent frames bind the cached texture ID and draw a textured rectangle [image.cpp:262-268]().

`BitmapTGA` extends `Bitmap` to parse Truevision TGA files directly from an `InputStream` using a `DataInputStream` wrapper [image.h:101-107](), [image.cpp:296-332]().

```mermaid
classDiagram
    direction TB
    class Image {
        #int origin[2]
        #int size[2]
        +doPaint(Panel *p)
        #paint(Panel *p)*
    }
    class Bitmap {
        #unsigned char* rgbaData
        -int id
        -bool uploaded
        +paint(Panel *p) override
        #setSize(int wide, int tall) override
        #setRGBA(int x, int y, unsigned char r, unsigned char g, unsigned char b, unsigned char a)
    }
    class BitmapTGA {
        +BitmapTGA(InputStream *is, bool invertAlpha)
        -loadTGA(InputStream *is, bool invertAlpha) bool
    }
    Image <|-- Bitmap
    Bitmap <|-- BitmapTGA
```
*Diagram 3: Bitmap and TGA loading inheritance hierarchy.*

Sources: `[image.h:82-108]()`, `[image.cpp:231-332]()`

---

## 4. Text Wrapper (`TextImage`)

`TextImage` manages string rendering inside panels [image.h:110-139](). It maintains a dynamically allocated character buffer (`text`), a font size reference (`schemeFont` or direct `Font *`), and distinct text color attributes [image.h:132-138](). 

It supports querying both raw text dimensions (`getTextSize`) and wrapped dimensions (`getTextSizeWrapped`) [image.h:123-124](), bridging standard VGUI font metrics with layout components like labels and text controls.

Sources: `[image.h:110-139]()`

---

## 5. Borders and Structural Layout (`Border` Variants)

The `Border` class extends `Image` to provide bounding frames and interior padding (insets) for panels [image.h:141-161](). It overrides drawing methods to restrict or offset drawing operations within its defined inner margins (`inset[4]`) [image.h:150-155]().

FreeVGUI implements several specialized border variants for UI widget theming:
* **`BorderPair`**: Renders a combination of two distinct borders sequentially [image.h:163-174]().
* **`EtchedBorder`**: Renders an etched style inset frame [image.h:176-183]().
* **`LineBorder`**: Renders a uniform single-color or default-colored bounding stroke of configurable thickness [image.h:185-202]().
* **`LoweredBorder`**: Renders a standard depressed control border [image.h:203-210]().
* **`RaisedBorder`**: Renders a standard elevated button/panel border [image.h:212-220]().

```mermaid
classDiagram
    direction TB
    class Image {
        +doPaint(Panel *p)
    }
    class Border {
        #int inset[4]
        +setInset(int left, int top, int right, int bottom)
        +getInset(int &left, int &top, int &right, int &bottom)
    }
    class BorderPair {
        -Border* borders[2]
    }
    class EtchedBorder {
        +paint(Panel *p)
    }
    class LineBorder {
        -Color color
    }
    class LoweredBorder {
        +paint(Panel *p)
    }
    class RaisedBorder {
        +paint(Panel *p)
    }
    Image <|-- Border
    Border <|-- BorderPair
    Border <|-- EtchedBorder
    Border <|-- LineBorder
    Border <|-- LoweredBorder
    Border <|-- RaisedBorder
```
*Diagram 4: Border inheritance tree and structural variants.*

Sources: `[image.h:141-220]()`

---

# Page: Font System

# Font System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [font.cpp](font.cpp)
- [platform/common/font.cpp](platform/common/font.cpp)
- [platform/common/font.h](platform/common/font.h)

</details>



## Purpose and Scope

The Font System in FreeVGUI provides an ABI-compatible font abstraction layer mirroring Valve's VGUI1 library. It handles font loading, system-native font rasterization, bitmap-based font sheets, metric calculations (ABC widths), string size measurement, and font caching. When platform-specific font backends fail or are unavailable, the system falls back to a debugging stub font.

---

## 1. Core Font Wrapper and Interface

The primary user-facing class is `vgui::Font`, which wraps font properties and delegates rendering and metric queries to an underlying platform implementation (`BaseFontPlat`).

### `vgui::Font` and `vgui::BaseFontPlat`

*   `vgui::Font`: Manages font attributes (name, height, width, rotation, weight, styles) and holds a pointer to a backend implementation. It provides methods like `getCharRGBA()`, `getCharABCwide()`, and `getTextSize()`.
*   `vgui::BaseFontPlat`: A pure virtual interface defining the contract for all font rendering backends.

```cpp
class BaseFontPlat
{
public:
	virtual ~BaseFontPlat() {}
	virtual bool equals( const char *, int, int, float, int, bool, bool, bool, bool ) = 0;
	virtual void getCharRGBA( int, int, int, int, int, unsigned char * ) = 0;
	virtual void getCharABCwide( int ch , int &a, int &b, int &c ) = 0;
	virtual int getTall() = 0;
	virtual int getWide() = 0;
	virtual void drawSetTextFont( SurfacePlat* ) = 0;
};
```
*Sources: `platform/common/font.h:12-22`*

### Class Architecture Diagram

```mermaid
classDiagram
"Font" --> "BaseFontPlat" : "impl"
"BaseFontPlat" <|-- "FontPlat_Bitmap" : "inherits"
"BaseFontPlat" <|-- "StubFontPlat" : "inherits"

class "Font" {
    +char* name
    +int id
    +BaseFontPlat* impl
    +init(...)
    +getCharRGBA(...)
    +getCharABCwide(...)
    +getTextSize(...)
    +getPlat()
}

class "BaseFontPlat" {
    <<interface>>
    +equals(...) bool
    +getCharRGBA(...)
    +getCharABCwide(...)
    +getTall() int
    +getWide() int
    +drawSetTextFont(...)
}

class "FontPlat_Bitmap" {
    -char* name
    -unsigned char* bitmap
    -int cellWide
    -int cellTall
    -int charWidths[256]
    +Create(...)
    +loadFrom32BitTGA(...)
}

class "StubFontPlat" {
    -int tall
    -int scale
    -int wide
    +plot(...)
}
```
*Sources: `font.h` (implied via `font.cpp:160-258`), `platform/common/font.h:12-56`, `font.cpp:14-153*`

---

## 2. Platform Backends and Fallbacks

FreeVGUI supports multiple font rasterization strategies depending on whether raw bitmap data or system font families are requested.

### `FontPlat_Bitmap`
When a font is initialized with raw file data (e.g., from a TGA file stream), `FontPlat_Bitmap` parses a 32-bit TGA sheet containing 256 fixed-size side-by-side glyph cells.
*   **Data Layout:** A single row of 256 cells. Character `ch` pixel `(x, y)` is located at `bitmap[cellWide * ( ch + y * 256 ) + x]`.
*   **Loading:** `loadFrom32BitTGA()` reads the image stream, calculates cell dimensions (`cellWide = fileImage.m_Width / 256`), and flattens 32-bit color data into 1-byte coverage alpha values.

```cpp
bool FontPlat_Bitmap::loadFrom32BitTGA( FileImageStream *stream )
{
	FileImage fileImage;
	if( !Load32BitTGA( stream, &fileImage ))
		return false;
	cellWide = fileImage.m_Width / FONT_SHEET_CELLS;
	cellTall = fileImage.m_Height;
	// ...
}
```
*Sources: `platform/common/font.cpp:23-74`*

### `StubFontPlat`
When system font creation via `FontPlat_CreateSystem()` fails, `Font::init()` falls back to `StubFontPlat`. This debugging backend draws bordered boxes containing hexadecimal character number digits scaled to the requested font height.

```cpp
class StubFontPlat : public BaseFontPlat
{
public:
	StubFontPlat( const char *newName, int newTall, int newWide, float, int, bool, bool, bool, bool ) :
		tall( newTall ), scale( scaleFor( newTall )), wide( widthFor( newTall, newWide )) {}
    // ...
};
```
*Sources: `font.cpp:14-153`*

### Initialization and Resolution Flow Diagram

```mermaid
sequenceDiagram
participant "Font" as "Font::init"
participant "Cache" as "staticFontPlatDar"
participant "System" as "FontPlat_CreateSystem"
participant "Bitmap" as "FontPlat_Bitmap::Create"
participant "Stub" as "StubFontPlat"

"Font"->>"Font": "Check if pFileData is provided"
alt pFileData != nullptr
    "Font"->>"Bitmap": "FontPlat_Bitmap::Create(name, stream)"
    "Bitmap"-->>"Font": "Returns FontPlat_Bitmap*"
else pFileData == nullptr
    "Font"->>"Cache": "Search staticFontPlatDar for equals()"
    alt Match Found in Cache
        "Cache-->>"Font": "Reuse existing BaseFontPlat*"
    else No Match
        "Font"->>"System": "FontPlat_CreateSystem(...)"
        alt System Font Created Successfully
            "System-->>"Font": "Returns platform BaseFontPlat*"
        else System Font Creation Fails
            "Font"->>"Stub": "new StubFontPlat(...)"
            "Stub-->>"Font": "Returns StubFontPlat*"
        end
        "Font"->>"Cache": "addElement(impl)"
    end
end
```
*Sources: `font.cpp:170-210`*

---

## 3. Font Caching, ABC Metrics, and Measurements

### Global Caching (`staticFontPlatDar`)
To avoid redundant system font allocations, FreeVGUI caches instantiated platform font objects in a global dynamic array (`Dar<BaseFontPlat*>`).
*   `staticFontPlatDar`: Stores active font implementation pointers (`font.cpp:11`).
*   `vgui::Font_Reset()`: Clears the cache by resetting the array count (`font.cpp:155-158`).

### ABC Metrics
Glyph spacing is represented using ABC metrics via `getCharABCwide( int ch, int &a, int &b, int &c )`:
*   `a`: Pre-spacing (whitespace before the glyph ink bounds).
*   `b`: Glyph ink width.
*   `c`: Post-spacing (whitespace after the glyph ink bounds).
*   **Total Advance:** Sum of `a + b + c`.

### Text Measurement
`Font::getTextSize()` computes the bounding box width and height for null-terminated strings, accounting for newline characters (`\n`) and cumulative ABC widths:

```cpp
void Font::getTextSize( const char *str, int &wide, int &tall )
{
	wide = 0;
	tall = 0;

	if( !str )
		return;

	tall = getTall();

	for( int i = 0, xx = 0;; i++ )
	{
		char ch = str[i];
		if( !ch )
			break;
		if( ch == '\n' )
		{
			tall += getTall();
			xx = 0;
		}
		int a, b, c;
		getCharABCwide( ch, a, b, c );
		xx += a + b + c;

		if( xx > wide )
			wide = xx;
	}
}
```
*Sources: `font.cpp:222-252`*

---

## Summary of Key Font Functions

| Function / Class | File Path | Role |
| :--- | :--- | :--- |
| `Font::init()` | `font.cpp:170-210` | Resolves or instantiates font backends based on file streams or system parameters. |
| `Font::getTextSize()` | `font.cpp:222-252` | Calculates total pixel dimensions for multi-line text strings. |
| `FontPlat_Bitmap::loadFrom32BitTGA()` | `platform/common/font.cpp:23-74` | Decodes TGA font sheets into single-byte alpha coverage maps. |
| `StubFontPlat::getCharRGBA()` | `font.cpp:31-106` | Renders fallback debug boxes and character hex grids. |
| `vgui::Font_Reset()` | `font.cpp:155-158` | Purges the global font implementation cache. |

*Sources: `font.cpp:155-258`, `platform/common/font.cpp:23-143`*

---

# Page: Streams and File Images

# Streams and File Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/treefolder.h](controls/treefolder.h)
- [fileimage.cpp](fileimage.cpp)
- [fileimage.h](fileimage.h)
- [inputstream.cpp](inputstream.cpp)
- [inputstream.h](inputstream.h)

</details>



## Purpose and Scope
This page details the implementation of stream-based input abstractions (`InputStream`, `DataInputStream`, `FileInputStream`) and image loading utilities (`FileImage`, `FileImageStream`, and TGA decoders) within FreeVGUI. These components provide platform-agnostic file I/O and binary stream parsing essential for loading fonts, configuration schemes, and bitmap assets.

Sources: `[inputstream.h:1-76]()`, `[fileimage.h:1-106]()`

---

## 3.4.1 Stream Hierarchy and File Input

FreeVGUI abstracts input operations using an interface-based hierarchy. The base abstract class `InputStream` defines pure virtual methods for navigating and reading raw binary streams.

### Core Classes
* `InputStream`: Pure virtual base class declaring stream navigation (`seekStart`, `seekRelative`, `seekEnd`), size query (`getAvailable`), raw block reads (`readUChar`), and closure (`close`) [inputstream.h:12-22]().
* `FileInputStream`: Concrete implementation wrapping standard C `FILE` pointers (`FILE *fp`) to perform file-backed operations [inputstream.h:59-73]().
* `DataInputStream`: A decorator class inheriting virtually from `InputStream` that wraps another `InputStream` instance to provide convenience methods for reading typed primitives [inputstream.h:25-51]().

```mermaid
classDiagram
    direction TB
    class InputStream {
        <<interface>>
        +seekStart(bool &success)
        +seekRelative(int count, bool &success)
        +seekEnd(bool &success)
        +getAvailable(bool &success)
        +readUChar(bool &success)
        +readUChar(unsigned char *buf, int count, bool &success)
        +close(bool &success)
    }
    class FileInputStream {
        -FILE *fp
        +FileInputStream(const char *name, bool textmode)
        +seekStart(bool &success)
        +seekRelative(int count, bool &success)
        +seekEnd(bool &success)
        +getAvailable(bool &success)
        +readUChar(bool &success)
        +readUChar(unsigned char *buf, int count, bool &success)
        +close(bool &success)
        +close()
    }
    class DataInputStream {
        -InputStream *stream
        +DataInputStream(InputStream *)
        +readBool(bool &success)
        +readChar(bool &success)
        +readShort(bool &success)
        +readUShort(bool &success)
        +readInt(bool &success)
        +readUInt(bool &success)
        +readLong(bool &success)
        +readULong(bool &success)
        +readFloat(bool &success)
        +readDouble(bool &success)
        +readLine(char *str, int count, bool &success)
    }
    InputStream <|-- FileInputStream : "inherits"
    InputStream <|-- DataInputStream : "virtual inherits"
    DataInputStream --> InputStream : "wraps"
```
*Figure 1: Stream Class Hierarchy and Relationships.*

Sources: `[inputstream.h:12-73]()`

### Stream Implementation Details
`FileInputStream` translates stream requests to standard C library calls (`fopen`, `fread`, `fclose`), though certain operations like `getAvailable` return unsupported status (`success = false`) due to legacy VGUI1 quirks [inputstream.cpp:249-281](). 

`DataInputStream` acts as an adapter, delegating low-level byte reads to the underlying `InputStream` while providing typed wrappers for primitives such as `readShort`, `readInt`, `readFloat`, and newline-delimited string parsing via `readLine` [inputstream.cpp:8-215]().

Sources: `[inputstream.cpp:8-281]()`

---

## 3.4.2 Typed Data Decoding and Struct Sizing

`DataInputStream` supports parsing structured binary records and configuration tokens by reading primitive types sequentially. Memory layout compatibility is enforced via structure size assertions using `CHECK_STRUCT_SIZE` macros for both MSVC and alternative toolchains [inputstream.h:52-57]().

Sources: `[inputstream.h:25-57]`, `[inputstream.cpp:73-215]()`

---

## 3.4.3 File Images and TGA Decoders

Bitmap assets and font glyph textures are loaded into memory using the `FileImage` container and associated stream loaders [fileimage.h:9-31]() [fileimage.cpp:7-81]().

### Image Structures and Stream Interfaces
* `FileImage`: Stores bitmap dimensions (`m_Width`, `m_Height`) and a raw pixel data buffer (`m_pData`) [fileimage.h:9-31]().
* `TGAFileHeader`: Packed structure (`#pragma pack(push, 1)`) representing standard TGA headers used for parsing 32-bit images [fileimage.h:33-49]().
* `FileImageStream`: Abstract interface for sequential byte consumption during image parsing [fileimage.h:51-56]().
* `FileImageStream_Memory`: Concrete implementation of `FileImageStream` operating over a memory buffer (`void *pData`) [fileimage.h:58-99]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        MemStream["FileImageStream_Memory"] -->|ReadBytes| TGAFunc["Load32BitTGA"]
        TGAHeader["TGAFileHeader"] -->|ValidateHeader| TGAFunc
        TGAFunc -->|AllocateBuffer| ImgTarget["FileImage"]
        SaveFunc["Save32BitTGA"] -->|WriteRun| FileHandle["FileHandle_t"]
    end
    subgraph "Natural Language Space"
        MemoryBuffer["Memory Buffer Input"] --> MemStream
        ImageLoader["TGA Decoder"] --> TGAFunc
        OutputImage["Decoded Bitmap Structure"] --> ImgTarget
    end
```
*Figure 2: Data Flow from Memory Streams to Decoded File Images.*

Sources: `[fileimage.h:9-99]`, `[fileimage.cpp:7-121]()`

### TGA Loading and Compression
The `Load32BitTGA` function processes RLE-compressed 32-bit Truevision TGA files through a `FileImageStream` [fileimage.cpp:7-81](). It validates the header dimensions, pixel depth (32-bit), and image type (type 10 for RLE color-mapped/true-color images), then decodes packets into the target `FileImage` buffer [fileimage.cpp:13-78](). Conversely, `Save32BitTGA` serializes `FileImage` instances back into RLE-compressed TGA files via standard file handles [fileimage.cpp:91-121]().

Sources: `[fileimage.cpp:7-121]()`

---

# Page: Controls Library

# Controls Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buildgroup.h](buildgroup.h)
- [controls/frame.h](controls/frame.h)
- [controls/header.h](controls/header.h)
- [controls/image.h](controls/image.h)
- [controls/label.h](controls/label.h)
- [controls/list.h](controls/list.h)

</details>



The `controls/` directory houses the concrete user interface widgets built on top of the FreeVGUI core `Panel` system. These classes provide standard desktop elements like text labels [controls/label.h:13-57], input buttons, window frames [controls/frame.h:12-58], lists [controls/list.h:12-28], headers [controls/header.h:12-39], and image views [controls/image.h:12-20]. Widgets inherit from `Panel` either directly or through intermediate base classes, leveraging the event dispatch, layout, and rendering pipelines established in the core framework.

```mermaid
graph TD
    Panel["vgui::Panel"] --> Label["vgui::Label"]
    Panel --> Frame["vgui::Frame"]
    Panel --> HeaderPanel["vgui::HeaderPanel"]
    Panel --> ListPanel["vgui::ListPanel"]
    Panel --> ImagePanel["vgui::ImagePanel"]
    Label --> IntLabel["vgui::IntLabel"]
    Frame --> Client["Client Panel"]
```
*Figure 4.1: Widget Class Taxonomy spanning core Panel derivatives.*

Sources: `controls/label.h:13-71`, `controls/list.h:12-28`, `controls/frame.h:12-58`, `controls/image.h:12-22`, `controls/header.h:12-39`

---

## 4.1 Basic Widgets: Label, Button, ProgressBar

Basic widgets form the atomic building blocks of any VGUI interface. The `Label` class [controls/label.h:13-57] handles static text and image rendering with various alignment rules (`TOPLEFT`, `CENTER`, `BOTTOMRIGHT`), and can automatically fit its content dimensions via `contentFitted` [controls/label.h:38]. Specialized variations like `IntLabel` combine a label with `IntChangeSignal` to reflect numeric states [controls/label.h:60-70]. Other widgets in this category include buttons (`Button`, `CheckButton`, `RadioButton`) which manage interactive toggle and click states, and `ProgressBar` which visually represents completion percentages.

For details on text alignment, button state machines, and progress indicators, see [Basic Widgets: Label, Button, ProgressBar](#4.1).

Sources: `controls/label.h:13-71`

---

## 4.2 Text Input Controls

Text input controls provide editable text regions, multiline text areas, and embedded text-image renderers. Classes such as `TextEntry` and `TextPanel` manage user keyboard input, cursor positioning, text selection ranges, and horizontal/vertical scrolling within constrained viewport boundaries. `TextImage` coordinates individual character glyph rendering and string truncation.

For details on caret management, text selection, and editing mechanics, see [Text Input Controls](#4.2).

Sources: `controls/label.h:52-52`

---

## 4.3 Containers: Frames, Tabs, Scroll, Menus

Containers organize spatial layouts and manage groupings of child panels. The `Frame` class [controls/frame.h:12-58] provides top-level or internal window chrome complete with title bars, sizing grips, and title/minimizing/closing buttons [controls/frame.h:38-54]. Other essential containers include `TabPanel` for tabbed views, `ScrollBar` and `ScrollPanel` for overflow handling, and `Menu` / `ListPanel` [controls/list.h:12-28] for drop-down selections and vertical lists.

```mermaid
graph TD
    Frame["vgui::Frame"] --> TopGrip["topGrip"]
    Frame --> Client["client Panel"]
    Frame --> CloseBtn["closeButton"]
    ListPanel["vgui::ListPanel"] --> ScrollBar["scrollBar"]
    ListPanel --> ItemPanel["itemPanel"]
```
*Figure 4.2: Container and Window Structural Composition.*

For details on window decorations, tab flows, scroll views, and menus, see [Containers: Frames, Tabs, Scroll, Menus](#4.3).

Sources: `controls/frame.h:12-58`, `controls/list.h:12-28`

---

## 4.4 Data Views: Table, Header, TreeFolder

Data view controls present structured or hierarchical information. `TablePanel` handles tabular data cell rendering, inline editing, and row selection. `HeaderPanel` [controls/header.h:12-39] manages resizable column headers using interactive slider panels (`sliderPanels`, `sectionPanels`) and fires change signals when column boundaries are adjusted [controls/header.h:20-24, 30]. `TreeFolder` organizes collapsible hierarchical node trees.

For details on cell rendering, column resizing, and tree node management, see [Data Views: Table, Header, TreeFolder](#4.4).

Sources: `controls/header.h:12-39`

---

## 4.5 Dialogs and Wizards

Dialogs encapsulate modal or transient popup workflows. `MessageBox` provides standard alert and confirmation dialogs. `Wizard` and `WizardPanel` orchestrate multi-page sequential workflows, frequently utilized by configuration utilities such as `ConfigWizard`.

For details on dialog popups and multi-step wizard navigation, see [Dialogs and Wizards](#4.5).

Sources: `buildgroup.h:44-44`

---

## 4.6 Desktop Environment

The desktop environment module provides window management infrastructure mimicking a lightweight window manager. Components include `Desktop`, `TaskBar`, `TrayClock`, `DesktopIcon`, and `MiniApp` instances, allowing multiple application frames to run concurrently within the VGUI surface environment.

For details on taskbars, tray elements, and mini-application lifecycle management, see [Desktop Environment](#4.6).

Sources: `controls/frame.h:28-36`

---

# Page: Basic Widgets: Label, Button, ProgressBar

# Basic Widgets: Label, Button, ProgressBar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/button.cpp](controls/button.cpp)
- [controls/button.h](controls/button.h)
- [controls/label.cpp](controls/label.cpp)
- [controls/label.h](controls/label.h)
- [controls/progressbar.cpp](controls/progressbar.cpp)
- [controls/progressbar.h](controls/progressbar.h)

</details>



This page covers the core leaf widgets implemented in the FreeVGUI controls library: static labels (`Label`, `IntLabel`), interactive buttons (`Button`, `ToggleButton`, `CheckButton`, `RadioButton`), and segmented progress indicators (`ProgressBar`). These widgets serve as the fundamental building blocks for VGUI user interfaces, handling text/image layout computations, state machines for input handling, and custom rendering logic.

---

## 1. Label and Text/Image Alignment

The `Label` class inherits from `Panel` [controls/label.h:13]() and acts as the base container for displaying non-interactive text and images. It manages a `TextImage` object and an optional `Image` reference [controls/label.h:52-53]().

### Alignment and Layout Logic

Labels support a 9-point `Alignment` enumeration (`TOPLEFT`, `TOP`, `TOPRIGHT`, `LEFT`, `CENTER`, `RIGHT`, `BOTTOMLEFT`, `BOTTOM`, `BOTTOMRIGHT`) [controls/label.h:16-20]() governing both `textAlignment` and `contentAlignment` [controls/label.h:51]().

The layout calculations are centralized in `Label::computeAlignment()` [controls/label.cpp:190-305]():
1. Retrieves paint size via `getPaintSize()` [controls/label.cpp:193]() and text size via `getTextSize()` [controls/label.cpp:195]().
2. Computes dimensions for the optional `image` [controls/label.cpp:198-200]().
3. Determines relative positioning of text versus image based on `textAlignment` [controls/label.cpp:207-243]().
4. Calculates bounding boxes (`minX`, `minY`, `maxX`, `maxY`) encompassing both elements [controls/label.cpp:248-261]().
5. Applies `contentAlignment` to offset the combined content block within the parent panel's coordinate space [controls/label.cpp:263-304]().

`IntLabel` extends `Label` and implements `IntChangeSignal` to dynamically display and track integer values [controls/label.h:60]().

### Diagram: Label Architecture & Alignment

```mermaid
classDiagram
    direction TB
    class Panel {
        <<VGUI Core>>
    }
    class Label {
        +Image* image
        +TextImage* textImage
        +Alignment textAlignment
        +Alignment contentAlignment
        +computeAlignment()
        +paint()
        +setText()
        +setImage()
    }
    class IntLabel {
        +int value
        +setValue()
        +intChanged()
    }
    Panel <|-- Label
    Label <|-- IntLabel
    Label --> TextImage : "manages"
    Label --> Image : "optional"
```

Sources: `controls/label.h`, `controls/label.cpp`

---

## 2. Button State Machine and Derivations

The `Button` class extends `Label` [controls/button.h:32]() to provide click handling, visual states (`armed`, `selected`), action signaling, and border rendering [controls/button.h:59]().

### Button Controller Architecture

Input processing is delegated to a pluggable `ButtonController` interface [controls/button.h:13]() to support different interaction paradigms:
* **`MomentaryButtonController`**: Sets the button to `selected = true` on `mousePressed` and fires action signals and resets selection on `mouseReleased` [controls/button.cpp:10-44]().
* **`LatchingButtonController`**: Toggles the selection state and fires action signals immediately upon `mousePressed` [controls/button.cpp:47-69]().

```mermaid
classDiagram
    direction TB
    class ButtonController {
        <<interface>>
        +addSignals(Button*)
        +removeSignals(Button*)
    }
    class MomentaryButtonController {
        +mousePressed()
        +mouseReleased()
    }
    class LatchingButtonController {
        +mousePressed()
    }
    class Button {
        #bool armed
        #bool selected
        #ButtonGroup* buttonGroup
        #ButtonController* buttonController
        +setSelected(bool)
        +doClick()
        +fireActionSignal()
    }
    ButtonController <|-- MomentaryButtonController
    ButtonController <|-- LatchingButtonController
    Button o-- ButtonController : "delegates input"
    Label <|-- Button
```

Sources: `controls/button.h`, `controls/button.cpp`

### Button Groups and Specialized Toggle Controls

* **`ButtonGroup`**: Manages a collection of mutually exclusive buttons (such as radio buttons), ensuring that selecting one button automatically deselects others [controls/button.h:21-29](), [controls/button.cpp:141-155]().
* **`CheckButton` & `RadioButton`**: Inherit from `ToggleButton` [controls/button.h:75,85]() and override `paintBackground()` to render custom `CheckBoxImage` and `RadioButtonImage` instances [controls/button.cpp:72-139](). These icons utilize the Marlett font (`Scheme::SF_SECONDARY`) to draw classic Win95 sunken boxes, radio rings, and check/dot glyphs (`'g'`, `'c'`, `'a'`, `'h'`, etc.) [controls/button.cpp:83-138]().

---

## 3. Progress Bars

The `ProgressBar` widget inherits directly from `Panel` [controls/progressbar.h:11]() and provides a segmented linear indicator.

### Implementation Details

* **State Variables**: Tracks total segments via `segmentCount` and the current progress level via float `segmentsLit` [controls/progressbar.h:21-22]().
* **Rendering (`ProgressBar::paintBackground`)**:
  1. Fills the background with `Scheme::SC_SECONDARY2` [controls/progressbar.cpp:19-20]().
  2. Divides the available width into discrete segment boxes separated by gaps (`segmentGap = 2`) [controls/progressbar.cpp:22-23]().
  3. Fully paints integer-lit segments (`litSeg = (int)segmentsLit`) [controls/progressbar.cpp:24-32]().
  4. Renders a partial fractional segment if `segmentsLit` contains a fractional remainder, interpolating color intensity based on the remainder fraction [controls/progressbar.cpp:34-40]().
* **API**: `setProgress(float progress)` updates `segmentsLit` and triggers a panel repaint if the value has changed [controls/progressbar.cpp:43-50]().

```mermaid
sequenceDiagram
    participant User
    participant ProgressBar as ProgressBar [controls/progressbar.h:11]
    participant Surface as Surface [controls/surface.h]

    User->>ProgressBar: setProgress(float progress) [controls/progressbar.cpp:43]
    ProgressBar->>ProgressBar: segmentsLit = progress [controls/progressbar.cpp:47]
    ProgressBar->>ProgressBar: repaint() [controls/progressbar.cpp:48]
    Note over ProgressBar: paintBackground() invoked during traversal [controls/progressbar.cpp:13]
    ProgressBar->>Surface: drawFilledRect() for full segments [controls/progressbar.cpp:30]
    ProgressBar->>Surface: drawFilledRect() for fractional segment [controls/progressbar.cpp:39]
```

Sources: `controls/progressbar.h`, `controls/progressbar.cpp`

---

# Page: Text Input Controls

# Text Input Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/edit.cpp](controls/edit.cpp)
- [controls/edit.h](controls/edit.h)
- [controls/text.cpp](controls/text.cpp)
- [controls/text.h](controls/text.h)

</details>



This page details the text input, editing, and display widgets implemented in the `vgui` controls library, specifically `TextEntry`, `EditPanel`, `TextPanel`, and `TextGrid`. These components manage character streams, caret positioning, selection ranges, clipboard integration, and multi-line buffer layouts.

Sources: `controls/text.h`, `controls/text.cpp`, `controls/edit.h`, `controls/edit.cpp`

---

## 1. Single-Line Text Editing (`TextEntry`)

`TextEntry` is a single-line editable text control inheriting from `Panel` and `InputSignal` [controls/text.h:12](). It manages a dynamic character buffer (`Dar<char> line`), caret tracking, selection state, clipboard copy/paste operations, and password masking (`hideText`).

### Key Data Structures and Fields

* `Dar<char> line`: Dynamic array storing the character contents of the text entry [controls/text.h:54]().
* `int cursorPos`: Current character offset of the caret [controls/text.h:55]().
* `bool cursorBlink`, `hideText`: State flags for caret visibility toggle and password character masking (`'*'`) [controls/text.h:56]().
* `int selection[2]`: Start and end indices for text selection ranges (`-1` when unselected) [controls/text.h:59]().
* `Dar<ActionSignal*> actionSignals`: Registered action listeners notified when input actions commit [controls/text.h:60]().

### Core Implementation Methods

* `TextEntry::TextEntry(...)`: Initializes cursor, selection bounds, resets blink timers, and registers input/focus signals [controls/text.cpp:13-26]().
* `TextEntry::doInsertChar(char ch)`: Inserts a character at `cursorPos`, shifting subsequent characters right [controls/text.cpp:96-107]().
* `TextEntry::cursorToPixelSpace(int at)`: Computes horizontal pixel offset for a given character index using font ABC metrics (`getCharABCwide`) [controls/text.cpp:296-315]().
* `TextEntry::paintBackground()`: Renders text selection highlights, background fill, character sequence, and blinking caret [controls/text.cpp:201-252]().

### Diagram: TextEntry Operational Architecture

```mermaid
graph TD
    TextEntry["TextEntry (controls/text.h)"] --> LineData["Dar<char> line (controls/text.h)"]
    TextEntry --> CaretCtrl["Cursor & Selection (controls/text.cpp)"]
    CaretCtrl --> Insert["doInsertChar() (controls/text.cpp:96)"]
    CaretCtrl --> Backspace["doBackspace() (controls/text.cpp:109)"]
    CaretCtrl --> PixelMap["cursorToPixelSpace() (controls/text.cpp:296)"]
    TextEntry --> Clipboard["Clipboard Integration (controls/text.cpp)"]
    Clipboard --> Copy["doCopySelected() (controls/text.cpp:143)"]
    Clipboard --> Paste["doPaste() (controls/text.cpp:165)"]
```
Sources: `controls/text.h`, `controls/text.cpp`

---

## 2. Multi-Line Text Editing (`EditPanel`)

`EditPanel` provides a multi-line text editing environment supporting cursor navigation, line wrapping/splitting, line shifting, and blinking caret management [controls/edit.h:11]().

### Storage and Cursor Management

* `Dar<Dar<char>*> lines`: A dynamic array of dynamic character lines representing the document buffer [controls/edit.h:44]().
* `int cursorPos[2]`: Two-dimensional coordinate storing `[column, line]` indices [controls/edit.h:45]().
* `DefaultEditPanelSignal`: An internal `InputSignalAdapter` subclass translating mouse clicks, key events (arrows, backspace, delete, enter), and focus ticks into `EditPanel` editing actions [controls/edit.cpp:16-80]().

### Key Operations

* `EditPanel::doCursorInsertChar(char ch)`: Inserts a character into the active line buffer and shifts the column index [controls/edit.cpp:150-161]().
* `EditPanel::doCursorNewLine()`: Splits the current line at `cursorPos[0]`, creating a new line entry in `lines` [controls/edit.cpp:195-212]().
* `EditPanel::spatialCharOffsetBetweenTwoLines(...)`: Computes horizontal caret alignment when moving vertically across lines with differing lengths [controls/edit.h:50]().

### Diagram: EditPanel Event and Input Flow

```mermaid
graph TD
    InputAdapter["DefaultEditPanelSignal (controls/edit.cpp:16)"] -->|keyTyped| KeySwitch["Key Routing Switch (controls/edit.cpp:28)"]
    KeySwitch -->|KEY_ENTER| NewLine["EditPanel::doCursorNewLine() (controls/edit.cpp:195)"]
    KeySwitch -->|KEY_BACKSPACE| Backspace["EditPanel::doCursorBackspace() (controls/edit.cpp:163)"]
    KeySwitch -->|Character| Insert["EditPanel::doCursorInsertChar() (controls/edit.cpp:150)"]
    KeySwitch -->|KEY_UP / KEY_DOWN| VertNav["Vertical Navigation (controls/edit.cpp:89,103)"]
    VertNav --> Spatial["EditPanel::spatialCharOffsetBetweenTwoLines() (controls/edit.h:50)"]
```
Sources: `controls/edit.h`, `controls/edit.cpp`

---

## 3. Static and Grid Text Views (`TextPanel` and `TextGrid`)

Beyond editable fields, FreeVGUI provides read-only or grid-mapped text display controls.

### `TextPanel`

`TextPanel` wraps a `TextImage` object inside a standard `Panel` to render formatted or static text labels [controls/text.h:83]().

* `TextPanel::setText(const char*)`: Updates the underlying text image content [controls/text.h:87]().
* `TextPanel::setFont(...)`: Configures typeface via explicit `Font*` or scheme enumeration `Scheme::SchemeFont` [controls/text.h:88-89]().
* `TextPanel::getTextImage()`: Accesses the internal `TextImage` pointer for direct layout manipulation [controls/text.h:93]().

### `TextGrid`

`TextGrid` provides a fixed-dimension character grid buffer suited for console-like outputs or terminal emulation panels [controls/text.h:65]().

* `TextGrid::setGridSize(int w, int h)`: Allocates character storage grid dimensions [controls/text.h:69]().
* `TextGrid::printf(const char*, ...)`: Formats and writes text directly into the coordinate-mapped grid [controls/text.h:73]().

Sources: `controls/text.h`

---

# Page: Containers: Frames, Tabs, Scroll, Menus

# Containers: Frames, Tabs, Scroll, Menus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/frame.cpp](controls/frame.cpp)
- [controls/list.cpp](controls/list.cpp)
- [controls/menu.cpp](controls/menu.cpp)
- [controls/menu.h](controls/menu.h)
- [controls/scroll.cpp](controls/scroll.cpp)
- [controls/scroll.h](controls/scroll.h)
- [controls/tab.cpp](controls/tab.cpp)
- [controls/tab.h](controls/tab.h)

</details>



This page covers the technical implementation of container and composite controls in FreeVGUI, including moveable/resizeable application frames, tabbed panels, scrollbars, popup/drop-down menus, and list view containers. These widgets coordinate nested child panels, handle clipping, route input events, and manage internal layouts.

---

## 1. Frame Windows (`Frame`)

The `Frame` class provides a standard top-level or internal window with a title bar, control buttons (minimize, maximize, close, menu), and a client area. Window manipulation—such as dragging the caption bar or resizing via edge/corner grips—is handled by a private helper class `DraggerSignal` [controls/frame.cpp:14-121]().

When a user presses the mouse on a grip or caption, `DraggerSignal::mousePressed` captures mouse input, brings the target panel to the front of its parent's child list, and initiates tracking [controls/frame.cpp:22-50](). `DraggerSignal::cursorMoved` calculates deltas and updates the window's bounds via `setBounds()` [controls/frame.cpp:52-91]().

```mermaid
graph TD
    A["Frame Window"] --> B["captionGrip"]
    A --> C["client Panel"]
    A --> D["minimizeButton"]
    A --> E["closeButton"]
    A --> F["Edge Grips (topGrip, leftGrip, etc.)"]
    B --> G["DraggerSignal"]
    F --> G
    G --> H["App::setMouseCapture"]
    G --> I["Panel::setBounds"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    G
    end
```
*Diagram 1: Frame and DraggerSignal Architecture*

Sources: `controls/frame.cpp` [controls/frame.cpp:1-187]()

---

## 2. Tabbed Panels (`TabPanel`)

`TabPanel` manages multiple pages of content mapped to individual tab buttons [controls/tab.h:11-34](). It instantiates a `clientArea` panel with a custom `ClientAreaBorder` and a `tabArea` panel with a `TabAreaBorder` [controls/tab.cpp:108-118]().

Each tab is represented internally by a `TabButton` (inheriting from `ToggleButton` and `ActionSignal`) which listens to its own action and notifies the parent `TabPanel` via `setSelectedTab()` [controls/tab.cpp:12-35]() [controls/tab.cpp:142-162](). `TabPanel::recomputeLayoutTop()` handles multi-row tab wrapping, justification, and overlapping pixel calculations for adjacent tabs [controls/tab.cpp:170-252]().

```mermaid
graph TD
    TP["TabPanel"] --> TA["tabArea Panel"]
    TP --> CA["clientArea Panel"]
    TA --> TB["TabButton (ToggleButton)"]
    CA --> P["Page Content Panel"]
    TB -->|"ActionSignal"| TP

    subgraph "Code Entities"
    TP
    TA
    CA
    TB
    end
```
*Diagram 2: TabPanel and TabButton Relationship*

Sources: `controls/tab.h` [controls/tab.h:1-38](), `controls/tab.cpp` [controls/tab.cpp:1-253]()

---

## 3. Scrolling System (`Slider`, `ScrollBar`, `ScrollPanel`)

FreeVGUI implements a three-tier scrolling architecture:

1. **`Slider`**: Manages a draggable thumb (knob) over a continuous numerical range (`range[2]`), supporting range windows and emitting `IntChangeSignal` events when the value changes [controls/scroll.h:13-48]() [controls/scroll.cpp:33-274]().
2. **`ScrollBar`**: Composes two navigation buttons and a `Slider` into a unified vertical or horizontal scroll bar component, managing pagination and button-pressed scroll values [controls/scroll.h:51-80]().
3. **`ScrollPanel`**: Combines horizontal and vertical `ScrollBar` instances with a `clientClip` viewport and a moveable `client` panel [controls/scroll.h:82-107](). It supports auto-visibility rules and translates scrollbar adjustments into client panel offsets.

Sources: `controls/scroll.h` [controls/scroll.h:1-110](), `controls/scroll.cpp` [controls/scroll.cpp:1-302]()

---

## 4. Menus and Popups (`Menu`, `PopupMenu`)

Menus are containers utilizing a vertical `StackLayout` and a raised border [controls/menu.h:12-47]() [controls/menu.cpp:10-20](). 

* **`Menu`**: Base container for menu items.
* **`MenuItem`**: Derives from `Button`, customized for menu contexts without standard button borders, optionally tracking a nested `subMenu` [controls/menu.h:21-28]() [controls/menu.cpp:27-35]().
* **`MenuSeparator`**: A specialized `Label` rendering a horizontal divider line with background fill logic [controls/menu.h:31-37]() [controls/menu.cpp:37-65]().
* **`PopupMenu`**: Extends `Menu` to provide modal display functionality via `SurfaceBase::createPopup()` [controls/menu.h:40-46]() [controls/menu.cpp:67-78]().

Sources: `controls/menu.h` [controls/menu.h:1-50](), `controls/menu.cpp` [controls/menu.cpp:1-78]()

---

## 5. List Views (`ListPanel`)

`ListPanel` combines an internal scrolling viewport (`itemPanel`) with a vertical `ScrollBar` to display vertical collections of child panels or strings [controls/list.cpp:11-24](). 

When items are added via `addItem()` or `addString()`, the internal `itemPanel` height is recomputed, and the `scrollBar` range is updated dynamically [controls/list.cpp:32-51](). Scroll events trigger `setPixelScroll()`, shifting the vertical position of `itemPanel` relative to the container view [controls/list.cpp:53-58]().

Sources: `controls/list.cpp` [controls/list.cpp:1-87]()

---

# Page: Data Views: Table, Header, TreeFolder

# Data Views: Table, Header, TreeFolder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/header.cpp](controls/header.cpp)
- [controls/table.cpp](controls/table.cpp)
- [controls/table.h](controls/table.h)
- [controls/treefolder.cpp](controls/treefolder.cpp)
- [font.h](font.h)
- [image.h](image.h)

</details>



## Purpose and Scope
This page details the implementation, architecture, and interaction models of FreeVGUI's advanced data presentation widgets: `TablePanel`, `HeaderPanel`, and `TreeFolder`. These controls provide tabular data rendering with inline editing support, resizable column headers, and hierarchical node expansion.

---

## 1. TablePanel and Cell Architecture

`TablePanel` [controls/table.h:14]() extends `Panel` to provide a grid-based interface consisting of rows and columns. It coordinates with a `HeaderPanel` to manage column widths and uses virtualized function overrides for cell rendering and editing.

### Key Classes and Functions
* `TablePanel` [controls/table.h:14](): Base class managing column metadata (`columns`), selection states (`selectedCell`, `editableCell`), and grid configurations.
* `TablePanelSignalsHandler` [controls/table.cpp:12-55](): Inner handler bridging `ChangeSignal`, `InputSignalAdapter`, and `RepaintSignal` to synchronize `HeaderPanel` sizing with table column extents.
* `TablePanel::getRowCount()` [controls/table.h:35](): Pure virtual method returning total row count.
* `TablePanel::getCellTall()` [controls/table.h:36](): Pure virtual method returning the height of a specific row.
* `TablePanel::getCellRenderer()` [controls/table.h:37](): Pure virtual hook returning a child `Panel` responsible for drawing a cell's contents.
* `TablePanel::startCellEditing()` [controls/table.h:38](): Pure virtual hook invoked when an editable cell is activated (e.g., via double-click or Enter key).

### Input and Hit Testing
Mouse interactions and key bindings are handled internally via private methods (`privateMousePressed`, `privateMouseDoublePressed`, `privateKeyTyped`) [controls/table.h:44-46](). Hit testing relies on `TablePanel::isWithinTraverse()` [controls/table.cpp:175-217](), which projects virtual coordinates across column extents and row heights using a temporary `fakeInputPanel` [controls/table.cpp:197-203]() to isolate mouse-over targets.

```mermaid
graph TD
    TP["TablePanel"] -->|uses| HP["HeaderPanel"]
    TP -->|instantiates| TSH["TablePanelSignalsHandler"]
    TSH -->|valueChanged| SCE["TablePanel::setColumnExtents"]
    TSH -->|mousePressed| PMP["TablePanel::privateMousePressed"]
    TSH -->|keyTyped| PKT["TablePanel::privateKeyTyped"]
    TP -->|isWithinTraverse| FIT["fakeInputPanel"]
    TP -->|virtual hook| GCR["TablePanel::getCellRenderer"]
    TP -->|virtual hook| SCEdit["TablePanel::startCellEditing"]
```
*Sources: [controls/table.h:12-57](), [controls/table.cpp:12-55](), [controls/table.cpp:175-217]()*

---

## 2. HeaderPanel Column Management

`HeaderPanel` [controls/header.h:44]() manages horizontal sections and interactive sliders that allow users to resize columns dynamically.

### Key Classes and Functions
* `HeaderPanel` [controls/header.h:44](): Holds Dar arrays of `sectionPanels` and `sliderPanels`.
* `HeaderPanelSignal` [controls/header.cpp:10-28](): Intercepts cursor movement and mouse events on individual slider widgets.
* `HeaderPanel::addSectionPanel()` [controls/header.cpp:64-96](): Appends a header section and creates a corresponding resize slider of width `sliderWide` (default `11`) [controls/header.cpp:55]().
* `HeaderPanel::setSliderPos()` [controls/header.cpp:98-104](): Repositions a slider handle, invalidates layout, and triggers change notifications.
* `HeaderPanel::fireChangeSignal()` [controls/header.cpp:124-129](): Iterates through registered `ChangeSignal` listeners, notifying them of layout modifications.

```mermaid
graph TD
    HP["HeaderPanel"] -->|creates| SP["sliderPanels"]
    HP -->|creates| SCP["sectionPanels"]
    SP -->|adds input signal| HPS["HeaderPanelSignal"]
    HPS -->|cursorMoved| PCM["HeaderPanel::privateCursorMoved"]
    HPS -->|mousePressed| PMP["HeaderPanel::privateMousePressed"]
    PCM -->|updates pos| SSP["HeaderPanel::setSliderPos"]
    SSP -->|notifies| FCS["HeaderPanel::fireChangeSignal"]
```
*Sources: [controls/header.cpp:10-28](), [controls/header.cpp:64-96](), [controls/header.cpp:98-129]()*, [controls/header.h:44]()

---

## 3. TreeFolder Hierarchical Navigation

`TreeFolder` [controls/treefolder.h:1]() implements an expandable/collapsible tree node widget backed by a vertical layout manager and custom background drawing for structural guide lines.

### Key Classes and Functions
* `TreeFolder` [controls/treefolder.h:1](): Represents a node containing a title label and child sub-folders.
* `TreeFolderLabelHandler` [controls/treefolder.cpp:13-23](): Input signal adapter attached to the internal title `Label` to toggle open/closed state on mouse press [controls/treefolder.cpp:21]().
* `TreeFolderVerticalLayout` [controls/treefolder.cpp:25-74](): Custom `Layout` implementation that stacks child panels vertically and adjusts parent dimensions depending on whether the folder is opened or collapsed [controls/treefolder.cpp:65-72]().
* `TreeFolder::setOpened()` [controls/treefolder.cpp:98-121](): Updates the expansion state, invalidates layout up the parent chain, and triggers repainting [controls/treefolder.cpp:114-120]().
* `TreeFolder::paintBackground()` [controls/treefolder.cpp:142-192](): Renders structural connecting spines, horizontal stubs, and square +/- expand/collapse icons [controls/treefolder.cpp:154-191]().

```mermaid
graph TD
    TF["TreeFolder"] -->|uses layout| TFVL["TreeFolderVerticalLayout"]
    TF -->|contains label| LBL["Label"]
    LBL -->|input signal| TFLH["TreeFolderLabelHandler"]
    TFLH -->|toggles| TSO["TreeFolder::setOpened"]
    TSO -->|invalidates layout| IL["invalidateLayout"]
    TF -->|paints guides| TPB["TreeFolder::paintBackground"]
```
*Sources: [controls/treefolder.cpp:13-74](), [controls/treefolder.cpp:98-121](), [controls/treefolder.cpp:142-192]()*

---

# Page: Dialogs and Wizards

# Dialogs and Wizards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/configwizard.cpp](controls/configwizard.cpp)
- [controls/configwizard.h](controls/configwizard.h)
- [controls/messagebox.cpp](controls/messagebox.cpp)
- [controls/messagebox.h](controls/messagebox.h)
- [controls/wizard.cpp](controls/wizard.cpp)
- [controls/wizard.h](controls/wizard.h)

</details>



## Purpose and Scope

This page documents the implementation of dialogs, multi-step wizards, and configuration dialog panels in FreeVGUI. It covers the class structures, layout mechanisms, signal propagation, and navigational state machines defined in the `controls/` module. Specifically, it details `MessageBox` (`[controls/messagebox.h:12]()`), `WizardPanel` and `WizardPage` (`[controls/wizard.h:12]()`, `[controls/wizard.h:17]()`), and `ConfigWizard` (`[controls/configwizard.h:13]`).

Sources: `[controls/messagebox.h:1-29]()`, `[controls/wizard.h:1-102]`, `[controls/configwizard.h:1-28]()`

---

## MessageBox Dialogs

The `MessageBox` class provides a simple modal-style message popup window. It inherits from `Frame` and customizes its window chrome by disabling standard minimization, maximization, menu, and close buttons, as well as fixing the window size to be non-resizable (`[controls/messagebox.h:12]()`, `[controls/messagebox.cpp:8-18]()`).

```
+---------------------------------------+
| MessageBox : Frame                    |
|  - messageLabel: Label                |
|  - okButton: Button                   |
|  - actionSignals: Dar<ActionSignal*>  |
+---------------------------------------+
```
Sources: `[controls/messagebox.h:12-25]()`, `[controls/messagebox.cpp:8-18]()`

### Layout and Action Handling

The constructor instantiates a `Label` for the message text and an "Ok" `Button` as children of the client area (`[controls/messagebox.cpp:19-27]`). The content size of the message label is queried via `getContentSize()` to dynamically compute the total window dimensions (`[controls/messagebox.cpp:29-31]`).

The `performLayout()` override computes centring coordinates for the message label and pins the "Ok" button to the bottom center of the client area (`[controls/messagebox.cpp:34-46]`). When the "Ok" button is clicked, it fires any registered `ActionSignal` instances attached to the `MessageBox` (`[controls/messagebox.cpp:24-27]`, `[controls/messagebox.cpp:53-57]`).

Sources: `[controls/messagebox.cpp:19-57]()`

---

## Wizard and WizardPanel Flow

The `WizardPanel` manages a sequential flow of multi-step wizard screens. It contains navigational buttons ("Back", "Next", "Finished", "Cancel") and delegates view state to an active `WizardPage` instance (`[controls/wizard.h:12-80]()`).

```
+-------------------------------------------------+
| WizardPanel : Panel                             |
|  - backButton: Button                           |
|  - nextButton: Button                           |
|  - finishedButton: Button                       |
|  - cancelButton: Button                         |
|  - wizardPage: WizardPage*                      |
+-------------------------------------------------+
                         | manages
                         v
+-------------------------------------------------+
| WizardPage : Panel                              |
|  - backWizardPage: WizardPage*                  |
|  - nextWizardPage: WizardPage*                  |
|  - switchingToBackPageSignals: Dar<ActionSignal*>|
|  - switchingToNextPageSignals: Dar<ActionSignal*>|
+-------------------------------------------------+
```
Sources: `[controls/wizard.h:12-82]()`

### WizardPage Configuration

Each `WizardPage` subclass represents an individual step in the wizard flow. Pages store pointers to their predecessor (`backWizardPage`) and successor (`nextWizardPage`) pages (`[controls/wizard.h:21-22]()`). They encapsulate fine-grained control states for visibility, enabled flags, custom button text overrides, and desired focus targets (`[controls/wizard.h:23-32]()`).

Navigation triggers fire specific action signals before transition:
* `fireSwitchingToBackPageSignals()` invokes callbacks when moving backward (`[controls/wizard.cpp:179-183]()`).
* `fireSwitchingToNextPageSignals()` invokes callbacks when moving forward (`[controls/wizard.cpp:185-189]()`).

Sources: `[controls/wizard.h:21-75]()`, `[controls/wizard.cpp:179-189]()`

### Navigation State Machine

`WizardPanel` coordinates page shifts and button states via `setCurrentWizardPage()`, `doBack()`, and `doNext()` (`[controls/wizard.cpp:105-123]`, `[controls/wizard.cpp:140-156]()`). During layout updates (`performLayout()`), the panel pulls button states and labels directly from the active `WizardPage` and positions the button row pinned to the bottom-right corner (`[controls/wizard.cpp:50-103]`).

```mermaid
graph TD
    Start["WizardPanel::doNext()"] --> CheckPage["wizardPage != nullptr"]
    CheckPage --> FireSignal["wizardPage->fireSwitchingToNextPageSignals()"]
    FireSignal --> GetNext["wizardPage->getNextWizardPage()"]
    GetNext --> SetPage["WizardPanel::setCurrentWizardPage(WizardPage*)"]
    SetPage --> RemoveChild["removeChild(oldPage)"]
    SetPage --> AddNew["page->setParent(this)"]
    AddNew --> ReqFocus["page->getWantedFocus()->requestFocus()"]
    ReqFocus --> Invalidate["invalidateLayout(true)"]
```
Sources: `[controls/wizard.cpp:50-123]`, `[controls/wizard.cpp:140-156]()`

---

## ConfigWizard Pages

The `ConfigWizard` class implements a hierarchical configuration interface containing a settings tree view and a main client area (`[controls/configwizard.h:13-24]()`).

```
+-------------------------------------------------+
| ConfigWizard : Panel                            |
|  - treeFolder: TreeFolder*                      |
|  - client: Panel*                               |
|  - okButton, cancelButton, applyButton, helpButton|
+-------------------------------------------------+
```
Sources: `[controls/configwizard.h:13-24]()`, `[controls/configwizard.cpp:8-31]()`

### Component Layout

The constructor initializes the structural elements:
* A `TreeFolder` component on the left side with a lowered border (`[controls/configwizard.cpp:12-14]()`).
* A `client` panel acting as the container for dynamic configuration views (`[controls/configwizard.cpp:16-19]()`).
* Standard action buttons ("Ok", "Cancel", "Apply", "Help") aligned along the bottom edge (`[controls/configwizard.cpp:20-30]()`).

The `setSize()` method handles resize recalculations, anchoring the tree folder and client panel to fill the upper portion of the view, while distributing the buttons with a fixed right-aligned stride (`[controls/configwizard.cpp:33-46]()`).

Sources: `[controls/configwizard.cpp:8-46]()`

---

# Page: Desktop Environment

# Desktop Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls/desktop.cpp](controls/desktop.cpp)
- [controls/desktop.h](controls/desktop.h)

</details>



This section documents the desktop environment implementation in FreeVGUI, providing a window management shell comprising the `Desktop`, `TaskBar`, `TrayClock`, `DesktopIcon`, and `MiniApp` classes [controls/desktop.h:1-80](). These components construct a complete desktop-like windowing metaphor within the VGUI framework, supporting application launcher icons, draggable desktop elements, taskbar task switching, and a system tray clock.

---

### 4.6.1 Desktop Architecture and Hierarchy

The desktop environment is anchored by the `Desktop` class, which derives from `Panel` [controls/desktop.h:57](). It partitions its client area into three primary child panels: a background layer (`background`), an application/foreground layer (`foreground`), and a bottom panel (`taskBar`) [controls/desktop.cpp:263-284]().

`MiniApp` acts as an abstract base class for lightweight applications or tools that can be launched from the desktop [controls/desktop.h:12-22](). Each `MiniApp` exposes a name and a factory method `createInstance()` which returns a managed `Frame*` [controls/desktop.h:17-18]().

```mermaid
classDiagram
    direction TB
    class Panel {
        +setBounds()
        +addChild()
    }
    class Desktop {
        #Panel* background
        #Panel* foreground
        #TaskBar* taskBar
        #Dar~DesktopIcon*~ desktopIcons
        +iconActivated(DesktopIcon*)
        +addIcon(DesktopIcon*)
    }
    class TaskBar {
        #Dar~Frame*~ frames
        #Dar~Button*~ taskButtons
        #Panel* tray
        +addFrame(Frame*)
    }
    class DesktopIcon {
        #Desktop* desktop
        #MiniApp* miniApp
        #Image* image
        +doActivate()
    }
    class MiniApp {
        #char* name
        +getName(char*, int)
        +createInstance()* Frame
    }
    Panel <|-- Desktop
    Panel <|-- TaskBar
    Panel <|-- DesktopIcon
    Desktop *-- TaskBar
    Desktop o-- DesktopIcon
    DesktopIcon --> MiniApp
```
*Figure 4.6.1: Desktop Component Architecture and Class Relationships.*

Sources: `controls/desktop.h:12-76]`, `controls/desktop.cpp:139-162]`, `controls/desktop.cpp:263-284]`

---

### 4.6.2 Taskbar and Window Management

The `TaskBar` class manages window minimization, focus restoration, and application task buttons via the `TaskButtonHandler` helper class [controls/desktop.cpp:58-91, controls/desktop.h:25-36](). 

When a `Frame` is added to the taskbar via `TaskBar::addFrame()`, a corresponding `Button` is instantiated [controls/desktop.cpp:164-181](). `TaskButtonHandler` implements three key signal interfaces:
- `ActionSignal`: Restores and focuses the associated frame when its taskbar button is clicked [controls/desktop.cpp:66-70]().
- `FrameSignal`: Hides the window and clears keyboard focus when a frame is minimized [controls/desktop.cpp:77-81]().
- `FocusChangeSignal`: Updates the selected visual state of the task button to match active window focus [controls/desktop.cpp:83-86]().

```mermaid
sequenceDiagram
    participant User
    participant Button as "Button"
    participant Handler as "TaskButtonHandler"
    participant Frame as "Frame"
    participant App as "App"

    User->>Button: "click"
    Button->>Handler: "actionPerformed(Panel*)"
    Handler->>Frame: "setVisible(true)"
    Handler->>Frame: "requestFocus()"
    Note over Frame, App: "Window brought to foreground and focused"
    
    User->>Frame: "minimize()"
    Frame->>Handler: "minimizing(Frame*, bool)"
    Handler->>Frame: "setVisible(false)"
    Handler->>App: "requestFocus(nullptr)"
```
*Figure 4.6.2: Taskbar Button and Window Minimization/Focus Flow.*

Sources: `controls/desktop.cpp:58-91]`, `controls/desktop.cpp:164-181]`

---

### 4.6.3 Desktop Icons and Drag-and-Drop Interaction

`DesktopIcon` represents a launchable shortcut or application marker rendered directly on the desktop grid [controls/desktop.h:40-54](). Each icon encapsulates a `MiniApp` and an associated `Image` [controls/desktop.h:52-53]().

Interaction is driven by `IconDragHandler`, an inner input signal adapter [controls/desktop.cpp:93-136]():
- `mousePressed()`: Captures mouse input, records the origin position, and sets keyboard focus [controls/desktop.cpp:100-107]().
- `cursorMoved()`: Calculates delta offsets relative to cursor movement and updates icon coordinates dynamically [controls/desktop.cpp:109-118]().
- `mouseDoublePressed()`: Triggers `doActivate()`, which notifies the parent `Desktop` instance that the icon has been activated [controls/desktop.cpp:120-123, controls/desktop.cpp:209-213]().

Sources: `controls/desktop.h:40-54]`, `controls/desktop.cpp:93-136]`, `controls/desktop.cpp:202-235]`

---

### 4.6.4 System Tray and Real-Time Clock

The system tray resides on the right side of the `TaskBar` [controls/desktop.cpp:153-162](). It hosts the `TrayClock` private widget, which subclasses both `Panel` and `TickSignal` [controls/desktop.cpp:16-17]().

`TrayClock` registers itself with the global `App` instance upon construction [controls/desktop.cpp:22]():
1. The `ticked()` callback is invoked during the application ticker loop [controls/desktop.cpp:25]().
2. It queries system time via standard `time()` and `localtime()` functions [controls/desktop.cpp:27-28]().
3. If the second has changed (`lt->tm_sec != lastSecond`), it strips leading zeroes, formats a 12-hour AM/PM string, and requests a repaint [controls/desktop.cpp:30-41]().
4. The string is rendered inside `paint()` using primary font and color schemes [controls/desktop.cpp:45-51]().

Sources: `controls/desktop.cpp:16-56]`, `controls/desktop.cpp:153-162]`

---

# Page: Platform Backends

# Platform Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platform/common/font.h](platform/common/font.h)
- [wscript](wscript)

</details>



## Purpose and Scope

The `platform/` directory provides the hardware and operating system abstraction layer for FreeVGUI. It encapsulates platform-specific window creation, event handling, clipboard access, cursor management, and font rasterization behind clean interfaces such as `BaseFontPlat` [platform/common/font.h:12-22]() and surface helper classes. 

This page serves as an overview of how platform backends are structured and selected at build time. For deep technical details, refer to the child pages:
- [POSIX Backend](#5.1)
- [Win32 Backend](#5.2)
- [Xash3D-FWGS Integration](#5.3)

---

## Build-Time Backend Selection and Directory Layout

FreeVGUI uses Waf as its build system (`wscript`) [wscript:1-73](). During the configuration and build stages, the build script detects the destination operating system (`DEST_OS`) and selectively compiles common platform sources alongside either the `posix` or `win32` backend directories [wscript:30-36](). If `FREEVGUI_XASH_SUPPORT` is enabled, the Xash3D-FWGS engine integration files are also appended to the compilation targets [wscript:44-50]().

```mermaid
flowchart TB
    subgraph "wscript Build Configuration"
        Config["bld.env.DEST_OS"] -->|win32| WinPath["platform/win32/*.cpp"]
        Config -->|posix / linux / android| PosixPath["platform/posix/*.cpp"]
        CommonPath["platform/common/*.cpp"]
        XashOpt["bld.env.FREEVGUI_XASH_SUPPORT"] -->|Enabled| XashPath["platform/xash3d-fwgs/*.cpp"]
    end

    subgraph "Compilation Target"
        CommonPath --> TargetLib["vgui target"]
        WinPath --> TargetLib
        PosixPath --> TargetLib
        XashPath --> TargetLib
    end
```

**Sources:** [wscript:30-50]()

---

## POSIX Backend

The POSIX backend provides standard UNIX/Linux operating system support, handling font resolution, system calls, and minimal application glue. 

For details, see [POSIX Backend](#5.1).

**Sources:** [wscript:30-36]()

---

## Win32 Backend

The Win32 backend integrates FreeVGUI with native Windows APIs, utilizing GDI for robust font rasterization and standard Win32 message loops for application glue.

For details, see [Win32 Backend](#5.2).

**Sources:** [wscript:30-36](), [wscript:41-42]()

---

## Xash3D-FWGS Integration

When compiled with `FREEVGUI_XASH_SUPPORT`, FreeVGUI links directly into the Xash3D-FWGS engine [wscript:44-50](). This backend supplies `XashApp`, `XashSurface`, engine entrypoints (`vguiapi_t`), scissoring management, and input translation routines.

```mermaid
classDiagram
    class BaseFontPlat {
        <<interface>>
        +equals(const char*, int, int, float, int, bool, bool, bool, bool) bool
        +getCharRGBA(int, int, int, int, int, unsigned char*) void
        +getCharABCwide(int, int&, int&, int&) void
        +getTall() int
        +getWide() int
        +drawSetTextFont(SurfacePlat*) void
    }

    class FontPlat_Bitmap {
        -char* name
        -unsigned char* bitmap
        -int cellWide
        -int cellTall
        -int charWidths[256]
        +Create(const char*, FileImageStream*) FontPlat_Bitmap*
        +loadFrom32BitTGA(FileImageStream*) bool
    }

    BaseFontPlat <|-- FontPlat_Bitmap : implements
```

For details, see [Xash3D-FWGS Integration](#5.3).

**Sources:** [platform/common/font.h:12-56](), [wscript:44-50]()

---

# Page: POSIX Backend

# POSIX Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [platform/posix/app.cpp](platform/posix/app.cpp)
- [platform/posix/font.cpp](platform/posix/font.cpp)

</details>



The POSIX backend for FreeVGUI (`platform/posix/`) provides platform-specific application loop utilities, timing services, and font backend stubs for POSIX-compliant operating systems. Because FreeVGUI is primarily integrated as a subproject within the Xash3D-FWGS engine ecosystem, the POSIX platform layer implements essential system hooks while deferring rendering and window management to higher-level engine subsystems or rendering surfaces [README.md:27-29]().

Sources: [platform/posix/app.cpp:1-26](), [platform/posix/font.cpp:1-12](), [README.md:27-29]()

## Application Timing and Stubs

The application class implementation for POSIX (`platform/posix/app.cpp`) supplies concrete logic for monotonic time measurement while providing stubbed interfaces for mouse arena constraints and platform-specific tick processing.

### Key Functions

- `long int App::getTimeMillis()`: Queries the system monotonic clock via `clock_gettime(CLOCK_MONOTONIC, &ts)` and computes elapsed milliseconds by combining seconds and nanoseconds [platform/posix/app.cpp:14-21]().
- `void App::internalSetMouseArena(int, int, int, int, bool)`: Stubbed method for constraining cursor movement within a specific rectangular arena [platform/posix/app.cpp:9-12]().
- `void App::platTick()`: Stubbed platform tick routine executed during application update cycles [platform/posix/app.cpp:23-26]().

### Timing Data Flow

```mermaid
graph TD
    Start["App::getTimeMillis()"] --> ClockQuery["clock_gettime(CLOCK_MONOTONIC, &ts)"]
    ClockQuery --> Calculation["ts.tv_sec * 1000 + ts.tv_nsec / 1000000"]
    Calculation --> Result["Return Milliseconds"]
```
Sources: [platform/posix/app.cpp:1-26]()

## Font System Limitations

The POSIX font implementation (`platform/posix/font.cpp`) currently lacks a native system font backend. 

### Key Functions

- `BaseFontPlat *vgui::FontPlat_CreateSystem(const char *, int, int, float, int, bool, bool, bool, bool)`: Factory function for creating system font platform instances. It currently returns `nullptr`, indicating that system font rasterization is not implemented in this backend module [platform/posix/font.cpp:8-12]().

Sources: [platform/posix/font.cpp:1-12]()

## POSIX Backend Architecture

The mapping between POSIX system requirements and the underlying FreeVGUI implementation files is structured around isolated application utility modules and font platform placeholders.

```mermaid
graph TD
    subgraph platform/posix/app.cpp
    AppTime["App::getTimeMillis()"]
    AppArena["App::internalSetMouseArena()"]
    AppTick["App::platTick()"]
    end

    subgraph platform/posix/font.cpp
    FontCreate["vgui::FontPlat_CreateSystem()"]
    end

    UserApp["Application Runtime"] --> AppTime
    UserApp --> AppArena
    UserApp --> AppTick
    UserApp --> FontCreate
```
Sources: [platform/posix/app.cpp:1-26](), [platform/posix/font.cpp:1-12]()

---

# Page: Win32 Backend

# Win32 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platform/win32/app.cpp](platform/win32/app.cpp)
- [platform/win32/font.cpp](platform/win32/font.cpp)
- [platform/win32/font.h](platform/win32/font.h)

</details>



## Purpose and Scope

The Win32 backend provides platform-specific application glue and GDI-based font rasterization for running FreeVGUI natively on Windows systems [platform/win32/app.cpp:1-23](), [platform/win32/font.h:15-18](). It bridges abstract FreeVGUI platform interfaces (`BaseFontPlat` and `App`) with Win32 system APIs such as GDI Device Contexts (`HDC`), Device-Independent Bitmaps (`HBITMAP`), and timing functions (`GetTickCount`) [platform/win32/font.h:44-46](), [platform/win32/app.cpp:17]().

---

## 1. Win32 Application Glue

The Win32 application layer implements core platform utilities required by the `App` class framework, handling system ticks, high-resolution time queries, and mouse arena clipping [platform/win32/app.cpp:10-23]().

- `App::getTimeMillis()`: Queries the system uptime via `::GetTickCount()` to provide millisecond-precision timing for animations, input events, and frame pacing [platform/win32/app.cpp:15-18]().
- `App::platTick()`: Reserved hook for platform-specific event queue pumping or background maintenance [platform/win32/app.cpp:20-23]().
- `App::internalSetMouseArena()`: Stubbed interface for cursor movement restriction boundaries [platform/win32/app.cpp:10-13]().

Sources: [platform/win32/app.cpp:1-23]()

---

## 2. GDI Font Rasterization Architecture

Font rendering on Win32 is managed by the `FontPlat_Win32` class, which inherits from `BaseFontPlat` [platform/win32/font.h:17]() and interfaces directly with the Windows Graphics Device Interface (GDI). Instead of relying on external libraries like FreeType, `FontPlat_Win32` delegates text layout, metrics acquisition, and glyph rasterization to Win32 GDI system fonts [platform/win32/font.h:15-18]().

### Key Data Structures and Fields

`FontPlat_Win32` encapsulates the native Win32 handles required to isolate drawing operations:
- `HDC dc`: Compatible memory device context created via `::CreateCompatibleDC()` [platform/win32/font.cpp:69]().
- `HFONT font`: Logical font created via `::CreateFontA()` using requested style parameters [platform/win32/font.cpp:77-80]().
- `HBITMAP dib` and `unsigned char *dibPixels`: A top-down 32-bit DIB section acting as a scratchpad surface for individual glyph extraction [platform/win32/font.cpp:103-116]().

```mermaid
graph TD
    A["vgui::FontPlat_CreateSystem"] -->|Calls| B["FontPlat_Win32::Create"]
    B -->|Allocates| C["FontPlat_Win32"]
    C -->|Calls| D["FontPlat_Win32::init"]
    D -->|::CreateCompatibleDC| E["HDC dc"]
    D -->|::CreateFontA| F["HFONT font"]
    D -->|::CreateDIBSection| G["HBITMAP dib / dibPixels"]
    Sources: [platform/win32/font.cpp:34-126](), [platform/win32/font.cpp:239-242]()
```

Sources: [platform/win32/font.h:1-57](), [platform/win32/font.cpp:1-242]()

---

## 3. Glyph Rendering and Metrics Pipeline

When FreeVGUI requests character metrics or pixel coverage, `FontPlat_Win32` processes the glyph through GDI and converts the resulting monochrome or grayscale bitmap into the engine's expected RGBA surface format [platform/win32/font.cpp:147-222]().

### Font Initialization (`FontPlat_Win32::init`)
During initialization [platform/win32/font.cpp:53-126]():
1. The font name string is duplicated using `vgui_strdup()` [platform/win32/font.cpp:55]().
2. A memory-compatible DC is instantiated [platform/win32/font.cpp:69]().
3. A logical font is instantiated via `::CreateFontA()`, supporting properties such as point size (`tall`), average width (`wide`), rotation escapement, weight, italics, underline, strikeout, and symbol sets [platform/win32/font.cpp:77-80]().
4. Text metrics (`TEXTMETRICW`) are queried via `::GetTextMetricsW()` to establish line heights and maximum character widths [platform/win32/font.cpp:92-101]().
5. A 32-bit DIB section with a negative (top-down) height is created to match the expected pixel layout for direct buffer copying [platform/win32/font.cpp:107-115]().

### Character Rasterization (`FontPlat_Win32::getCharRGBA`)
Rasterization of individual glyphs follows a precise staging pipeline:

```mermaid
graph TD
    A["FontPlat_Win32::getCharRGBA"] -->|Calls| B["FontPlat_Win32::getCharABCwidth"]
    A -->|Clears| C["dibPixels buffer"]
    A -->|::SelectObject & ::ExtTextOutW| D["GDI Rasterization into DIB"]
    A -->|Iterates pixels| E["FontPlat_Win32::blendGlyphPixel"]
    E -->|Writes to| F["rgba target buffer"]
    Sources: [platform/win32/font.cpp:147-191](), [platform/win32/font.cpp:193-222]()
```

1. **ABC Metrics Query**: `getCharABCwide()` invokes `::GetCharABCWidthsW()` (or falls back to `::GetCharWidth32W()` / `maxCharWidth` for raster fonts) to acquire advance widths and bearing data [platform/win32/font.cpp:193-222]().
2. **Buffer Preparation**: The scratch DIB pixel buffer is zeroed, and text colors are set to white on a black background [platform/win32/font.cpp:167-173]().
3. **GDI Draw Output**: The character is rendered into the memory DC via `::ExtTextOutW()` [platform/win32/font.cpp:178]().
4. **Coverage Conversion**: The pixel loop evaluates RGB intensity from the DIB memory block, transforming luminance into alpha coverage via `blendGlyphPixel()`, allowing the surface renderer to modulate text color dynamically [platform/win32/font.cpp:135-190]().

Sources: [platform/win32/font.cpp:135-238]()

---

# Page: Xash3D-FWGS Integration

# Xash3D-FWGS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platform/xash3d-fwgs/app.cpp](platform/xash3d-fwgs/app.cpp)
- [platform/xash3d-fwgs/clip.cpp](platform/xash3d-fwgs/clip.cpp)
- [platform/xash3d-fwgs/input.cpp](platform/xash3d-fwgs/input.cpp)
- [platform/xash3d-fwgs/support.h](platform/xash3d-fwgs/support.h)
- [platform/xash3d-fwgs/surface.cpp](platform/xash3d-fwgs/surface.cpp)
- [vgui_internal.h](vgui_internal.h)

</details>



## Purpose and Scope

This page details the integration layer between FreeVGUI and the Xash3D-FWGS game engine, located in `platform/xash3d-fwgs/`. FreeVGUI operates as an embedded GUI library inside the engine context rather than managing its own window/context directly. This integration covers the `vguiapi_t` function entrypoints, the lifecycle management via `XashApp`, the rendering abstraction in `XashSurface`, custom 2D scissoring/clipping logic, runtime font atlas generation, and raw engine input translation into VGUI events.

Sources: [platform/xash3d-fwgs/app.cpp:1-98](), [platform/xash3d-fwgs/support.h:1-146]()

---

## 1. Engine API Entrypoints and Application Lifecycle

The engine interfaces with FreeVGUI by probing and initializing a standard `vguiapi_t` table exported by the client/menu library. Depending on whether the build links VGUI statically or dynamically, the entrypoint is either `InitVGUISupportAPI` or `InitAPI` [platform/xash3d-fwgs/app.cpp:78-86]().

When the engine calls `InitVGUISupportAPI`/`InitAPI`, it passes a pointer to a `vguiapi_t` structure (`g_engine`) which FreeVGUI populates with function pointers for startup, shutdown, painting, and input processing [platform/xash3d-fwgs/app.cpp:85-98]().

```mermaid
graph TD
  Engine["Xash3D-FWGS Engine"] -->|"Calls VGUI_SUPPORT_INIT(vguiapi_t* api)"| InitAPI["InitVGUISupportAPI / InitAPI\n[platform/xash3d-fwgs/app.cpp:85-98]"]
  InitAPI --> Populate["Populates api struct pointers\nStartup, Shutdown, Paint, Mouse, Key, etc."]
  Engine -->|"XashStartup(width, height)"| Startup["XashStartup()\n[platform/xash3d-fwgs/app.cpp:15-35]"]
  Startup --> CreateRoot["g_rootPanel = new Panel(0, 0, width, height)\n[platform/xash3d-fwgs/app.cpp:23]"]
  Startup --> StartApp["staticApp.start()\n[platform/xash3d-fwgs/app.cpp:29]"]
  Startup --> CreateSurf["g_surface = new XashSurface(g_rootPanel)\n[platform/xash3d-fwgs/app.cpp:32]"]
  Engine -->|"XashPaint()"| Paint["XashPaint()\n[platform/xash3d-fwgs/app.cpp:53-76]"]
  Paint --> ExternalTick["staticApp.externalTick()\n[platform/xash3d-fwgs/app.cpp:69]"]
  Paint --> PaintTrav["g_rootPanel->paintTraverse()\n[platform/xash3d-fwgs/app.cpp:73]"]
```
*Figure 1: Application lifecycle and callback flow between the engine and FreeVGUI.*

Sources: [platform/xash3d-fwgs/app.cpp:1-98](), [platform/xash3d-fwgs/support.h:53-58]()

---

## 2. Surface Abstraction (`XashSurface`)

`XashSurface` inherits from `SurfaceBase` to adapt VGUI drawing commands to the Xash3D-FWGS engine rendering functions [platform/xash3d-fwgs/support.h:60-143](). Because the engine owns the underlying window, context, and swap chain, all platform-specific window management methods (`setTitle`, `setFullscreenMode`, `setWindowedMode`, `setAsTopMost`, `createPopup`, `swapBuffers`) are implemented as no-ops [platform/xash3d-fwgs/surface.cpp:43-79, 109-112]().

Texture operations are redirected to engine callbacks via `g_engine`:
- `createNewTextureID()` invokes `g_engine->GenerateTexture()` [platform/xash3d-fwgs/surface.cpp:81-84]().
- `drawSetTextureRGBA()` uploads pixel buffers via `g_engine->UploadTexture()` [platform/xash3d-fwgs/surface.cpp:195-198]().
- `drawSetTexture()` binds textures via `g_engine->BindTexture()` [platform/xash3d-fwgs/surface.cpp:200-203]().

Sources: [platform/xash3d-fwgs/surface.cpp:1-478](), [platform/xash3d-fwgs/support.h:60-143]()

---

## 3. Scissoring and Clipping (`Scissor`)

The engine's 2D drawing pipeline lacks an integrated hardware scissor test for arbitrary rectangular regions. FreeVGUI implements a software clip utility (`Scissor`) to clip quads and interpolate texture coordinates [platform/xash3d-fwgs/support.h:26-45]().

The `Scissor::clip` function intersects requested bounding rectangles (`topLeft`, `bottomRight`) against the active scissor box (`rect`), calculating fractional coordinate offsets to adjust texture coordinates correctly [platform/xash3d-fwgs/clip.cpp:37-84]().

```mermaid
graph TD
  Draw["XashSurface::drawFilledRect / drawTexturedRect\n[platform/xash3d-fwgs/surface.cpp:140, 176]"] --> Translate["Apply translate[2] offset\nto coordinates"]
  Translate --> CheckClip["g_scissor.clip(topLeft, bottomRight, ...)\n[platform/xash3d-fwgs/clip.cpp:37]"]
  CheckClip -->|"Enabled & Outside"| Drop["Return false (skip drawing)\n[platform/xash3d-fwgs/clip.cpp:54]"]
  CheckClip -->|"Enabled & Intersected"| Compute["Interpolate UV coords & clip bounds\n[platform/xash3d-fwgs/clip.cpp:57-71]"]
  CheckClip -->|"Disabled"| Pass["Pass-through coordinates directly\n[platform/xash3d-fwgs/clip.cpp:39-44]"]
  Compute --> Render["g_engine->DrawQuad(&clippedTopLeft, &clippedBottomRight)\n[platform/xash3d-fwgs/surface.cpp:159, 192]"]
  Pass --> Render
```
*Figure 2: Scissor and clipping data flow during geometry rasterization.*

Sources: [platform/xash3d-fwgs/clip.cpp:1-84](), [platform/xash3d-fwgs/support.h:26-45](), [platform/xash3d-fwgs/surface.cpp:140-194]()

---

## 4. Font Atlas Caching

VGUI does not natively manage a global font atlas. `XashSurface` implements a custom `FontCache` structure supporting up to `MAX_FONT_PAGES` (8) pages of size `FONT_PAGE_SIZE` (512x512) per font [platform/xash3d-fwgs/support.h:97-114]().

- `XashSurface::buildFontCache()` iterates through ASCII character glyphs (0–255), queries character metrics via `font->getCharABCwide()`, and packs them into a temporary pixel buffer [platform/xash3d-fwgs/surface.cpp:213-259]().
- When a page row boundary or page capacity limit is reached, `uploadFontPage()` generates or updates an engine texture ID via `g_engine->GenerateTexture()` and uploads the raw RGBA pixel data via `g_engine->UploadTexture()` [platform/xash3d-fwgs/surface.cpp:205-211, 239-256]().

Sources: [platform/xash3d-fwgs/surface.cpp:205-478](), [platform/xash3d-fwgs/support.h:97-114]()

---

## 5. Input Translation

The platform integration layer receives raw platform and engine input callbacks and translates them into corresponding VGUI application events (`App` methods) [platform/xash3d-fwgs/input.cpp:1-67]().

- **Keyboard Input**: `XashKey()` maps `VGUI_KeyAction` (`KA_PRESSED`, `KA_RELEASED`, `KA_TYPED`) to `app->internalKeyPressed()`, `app->internalKeyReleased()`, and `app->internalKeyTyped()` [platform/xash3d-fwgs/input.cpp:8-28](). `VGUI_KeyCode` matches `vgui::KeyCode` directly.
- **Mouse Input**: `XashMouse()` translates `VGUI_MouseAction` (`MA_PRESSED`, `MA_RELEASED`, `MA_DOUBLE`, `MA_WHEEL`) into `app->internalMousePressed()`, `app->internalMouseReleased()`, `app->internalMouseDoublePressed()`, and `app->internalMouseWheeled()` [platform/xash3d-fwgs/input.cpp:30-53]().
- **Cursor Motion**: `XashMouseMove()` forwards normalized cursor positions to `App::getInstance()->internalCursorMoved()` [platform/xash3d-fwgs/input.cpp:55-62]().
- **Text Input**: `XashTextInput()` serves as a stub since traditional VGUI1 lacks high-level text input event routing [platform/xash3d-fwgs/input.cpp:64-67]().

Sources: [platform/xash3d-fwgs/input.cpp:1-67](), [platform/xash3d-fwgs/support.h:47-52]()

---

# Page: Glossary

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