<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 6 Build System and Deployment · fetched 2026-11-16 -->

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSES.md](LICENSES.md)
- [Makefile](Makefile)
- [src/core/system.cc](src/core/system.cc)
- [src/forced-includes/implot.h](src/forced-includes/implot.h)
- [src/main/complain.mm](src/main/complain.mm)
- [src/main/mainthunk.cc](src/main/mainthunk.cc)
- [src/support/djbhash.h](src/support/djbhash.h)
- [third_party/gl3w/GL/gl3w-list.h](third_party/gl3w/GL/gl3w-list.h)
- [third_party/gl3w/GL/gl3w-throwers.cc](third_party/gl3w/GL/gl3w-throwers.cc)
- [third_party/gl3w/GL/gl3w.c](third_party/gl3w/GL/gl3w.c)
- [third_party/gl3w/GL/gl3w.h](third_party/gl3w/GL/gl3w.h)
- [third_party/gl3w/GL/glcorearb.h](third_party/gl3w/GL/glcorearb.h)
- [third_party/gl3w/GL/khrplatform.h](third_party/gl3w/GL/khrplatform.h)
- [vsprojects/common.props](vsprojects/common.props)
- [vsprojects/implot/implot.vcxproj](vsprojects/implot/implot.vcxproj)
- [vsprojects/implot/implot.vcxproj.filters](vsprojects/implot/implot.vcxproj.filters)
- [vsprojects/pcsx-redux.sln](vsprojects/pcsx-redux.sln)
- [xmake.lua](xmake.lua)

</details>



This document covers PCSX-Redux's multi-platform build system, continuous integration pipeline, and deployment processes. The build system supports Windows, Linux, macOS, and cross-compilation targets, utilizing GNU Make, MSBuild, and `xmake`, alongside containerized environments and declarative Nix flakes.

For detailed instructions on building from source across platforms, see [Building from Source](#6.1). For information regarding GitHub Actions and automated test pipelines, see [Continuous Integration](#6.2). For a catalog of all vendored libraries and submodules, see [Third-Party Dependencies](#6.3).

## Build System Architecture

PCSX-Redux employs multiple build toolchains to accommodate diverse platforms and development preferences:

```mermaid
graph TB
    subgraph "BuildSystems[Build Systems]"
        GNUMake["GNU Make<br/>Makefile"]
        MSBuild["MSBuild<br/>vsprojects/pcsx-redux.sln"]
        XMake["xmake<br/>xmake.lua"]
    end
    
    subgraph "SourceManagement[Source Management]"
        GitSubmodules[".gitmodules<br/>Git Submodules"]
        SourceTree["src/<br/>Core Source Code"]
        ThirdParty["third_party/<br/>External Libraries"]
    end
    
    subgraph "PlatformTargets[Platform Targets]"
        LinuxBuild["Linux x86_64/ARM64<br/>AppImage"]
        WindowsBuild["Windows x64<br/>Portable ZIP"]
        MacOSBuild["macOS Intel/ARM<br/>DMG Bundle"]
        WasmBuild["WASM / WebGL2<br/>Emscripten Target"]
    end
    
    GNUMake --> LinuxBuild
    GNUMake --> MacOSBuild
    MSBuild --> WindowsBuild
    XMake --> WasmBuild
    XMake --> LinuxBuild
    
    GitSubmodules --> ThirdParty
    SourceTree --> GNUMake
    SourceTree --> MSBuild
    SourceTree --> XMake
    ThirdParty --> GNUMake
    ThirdParty --> MSBuild
    ThirdParty --> XMake
```

The primary build driver for Linux and macOS is GNU Make (`Makefile`) [Makefile:1-127](). Windows development relies on Visual Studio and MSBuild solutions (`vsprojects/pcsx-redux.sln`) [vsprojects/pcsx-redux.sln:1-108]() sharing properties via `vsprojects/common.props` [vsprojects/common.props:1-27](). Additionally, `xmake` (`xmake.lua`) [xmake.lua:1-146]() provides modern cross-platform configuration including WebAssembly targets.

Sources: `Makefile`, `vsprojects/pcsx-redux.sln`, `vsprojects/common.props`, `xmake.lua`, `.gitmodules`

## Platform-Specific Build Configurations

### GNU Make and xmake

The GNU Make system supports standard configurations such as `Release`, `Debug`, `Coverage`, `asan`, `ubsan`, `lto`, and `ReleaseWithTracy` [Makefile:78-91](). It automatically detects packages via `pkg-config` [Makefile:12]() and builds necessary local libraries like LuaJIT [Makefile:111](). Similarly, `xmake` [xmake.lua:9]() orchestrates debug/release modes and handles package requirements across platforms, including conditional compilation for WebAssembly environments [xmake.lua:15-40]().

For detailed step-by-step instructions on setting up toolchains, compiling targets, and packaging outputs (such as AppImages and DMGs), see [Building from Source](#6.1).

Sources: `Makefile:1-127`, `xmake.lua:1-146`

### Visual Studio and MSBuild

Windows builds are driven by MSBuild through `vsprojects/pcsx-redux.sln` [vsprojects/pcsx-redux.sln:1-108](), which orchestrates projects like `mainthunk.vcxproj` [vsprojects/pcsx-redux.sln:6](), `core.vcxproj` [vsprojects/pcsx-redux.sln:14](), and `gui.vcxproj` [vsprojects/pcsx-redux.sln:30](). Global compiler definitions, language standards (`stdcpplatest`), and include directories are centralized in `vsprojects/common.props` [vsprojects/common.props:1-27](). Sentry crash reporting and win32 entrypoint logic are integrated in `src/main/mainthunk.cc` [src/main/mainthunk.cc:28-60]().

For further details on Visual Studio workflows, task configurations, and debugging setups, see [Building from Source](#6.1).

Sources: `vsprojects/pcsx-redux.sln`, `vsprojects/common.props`, `src/main/mainthunk.cc`

## Continuous Integration and Deployment

PCSX-Redux maintains an extensive CI/CD infrastructure using GitHub Actions and Azure Pipelines to validate pull requests and generate releases. Workflows cover Linux and macOS containerized builds, ASAN/UBSAN checks, code coverage analysis, and cross-compiled MIPS toolchain generation.

```mermaid
graph TD
    subgraph "CIEnvironments[CI Environments]"
        GitHubActions["GitHub Actions<br/>.github/workflows/"]
        AzurePipelines["Azure Pipelines<br/>Pipeline Triggers"]
    end
    
    subgraph "ValidationPipelines[Validation & Build]"
        LinuxBuildCI["Linux Build & AppImage<br/>linux-build.yml"]
        MacOSBuildCI["macOS Native Build<br/>macos-build.yml"]
        Sanitizers["Sanitizers & Coverage<br/>ASAN/UBSAN/Coverage"]
        ToolchainBuild["MIPS Toolchain<br/>OpenBIOS & Nugget"]
    end
    
    subgraph "DeploymentArtifacts[Deployment Artifacts]"
        AppImageOut["Linux AppImage"]
        DMGOut["macOS DMG"]
        OpenBIOSBin["OpenBIOS Binaries"]
    end
    
    GitHubActions --> LinuxBuildCI
    GitHubActions --> MacOSBuildCI
    GitHubActions --> Sanitizers
    GitHubActions --> ToolchainBuild
    
    LinuxBuildCI --> AppImageOut
    MacOSBuildCI --> DMGOut
    ToolchainBuild --> OpenBIOSBin
```

For comprehensive details on workflow triggers, sanitizers, test harnesses, and automated deployment scripts, see [Continuous Integration](#6.2).

Sources: `.github/workflows/`, `Makefile`

## Third-Party Dependency Management

External libraries are managed via Git submodules `.gitmodules` [.gitmodules:1-115](), covering UI frameworks (`imgui`, `implot`), core utilities (`libuv`, `fmt`, `zlib`), scripting (`luajit`), disassembly (`capstone`), and graphics/shaders (`thorvg`, `zep`, `gl3w`). These libraries are integrated directly into the `Makefile`, `xmake.lua`, and MSBuild project files. OpenGL loading and function resolution are managed via `third_party/gl3w/GL/gl3w.c` [third_party/gl3w/GL/gl3w.c:1-51]() and `third_party/gl3w/GL/gl3w-throwers.cc` [third_party/gl3w/GL/gl3w-throwers.cc:1-57]().

```mermaid
graph LR
    subgraph "Submodules[.gitmodules]"
        ImGui["third_party/imgui"]
        LuaJIT["third_party/luajit"]
        LibUV["third_party/libuv"]
        Capstone["third_party/capstone"]
        Gl3w["third_party/gl3w"]
    end
    
    subgraph "BuildIntegration[Build Integration]"
        Makefile["Makefile"]
        XMakeFile["xmake.lua"]
        MSBuild["vsprojects/pcsx-redux.sln"]
    end
    
    ImGui --> Makefile
    ImGui --> XMakeFile
    ImGui --> MSBuild
    
    LuaJIT --> Makefile
    LuaJIT --> XMakeFile
    LuaJIT --> MSBuild
    
    LibUV --> Makefile
    LibUV --> XMakeFile
    LibUV --> MSBuild
    
    Capstone --> Makefile
    Capstone --> XMakeFile
    Capstone --> MSBuild
    
    Gl3w --> Makefile
    Gl3w --> XMakeFile
    Gl3w --> MSBuild
```

For a complete catalog of vendored headers, submodules, licensing notes (`LICENSES.md` [LICENSES.md:1-72]), and wiring details, see [Third-Party Dependencies](#6.3).

Sources: `.gitmodules`, `LICENSES.md`, `Makefile`, `xmake.lua`, `third_party/gl3w/GL/gl3w.c`, `third_party/gl3w/GL/gl3w-throwers.cc`

---

