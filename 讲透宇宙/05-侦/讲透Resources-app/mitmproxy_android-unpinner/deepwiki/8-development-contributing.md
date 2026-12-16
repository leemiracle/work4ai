<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 8 Development & Contributing · fetched 2026-11-16 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [android_unpinner/__init__.py](android_unpinner/__init__.py)
- [android_unpinner/vendor/build_tools/NOTICE.txt](android_unpinner/vendor/build_tools/NOTICE.txt)
- [pyproject.toml](pyproject.toml)

</details>



This page provides guidance for developers who want to contribute to or modify the android-unpinner codebase. It covers the project structure, development environment setup, build system, and contribution workflow.

For detailed information about the build and packaging system, see [Build and Packaging](#8.1). For licensing information about bundled components, see [Licensing](#8.2).

## Project Structure

The android-unpinner project follows a standard Python package structure with vendored dependencies bundled within the package distribution.

```mermaid
graph TB
    subgraph "Repository Root"
        PYPROJECT["pyproject.toml<br/>Build configuration"]
        MANIFEST["MANIFEST.in<br/>Package manifest"]
        GITIGNORE[".gitignore<br/>Git exclusions"]
        README["README.md"]
    end
    
    subgraph "Source Package: android_unpinner/"
        INIT["__init__.py<br/>Version: 1.0"]
        MAIN["__main__.py<br/>CLI entry point"]
        
        subgraph "Vendor Directory: vendor/"
            FRIDA_TOOLS["frida-tools/<br/>APK modification"]
            BUILD_TOOLS["build_tools/<br/>Android SDK tools"]
            PLATFORM_TOOLS["platform_tools/<br/>ADB binaries"]
            JDWPLIB["jdwplib.py<br/>JDWP client"]
            GADGET["frida_gadget/<br/>Native libraries"]
            SCRIPTS["scripts/<br/>Unpinning JavaScript"]
        end
    end
    
    PYPROJECT --> INIT
    MANIFEST --> VENDOR
    MAIN --> CLI["cli() function<br/>Entry point"]
```

**Sources:** [pyproject.toml:1-42](), [MANIFEST.in:1-2](), [android_unpinner/__init__.py:1-2]()

### Directory Layout

The codebase is organized into the following key directories:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `android_unpinner/` | Main Python package | `__init__.py`, `__main__.py` |
| `android_unpinner/vendor/` | Bundled third-party components | All vendored dependencies |
| `android_unpinner/vendor/frida-tools/` | APK modification utilities | `apk.py` |
| `android_unpinner/vendor/build_tools/` | Android SDK build tools | `aapt2`, `zipalign`, `apksigner` |
| `android_unpinner/vendor/platform_tools/` | ADB binaries | `adb` for darwin/linux/win32 |
| `android_unpinner/vendor/frida_gadget/` | Frida gadget binaries | `frida-gadget-*.so` for each architecture |
| `android_unpinner/vendor/scripts/` | Frida JavaScript scripts | `httptoolkit-unpinner.js` |

**Sources:** [MANIFEST.in:1-2]()

## Development Environment Setup

### Prerequisites

The project requires:
- **Python 3.10 or higher** as specified in [pyproject.toml:29]()
- **No external dependencies** beyond `rich-click>=1.9.0` for the CLI interface

### Installing for Development

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/mitmproxy/android-unpinner
cd android-unpinner

# Install in editable mode
pip install -e .
```

This installs the package in development mode, allowing you to modify the code without reinstalling. The entry points `android-unpinner` and `aup` will be available in your PATH.

**Sources:** [pyproject.toml:39-41]()

### Development Artifacts

The following files are generated during development and are excluded from version control:

| Pattern | Description |
|---------|-------------|
| `*.egg-info/` | Package metadata directory |
| `__pycache__/` | Python bytecode cache |
| `*.unpinned.apk` | Modified APK output files |
| `*.idsig` | APK signature verification files |
| `uv.lock` | UV package manager lock file |

**Sources:** [.gitignore:1-6]()

## Code Organization

### Entry Points

The CLI is exposed through two entry point aliases that both invoke the same function:

```mermaid
graph LR
    CMD1["android-unpinner<br/>command"] --> CLI
    CMD2["aup<br/>command"] --> CLI
    CLI["android_unpinner.__main__:cli<br/>Main CLI function"]
    
    CLI --> COMMANDS["Click command group<br/>Subcommands:<br/>all, install, patch_apks, etc."]
```

Both `android-unpinner` and `aup` commands are registered as console scripts pointing to `android_unpinner.__main__:cli`.

**Sources:** [pyproject.toml:39-41]()

### Package Metadata

The package version and metadata are defined in `pyproject.toml` and exposed through the top-level `__init__.py`:

- **Package name:** `android-unpinner`
- **Version:** `1.0` (defined in both [pyproject.toml:12]() and [android_unpinner/__init__.py:1]())
- **Author:** Maximilian Hils
- **License:** Not explicitly declared in project metadata

**Sources:** [pyproject.toml:5-12](), [android_unpinner/__init__.py:1-2]()

### Vendored Dependencies

The `vendor/` directory contains all third-party components bundled with the package. This vendoring strategy ensures the tool is fully self-contained and does not require users to install the Android SDK or Frida tools separately.

```mermaid
graph TB
    subgraph "Vendored Components"
        FT["frida-tools/apk.py<br/>APK modification logic"]
        BT["build_tools/<br/>aapt2, zipalign, apksigner<br/>Per-platform binaries"]
        PT["platform_tools/<br/>adb binaries<br/>darwin/linux/win32"]
        JD["jdwplib.py<br/>Custom JDWP client"]
        FG["frida_gadget/<br/>libgadget.so variants<br/>arm/arm64/x86/x86_64"]
        SC["scripts/<br/>JavaScript unpinning scripts"]
    end
    
    MAIN["__main__.py"] --> FT
    MAIN --> BT
    MAIN --> PT
    MAIN --> JD
    MAIN --> FG
    MAIN --> SC
```

The entire `vendor/` directory is included in the distribution via the `MANIFEST.in` graft directive.

**Sources:** [MANIFEST.in:1-2]()

## Build System

The project uses **hatchling** as the PEP 517 build backend, configured in `pyproject.toml`.

### Build Configuration

```mermaid
graph LR
    PYPROJECT["pyproject.toml<br/>[build-system]"] --> HATCHLING["hatchling.build<br/>Build backend"]
    PYPROJECT --> PROJECT["[project]<br/>Package metadata"]
    MANIFEST["MANIFEST.in"] --> INCLUDE["graft android_unpinner/vendor<br/>Include all vendor files"]
    
    HATCHLING --> WHEEL["Built wheel package"]
    INCLUDE --> WHEEL
    PROJECT --> WHEEL
```

**Key configuration sections:**

- **[build-system]**: Specifies `hatchling` as the build backend ([pyproject.toml:1-3]())
- **[project]**: Defines package metadata, dependencies, and entry points ([pyproject.toml:5-41]())
- **[project.scripts]**: Registers CLI entry points ([pyproject.toml:39-41]())

**Sources:** [pyproject.toml:1-42](), [MANIFEST.in:1-2]()

### Building the Package

To build distribution packages:

```bash
# Build wheel and source distribution
python -m build

# Output: dist/android_unpinner-1.0-py3-none-any.whl
#         dist/android_unpinner-1.0.tar.gz
```

The build process:
1. Reads configuration from `pyproject.toml`
2. Collects all Python source files in `android_unpinner/`
3. Includes all files under `android_unpinner/vendor/` via the graft directive
4. Generates package metadata
5. Creates wheel and source distribution archives

For more details on the build process and packaging, see [Build and Packaging](#8.1).

**Sources:** [pyproject.toml:1-3]()

## Contributing Guidelines

### Code Modification Workflow

When modifying the codebase:

1. **Identify the component** to modify based on the system architecture (see [Architecture](#3))
2. **Locate the relevant code:**
   - CLI commands: `__main__.py`
   - APK processing: `vendor/frida-tools/apk.py`
   - JDWP injection: `vendor/jdwplib.py`
   - Device communication: `vendor/platform_tools/`
   - Unpinning logic: `vendor/scripts/`

3. **Test changes:**
   - Install in development mode: `pip install -e .`
   - Test with real APKs and devices
   - Verify modified APKs function correctly

4. **Update documentation** if adding new features or changing behavior

### Dependency Management

The project has minimal external dependencies to maintain portability:

- **Runtime dependency:** Only `rich-click>=1.9.0` ([pyproject.toml:30-32]())
- **Vendored components:** All Android SDK tools, Frida components, and utility libraries are bundled

When adding new functionality, consider whether new dependencies are necessary or if vendoring is more appropriate for maintaining self-contained distribution.

**Sources:** [pyproject.toml:30-32]()

### Updating Vendored Components

To update vendored components:

1. **Frida Gadget binaries** (`vendor/frida_gadget/`):
   - Download from Frida releases for each architecture
   - Replace existing `.so` files

2. **Android Build Tools** (`vendor/build_tools/`):
   - Extract from Android SDK
   - Update for each platform (darwin/linux/win32)
   - Preserve licensing files ([vendor/build_tools/NOTICE.txt]())

3. **JavaScript scripts** (`vendor/scripts/`):
   - Update unpinning logic as certificate pinning techniques evolve
   - Test against various apps and frameworks

**Sources:** [MANIFEST.in:1-2](), [android_unpinner/vendor/build_tools/NOTICE.txt:1-10]()

## Platform Compatibility

The package is designed to run on multiple host platforms and target multiple device architectures:

```mermaid
graph TB
    subgraph "Host Platforms"
        MAC["macOS<br/>darwin binaries"]
        LIN["Linux<br/>linux binaries"]
        WIN["Windows<br/>win32 binaries"]
    end
    
    subgraph "Target Architectures"
        ARM32["ARM 32-bit<br/>frida-gadget-arm.so"]
        ARM64["ARM 64-bit<br/>frida-gadget-arm64.so"]
        X86["x86 32-bit<br/>frida-gadget-x86.so"]
        X8664["x86_64<br/>frida-gadget-x86_64.so"]
    end
    
    MAC --> ARM32
    MAC --> ARM64
    MAC --> X86
    MAC --> X8664
    
    LIN --> ARM32
    LIN --> ARM64
    LIN --> X86
    LIN --> X8664
    
    WIN --> ARM32
    WIN --> ARM64
    WIN --> X86
    WIN --> X8664
```

Platform-specific binaries are selected at runtime based on `sys.platform` detection.

**Sources:** [pyproject.toml:16-18]()

## Version Management

The package version is defined in two locations and must be kept in sync:

1. **pyproject.toml:** `version = "1.0"` ([pyproject.toml:12]())
2. **__init__.py:** `__version__ = "1.0"` ([android_unpinner/__init__.py:1]())

When releasing a new version, update both files to maintain consistency.

**Sources:** [pyproject.toml:12](), [android_unpinner/__init__.py:1-2]()

## Project URLs

The project maintains the following official URLs:

| Resource | URL |
|----------|-----|
| Source Code | `https://github.com/mitmproxy/android-unpinner` |
| Documentation | `https://github.com/mitmproxy/android-unpinner` |
| Issue Tracker | `https://github.com/mitmproxy/android-unpinner/issues` |

**Sources:** [pyproject.toml:34-37]()

## Testing Considerations

While the repository does not include a formal test suite, contributors should manually test changes against:

1. **Various APK types:** Regular APKs, split APKs, XAPKs
2. **Different Android versions:** Test across API levels
3. **Multiple device architectures:** ARM, ARM64, x86, x86_64
4. **Pinning implementations:** Various certificate pinning libraries and techniques

Test outputs (modified APKs) are automatically excluded from version control via `.gitignore`.

**Sources:** [.gitignore:3-4]()

## Licensing

The project includes multiple third-party components with different licenses. All license notices are preserved in the `vendor/` directory.

For comprehensive licensing information about all bundled components, see [Licensing](#8.2).

**Sources:** [android_unpinner/vendor/build_tools/NOTICE.txt:1-10]()

---

