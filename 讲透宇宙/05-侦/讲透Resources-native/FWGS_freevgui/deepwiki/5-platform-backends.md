<!-- source: DeepWiki mcp.deepwiki.com · repo FWGS/freevgui · page 5 Platform Backends · fetched 2026-11-16 -->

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

