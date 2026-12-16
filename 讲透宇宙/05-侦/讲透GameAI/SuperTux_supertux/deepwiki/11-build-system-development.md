<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 11 Build System & Development · fetched 2026-11-12 -->

# Build System & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci_scripts/build_appimage.sh
- .ci_scripts/deploy.sh
- .ci_scripts/package.sh
- .github/workflows/gnulinux.yml
- .github/workflows/lint.yml
- .github/workflows/macos.yml
- .github/workflows/scripting.yml
- .github/workflows/translation_templates.yml
- .github/workflows/translations.yml
- .github/workflows/wasm.yml
- .github/workflows/wiki.yml
- .github/workflows/windows.yml
- CMakeLists.txt
- CONTRIBUTING.md
- INSTALL.md
- NEWS.md
- README.md
- flake.lock
- flake.nix
- guix.scm
- makedist.sh
- makepot.sh
- mk/cmake/SuperTux/BuildCPack.cmake
- mk/cmake/SuperTux/BuildInstall.cmake
- mk/cmake/SuperTux/WarningFlags.cmake
- mk/cppcheck/include/SDL.h
- mk/emscripten/template.html.in
- org.supertuxproject.SuperTux.metainfo.xml
- src/main.cpp
- src/port/emscripten.hpp
- src/supertux/error_handler.cpp
- src/supertux/error_handler.hpp
- src/util/gettext.hpp
- tools/extract_strings.py

</details>



This page serves as a high-level parent guide to SuperTux's build system, compilation options, CI/CD pipeline, contribution guidelines, development utilities, and testing framework. Detailed technical specifications, step-by-step instructions, and comprehensive workflows are documented in the respective child pages.

Sources: [CMakeLists.txt:20-33](), [INSTALL.md:1-50]()

---

## 11.1. Build Configuration

SuperTux uses a robust CMake-based build system to manage cross-platform compilation, external dependencies via `vcpkg` or system package managers, and third-party submodules [CMakeLists.txt:38-185](), [INSTALL.md:46-72](). Supported platform targets include Linux, Windows (MSVC/MinGW), macOS, Android, and WebAssembly (WASM via Emscripten).

```mermaid
flowchart TD
    subgraph "BuildConfiguration"
        CMakeFile["CMakeLists.txt"] --> CheckDeps["ConfigureChecks.cmake"]
        CheckDeps --> AddPkg["AddPackage.cmake"]
        AddPkg --> FindLib["Find Dependencies (fmt, glm, SDL3, PhysFS)"]
        FindLib --> GenBuild["Generate Build Targets (supertux2)"]
    end
    
    subgraph "PlatformTargets"
        GenBuild --> WinTarget["Windows MSI/Portable (.github/workflows/windows.yml)"]
        GenBuild --> LinuxTarget["Linux AppImage/Binaries (.github/workflows/gnulinux.yml)"]
        GenBuild --> MacTarget["macOS DMG (.github/workflows/macos.yml)"]
        GenBuild --> WebTarget["WebAssembly (.github/workflows/wasm.yml)"]
    end
    
    Sources: CMakeLists.txt:38-185, .github/workflows/windows.yml:29-50
```

For complete instructions on requirements, dependency trees, configuring build flags (`CMAKE_BUILD_TYPE`, `ENABLE_DISCORD`, `WERROR`), and cross-compiling across desktop and mobile targets, see [Build Configuration](#11.1).

Sources: [CMakeLists.txt:38-185](), [INSTALL.md:46-160]()

---

## 11.2. Continuous Integration

Automated continuous integration and deployment pipelines are driven via GitHub Actions to validate code health, compile across diverse toolchains, and package production-ready artifacts for public release [README.md:26-37](), [.github/workflows/windows.yml:18-45]().

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        Trigger["Workflow Trigger (push, pull_request)"] --> Checkout["actions/checkout@v4 (submodules: recursive)"]
        Checkout --> SetupDeps["Install/Restore Dependencies (vcpkg / apt)"]
        SetupDeps --> ConfigureCMake["cmake .. (ConfigBuild)"]
        ConfigureCMake --> BuildExec["cmake --build ."]
        BuildExec --> PackageArtifacts["CPack / Package Scripts (.ci_scripts/package.sh)"]
        PackageArtifacts --> UploadArtifact["actions/upload-artifact@v4"]
    end
    
    Sources: .github/workflows/windows.yml:45-124, .github/workflows/gnulinux.yml:50-204
```

For detailed documentation regarding workflow jobs, matrix configurations, static analysis linting (`.github/workflows/lint.yml`), packaging steps, and deployment targets, see [Continuous Integration](#11.2).

Sources: [.github/workflows/windows.yml:18-178](), [.github/workflows/gnulinux.yml:29-205](), [.github/workflows/lint.yml:17-57]()

---

## 11.3. Coding Standards

SuperTux enforces strict C++17 coding guidelines, naming conventions, and architectural best practices to maintain codebase coherence and cross-platform safety [CMakeLists.txt:58-61](). Contributors are expected to adhere to smart pointer memory management policies (`std::unique_ptr`), proper class finalization, and explicit warning configurations [INSTALL.md:123-130]().

For a full breakdown of code formatting rules, namespace organizations, contribution workflows, and pull request procedures, see [Coding Standards](#11.3).

Sources: [CMakeLists.txt:58-61](), [INSTALL.md:123-130]()

---

## 11.4. Development Tools

A variety of internal utilities, command-line flags, and helper scripts are provided within the codebase to aid debugging, asset conversion, documentation generation, and error tracing [src/supertux/error_handler.cpp:57-66]().

For documentation on using the in-game debug console, runtime flags, string extraction scripts (`tools/extract_strings.py`), localization template generators (`makepot.sh`), and backtrace analyzers (`ErrorHandler`), see [Development Tools](#11.4).

Sources: [src/supertux/error_handler.cpp:57-66](), [makepot.sh:1-56]()

---

## 11.5. Testing

SuperTux incorporates automated testing setups to verify engine logic and prevent regressions. Unit tests are structured to run independently or integrate directly into the CMake build target framework.

For details on unit test layouts under `tests/unit`, execution commands, code coverage configurations, and testing target options, see [Testing](#11.5).

Sources: [.github/workflows/gnulinux.yml:34-46](), [.github/workflows/gnulinux.yml:197-197]()

---

