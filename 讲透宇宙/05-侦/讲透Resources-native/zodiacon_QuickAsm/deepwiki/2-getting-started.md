<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [QuickAsm/App.cpp](QuickAsm/App.cpp)
- [QuickAsm/QuickAsm.vcxproj](QuickAsm/QuickAsm.vcxproj)
- [README.md](README.md)

</details>



This document provides instructions for building, configuring, and running QuickAsm from source. It covers dependency management, build configuration, and initial setup required to get the application running.

For information about the overall system architecture and component relationships, see [Architecture Overview](#3). For details about specific UI components and their functionality, see [User Interface Components](#7).

## Prerequisites

QuickAsm is a Windows-native application built with Visual Studio and wxWidgets. The following tools and libraries are required:

### Development Environment
- **Visual Studio 2022** with C++ development tools
- **Windows 10 SDK** (version 10.0 or later)
- **Vcpkg** package manager for dependency management

### Required Libraries
QuickAsm depends on several external libraries that must be installed via Vcpkg:

| Library | Purpose | Vcpkg Package |
|---------|---------|---------------|
| wxWidgets | Cross-platform GUI framework | Manual installation required |
| Capstone Engine | Multi-architecture disassembler | `capstone[x86]:x64-windows` |
| Keystone Engine | Multi-architecture assembler | `keystone:x64-windows` |
| Unicorn Engine | CPU emulator framework | `unicorn:x64-windows` |

### External Tools
- **NASM Assembler** - Optional external assembler binary (`nasm.exe`)

**Sources:** [README.md:1-35](), [QuickAsm/QuickAsm.vcxproj:21-27]()

## Dependency Installation

### Vcpkg Setup

Install the required engines using Vcpkg with both dynamic and static variants:

```cmd
vcpkg install unicorn:x64-windows
vcpkg install unicorn:x64-windows-static
vcpkg install capstone[x86]:x64-windows
vcpkg install capstone[x86]:x64-windows-static
vcpkg install keystone:x64-windows
vcpkg install keystone:x64-windows-static
```

### wxWidgets Installation

wxWidgets requires manual installation:

1. Clone the wxWidgets repository: `git clone https://github.com/wxWidgets/wxWidgets.git`
2. Set the `WXWIN` environment variable to the wxWidgets installation directory
3. Build wxWidgets according to their documentation

**Note:** The project uses a custom wxWidgets build with static CRT linking. You may need to modify project properties to use dynamic CRT linking if using standard wxWidgets builds.

### NASM Installation

For external NASM assembly support:

1. Download NASM from the [official site](https://nasm.us/)
2. Place `nasm.exe` in the output directory alongside the built executable

**Sources:** [README.md:16-30](), [QuickAsm/QuickAsm.vcxproj:141-142]()

## Build Configuration

### Project Structure

```mermaid
graph TB
    Solution["QuickAsm.sln"]
    MainProject["QuickAsm.vcxproj<br/>Main Application"]
    HexViewLib["HexView.vcxproj<br/>Static Library"]
    
    Solution --> MainProject
    Solution --> HexViewLib
    MainProject --> HexViewLib
    
    subgraph "Build Outputs"
        Executable["QuickAsm.exe"]
        StaticLib["HexView.lib"]
    end
    
    MainProject --> Executable
    HexViewLib --> StaticLib
```

### Build Settings

The project supports multiple build configurations:

| Configuration | Platform | CRT Linking | Vcpkg Mode |
|---------------|----------|-------------|------------|
| Debug | x64 | Static (`MultiThreadedDebug`) | Static |
| Release | x64 | Static (`MultiThreaded`) | Static |
| Debug | Win32 | Static (`MultiThreadedDebug`) | Static |
| Release | Win32 | Dynamic | Static |

### Key Preprocessor Definitions

The build system defines platform-specific macros:

- **Debug x64:** `__WXDEBUG__`, `__WXMSW__`, `_DEBUG`, `_WINDOWS`
- **Release x64:** `__WXMSW__`, `NDEBUG`, `_WINDOWS`

**Sources:** [QuickAsm/QuickAsm.vcxproj:73-87](), [QuickAsm/QuickAsm.vcxproj:123-172]()

## Building the Project

### Visual Studio Build

1. Open `QuickAsm.sln` in Visual Studio 2022
2. Ensure Vcpkg integration is configured: `vcpkg integrate install`
3. Select the desired configuration (Debug/Release) and platform (x64 recommended)
4. Build the solution (`Ctrl+Shift+B`)

### Build Dependencies

The build process includes these major components:

```mermaid
graph TB
    subgraph "Source Files"
        AppCpp["App.cpp<br/>Application Entry"]
        MainFrameCpp["MainFrame.cpp<br/>Main Window"]
        AssemblersCpp["KeystoneAssembler.cpp<br/>NasmAssembler.cpp"]
        EnginesCpp["CapstoneEngine.cpp<br/>UnicornEngine.cpp"]
        UICpp["AssemblyEditCtrl.cpp<br/>wxHexView.cpp"]
    end
    
    subgraph "Generated Outputs"
        MainExe["QuickAsm.exe"]
        HexViewLib["HexView.lib"]
    end
    
    subgraph "External Dependencies"
        wxWidgets["wxWidgets Libraries"]
        VcpkgLibs["Vcpkg Libraries<br/>(Capstone, Keystone, Unicorn)"]
        SystemLibs["System Libraries<br/>(comctl32.lib, Rpcrt4.lib)"]
    end
    
    AppCpp --> MainExe
    MainFrameCpp --> MainExe
    AssemblersCpp --> MainExe
    EnginesCpp --> MainExe
    UICpp --> MainExe
    
    HexViewLib --> MainExe
    wxWidgets --> MainExe
    VcpkgLibs --> MainExe
    SystemLibs --> MainExe
```

**Sources:** [QuickAsm/QuickAsm.vcxproj:191-217](), [QuickAsm/QuickAsm.vcxproj:254-258]()

## Running the Application

### Application Initialization

When launched, QuickAsm follows this initialization sequence:

```mermaid
flowchart TD
    Start["Application Start"]
    AppOnInit["App::OnInit()"]
    CoInitialize["CoInitializeEx()<br/>COM Initialization"]
    ArtProvider["LocalArtProvider<br/>Icon System Setup"]
    ConfigLoad["wxConfig::Get()<br/>Load Configuration"]
    MainFrameCreate["MainFrame Creation<br/>1300x900 Window"]
    ShowWindow["frame->Show(true)"]
    
    Start --> AppOnInit
    AppOnInit --> CoInitialize
    CoInitialize --> ArtProvider
    ArtProvider --> ConfigLoad
    ConfigLoad --> MainFrameCreate
    MainFrameCreate --> ShowWindow
```

### Initial Configuration

The application loads configuration settings on startup:

- **Dark Mode Setting:** Read from `DarkMode` registry key (default: 2 for auto-detection)
- **Window Geometry:** Restored from previous session
- **System Options:** `msw.remap` disabled for proper icon handling

### Application Restart

The `App` class includes restart functionality through the `Restart` member variable. When set to `true`, `App::OnExit()` will launch a new instance of the application.

**Sources:** [QuickAsm/App.cpp:7-38]()

## File Organization

The main application files are organized as follows:

| Component | Header | Implementation | Purpose |
|-----------|--------|----------------|---------|
| Application | `App.h` | `App.cpp` | wxWidgets application entry point |
| Main Window | `MainFrame.h` | `MainFrame.cpp` | Central UI orchestrator |
| Assembly Backends | `AssemblerBase.h` | Multiple `.cpp` files | Assembler abstraction and implementations |
| Engines | Various headers | `CapstoneEngine.cpp`, `UnicornEngine.cpp` | External engine wrappers |
| UI Components | Various headers | `AssemblyEditCtrl.cpp`, `wxHexView.cpp` | Specialized controls |

### Project References

The main project depends on:
- **HexView Library:** Static library providing binary data viewing capabilities
- **External Libraries:** Linked through Vcpkg integration

**Sources:** [QuickAsm/QuickAsm.vcxproj:173-190](), [QuickAsm/QuickAsm.vcxproj:254-258]()

## Initial Setup Verification

After successful build and launch, verify the installation by checking:

1. **Application Window:** Main window opens with menu bar and toolbars
2. **Assembly Editor:** Code editor area is visible for assembly input
3. **Status Bar:** Shows application status and mode information
4. **Engine Availability:** Try assembling simple code to verify engine integration

The application should be ready for assembly development workflow including code editing, assembly, disassembly, and emulation features.

**Sources:** [README.md:7-15](), [QuickAsm/App.cpp:23-26]()

---

