<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 2 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SConstruct
- core/SCsub
- drivers/SCsub
- drivers/register_driver_types.cpp
- editor/SCsub
- editor/icons/SCsub
- main/SCsub
- methods.py
- modules/SCsub
- modules/modules_builders.py
- platform/SCsub
- platform/android/SCsub
- platform/android/detect.py
- platform/ios/detect.py
- platform/linuxbsd/detect.py
- platform/macos/detect.py
- platform/visionos/detect.py
- platform/web/detect.py
- platform/windows/SCsub
- platform/windows/detect.py
- platform_methods.py

</details>



This page provides an overview of Godot's SCons-based build system, including its entry point, platform scanning, build options, module discovery, and compilation hierarchy. For deeper technical details, see the child pages:
- [Build Configuration](#2.1) — SConstruct entry point, `methods.py` utilities, build options, and compiler setup;
- [Platform Detection](#2.2) — platform-specific detection scripts (`detect.py`), compiler, linker, and flags configuration;
- [Module System](#2.3) — module discovery, detection, SCsub build scripts, and dependencies;
- [CI/CD and Static Checks](#2.4) — continuous integration workflows, static analysis, and test infrastructure.

---

## Overview

Godot uses the [SCons](https://scons.org) build system to orchestrate multi-platform and multi-configuration compilation. The entire build process is controlled by a single root `SConstruct` script. Key roles of `SConstruct` include:

1. Loading internal helper modules such as `methods.py`, `platform_methods.py`, and others, which provide build utility functions and environment extensions [SConstruct:25-54]().
2. Scanning all subdirectories under `platform/` for presence of `detect.py` which identifies supported build platforms and provides platform-specific options and build configuration [SConstruct:77-109]().
3. Defining and parsing configurable build options (architecture, target type, optimization settings, etc.), including user overrides via `custom.py` or specified build profiles [SConstruct:149-187]().
4. Detecting built-in and custom modules, integrating their configuration options and source files.
5. Setting up the SCons environment by selecting appropriate build tools, flags, and environment variables guided by the platform-specific `configure()` functions [SConstruct:115-140]().
6. Delegating compilation tasks to a hierarchy of `SCsub` scripts found under directories such as `core/`, `drivers/`, `scene/`, `editor/`, `modules/`, and `main/`.
7. Linking the final executable (or library) into the `bin/` directory with platform, target, and architecture-specific naming [methods.py:87-112]().

Godot's build system targets SCons 4.4 and Python 3.10 or newer as minimum requirements [SConstruct:4-5]().

Sources: [SConstruct:1-115](), [SConstruct:149-200](), [methods.py:87-112]()

---

## Build Invocation Summary

A typical build command is:

```bash
scons platform=<platform> target=<target> [options...]
```

- The `platform` option selects the OS and hardware target (e.g., `linuxbsd`, `windows`, `android`, `web`) [SConstruct:161]().
- The `target` chooses the build type, commonly [SConstruct:162-166]():
  - `editor` - full editor build with debug tools enabled;
  - `template_release` - optimized export template without debug code;
  - `template_debug` - debug export template.

The `SConstruct` script autodetects platforms by scanning each `platform/*` directory and loading its `detect.py` which implements:

- `can_build()`: returns if the current host supports building for that platform [platform/windows/detect.py:49-61]().
- `get_opts()`: platform-specific build option definitions [platform/linuxbsd/detect.py:29-76]().
- `get_tools()`: compilers and linkers to enable [platform/web/detect.py:33-35]().
- `configure(env)`: environment setup for compiler flags and toolchain paths [platform/android/detect.py:132-216]().

These are invoked automatically during build initialization [SConstruct:77-109]().

Sources: [SConstruct:77-109](), [SConstruct:160-187](), [platform/windows/detect.py:49-198](), [platform/android/detect.py:18-216](), [platform/web/detect.py:29-172]()

---

## Build Flow Diagram

```mermaid
flowchart TD
    A["scons invocation"] --> B["SConstruct (Root)"]
    B --> C["_helper_module loads helper scripts:\nmethods.py, platform_methods.py, gles3_builders.py, etc."]
    B --> D["Scan 'platform/*' directories\nimport detect.py files\ncall can_build(), get_opts(), get_flags()"]
    D --> E["Collect buildable platforms, options, and flags lists"]
    B --> F["Build Variables object (opts)\nwith core and platform options"]
    F --> G["Update environment (env) with options"]
    G --> H["Detect modules in modules/ and custom_modules/\nLoad module config.py for options/flags"]
    H --> I["Update env again with module options"]
    I --> J["Invoke platform detect.get_tools(env)\nAdd tools to env"]
    J --> K["Invoke platform detect.configure(env)\nSetup compiler, linker, and flags"]
    K --> L["Invoke SConscript calls into:\ncore/SCsub, drivers/SCsub, scene/SCsub,\n editor/SCsub, modules/SCsub, main/SCsub"]
    L --> M["Compile and link final output\nbin/godot.<platform>.<target>.<arch>[.console].exe"]
```

Sources: [SConstruct:25-109](), [SConstruct:158-187](), [methods.py:1-84]()

---

## Environment Setup and Extensions

Godot configures a root SCons environment with no default tools to avoid unwanted assumptions about the build host [SConstruct:115](). It adds Godot-specific methods directly onto `env`:

| Method | Purpose | Location |
|---|---|---|
| `add_source_files(files)` | Add source files (with SCU support) to compile in env | [methods.py:79-84]() |
| `add_library(name, sources)` | Define a static library target | [SConstruct:132]() |
| `add_shared_library(name, sources)` | Define a shared library target | [SConstruct:131]() |
| `add_program(name, sources)` | Define a program/executable target | [SConstruct:133]() |
| `disable_warnings()` | Disable warnings for a given env | [methods.py:114-119]() |
| `force_optimization_on_debug()` | Force optimizations even on debug target | [methods.py:122-130]() |
| `CommandNoCache()` | Define commands that skip scons cache | [SConstruct:134]() |

This extended environment API simplifies writing build logic in `SCsub` files and module config files. Object files and libraries are emitted into `bin/obj/` via `redirect_emitter` to cleanly separate generated build files from source code [methods.py:87-112]().

Sources: [SConstruct:115-139](), [methods.py:79-130]()

---

## Platform Detection and Configuration

Each target platform must supply a `platform/<platform>/detect.py` file. At startup, `SConstruct` imports each `detect.py` and calls `can_build()` to assemble the list of available platforms [SConstruct:77-109]().

For example:
- **Windows**: supports native build with MSVC or cross-build with MinGW-w64 [platform/windows/detect.py:175-198]().
- **Android**: requires `ANDROID_HOME` and the NDK; sets cross compilation toolchain paths and compiler flags [platform/android/detect.py:57-201]().
- **LinuxBSD**: detects POSIX hosts with `pkg-config`; supports clang/gcc and sanitizers [platform/linuxbsd/detect.py:18-175]().
- **Web**: uses the Emscripten toolchain with `emcc` and specialized WASM configuration [platform/web/detect.py:105-162]().

**Diagram: Platform Detection Code Relationships**

```mermaid
classDiagram
    class SConstruct {
        +scan("platform/*")
        +import detect
        +detect.can_build()
        +detect.get_opts()
        +detect.get_tools()
        +detect.configure()
    }
    class "platform/windows/detect.py" {
        +get_name(): "Windows"
        +can_build(): bool
        +get_opts(): list
        +get_tools(env): list
        +configure(env)
    }
    class "platform/android/detect.py" {
        +get_name(): "Android"
        +can_build(): bool
        +get_opts(): list
        +get_tools(env): list
        +configure(env)
    }
    class "platform/linuxbsd/detect.py" {
        +get_name(): "LinuxBSD"
        +can_build(): bool
        +get_opts(): list
        +get_tools(env): list
        +configure(env)
    }
    class "platform/web/detect.py" {
        +get_name(): "Web"
        +can_build(): bool
        +get_opts(): list
        +get_tools(env): list
        +configure(env)
    }

    SConstruct ..> "platform/windows/detect.py" : loads
    SConstruct ..> "platform/android/detect.py" : loads
    SConstruct ..> "platform/linuxbsd/detect.py" : loads
    SConstruct ..> "platform/web/detect.py" : loads
```

Sources: [SConstruct:77-109](), [platform/windows/detect.py:19-198](), [platform/android/detect.py:14-216](), [platform/linuxbsd/detect.py:13-94](), [platform/web/detect.py:25-172]()

---

## Module System and SCsub Compilation Hierarchy

Godot's codebase is modularized. Each component provides an `SCsub` script defining compilation. The build system uses multiple `SCsub` scripts at various levels:

- `core/SCsub`: Compiles core engine units and bundled thirdparty code like `zlib` or `zstd` [core/SCsub:83-165]().
- `drivers/SCsub`: Orchestrates audio, input, and rendering drivers (Vulkan, GLES3, etc.) [drivers/SCsub:11-70]().
- `editor/SCsub`: Compiles the editor application, including translations and icons [editor/SCsub:12-101]().
- `platform/<name>/SCsub`: Platform-specific source compilation and final linking [platform/windows/SCsub:15-119]().

**Diagram: Module and Compilation Dependency Flow**

```mermaid
flowchart BT
    core["core/SCsub\n(core sources)"] --> main
    drivers["drivers/SCsub\n(driver sources)"] --> main
    scene["scene/SCsub\n(scene sources)"] --> main
    editor["editor/SCsub\n(editor sources)"] --> main
    modules["modules/SCsub\n(module libraries)"] --> main
    main["main/SCsub\n(final binary link)"]
```

Sources: [platform/windows/SCsub:13-119](), [platform/android/SCsub:13-51](), [editor/SCsub:4-102](), [core/SCsub:12-165](), [drivers/SCsub:8-75]()

---

## Build Options Reference (Highlights)

Godot defines many build options via SCons `Variables` [SConstruct:158-187]().

| Option | Default | Description |
|---|---|---|
| `platform` (`p`) | - | Target platform (auto-discovered) |
| `target` | `editor` | Build target: `editor`, `template_release`, `template_debug` |
| `arch` | `auto` | CPU architecture (`x86_64`, `arm64`, `wasm32`, etc.) |
| `dev_build` | `False` | Enable development/debugging code (`DEV_ENABLED`) |
| `optimize` | `auto` | Optimization level: `none`, `debug`, `speed`, `size`, etc. |
| `lto` | `none` | Link-time optimization: `none`, `auto`, `thin`, `full` |
| `scu_build` | `False` | Use Single Compilation Unit build for faster builds [methods.py:55-74]() |

Sources: [SConstruct:160-187](), [methods.py:55-74](), [platform/android/detect.py:20-142](), [platform/windows/detect.py:201-210]()

---

## Build Output

- The final binary is placed into the `bin/` directory.
- Object files are redirected under `bin/obj/` [methods.py:87-112]().
- Platform-specific post-build steps (e.g., creating APKs for Android or APP bundles for macOS) are triggered by `SCsub` commands [platform/android/SCsub:113-118](), [platform/macos/detect.py:72]().

Sources: [methods.py:87-112](), [platform/windows/SCsub:114-120](), [platform/android/SCsub:51-118]()

---

## Summary Diagram: Natural Language to Code Entity Space Mapping

```mermaid
graph TD
    A["Godot Build System"] --> B[SConstruct (root build file)]
    B --> C1[Helper modules: methods.py, platform_methods.py, gles3_builders.py, ...]
    B --> C2[Platform detection: platform/*/detect.py]
    B --> C3[Build options: Defined with SCons Variables]
    B --> C4[Module detection: modules/*/config.py + SCsub]
    B --> C5[Compile hierarchy: SCsub scripts]
    B --> C6[Output binary: bin/godot.<platform>.<target>.<arch>]

    C2 --> D1["platform/windows/detect.py"]
    C2 --> D2["platform/android/detect.py"]
    C4 --> D3["modules/SCsub and module config.py"]
    C5 --> D4["core/SCsub, drivers/SCsub, scene/SCsub, editor/SCsub, main/SCsub"]

    subgraph "Helper Modules"
      C1
    end
    subgraph "Platform Detection Scripts"
      D1
      D2
    end
    subgraph "Module System"
      D3
    end
    subgraph "Compilation"
      D4
    end
```

Sources: [SConstruct:25-109](), [methods.py:1-84](), [platform/windows/detect.py:19-198](), [platform/android/detect.py:14-216](), [core/SCsub](), [drivers/SCsub](), [editor/SCsub]()

---

## Further Reading

- **[Build Configuration](#2.1)** — Explains the root build script details and build targets.
- **[Platform Detection](#2.2)** — In-depth coverage of each platform's detection scripts.
- **[Module System](#2.3)** — Details about module detection and dependency management.
- **[CI/CD and Static Checks](#2.4)** — Overview of continuous integration workflows and test infrastructure.

Sources: [SConstruct:1-187](), [methods.py:1-130](), [platform/windows/detect.py:19-198](), [platform/android/detect.py:14-216](), [platform/linuxbsd/detect.py:13-94](), [platform/web/detect.py:25-172](), [platform/windows/SCsub:13-119](), [platform/android/SCsub:13-118](), [editor/SCsub:4-102]()

---

