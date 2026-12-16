<!-- source: DeepWiki mcp.deepwiki.com · repo worawit/blutter · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)
- [blutter/src/pch.h](blutter/src/pch.h)

</details>



This guide is a practical reference for contributors covering the repository layout, development build workflows, and how to extend or debug the tool.

- For usage instructions, see page 1.2.
- For system architecture details, see page 2.
- For Dart SDK version compatibility details, see page 6.1.
- For adding new analysis patterns, see page 6.2.
- For troubleshooting common failures, see page 6.3.

## Development Environment Setup

Blutter requires C++20, specifically the `<format>` library. Requirements vary by platform:

| Platform | Compiler | Required Version | System Packages |
|----------|----------|------------------|-----------------|
| Linux (Debian/Ubuntu) | GCC | ≥ 13 | `cmake ninja-build pkg-config libicu-dev libcapstone-dev` |
| Windows | MSVC | Latest | Visual Studio "Desktop development with C++" + "C++ CMake tools" |
| macOS Sequoia | Clang (XCode) | Latest | `cmake ninja pkg-config icu4c capstone` (via brew) |
| macOS Ventura/Sonoma | Clang | ≥ 16 | `llvm@16 cmake ninja pkg-config icu4c capstone` (via brew) |

All platforms also require Python 3 with `pyelftools` and `requests`.

> **Note (Linux):** Use only Debian/Ubuntu versions that ship `gcc>=13` from their main repository. Ported GCC on older distributions does not work.

Sources: [README.md:10-50]()

## Repository Layout

**Top-level directory map:**

| Directory | Purpose | Deletable? |
|-----------|---------|------------|
| `bin/` | Cached Blutter executables (`blutter_dartvm<ver>_<os>_<arch>`) | No |
| `blutter/` | C++ source code and `CMakeLists.txt` | No |
| `build/` | CMake build artifacts | Yes |
| `dartsdk/` | Sparse Dart SDK git checkout | Yes |
| `external/` | Windows-only third-party libs (capstone, icu) | No |
| `packages/` | Built static Dart VM libraries | No |
| `scripts/` | Python build orchestration scripts | No |

**Diagram: Repository Files to Code Entities**

```mermaid
graph TD
    subgraph "scripts/"
        BP["blutter.py"]
        EDI["extract_dart_info.py"]
        DFB["dartvm_fetch_build.py"]
        SRCLIST["dartvm_create_srclist.py"]
        VERFILE["dartvm_make_version.py"]
        INITWIN["init_env_win.py"]
    end

    subgraph "blutter/"
        BCMAKE["blutter/CMakeLists.txt"]
        PCH["blutter/src/pch.h"]
        MAIN["blutter/src/main.cpp"]
        DARTAPP["blutter/src/DartApp.cpp"]
        CA["blutter/src/CodeAnalyzer.cpp"]
        DD["blutter/src/DartDumper.cpp"]
        FW["blutter/src/FridaWriter.cpp"]
        SRCLST["blutter/sourcelist.cmake"]
    end

    subgraph "scripts/ (templates)"
        SCMAKE["scripts/CMakeLists.txt"]
        FRIDA_TPL["scripts/frida.template.js"]
    end

    BP --> EDI
    BP --> DFB
    DFB --> SRCLIST
    DFB --> VERFILE
    SRCLIST --> SRCLST
    SCMAKE --> BCMAKE
    BCMAKE --> MAIN
    MAIN --> DARTAPP
    MAIN --> CA
    MAIN --> DD
    MAIN --> FW
    PCH --> DARTAPP
    PCH --> CA
    FRIDA_TPL --> FW
```

Sources: [README.md:65-80](), [blutter/CMakeLists.txt:1-116]()

## Development Build Workflows

### Standard Build

`blutter.py` orchestrates the full pipeline: it detects the Dart version from `libflutter.so`, checks the `bin/` cache, and if necessary clones and compiles the matching Dart SDK before building and running the Blutter executable.

**Diagram: `blutter.py` Development Build Flow**

```mermaid
flowchart TD
    A["python3 blutter.py path/to/arm64-v8a outdir"] --> B["extract_dart_info.py\ndetect version from libapp.so + libflutter.so"]
    B --> C{"bin/ cache hit?"}
    C -- "Yes" --> G["invoke blutter_dartvm{ver}_{os}_{arch}"]
    C -- "No" --> D["dartvm_fetch_build.py\ncheckout_dart()"]
    D --> E["dartvm_create_srclist.py\n→ sourcelist.cmake"]
    E --> F["cmake + ninja\n→ packages/ static lib\n→ blutter/CMakeLists.txt\n→ bin/blutter_dartvm{ver}_{os}_{arch}"]
    F --> G
    G --> H["asm/ objs.txt pp.txt blutter_frida.js"]
```

Sources: [README.md:44-56](), [blutter/CMakeLists.txt:11-13]()

### Force Rebuild

After pulling updates, force a rebuild of the Blutter executable:

```
python3 blutter.py path/to/arm64-v8a out_dir --rebuild
```

Sources: [README.md:52-56]()

### Visual Studio Solution (Windows Development)

On Windows, generate a `.sln` file to enable full debugger support for the C++ tool inside Visual Studio:

```
python blutter.py path\to\lib\arm64-v8a build\vs --vs-sln
```

When the CMake generator detects `Visual Studio`, `blutter/CMakeLists.txt` sets the startup project and debugger command arguments, and enables the `SEMIDBG` define so that `ASSERT` works against the release-mode Dart VM library.

The relevant CMake block is at [blutter/CMakeLists.txt:58-63]().

Sources: [README.md:75-79](), [blutter/CMakeLists.txt:50-76]()

### Compile-Time Feature Flags

`blutter/CMakeLists.txt` passes several `-D` defines that control which code paths are compiled. These are set based on the detected Dart version:

| Define | Effect |
|--------|--------|
| `OLD_MAP_SET_NAME` | Alias `Map`/`Set` to `LinkedHashMap`/`LinkedHashSet` in older SDKs |
| `OLD_MAP_NO_IMMUTABLE` | Also alias `ConstMap`/`ConstSet` for SDKs without immutable variants |
| `HAS_TYPE_REF` | Enable `DartTypeRef` handling |
| `HAS_RECORD_TYPE` | Enable `DartRecordType` handling |
| `NO_INIT_LATE_STATIC_FIELD` | Alias `InitLateStaticFieldStub` → `InitStaticFieldStub` |
| `NO_CODE_ANALYSIS` | Exclude the entire `CodeAnalyzer` module |
| `UNIFORM_INTEGER_ACCESS` | Use `obj.Value()` instead of `obj.value()` for Dart 3.6+ |
| `SEMIDBG` | Re-enable `ASSERT` macro in release+debug builds |

These defines are consumed by compatibility macros in [blutter/src/pch.h:40-113]().

For full details on version compatibility, see page 6.1.

Sources: [blutter/CMakeLists.txt:80-110](), [blutter/src/pch.h:40-113]()

## Extending the Tool

For a step-by-step guide to adding new ARM64 analysis patterns — including writing matcher functions, defining new `ILKind` values, and registering them in `FunctionAnalyzer` — see page 6.2.

For Dart SDK version compatibility mechanisms (`pch.h` macros, CMake feature flags, and version-specific patches in `dartvm_fetch_build.py`), see page 6.1.

## Contributing to Blutter

### Development Workflow

**Diagram: Contributor cycle — scripts and flags involved**

```mermaid
flowchart LR
    A["1. Setup environment\n(platform packages)"] --> B["2. Create feature branch"]
    B --> C["3. Implement changes\n(blutter/src/*.cpp)"]
    C --> D["4. python3 blutter.py ... --rebuild\nor use --vs-sln on Windows"]
    D --> E["5. Test with a sample\nlibapp.so"]
    E -- "Fails" --> C
    E -- "Passes" --> F["6. Submit Pull Request"]
```

Sources: [README.md:52-56](), [README.md:75-79]()

### Key Extension Points

| Component | Primary Files | Extension Area |
|-----------|--------------|----------------|
| `CodeAnalyzer` / `FunctionAnalyzer` | `blutter/src/CodeAnalyzer.cpp` | ARM64 pattern matching (see page 6.2) |
| `ILInstr` hierarchy | `blutter/src/il.h` | New IL instruction kinds |
| `DartDumper` | `blutter/src/DartDumper.cpp` | New output formats |
| `FridaWriter` | `blutter/src/FridaWriter.cpp` | Frida agent enhancements |
| `pch.h` + `CMakeLists.txt` | `blutter/src/pch.h`, `blutter/CMakeLists.txt` | Dart version compatibility (see page 6.1) |

Sources: [README.md:81-91](), [blutter/CMakeLists.txt:1-116]()

## Adding New Features

Key areas for enhancement, as outlined in the TODO section:

### Code Analysis Improvements

```mermaid
graph LR
    code["Code Analysis"] --> func_args["Function arguments\nand return types"]
    code --> patterns["Code pattern\npseudocode generation"]
    code --> obfuscation["Obfuscated app\nsupport"]
```

### Output Generation Enhancements

```mermaid
graph LR
    output["Output System"] --> frida["Better Frida Scripts"]
    frida --> internal["More internal classes"]
    frida --> modification["Object modification"]
    output --> ios["iOS Binary Support"]
    output --> pkg["Direct APK/IPA Input"]
```

Sources: [README.md:81-91]()

## Troubleshooting Development Issues

Common issues and solutions:

| Issue | Possible Solution |
|-------|-------------------|
| Build fails with compiler errors | Ensure you have the correct compiler version (g++>=13, Clang>=16) |
| Dart VM compatibility issues | Check `pch.h` for version-specific macros that may need updating |
| Windows build errors | Use "x64 Native Tools Command Prompt" and run `init_env_win.py` |
| New Dart version not working | Update `dartvm_fetch_build.py` to support the new version |

For Linux users, ensure you're using a distribution with gcc>=13 in its main repository. Using ported gcc versions on older distributions is not supported.

Sources: [README.md:16-19](), [pch.h:9-115]()

## License and Contribution Policy

Blutter is released under the MIT License, which allows for modification and redistribution with minimal restrictions. All contributions should maintain compatibility with this license.

Sources: [LICENSE:1-22]()

---

