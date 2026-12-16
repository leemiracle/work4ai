<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



This page provides information for developers who want to modify, extend, or contribute to efiSeek. It covers development environment setup, build processes, project organization, development workflows, and contribution guidelines. For detailed build configuration, see [Build System](#7.1). For source code organization, see [Project Structure](#7.2).

This guide assumes familiarity with Java development, Ghidra's extension architecture, and basic UEFI firmware concepts. For an introduction to UEFI analysis, see [UEFI and Firmware Analysis Concepts](#1.2).

---

## Prerequisites

### Required Software

| Component | Version | Purpose |
|-----------|---------|---------|
| **Java Development Kit** | 11 or later | Ghidra's runtime requirement |
| **Ghidra** | 10.0 or later | Target platform for extension |
| **Gradle** | 7.4.2 | Build system (via Gradle Wrapper) |
| **Git** | Any recent version | Version control |

### Environment Configuration

efiSeek requires the `GHIDRA_INSTALL_DIR` environment variable to locate the Ghidra installation during build:

```bash
export GHIDRA_INSTALL_DIR=/path/to/ghidra_10.x
```

Alternatively, this can be specified as a Gradle project property [build.gradle:4-24]().

**Sources:** [build.gradle:1-32]()

---

## Development Environment Setup

### Cloning the Repository

```bash
git clone https://github.com/DSecurity/efiSeek.git
cd efiSeek
```

### IDE Configuration

The project includes Gradle build integration and can be imported into any Java IDE supporting Gradle projects. Common configurations:

**Eclipse:**
- Import as "Existing Gradle Project"
- Gradle integration automatically configures classpath with Ghidra dependencies

**IntelliJ IDEA:**
- Open `build.gradle` as a project
- IDE detects Gradle configuration and resolves dependencies

**Visual Studio Code:**
- Install Java Extension Pack and Gradle for Java
- Open project folder; Gradle tasks appear in sidebar

**Sources:** [.gitignore:1-9]()

---

## Development Workflow

```mermaid
flowchart TB
    subgraph "Development Cycle"
        Clone["Clone Repository"]
        Setup["Set GHIDRA_INSTALL_DIR"]
        ModifyCode["Modify Source Code"]
        Build["gradle buildExtension"]
        Test["Test in Ghidra"]
        Debug["Debug Issues"]
        Commit["Commit Changes"]
    end
    
    subgraph "Build Outputs"
        DistZip["dist/*.zip<br/>Extension Package"]
        BuildDir["build/<br/>Compiled Classes"]
        LibDir["lib/<br/>Dependencies"]
    end
    
    subgraph "Ghidra Integration"
        Install["Install Extension<br/>in Ghidra"]
        Analyze["Run Analysis<br/>on Test Firmware"]
        Verify["Verify Results"]
    end
    
    Clone --> Setup
    Setup --> ModifyCode
    ModifyCode --> Build
    Build --> DistZip
    Build --> BuildDir
    Build --> LibDir
    DistZip --> Install
    Install --> Test
    Test --> Analyze
    Analyze --> Verify
    Verify -->|Issues Found| Debug
    Debug --> ModifyCode
    Verify -->|Success| Commit
    Commit -->|Continue Development| ModifyCode
```

**Title:** Iterative Development and Testing Workflow

### Build and Test Cycle

1. **Make Code Changes:** Edit source files in `src/main/java/efiSeek/`
2. **Build Extension:** Run `gradle buildExtension` to compile and package
3. **Install in Ghidra:** Use Ghidra's "Install Extensions" dialog to install the generated ZIP from `dist/`
4. **Test Analysis:** Open a UEFI PE binary and run the analyzer
5. **Verify Results:** Check function definitions, metadata, and console output
6. **Iterate:** Fix issues and rebuild

**Sources:** [build.gradle:1-55]()

---

## Code Architecture for Developers

### Source File Organization

```mermaid
graph TB
    subgraph "src/main/java/efiSeek/"
        Analyzer["EfiSeekAnalyzer.java<br/>Ghidra Plugin Entry"]
        Engine["EfiSeek.java<br/>Core Analysis Engine"]
        Utils["EfiUtils.java<br/>Ghidra API Wrapper"]
        ParamFwd["FuncParamForwarding.java<br/>Parameter Tracing"]
        Varnode["VarnodeConverter.java<br/>Pcode Analysis"]
        GuidClass["Guid.java<br/>GUID Representation"]
    end
    
    subgraph "ghidra_scripts/"
        Transfer["TransferEfiFilesToProject.java<br/>Headless Automation"]
    end
    
    subgraph "data/"
        GDT32["Behemoth32.gdt<br/>x86 Type Definitions"]
        GDT64["Behemoth64.gdt<br/>x64 Type Definitions"]
        GuidDB["guids-db.ini<br/>Known GUIDs"]
    end
    
    subgraph "build/"
        Classes["classes/<br/>Compiled .class Files"]
        Resources["resources/<br/>Packaged Data Files"]
    end
    
    Analyzer -.->|instantiates| Engine
    Engine -.->|extends| Utils
    Engine -.->|uses| ParamFwd
    Engine -.->|uses| Varnode
    Engine -.->|uses| GuidClass
    Engine -.->|reads| GuidDB
    Engine -.->|loads| GDT32
    Engine -.->|loads| GDT64
    
    Transfer -.->|reads metadata from| Engine
    
    Analyzer -->|compiles to| Classes
    Engine -->|compiles to| Classes
    Utils -->|compiles to| Classes
    ParamFwd -->|compiles to| Classes
    Varnode -->|compiles to| Classes
    GuidClass -->|compiles to| Classes
    Transfer -->|copied to| Resources
    GuidDB -->|copied to| Resources
    GDT32 -->|copied to| Resources
    GDT64 -->|copied to| Resources
```

**Title:** Source Code to Build Artifact Mapping

### Component Development Guidelines

**EfiSeekAnalyzer - Plugin Entry Point**
- **File:** `src/main/java/efiSeek/EfiSeekAnalyzer.java`
- **Extends:** `ghidra.app.services.AbstractAnalyzer`
- **Key Methods:**
  - `canAnalyze(Program program)`: Validates PE format and UEFI subsystem codes
  - `added(Program program, ...)`: Main entry point that orchestrates analysis
- **Development Notes:**
  - Modify PE validation logic in `canAnalyze()` to support additional binary formats
  - Add new analysis passes by calling additional methods from `EfiSeek` in `added()`

**EfiSeek - Core Engine**
- **File:** `src/main/java/efiSeek/EfiSeek.java`
- **Extends:** `EfiUtils`
- **Key Methods:**
  - `findGuids()`: GUID discovery in memory
  - `defineUefiFunctions()`: Function signature application
  - `locateProtocol()`, `installProtocol()`, `smiChildDispatch()`: Protocol analysis
  - `createMeta()`: Metadata consolidation
- **Development Notes:**
  - Add new UEFI API detection by creating methods similar to `locateProtocol()`
  - Extend metadata schema by modifying `createMeta()` and the JSON structure
  - Add new SMI categories by modifying GUID categorization in `findGuids()`

**EfiUtils - Utility Layer**
- **File:** `src/main/java/efiSeek/EfiUtils.java`
- **Extends:** `ghidra.program.flatapi.FlatProgramAPI`
- **Key Methods:**
  - `defineData()`: Create typed data structures
  - `defineVar()`: Define function parameters/locals
  - `createFunctionFormDifinition()`: Apply function signatures
  - `getEntryPoint()`: Locate program entry
- **Development Notes:**
  - Add new Ghidra API abstractions here to simplify repetitive operations
  - Keep methods generic and reusable across different analysis contexts

**FuncParamForwarding - Parameter Tracking**
- **File:** `src/main/java/efiSeek/FuncParamForwarding.java`
- **Purpose:** Traces parameter values through call graphs
- **Development Notes:**
  - Extend tracking logic to handle additional parameter types
  - Modify `forwarding()` to support interprocedural data flow patterns

**VarnodeConverter - Pcode Analysis**
- **File:** `src/main/java/efiSeek/VarnodeConverter.java`
- **Purpose:** Converts Ghidra Varnodes to structured representations
- **Development Notes:**
  - Add support for additional Pcode operation types
  - Enhance offset tracking for complex data structure accesses

**Sources:** Based on system architecture diagrams and component descriptions from pages 3.x

---

## Build System Overview

The project uses Gradle with Ghidra's `buildExtension.gradle` script. The build process:

```mermaid
flowchart LR
    subgraph "Build Inputs"
        JavaSrc["Java Source Files<br/>src/main/java/"]
        DataFiles["Data Resources<br/>data/"]
        Scripts["Ghidra Scripts<br/>ghidra_scripts/"]
        BuildGradle["build.gradle<br/>Build Configuration"]
    end
    
    subgraph "Gradle Tasks"
        CopyDeps["copyToLib<br/>Fetch org.json:json"]
        ProcessRes["processResources<br/>Copy data files"]
        CompileJava["compileJava<br/>Compile source"]
        BuildExt["buildExtension<br/>Package ZIP"]
    end
    
    subgraph "Build Outputs"
        Lib["lib/<br/>json-20200518.jar"]
        Classes["build/classes/<br/>Compiled .class"]
        DistZip["dist/ghidra_*.zip<br/>Extension Package"]
    end
    
    BuildGradle --> CopyDeps
    CopyDeps --> Lib
    
    JavaSrc --> CompileJava
    CompileJava --> Classes
    
    DataFiles --> ProcessRes
    Scripts --> ProcessRes
    ProcessRes -.->|depends on| CopyDeps
    
    Classes --> BuildExt
    Lib --> BuildExt
    ProcessRes --> BuildExt
    BuildExt --> DistZip
```

**Title:** Gradle Build Process Flow

### Key Build Files

| File | Purpose |
|------|---------|
| `build.gradle` | Main build configuration, dependency declaration, custom tasks |
| `gradle.properties` | Project properties (optional) |
| `gradle/wrapper/gradle-wrapper.properties` | Gradle wrapper version specification |
| `gradlew` / `gradlew.bat` | Gradle wrapper executables |

### Common Build Commands

```bash
# Full build (clean + compile + package)
./gradlew buildExtension

# Clean build outputs
./gradlew clean

# Only compile without packaging
./gradlew compileJava

# Copy dependencies to lib/
./gradlew copyToLib
```

For detailed build configuration, see [Build System](#7.1).

**Sources:** [build.gradle:1-55](), [gradle/wrapper/gradle-wrapper.properties:1-6]()

---

## Dependency Management

### External Dependencies

The project has one external dependency managed through Gradle:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `org.json:json` | 20200518 | JSON parsing and generation for metadata storage |

This dependency is declared in [build.gradle:45-48]() and automatically downloaded during the `copyToLib` task.

### Ghidra Dependencies

Ghidra's `buildExtension.gradle` automatically provides classpath access to:
- Ghidra core APIs (`ghidra.program`, `ghidra.app`, etc.)
- Ghidra framework libraries
- Ghidra utility classes

These do not need explicit declaration in `build.gradle`.

**Sources:** [build.gradle:37-53]()

---

## Testing and Debugging

### Manual Testing Workflow

```mermaid
flowchart TB
    subgraph "Test Preparation"
        BuildExt["Build Extension<br/>gradle buildExtension"]
        GetFirmware["Obtain UEFI Firmware<br/>PE Binary"]
        InstallExt["Install Extension<br/>via Ghidra UI"]
    end
    
    subgraph "Test Execution"
        OpenGhidra["Launch Ghidra"]
        CreateProject["Create/Open Project"]
        ImportBinary["Import UEFI Binary"]
        RunAnalyzer["Run Auto-Analysis<br/>Enable efiSeek"]
    end
    
    subgraph "Verification"
        CheckFunctions["Verify Function<br/>Definitions"]
        CheckMeta["Check metaBlock<br/>JSON Contents"]
        CheckConsole["Review Console Output"]
        CheckLabels["Verify GUID Labels"]
    end
    
    subgraph "Debugging"
        EnableDebug["Enable Java Debugger<br/>JDWP in Ghidra"]
        SetBreakpoints["Set Breakpoints<br/>in IDE"]
        StepThrough["Step Through Code"]
    end
    
    BuildExt --> GetFirmware
    GetFirmware --> InstallExt
    InstallExt --> OpenGhidra
    OpenGhidra --> CreateProject
    CreateProject --> ImportBinary
    ImportBinary --> RunAnalyzer
    
    RunAnalyzer --> CheckFunctions
    RunAnalyzer --> CheckMeta
    RunAnalyzer --> CheckConsole
    RunAnalyzer --> CheckLabels
    
    CheckFunctions -->|Issues Found| EnableDebug
    CheckMeta -->|Issues Found| EnableDebug
    CheckConsole -->|Issues Found| EnableDebug
    
    EnableDebug --> SetBreakpoints
    SetBreakpoints --> StepThrough
    StepThrough --> RunAnalyzer
```

**Title:** Testing and Debugging Workflow

### Debugging in Ghidra

To debug efiSeek during analysis:

1. **Enable Debug Mode:** Launch Ghidra with JDWP enabled:
   ```bash
   export VMARGS="-agentlib:jdwp=transport=dt_socket,server=y,suspend=y,address=5005"
   ghidraRun
   ```

2. **Attach Debugger:** Configure IDE to attach to `localhost:5005`

3. **Set Breakpoints:** Place breakpoints in:
   - `EfiSeekAnalyzer.added()`: Main entry point
   - `EfiSeek.findGuids()`: GUID discovery
   - `EfiSeek.locateProtocol()`: Protocol analysis
   - `FuncParamForwarding.forward()`: Parameter tracing

4. **Step Through:** Execute analysis and observe variable states

### Console Output Analysis

efiSeek prints diagnostic information to Ghidra's console during execution. Key messages include:
- GUID discovery: Lists found GUIDs and their categories
- Protocol analysis: Reports LOCATE_PROTOCOL and INSTALL_PROTOCOL calls
- Metadata creation: Confirms JSON serialization to metaBlock

**Sources:** Based on development practices and Ghidra extension debugging patterns

---

## Contributing Guidelines

### Code Style

- **Indentation:** 4 spaces (no tabs)
- **Naming Conventions:**
  - Classes: `PascalCase` (e.g., `EfiSeekAnalyzer`)
  - Methods: `camelCase` (e.g., `findGuids`)
  - Constants: `UPPER_SNAKE_CASE` (e.g., `META_BLOCK_NAME`)
- **Documentation:** JavaDoc comments for public methods and classes

### Adding New Analysis Features

When extending analysis capabilities:

1. **Identify Target Construct:** Determine which UEFI API or pattern to detect
2. **Create Analysis Method:** Add method in `EfiSeek.java` following existing patterns
3. **Update Metadata Schema:** Extend JSON structure in `createMeta()` if storing results
4. **Update GUID Database:** Add relevant GUIDs to `data/guids-db.ini` if needed
5. **Test Thoroughly:** Verify with multiple firmware samples

### Modifying the Build

Changes to build configuration require:
- Testing with clean build: `./gradlew clean buildExtension`
- Verifying extension installation in Ghidra
- Ensuring cross-platform compatibility (Windows, Linux, macOS)

### Version Control Practices

The project uses Git with the following conventions:

**Ignored Paths** ([.gitignore:1-9]()):
- `.gradle/`: Gradle cache
- `build/`: Build outputs
- `dist/`: Distribution packages
- `lib/`: Downloaded dependencies
- IDE configuration files (`.idea/`, `.settings/`, `.project`, `.classpath`)

**Commit Guidelines:**
- Clear, descriptive commit messages
- Atomic commits (one logical change per commit)
- Reference issue numbers when applicable

**Sources:** [.gitignore:1-9]()

---

## Project Structure

The efiSeek project follows Ghidra's extension layout conventions:

```
efiSeek/
├── build.gradle              # Build configuration
├── gradle/                   # Gradle wrapper files
├── gradlew                   # Gradle wrapper (Unix)
├── gradlew.bat              # Gradle wrapper (Windows)
├── src/
│   └── main/
│       └── java/
│           └── efiSeek/      # Java source files
├── data/                     # Data resources (GDT, GUID DB)
├── ghidra_scripts/          # Headless automation scripts
├── build/                    # Build outputs (generated)
├── dist/                     # Extension packages (generated)
└── lib/                      # Dependencies (generated)
```

For detailed organization and file descriptions, see [Project Structure](#7.2).

**Sources:** [build.gradle:1-55](), [.gitignore:1-9]()

---

## Next Steps

- **Build Configuration:** See [Build System](#7.1) for detailed Gradle configuration and custom tasks
- **File Organization:** See [Project Structure](#7.2) for complete source tree documentation
- **Architecture Details:** See [Core Components](#3) for detailed class documentation
- **Analysis Pipeline:** See [Analysis Pipeline](#2.1) for understanding the analysis flow

For installation and usage instructions, see [Getting Started](#1.1).

---

