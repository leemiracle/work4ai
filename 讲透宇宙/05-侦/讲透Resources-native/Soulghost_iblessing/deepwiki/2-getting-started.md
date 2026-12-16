<!-- source: DeepWiki mcp.deepwiki.com · repo Soulghost/iblessing · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [compile-cmake.command](compile-cmake.command)
- [compile-cmake.sh](compile-cmake.sh)
- [compile.command](compile.command)
- [compile.sh](compile.sh)
- [copy-headers.sh](copy-headers.sh)
- [doc/heap.md](doc/heap.md)

</details>



This document covers installation, building, and basic usage of iblessing to perform your first iOS binary analysis. It provides the essential steps to get the toolkit running and demonstrates the core workflow from binary input to analysis reports.

For detailed information about the analysis modules and their capabilities, see [Built-in Scanners](#4.2). For extending iblessing with custom functionality, see [Plugin Development](#5.2).

## System Requirements

iblessing has specific memory requirements due to its binary analysis approach:

| Requirement | Specification |
|-------------|---------------|
| **Virtual Memory** | 12GB+ (required for Mach-O loading) |
| **Physical Memory** | 12GB+ recommended, or sufficient swap space |
| **Platforms** | macOS, Linux (Ubuntu tested) |
| **Architecture** | x86_64 |
| **Target Binaries** | ARM64 iOS applications |

⚠️ **Critical**: Binary scanners require 12GB of virtual memory space for loading Mach-O files. Ensure your system has adequate physical memory or configure swap space accordingly.

*Sources: [README.md:62-62]()*

## Installation Options

iblessing provides multiple distribution formats to accommodate different usage scenarios:

### Distribution Formats

```mermaid
graph TB
    subgraph "Distribution Options"
        PRE["Pre-built Releases<br/>github.com/Soulghost/iblessing/releases"]
        AIO["All-in-One Binary<br/>iblessing-darwin-all<br/>iblessing-linux"]
        FRAMEWORK["Framework Distribution<br/>iblessing + libiblessing-core.dylib/.so"]
        DEV["Development Framework<br/>Custom tools + core library"]
    end
    
    subgraph "Build Targets"
        CMAKE["CMake Build<br/>./compile-cmake.sh"]
        XCODE["Xcode Build<br/>compile.command"]
        TRAVIS["CI/CD Pipeline<br/>.travis.yml"]
    end
    
    subgraph "Core Dependencies"
        UNICORN["libunicorn.a<br/>CPU Emulation"]
        CAPSTONE["libcapstone.a<br/>Disassembly"]
        KEYSTONE["libkeystone.a<br/>Assembly"]
    end
    
    PRE --> AIO
    PRE --> FRAMEWORK
    CMAKE --> AIO
    CMAKE --> FRAMEWORK
    XCODE --> AIO
    
    CMAKE --> UNICORN
    CMAKE --> CAPSTONE
    CMAKE --> KEYSTONE
    
    FRAMEWORK --> DEV
    
    style PRE fill:#e1f5fe
    style CMAKE fill:#f3e5f5
```

### Option 1: Pre-built Binaries (Recommended)

Download the latest release from the GitHub releases page:

1. Download `iblessing-darwin-all` (macOS) or `iblessing-linux` (Linux)
2. Make the binary executable: `chmod +x iblessing-darwin-all`
3. Run: `./iblessing-darwin-all -h`

### Option 2: Framework Distribution

For integration with other tools or custom development:

1. Download `iblessing-framework-darwin.tar.gz` or `iblessing-framework-linux.tar.gz`
2. Extract: `tar -xzf iblessing-framework-darwin.tar.gz`
3. Use `iblessing` binary with `libiblessing-core.dylib/.so`

*Sources: [README.md:63-79](), [.travis.yml:30-36]()*

## Building from Source

### CMake Build (Cross-platform)

The CMake build system supports both macOS and Linux platforms:

```bash
git clone --recursive -j4 https://github.com/Soulghost/iblessing
cd iblessing
./compile-cmake.sh
```

The build process performs these steps:

```mermaid
graph LR
    subgraph "Dependency Build"
        CLONE["git clone --recursive<br/>Clone with submodules"]
        CAP["Build Capstone<br/>submodules/capstone/make"]
        UNI["Build Unicorn<br/>UNICORN_ARCHS='arm aarch64 x86'"]
        KEY["Build Keystone<br/>make-lib.sh"]
    end
    
    subgraph "Library Staging"
        COPY["Copy Static Libraries<br/>libcapstone.a<br/>libunicorn.a<br/>libkeystone.a"]
        STAGE["Stage to vendor/libs/"]
    end
    
    subgraph "iblessing Build"
        CMAKE_CONFIG["cmake -Diblessing.PLATFORM=<platform>"]
        CMAKE_BUILD["cmake --build ."]
        OUTPUTS["iblessing-darwin/linux<br/>iblessing-darwin-all/linux-all<br/>libiblessing-core.dylib/.so"]
    end
    
    CLONE --> CAP
    CLONE --> UNI
    CLONE --> KEY
    
    CAP --> COPY
    UNI --> COPY
    KEY --> COPY
    
    COPY --> STAGE
    STAGE --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD
    CMAKE_BUILD --> OUTPUTS
```

Build outputs are located in the `cmake-build/` directory:

- `iblessing-darwin`/`iblessing-linux`: Shell program requiring core library
- `iblessing-darwin-all`/`iblessing-linux-all`: Self-contained executables
- `libiblessing-core.dylib`/`.so`: Core analysis library
- `iblessing-framework-*.tar.gz`: Complete framework distributions

*Sources: [README.md:86-91](), [compile-cmake.command:1-56](), [copy-headers.sh:1-15]()*

### Manual Dependency Resolution

If automatic building fails, manually compile dependencies and place libraries in the vendor directory:

```bash
# Build dependencies manually
cd submodules/capstone && make
cd ../unicorn && UNICORN_ARCHS="arm aarch64 x86" ./make.sh
cd ../keystone/build && ../make-lib.sh

# Copy to vendor location
cp libcapstone.a iblessing/iblessing-core/vendor/libs/
cp libunicorn.a iblessing/iblessing-core/vendor/libs/
cp libkeystone.a iblessing/iblessing-core/vendor/libs/
```

*Sources: [README.md:106-106](), [compile-cmake.command:7-23]()*

## Basic Usage Workflow

iblessing operates through a command-line interface with two primary modes:

### CLI Interface Overview

```mermaid
graph TD
    subgraph "Command Structure"
        CLI["iblessing [options]"]
        MODE["-m, --mode<br/>scan | generator"]
        ID["-i, --identifier<br/>scanner-id | generator-id"]
        FILE["-f, --file<br/>input file path"]
        OUTPUT["-o, --output<br/>output path"]
        DATA["-d, --data<br/>extra parameters"]
    end
    
    subgraph "Scan Mode"
        SCAN_IDS["Scanner IDs:<br/>app-info<br/>objc-class-xref<br/>objc-msg-xref<br/>symbol-wrapper<br/>predicate"]
        SCAN_INPUT["Input: iOS Binary<br/>Mach-O file"]
        SCAN_OUTPUT["Output: .iblessing.txt<br/>Analysis report"]
    end
    
    subgraph "Generator Mode"
        GEN_IDS["Generator IDs:<br/>ida-objc-msg-xref<br/>objc-msg-xref-server<br/>ida-symbol-wrapper-naming<br/>objc-msg-xref-statistic"]
        GEN_INPUT["Input: Scanner report<br/>.iblessing.txt file"]
        GEN_OUTPUT["Output: IDA scripts<br/>Web server<br/>Statistics"]
    end
    
    CLI --> MODE
    MODE --> SCAN_IDS
    MODE --> GEN_IDS
    
    SCAN_IDS --> SCAN_INPUT
    SCAN_INPUT --> SCAN_OUTPUT
    
    GEN_IDS --> GEN_INPUT
    GEN_INPUT --> GEN_OUTPUT
```

### Essential Commands

Check available scanners and generators:
```bash
iblessing -l                    # List all available modules
iblessing -h                    # Show help and usage
```

Basic analysis workflow:
```bash
# Step 1: Scan binary for method cross-references
iblessing -m scan -i objc-msg-xref -f /path/to/app/binary

# Step 2: Generate IDA script from scan report
iblessing -m generator -i ida-objc-msg-xref -f binary_method-xrefs.iblessing.txt

# Step 3: Start analysis web server
iblessing -m generator -i objc-msg-xref-server -f binary_method-xrefs.iblessing.txt
```

*Sources: [README.md:133-146](), [README.md:149-169]()*

## First Analysis Example

### Scanning an iOS Application

Perform a basic scan to extract application metadata:

```bash
# Extract app information (macOS only)
iblessing -m scan -i app-info -f WeChat.app

# Scan for Objective-C method cross-references
iblessing -m scan -i objc-msg-xref -f WeChat
```

Expected output structure:
```
WeChat.app_info.iblessing.txt          # Application metadata
WeChat_method-xrefs.iblessing.txt      # Method cross-reference chains
```

### Generating Analysis Tools

Transform scan reports into actionable tools:

```bash
# Generate IDA Python script for cross-references
iblessing -m generator -i ida-objc-msg-xref -f WeChat_method-xrefs.iblessing.txt

# Start web-based query server on localhost:2345
iblessing -m generator -i objc-msg-xref-server -f WeChat_method-xrefs.iblessing.txt
```

*Sources: [README.md:172-231](), [README.md:334-410]()*

## Verification Steps

Confirm successful installation and basic functionality:

1. **Version Check**: `iblessing -h` should display the banner and help text
2. **Module Listing**: `iblessing -l` should show available scanners and generators
3. **Memory Test**: Verify 12GB+ virtual memory availability via system monitoring
4. **Sample Scan**: Run `app-info` scanner on a test iOS application bundle
5. **Core Library**: For framework distributions, verify `libiblessing-core.dylib/.so` loads correctly

### Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| "12GB virtual memory" error | Increase system swap space or use machine with more RAM |
| "Library not found" error | Ensure `libiblessing-core.dylib/.so` is in same directory as binary |
| Build failures | Manually compile capstone/unicorn/keystone dependencies |
| ARM64 binary requirement | Use `file` command to verify target binary architecture |

*Sources: [README.md:62-62](), [README.md:106-115]()*

The next step is to explore the available analysis modules. For comprehensive scanner documentation, see [Built-in Scanners](#4.2). For understanding the underlying architecture, see [Core Architecture](#3).

---

