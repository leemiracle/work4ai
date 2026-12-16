<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XPEViewer · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [changelog.txt](changelog.txt)
- [configure](configure)
- [configure.ac](configure.ac)
- [global.h](global.h)
- [gui_source/CMakeLists.txt](gui_source/CMakeLists.txt)

</details>



This page describes how XPEViewer is compiled from source: the CMake project layout, the Qt5 module requirements, third-party native library dependencies, platform-specific settings, and install targets. For details on the automated CI/CD pipeline and release artifact packaging, see [CI/CD Pipeline](#4.2). For the submodule layout that CMake traverses, see [Submodule Organization](#2.1).

---

## Overview

XPEViewer supports three build systems. CMake is the primary and recommended path. QMake (via `.pro` files) is retained as an alternative for library builds. An Autoconf/configure script exists as a legacy option that delegates to QMake.

| Build system | Entry point | Status |
|---|---|---|
| CMake | `CMakeLists.txt` + `gui_source/CMakeLists.txt` | Primary |
| QMake | `build_libs/build_libs.pro` | Alternative (libs only) |
| Autoconf | `configure.ac` / `configure` | Legacy |

The application version (`0.06`) is declared in two places: as the CMake project version in [gui_source/CMakeLists.txt:3]() and as a C preprocessor macro `X_APPLICATIONVERSION` in [global.h:28]().

Sources: [CMakeLists.txt:1-36](), [gui_source/CMakeLists.txt:1-4](), [global.h:26-33](), [configure.ac:1-2](), [build_libs/build_libs.pro:1-4]()

---

## CMake Project Structure

The build is split across two `CMakeLists.txt` files in a parent-child relationship.

**CMake project hierarchy**

```mermaid
graph TD
    root["CMakeLists.txt\n(project: XPEViewer)"]
    gui["gui_source/CMakeLists.txt\n(project: xpeviewer, version 0.06)"]
    xcppfilt["XCppfilt/CMakeLists.txt\n(library: cppfilt)"]
    xcapstone["XCapstone/CMakeLists.txt\n(library: capstone)"]
    xarchive["XArchive/CMakeLists.txt\n(library: bzip2, lzma, zlib, ppmd)"]
    xyara["XYara/CMakeLists.txt\n(library: yara)"]

    root -->|"add_subdirectory"| xcppfilt
    root -->|"add_subdirectory"| xcapstone
    root -->|"add_subdirectory"| xarchive
    root -->|"add_subdirectory"| xyara
    root -->|"add_subdirectory"| gui
    gui -->|"target_link_libraries"| xcppfilt
    gui -->|"target_link_libraries"| xcapstone
    gui -->|"target_link_libraries"| xarchive
    gui -->|"target_link_libraries"| xyara
```

Sources: [CMakeLists.txt:18-23](), [gui_source/CMakeLists.txt:64-70]()

### Root `CMakeLists.txt`

[CMakeLists.txt:1-36]() is responsible for:

- Setting the platform-specific Qt5 prefix path before any `find_package` calls.
  - Windows: `C:/Qt/5.15.2/msvc2019/` [CMakeLists.txt:6]()
  - macOS: `$ENV{HOME}/Qt/5.15.2/clang_64/` [CMakeLists.txt:12]()
- Adding the global preprocessor definition `DQT_SCRIPT_LIB` [CMakeLists.txt:9]().
- Calling `add_subdirectory` for the four native library submodules and then for `gui_source/`.
- Declaring all `install()` rules (see [Install Rules](#install-rules) below).

### `gui_source/CMakeLists.txt`

[gui_source/CMakeLists.txt:1-87]() defines the final `xpeviewer` executable. It:

- Enables Qt's code generation tools via `CMAKE_AUTOUIC`, `CMAKE_AUTOMOC`, and `CMAKE_AUTORCC` [gui_source/CMakeLists.txt:6-8]().
- Sets C++ standard to C++11 [gui_source/CMakeLists.txt:11-12]().
- Directs all output artifacts (`CMAKE_RUNTIME_OUTPUT_DIRECTORY`, etc.) to a `../release/` directory [gui_source/CMakeLists.txt:15-17]().
- Pulls in source file lists from submodule `.cmake` includes (e.g., `pewidget.cmake`, `xaboutwidget.cmake`) [gui_source/CMakeLists.txt:34-36]().
- Compiles the top-level GUI source files into the executable [gui_source/CMakeLists.txt:37-48]().
- On macOS, produces a `MODULE` bundle instead of an executable [gui_source/CMakeLists.txt:50-62]().

---

## Source File Composition

The `PROJECT_SOURCES` variable assembles the compilable units for the `xpeviewer` target:

| Source unit | Type | Origin |
|---|---|---|
| `${PEWIDGET_SOURCES}` | C++/UI files | Pulled in via `pewidget.cmake` from `FormatWidgets/PE/` |
| `${XABOUTWIDGET_SOURCES}` | C++/UI files | Pulled in via `xaboutwidget.cmake` from `XAboutWidget/` |
| `dialogabout.cpp` / `.ui` | GUI dialog | `gui_source/` |
| `dialogoptions.cpp` / `.ui` | GUI dialog | `gui_source/` |
| `guimainwindow.cpp` / `.ui` | Main window | `gui_source/` |
| `main_gui.cpp` | Entry point | `gui_source/` |
| `rsrc.qrc` | Qt resource bundle | `gui_source/` |

Sources: [gui_source/CMakeLists.txt:37-48]()

---

## Qt5 Module Dependencies

All Qt5 modules are required (non-optional). The minimum supported version is Qt 5.2.0 (per the Autoconf check in [configure.ac:4]()).

| Qt5 Module | `find_package` call | `target_link_libraries` |
|---|---|---|
| `Qt5::Widgets` | [gui_source/CMakeLists.txt:20]() | [gui_source/CMakeLists.txt:72]() |
| `Qt5::Concurrent` | [gui_source/CMakeLists.txt:21]() | [gui_source/CMakeLists.txt:73]() |
| `Qt5::OpenGL` | [gui_source/CMakeLists.txt:22]() | [gui_source/CMakeLists.txt:74]() |
| `Qt5::PrintSupport` | [gui_source/CMakeLists.txt:23]() | [gui_source/CMakeLists.txt:75]() |
| `Qt5::Svg` | [gui_source/CMakeLists.txt:24]() | [gui_source/CMakeLists.txt:76]() |
| `Qt5::Sql` | [gui_source/CMakeLists.txt:25]() | [gui_source/CMakeLists.txt:77]() |
| `Qt5::Network` | [gui_source/CMakeLists.txt:26]() | [gui_source/CMakeLists.txt:78]() |
| `Qt5::Script` | [gui_source/CMakeLists.txt:27]() | [gui_source/CMakeLists.txt:79]() |
| `Qt5::ScriptTools` | [gui_source/CMakeLists.txt:28]() | [gui_source/CMakeLists.txt:80]() |

Sources: [gui_source/CMakeLists.txt:19-80](), [configure.ac:4-11]()

---

## Third-Party Native Library Dependencies

The following libraries are built as static libraries via the four native submodule subdirectories and then linked into `xpeviewer`. They are not discovered via `find_package`; instead, they come from the `add_subdirectory` calls in the root `CMakeLists.txt`.

**`xpeviewer` native library link graph**

```mermaid
graph LR
    exe["xpeviewer\n(executable)"]

    bzip2["bzip2\n(from XArchive)"]
    lzma["lzma\n(from XArchive)"]
    zlib["zlib\n(from XArchive)"]
    ppmd["ppmd\n(from XArchive)"]
    capstone["capstone\n(from XCapstone)"]
    cppfilt["cppfilt\n(from XCppfilt)"]
    yara["yara\n(from XYara)"]

    exe --> bzip2
    exe --> lzma
    exe --> zlib
    exe --> ppmd
    exe --> capstone
    exe --> cppfilt
    exe --> yara
```

Sources: [gui_source/CMakeLists.txt:64-70](), [CMakeLists.txt:18-22]()

---

## Preprocessor Definitions

Three feature-enabling definitions are set at the top of `gui_source/CMakeLists.txt` [gui_source/CMakeLists.txt:30-32](). These activate conditional compilation in the format-parsing submodules.

| Definition | Effect |
|---|---|
| `USE_DEX` | Enables DEX (Android bytecode) format support |
| `USE_PDF` | Enables PDF format support |
| `USE_ARCHIVE` | Enables archive format support (ZIP, 7-zip, etc.) |

A fourth definition, `QT_SCRIPT_LIB`, is added in the root file [CMakeLists.txt:9]() to ensure the Qt Script module is available globally.

Sources: [gui_source/CMakeLists.txt:30-32](), [CMakeLists.txt:9]()

---

## Platform-Specific Configuration

### Windows

On Windows, two additional system libraries are linked to support PE Authenticode signature verification:

- `Wintrust` [gui_source/CMakeLists.txt:83]()
- `Crypt32` [gui_source/CMakeLists.txt:84]()

### macOS

On macOS [gui_source/CMakeLists.txt:50-58]():

- The target is built as a `MODULE` (bundle) rather than an executable.
- `MACOSX_BUNDLE_GUI_IDENTIFIER` is set to `ntinfo.xpeviewer`.
- The bundle icon is set to `../icons/main.icns`.
- Two compiler warning suppressions are applied: `-Wno-deprecated-declarations` and `-Wno-switch` [CMakeLists.txt:14-15]().
- The architecture is fixed to `x86_64` via `CMAKE_OSX_ARCHITECTURES` [CMakeLists.txt:13]().

Sources: [CMakeLists.txt:11-16](), [gui_source/CMakeLists.txt:50-62](), [gui_source/CMakeLists.txt:82-85]()

---

## Output Layout

All compiled artifacts are written to a `release/` directory at the root of the repository (one level above `gui_source/`):

```
release/
  xpeviewer           ← executable (Linux/Windows) or .dylib bundle (macOS)
```

This is controlled by the three output directory variables in [gui_source/CMakeLists.txt:15-17]():
- `CMAKE_ARCHIVE_OUTPUT_DIRECTORY`
- `CMAKE_LIBRARY_OUTPUT_DIRECTORY`
- `CMAKE_RUNTIME_OUTPUT_DIRECTORY`

All three are set to `../release`.

Sources: [gui_source/CMakeLists.txt:14-17]()

---

## Install Rules

The `install()` calls in the root `CMakeLists.txt` [CMakeLists.txt:24-36]() use `GNUInstallDirs` standard variables. On Linux, a full system installation places the following items:

| Source path | Destination | Purpose |
|---|---|---|
| `xpeviewer` binary | `${CMAKE_INSTALL_LIBDIR}` (Linux) or default (Windows) | Main executable |
| `LINUX/xpeviewer.desktop` | `${CMAKE_INSTALL_DATAROOTDIR}/applications/` | Desktop menu entry |
| `LINUX/hicolor/` | `${CMAKE_INSTALL_DATAROOTDIR}/icons/` | Application icons (multiple resolutions) |
| `XStyles/qss/` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer/` | Qt style sheets |
| `signatures/crypto.db` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer/signatures/` | Crypto signature database |
| `images/` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer/` | Bundled image assets |

On Windows, only the binary itself is installed (no desktop entry or icon paths).

**Install layout diagram**

```mermaid
graph TD
    install["make install"]
    bin["PREFIX/lib/\n(xpeviewer binary)"]
    desktop["PREFIX/share/applications/\n(xpeviewer.desktop)"]
    icons["PREFIX/share/icons/hicolor/\n(app icons)"]
    qss["PREFIX/lib/xpeviewer/qss/\n(XStyles/qss/)"]
    sigdb["PREFIX/lib/xpeviewer/signatures/\n(signatures/crypto.db)"]
    images["PREFIX/lib/xpeviewer/images/\n(images/)"]

    install --> bin
    install --> desktop
    install --> icons
    install --> qss
    install --> sigdb
    install --> images
```

Sources: [CMakeLists.txt:24-36]()

---

## Alternative Build Systems

### QMake (`build_libs/build_libs.pro`)

[build_libs/build_libs.pro:1-4]() is a Qt `.pro` subdirs project that builds only the four native dependency libraries. It does not build the `xpeviewer` executable.

```
TEMPLATE      = subdirs
SUBDIRS       += ../XArchive
SUBDIRS       += ../XCapstone
SUBDIRS       += ../XCppfilt
SUBDIRS       += ../XYara
```

This file is used by CI scripts on certain platforms as a library pre-build step before a full QMake or CMake build.

### Autoconf / `configure`

[configure.ac:1-24]() verifies that the required Qt5 modules are present via `pkg-config`, then locates `qmake` (or `qmake-qt5`) and invokes it on `xpeviewer_source.pro` to generate the Makefile. Running `./configure && make` is the complete build sequence for this path.

The modules checked are: `Qt5Core`, `Qt5Gui`, `Qt5Widgets`, `Qt5Sql`, `Qt5Script`, `Qt5ScriptTools`, `Qt5Network` — all requiring version ≥ 5.2.0 [configure.ac:4-11]().

The `configure` shell script [configure:1-3]() is a generated file (GNU Autoconf 2.71) and should not be edited directly.

Sources: [configure.ac:1-24](), [configure:1-3](), [build_libs/build_libs.pro:1-4]()

---

