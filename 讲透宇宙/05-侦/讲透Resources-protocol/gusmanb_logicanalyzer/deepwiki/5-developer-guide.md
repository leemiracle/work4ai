<!-- source: DeepWiki mcp.deepwiki.com · repo gusmanb/logicanalyzer · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore](Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore)
- [Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json](Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json)
- [Software/LogicAnalyzer/LogicAnalyzer.sln](Software/LogicAnalyzer/LogicAnalyzer.sln)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml)
- [Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml)

</details>



This document provides essential information for developers who want to contribute to the Logic Analyzer project. It covers environment setup, build instructions for both software and firmware components, and development workflows. For detailed usage information, refer to the [Software Architecture](#2) and [Firmware Architecture](#3) sections.

## Development Environment Setup

Before beginning development on the Logic Analyzer project, you'll need to set up your environment with the appropriate tools.

### Software Development Prerequisites

- **IDE**: Visual Studio 2022 or Visual Studio Code
- **SDK**: .NET 8.0 SDK or later
- **Source Control**: Git
- **Python**: Python 3.x (required for protocol decoders)

### Firmware Development Prerequisites

- **Raspberry Pi Pico SDK**: Required for building firmware
- **Build Tools**: CMake and GCC ARM toolchain
- **Hardware Tools**: A method to flash the Raspberry Pi Pico (USB)

## Repository Structure

The Logic Analyzer codebase is organized into several key components that work together to provide the complete system functionality.

```mermaid
graph TD
    subgraph "Repository"
        Root["logicanalyzer/"] --> Software["Software/"]
        Root --> Firmware["Firmware/"]
        Root --> Electronics["Electronics/"]
        Root --> Docs["Documentation/"]
    end
    
    subgraph "Software Components"
        Software --> SolutionFile["LogicAnalyzer.sln"]
        SolutionFile --> MainApp["LogicAnalyzer/"]
        SolutionFile --> Driver["SharedDriver/"]
        SolutionFile --> SDL["SignalDescriptionLanguage/"]
        SolutionFile --> CLI["TerminalCapture/"]
    end
    
    subgraph "Firmware Components"
        Firmware --> MainFirmware["LogicAnalyzer/"]
        Firmware --> FirmwareV2["LogicAnalyzer_V2/"]
    end
    
    subgraph "Hardware Components"
        Electronics --> PCBDesign["LogicAnalyzer/"]
        Electronics --> PCBDesignV2["LogicAnalyzerV2/"]
        Electronics --> StackLinkBoard["StackLink/"]
    end
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer.sln:6-18](), [.gitignore:369-370]()

## Building the Software

The Logic Analyzer software is a cross-platform .NET application built with Avalonia UI. It supports Windows, Linux, and macOS on both x64 and ARM architectures.

### Building with Visual Studio

1. Open `Software/LogicAnalyzer/LogicAnalyzer.sln` in Visual Studio
2. Set your desired configuration (Debug/Release)
3. Build the solution (Build → Build Solution or F6)

### Building with .NET CLI

```bash
# Build the entire solution
cd Software/LogicAnalyzer
dotnet build

# Run the main application
cd LogicAnalyzer
dotnet run
```

### Cross-Platform Publishing

The project includes publishing profiles for all supported platforms:

| Platform | Architecture | Profile Name |
|----------|--------------|--------------|
| Windows  | x64          | Windows      |
| Windows  | ARM64        | Windows-Arm64|
| Linux    | x64          | Linux        |
| Linux    | ARM64        | Linux-Arm64  |
| Linux    | ARM          | Linux-Arm    |
| macOS    | x64          | MacOSX       |
| macOS    | ARM64        | MacOSX-Arm64 |

To publish for a specific platform:

```bash
dotnet publish Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj -p:PublishProfile=Windows
```

The output will be in the `bin/Release/net8.0/publish/{platform}` directory.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml:7-17](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml:7-16](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml:7-16]()

### Protocol Decoders Integration

The Logic Analyzer software integrates with protocol decoders based on Sigrok's decoder framework. When publishing the application, decoders are automatically copied to the output directory by a post-publish task:

```mermaid
graph LR
    subgraph "Build Process"
        Build["Build Application"] --> Publish["Publish Application"]
        Publish --> CopyDecoders["Copy Protocol Decoders"]
    end
    
    subgraph "Output Structure"
        OutputDir["publish/{platform}/"] --> AppFiles["Application Files"]
        OutputDir --> DecodersDir["decoders/"]
    end
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:65-70]()

## Building the Firmware

The firmware runs on a Raspberry Pi Pico microcontroller and handles the high-speed data capture and processing.

### Setting Up the Pico SDK

1. Clone the official Raspberry Pi Pico SDK:
   ```bash
   git clone https://github.com/raspberrypi/pico-sdk.git
   cd pico-sdk
   git submodule update --init
   ```

2. Set the `PICO_SDK_PATH` environment variable to point to your SDK directory:
   ```bash
   # For Linux/macOS
   export PICO_SDK_PATH=/path/to/pico-sdk
   
   # For Windows (Command Prompt)
   set PICO_SDK_PATH=C:\path\to\pico-sdk
   
   # For Windows (PowerShell)
   $env:PICO_SDK_PATH="C:\path\to\pico-sdk"
   ```

### Building the Firmware

```bash
cd Firmware/LogicAnalyzer
mkdir build
cd build
cmake ..
make
```

After building, you'll have a `.uf2` file that can be flashed to the Raspberry Pi Pico.

### Flashing the Firmware

1. Hold the BOOTSEL button on the Raspberry Pi Pico
2. Connect the Pico to your computer via USB
3. Release the BOOTSEL button
4. The Pico will mount as a mass storage device
5. Copy the `.uf2` file to the mounted Pico drive
6. The Pico will automatically reboot with the new firmware

Sources: [.gitignore:369-370]()

## Development Workflow

The recommended workflow for contributing to the Logic Analyzer project follows standard GitHub practices:

```mermaid
sequenceDiagram
    participant Developer
    participant Local as "Local Repository"
    participant Fork as "Your GitHub Fork"
    participant Upstream as "Main Repository"
    
    Developer->>Upstream: Fork repository on GitHub
    Developer->>Local: Clone your fork locally
    Developer->>Local: Create feature branch
    note over Developer, Local: git checkout -b feature/your-feature-name
    Developer->>Local: Make changes and commit
    Developer->>Local: Test changes
    Developer->>Fork: Push changes to your fork
    note over Developer, Fork: git push origin feature/your-feature-name
    Developer->>Upstream: Create Pull Request
    Upstream->>Upstream: Code review process
    Upstream->>Upstream: Merge PR if approved
    Developer->>Local: Sync with upstream
    note over Developer, Local: git fetch upstream<br>git checkout main<br>git merge upstream/main
```

### Testing Your Changes

- **Software Changes**: Test with both the UI application and the command-line tool
- **Firmware Changes**: Test with actual hardware across various capture modes and speeds
- **Protocol Decoders**: Test with sample captures containing the target protocol data

### Code Style Guidelines

- Follow the existing C# code style in the software components
- Follow the existing C/C++ style in the firmware components
- Add appropriate comments for complex functionality
- Maintain backwards compatibility when possible

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs:22-24]()

## Troubleshooting Common Issues

### Software Build Issues

- **Missing NuGet packages**: Run `dotnet restore` to restore required packages
- **Avalonia UI issues**: Ensure you're using Avalonia 11.2.3 as specified in [LogicAnalyzer.csproj:29-35]()
- **Python issues with protocol decoders**: Check the Python initialization log at `PythonInitLog.txt`

### Firmware Build Issues

- **SDK path not found**: Verify your `PICO_SDK_PATH` environment variable is correctly set
- **Build directory artifacts**: Clean the build directory (`rm -rf build/*`) and rebuild
- **PIO program issues**: Ensure your PIO assembly is correctly formatted

Sources: [.gitignore:374-381]()

## Contributing to Documentation

Good documentation is critical for the project. When making changes:

1. Update inline code comments for any modified code
2. Update relevant wiki pages for feature changes
3. For major changes, consider adding diagrams to explain the architecture or workflows

## Getting Help

If you encounter issues not covered in this guide:

1. Check the [GitHub repository](https://github.com/gusmanb/logicanalyzer) for existing issues
2. Reach out to the community through the project's GitHub discussions
3. For specific technical questions, refer to the [Software Architecture](#2) and [Firmware Architecture](#3) documentation

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs:22-24]()

---

