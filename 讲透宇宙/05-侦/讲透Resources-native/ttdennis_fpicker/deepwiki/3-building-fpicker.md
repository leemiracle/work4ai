<!-- source: DeepWiki mcp.deepwiki.com · repo ttdennis/fpicker · page 3 Building fpicker · fetched 2026-11-16 -->

# Building fpicker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [update_frida_version.sh](update_frida_version.sh)

</details>



This page provides detailed instructions for building fpicker, a Frida-based fuzzing suite, on different supported platforms (macOS, Linux, and iOS). For information about the architecture and design of fpicker, see [Architecture](#2).

## Prerequisites

Before building fpicker, ensure you have the following prerequisites installed on your system:

- **C Compiler**: clang (default) or gcc
- **Build Tools**: make, wget/curl
- **Optional**: xcrun (for macOS/iOS builds)
- **Disk Space**: ~50MB for the Frida DevKit and build artifacts

## Build Process Overview

The fpicker build process involves downloading the Frida Core DevKit, extracting it, and then compiling the source code with platform-specific settings.

```mermaid
flowchart TD
    A["make fpicker-{platform}"]
    B["Download Frida DevKit"]
    C["Extract Frida DevKit"]
    D["Copy libfrida-core.a and frida-core.h"]
    E["Compile fpicker"]
    F["fpicker binary"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "setup-devkit target"
    B
    C
    D
    end
```

Sources: [Makefile:36-70]()

## Building for Different Platforms

fpicker supports three platforms: macOS, Linux, and iOS. The build process is slightly different for each platform.

### Building for macOS

To build fpicker for macOS:

```
make fpicker-macos
```

This will:
1. Download the Frida Core DevKit for macOS
2. Extract and set up the DevKit
3. Build fpicker with macOS-specific settings

#### macOS-Specific Build Details

```mermaid
flowchart LR
    A["fpicker sources"]
    B["Frida Core DevKit"]
    C["macOS Frameworks"]
    D["fpicker binary"]
    
    A --> D
    B --> D
    C --> D
    
    subgraph "macOS Frameworks"
    C1["Foundation"]
    C2["CoreGraphics"]
    C3["AppKit"]
    C4["IOKit"]
    C5["Security"]
    end
    
    C1 --- C
    C2 --- C
    C3 --- C
    C4 --- C
    C5 --- C
```

The macOS build:
- Uses `xcrun -r clang` as the compiler
- Links against additional macOS frameworks (Foundation, CoreGraphics, AppKit, IOKit, Security)
- Includes the BSM library (`-lbsm`)

Sources: [Makefile:10-15]()

### Building for Linux

To build fpicker for Linux:

```
make fpicker-linux
```

This will:
1. Download the Frida Core DevKit for Linux
2. Extract and set up the DevKit
3. Build fpicker with Linux-specific settings

#### Linux-Specific Build Details

```mermaid
flowchart LR
    A["fpicker sources"]
    B["Frida Core DevKit"]
    C["Linux Libraries"]
    D["fpicker binary"]
    
    A --> D
    B --> D
    C --> D
    
    subgraph "Linux-specific flags"
    C1["librt"]
    C2["--export-dynamic"]
    C3["--gc-sections"]
    C4["-z noexecstack"]
    end
    
    C1 --- C
    C2 --- C
    C3 --- C
    C4 --- C
```

The Linux build:
- Uses the default compiler (clang or gcc)
- Links against librt (`-lrt`)
- Uses additional linker flags for security and optimization (`--export-dynamic --gc-sections,-z,noexecstack`)

Sources: [Makefile:17-20]()

### Building for iOS

To build fpicker for iOS:

```
make fpicker-ios
```

This will:
1. Download the Frida Core DevKit for iOS (arm64)
2. Extract and set up the DevKit
3. Build fpicker with iOS-specific settings

#### iOS-Specific Build Details

```mermaid
flowchart LR
    A["fpicker sources"]
    B["Frida Core DevKit"]
    C["iOS Frameworks"]
    D["fpicker binary"]
    
    A --> D
    B --> D
    C --> D
    
    subgraph "iOS Frameworks"
    C1["Foundation"]
    C2["CoreGraphics"]
    C3["UIKit"]
    C4["IOKit"]
    C5["Security"]
    end
    
    C1 --- C
    C2 --- C
    C3 --- C
    C4 --- C
    C5 --- C
```

The iOS build:
- Targets arm64 architecture
- Uses `xcrun -sdk iphoneos -r clang` as the compiler
- Links against iOS frameworks (Foundation, CoreGraphics, UIKit, IOKit, Security)
- Adds `-arch arm64` to the linker flags

Sources: [Makefile:22-28]()

## Frida DevKit Management

The build process manages the Frida Core DevKit automatically. The version is specified in the Makefile.

### Frida DevKit Download and Setup

The build process will:
1. Check if the DevKit tarball exists
2. Download it if necessary
3. Extract it to a directory named `frida-devkit-{os}-{arch}`
4. Copy the necessary files (`libfrida-core.a` and `frida-core.h`) to the project root

```mermaid
flowchart TD
    A["Check for DevKit tarball"]
    B["Download DevKit"]
    C["Check for extracted DevKit"]
    D["Extract DevKit"]
    E["Copy libfrida-core.a and frida-core.h"]
    
    A -->|Not found| B
    A -->|Found| C
    B --> C
    C -->|Not found| D
    C -->|Found| E
    D --> E
```

Sources: [Makefile:36-70]()

### Updating the Frida Version

The Frida version used by fpicker can be updated using the `update_frida_version.sh` script:

```
./update_frida_version.sh
```

This script:
1. Checks the current Frida version in the Makefile
2. Queries the latest Frida version from the GitHub releases page
3. Updates the Makefile if a newer version is available

Sources: [update_frida_version.sh:1-20]()

## Build Output

Upon successful build, you will find the `fpicker` binary in the project root directory. The following build artifacts are also created:

| Artifact | Description |
|----------|-------------|
| `fpicker` | The main executable binary |
| `fpicker.dSYM` | Debug symbols (on macOS) |
| `libfrida-core.a` | Frida Core static library |
| `frida-core.h` | Frida Core header file |
| `frida-devkit-*` | Directory containing the extracted DevKit |

Sources: [.gitignore:1-33](), [Makefile:75-77]()

## Cleaning Up

To clean up build artifacts:

```
make clean
```

This removes:
- The fpicker binary
- Debug symbols
- Frida DevKit files
- Downloaded tarballs
- Extracted libraries and headers

Sources: [Makefile:75-77]()

## Compiler Flags and Optimization

fpicker is built with the following compiler flags across all platforms:

```
-fPIC -ffunction-sections -fdata-sections -Wall -Os -pipe -g3
```

These flags:
- Enable position-independent code (`-fPIC`)
- Optimize for code size (`-Os`)
- Enable section-based code organization (`-ffunction-sections -fdata-sections`)
- Enable all warnings (`-Wall`)
- Include debug information (`-g3`)

Sources: [Makefile:7]()

## Troubleshooting

### Common Build Issues

1. **DevKit Download Failure**
   - Ensure your internet connection is working
   - Verify that the specified Frida version exists
   - Check if your platform is supported by Frida

2. **Compiler Not Found**
   - Ensure clang (or the specified compiler) is installed
   - For macOS/iOS builds, ensure Xcode and Command Line Tools are installed

3. **Missing Libraries or Frameworks**
   - Install development packages for required libraries
   - For macOS/iOS, ensure Xcode is properly installed

If you encounter issues not addressed here, consider checking the detailed build logs for specific error messages.

---

