<!-- source: DeepWiki mcp.deepwiki.com · repo ramjke/Translumo · page 6 Project Structure and Dependencies · fetched 2026-11-17 -->

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Translumo.sln](Translumo.sln)
- [src/Translumo.Infrastructure/Translumo.Infrastructure.csproj](src/Translumo.Infrastructure/Translumo.Infrastructure.csproj)
- [src/Translumo/Translumo.csproj](src/Translumo/Translumo.csproj)

</details>



This document covers the .NET solution structure, project organization, and external dependencies for the Translumo application. It focuses on the build system, NuGet package dependencies, and inter-project relationships. For information about the internal code architecture and component organization, see [Architecture](#2). For details about specific project implementations, see [Solution Organization](#6.1).

## Solution Structure Overview

Translumo is organized as a multi-project .NET solution targeting .NET 8.0 with Windows-specific functionality. The solution follows a modular architecture where core functionality is separated into specialized libraries referenced by the main WPF application.

### Solution Project Hierarchy

```mermaid
graph TB
    subgraph "Translumo.sln"
        Main["Translumo<br/>(Main WPF Application)"]
        Infrastructure["Translumo.Infrastructure<br/>(ML & Python Integration)"]
        OCR["Translumo.OCR<br/>(OCR Engine Implementations)"]
        Translation["Translumo.Translation<br/>(Translation Service APIs)"]
        Processing["Translumo.Processing<br/>(Core Processing Pipeline)"]
        TTS["Translumo.TTS<br/>(Text-to-Speech Engines)"]
        Utils["Translumo.Utils<br/>(Shared Utilities)"]
    end
    
    Main --> Processing
    Processing --> Infrastructure
    Processing --> OCR
    Processing --> Translation
    Processing --> TTS
    Processing --> Utils
    Infrastructure --> Utils
    
    style Main fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Processing fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

Sources: [Translumo.sln:6-24](), [src/Translumo/Translumo.csproj:94-95]()

## Main Application Configuration

The main `Translumo` project is configured as a Windows-specific WPF application with self-contained deployment capabilities.

### Core Framework Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `TargetFramework` | `net8.0-windows10.0.19041.0` | Windows 10 May 2020 Update minimum |
| `OutputType` | `WinExe` | Windows executable application |
| `UseWPF` | `true` | Enables WPF framework |
| `RuntimeIdentifier` | `win-x64` | 64-bit Windows deployment |
| `PublishSingleFile` | `true` | Single executable deployment |
| `SelfContained` | `true` | Includes .NET runtime |

### Build Configuration Features

The project includes several specialized build configurations:

- **Unsafe Code Support**: Enabled via `AllowUnsafeBlocks` for both Debug and Release configurations, required for direct memory operations in screen capture
- **Application Manifest**: Custom manifest file [`app.manifest`] for UAC and system integration
- **Resource Management**: Embedded icons, fonts, and localization resources
- **Pre-build Automation**: Binary extraction via `binaries_extract.bat` for external dependencies

Sources: [src/Translumo/Translumo.csproj:3-27](), [src/Translumo/Translumo.csproj:144-146]()

## Dependency Categories

The application relies on several categories of external dependencies, each serving specific functional areas.

### UI Framework Dependencies

```mermaid
graph LR
    subgraph "UI_Frameworks"
        WPF["Microsoft WPF Framework"]
        MD["MaterialDesignThemes"]
        MDE["MaterialDesignExtensions"]
        MDC["MaterialDesignColors"]
        Toolkit["Extended.Wpf.Toolkit"]
        WebView["Microsoft.Web.WebView2"]
        Behaviors["Microsoft.Xaml.Behaviors.Wpf"]
        NotifyIcon["Hardcodet.NotifyIcon.Wpf"]
    end
    
    WPF --> MD
    MD --> MDE
    MD --> MDC
    WPF --> Toolkit
    WPF --> WebView
    WPF --> Behaviors
    WPF --> NotifyIcon
```

Key UI packages:
- `MaterialDesignThemes` (4.2.1): Material Design styling framework
- `MaterialDesignExtensions` (3.3.0): Extended Material Design controls
- `Extended.Wpf.Toolkit` (4.5.0): Additional WPF controls and components
- `Microsoft.Web.WebView2` (1.0.1823.32): Embedded web browser control
- `Hardcodet.NotifyIcon.Wpf` (1.1.0): System tray integration

Sources: [src/Translumo/Translumo.csproj:74-82]()

### System Integration Dependencies

The application includes dependencies for low-level system integration:

- **DirectX Integration**: `SharpDX` (4.2.0), `SharpDX.Direct3D11` (4.2.0) for hardware-accelerated screen capture
- **Input Handling**: `SharpDX.XInput` (4.2.0) for gamepad support
- **Graphics Processing**: `System.Drawing.Common` (7.0.0) for image manipulation
- **System Management**: `System.Management.Automation` (7.1.7) for PowerShell integration

### Architecture and Logging Dependencies

- **Dependency Injection**: `Microsoft.Extensions.DependencyInjection` (7.0.0)
- **MVVM Framework**: `Microsoft.Toolkit.Mvvm` (7.1.1)
- **Logging**: `Serilog` (2.12.0), `Serilog.Extensions.Logging` (3.1.0), `Serilog.Sinks.File` (5.0.0)

Sources: [src/Translumo/Translumo.csproj:79-91]()

## Infrastructure Project Dependencies

The `Translumo.Infrastructure` project handles machine learning and Python integration with specialized dependencies:

### ML and Python Integration

```mermaid
graph TB
    subgraph "Infrastructure_Dependencies"
        ML["Microsoft.ML<br/>(2.0.1)"]
        Python["pythonnet<br/>(3.0.1)"]
        Utils["Translumo.Utils<br/>(Project Reference)"]
    end
    
    Infrastructure["Translumo.Infrastructure"] --> ML
    Infrastructure --> Python
    Infrastructure --> Utils
    
    ML --> MLModels["ML Text Scoring Models"]
    Python --> EasyOCR["EasyOCR Python Engine"]
    Python --> SileroTTS["Silero TTS Engine"]
```

- `Microsoft.ML` (2.0.1): Machine learning framework for text quality scoring
- `pythonnet` (3.0.1): Python.NET integration for EasyOCR and Silero TTS engines

Sources: [src/Translumo.Infrastructure/Translumo.Infrastructure.csproj:8-14]()

## Build System and Deployment

### Binary Management System

The application uses a custom binary extraction system for managing external dependencies:

```mermaid
graph LR
    subgraph "Build_Process"
        PreBuild["PreBuild Target"]
        BinExtract["binaries_extract.bat"]
        TargetDir["$(TargetDir)"]
        External["External Binaries"]
    end
    
    PreBuild --> BinExtract
    BinExtract --> TargetDir
    External --> BinExtract
    
    subgraph "Deployment_Config"
        SelfContained["SelfContained=true"]
        SingleFile["PublishSingleFile=true"]
        WinX64["RuntimeIdentifier=win-x64"]
    end
    
    TargetDir --> SelfContained
    SelfContained --> SingleFile
    SingleFile --> WinX64
```

The pre-build target executes `binaries_extract.bat` to extract required external binaries to the target directory, supporting the self-contained deployment model.

### Deployment Characteristics

- **Self-Contained**: Includes .NET 8.0 runtime for deployment independence
- **Single File**: Entire application packaged as single executable
- **Architecture-Specific**: Targets 64-bit Windows exclusively
- **Resource Embedding**: Icons, fonts, and localization resources embedded in executable

Sources: [src/Translumo/Translumo.csproj:4](), [src/Translumo/Translumo.csproj:12-16](), [src/Translumo/Translumo.csproj:144-146]()

## Project Interdependency Graph

```mermaid
graph TB
    subgraph "Solution_Dependencies"
        Main["Translumo<br/>(Main Application)"]
        Proc["Translumo.Processing<br/>(Orchestration Layer)"]
        Infra["Translumo.Infrastructure<br/>(ML & Python)"]
        OCR["Translumo.OCR<br/>(Text Recognition)"]
        Trans["Translumo.Translation<br/>(Translation APIs)"]
        TTS["Translumo.TTS<br/>(Speech Synthesis)"]
        Utils["Translumo.Utils<br/>(Shared Components)"]
    end
    
    Main --> Proc
    Proc --> Infra
    Proc --> OCR
    Proc --> Trans
    Proc --> TTS
    Proc --> Utils
    Infra --> Utils
    
    subgraph "External_Framework"
        NET8["NET 8.0 Windows"]
        WPF["WPF Framework"]
        ML["Microsoft.ML"]
        PyNet["pythonnet"]
    end
    
    Main --> NET8
    Main --> WPF
    Infra --> ML
    Infra --> PyNet
```

The dependency structure follows a layered architecture where:
- `Translumo` (main) depends only on `Translumo.Processing`
- `Translumo.Processing` orchestrates all functional libraries
- `Translumo.Infrastructure` provides cross-cutting ML and Python integration
- `Translumo.Utils` serves as the foundation library for shared functionality

Sources: [Translumo.sln:6-24](), [src/Translumo/Translumo.csproj:94-95](), [src/Translumo.Infrastructure/Translumo.Infrastructure.csproj:13-14]()

---

