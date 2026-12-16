# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/db.py](libraries/db.py)
- [libraries/libguava.py](libraries/libguava.py)
- [libraries/libmango.py](libraries/libmango.py)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [mango.py](mango.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



Medusa is a comprehensive dynamic analysis framework designed for Android and iOS applications. It provides a modular and extensible platform for security researchers, penetration testers, and reverse engineers to analyze mobile applications at runtime. This page introduces the framework's architecture, core components, and key capabilities.

For installation instructions, see [Installation and Setup](#1.1). For basic usage guidance, see [Basic Usage](#1.2).

## Framework Architecture

Medusa consists of two primary tools: `medusa.py` for dynamic analysis and `mango.py` for static APK analysis. The framework works by leveraging Frida for runtime instrumentation, allowing researchers to monitor and manipulate application behavior without modifying the application's code.

```mermaid
flowchart TD
    subgraph "Medusa Framework"
        direction TB
        Medusa["medusa.py<br>Dynamic Analysis"]
        Mango["mango.py<br>APK Analysis"]
        ModuleManager["ModuleManager<br>Module System"]
        NativeHandler["nativeHandler<br>Native Analysis"]
    end

    subgraph "Target Environment"
        FridaServer["Frida Server"]
        MobileApp["Mobile Application"]
        NativeLibs["Native Libraries"]
    end

    subgraph "Analysis Features"
        APIMonitoring["API Monitoring"]
        SSLBypass["SSL Pinning Bypass"]
        MemoryOps["Memory Operations"]
        IntentMon["Intent Monitoring"]
        SpywareDetection["Spyware Detection"]
    end

    Medusa --> ModuleManager
    Medusa --> NativeHandler
    Medusa --> FridaServer
    Mango --> MobileApp
    FridaServer --> MobileApp
    MobileApp --> NativeLibs
    ModuleManager --> APIMonitoring
    ModuleManager --> SSLBypass
    ModuleManager --> MemoryOps
    ModuleManager --> IntentMon
    ModuleManager --> SpywareDetection
    NativeHandler --> NativeLibs
```

**Diagram: Medusa Framework Architecture Overview**

Sources: [medusa.py:1-77](), [mango.py:1-54](), [README.md:1-11](), [libraries/natives.py:1-22]()

## Core Components

### medusa.py - Dynamic Analysis Framework

The central component of Medusa is `medusa.py`, which provides a command-line interface for interacting with mobile applications through Frida. It manages the loading, staging, and compilation of modules into JavaScript code that is injected into target applications.

Key responsibilities:
- Managing device connections
- Loading and compiling modules
- Instrumenting applications via Frida
- Handling native library analysis
- Monitoring application behavior

The `Parser` class in `medusa.py` serves as the main entry point and command interpreter, providing commands for module management, hooking, and runtime analysis.

### mango.py - APK Analysis Tool

Mango is Medusa's companion tool for static analysis of Android APKs. It parses APK files, extracts application components, and stores analysis results in a SQLite database for further reference.

Key capabilities:
- APK manifest parsing
- Entry point enumeration (exported activities, services, etc.)
- Deeplink analysis
- Database management of analyzed applications
- Proxy configuration for network interception

### Native Library Handler

The `nativeHandler` class provides capabilities for working with native libraries in Android applications, enabling:
- Enumeration of loaded libraries
- Listing exported functions
- Memory operations (read/write/search/dump)
- Forcing libraries to load

```mermaid
classDiagram
    class Parser {
        +ModuleManager modManager
        +nativeHandler native_handler
        +device
        +do_compile()
        +do_hook()
        +do_run()
        +do_memops()
    }
    
    class ModuleManager {
        +available[]
        +staged[]
        +add()
        +stage()
        +unstage()
        +compile()
        +getModule()
    }
    
    class nativeHandler {
        +modules[]
        +device
        +getModules()
        +dump()
        +memops()
        +memraw()
    }
    
    Parser --> ModuleManager : uses
    Parser --> nativeHandler : uses
```

**Diagram: Core Classes and Relationships**

Sources: [medusa.py:56-184](), [libraries/natives.py:16-481]()

## Module System

The module system is a central design element of Medusa that enables extensibility and flexibility. Modules are self-contained units of JavaScript code that can be selectively loaded, compiled, and executed against a target application.

```mermaid
flowchart LR
    subgraph "Module Management Flow"
        direction LR
        Available["Available<br>Modules"]
        Staged["Staged<br>Modules"]
        Compiled["Compiled<br>JavaScript"]
        Injection["Frida<br>Injection"]
        
        Available -- "stage()" --> Staged
        Staged -- "compile()" --> Compiled
        Compiled -- "run()" --> Injection
        Staged -- "unstage()" --> Available
    end
```

**Diagram: Module Management Workflow**

Sources: [medusa.py:173-184](), [medusa.py:130-270](), [medusa.py:336-367]()

Modules are stored in the `modules` directory with `.med` or `.imed` extensions (for Android and iOS respectively). The built-in scratchpad module (`scratchpad.med`) allows for quick custom code additions without creating a new module file.

The `ModuleManager` class handles module operations:
- Loading available modules
- Staging modules for use
- Compiling staged modules into a unified JavaScript
- Managing the scratchpad module

## Data Flow and Execution Model

When running Medusa against a target application, the following data flow occurs:

```mermaid
sequenceDiagram
    participant User
    participant Medusa as "medusa.py"
    participant ModuleSystem as "Module System"
    participant Frida as "Frida"
    participant App as "Target App"
    
    User->>Medusa: Select modules
    Medusa->>ModuleSystem: Stage modules
    User->>Medusa: Compile
    ModuleSystem->>Medusa: Generate JavaScript
    User->>Medusa: Run against app
    Medusa->>Frida: Create session
    Frida->>App: Inject JavaScript
    App->>Frida: Events/callbacks
    Frida->>Medusa: Forward results
    Medusa->>User: Display output
```

**Diagram: Data Flow During Analysis**

Sources: [medusa.py:362-422](), [medusa.py:130-166]()

## Key Capabilities

Medusa provides a wide range of analysis capabilities through its module system:

| Category | Capabilities | Module Examples |
|----------|--------------|----------------|
| SSL Security | SSL pinning bypass, certificate manipulation | `ssl_pinning/` modules |
| API Monitoring | Tracking API calls, method arguments, return values | Various per-API modules |
| Native Analysis | Library enumeration, function exports, memory operations | `native_library.med` |
| Intent Monitoring | Tracking intents, URI handling | `intents/` modules |
| Encryption | Crypto operations monitoring, key extraction | `encryption/` modules |
| UI Analysis | WebView monitoring, UI manipulation | `webview/` modules |
| File System | File operations tracking, content provider access | `file_system/` modules |
| Malware Analysis | Spyware detection, suspicious behavior monitoring | `spyware/` modules |

## Database Integration

Mango uses SQLite for storing and managing data about analyzed applications. The database schema includes tables for:

- Applications
- Activities
- Services
- Providers
- Receivers
- Intent Filters
- Permissions
- Notes
- Secrets

```mermaid
erDiagram
    Application ||--o{ Activities : contains
    Application ||--o{ Services : contains
    Application ||--o{ Providers : contains
    Application ||--o{ Receivers : contains
    Application ||--o{ ActivityAlias : contains
    Application ||--o{ IntentFilters : has
    Application ||--o{ Permissions : requires
    Application ||--o{ Notes : has
    Application ||--o{ Secrets : contains
    
    Application {
        string sha256
        string name
        string packageName
        string versionCode
        string androidManifest
    }
    
    Activities {
        string app_sha256
        string name
        string exported
        string permission
    }
    
    Services {
        string app_sha256
        string name
        string exported
        string permission
    }
```

**Diagram: Database Relationship Model (Simplified)**

Sources: [libraries/db.py:1-210](), [libraries/libguava.py:69-391]()

## Platform Support

While the core functionality is similar, Medusa provides specialized support for different mobile platforms:

- **Android**: Full support through `medusa.py` with comprehensive module selection
- **iOS**: Support through `medusa_ios.py` with platform-specific modules

Both versions use Frida for instrumentation but account for the different APIs and architecture of each platform.

## Integration with External Tools

Medusa integrates with several external tools:

1. **Frida**: Core dependency for dynamic instrumentation
2. **ADB**: For Android device communication
3. **Trufflehog**: For secret scanning in Mango
4. **Apktool**: For APK manipulation in Mango
5. **Stheno**: Subproject for enhanced intent monitoring

## Conclusion

Medusa provides a powerful, modular framework for dynamically analyzing mobile applications. Its extensible design makes it adaptable to diverse analysis needs, while the integration with Frida provides deep visibility into application behavior at runtime.

For detailed information about specific components, refer to the corresponding wiki pages in the Core Components and Module System sections.

Sources: [README.md:1-238](), [medusa.py:1-200](), [mango.py:1-112](), [libraries/natives.py:1-481](), [libraries/db.py:1-210](), [libraries/libguava.py:1-391]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [mango](mango)
- [medusa](medusa)
- [modules/http_communications/ssl_pinning_bypass.med](modules/http_communications/ssl_pinning_bypass.med)
- [requirements.txt](requirements.txt)
- [utils/busybox.sh](utils/busybox.sh)

</details>



This document provides a comprehensive guide for installing and setting up the Medusa dynamic analysis framework for Android and iOS applications. It covers system requirements, installation procedures, device preparation, and initial configuration. For basic usage instructions after installation, see [Basic Usage](#1.2).

## System Requirements

Before installing Medusa, ensure your system meets the following requirements:

```mermaid
flowchart TD
    subgraph "Host System Requirements"
        OS["Operating System"] --> |"Must be"| LinuxMac["Linux or macOS"]
        OS --> |"Not supported"| Windows["Windows"]
        Python["Python 3"] --> |"Preferably"| LatestPython["Latest Python release"]
        Python --> |"Avoid"| MacDefault["macOS default Python"]
        Tools["Required Tools"] --> ADB["adb"]
    end

    subgraph "Target Device Requirements"
        Device["Mobile Device/Emulator"] --> |"Must be"| Rooted["Rooted"]
        Device --> Frida["FRIDA Server installed"]
    end
```

Sources: [README.md:88-94]()

### Host System
- **Operating System**: Linux or macOS (Windows is not supported)
- **Python**: Python 3 (Use the latest Python release, not the one shipped with macOS)
- **Tools**: Android Debug Bridge (adb)

### Target Device
- Rooted Android device or emulator
- FRIDA server running on the device

## Basic Installation

The installation process for Medusa consists of a few simple steps:

```mermaid
flowchart LR
    Clone["1. Clone Repository"] --> Navigate["2. Navigate to Directory"]
    Navigate --> Dependencies["3. Install Dependencies"]
    Dependencies --> Verify["4. Verify Installation"]
    
    subgraph "Platform-specific Issues"
        MacIssue["macOS Readline Issue"]
        PyReadline["Install gnureadline"]
    end
    
    Dependencies -.-> MacIssue
    MacIssue --> PyReadline
    PyReadline --> Verify
```

Sources: [README.md:7-15](), [README.md:40-60]()

### Step 1: Clone the Repository

```bash
git clone https://github.com/Ch0pin/medusa.git
```

### Step 2: Navigate to the Medusa Directory

```bash
cd medusa
```

### Step 3: Install Dependencies

Install all the required Python packages using pip:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes the following key dependencies:

| Dependency | Purpose |
|------------|---------|
| frida | Core instrumentation framework |
| frida-tools | Supplementary tools for Frida |
| androguard | Android APK analysis library |
| requests | HTTP library for API calls |
| cmd2 | Framework for interactive command-line applications |
| colorama | Terminal coloring library |
| PyYAML | YAML parsing and serialization |

Sources: [requirements.txt:1-12]()

### Platform-Specific Considerations

#### macOS Installation

When installing on macOS, you might encounter the following issue:

> Readline features including tab completion have been disabled because no supported version of readline was found. To resolve this, install pyreadline3 on Windows or gnureadline on Linux/Mac.

To resolve this issue:

For most Python versions:
```bash
pip install gnureadline
```

For Python 3.12:
```bash
pip install git+https://github.com/ludwigschwardt/python-gnureadline.git@8474e5583d4473f96b42745393c3492e2cb49224
```

Sources: [README.md:40-60]()

## Setting Up FRIDA Server

Medusa relies on FRIDA for instrumentation capabilities. You must install and run the FRIDA server on your target device.

```mermaid
sequenceDiagram
    participant Host as "Host Computer"
    participant Device as "Android Device"
    
    Host->>Host: Download Frida server for target architecture
    Host->>Device: Push Frida server binary
    Host->>Device: Set executable permissions
    Device->>Device: Start Frida server with root privileges
    Host->>Device: Verify Frida server is running
    Host->>Host: Run Medusa to connect to Frida server
```

### Steps to Install FRIDA Server

1. **Determine your device architecture**:
   ```bash
   adb shell getprop ro.product.cpu.abi
   ```

2. **Download the appropriate FRIDA server** from the [official releases page](https://github.com/frida/frida/releases)

3. **Push the FRIDA server to your device**:
   ```bash
   adb push frida-server-[version]-android-[arch] /data/local/tmp/frida-server
   ```

4. **Set executable permissions**:
   ```bash
   adb shell chmod 755 /data/local/tmp/frida-server
   ```

5. **Start the FRIDA server with root privileges**:
   ```bash
   adb shell "su -c '/data/local/tmp/frida-server &'"
   ```

6. **Verify that FRIDA server is running**:
   ```bash
   adb shell ps | grep frida
   ```

## Docker Installation (Alternative)

If you prefer to use Docker instead of installing Medusa directly on your system, you can follow these steps:

```mermaid
flowchart TD
    BuildImage["1. Build Docker Image"] --> RunContainer["2. Run Docker Container"]
    RunContainer --> EnableTcpIp["3. Enable adb TCP/IP"]
    EnableTcpIp --> Connect["4. Connect to Device from Container"]
    
    subgraph "Docker Container"
        DockerMedusa["Medusa Framework"]
        DockerAdb["adb client"]
    end
    
    subgraph "Android Device"
        AdbServer["adb server (TCP mode)"]
        FridaServer["Frida server"]
    end
    
    DockerAdb -->|"Connect via TCP/IP"| AdbServer
    DockerMedusa -->|"Interact with"| FridaServer
```

Sources: [README.md:63-86]()

### Step 1: Build the Docker Image

Navigate to the Medusa directory and build the Docker image:

```bash
docker build -t medusa:tag1 ./
```

### Step 2: Run the Docker Container

Run the Docker container with host networking to enable device communication:

```bash
docker run --name medusa --net=host --rm -it medusa:tag1
```

### Step 3: Enable ADB TCP/IP Mode

On your host machine, enable ADB TCP/IP mode on your device:

```bash
adb tcpip 5555
```

### Step 4: Connect to the Device from the Container

Inside the Docker container, connect to your device using its IP address:

```bash
adb connect device_ip:5555
```

## Running Medusa

After installation, you can start Medusa using the provided scripts.

```mermaid
flowchart TD
    subgraph "Launch Methods"
        Start["Start Medusa"] -->|"For Android"| Android["./medusa"]
        Start -->|"For iOS"| iOS["./medusa --ios"]
        Start -->|"With script"| Script["./medusa -r script_file.txt"]
        Start -->|"Non-interactive mode"| NonInteractive["./medusa --not-interactive [args]"]
    end
    
    subgraph "Core Components"
        MedusaPy["medusa.py"]
        MedusaIOS["medusa_ios.py"]
        MangoPy["mango.py"]
    end
    
    Android --> MedusaPy
    iOS --> MedusaIOS
    Script --> MedusaPy
    NonInteractive --> MedusaPy
    
    Start -->|"APK Analysis"| StartMango["./mango [apk_file]"]
    StartMango --> MangoPy
```

Sources: [medusa:1-39](), [mango:1-12]()

### Running the Standard Medusa Framework

To run the standard Medusa framework for Android applications:

```bash
./medusa
```

### Running Medusa for iOS Applications

To run Medusa for iOS applications:

```bash
./medusa --ios
```

### Running with a Script File

You can run Medusa with a predefined script file:

```bash
./medusa -r script_file.txt
```

### Running in Non-Interactive Mode

For automated tasks, you can run Medusa in non-interactive mode:

```bash
./medusa --not-interactive [other required arguments]
```

### Running Mango (APK Analysis Tool)

To analyze an APK using Mango:

```bash
./mango [apk_file]
```

Or without an APK file to start in interactive mode:

```bash
./mango
```

## Verifying the Installation

After completing the installation, you should verify that all components are working correctly:

1. **Check Medusa starts properly**:
   ```bash
   ./medusa
   ```
   This should launch the Medusa command prompt.

2. **Check device connectivity**:
   Within the Medusa prompt, list connected devices:
   ```
   medusa> devices
   ```

3. **Test a basic module**:
   ```
   medusa> add http_communications/ssl_pinning_bypass
   medusa> compile
   ```

## Using Stheno with Medusa

[Stheno](https://github.com/Ch0pin/stheno) is a subproject of Medusa designed for intent monitoring. To use it with Medusa:

1. Add the intent module:
   ```
   medusa> add intents/start_activity
   ```

2. Start the socket server:
   ```
   medusa> startserver
   ```

3. Launch Stheno and navigate to the Intent Monitor menu, then click **Start**.

Sources: [README.md:17-38]()

## Troubleshooting

### Common Issues

1. **FRIDA server connection issues**:
   - Ensure the FRIDA server is running on the device
   - Check if the device is properly connected via ADB
   - Verify that your device is rooted

2. **Python dependencies**:
   - If you encounter issues with dependencies, try installing them individually
   - Use a Python virtual environment to isolate dependencies

3. **macOS readline issues**:
   - Install gnureadline as described in the platform-specific considerations

4. **Native library analysis issues**:
   If you encounter problems with the native library analysis functionality, check that:
   - The target application is running
   - The application package name is correct
   - The device has sufficient permissions

Sources: [libraries/natives.py:16-481]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/db.py](libraries/db.py)
- [libraries/libguava.py](libraries/libguava.py)
- [libraries/libmango.py](libraries/libmango.py)
- [mango](mango)
- [mango.py](mango.py)
- [medusa](medusa)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)
- [utils/busybox.sh](utils/busybox.sh)

</details>



This page provides a comprehensive guide to the core functionality of the Medusa dynamic analysis framework. It covers how to launch Medusa, navigate its interface, work with modules, and run analysis sessions on target applications. For installation instructions, please refer to [Installation and Setup](#1.1).

## Launching Medusa

Medusa provides specialized tools for both Android and iOS application analysis.

### Android Analysis with Medusa

To start Medusa for Android analysis, use the `medusa` script:

```bash
./medusa
```

You can also load a previously saved session or recipe file:

```bash
./medusa -r recipe_file.txt
```

For automated/non-interactive usage, use the `--not-interactive` flag along with required parameters:

```bash
./medusa --not-interactive -t 60 -p com.example.app -d device_id -s output.log
```

Sources: [medusa:39-39](), [medusa.py:134-163]()

### iOS Analysis with Medusa

For iOS application analysis, use the `--ios` flag:

```bash
./medusa --ios
```

To load a recipe file for iOS analysis:

```bash
./medusa --ios -r recipe_file.txt
```

Sources: [medusa:17-24](), [medusa_ios.py:108-115]()

### APK Analysis with Mango

For static APK analysis, use the `mango` tool:

```bash
./mango
```

You can also specify a session file:

```bash
./mango session_file.db
```

Sources: [mango:6-10](), [mango.py:95-111]()

## Understanding the Interface

After launching Medusa, you'll see the Medusa logo and be presented with a command prompt. The prompt indicates which mode you're in (Android or iOS) and which device is connected.

```
(device_id) medusa➤
```

For iOS analysis, the prompt appears as:

```
(device_id) (ios) medusa➤
```

For Mango, the prompt appears as:

```
(device_id) mango➤
```

Sources: [medusa.py:64-64](), [medusa_ios.py:63-63](), [libmango.py:190-190]()

## Core Commands

### Getting Help

```
medusa➤ help
```

For detailed help on a specific command:

```
medusa➤ help <command>
```

To see the full manual:

```
medusa➤ man
```

Sources: [medusa.py:469-578]()

### Device Management

```
medusa➤ loaddevice
```

This command displays available devices and allows you to select one for analysis.

Sources: [medusa.py:838-854](), [medusa_ios.py:286-305]()

### Listing Applications

```
medusa➤ list              # List all applications
medusa➤ list -a           # List all applications (excluding APEXes)
medusa➤ list -s           # List system applications only
medusa➤ list -3           # List third-party applications only
medusa➤ list package_name # Show details about a specific package
```

Sources: [medusa.py:786-835](), [medusa_ios.py:263-285]()

### Shell Commands

```
medusa➤ c <command>       # Run a shell command on the local host
medusa➤ cc <command>      # Run a shell command on the connected device
medusa➤ clear             # Clear the screen
medusa➤ shell             # Open an interactive shell
```

Sources: [medusa.py:186-201](), [medusa.py:444-449]()

### Exiting Medusa

```
medusa➤ exit
```

Sources: [medusa.py:335-354](), [medusa_ios.py:184-200]()

## Working with Modules

Medusa uses a modular approach for dynamic analysis capabilities. Modules need to be selected, compiled, and applied to target applications.

### Finding Modules

```
medusa➤ show categories            # Show module categories
medusa➤ show mods                  # Show currently staged modules
medusa➤ show mods <category>       # Show modules in a specific category
medusa➤ show all                   # Show all available modules
medusa➤ search <keyword>           # Search for modules by keyword
```

Sources: [medusa.py:452-467](), [medusa_ios.py:425-443]()

### Adding and Removing Modules

```
medusa➤ use <module_name>          # Stage a module
medusa➤ add /path/to/module        # Add a module not in the existing modules
medusa➤ rem <module_name>          # Remove a staged module
medusa➤ reset                      # Remove all staged modules
```

Sources: [medusa.py:173-184](), [medusa.py:336-358](), [medusa_ios.py:336-368]()

### Compiling Modules

```
medusa➤ compile                    # Compile staged modules to a Frida script
medusa➤ compile -t 500             # Compile with a 500ms delay
```

Sources: [medusa.py:203-269](), [medusa_ios.py:130-182]()

### Editing Scratchpad

```
medusa➤ pad                        # Edit the scratchpad using vim
```

The scratchpad is a special module that allows you to add custom Frida code.

Sources: [medusa.py:306-316](), [medusa_ios.py:306-316]()

## Running Analysis Sessions

Once you've selected your modules and compiled them, you can run analysis sessions on target applications.

### Starting a Session

```
medusa➤ run <package_name>         # Attach to a running application
medusa➤ run -f <package_name>      # Spawn an application
medusa➤ run -n <package_number>    # Spawn an application by index from list output
medusa➤ run -p <pid>               # Attach to a process by PID
```

Sources: [medusa.py:1100-1167](), [medusa_ios.py:369-423]()

### Native Library Analysis

```
medusa➤ libs -a <package_name>     # List all loaded libraries
medusa➤ libs -s <package_name>     # List system libraries
medusa➤ libs -j <package_name>     # List application libraries
medusa➤ enumerate <pkg> <libname>  # List exported functions of a library
```

Sources: [medusa.py:731-782](), [medusa.py:298-334]()

### Hooking Methods

```
medusa➤ hook -f                    # Hook a Java method (interactive)
medusa➤ hook -a <class_name>       # Hook all methods of a given class
medusa➤ jtrace <method_path>       # Print the stack trace of a method
```

Sources: [medusa.py:583-666](), [medusa.py:667-703]()

## Saving and Loading Sessions

### Exporting Sessions

```
medusa➤ export <filename>          # Export staged modules and scratchpad
```

Sources: [medusa.py:356-376](), [medusa_ios.py:202-221]()

### Loading Sessions

```
medusa➤ reload -r <filename>       # Load a saved session/recipe
```

Sources: [medusa.py:319-335](), [medusa_ios.py:318-334]()

## Diagrams

### Basic Workflow Diagram

```mermaid
flowchart TD
    Start["Start Medusa"] --> LoadDevice["loaddevice - Select a device"]
    LoadDevice --> ListApps["list - View available applications"]
    ListApps --> SelectMods["select modules:
    - search (find modules)
    - use (stage modules)
    - show mods (view staged modules)"]
    SelectMods --> CompileMods["compile - Generate Frida script"]
    CompileMods --> RunSession["run - Start analysis session
    - run (attach)
    - run -f (spawn)
    - run -p (by PID)"]
    RunSession --> HookMethods["Optional: Hook methods
    - hook -f (Java)
    - hook -a (all methods)
    - jtrace (with stack trace)"]
    RunSession --> AnalyzeLibs["Optional: Analyze libraries
    - libs (list libraries)
    - enumerate (exported functions)"]
    RunSession --> ObserveOutput["Observe analysis output"]
    ObserveOutput --> SaveSession["export - Save session for future use"]
    SaveSession --> Exit["exit - Close Medusa"]
```

Sources: [medusa.py:173-223](), [medusa.py:583-703](), [medusa.py:731-782](), [medusa.py:1100-1167]()

### Module System Process

```mermaid
flowchart TD
    subgraph "Module Selection"
        Search["search - Find modules by keyword"] --> ShowAll["show all - View all modules"]
        ShowAll --> ShowCategories["show categories - View module categories"]
        ShowCategories --> ShowModsInCategory["show mods <category> - View modules in category"]
        ShowModsInCategory --> Use["use <module> - Stage module"]
        Use --> AddCustom["add <path> - Add custom module"]
    end
    
    subgraph "Module Management"
        Use --> StagedMods["show mods - View staged modules"]
        StagedMods --> RemModule["rem <module> - Remove module"]
        StagedMods --> Reset["reset - Clear all modules"]
        StagedMods --> SwapOrder["swap <idx1> <idx2> - Reorder modules"]
        StagedMods --> EditPad["pad - Edit scratchpad module"]
    end
    
    subgraph "Module Compilation"
        StagedMods --> Compile["compile - Generate Frida script"]
        Compile --> DelayCompile["compile -t <ms> - Compile with delay"]
    end
    
    subgraph "Session Management"
        Compile --> Run["run - Start analysis session"]
        Run --> Export["export <filename> - Save session"]
        Export --> Reload["reload -r <filename> - Load session"]
    end
```

Sources: [medusa.py:173-223](), [medusa.py:306-316](), [medusa.py:319-335](), [medusa.py:356-376](), [medusa.py:425-443](), [medusa.py:470-489]()

### Analysis Session Types

```mermaid
flowchart LR
    subgraph "Medusa Session Types"
        direction TB
        App["Target Application"] --- PID["Process ID"]
        
        subgraph "Attach Mode"
            RunAttach["run <package>"] --> CheckRunning["Check if app is running"]
            CheckRunning --> AttachProcess["Attach to process"]
        end
        
        subgraph "Spawn Mode"
            RunSpawn["run -f <package>"] --> StartApp["Launch application"]
            StartApp --> AttachLaunched["Attach to launched process"]
        end
        
        subgraph "PID Mode"
            RunPID["run -p <pid>"] --> DirectAttach["Directly attach to PID"]
        end
        
        subgraph "Wait Mode (Android only)"
            RunWait["run -w <package>"] --> WaitForLaunch["Wait for app to launch"]
            WaitForLaunch --> AttachOnLaunch["Attach when app starts"]
        end
    end
    
    AttachProcess --> InjectScript["Inject compiled Frida script"]
    AttachLaunched --> InjectScript
    DirectAttach --> InjectScript
    AttachOnLaunch --> InjectScript
    
    InjectScript --> Monitor["Monitor application behavior"]
```

Sources: [medusa.py:1100-1167](), [medusa_ios.py:369-423]()

## Example Basic Usage Flow

Here's a typical sequence of commands to perform basic analysis on an Android application:

1. Start Medusa:
   ```
   ./medusa
   ```

2. Load a device:
   ```
   medusa➤ loaddevice
   ```

3. List installed applications:
   ```
   medusa➤ list -3
   ```

4. Search for relevant modules:
   ```
   medusa➤ search crypto
   ```

5. Add modules of interest:
   ```
   medusa➤ use encryption/keystore_dump
   medusa➤ use http_communications/burp_ssl_pinning_bypass
   ```

6. View your staged modules:
   ```
   medusa➤ show mods
   ```

7. Compile the modules:
   ```
   medusa➤ compile
   ```

8. Run the analysis on your target application:
   ```
   medusa➤ run -f com.example.app
   ```

9. Export your session for future use:
   ```
   medusa➤ export my_analysis.session
   ```

10. Exit when done:
    ```
    medusa➤ exit
    ```

Sources: [medusa.py:173-223](), [medusa.py:306-316](), [medusa.py:319-335](), [medusa.py:356-376](), [medusa.py:583-703](), [medusa.py:731-782](), [medusa.py:786-835](), [medusa.py:838-854](), [medusa.py:1100-1167]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/db.py](libraries/db.py)
- [libraries/libguava.py](libraries/libguava.py)
- [libraries/libmango.py](libraries/libmango.py)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [mango.py](mango.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



This document provides a technical overview of the core components that make up the Medusa framework. It describes the primary systems, their responsibilities, and how they interact to enable dynamic analysis of Android and iOS applications. For more information about how to use these components, see [Basic Usage](#1.2).

## System Architecture Overview

Medusa consists of two primary executables (`medusa.py` and `mango.py`) along with several supporting libraries that form a comprehensive framework for analyzing mobile applications. Below is the architecture of the major components:

```mermaid
graph TD
    subgraph "Core Executables"
        medusa["medusa.py<br>Dynamic Analysis Engine"]
        mango["mango.py<br>APK Analysis Tool"]
    end
    
    subgraph "Component Libraries"
        modManager["ModuleManager<br>Module System"]
        natives["nativeHandler<br>Native Code Analysis"]
        libguava["Guava<br>APK Analysis Engine"]
        libadb["android_device<br>Device Communication"]
        db["apk_db<br>Analysis Database"]
    end
    
    medusa --> modManager
    medusa --> natives
    medusa --> libadb
    
    mango --> libguava
    mango --> libadb
    mango --> db
    
    libguava --> db
    
    subgraph "Target Environment"
        frida["Frida Server"]
        device["Mobile Device"]
    end
    
    medusa -.-> frida
    mango -.-> device
    frida --> device
    libadb --> device
```

Sources: [medusa.py:1-93](), [mango.py:1-68](), [libraries/natives.py:15-22](), [libraries/libguava.py:68-75](), [libraries/db.py:4-13]()

## Core Executables

### medusa.py - Dynamic Analysis Framework

The main component of the framework, `medusa.py`, provides runtime analysis capabilities for both Android and iOS applications. It manages the loading, staging, and compilation of analysis modules that define which behaviors to monitor or modify during application execution.

Key responsibilities:
- Managing modules through the `ModuleManager` class
- Communicating with Frida for instrumentation
- Handling native library analysis through the `nativeHandler` class
- Providing interactive CLI for dynamic analysis operations

### mango.py - APK Analysis Tool

The complementary tool, `mango.py`, focuses on static analysis of Android applications. It extracts and analyzes components of APK files, stores the results in a database, and provides utilities for common Android application analysis tasks.

Key responsibilities:
- Parsing and analyzing Android manifests
- Identifying application entry points (activities, services, receivers, etc.)
- Managing and querying analysis results through the database
- Providing tools for proxy configuration, certificate installation, and other device management tasks

Sources: [medusa.py:56-84](), [mango.py:55-64](), [README.md:109-149]()

## Module System Architecture

A key feature of Medusa is its extensible module system, which allows for targeted analysis of specific behaviors or subsystems within an application.

```mermaid
graph TD
    subgraph "Module Management"
        parser["Parser (medusa.py)"]
        modManager["ModuleManager"]
        moduleOps["Module Operations<br>add/compile/use/rem"]
    end
    
    subgraph "Module Lifecycle"
        available["Available Modules"]
        staged["Staged Modules"]
        compiled["Compiled Script<br>(agent.js)"]
        frida["Frida Execution"]
    end
    
    parser --> moduleOps
    moduleOps --> modManager
    modManager -- "load" --> available
    modManager -- "stage" --> staged
    modManager -- "compile" --> compiled
    compiled --> frida
    
    subgraph "Module Types"
        ssl["SSL Pinning Bypass"]
        crypto["Encryption Monitoring"]
        webview["WebView Analysis"]
        intent["Intent Monitoring"]
        file["File Operations"]
        native["Native Code Analysis"]
        spyware["Spyware Detection"]
    end
    
    available --> ssl
    available --> crypto
    available --> webview
    available --> intent
    available --> file
    available --> native
    available --> spyware
```

Sources: [medusa.py:73-75](), [medusa.py:173-184](), [medusa.py:203-269](), [medusa.py:436-447](), [libraries/Modules.py]()

### Module Management Process

The module system follows a clear workflow:

1. **Loading Modules**: The framework scans the modules directory and loads all available modules
2. **Staging Modules**: The user selects which modules to use for the current analysis session
3. **Compiling Modules**: The framework combines all staged modules into a single JavaScript file
4. **Execution**: The compiled script is injected into the target application via Frida

The scratchpad module provides a special area for adding custom code snippets during an analysis session.

Sources: [medusa.py:203-269](), [medusa.py:173-184](), [medusa.py:436-447]()

## Native Library Handler

For analyzing native code within applications, Medusa provides the `nativeHandler` class that enables various operations:

```mermaid
graph LR
    subgraph "nativeHandler"
        constructor["Constructor"]
        getModules["getModules()<br>Enumerate Libraries"]
        loadLibrary["loadLibrary()<br>Force Load Library"]
        memops["memops()<br>Memory Operations"]
        dump["dump()<br>Memory Dumping"]
    end
    
    subgraph "Operations"
        enumerate["enumerate<br>Export Functions"]
        memory["memraw<br>Raw Memory Access"]
        read["read_memory()<br>Memory Reading"]
        write["write_memory()<br>Memory Writing"]
        scan["scan_memory()<br>Pattern Scanning"]
    end
    
    constructor --> getModules
    constructor --> loadLibrary
    constructor --> memops
    memops --> read
    memops --> write
    memops --> scan
    memops --> dump
    
    medusa["medusa.py<br>Parser Class"] --> constructor
    
    subgraph "Target Application"
        native_libs["Native Libraries"]
        memory_regions["Memory Regions"]
    end
    
    getModules --> native_libs
    enumerate --> native_libs
    memory --> memory_regions
    read --> memory_regions
    write --> memory_regions
    scan --> memory_regions
    dump --> memory_regions
```

The native handler supports multiple operations:
- Enumerating loaded libraries
- Listing exported functions
- Reading and writing memory
- Searching for patterns in memory
- Dumping memory regions

This component bridges the gap between the high-level analysis performed by Medusa's JavaScript modules and the low-level native code within applications.

Sources: [libraries/natives.py:16-481](), [medusa.py:241-333]()

## Database System for Analysis Results

For `mango.py`, the analysis results are stored in a SQLite database through the `apk_db` class:

```mermaid
graph TD
    subgraph "Database Components"
        db["apk_db<br>SQLite Database"]
        guava["Guava<br>Analysis Engine"]
        parser["parser (mango.py)"]
    end
    
    parser --> guava
    parser --> db
    guava --> db
    
    subgraph "Database Tables"
        application["Application<br>Main App Info"]
        permissions["Permissions"]
        activities["Activities"]
        services["Services"]
        providers["Providers"]
        receivers["Receivers"]
        alias["ActivityAlias"]
        filters["IntentFilters"]
        notes["Notes"]
        secrets["Secrets"]
    end
    
    db --- application
    db --- permissions
    db --- activities
    db --- services
    db --- providers
    db --- receivers
    db --- alias
    db --- filters
    db --- notes
    db --- secrets
    
    subgraph "Analysis Functions"
        fill_app["fill_application_attributes()"]
        fill_perms["fill_permissions()"]
        fill_acts["fill_activities()"]
        fill_servs["fill_services()"]
        fill_provs["fill_providers()"]
        fill_recvs["fill_receivers()"]
        fill_alias["fill_activity_alias()"]
        fill_intents["fill_intent_filters()"]
        fill_secrets["fill_secrets()"]
    end
    
    guava --> fill_app
    guava --> fill_perms
    guava --> fill_acts
    guava --> fill_servs
    guava --> fill_provs
    guava --> fill_recvs
    guava --> fill_alias
    guava --> fill_intents
    guava --> fill_secrets
    
    fill_app --> application
    fill_perms --> permissions
    fill_acts --> activities
    fill_servs --> services
    fill_provs --> providers
    fill_recvs --> receivers
    fill_alias --> alias
    fill_intents --> filters
    fill_secrets --> secrets
```

The database system enables:
- Storage of application metadata and components
- Tracking of security-relevant details like permissions and exported components
- Queries to identify potential security issues or entry points
- Persistence of analysis results for future reference

Sources: [libraries/db.py:1-209](), [libraries/libguava.py:68-391](), [libraries/libmango.py:220-244]()

## Frida Integration

The core of Medusa's dynamic analysis capabilities is its integration with Frida, which enables runtime instrumentation of applications.

```mermaid
sequenceDiagram
    participant User
    participant Medusa as "medusa.py Parser Class"
    participant ModManager as "ModuleManager"
    participant Frida
    participant App as "Target Application"
    
    User->>Medusa: add/use modules
    User->>Medusa: compile
    Medusa->>ModManager: compile()
    ModManager-->>Medusa: JavaScript code
    Medusa->>Medusa: Write to agent.js
    
    User->>Medusa: run [package]
    alt spawn process
        Medusa->>Frida: spawn(package)
        Frida-->>Medusa: process ID
    else attach to running process
        Medusa->>Frida: attach(pid)
    end
    
    Medusa->>Frida: create_script(agent.js)
    Frida->>App: Inject instrumentation
    App-->>Frida: Events/callbacks
    Frida-->>Medusa: Messages
    Medusa->>User: Display results
```

Key aspects of Frida integration:
- Compiled modules are converted to JavaScript code that Frida can execute
- Frida can either spawn a new process for the application or attach to a running one
- Communication between Medusa and the instrumented application happens through Frida's messaging system
- Instrumentation can monitor, modify, or extend application behavior at runtime

Sources: [medusa.py:203-269](), [medusa.py:622-702]()

## Component Interaction Across Platforms

Medusa supports both Android and iOS platforms through specialized implementations:

| Feature | Android Support (medusa.py) | iOS Support (medusa_ios.py) |
|---------|----------------------------|----------------------------|
| Module System | Full support with Android-specific modules | Dedicated iOS modules with `.imed` extension |
| Native Analysis | Complete support for native library analysis | Basic support for native code |
| Device Interaction | Uses ADB for device communication | Uses direct Frida connection |
| UI Framework | CMD2-based interactive CLI | CMD2-based interactive CLI |
| Core Libraries | Full suite including natives, module management | Subset focused on iOS specifics |

The system includes platform-specific JavaScript core files (`android_core.js` vs `ios_core.js`) that provide the foundation for each platform's instrumentation capabilities.

Sources: [medusa.py:1-51](), [medusa_ios.py:1-51](), [medusa.py:140-156](), [medusa_ios.py:140-156]()

## Integration with External Tools

Medusa integrates with various external tools to enhance its functionality:

```mermaid
graph LR
    subgraph "Medusa Framework"
        medusa["medusa.py"]
        mango["mango.py"]
    end
    
    subgraph "External Dependencies"
        frida["Frida"]
        adb["ADB"]
        apktool["APKTool"]
        trufflehog["TruffleHog"]
        jdb["JDB"]
        zipalign["ZipAlign"]
        apksigner["APKSigner"]
    end
    
    medusa --> frida
    medusa --> adb
    
    mango --> adb
    mango --> apktool
    mango --> trufflehog
    mango --> jdb
    mango --> zipalign
    mango --> apksigner
    
    subgraph "Target Environment"
        device["Mobile Device"]
        apps["Applications"]
    end
    
    frida -.-> device
    adb -.-> device
    device --> apps
```

Medusa and Mango leverage these external tools to:
- Instrument applications at runtime (Frida)
- Communicate with devices (ADB)
- Unpack and analyze APK files (APKTool)
- Detect secrets in application code (TruffleHog)
- Debug application processes (JDB)
- Modify and sign application packages (ZipAlign, APKSigner)

Sources: [libraries/libmango.py:38-94](), [mango.py:22-37]()

## Conclusion

The core components of the Medusa framework work together to provide a comprehensive system for dynamic analysis of mobile applications. The modular design allows for extensibility while the tight integration with tools like Frida enables powerful runtime analysis capabilities.

For detailed information about specific components, refer to the dedicated pages:
- For more on medusa.py, see [medusa.py - Dynamic Analysis Framework](#2.1)
- For more on mango.py, see [mango.py - APK Analysis Tool](#2.2)
- For more on native library analysis, see [Native Library Analysis](#2.3)

---

# Page: medusa.py - Dynamic Analysis Framework

# medusa.py - Dynamic Analysis Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [mango](mango)
- [medusa](medusa)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)
- [utils/busybox.sh](utils/busybox.sh)

</details>



## Overview

The Medusa Dynamic Analysis Framework is the core component of the Medusa project, providing comprehensive capabilities for analyzing and manipulating Android and iOS applications at runtime. It serves as the primary interface for runtime inspection, method hooking, and behavior monitoring of mobile applications. For information about analyzing APK files statically, see [mango.py - APK Analysis Tool](#2.2).

Medusa.py leverages Frida for dynamic instrumentation, allowing security researchers and analysts to:

- Intercept and modify method calls
- Monitor sensitive API usage
- Bypass security controls like SSL pinning
- Analyze native libraries
- Inspect application memory

This document explains the architecture, components, and usage of the medusa.py framework specifically.

Sources: [medusa.py:3-35](), [README.md:110-136]()

## Architecture

Medusa follows a modular architecture designed for flexibility and extensibility. The system employs a command-line interface that allows users to load, stage, and execute various analysis modules.

```mermaid
flowchart TD
    subgraph "Core Architecture"
        CLI["Command Line Interface (Parser)"] --> ModuleManager
        ModuleManager --> ScriptCompiler["Script Compiler"]
        ScriptCompiler --> FridaInterface["Frida Integration"]
        FridaInterface --> TargetApplication["Target Application"]
        CLI --> NativeHandler["Native Library Handler"]
        NativeHandler --> MemoryOperations["Memory Operations"]
    end

    subgraph "Module System"
        ModuleManager --> AvailableModules["Available Modules"]
        ModuleManager --> StagedModules["Staged Modules"]
        StagedModules --> ScriptCompiler
    end

    subgraph "Execution Flow"
        User["User"] -- "Commands" --> CLI
        TargetApplication -- "Results" --> User
    end
```

The system starts with user input through the command-line interface. The commands are processed by the Parser class, which delegates to appropriate handlers like the ModuleManager or NativeHandler. The ModuleManager compiles staged modules into a single JavaScript file that is injected into the target application via Frida.

Sources: [medusa.py:56-85](), [medusa.py:132-170]()

## Core Components

### Parser Class

The `Parser` class, which extends `cmd2.Cmd`, serves as the primary command interface. It manages:

- Device connections
- Package enumeration
- Module staging and compilation
- Frida sessions
- Command processing

```mermaid
classDiagram
    class Parser {
        +base_directory
        +snippets[]
        +packages[]
        +system_libraries[]
        +app_libraries[]
        +app_info{}
        +device
        +modManager
        +do_add()
        +do_compile()
        +do_hook()
        +do_run()
        +do_list()
        +do_libs()
        +do_loaddevice()
        +do_reload()
    }
    Parser --> ModuleManager
    Parser --> nativeHandler
    Parser --> FridaSession
```

The Parser maintains the state of the current analysis session, including the connected device, loaded applications, and staged modules.

Sources: [medusa.py:56-85](), [medusa.py:172-450]()

### Module Manager

The `ModuleManager` handles the loading, staging, and compilation of analysis modules. Modules in Medusa are stored as `.med` files, which contain JavaScript code and metadata.

```mermaid
flowchart LR
    subgraph "Module Management"
        ModuleManager["ModuleManager"] --> AvailableMods["Available Modules"]
        ModuleManager --> StagedMods["Staged Modules"]
        AvailableMods -- "stage()" --> StagedMods
        StagedMods -- "unstage()" --> AvailableMods
        StagedMods -- "compile()" --> CompiledScript["agent.js"]
    end

    subgraph "Module Categories"
        AvailableMods --> Encryption["Encryption Modules"]
        AvailableMods --> Web["Web Modules"]
        AvailableMods --> FileSystem["File System Modules"]
        AvailableMods --> Spyware["Spyware Detection Modules"]
        AvailableMods --> Native["Native Code Modules"]
    end
```

The ModuleManager provides methods for finding, staging, and unstaging modules, as well as compiling staged modules into a single Frida script.

Sources: [medusa.py:75](), [medusa.py:180-214]()

### Native Handler

The `nativeHandler` class manages operations related to native libraries, including:

- Enumerating loaded libraries
- Listing exported functions
- Memory operations (read, write, search, dump)
- Loading libraries manually

```mermaid
flowchart TB
    subgraph "Native Library Analysis"
        nativeHandler["nativeHandler"] --> EnumerateModules["enumerateModules()"]
        nativeHandler --> EnumerateExports["enumerateExportsJs()"]
        nativeHandler --> MemOps["memops()"]
        nativeHandler --> MemRaw["memraw()"]
        nativeHandler --> LoadLibrary["loadLibrary()"]
    end
    
    EnumerateModules --> AppModules["App Libraries"]
    EnumerateModules --> SystemModules["System Libraries"]
    EnumerateExports --> ExportedFunctions["Exported Functions"]
    MemOps --> MemoryOperations["Memory Read/Write/Search"]
    MemRaw --> MemoryDump["Memory Dump"]
```

The Native Handler interacts with the target application's native libraries through Frida, allowing for in-depth analysis of native code.

Sources: [libraries/natives.py:16-477](), [medusa.py:297-315](), [medusa.py:740-782]()

## Command Interface Flow

The command interface in Medusa follows a specific flow from user input to action execution:

```mermaid
sequenceDiagram
    participant User
    participant Parser as "Parser (cmd2.Cmd)"
    participant ModuleManager
    participant ScriptCompiler as "Script Compiler"
    participant Frida
    participant App as "Target Application"
    
    User->>Parser: Input command
    Note over Parser: Command processing
    
    alt Module Management
        Parser->>ModuleManager: do_add/do_use/do_rem
        ModuleManager-->>Parser: Update staged modules
    else Compilation
        Parser->>ScriptCompiler: do_compile
        ScriptCompiler-->>Parser: Generate agent.js
    else Execution
        Parser->>Frida: do_run
        Frida->>App: Inject script
        App-->>Frida: Results
        Frida-->>Parser: Forward results
        Parser-->>User: Display output
    else Native Analysis
        Parser->>Parser: do_libs/do_enumerate
        Parser-->>User: Display libraries/functions
    end
```

This diagram demonstrates how user commands are processed through the Parser, delegated to appropriate components, and ultimately result in actions on the target application.

Sources: [medusa.py:172-489]()

## Module System

The module system is a key feature of Medusa, allowing for extensible and reusable analysis capabilities. Modules are stored as `.med` files with a specific structure:

```mermaid
flowchart TD
    ModuleFile["Module File (.med)"] --> Metadata["Metadata (JSON)"]
    ModuleFile --> Code["JavaScript Code"]
    
    Metadata --> Name["Module Name"]
    Metadata --> Description["Description"]
    Metadata --> Help["Help Text"]
    Metadata --> Author["Author"]
    
    Code --> Hooks["Frida Hooks"]
    Code --> Logic["Analysis Logic"]
    Code --> Output["Result Formatting"]
    
    subgraph "Module Management"
        ModuleManager["ModuleManager"] --> Load["load()"]
        ModuleManager --> Stage["stage()"]
        ModuleManager --> Unstage["unstage()"]
        ModuleManager --> Compile["compile()"]
    end
    
    Load --> ModuleFile
    Stage ---> StagedModules["Staged Modules"]
    StagedModules --> Compile
    Compile --> FinalScript["agent.js"]
```

Modules can be freely combined to create custom analysis configurations. The special "scratchpad" module allows for quick ad-hoc analysis scripts.

Sources: [medusa.py:180-214](), [medusa.py:304-328]()

## Dynamic Analysis Capabilities

### Method Hooking

Medusa provides several methods for hooking into application code:

```mermaid
flowchart LR
    subgraph "Method Hooking"
        HookCommand["hook Command"] --> JavaHook["Java Method Hooking"]
        HookCommand --> AllMethodsHook["All Methods of a Class"]
        HookCommand --> NativeHook["Native Method Hooking"]
        
        JavaHook --> OverloadResolution["Overload Resolution"]
        JavaHook --> ArgumentLogging["Argument Logging"]
        JavaHook --> ReturnValueLogging["Return Value Logging"]
        JavaHook --> Backtrace["Backtrace Generation"]
        
        NativeHook --> LibrarySelection["Library Selection"]
        NativeHook --> FunctionSelection["Function Selection"]
        NativeHook --> MemoryDumping["Memory Dumping"]
    end
```

Method hooking is the primary mechanism for analyzing runtime behavior. The `do_hook` command provides options for hooking Java methods, native methods, or all methods of a given class.

Sources: [medusa.py:583-666](), [medusa.py:667-703]()

### Native Library Analysis

Native library analysis capabilities include:

1. **Library Enumeration**: List all loaded libraries in a process
2. **Export Enumeration**: List exported functions from a specific library
3. **Memory Operations**: Read, write, search, and dump memory regions
4. **Force Loading**: Load libraries manually for analysis

```mermaid
flowchart TD
    subgraph "Native Analysis"
        NativeCommands["Native Analysis Commands"] --> LibsCommand["libs Command"]
        NativeCommands --> EnumerateCommand["enumerate Command"]
        NativeCommands --> LoadCommand["load Command"]
        NativeCommands --> MemOpsCommand["memops Command"]
        
        LibsCommand --> SystemLibs["System Libraries"]
        LibsCommand --> AppLibs["Application Libraries"]
        
        EnumerateCommand --> ExportedFunctions["Exported Functions"]
        
        MemOpsCommand --> ReadMemory["Read Memory"]
        MemOpsCommand --> WriteMemory["Write Memory"]
        MemOpsCommand --> SearchMemory["Search Memory"]
        MemOpsCommand --> DumpMemory["Dump Memory"]
    end
```

These capabilities allow for in-depth analysis of an application's native components.

Sources: [medusa.py:740-782](), [libraries/natives.py:45-237](), [libraries/natives.py:238-312]()

## Frida Integration

Medusa integrates tightly with Frida for dynamic instrumentation:

```mermaid
flowchart TB
    subgraph "Frida Integration"
        RunCommand["run Command"] --> SpawnMode["Spawn Mode (-f)"]
        RunCommand --> AttachMode["Attach Mode"]
        RunCommand --> PIDMode["PID Mode (-p)"]
        
        SpawnMode --> FridaSession["Frida Session"]
        AttachMode --> FridaSession
        PIDMode --> FridaSession
        
        FridaSession --> ScriptInjection["Script Injection"]
        ScriptInjection --> HookCallbacks["Hook Callbacks"]
        HookCallbacks --> ResultDisplay["Result Display"]
    end
```

The `do_run` command establishes a Frida session with the target application, either by spawning a new instance, attaching to a running instance, or connecting to a specific process ID.

Sources: [medusa.py:369-424](), [medusa.py:857-941]()

## Common Workflows

### Basic Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant Medusa
    participant App
    
    User->>Medusa: loaddevice
    Medusa-->>User: Device loaded
    
    User->>Medusa: list -3
    Medusa-->>User: List of 3rd party apps
    
    User->>Medusa: use ssl_pinning/multiple_bypass
    Medusa-->>User: Module staged
    
    User->>Medusa: use http_communications/okhttp3_logging
    Medusa-->>User: Module staged
    
    User->>Medusa: compile
    Medusa-->>User: Script compiled
    
    User->>Medusa: run -f com.example.app
    Medusa->>App: Start app with Frida
    App-->>Medusa: Hooks triggered
    Medusa-->>User: Display results
```

This workflow shows the typical process of setting up an analysis session with SSL pinning bypass and HTTP logging.

Sources: [medusa.py:163-170](), [README.md:114-136]()

### Native Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant Medusa
    participant App
    
    User->>Medusa: loaddevice
    Medusa-->>User: Device loaded
    
    User->>Medusa: libs -j com.example.app
    Medusa->>App: Get app libraries
    Medusa-->>User: Display app libraries
    
    User->>Medusa: enumerate com.example.app libexample.so
    Medusa->>App: Get exported functions
    Medusa-->>User: Display exported functions
    
    User->>Medusa: memops com.example.app libexample.so
    Medusa->>App: Memory operations interface
    User->>Medusa: r@1000
    Medusa->>App: Read memory at offset 0x1000
    Medusa-->>User: Display memory contents
```

This workflow demonstrates analyzing native libraries within an application.

Sources: [medusa.py:740-782](), [libraries/natives.py:88-114]()

## Extensibility

Medusa is designed to be extensible through its module system. Users can create custom modules for specific analysis needs.

### Creating Custom Modules

Custom modules can be created as `.med` files with the following structure:

| Section | Description |
|---------|-------------|
| Metadata | JSON object with module information (name, description, help, author) |
| Code | JavaScript code for Frida hooks and analysis logic |

The ModuleManager automatically loads modules from the modules directory and makes them available for use.

Sources: [README.md:161-162]()

## Integration with Mobile Devices

Medusa integrates with mobile devices primarily through ADB (for Android) and Frida:

```mermaid
flowchart LR
    subgraph "Host Machine"
        MedusaFramework["Medusa Framework"] --> DeviceController["Device Controller"]
        DeviceController --> ADB["ADB Interface"]
        DeviceController --> FridaClient["Frida Client"]
    end
    
    subgraph "Mobile Device"
        ADB --> AndroidDevice["Android Device"]
        FridaClient --> FridaServer["Frida Server"]
        FridaServer --> Applications["Target Applications"]
    end
```

The `loaddevice` command establishes a connection to a device, allowing subsequent commands to interact with that device.

Sources: [medusa.py:285-305]()

## Command Reference

The following table summarizes key medusa.py commands:

| Command | Description |
|---------|-------------|
| `loaddevice` | Load or select a device for analysis |
| `list [-a, -s, -3]` | List applications on the device (all, system, or 3rd-party) |
| `use [module]` | Stage a module for use |
| `add [path]` | Add a module from a specific path |
| `rem [module]` | Remove a staged module |
| `show [option]` | Show available or staged modules |
| `compile` | Compile staged modules into agent.js |
| `run [options] [package]` | Run analysis on a target application |
| `hook [options]` | Hook methods or classes |
| `jtrace [method]` | Print stack trace of a method |
| `libs [options] [package]` | List loaded libraries |
| `enumerate [package] [lib]` | Enumerate exported functions |
| `memops [package] [lib]` | Perform memory operations |
| `export [filename]` | Export current session for later use |

Sources: [medusa.py:470-595]()

## Conclusion

Medusa.py provides a comprehensive framework for dynamic analysis of Android and iOS applications. Its modular design allows for flexible and extensible analysis capabilities, while its integration with Frida enables powerful runtime instrumentation. The command-line interface provides an intuitive way to build analysis scripts and interact with target applications.

By combining various modules, users can create sophisticated analysis setups tailored to specific research needs, from security testing to reverse engineering.

---

# Page: mango.py - APK Analysis Tool

# mango.py - APK Analysis Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/db.py](libraries/db.py)
- [libraries/libguava.py](libraries/libguava.py)
- [libraries/libmango.py](libraries/libmango.py)
- [libraries/xmlUtils.py](libraries/xmlUtils.py)
- [mango](mango)
- [mango.py](mango.py)
- [medusa](medusa)
- [utils/busybox.sh](utils/busybox.sh)

</details>



## Overview

Mango is a specialized APK analysis tool within the Medusa framework, providing capabilities for static analysis, component extraction, and security assessment of Android applications. Unlike the dynamic analysis focus of [medusa.py](#2.1), Mango operates primarily through static analysis techniques, extracting information from APK files and providing an interactive interface for exploring application structure and security configurations.

The tool stores extracted information in a SQLite database, allowing for persistent sessions and detailed queries of application components. Mango also integrates device interaction capabilities, enabling users to install applications, modify proxy settings, and execute various commands on connected Android devices.

```mermaid
graph TD
    subgraph "Mango System Architecture"
        mango["mango.py - Main CLI"]
        libmango["libmango.py - Command Implementation"]
        libguava["libguava.py - APK Analysis"]
        db["db.py - Database Operations"]
        xmlUtils["xmlUtils.py - XML Parsing"]
        libadb["libadb.py - Device Communication"]
    end

    subgraph "External Dependencies"
        androguard["Androguard Library"]
        adb["ADB Client"]
        sqlite["SQLite Database"]
        apktool["ApkTool"]
        zipalign["zipalign Tool"]
        apksigner["apksigner Tool"]
    end

    subgraph "Targets"
        device["Android Device"]
        apk["APK Files"]
    end

    mango --> libmango
    libmango --> libguava
    libmango --> libadb
    libmango --> db
    libguava --> androguard
    libguava --> xmlUtils
    libadb --> adb
    db --> sqlite
    
    libmango --> adb
    libmango --> apktool
    libmango --> zipalign
    libmango --> apksigner

    adb <--> device
    libguava --> apk
```

Sources: [mango.py:1-112](), [libraries/libmango.py:1-189]()

## Core Components

Mango consists of several key components that work together to provide its functionality:

1. **mango.py**: The main entry point that initializes the session and sets up the interactive CLI.
2. **libmango.py**: Contains the implementation of the command-line interface and all available commands.
3. **libguava.py**: Handles the core APK analysis functionality, extracting information from APKs.
4. **db.py**: Manages the SQLite database where analysis results are stored.
5. **libadb.py**: Provides communication with connected Android devices.
6. **xmlUtils.py**: Utilities for parsing XML data from APKs.

```mermaid
sequenceDiagram
    participant User
    participant Mango as "mango.py"
    participant Parser as "parser class (libmango)"
    participant Guava as "Guava class (libguava)"
    participant DB as "apk_db class (db.py)"
    participant Device as "Android Device"

    User->>Mango: Start mango tool
    Mango->>User: Display interactive menu
    User->>Mango: Select session option
    Mango->>DB: Initialize database
    Mango->>Guava: Initialize analysis engine
    Mango->>Parser: Initialize command parser
    Parser->>Device: Connect to device
    User->>Parser: Input commands
    
    alt Import APK
        Parser->>Guava: analyze_apk(path)
        Guava->>DB: Store analysis results
    else Device Command
        Parser->>Device: Execute ADB command
        Device->>Parser: Return result
    else Query Data
        Parser->>DB: Execute database query
        DB->>Parser: Return query results
    end
    
    Parser->>User: Display results
```

Sources: [mango.py:64-65](), [libraries/libmango.py:187-246]()

## Database Structure

Mango stores APK analysis results in a SQLite database with the following schema:

| Table | Purpose | Key Fields |
|-------|---------|------------|
| Application | General APK information | sha256, name, packageName, versionCode, versionName, manifest |
| Permissions | App permissions | permission, type, description |
| Activities | Activity components | name, enabled, exported, permission |
| Services | Service components | name, enabled, exported, permission |
| Providers | Content providers | name, exported, authorities |
| Receivers | Broadcast receivers | name, exported, permission |
| ActivityAlias | Activity aliases | name, exported, targetActivity |
| IntentFilters | Intent filter data | componentName, actionList, categoryList, dataList |
| Notes | User notes about APKs | index, app_sha256, note |
| Secrets | Extracted secrets | app_sha256, secret |

Sources: [libraries/db.py:14-33]()

## Key Features

### Static APK Analysis

Mango provides comprehensive static analysis of APK files, extracting information such as:

- Package details (name, version, etc.)
- Component lists (activities, services, receivers, providers)
- Permission usage and declarations
- Intent filters and deep links
- Framework detection (React Native, Flutter, etc.)
- Tampering detection

The analysis is performed primarily through the `full_analysis` method in the Guava class:

```mermaid
flowchart TD
    start["Import APK"] --> sha["Calculate SHA256"]
    sha --> parse["Parse APK with Androguard"]
    parse --> ext_manifest["Extract Manifest"]
    ext_manifest --> app_attrib["Parse Application Attributes"]
    app_attrib --> fill_db["Fill Database Tables"]
    
    fill_db --> permissions["Extract Permissions"]
    fill_db --> activities["Extract Activities"]
    fill_db --> services["Extract Services"]
    fill_db --> providers["Extract Content Providers"]
    fill_db --> receivers["Extract Broadcast Receivers"]
    fill_db --> aliases["Extract Activity Aliases"]
    fill_db --> intents["Extract Intent Filters"]
    fill_db --> framework["Detect Framework"]
    fill_db --> tampering["Check for Tampering"]
    fill_db --> secrets["Extract Secrets"]
    
    secrets --> complete["Analysis Complete"]
```

Sources: [libraries/libguava.py:315-344](), [libraries/libmango.py:460-494]()

### Security-Focused Features

Mango includes several features specifically designed for security assessment:

1. **Exported Component Analysis**: Identifies components that are exposed to other applications.
2. **Deep Link Analysis**: Extracts and tests deep links that could be entry points to the application.
3. **SSL Certificate Installation**: Helps with setting up a Burp certificate for SSL inspection.
4. **APK Patching**: Can modify APKs to make them debuggable.
5. **Proxy Configuration**: Easily sets device proxy settings for traffic interception.
6. **Secret Detection**: Uses TruffleHog to identify potential secrets in the APK.

Sources: [libraries/libmango.py:413-436](), [libraries/libmango.py:568-594](), [libraries/libmango.py:696-717](), [libraries/libmango.py:754-788]()

### Device Interaction

Mango provides extensive device interaction capabilities through ADB:

- Installing and uninstalling applications
- Starting activities and services
- Capturing screenshots
- Setting proxy configurations
- Monitoring application logs
- Debugging with JDWP
- Extracting installed applications
- Installing the Medusa agent for enhanced functionality

```mermaid
flowchart LR
    subgraph "Mango Tool"
        commands["Command Parser"]
    end
    
    subgraph "Device Operations"
        install["Install APK"]
        uninstall["Uninstall App"]
        start["Start Component"]
        proxy["Set Proxy"]
        logcat["View Logs"]
        pull["Extract APK"]
        debug["Debug App"]
        screencap["Take Screenshot"]
    end
    
    subgraph "Android Device"
        device["Device Filesystem"]
        apps["Installed Apps"]
        network["Network Settings"]
    end
    
    commands --> install & uninstall & start & proxy & logcat & pull & debug & screencap
    
    install --> apps
    uninstall --> apps
    start --> apps
    proxy --> network
    logcat --> apps
    pull --> apps
    debug --> apps
    screencap --> device
```

Sources: [libraries/libmango.py:496-511](), [libraries/libmango.py:608-651](), [libraries/libmango.py:790-822]()

## Command Interface

Mango uses a command-line interface with numerous commands for different tasks. The most important commands include:

| Command | Description | Example |
|---------|-------------|---------|
| `import` | Import an APK for analysis | `import /path/to/app.apk` |
| `load` | Load a previously analyzed app | `load com.example.app` |
| `show` | Display information about components | `show activities -e` |
| `search` | Search for strings in the APK | `search password` |
| `pull` | Extract an app from a device | `pull com.example.app` |
| `install` | Install an APK to a device | `install /path/to/app.apk` |
| `patch` | Make an APK debuggable | `patch /path/to/app.apk` |
| `proxy` | Configure device proxy settings | `proxy set 192.168.1.100:8080` |
| `deeplink` | Test a deep link on the device | `deeplink myapp://example` |
| `start` | Launch an activity | `start .MainActivity` |
| `logcat` | View application logs | `logcat com.example.app` |

Sources: [libraries/libmango.py:60-184]()

## Workflow Examples

### Basic APK Analysis

```mermaid
sequenceDiagram
    participant User
    participant Mango
    participant Database
    
    User->>Mango: Start mango tool
    Mango->>User: Interactive prompt
    User->>Mango: import /path/to/app.apk
    Mango->>Database: Store extracted information
    User->>Mango: show info
    Mango->>Database: Query application info
    Mango->>User: Display basic app info
    User->>Mango: show activities -e
    Mango->>Database: Query exported activities
    Mango->>User: Display exported activities
    User->>Mango: show exposure
    Mango->>Database: Query security-relevant components
    Mango->>User: Display security analysis
```

Sources: [libraries/libmango.py:460-494]()

### Device Interaction

```mermaid
sequenceDiagram
    participant User
    participant Mango
    participant Device
    
    User->>Mango: Start mango tool
    Mango->>User: Interactive prompt
    User->>Mango: pull com.example.app
    Mango->>Device: Extract APK
    Device->>Mango: Return APK file
    User->>Mango: import base.apk
    Mango->>User: Analysis complete
    User->>Mango: patch base.apk
    Mango->>User: Debuggable APK created
    User->>Mango: install debuggable.apk
    Mango->>Device: Install patched APK
    User->>Mango: start .MainActivity
    Mango->>Device: Launch activity
    User->>Mango: logcat com.example.app
    Mango->>Device: Capture logs
    Device->>Mango: Stream logs
    Mango->>User: Display logs
```

Sources: [libraries/libmango.py:790-822](), [libraries/libmango.py:496-511](), [libraries/libmango.py:152-159]()

## Integration with Medusa Framework

Mango complements the dynamic analysis capabilities of medusa.py by providing static analysis and device interaction features. A typical workflow might involve:

1. Using Mango to analyze an APK and identify interesting components
2. Patching the APK to make it debuggable
3. Installing the patched APK on a device
4. Using Medusa for dynamic analysis and hooking

```mermaid
flowchart TD
    subgraph "Medusa Framework Workflow"
        static["Static Analysis with Mango"]
        prepare["Prepare APK (patch)"]
        install["Install on Device"]
        dynamic["Dynamic Analysis with Medusa"]
        report["Security Assessment"]
    end
    
    static --> prepare
    prepare --> install
    install --> dynamic
    dynamic --> report
    
    static -..-> |"Results inform"| dynamic
```

Sources: [libraries/libmango.py:696-717](), [mango.py:54-65]()

## Conclusion

Mango is a powerful tool for Android APK analysis within the Medusa framework, offering comprehensive static analysis capabilities and device interaction features. It enables security researchers to extract information from APKs, identify potential security issues, and prepare applications for dynamic analysis with medusa.py.

The session-based workflow and SQLite database storage provide persistence across analysis sessions, making it easy to revisit previous analyses and build on existing findings. Combined with its extensive command set, Mango serves as an essential component in the Android application security testing toolkit.

---

# Page: Native Library Analysis

# Native Library Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/APKEnum.py](libraries/APKEnum.py)
- [libraries/js/android_core.js](libraries/js/android_core.js)
- [libraries/js/beautifiers.js](libraries/js/beautifiers.js)
- [libraries/js/globals.js](libraries/js/globals.js)
- [libraries/js/ios_core.js](libraries/js/ios_core.js)
- [libraries/js/memops.js](libraries/js/memops.js)
- [libraries/js/native.js](libraries/js/native.js)
- [libraries/js/strace.js](libraries/js/strace.js)
- [libraries/js/utils.js](libraries/js/utils.js)
- [libraries/libadb.py](libraries/libadb.py)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [libraries/soc_server.py](libraries/soc_server.py)

</details>



## Purpose and Scope

This page documents the native library analysis capabilities in Medusa. These features allow you to inspect, manipulate, and analyze native libraries (`.so` files) in Android applications. This functionality is particularly valuable for security researchers examining apps with native code components, understanding JNI interactions, and investigating memory-related behavior.

For information about JNI and Native Code Analysis techniques, see [JNI and Native Code Analysis](#4.5).

## Architecture Overview

```mermaid
flowchart TD
    subgraph "Medusa Framework"
        MedusaCore["medusa.py"] --- NativeHandler["nativeHandler Class"]
    end
    
    subgraph "Native Analysis Components"
        NativeHandler --- JSEngines["JavaScript Engines"]
        JSEngines --- NativeJS["native.js"]
        JSEngines --- MemopsJS["memops.js"]
    end
    
    subgraph "Target Application"
        FridaServer["Frida Server"]
        NativeLibs["Native Libraries (.so)"]
        JavaCode["Java Code"]
    end
    
    MedusaCore --> FridaServer
    FridaServer --> NativeLibs
    FridaServer --> JavaCode
    NativeJS --> NativeLibs
    MemopsJS --> NativeLibs
```

The native library analysis in Medusa is implemented through a combination of Python and JavaScript components that leverage Frida for dynamic instrumentation. The `nativeHandler` class in `libraries/natives.py` serves as the primary interface for native analysis operations, while the JavaScript files (`native.js` and `memops.js`) are injected into the target process to perform the actual analysis tasks.

Sources: [libraries/natives.py:16-481](), [libraries/js/native.js:1-60](), [libraries/js/memops.js:1-28]()

## Key Components

```mermaid
classDiagram
    class nativeHandler {
        +base_directory: str
        +modules: list
        +device: FridaDevice
        +script: FridaScript
        +getModules(package, force)
        +loadLibrary(package, libname)
        +memops(line)
        +memraw(line, autodump)
        +dump(session, lib, free, base_address, size, package_name)
        +read_memory(offset, script, session, codejs, prolog, epilog, payload, prompt, free, size)
        +write_memory(offset, script, session, codejs, prolog, epilog, payload, bytes)
        +scan_memory(lib, pattern, session, script)
    }
    
    class JSNative {
        +enumerateModules()
        +enumerateExportsJs(libname)
    }
    
    class JSMemops {
        +memorydump(address, size)
        +moduleaddress(lib)
    }
    
    nativeHandler --> JSNative: injects
    nativeHandler --> JSMemops: injects
```

### nativeHandler Class

The `nativeHandler` class in `libraries/natives.py` is the main Python component that interfaces with Frida to provide native analysis capabilities. It contains methods for module enumeration, library loading, and memory operations.

Sources: [libraries/natives.py:16-30]()

### JavaScript Engines

Two JavaScript files are used by the `nativeHandler` class:

1. **native.js**: Provides functions for enumerating modules and exports
2. **memops.js**: Provides functions for memory-related operations like dumping and addressing

Sources: [libraries/js/native.js:1-60](), [libraries/js/memops.js:1-28]()

## Native Library Analysis Features

### Native Module Enumeration

One of the primary features is the ability to enumerate all native libraries loaded in an application.

```mermaid
sequenceDiagram
    participant User
    participant NativeHandler as "nativeHandler"
    participant Frida
    participant App as "Target App"
    
    User->>NativeHandler: getModules(package, force)
    NativeHandler->>Frida: spawn/attach to process
    Frida->>App: Inject native.js
    App->>Frida: Return loaded modules
    Frida->>NativeHandler: Forward module information
    NativeHandler->>User: Return module list
```

This feature allows users to discover what native libraries are loaded in the application, which is essential for targeting specific libraries for further analysis.

**Usage:**
```
medusa> natives getmodules com.example.app
```

Sources: [libraries/natives.py:87-113](), [libraries/js/native.js:46-56]()

### Native Export Enumeration

Once a native library is identified, you can enumerate its exported functions.

```mermaid
sequenceDiagram
    participant User
    participant NativeHandler as "nativeHandler"
    participant FridaScript as "Frida Script"
    participant Library as "Native Library"
    
    User->>NativeHandler: Export enumeration for specific library
    NativeHandler->>FridaScript: Create script with native.js
    FridaScript->>Library: Call enumerateExportsJs(libname)
    Library->>FridaScript: Return exported functions
    FridaScript->>NativeHandler: Forward export information
    NativeHandler->>User: Display exports
```

This feature allows you to discover the API surface of a native library, which is crucial for understanding what functionality the library provides and identifying potential hooks.

**Usage:**
```
medusa> natives exports com.example.app libnative.so
```

Sources: [libraries/js/native.js:20-44]()

### Memory Operations

Medusa provides several memory-related operations for analyzing native libraries:

#### Memory Inspection (memops)

The `memops` command allows for inspecting, reading, writing, and scanning memory of a loaded native library.

```mermaid
flowchart TD
    Start["memops command"] --> Attach["Attach to process"]
    Attach --> FindModule["Find module by name"]
    FindModule --> InteractivePrompt["Display interactive prompt"]
    
    InteractivePrompt --> Read["r@offset: Read memory"]
    InteractivePrompt --> Write["w@offset: Write memory"]
    InteractivePrompt --> Scan["scan: Pattern scan"]
    InteractivePrompt --> Dump["dump: Dump library"]
    InteractivePrompt --> Exit["e: Exit"]
    
    Read --> DisplayMemory["Display memory dump"]
    DisplayMemory --> InteractivePrompt
    
    Write --> ModifyMemory["Modify memory"]
    ModifyMemory --> InteractivePrompt
    
    Scan --> SearchPattern["Search for pattern"]
    SearchPattern --> DisplayMatches["Display matches"]
    DisplayMatches --> InteractivePrompt
    
    Dump --> DumpLibrary["Dump library to file"]
    DumpLibrary --> InteractivePrompt
```

The `memops` command provides an interactive interface for memory operations on a specific library. It allows you to:

- Read memory at specific offsets
- Write to memory at specific offsets
- Scan memory for patterns
- Dump the entire library to a file

**Usage:**
```
medusa> natives memops com.example.app libnative.so
```

Sources: [libraries/natives.py:238-311]()

#### Raw Memory Operations (memraw)

The `memraw` command allows for raw memory operations on specific memory regions, regardless of library boundaries.

```mermaid
sequenceDiagram
    participant User
    participant NativeHandler as "nativeHandler"
    participant MemOps as "memops.js"
    participant Memory as "Process Memory"
    
    User->>NativeHandler: memraw command
    NativeHandler->>Memory: Specify memory region (base address, size)
    User->>NativeHandler: Read/dump operations
    NativeHandler->>MemOps: Execute memory operation
    MemOps->>Memory: Access memory region
    Memory->>MemOps: Return memory data
    MemOps->>NativeHandler: Return results
    NativeHandler->>User: Display results/Save dump
```

This feature is particularly useful when you need to examine or dump memory that isn't part of a specific library, such as dynamically allocated memory or memory mapped by the application.

**Usage:**
```
medusa> natives memraw com.example.app [pid] [base_address] [size]
```

Sources: [libraries/natives.py:141-237]()

### Memory Dumping

Both `memops` and `memraw` commands support dumping memory to a file for further analysis.

```mermaid
flowchart TD
    Start["dump command"] --> Check["Check parameters"]
    Check --> IsLibrary{"Is library dump?"}
    
    IsLibrary -->|Yes| GetModule["Get module address"]
    IsLibrary -->|No| GetMemory["Get memory range"]
    
    GetModule --> DumpMem["Dump memory"]
    GetMemory --> DumpMem
    
    DumpMem --> SaveFile["Save to file"]
    SaveFile --> End["Return file path"]
```

Memory dumps can be saved to files for offline analysis with other tools. This is particularly useful for extracting embedded data, analyzing cryptographic keys, or recovering assets from memory.

Sources: [libraries/natives.py:46-73](), [libraries/js/memops.js:1-28]()

## Usage Examples

### Enumerating Native Libraries

To enumerate all native libraries loaded in an application:

```
medusa> natives getmodules com.example.app
```

Output:
```
[i] Using device with id 0123456789ABCDEF
[i] Attaching to process com.example.app [pid:12345]
PID:12345
[+] Found libraries:
/data/app/com.example.app-1/lib/arm64/libnative.so
/system/lib64/libc.so
/system/lib64/libm.so
...
```

### Memory Operations

To start an interactive memory operations session on a specific library:

```
medusa> natives memops com.example.app libnative.so
```

This will provide an interactive prompt:
```
|(E)xit |r@offset |w@offset |⏎ |scan |(h)elp| dump|:
```

From this prompt, you can:

- Read memory: `r@1000`
- Write to memory: `w@1000`
- Scan memory: `scan`
- Dump library: `dump`

### Memory Pattern Scanning

To search for specific patterns in memory:

```
|(E)xit |r@offset |w@offset |⏎ |scan |(h)elp| dump|: scan
Enter a text or a byte array (see help for details): test
BYTES IN: 74 65 73 74
[i] Pattern found at: 0x7fb1c34c00 | Offset:6f200	74 65 73 74 00 00 00 00
```

You can search for either text strings or specific byte patterns, including using wildcards (`??`) for flexible pattern matching.

## Advanced Topics

### JNI Function Monitoring

The Native Library Analysis features also include capabilities for monitoring JNI function calls. The `jni_struct_array` in `libraries/js/globals.js` defines the structure of the JNI function table, which can be used to hook and monitor JNI calls.

```javascript
const jni_struct_array = ["reserved0","reserved1",...,"GetObjectRefType"]
```

This allows you to intercept interactions between Java and native code, providing insights into how the application uses native libraries.

Sources: [libraries/js/globals.js:16](), [libraries/js/android_core.js:223-243]()

### Native Memory Search Strategies

When searching for patterns in memory, you can use different approaches:

1. **Text search**: Search for ASCII strings directly
2. **Byte pattern**: Search for specific byte sequences
3. **Wildcard patterns**: Use `??` as wildcards in byte patterns for flexible matching

```
Enter a text or byte array (see help for details): bytes(DE 00 11 ?? ?? BE AF)
```

This example searches for a byte pattern where the 4th and 5th bytes can be any value.

Sources: [libraries/natives.py:292-306]()

## Relation to Other Components

The Native Library Analysis functionality in Medusa complements other features of the framework:

| Feature | Relation to Native Analysis |
|---------|------------------------------|
| Dynamic Code Loading Detection | Can identify when native libraries are dynamically loaded |
| Memory Dumping | Builds upon the memory operations capabilities |
| JNI and Native Code Analysis | Provides the foundation for analyzing native code behavior |
| Spyware Detection | Can identify suspicious behavior in native code |

Native library analysis is particularly valuable when analyzing applications that implement sensitive functionality in native code to evade detection or analysis at the Java level.

Sources: [README.md:191-193]()

## Summary

The Native Library Analysis capabilities in Medusa provide a comprehensive toolkit for examining, manipulating, and analyzing native libraries in Android applications. With features for enumerating modules and exports, inspecting and modifying memory, and dumping libraries, it offers security researchers powerful tools for understanding how applications use native code. These capabilities are essential for thorough security assessments, particularly for applications that implement sensitive functionality at the native level.

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/js/android_core.js](libraries/js/android_core.js)
- [libraries/js/beautifiers.js](libraries/js/beautifiers.js)
- [libraries/js/globals.js](libraries/js/globals.js)
- [libraries/js/ios_core.js](libraries/js/ios_core.js)
- [libraries/js/memops.js](libraries/js/memops.js)
- [libraries/js/native.js](libraries/js/native.js)
- [libraries/js/strace.js](libraries/js/strace.js)
- [libraries/js/utils.js](libraries/js/utils.js)
- [libraries/soc_server.py](libraries/soc_server.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



The Module System is the core extensibility framework of Medusa, enabling dynamic analysis capabilities through organized, reusable code components. It allows users to select, combine, and execute specific analysis modules against target applications, providing a modular approach to application monitoring and analysis. This page explains the overall architecture and workflow of the Module System, how modules are organized, and how they are processed for execution.

For information about creating your own custom modules, see [Creating Custom Modules](#3.2).

## Module System Architecture

The Module System uses a structured approach to manage analysis modules, with the ModuleManager as its central component.

```mermaid
graph TB
    subgraph "Module System Architecture"
        ModuleManager["ModuleManager"] --- ModuleCompiler["Module Compiler"]
        ModuleManager --- StagedModules["Staged Modules"]
        ModuleManager --- ModuleLoader["Module Loader"]
        StagedModules --- Scratchpad["Scratchpad Module"]
    end
    
    subgraph "Module Categories"
        Encryption["Encryption Modules"]
        WebView["WebView Modules"]
        FileSystem["File System Modules"]
        HTTP["HTTP Communication Modules"]
        IPC["IPC/Intent Modules"]
        Spyware["Spyware Detection Modules"]
        Memory["Memory Operation Modules"]
        Fragments["Fragment Modules"]
        Helpers["Helper Modules"]
        Native["Native Code Modules"]
    end
    
    ModuleLoader --> Encryption
    ModuleLoader --> WebView
    ModuleLoader --> FileSystem
    ModuleLoader --> HTTP
    ModuleLoader --> IPC
    ModuleLoader --> Spyware
    ModuleLoader --> Memory
    ModuleLoader --> Fragments
    ModuleLoader --> Helpers
    ModuleLoader --> Native
    
    subgraph "Execution Flow"
        Compilation["Agent Script Compilation"]
        Injection["Frida Injection"]
        Monitoring["Runtime Monitoring"]
    end
    
    ModuleCompiler --> Compilation
    Compilation --> Injection
    Injection --> Monitoring
```

Sources: [medusa.py:74-75](), [medusa.py:203-269]()

## Core Components

### ModuleManager

The ModuleManager is the central class that handles all aspects of module management, including:

- Loading modules from the filesystem
- Staging modules for compilation
- Compiling modules into a single JavaScript file
- Managing the scratchpad module

In the Medusa framework, an instance of ModuleManager is initialized as `modManager` in the main Parser class.

### Module Loader

The Module Loader component reads module files (typically with .med extension) from the modules directory and makes them available to the system. During initialization or when the `reload` command is executed, Medusa loads all available modules.

### Staged Modules

Staged modules are those that have been selected for compilation and execution. The staging system allows users to:

- Select which modules to include in the current analysis
- Arrange the order of module execution
- Remove modules from the execution list

### Module Compiler

The Module Compiler combines all staged modules into a single JavaScript file that Frida can inject into the target application. The compilation process:

1. Adds necessary JavaScript headers (globals.js, beautifiers.js, utils.js, android_core.js)
2. Wraps module code in a Java.perform() call
3. Adds error handling
4. Writes the combined script to `agent.js`

### Scratchpad Module

The Scratchpad is a special module that allows users to add temporary code without creating a full module file. It's defined at [medusa.py:44]() as:

```
scratchpad_module = 'modules/scratchpad.med'
```

It's particularly useful for quick tests or one-off analyses.

Sources: [medusa.py:74-75](), [medusa.py:44](), [medusa.py:306-317](), [medusa.py:573-584]()

## Module Workflow

The typical workflow for using modules in Medusa follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Medusa
    participant ModuleManager
    participant Frida
    participant App
    participant Console
    
    User->>Medusa: Execute medusa.py
    Medusa->>ModuleManager: Load modules
    User->>Medusa: Add module
    Medusa->>ModuleManager: Stage module
    User->>Medusa: Compile modules
    Medusa->>ModuleManager: Compile staged modules
    ModuleManager->>Medusa: Return JavaScript code
    User->>Medusa: Run script against app
    Medusa->>Frida: Create session
    Frida->>App: Attach to process
    Medusa->>Frida: Load compiled script
    Frida->>App: Inject script
    App->>Frida: Events/hook callbacks
    Frida->>Medusa: Forward data
    Medusa->>Console: Display results
    Medusa->>User: Interactive session
```

Sources: [medusa.py:132-167](), [medusa.py:173-184](), [medusa.py:203-269](), [medusa.py:369-424]()

## Module Structure

Modules in Medusa follow a standardized format, typically stored as `.med` files. Each module contains:

1. Metadata (name, description, category)
2. JavaScript code that will be executed in the target application
3. Optional configuration parameters

This structured approach allows Medusa to manage and combine modules efficiently.

## Module Categories

Modules are organized into categories based on their functionality:

| Category | Description | Example Functionality |
|----------|-------------|----------------------|
| Encryption | Modules for monitoring and analyzing encryption operations | Monitoring cryptographic API calls, key extraction |
| WebView | Modules for analyzing WebView components | JavaScript bridge monitoring, SSL pinning bypass |
| File System | Modules for monitoring file system operations | File access monitoring, data persistence analysis |
| HTTP Communications | Modules for intercepting network traffic | HTTPS interception, request/response analysis |
| IPC/Intents | Modules for monitoring inter-process communication | Intent monitoring, URI handling analysis |
| Spyware Detection | Modules for detecting potential spyware behavior | Camera/microphone access detection, location tracking |
| Memory Operations | Modules for memory-related operations | Memory dumping, pointer analysis |
| Fragments | Modules for analyzing Fragment components | Fragment lifecycle monitoring |
| Helper Modules | Utility modules for various tasks | Logging enhancements, debugging aids |
| Native Code | Modules for analyzing native code | JNI call monitoring, native library analysis |

Sources: [medusa.py:132-134](), [medusa.py:63]()

## Using Modules

### Adding and Staging Modules

To use modules in Medusa, you need to add them to the staging area. This is done with the `use` command:

```
use module_name
```

You can also add modules that aren't in the standard directories with the `add` command:

```
add /full/path/to/module
```

### Viewing Staged Modules

To view currently staged modules, use the `show mods` command:

```
show mods
```

To view available modules by category, use:

```
show mods category_name
```

### Removing Staged Modules

To remove a module from the staging area:

```
rem module_name
```

To clear all staged modules:

```
reset
```

### Compiling Modules

Once modules are staged, compile them into a single Frida script:

```
compile
```

You can add a delay to the execution with:

```
compile -t 1000  # 1000ms delay
```

Sources: [medusa.py:173-184](), [medusa.py:203-269](), [medusa.py:336-356](), [medusa.py:360-367](), [medusa.py:490-501]()

## Scratchpad Usage

The Scratchpad allows adding temporary code without creating a full module:

1. Use the `pad` command to open an editor
2. Add your JavaScript code
3. Save and close
4. Compile with other modules

Alternatively, you can add code directly to the scratchpad using other commands:

```
describe_java_class full.class.path  # Adds class inspection code
jtrace full.method.path              # Adds method tracing code
hook -f                              # Interactive method hooking
import snippet_name                  # Import a predefined snippet
```

Sources: [medusa.py:306-317](), [medusa.py:573-584](), [medusa.py:584-701]()

## Module Compilation Process

The module compilation process transforms the selected modules into a single Frida JavaScript file that will be injected into the target application. The compilation process:

1. Loads JavaScript utility files:
   - globals.js (global variables and constants)
   - beautifiers.js (output formatting utilities)
   - utils.js (general utility functions)
   - android_core.js (Android-specific functions)

2. Adds a delay if specified with the `-t` parameter

3. Wraps module code in a Java.perform() call

4. Compiles all staged modules in order

5. Adds error handling to catch and display exceptions

6. Writes the combined script to `agent.js`

This process creates a comprehensive script that encompasses all the functionality of the selected modules while maintaining proper initialization, error handling, and cleanup.

```mermaid
graph TD
    subgraph "Compilation Process"
        LoadUtils["Load Utility JS Files"]
        AddDelay["Add Optional Delay"]
        AddHeader["Add Java.perform() Wrapper"]
        CompileModules["Compile Staged Modules"]
        AddErrorHandling["Add Error Handling"]
        WriteScript["Write to agent.js"]
    end
    
    LoadUtils --> AddDelay
    AddDelay --> AddHeader
    AddHeader --> CompileModules
    CompileModules --> AddErrorHandling
    AddErrorHandling --> WriteScript
    
    subgraph "Utility Files"
        Globals["globals.js"]
        Beautifiers["beautifiers.js"]
        Utils["utils.js"] 
        Core["android_core.js"]
    end
    
    Globals --> LoadUtils
    Beautifiers --> LoadUtils
    Utils --> LoadUtils
    Core --> LoadUtils
```

Sources: [medusa.py:203-269](), [libraries/js/globals.js:1-48](), [libraries/js/beautifiers.js:1-35](), [libraries/js/utils.js:1-258](), [libraries/js/android_core.js:1-416]()

## Module Execution and Data Flow

After compilation, modules are executed through Frida injection into the target application. The data flow is as follows:

1. User initiates script execution with the `run` command
2. Medusa creates a Frida session with the target application
3. The compiled script is loaded into the session
4. Frida injects the script into the target application process
5. The script hooks APIs and monitors application behavior
6. Results are sent back to Medusa via Frida messaging
7. Medusa displays the results to the user

This execution model allows for real-time monitoring and interaction with the target application.

## Recipe/Session Management

Medusa allows saving and loading module configurations through recipes or sessions:

### Exporting

To save the current set of staged modules and their configurations:

```
export filename.session
```

### Importing

To load a previously saved configuration:

```
reload -r filename.session
```

Or when starting Medusa:

```
medusa -r filename.session
```

This feature enables sharing analysis configurations and creating standardized testing procedures.

Sources: [medusa.py:356-376](), [medusa.py:319-335]()

## Non-Interactive Mode

For automated testing, Medusa supports non-interactive mode with recipes:

```
medusa --not-interactive -r recipe.session -t 60 -p com.example.app -d device_id -s output.log
```

This runs the specified recipe against the target application for a set time period and saves the output to a log file.

Sources: [medusa.py:138-163]()

## Integration with iOS

The Module System for iOS follows the same architecture but uses different core JavaScript files and compilation process. The iOS version uses:

- `agent_ios.js` instead of `agent.js`
- `ios_core.js` instead of `android_core.js`
- `.imed` file extension instead of `.med`

Sources: [medusa_ios.py:41](), [medusa_ios.py:130-182](), [libraries/js/ios_core.js:1-96]()

## Conclusion

The Module System is the core of Medusa's extensibility, allowing users to combine various analysis techniques in a flexible, modular way. By understanding and leveraging this system, users can create powerful, tailored analysis solutions for mobile applications.

---

# Page: Module Manager

# Module Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



The Module Manager is a core component of the Medusa framework responsible for discovering, organizing, and compiling modules that provide dynamic analysis capabilities for mobile applications. It serves as the bridge between the user interface and the Frida instrumentation code that gets injected into target applications.

For information about creating your own modules, see [Creating Custom Modules](#3.2).

## Overview

The Module Manager handles several key responsibilities:

- Discovering and loading modules from the filesystem
- Categorizing modules for easier navigation
- Managing the selection ("staging") of modules
- Compiling selected modules into a unified Frida script
- Supporting module-specific operations like searching and configuration

## Architecture

The Module Manager is implemented as the `ModuleManager` class and is instantiated in the main `Parser` class that handles the command-line interface.

### Module Manager in the Medusa Framework

```mermaid
graph TD
    subgraph "Command Interface"
        Parser["Parser Class"]
    end
    
    subgraph "Module Management"
        ModuleManager["ModuleManager Class"]
        AvailableModules["Available Modules"]
        StagedModules["Staged Modules"]
        Scratchpad["Scratchpad Module"]
    end
    
    subgraph "Compilation"
        Compiler["Module Compiler"]
        Libraries["JS Libraries"]
        AgentScript["agent.js/agent_ios.js"]
    end
    
    subgraph "Execution"
        Frida["Frida"]
        TargetApp["Target Application"]
    end
    
    Parser -->|"instantiates"| ModuleManager
    ModuleManager -->|"discovers"| AvailableModules
    ModuleManager -->|"selects"| StagedModules
    ModuleManager -->|"manages"| Scratchpad
    ModuleManager -->|"compiles"| Compiler
    Compiler -->|"uses"| Libraries
    Compiler -->|"generates"| AgentScript
    Parser -->|"uses"| Frida
    Frida -->|"loads"| AgentScript
    Frida -->|"instruments"| TargetApp
```

Sources: [medusa.py:75](, [medusa.py:204-266](, [medusa.py:1110-1127](

### Module Structure

Each module in the Medusa framework consists of metadata and JavaScript code. Based on the usage in the codebase, modules have the following attributes:

```mermaid
classDiagram
    class Module {
        +String Name
        +String Description
        +String Category
        +String Help
        +Array Options
        +String Code
        +save()
        +getCategory()
    }
    
    class ModuleManager {
        +Array available
        +Array staged
        +Array categories
        +add(modulePath)
        +stage(moduleName)
        +unstage(moduleName)
        +compile()
        +reset()
        +findModule(pattern)
        +getModule(name)
        +get_number_of_modules()
    }
    
    ModuleManager --> "0..*" Module : manages
```

Sources: [medusa.py:726-729](, [medusa.py:1037-1072](, [medusa.py:1110-1127](

## Module Workflow

The typical workflow for using the Module Manager involves loading, selecting, and compiling modules before injecting them into a target application:

```mermaid
sequenceDiagram
    participant User
    participant Medusa
    participant ModuleManager
    participant Frida
    participant App
    
    User->>Medusa: reload
    Medusa->>ModuleManager: Create new ModuleManager
    ModuleManager->>ModuleManager: Discover modules
    ModuleManager-->>Medusa: Available modules
    
    User->>Medusa: show categories
    Medusa->>ModuleManager: Get categories
    ModuleManager-->>Medusa: List of categories
    
    User->>Medusa: use module_name
    Medusa->>ModuleManager: stage(module_name)
    ModuleManager-->>Medusa: Module staged
    
    User->>Medusa: options module_name
    Medusa->>ModuleManager: Get module options
    ModuleManager-->>Medusa: Module options
    User->>Medusa: Set option values
    
    User->>Medusa: compile
    Medusa->>ModuleManager: compile()
    ModuleManager->>ModuleManager: Generate JavaScript
    ModuleManager-->>Medusa: Compiled script
    Medusa->>Medusa: Write to agent.js
    
    User->>Medusa: run package_name
    Medusa->>Frida: Create session
    Frida->>App: Attach/Spawn
    Medusa->>Frida: Load compiled script
    Frida->>App: Inject script
```

Sources: [medusa.py:173-185](, [medusa.py:204-266](, [medusa.py:1446-1451](, [medusa.py:1903-2026](

## Command Interface

Users interact with the Module Manager through the following commands:

| Command | Description |
|---------|-------------|
| `add [path]` | Add a module which is not indexed/added in the existing modules |
| `compile [-t X]` | Compile staged modules with optional delay (X milliseconds) |
| `info [module]` | Display module information |
| `options [module]` | View and modify module options |
| `pad` | Manually edit the scratchpad using vim |
| `reload` | Reload all modules |
| `rem [module]` | Remove a staged module |
| `reset` | Remove all staged modules |
| `search [pattern]` | Search for modules by keyword |
| `show categories` | List module categories |
| `show mods` | List staged modules |
| `show mods [category]` | List modules in a category |
| `show all` | List all available modules |
| `swap [old_index] [new_index]` | Change the order of modules in the compiled script |
| `use [module]` | Stage a module |

Sources: [medusa.py:173-185](, [medusa.py:204-266](, [medusa.py:720-729](, [medusa.py:1031-1072](, [medusa.py:1144-1150](, [medusa.py:1268-1285](, [medusa.py:1446-1451](

## Module Categories

Modules are organized into categories for easier navigation. The categories include:

```mermaid
graph TB
    ModuleManager["ModuleManager"] --- Categories["Categories"]
    Categories --- Encryption["Encryption"]
    Categories --- WebView["WebView"]
    Categories --- FileSystem["File System"]
    Categories --- HTTP["HTTP Communications"]
    Categories --- IPC["IPC/Intents"]
    Categories --- Spyware["Spyware Detection"]
    Categories --- Memory["Memory Operations"]
    Categories --- Fragments["Fragments"]
    Categories --- Helpers["Helper Modules"]
    Categories --- Native["Native Code"]
```

Sources: [medusa.py:2050-2054](, [medusa.py:2073-2076](

## Compilation Process

The compilation process combines code from multiple sources into a single JavaScript file that Frida injects into the target application:

```mermaid
graph TD
    subgraph "Inputs"
        UtilityJS["Utility JS Files"]
        ModuleCode["Staged Module Code"]
        ScratchpadCode["Scratchpad Code"]
    end
    
    subgraph "Processing"
        Header["Build Header Code"]
        Combine["Combine Module Code"]
        AddErrorHandling["Add Error Handling"]
    end
    
    subgraph "Output"
        AgentScript["agent.js/agent_ios.js"]
    end
    
    UtilityJS -->|"loaded from libraries/js"| Header
    Header -->|"adds delay if specified"| Combine
    ModuleCode -->|"from staged modules"| Combine
    ScratchpadCode -->|"user-defined code"| Combine
    Combine --> AddErrorHandling
    AddErrorHandling -->|"write to file"| AgentScript
```

Sources: [medusa.py:204-266](, [medusa_ios.py:130-182](

## The Scratchpad

The scratchpad is a special module that allows users to add custom code snippets without creating a full module. It's automatically staged when it contains code.

```mermaid
graph LR
    subgraph "Scratchpad Management"
        Edit["Edit Commands (pad/hook)"]
        ScratchpadFile["scratchpad.med/scratchpad.imed"]
        ScratchpadModule["Scratchpad Module"]
    end
    
    subgraph "Compilation"
        StagedModules["Staged Modules"]
        CompiledScript["Compiled Script"]
    end
    
    Edit -->|"writes to"| ScratchpadFile
    ScratchpadFile -->|"loaded as"| ScratchpadModule
    ScratchpadModule -->|"added to"| StagedModules
    StagedModules -->|"compiled into"| CompiledScript
```

Sources: [medusa.py:583-584](, [medusa.py:1075-1086](, [medusa.py:1563-1573](

## Module Options

Modules can define configurable options that users can modify. These options are defined in the module's metadata and can be modified through the `options` command.

```mermaid
graph TD
    ModuleFile["Module File (.med/.imed)"] -->|"defines"| ModuleOptions["Module Options"]
    OptionsCommand["options command"] -->|"retrieves"| ModuleOptions
    User["User"] -->|"modifies"| ModuleOptions
    ModuleOptions -->|"updates"| ModuleCode["Module Code"]
    ModuleCode -->|"included in"| CompiledScript["Compiled Script"]
```

Sources: [medusa.py:1031-1072](, [medusa.py:2187-2211](

## Session Management

Users can export and import module selections for later use or sharing:

```mermaid
graph TD
    ExportCommand["export command"] -->|"writes to"| SessionFile["Session File (.session)"]
    SessionFile -->|"contains module list and scratchpad"| ModuleList["Module List"]
    ModuleList -->|"loaded by"| ReloadCommand["reload -r command"]
    ReloadCommand -->|"restores"| StagedModules["Staged Modules"]
```

Sources: [medusa.py:356-375](, [medusa.py:1110-1127](, [medusa.py:2077-2103](

## Tables of Module-Related Commands

### Basic Module Management

| Command | Purpose | Example |
|---------|---------|---------|
| `reload` | Load all modules from the file system | `reload` |
| `show categories` | Display all module categories | `show categories` |
| `show mods [category]` | Show modules in a category | `show mods encryption` |
| `search [pattern]` | Find modules matching a pattern | `search ssl` |
| `use [module]` | Stage a module | `use encryption/aes_finder` |
| `rem [module]` | Remove a staged module | `rem encryption/aes_finder` |
| `reset` | Clear all staged modules | `reset` |

### Module Compilation and Execution

| Command | Purpose | Example |
|---------|---------|---------|
| `compile [-t X]` | Compile staged modules | `compile` or `compile -t 1000` |
| `run [options] [package]` | Run the compiled script | `run -f com.example.app` |
| `swap [old] [new]` | Reorder staged modules | `swap 0 2` |

### Scratchpad Management

| Command | Purpose | Example |
|---------|---------|---------|
| `pad` | Edit the scratchpad | `pad` |
| `hook -a [class]` | Hook all methods of a class | `hook -a com.example.Crypto` |
| `hook -f` | Interactive method hooking | `hook -f` |
| `hook -n` | Interactive native function hooking | `hook -n` |

### Session Management

| Command | Purpose | Example |
|---------|---------|---------|
| `export [file]` | Save current modules and scratchpad | `export mysession.session` |
| `reload -r [file]` | Load saved session | `reload -r mysession.session` |

## Integration with iOS Support

The Medusa framework also supports iOS applications through a similar Module Manager implementation in `medusa_ios.py`. The iOS version uses `.imed` extension for modules and compiles to `agent_ios.js`.

Sources: [medusa_ios.py:41](, [medusa_ios.py:74](, [medusa_ios.py:130-182](, [medusa_ios.py:326-334](

## Example Usage Scenarios

### Basic Module Usage
```
medusa➤ reload
medusa➤ show categories
medusa➤ show mods encryption
medusa➤ use encryption/aes_finder
medusa➤ compile
medusa➤ run -f com.example.app
```

### Using Custom Code with Scratchpad
```
medusa➤ pad
# Edit scratchpad in vim
medusa➤ compile
medusa➤ run com.example.app
```

### Saving and Restoring a Session
```
medusa➤ use encryption/aes_finder
medusa➤ use http_communications/ssl_pinning_bypass
medusa➤ export mysession.session
# Later...
medusa➤ reload -r mysession.session
```

## Conclusion

The Module Manager is a central component of the Medusa framework that enables its modular approach to mobile application analysis. By managing modules, handling their compilation, and facilitating user interaction with the module system, it provides the extensibility and flexibility that makes Medusa a powerful tool for mobile application security testing.

---

# Page: Creating Custom Modules

# Creating Custom Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)
- [modules/fragments/fragment_hook_basics.med](modules/fragments/fragment_hook_basics.med)
- [modules/fragments/nav_graphs.med](modules/fragments/nav_graphs.med)
- [modules/http_communications/multiple_unpiner_v2.med](modules/http_communications/multiple_unpiner_v2.med)
- [modules/http_communications/multiple_unpinner.med](modules/http_communications/multiple_unpinner.med)
- [modules/risky_api_calls/set_get_cookie.med](modules/risky_api_calls/set_get_cookie.med)

</details>



This document explains how to create custom modules for the Medusa dynamic analysis framework. Custom modules extend Medusa's functionality by adding specialized hooks and analysis capabilities tailored to specific security testing needs. For information about managing existing modules, see [Module Manager](#3.1).

## Module System Architecture

The following diagram illustrates how custom modules fit into the Medusa framework's architecture:

```mermaid
graph TD
    subgraph "Module Development"
        ModuleFile[".med/.imed File"]
        ModuleCode["JavaScript Hooks"]
        ModuleStructure["JSON Structure"]
        ModuleFile --> ModuleStructure
        ModuleCode --> ModuleFile
    end
    
    subgraph "Medusa Core"
        ModuleManager["ModuleManager"]
        Compiler["Module Compiler"]
        AgentScript["agent.js/agent_ios.js"]
        FridaIntegration["Frida Integration"]
    end
    
    subgraph "Target Application"
        FridaRuntime["Frida Runtime"]
        HookedFunctions["Hooked Functions"]
        OutputLogs["Console Output"]
    end
    
    ModuleFile --> ModuleManager
    ModuleManager --> Compiler
    Compiler --> AgentScript
    AgentScript --> FridaIntegration
    FridaIntegration --> FridaRuntime
    FridaRuntime --> HookedFunctions
    HookedFunctions --> OutputLogs
```

Sources: [medusa.py:73-75](), [medusa.py:155-166](), [medusa.py:203-269]()

## Module File Structure

Medusa modules are stored in JSON format with the `.med` extension for Android and `.imed` for iOS. Each module file must include the following fields:

```mermaid
classDiagram
    class MedusaModule {
        String Name
        String Description
        String Help
        String Code
    }
```

| Field | Description |
|-------|-------------|
| `Name` | Unique identifier for the module, typically including category prefix (e.g., `http_communications/my_module`) |
| `Description` | Brief explanation of what the module does |
| `Help` | Detailed usage instructions or additional information |
| `Code` | Frida JavaScript code that will be executed in the target application |

Sources: [modules/fragments/fragment_hook_basics.med:1-71](), [modules/risky_api_calls/set_get_cookie.med:1-69]()

## Creating a Basic Module

### Step 1: Create the Module File

Create a new file with a `.med` extension (for Android) or `.imed` extension (for iOS) in the appropriate category subdirectory under the `modules` directory.

### Step 2: Define the Module Structure

Structure your module file using the required JSON format:

```json
{
    "Name": "category/your_module_name",
    "Description": "Brief description of what your module does",
    "Help": "Detailed information about usage, requirements, etc.",
    "Code": "
        console.log('\\n---------- Your Module Name ----------');
        
        // Your Frida JavaScript code goes here
        
        try {
            // Hook into target methods
            var TargetClass = Java.use('com.example.TargetClass');
            
            TargetClass.targetMethod.implementation = function() {
                console.log('[+] targetMethod called');
                
                // Call original method
                var result = this.targetMethod.apply(this, arguments);
                
                console.log('[+] targetMethod returned: ' + result);
                return result;
            };
        } catch (e) {
            console.log('Error: ' + e);
        }
    "
}
```

### Step 3: Add the Module to Medusa

Use the `add` command to add your module to Medusa:

```
medusa➤ add /path/to/your/module.med
```

### Step 4: Stage and Compile

Stage your module for use and compile it:

```
medusa➤ use your_module_name
medusa➤ compile
```

Sources: [medusa.py:173-186](), [medusa.py:490-502](), [medusa.py:203-269]()

## Writing Effective Module Code

### Hook Patterns

#### Basic Method Hook

```javascript
var TargetClass = Java.use('com.example.TargetClass');
TargetClass.targetMethod.implementation = function() {
    console.log('[+] targetMethod called');
    var result = this.targetMethod.apply(this, arguments);
    return result;
};
```

#### Hooking Overloaded Methods

```javascript
var TargetClass = Java.use('com.example.TargetClass');
var overloadCount = TargetClass.targetMethod.overloads.length;

for (var i = 0; i < overloadCount; i++) {
    TargetClass.targetMethod.overloads[i].implementation = function() {
        console.log('[+] targetMethod overload called');
        for (var j = 0; j < arguments.length; j++) {
            console.log('\targ[' + j + ']: ' + arguments[j]);
        }
        var result = this.targetMethod.apply(this, arguments);
        console.log('[+] Result: ' + result);
        return result;
    };
}
```

Sources: [modules/fragments/fragment_hook_basics.med:10-64](), [modules/risky_api_calls/set_get_cookie.med:9-66]()

### Error Handling

Always wrap your hooks in try-catch blocks to prevent crashes:

```javascript
try {
    // Your hooking code here
} catch (e) {
    console.log('Error: ' + e);
}
```

### Output Formatting

Use Medusa's built-in formatting functions to make your output more readable:

```javascript
// Colored log output
colorLog('[+] Important message', {c: Color.Green});

// Dump intent details
dumpIntent(intentObject);

// Describe Java class
console.log(describeJavaClass('com.example.TargetClass'));
```

Sources: [modules/fragments/fragment_hook_basics.med:13-16](), [modules/fragments/nav_graphs.med:13-14]()

## Module Examples

### Example 1: Hook Fragment Methods

This example shows how to hook into Android Fragment methods:

```javascript
// Fragment hook example
try {    
    let hook = Java.use('androidx.fragment.app.Fragment');

    hook.getArguments.implementation = function() {
        let retval = this.getArguments.apply(this, arguments);
        colorLog('[+] '+this.getActivity()+'/'+this+' getArguments called:', {c: Color.Blue});
        console.log('\t\\__ Returns:' + retval);
        return retval;
    }

    hook.setArguments.implementation = function() {
        this.setArguments.apply(this, arguments);
        colorLog('[+] '+this.getActivity()+'/'+this+' setArguments called:', {c: Color.Cyan});
        console.log('\t\\__ Arguments:' + arguments[0]);
    }
} catch (e) {
    console.log(e);
}
```

Sources: [modules/fragments/fragment_hook_basics.med:8-69]()

### Example 2: Cookie Manager Monitoring

This example shows how to monitor cookie management:

```javascript
let CookieManager = Java.use('android.webkit.CookieManager');
let cookieManagerInstances = [];

CookieManager.getInstance.implementation = function() {
    let cookieManagerImpl = this.getInstance();
    // Retain the Java object to prevent it from being disposed
    Java.retain(cookieManagerImpl);
    
    // Hook setCookie and getCookie methods
    let overloadCount = cookieManagerImpl.setCookie.overloads.length;
    for (let i = 0; i < overloadCount; i++) {
        cookieManagerImpl.setCookie.overloads[i].implementation = function() {
            console.log('[+] Host: ' + arguments[0]);
            console.log('    - Cookie value: ' + arguments[1]);
            this.setCookie.apply(this, arguments);
        }
    }
    
    return cookieManagerImpl;
};
```

Sources: [modules/risky_api_calls/set_get_cookie.med:9-66]()

## Module Categories and Organization

Medusa modules are organized into categories that reflect their functionality:

| Category | Purpose |
|----------|---------|
| `encryption` | Monitor and analyze encryption operations |
| `file_system` | Track file access and modifications |
| `fragments` | Hook Android fragment operations |
| `helpers` | Utility modules for common tasks |
| `http_communications` | Monitor network traffic and bypass protections |
| `ipc` | Track inter-process communication |
| `memory` | Analyze memory operations |
| `risky_api_calls` | Monitor potentially dangerous API calls |
| `spyware` | Detect spyware behaviors |
| `webview` | Analyze WebView usage |

When creating custom modules, place them in the appropriate category directory to maintain organization.

Sources: [medusa.py:58-70]()

## Module Lifecycle

The following diagram illustrates the lifecycle of a custom module from creation to execution:

```mermaid
sequenceDiagram
    participant Developer
    participant MedusaCLI
    participant ModuleManager
    participant TargetApp
    
    Developer->>Developer: Create module file (.med/.imed)
    Developer->>MedusaCLI: Add module (add command)
    MedusaCLI->>ModuleManager: add(modulePath)
    Developer->>MedusaCLI: Stage module (use command)
    MedusaCLI->>ModuleManager: stage(moduleName)
    Developer->>MedusaCLI: Compile modules (compile command)
    MedusaCLI->>ModuleManager: compile()
    ModuleManager->>MedusaCLI: Return compiled JavaScript
    MedusaCLI->>MedusaCLI: Write to agent.js/agent_ios.js
    Developer->>MedusaCLI: Run against app (run command)
    MedusaCLI->>TargetApp: Inject via Frida
    TargetApp->>MedusaCLI: Return analysis results
```

Sources: [medusa.py:173-186](), [medusa.py:365-425](), [medusa.py:203-269]()

## Advanced Module Techniques

### Using the Scratchpad

The scratchpad module (`scratchpad.med` or `scratchpad.imed`) allows for quick experimentation without creating a new module file. You can edit it using the `pad` command or add code to it using the `edit_scratchpad` method.

```
medusa➤ pad
# Opens an editor to modify the scratchpad
```

### Delayed Execution

You can add a delay to your module execution using the `-t` option with the `compile` command:

```
medusa➤ compile -t 1000
# Adds a 1000ms delay before executing the modules
```

Sources: [medusa.py:223-229](), [medusa.py:306-317]()

### Native Library Hooks

For hooking into native libraries, use the `Interceptor` API provided by Frida:

```javascript
Interceptor.attach(Module.findExportByName("libtarget.so", "targetFunction"), {
    onEnter: function(args) {
        console.log("[+] targetFunction called with argument: " + args[0]);
    },
    onLeave: function(retval) {
        console.log("[+] targetFunction returned: " + retval);
    }
});
```

## Best Practices

1. **Descriptive Naming**: Use clear, descriptive names for your modules that indicate their purpose.

2. **Robust Error Handling**: Always include try-catch blocks to handle exceptions gracefully.

3. **Performance Considerations**: Be mindful of performance impact, especially when hooking frequently called methods.

4. **Proper Documentation**: Include comprehensive descriptions and help text in your module.

5. **Clean Output**: Format your console output to be easily readable and informative.

6. **Module Organization**: Place your module in the appropriate category directory.

7. **Avoid State Issues**: Be careful when maintaining state between method calls to avoid memory leaks.

8. **Test Thoroughly**: Test your module against various applications to ensure reliability.

Sources: [medusa.py:173-186](), [modules/fragments/fragment_hook_basics.med:1-71](), [modules/fragments/nav_graphs.med:1-31]()

## Troubleshooting

### Common Issues

1. **Module Not Found**: Ensure the module file is in the correct directory and has the proper extension (.med/.imed).

2. **Compilation Errors**: Check for syntax errors in your JavaScript code.

3. **Hooks Not Triggering**: Verify that the target class and method exist in the application.

4. **Application Crashes**: Improve error handling in your module to prevent crashes.

### Debugging Tips

1. Use `console.log()` statements to debug your module.
2. Examine the full stack trace when errors occur.
3. Test hooks on simpler applications before targeting complex ones.
4. Use the `describe_java_class` command to verify class structures.

Sources: [medusa.py:271-286](), [medusa.py:667-703]()

---

# Page: Security Testing Capabilities

# Security Testing Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)
- [modules/http_communications/ssl_pinning_bypass.med](modules/http_communications/ssl_pinning_bypass.med)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the extensive security testing capabilities available in the Medusa framework. Medusa offers a comprehensive set of tools for dynamic analysis of mobile applications, focusing on various security aspects such as network security, data encryption, privacy analysis, and code behavior monitoring.

For information about installation and basic usage, see [Overview](#1) and [Installation and Setup](#1.1).

## Core Security Testing Features

Medusa provides several key security testing capabilities that enable analysts to gain deep insights into application behavior and identify potential security vulnerabilities.

```mermaid
flowchart TD
    subgraph "Security Testing Capabilities"
        NetworkSecurity["Network Security Testing"]
        CodeAnalysis["Code Behavior Analysis"]
        PrivacyAnalysis["Privacy Analysis"]
        DataStorage["Data Storage Analysis"]
    end

    subgraph "Network Security Testing"
        SSLBypass["SSL Pinning Bypass"]
        HTTPMonitor["HTTP Communications Monitor"]
        WebsocketMonitor["Websocket Monitor"]
        WebviewMonitor["WebView Monitor"]
    end

    subgraph "Code Behavior Analysis"
        NativeCode["Native Code Analysis"]
        DynamicLoading["Dynamic Code Loading Detection"]
        IntentMonitor["Intent/URI Monitoring"]
        JNITracing["JNI Call Tracing"]
    end

    subgraph "Privacy Analysis"
        SpywareDetection["Spyware API Detection"]
        LocationTracking["Location Tracking"]
        CameraUsage["Camera Usage"]
        ContactAccess["Contact Access"]
        ClipboardMonitor["Clipboard Monitoring"]
    end

    subgraph "Data Storage Analysis"
        FileOps["File Operations Monitor"]
        DBInteractions["Database Interactions"]
        EncryptionAnalysis["Encryption Process Monitor"]
        KeyExtraction["Cryptographic Key Extraction"]
    end

    NetworkSecurity --> SSLBypass
    NetworkSecurity --> HTTPMonitor
    NetworkSecurity --> WebsocketMonitor
    NetworkSecurity --> WebviewMonitor
    
    CodeAnalysis --> NativeCode
    CodeAnalysis --> DynamicLoading
    CodeAnalysis --> IntentMonitor
    CodeAnalysis --> JNITracing
    
    PrivacyAnalysis --> SpywareDetection
    PrivacyAnalysis --> LocationTracking
    PrivacyAnalysis --> CameraUsage
    PrivacyAnalysis --> ContactAccess
    PrivacyAnalysis --> ClipboardMonitor
    
    DataStorage --> FileOps
    DataStorage --> DBInteractions
    DataStorage --> EncryptionAnalysis
    DataStorage --> KeyExtraction
```

Sources: [README.md:113-137](), [medusa.py:30-42]()

## SSL Pinning Bypass

Medusa provides one of the most comprehensive SSL pinning bypass capabilities available in mobile application testing tools. This feature allows intercepting HTTPS traffic from applications that implement certificate pinning.

The bypass mechanisms target multiple SSL pinning implementations across various libraries, allowing for thorough security testing of network communications in applications that would otherwise prevent traffic interception.

```mermaid
flowchart TD
    subgraph "SSL Pinning Bypass System"
        SSLPinBypass["SSLPinningBypass Module"]
        TrustManagerImpl["TrustManagerImpl Hooks"]
        OkHTTP["OkHTTP Hooks"]
        Cordova["Cordova WebViewClient"]
        TrustKit["TrustKit Hooks"]
        UnverifiedCertError["SSLPeerUnverifiedException Handler"]
    end

    subgraph "Implementation Targets"
        HttpsURLConn["HttpsURLConnection"]
        SSLContext["SSLContext"]
        AndroidWebView["Android WebViewClient"]
        OkHTTP3["OkHTTP v3 CertificatePinner"]
        OkHTTPs["OkHTTP Squareup"]
        IBM["IBM MobileFirst"]
        Appcelerator["Appcelerator Titanium"]
        PhoneGap["PhoneGap SSL Checker"]
        Conscrypt["Conscrypt CertPinManager"]
        Netty["Netty FingerprintTrustManagerFactory"]
    end

    SSLPinBypass --> UnverifiedCertError
    SSLPinBypass --> TrustManagerImpl
    SSLPinBypass --> OkHTTP
    SSLPinBypass --> Cordova
    SSLPinBypass --> TrustKit
    
    TrustManagerImpl --> HttpsURLConn
    TrustManagerImpl --> SSLContext
    
    OkHTTP --> OkHTTP3
    OkHTTP --> OkHTTPs
    
    Cordova --> AndroidWebView
    Cordova --> PhoneGap
    
    TrustKit --> IBM
    TrustKit --> Appcelerator
    TrustKit --> Conscrypt
    TrustKit --> Netty
```

Sources: [modules/http_communications/ssl_pinning_bypass.med:1-545]()

The SSL pinning bypass functionality works by hooking various methods used in SSL certificate validation and modifying their behavior to accept all certificates, regardless of their validity or whether they match the expected certificate. This allows tools like Burp Suite or mitmproxy to intercept and inspect HTTPS traffic from the application.

Key aspects of the SSL pinning bypass include:

1. **Auto-patcher for certificate exceptions** - Detects when certificate validation fails and dynamically generates patches
2. **Multiple vendor support** - Targets implementations from major libraries and frameworks
3. **Comprehensive approach** - Bypasses pinning at multiple layers of the SSL stack
4. **Cross-version compatibility** - Works with different versions of Android and various libraries

To use the SSL pinning bypass, simply add the module and compile it:

```
medusa> use http_communications/ssl-pinning-bypass
medusa> compile
medusa> run -f com.example.app
```

Sources: [modules/http_communications/ssl_pinning_bypass.med:1-545](), [README.md:174-176]()

## Native Code Analysis

Medusa provides powerful capabilities for analyzing native libraries in Android applications, allowing security researchers to inspect, monitor, and manipulate the behavior of native code.

```mermaid
flowchart TD
    subgraph "Native Code Analysis System"
        NativeHandler["nativeHandler Class"]
        MemOps["Memory Operations"]
        EnumModules["Enumerate Modules"]
        EnumExports["Enumerate Exports"]
        LoadLib["Load Library"]
    end

    subgraph "Memory Operations"
        Read["Read Memory"]
        Write["Write Memory"]
        Scan["Scan Memory"]
        Dump["Dump Memory"]
    end

    subgraph "User Commands"
        LibsCmd["libs Command"]
        EnumerateCmd["enumerate Command"]
        LoadCmd["load Command"]
        MemopsCmd["memops Command"]
        MemrawCmd["memraw Command"]
    end

    NativeHandler --> EnumModules
    NativeHandler --> EnumExports
    NativeHandler --> LoadLib
    NativeHandler --> MemOps
    
    MemOps --> Read
    MemOps --> Write
    MemOps --> Scan
    MemOps --> Dump
    
    LibsCmd --> EnumModules
    EnumerateCmd --> EnumExports
    LoadCmd --> LoadLib
    MemopsCmd --> Read
    MemopsCmd --> Write
    MemopsCmd --> Scan
    MemopsCmd --> Dump
    MemrawCmd --> Read
    MemrawCmd --> Dump
```

Sources: [libraries/natives.py:1-481](), [medusa.py:721-748]()

The native code analysis capabilities allow:

1. **Library enumeration** - List all loaded native libraries in an application
   ```
   medusa> libs -a com.example.app
   ```

2. **Function enumeration** - List exported functions from a specific library
   ```
   medusa> enumerate com.example.app libname.so
   ```

3. **Memory operations** - Read, write, search and dump memory regions
   ```
   medusa> memops com.example.app libname.so
   ```

4. **Forcing library loads** - Load specific native libraries for analysis
   ```
   medusa> load com.example.app /path/to/library.so
   ```

The native code analysis framework is integral for advanced security testing, especially for applications that utilize native code to implement sensitive functionality or anti-tampering measures.

Sources: [libraries/natives.py:16-312](), [medusa.py:283-334]()

## Intent and URI Monitoring

Medusa provides comprehensive capabilities for monitoring and analyzing intents and URIs in Android applications. This is particularly useful for understanding application communication patterns and identifying potential attack vectors.

Medusa can integrate with Stheno, a specialized tool designed for intent monitoring, enhancing the framework's capabilities for tracking inter-component communication.

```mermaid
flowchart TD
    subgraph "Intent Monitoring System"
        IntentModule["Intent Monitoring Module"]
        SthenoIntegration["Stheno Integration"]
        SocketServer["Medusa Socket Server"]
    end

    subgraph "Monitored Intent Types"
        Explicit["Explicit Intents"]
        Implicit["Implicit Intents"]
        Broadcast["Broadcast Intents"]
        PendingIntent["Pending Intents"]
        DeepLink["Deep Links"]
    end

    subgraph "Analysis Functions"
        StartActivity["startActivity Hooks"]
        SendBroadcast["sendBroadcast Hooks"]
        StartService["startService Hooks"]
        ResolveActivity["resolveActivity Hooks"]
    end

    IntentModule --> StartActivity
    IntentModule --> SendBroadcast
    IntentModule --> StartService
    IntentModule --> ResolveActivity
    
    SthenoIntegration --> SocketServer
    SocketServer --> IntentModule
    
    StartActivity --> Explicit
    StartActivity --> Implicit
    StartActivity --> DeepLink
    
    SendBroadcast --> Broadcast
    
    StartService --> Explicit
    StartService --> Implicit
    
    ResolveActivity --> PendingIntent
```

Sources: [README.md:17-39](), [README.md:177-180]()

To use the intent monitoring capability:

1. Include the Intent module:
   ```
   medusa> use intents/start_activity
   ```

2. Start the socket server:
   ```
   medusa> startserver
   ```

3. Launch Stheno and navigate to the Intent Monitor menu, then click on Start to begin monitoring intents.

The Intent monitoring system helps identify security issues such as:
- Unprotected activities that can be launched by malicious apps
- Insecure intent handling that could lead to data leaks
- Potential intent injection attacks
- Unvalidated deep link handling

Sources: [README.md:17-39](), [medusa.py:142-155]()

## Spyware Detection

Medusa offers specialized capabilities for detecting potential spyware behavior in applications by monitoring access to sensitive APIs and resources.

```mermaid
flowchart TD
    subgraph "Spyware Detection System"
        SpywareModule["Spyware Detection Module"]
        APIHooks["Sensitive API Hooks"]
        PermissionTracking["Permission Usage Tracking"]
    end

    subgraph "Monitored APIs"
        Contacts["Contact Access"]
        CallLog["Call Log Access"]
        Camera["Camera Usage"]
        Microphone["Microphone Usage"]
        Location["Location Tracking"]
        FileUpload["File Upload"]
        MediaRecording["Media Recording"]
        Clipboard["Clipboard Access"]
        DeviceInfo["Device Information"]
        Screenshots["Screenshot Capture"]
    end

    subgraph "Detection Patterns"
        DataExfiltration["Data Exfiltration"]
        BackgroundOperation["Background Operation"]
        SensitiveDataAccess["Sensitive Data Access"]
        SurveillanceCapabilities["Surveillance Capabilities"]
    end

    SpywareModule --> APIHooks
    SpywareModule --> PermissionTracking
    
    APIHooks --> Contacts
    APIHooks --> CallLog
    APIHooks --> Camera
    APIHooks --> Microphone
    APIHooks --> Location
    APIHooks --> FileUpload
    APIHooks --> MediaRecording
    APIHooks --> Clipboard
    APIHooks --> DeviceInfo
    APIHooks --> Screenshots
    
    Contacts --> DataExfiltration
    CallLog --> DataExfiltration
    DeviceInfo --> DataExfiltration
    
    Camera --> SurveillanceCapabilities
    Microphone --> SurveillanceCapabilities
    Screenshots --> SurveillanceCapabilities
    
    Location --> SensitiveDataAccess
    Clipboard --> SensitiveDataAccess
    
    MediaRecording --> BackgroundOperation
    FileUpload --> BackgroundOperation
```

Sources: [README.md:199-211]()

The spyware detection capability hooks into various Android APIs that are commonly abused by malicious applications, including:

1. **Contact and call log exfiltration** - Monitors access to contacts and call history
2. **Camera and microphone usage** - Detects when applications access camera or microphone, particularly in the background
3. **Location tracking** - Monitors when applications request location updates
4. **Media recording** - Identifies when applications record audio or video
5. **Clipboard monitoring** - Detects applications that read clipboard contents
6. **Device information gathering** - Monitors collection of device identifiers and system information
7. **Screenshot capture** - Identifies applications that take screenshots without user knowledge

This capability is particularly useful for privacy analysis and malware detection, as it can reveal hidden functionality in applications that may be collecting user data surreptitiously.

Sources: [README.md:199-211](), [README.md:129-133]()

## WebView Analysis

Medusa provides capabilities for monitoring and analyzing WebView components in Android applications, which is critical for identifying potential security issues in hybrid applications or those that display web content.

```mermaid
flowchart TD
    subgraph "WebView Analysis System"
        WebViewModule["WebView Analysis Module"]
        JSBridgeMonitor["JavaScript Bridge Monitor"]
        URLLoadMonitor["URL Loading Monitor"]
        SSLErrorHandler["SSL Error Handler Monitor"]
    end

    subgraph "JavaScript Bridge Analysis"
        JSInterface["JavascriptInterface Detection"]
        ExposedMethods["Exposed Method Analysis"]
        BridgeVulnerability["JS Bridge Vulnerability Check"]
    end

    subgraph "URL Loading Analysis"
        LoadURL["loadUrl Hooks"]
        PostURL["postUrl Hooks"]
        LoadData["loadData Hooks"]
        SchemeValidation["URL Scheme Validation"]
    end

    subgraph "Security Configuration Analysis"
        FileAccess["File Access Settings"]
        JSEnabled["JavaScript Enabled"]
        ContentAccess["Content Access Settings"]
        DOMStorage["DOM Storage Enabled"]
    end

    WebViewModule --> JSBridgeMonitor
    WebViewModule --> URLLoadMonitor
    WebViewModule --> SSLErrorHandler
    
    JSBridgeMonitor --> JSInterface
    JSBridgeMonitor --> ExposedMethods
    JSBridgeMonitor --> BridgeVulnerability
    
    URLLoadMonitor --> LoadURL
    URLLoadMonitor --> PostURL
    URLLoadMonitor --> LoadData
    URLLoadMonitor --> SchemeValidation
    
    SSLErrorHandler --> FileAccess
    SSLErrorHandler --> JSEnabled
    SSLErrorHandler --> ContentAccess
    SSLErrorHandler --> DOMStorage
```

Sources: [README.md:182-184]()

The WebView analysis capabilities allow:

1. **JavaScript bridge monitoring** - Identifies JavaScript interfaces that could lead to code execution vulnerabilities
2. **URL loading analysis** - Monitors URLs loaded in WebViews to detect potential phishing or navigation to malicious sites
3. **SSL error handling** - Detects improper SSL error handling that could enable man-in-the-middle attacks
4. **WebView configuration analysis** - Examines security-relevant WebView settings

This capability is particularly useful for analyzing hybrid applications and applications that display web content, as WebViews often introduce unique security challenges.

Sources: [README.md:123-124]()

## Encryption Monitoring

Medusa provides capabilities for monitoring encryption processes in applications, allowing security researchers to extract keys, initialization vectors, and data being encrypted or decrypted.

```mermaid
flowchart TD
    subgraph "Encryption Monitoring System"
        EncryptionModule["Encryption Monitoring Module"]
        KeyExtraction["Cryptographic Key Extraction"]
        IVCapture["Initialization Vector Capture"]
        AlgorithmDetection["Encryption Algorithm Detection"]
    end

    subgraph "Monitored Cryptographic APIs"
        AndroidCrypto["Android Crypto APIs"]
        BouncyCastle["BouncyCastle Library"]
        JavaCrypto["Java Cryptography APIs"]
        NativeCrypto["Native Cryptographic Functions"]
        KeyStore["Android KeyStore"]
    end

    subgraph "Monitored Operations"
        Encrypt["Encryption Operations"]
        Decrypt["Decryption Operations"]
        Sign["Signature Operations"]
        Verify["Verification Operations"]
        KeyGen["Key Generation"]
    end

    EncryptionModule --> KeyExtraction
    EncryptionModule --> IVCapture
    EncryptionModule --> AlgorithmDetection
    
    KeyExtraction --> AndroidCrypto
    KeyExtraction --> BouncyCastle
    KeyExtraction --> JavaCrypto
    KeyExtraction --> NativeCrypto
    KeyExtraction --> KeyStore
    
    IVCapture --> AndroidCrypto
    IVCapture --> BouncyCastle
    IVCapture --> JavaCrypto
    
    AlgorithmDetection --> AndroidCrypto
    AlgorithmDetection --> BouncyCastle
    AlgorithmDetection --> JavaCrypto
    AlgorithmDetection --> NativeCrypto
    
    AndroidCrypto --> Encrypt
    AndroidCrypto --> Decrypt
    AndroidCrypto --> Sign
    AndroidCrypto --> Verify
    AndroidCrypto --> KeyGen
    
    BouncyCastle --> Encrypt
    BouncyCastle --> Decrypt
    BouncyCastle --> Sign
    BouncyCastle --> Verify
    
    JavaCrypto --> Encrypt
    JavaCrypto --> Decrypt
    JavaCrypto --> Sign
    JavaCrypto --> Verify
    JavaCrypto --> KeyGen
    
    NativeCrypto --> Encrypt
    NativeCrypto --> Decrypt
```

Sources: [README.md:120-121]()

The encryption monitoring capabilities allow:

1. **Key extraction** - Capture cryptographic keys used by the application
2. **IV capture** - Extract initialization vectors for encryption operations
3. **Algorithm detection** - Identify encryption algorithms in use
4. **Monitoring of encryption/decryption operations** - Observe data being encrypted or decrypted

This capability is particularly useful for security assessments where understanding the cryptographic implementation is critical, such as:
- Verifying proper implementation of encryption algorithms
- Identifying weak cryptographic practices
- Finding hardcoded cryptographic keys
- Analyzing custom encryption routines

Sources: [README.md:120-121]()

## File System Monitoring

Medusa provides capabilities for monitoring file system operations performed by applications, which is essential for understanding data storage patterns and identifying potential security issues related to file handling.

```mermaid
flowchart TD
    subgraph "File System Monitoring System"
        FileMonitorModule["File System Monitoring Module"]
        ContentProviderMonitor["Content Provider Monitor"]
        FileOperationsHooks["File Operations Hooks"]
    end

    subgraph "Monitored File Operations"
        Read["File Read Operations"]
        Write["File Write Operations"]
        Delete["File Delete Operations"]
        Create["File Creation"]
        Access["File Access Checks"]
    end

    subgraph "Monitored APIs"
        JavaIO["Java IO API"]
        AndroidFile["Android File API"]
        NIO["Java NIO API"]
        SAF["Storage Access Framework"]
        ContentProvider["Content Providers"]
    end

    subgraph "Security Analysis"
        SensitiveData["Sensitive Data Storage"]
        InsecurePermissions["Insecure File Permissions"]
        ExternalStorage["External Storage Usage"]
        DirectoryTraversal["Directory Traversal Checks"]
    end

    FileMonitorModule --> FileOperationsHooks
    FileMonitorModule --> ContentProviderMonitor
    
    FileOperationsHooks --> JavaIO
    FileOperationsHooks --> AndroidFile
    FileOperationsHooks --> NIO
    FileOperationsHooks --> SAF
    
    ContentProviderMonitor --> ContentProvider
    
    JavaIO --> Read
    JavaIO --> Write
    JavaIO --> Delete
    JavaIO --> Create
    
    AndroidFile --> Read
    AndroidFile --> Write
    AndroidFile --> Delete
    AndroidFile --> Create
    AndroidFile --> Access
    
    NIO --> Read
    NIO --> Write
    NIO --> Access
    
    SAF --> Read
    SAF --> Write
    SAF --> Delete
    SAF --> Create
    
    ContentProvider --> Read
    ContentProvider --> Write
    ContentProvider --> Delete
    ContentProvider --> Create
    
    Read --> SensitiveData
    Write --> SensitiveData
    Access --> InsecurePermissions
    
    Write --> ExternalStorage
    Read --> ExternalStorage
    
    Read --> DirectoryTraversal
    Write --> DirectoryTraversal
```

Sources: [README.md:122](), [README.md:186-188]()

The file system monitoring capabilities allow:

1. **File operation tracking** - Monitor file reads, writes, creations, and deletions
2. **Content provider monitoring** - Track access to content providers
3. **File permission analysis** - Identify insecure file permissions
4. **Sensitive data detection** - Identify sensitive data being written to files

This capability is particularly useful for:
- Identifying insecure storage of sensitive information
- Detecting improper file permissions
- Monitoring access to system or third-party files
- Understanding application data storage patterns

Sources: [README.md:122](), [README.md:186-188]()

## Cross-Platform Support

Medusa provides security testing capabilities for both Android and iOS platforms, with specialized components for each platform.

```mermaid
flowchart TD
    subgraph "Cross-Platform Architecture"
        CoreFramework["Medusa Core Framework"]
        AndroidComponent["Android-Specific Components"]
        iOSComponent["iOS-Specific Components"]
        FridaEngine["Frida Instrumentation Engine"]
    end

    subgraph "Android Components"
        medusapy["medusa.py"]
        mangopy["mango.py"]
        AndroidModules["Android Modules (.med)"]
        AndroidHooks["Android-Specific Hooks"]
    end

    subgraph "iOS Components"
        medusaiOS["medusa_ios.py"]
        iOSModules["iOS Modules (.imed)"]
        iOSHooks["iOS-Specific Hooks"]
    end

    subgraph "Common Components"
        ModuleManager["Module Manager"]
        JScriptCompiler["JavaScript Compiler"]
        FridaSessionHandler["Frida Session Handler"]
        NativeCodeAnalysis["Native Code Analysis"]
    end

    CoreFramework --> FridaEngine
    CoreFramework --> AndroidComponent
    CoreFramework --> iOSComponent
    CoreFramework --> CommonComponents
    
    AndroidComponent --> medusapy
    AndroidComponent --> mangopy
    AndroidComponent --> AndroidModules
    AndroidComponent --> AndroidHooks
    
    iOSComponent --> medusaiOS
    iOSComponent --> iOSModules
    iOSComponent --> iOSHooks
    
    CommonComponents --> ModuleManager
    CommonComponents --> JScriptCompiler
    CommonComponents --> FridaSessionHandler
    CommonComponents --> NativeCodeAnalysis
```

Sources: [medusa.py:1-84](), [medusa_ios.py:1-60]()

The cross-platform support allows security researchers to apply similar testing methodologies across different mobile platforms while addressing platform-specific security concerns. Key differences include:

1. **Platform-specific modules**:
   - Android modules use the `.med` extension
   - iOS modules use the `.imed` extension

2. **Different core scripts**:
   - `medusa.py` for Android analysis
   - `medusa_ios.py` for iOS analysis

3. **Platform-specific hooks**:
   - Android-specific hooks target Java/Kotlin APIs
   - iOS-specific hooks target Objective-C/Swift APIs

Despite these differences, Medusa maintains a consistent approach to security testing across platforms, using Frida as the underlying instrumentation engine for both Android and iOS applications.

Sources: [medusa.py:41-54](), [medusa_ios.py:42-54]()

## Summary

Medusa provides a comprehensive suite of security testing capabilities for mobile applications, covering network security, code behavior analysis, privacy concerns, and data storage. These capabilities enable security researchers to:

1. **Bypass security controls** - SSL pinning bypass, root detection bypass
2. **Monitor sensitive operations** - Encryption, file access, network communications
3. **Analyze application behavior** - Intent monitoring, API usage tracking, native code analysis
4. **Detect privacy issues** - Spyware detection, permission usage monitoring
5. **Identify vulnerabilities** - Insecure data storage, weak encryption, WebView vulnerabilities

The modular architecture of Medusa allows these capabilities to be used individually or in combination, providing flexible and powerful security testing options for both Android and iOS applications.

For information about specific security testing modules, see [SSL Pinning Bypass](#4.1), [Intent and URI Monitoring](#4.2), [Spyware Detection](#4.3), [WebView Analysis](#4.4), [JNI and Native Code Analysis](#4.5), [Encryption Monitoring](#4.6), and [File System Monitoring](#4.7).

Sources: [README.md:113-137](), [medusa.py:30-42]()

---

# Page: SSL Pinning Bypass

# SSL Pinning Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/file_system/get_cache_directory.med](modules/file_system/get_cache_directory.med)
- [modules/flutter/disable-flutter-tls-v1.med](modules/flutter/disable-flutter-tls-v1.med)
- [modules/fragments/fragment_hook_basics.med](modules/fragments/fragment_hook_basics.med)
- [modules/fragments/nav_graphs.med](modules/fragments/nav_graphs.med)
- [modules/http_communications/multiple_unpiner_v2.med](modules/http_communications/multiple_unpiner_v2.med)
- [modules/http_communications/multiple_unpinner.med](modules/http_communications/multiple_unpinner.med)
- [modules/http_communications/ssl_pinning_bypass.med](modules/http_communications/ssl_pinning_bypass.med)
- [modules/risky_api_calls/set_get_cookie.med](modules/risky_api_calls/set_get_cookie.med)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document details the SSL Pinning Bypass capabilities within the Medusa framework. SSL (or certificate) pinning is a security technique implemented in mobile applications to prevent man-in-the-middle attacks by validating certificates against pre-defined trusted certificates or public keys embedded within the application. For security testing purposes, bypassing this protection is necessary to intercept and analyze HTTPS traffic between mobile applications and their servers.

The Medusa framework provides multiple bypass modules targeting various SSL pinning implementations across Android and iOS platforms, with support for many common libraries and frameworks.

## Overview of SSL Pinning Bypass in Medusa

Medusa offers a comprehensive solution for bypassing SSL pinning in mobile applications with support for multiple pinning implementations and platforms.

```mermaid
flowchart TD
    subgraph "SSL Pinning Bypass System"
        MedusaFramework["Medusa Dynamic Analysis Framework"]
        FridaRuntime["Frida Runtime Engine"]
        BypassModules["SSL Pinning Bypass Modules"]
        
        subgraph "Key Modules"
            MultipleUnpinner["multiple_unpinner.med"]
            MultipleUnpinnerV2["multiple_unpinner_v2.med"]
            SSLPinningBypass["ssl_pinning_bypass.med"]
            FlutterTLSBypass["disable-flutter-tls-v1.med"]
        end
    end
    
    subgraph "Target Application"
        App["Mobile Application"]
        
        subgraph "Pinning Implementations"
            AndroidPinning["Android Pinning Methods"]
            iOSPinning["iOS Pinning Methods"]
            FlutterPinning["Flutter Pinning Methods"]
        end
    end
    
    MedusaFramework --> FridaRuntime
    FridaRuntime --> BypassModules
    BypassModules --> MultipleUnpinner
    BypassModules --> MultipleUnpinnerV2
    BypassModules --> SSLPinningBypass
    BypassModules --> FlutterTLSBypass
    
    MultipleUnpinner --> AndroidPinning
    MultipleUnpinnerV2 --> AndroidPinning
    MultipleUnpinnerV2 --> FlutterPinning
    SSLPinningBypass --> AndroidPinning
    FlutterTLSBypass --> FlutterPinning
    
    AndroidPinning -.-> App
    iOSPinning -.-> App
    FlutterPinning -.-> App
```

Sources: [modules/http_communications/multiple_unpinner.med](), [modules/http_communications/multiple_unpinner_v2.med](), [modules/http_communications/ssl_pinning_bypass.med](), [modules/flutter/disable-flutter-tls-v1.med]()

## Supported SSL Pinning Methods

Medusa's SSL pinning bypass modules target a wide range of implementations across different libraries and frameworks:

### Android-specific Pinning Methods

```mermaid
graph TD
    subgraph "Android SSL Pinning Methods"
        HttpsConn["HttpsURLConnection"]
        OkHttp["OkHttp/OkHttp3 CertificatePinner"]
        Trustkit["TrustKit"]
        TrustManager["TrustManagerImpl"]
        WebView["Android WebViewClient"]
        Conscrypt["Conscrypt CertPinManager"]
        IBM["IBM MobileFirst/WorkLight"]
        Apache["Apache Cordova"]
        Netty["Netty FingerprintTrustManager"]
        CWAC["CWAC-Netsecurity"]
        Flutter["Flutter SSL Verification"]
    end
    
    subgraph "Medusa Bypass Modules"
        M1["multiple_unpinner.med"]
        M2["multiple_unpinner_v2.med"]
        M3["ssl_pinning_bypass.med"]
        M4["disable-flutter-tls-v1.med"]
    end
    
    M1 --> HttpsConn
    M1 --> OkHttp
    M1 --> Trustkit
    M1 --> TrustManager
    M1 --> WebView
    M1 --> Conscrypt
    M1 --> IBM
    M1 --> Apache
    M1 --> Netty
    M1 --> CWAC
    
    M2 --> HttpsConn
    M2 --> OkHttp
    M2 --> Trustkit
    M2 --> TrustManager
    M2 --> WebView
    M2 --> Conscrypt
    M2 --> IBM
    M2 --> Apache
    M2 --> Netty
    M2 --> CWAC
    M2 --> Flutter
    
    M3 --> HttpsConn
    M3 --> OkHttp
    M3 --> Trustkit
    M3 --> TrustManager
    M3 --> WebView
    M3 --> Conscrypt
    M3 --> IBM
    M3 --> Apache
    M3 --> Netty
    M3 --> CWAC
    
    M4 --> Flutter
```

Sources: [modules/http_communications/multiple_unpinner.med:13-573](), [modules/http_communications/multiple_unpinner_v2.med:13-713](), [modules/http_communications/ssl_pinning_bypass.med:13-502](), [modules/flutter/disable-flutter-tls-v1.med:1-117]()

## Key Targets and Implementation Details

The following table details the key classes targeted by the SSL pinning bypass modules:

| Target System | Key Classes | Method(s) Bypassed | Implementation Approach |
|---------------|-------------|-------------------|-------------------------|
| Generic Android | `javax.net.ssl.X509TrustManager` | `checkClientTrusted`, `checkServerTrusted`, `getAcceptedIssuers` | Custom TrustManager implementation |
| HttpsURLConnection | `javax.net.ssl.HttpsURLConnection` | `setDefaultHostnameVerifier`, `setSSLSocketFactory`, `setHostnameVerifier` | Bypass setting custom verifiers |
| OkHttp3 | `okhttp3.CertificatePinner` | `check` (multiple overloads) | Return without verification |
| TrustManagerImpl | `com.android.org.conscrypt.TrustManagerImpl` | `checkTrustedRecursive`, `verifyChain` | Return empty list or untrusted chain |
| WebViewClient | `android.webkit.WebViewClient` | `onReceivedSslError` | Empty implementation (ignore errors) |
| Conscrypt | `com.android.org.conscrypt.CertPinManager` | `isChainValid` | Return true |
| Flutter | SSL verification in native library | `ssl_verify_peer_cert` | Native function hooking |

Sources: [modules/http_communications/ssl_pinning_bypass.med:74-459](), [modules/http_communications/multiple_unpinner.med:16-573](), [modules/flutter/disable-flutter-tls-v1.med:112-116]()

## Implementation Technique

```mermaid
sequenceDiagram
    participant Medusa as "Medusa Framework"
    participant Module as "SSL Pinning Bypass Module"
    participant Frida as "Frida Runtime"
    participant App as "Target Application"
    participant SSLLib as "SSL Verification Components"
    
    Medusa->>Module: Load SSL pinning bypass module
    Module->>Frida: Register JavaScript hooks
    Frida->>App: Inject hooks into application
    App->>SSLLib: Call certificate validation
    SSLLib-->>Frida: Hook intercepts validation call
    Frida-->>SSLLib: Return success without validation
    SSLLib-->>App: Certificate "validated" successfully
    App->>+SSLLib: Continue with HTTPS connection
```

Sources: [modules/http_communications/ssl_pinning_bypass.med:12-66](), [modules/http_communications/multiple_unpinner_v2.med:17-42]()

## Dynamic Hook Injection

The SSL pinning bypass modules employ an advanced technique for handling unknown or obfuscated implementations. When an `SSLPeerUnverifiedException` is detected, the system dynamically identifies the calling function and patches it to bypass verification:

```mermaid
flowchart TD
    subgraph "Dynamic Patching Mechanism"
        SSLError["javax.net.ssl.SSLPeerUnverifiedException"]
        StackTrace["Get Stack Trace"]
        FindCaller["Identify Calling Method"]
        PatchMethod["Patch Method Implementation"]
        Return["Return Success"]
    end
    
    SSLError --> StackTrace
    StackTrace --> FindCaller
    FindCaller --> PatchMethod
    PatchMethod --> Return
```

Sources: [modules/http_communications/ssl_pinning_bypass.med:12-69](), [modules/http_communications/multiple_unpinner_v2.med:630-717]()

## Flutter-Specific Implementation

Flutter applications use a different approach for SSL verification, requiring a native-level bypass. The `disable-flutter-tls-v1.med` module targets the native implementation:

```mermaid
flowchart LR
    subgraph "Flutter SSL Bypass Process"
        FindModule["Find Flutter Library Module"]
        ScanMemory["Scan Memory for ssl_verify_peer_cert"]
        PatchFunction["Replace Function with NativeCallback"]
    end
    
    FindModule --> ScanMemory
    ScanMemory --> PatchFunction
```

Sources: [modules/flutter/disable-flutter-tls-v1.med:42-116]()

## Usage Instructions

To bypass SSL pinning in a target application:

1. Ensure the appropriate bypass module is loaded early in your module list
2. For Flutter applications, include both the general-purpose module and the Flutter-specific module
3. When using `multiple_unpinner.med`, place it at the beginning of your module list (index 0) as noted in its description

The modules automatically handle detection and hooking of various SSL pinning implementations, with detailed console output about which methods were successfully bypassed.

Example output excerpt:
```
[+] HttpsURLConnection (setDefaultHostnameVerifier)
[+] HttpsURLConnection (setSSLSocketFactory)
[+] SSLContext
[+] TrustManagerImpl
[+] OkHTTPv3 (list)
[-] OkHTTPv3 (cert)
[+] Bypassing TrustManagerImpl (Android > 7) verifyChain check: example.com
```

## Technical Limitations and Considerations

- Some applications may implement custom or heavily obfuscated SSL pinning that requires additional effort to bypass
- Applications may use native code for certificate validation, which might require targeted approaches
- Flutter applications need special handling via the dedicated Flutter module
- Some SSL pinning implementations might be triggered at different points in the application lifecycle, requiring reapplication of bypass techniques
- The dynamic SSLPeerUnverifiedException patcher helps with many edge cases but may not cover all scenarios

Sources: [modules/http_communications/ssl_pinning_bypass.med:19-63](), [modules/http_communications/multiple_unpinner_v2.med:630-717]()

## Related Modules

The SSL Pinning Bypass capability works well in conjunction with other Medusa modules, particularly:

- HTTP traffic monitoring modules
- WebView analysis capabilities
- File system monitoring modules

These can be used together to gain a comprehensive view of the application's network communications once SSL pinning has been bypassed.

---

# Page: Intent and URI Monitoring

# Intent and URI Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/js/android_core.js](libraries/js/android_core.js)
- [libraries/js/beautifiers.js](libraries/js/beautifiers.js)
- [libraries/js/globals.js](libraries/js/globals.js)
- [libraries/js/ios_core.js](libraries/js/ios_core.js)
- [libraries/js/memops.js](libraries/js/memops.js)
- [libraries/js/native.js](libraries/js/native.js)
- [libraries/js/strace.js](libraries/js/strace.js)
- [libraries/js/utils.js](libraries/js/utils.js)
- [libraries/soc_server.py](libraries/soc_server.py)
- [modules/content_providers/content_provider_query.med](modules/content_providers/content_provider_query.med)
- [modules/content_providers/file_provider_implemetation.med](modules/content_providers/file_provider_implemetation.med)
- [modules/helpers/android_net_uri.med](modules/helpers/android_net_uri.med)
- [modules/intents/broadcasts.med](modules/intents/broadcasts.med)
- [modules/intents/start_activity.med](modules/intents/start_activity.med)
- [modules/ipc/binder_tracer.med](modules/ipc/binder_tracer.med)
- [modules/risky_api_calls/create_package_context.med](modules/risky_api_calls/create_package_context.med)
- [snippets/redirect_intent.js](snippets/redirect_intent.js)

</details>



## Purpose and Scope

This document describes Medusa's capabilities for monitoring Android Intent communications and URI operations. These features allow for dynamic analysis of how applications interact with each other and handle potentially sensitive data through Intents, URIs, and Content Providers. By intercepting and analyzing these communication mechanisms, Medusa provides visibility into application behavior, potential security vulnerabilities, and data handling practices.

For information about WebView analysis that often involves URI handling, see [WebView Analysis](#4.4).
For information about JNI and native code that might process Intent data, see [JNI and Native Code Analysis](#4.5).

## Understanding Android Intent and URI Monitoring

### What are Intents and URIs in Android?

Intents are messaging objects used by Android applications to request actions from components. They serve as the primary inter-component communication (ICC) mechanism within and between applications. URIs (Uniform Resource Identifiers) often form a critical part of Intents by identifying resources or specifying targets for operations.

Monitoring these mechanisms is essential for security analysis because:

1. Intents may contain sensitive data in their extras
2. URIs often include sensitive information in query parameters
3. Intent-based vulnerabilities are common in Android (intent hijacking, intent spoofing)
4. Content URIs may expose access to private files and data

## Medusa's Intent and URI Monitoring Architecture

Medusa monitors Android Intents and URIs by hooking into key Android framework methods using Frida's instrumentation capabilities.

```mermaid
graph TD
    subgraph "Android Application"
        Activity["Activity Classes"]
        Context["Context Classes"]
        Intent["Intent Objects"]
        Uri["android.net.Uri"]
        ContentProvider["ContentProvider"]
    end
    
    subgraph "Medusa Monitoring Modules"
        ActivityMonitor["start_activity.med<br>Activity Intent Monitoring"]
        BroadcastMonitor["broadcasts.med<br>Broadcast Intent Monitoring"]
        UriMonitor["android_net_uri.med<br>URI Operation Monitoring"]
        CPMonitor["content_provider_query.med<br>ContentProvider Monitoring"]
        FPMonitor["file_provider_implementation.med<br>FileProvider Monitoring"]
    end
    
    subgraph "Medusa Core Functions"
        DumpIntent["dumpIntent()<br>Intent Data Extraction"]
        DumpFilter["dumpIntentFilter()<br>IntentFilter Analysis"]
        ExportedCheck["isActivityExported()<br>Security Analysis"]
        SendToMonitor["sendIntentToMonitor()<br>Data Reporting"]
    end
    
    Activity --> ActivityMonitor
    Context --> BroadcastMonitor
    Uri --> UriMonitor
    ContentProvider --> CPMonitor
    ContentProvider --> FPMonitor
    
    ActivityMonitor --> DumpIntent
    BroadcastMonitor --> DumpIntent
    BroadcastMonitor --> DumpFilter
    
    DumpIntent --> ExportedCheck
    DumpIntent --> SendToMonitor
    
    Intent -.-> DumpIntent
    Intent -.-> SendToMonitor
```

Sources: [libraries/js/android_core.js:96-149](), [modules/intents/start_activity.med:1-73](), [modules/intents/broadcasts.med:1-228](), [modules/helpers/android_net_uri.med:1-101]()

## Intent Monitoring Components

### Activity Intent Monitoring

The `start_activity.med` module hooks various `Activity` methods to intercept Intent operations:

```mermaid
flowchart TD
    subgraph "Activity Method Hooks"
        ONI["onNewIntent()"]
        SA["startActivity()"]
        SAs["startActivities()"]
        SAFR["startActivityForResult()"]
        SAIN["startActivityIfNeeded()"]
        SR["setResult()"]
    end
    
    subgraph "Intent Processing"
        DI["dumpIntent()"]
        IAE["isActivityExported()"]
        SITM["sendIntentToMonitor()"]
    end
    
    subgraph "Data Extracted"
        Component["Target Component"]
        Action["Intent Action"]
        Data["Intent Data/URI"]
        Extras["Intent Extras"]
        Flags["Intent Flags"]
        Exported["Is Component Exported?"]
    end
    
    ONI --> DI
    SA --> DI
    SAs --> DI
    SAFR --> DI
    SAIN --> DI
    SR --> DI
    
    DI --> Component
    DI --> Action
    DI --> Data
    DI --> Extras
    DI --> Flags
    DI --> IAE
    IAE --> Exported
    
    DI --> SITM
```

The module provides detailed logging of Intent operations, showing:
- The invoked Activity method
- Target component (package and class name)
- Intent action, data, extras, and flags
- Whether the target component is exported (security consideration)

The extracted data is both displayed in the console and sent to the monitoring system for analysis.

Sources: [modules/intents/start_activity.med:1-73](), [libraries/js/android_core.js:96-149]()

### Broadcast Intent Monitoring

The `broadcasts.med` module monitors broadcast Intents by hooking into `ContextWrapper` methods:

```mermaid
flowchart TD
    subgraph "Broadcast Method Hooks"
        SB["sendBroadcast()"]
        SSB["sendStickyBroadcast()"]
        RR["registerReceiver()"]
        SBAU["sendBroadcastAsUser()"]
        SBMP["sendBroadcastWithMultiplePermissions()"]
        SOB["sendOrderedBroadcast()"]
        SOBAU["sendOrderedBroadcastAsUser()"]
    end
    
    subgraph "Processing Functions"
        DI["dumpIntent()<br>Extract Intent data"]
        DIF["dumpIntentFilter()<br>Extract IntentFilter data"]
    end
    
    subgraph "IntentFilter Components"
        Actions["Actions"]
        Categories["Categories"]
        Schemes["Data Schemes"]
        Paths["Data Paths"]
        Types["MIME Types"]
        Auths["Authorities"]
    end
    
    SB --> DI
    SSB --> DI
    SBAU --> DI
    SBMP --> DI
    SOB --> DI
    SOBAU --> DI
    
    RR --> DIF
    
    DIF --> Actions
    DIF --> Categories
    DIF --> Schemes
    DIF --> Paths
    DIF --> Types
    DIF --> Auths
```

This module captures two key types of information:
1. Outgoing broadcasts - when an app sends a broadcast Intent
2. Intent filters - when an app registers to receive broadcasts

For dynamic broadcast receivers, it logs the IntentFilter details, which define what types of Intents the receiver will accept.

Sources: [modules/intents/broadcasts.med:1-228](), [libraries/js/android_core.js:96-149]()

## URI Monitoring Components

### URI Operation Monitoring

The `android_net_uri.med` module focuses on monitoring Android's `Uri` class operations:

```mermaid
flowchart TD
    subgraph "Uri Method Hooks"
        Parse["parse()"]
        GetQP["getQueryParameter()"]
        GetQPs["getQueryParameters()"]
        GetAuth["getAuthority()"]
        GetHost["getHost()"]
        GetScheme["getScheme()"]
    end
    
    subgraph "Processing Logic"
        CheckScheme["Check if common/custom scheme"]
        FilterParams["Filter query parameters"]
        HighlightParams["Highlight sensitive parameters"]
    end
    
    subgraph "Configuration Options"
        ShowCommon["show_common<br>Show common URI schemes"]
        ShowAllParams["show_all_query_params<br>Show all query parameters"]
    end
    
    Parse --> CheckScheme
    GetQP --> FilterParams
    GetQPs --> FilterParams
    GetAuth --> Log["Log URI information"]
    GetHost --> Log
    GetScheme --> Log
    
    FilterParams --> HighlightParams
    HighlightParams --> Log
    CheckScheme --> Log
    
    ShowCommon --> CheckScheme
    ShowAllParams --> FilterParams
```

The module provides several capabilities:
- Monitoring URI parsing operations
- Tracking query parameters, with special attention to sensitive information
- Highlighting custom URI schemes (potential deep link targets)
- Distinguishing between common schemes (http, https, content, file) and app-specific schemes

For query parameters, it uses a list of sensitive keywords to highlight potential security concerns.

Sources: [modules/helpers/android_net_uri.med:1-101](), [libraries/js/globals.js:10-14]()

### Content Provider Monitoring

The `content_provider_query.med` module monitors Content Provider operations:

```mermaid
flowchart TD
    subgraph "Content Provider Method Hooks"
        CPQuery["ContentProvider.query()"]
        CRQuery["ContentResolver.query()"]
        OpenFile["ContentResolver.openFile()"]
        OpenFD["ContentResolver.openFileDescriptor()"]
    end
    
    subgraph "Query Components Monitored"
        URI["Content URI"]
        Projection["Column Projection"]
        Selection["Selection Criteria"]
        Args["Selection Arguments"]
        Sort["Sort Order"]
    end
    
    CPQuery --> Monitor["Monitor and log query"]
    CRQuery --> Monitor
    OpenFile --> Monitor
    OpenFD --> Monitor
    
    Monitor --> URI
    Monitor --> Projection
    Monitor --> Selection
    Monitor --> Args
    Monitor --> Sort
```

This module captures Content Provider operations, which are a key mechanism for accessing structured data in Android.

Sources: [modules/content_providers/content_provider_query.med:1-123]()

### File Provider Monitoring

The `file_provider_implementation.med` module specifically monitors FileProvider, a special ContentProvider for sharing files:

```mermaid
flowchart TD
    subgraph "FileProvider Hooks"
        AddRoot["FileProvider$SimplePathStrategy.addRoot()"]
        AddRootB["FileProvider$b.a()<br>(Obfuscated version)"]
    end
    
    subgraph "Mapping Information"
        ContentURI["Content URI<br>content://authority/path"]
        FilePath["File Path<br>file://data/app/files/path"]
    end
    
    AddRoot --> Extract["Extract URI to file mapping"]
    AddRootB --> Extract
    
    Extract --> ContentURI
    Extract --> FilePath
    Extract --> Log["Log mapping relation"]
```

This module maps content URIs to their corresponding file paths, revealing how applications expose their internal files through Content Providers.

Sources: [modules/content_providers/file_provider_implemetation.med:1-56]()

## Key Implementation Details

### Intent Data Extraction (dumpIntent)

The `dumpIntent` function in `android_core.js` is the core function for extracting and analyzing Intent data:

```javascript
function dumpIntent(intent, redump=true) {
    // Extract data, action, extras, flags
    // Check if component is exported
    // Log information
    // Send data to monitor
}
```

This function:
1. Extracts basic Intent properties (data, action)
2. Determines if the target component is exported (security consideration)
3. Extracts and logs all extras with their types
4. Logs Intent flags
5. Sends the formatted data to the monitoring system

Sources: [libraries/js/android_core.js:96-149]()

### Security Analysis (isActivityExported)

The `isActivityExported` function checks if an Intent targets an exported component:

```javascript
function isActivityExported(intent) {
    try {
        const context = getApplicationContext();
        const packageManager = context.getPackageManager();  
        let resolveInfo = packageManager.resolveActivity(intent, 0);
        return resolveInfo.activityInfo.value.exported.value;
    }
    catch(error) {
        //console.log(error)
    }
}
```

This security check is critical as exported components can be potential attack vectors if not properly secured.

Sources: [libraries/js/android_core.js:259-268]()

### Sensitive Data Identification

Medusa uses a predefined list of keywords to identify potentially sensitive information in Intent extras and URI parameters:

```javascript
var filterKeyWords = ['fragment', 'browser', 'dest', 'url', 'path', 'uri', 'page', 'attachment', 
    'file', 'dir', 'http', 'navigat', 'link', 'redir', 'web', 'intent', 'html', 'domain', 
    'af_dp', 'next', 'target', 'go', 'continue', 'route'];
```

When these keywords are found in parameter names, they are highlighted in the logs, facilitating the identification of potential security issues.

Sources: [libraries/js/globals.js:10-14]()

## Example Outputs

### Activity Intent Monitoring

When an application starts an activity:

```
A_SA ====> startActivity(Intent { act=android.intent.action.VIEW dat=https://example.com })
    \_action: android.intent.action.VIEW
    \_data: https://example.com
    \_Flags: 0x10000000
(The intent is targeting an EXPORTED component)
```

### Broadcast Intent Monitoring

When an application registers a broadcast receiver:

```
[+] The application registers the receiver:com.example.app.MyReceiver
------------Actions--------------------------------
[android.intent.action.BOOT_COMPLETED, com.example.app.CUSTOM_ACTION]
---------------------------------------------------
------------Categories-----------------------------
[android.intent.category.DEFAULT]
---------------------------------------------------
```

### URI Operation Monitoring

When an application parses or queries a URI:

```
[+] Uri with custom scheme: myapp://open?id=12345&token=abc123
    \_key:id, value:12345
    \_key:token, value:abc123

[+] getScheme for Uri: content://com.example.provider/data/123
    \_returns:content
```

### Content Provider Monitoring

When an application queries a content provider:

```
Content Provider Query Detected: 
[+] URI: content://com.example.provider/users
    - Projection: [name,email,phone]
    - Selection: id=?
    - Selection Args: 12345
    - Sort Order: name ASC
```

### File Provider Monitoring

When a file provider maps a content URI to a file path:

```
[i] File Provider detected -> uri -> content://com.example.fileprovider/my_images/photo.jpg
    \
     for --->file:///data/data/com.example.app/files/Pictures/photo.jpg
```

## Usage and Configuration

### Using Intent and URI Monitoring

To use Intent and URI monitoring in Medusa:

1. Load the relevant modules through the Medusa module manager:
   - `helpers/android_net_uri` for URI monitoring
   - `intents/start_activity` for Activity Intent monitoring
   - `intents/broadcasts` for Broadcast Intent monitoring
   - `content_providers/content_provider_query` for Content Provider monitoring
   - `content_providers/file_provider_implementation` for FileProvider monitoring

2. Configure the options as needed, such as enabling or disabling specific features.

### Configuration Options

The URI monitoring module supports these configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `show_common` | Show common URI schemes (http, https, etc.) | false |
| `show_all_query_params` | Show all query parameters, not just sensitive ones | true |

## Security Considerations

Monitoring Intents and URIs can reveal important security insights:

1. **Component Exposure**: Identify exported components that could be accessible to other applications
2. **Sensitive Data Leakage**: Detect sensitive information in Intent extras or URI parameters
3. **Intent Hijacking Risk**: Identify Intents that could be intercepted by malicious applications
4. **File Exposure**: Discover how applications share internal files through content providers

By analyzing these patterns, Medusa helps identify potential security vulnerabilities in Android applications.

Sources: [libraries/js/android_core.js:96-149](), [libraries/js/android_core.js:259-268](), [modules/helpers/android_net_uri.med:1-101](), [modules/intents/start_activity.med:1-73](), [modules/intents/broadcasts.med:1-228]()

---

# Page: Spyware Detection

# Spyware Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/backdoor/backdoor_calls.med](modules/backdoor/backdoor_calls.med)
- [modules/helpers/cancel_system_exit.med](modules/helpers/cancel_system_exit.med)
- [modules/scratchpad.med](modules/scratchpad.med)
- [modules/spyware/keylogger.med](modules/spyware/keylogger.med)
- [modules/spyware/spyware_hooks.med](modules/spyware/spyware_hooks.med)

</details>



## Purpose and Scope

The Spyware Detection module in Medusa Framework provides comprehensive monitoring of potentially suspicious API calls that are commonly used by spyware applications on Android devices. This module helps security researchers identify applications that may be covertly accessing sensitive data, recording user activity, or extracting personal information.

This documentation covers the detection capabilities for various types of spyware behaviors including sensor access, data exfiltration, device information collection, and screen recording. For information about related security capabilities, see [JNI and Native Code Analysis](#4.5) or [Encryption Monitoring](#4.6).

Sources: [modules/spyware/spyware_hooks.med:1-389]()

## Overview

The Spyware Detection module intercepts calls to sensitive Android APIs using Frida's hooking capabilities to monitor applications at runtime without modifying their behavior. When suspicious API calls are detected, the module logs these events, providing valuable insights into potentially malicious activities.

```mermaid
flowchart TD
    subgraph "Medusa Framework"
        SpywareModule["Spyware Detection Module"]
    end
    
    subgraph "Monitored API Categories"
        SensorAccess["Sensor Access APIs"]
        DataExfiltration["Data Exfiltration APIs"]
        DeviceInfo["Device Information APIs"]
        ScreenCapture["Screen Capture APIs"]
    end
    
    subgraph "Device Sensors"
        Camera["Camera APIs"]
        Microphone["Audio Recording APIs"]
        Location["Location Services"]
    end
    
    subgraph "User Data"
        ContentProviders["Content Providers"]
        Clipboard["Clipboard Manager"]
        KeyLogging["Accessibility Services"]
        FileSystem["File System Access"]
    end
    
    subgraph "Device Identity"
        IMEI["Device IMEI/ID"]
        PhoneNumber["Phone Number"]
        CallState["Call State"]
        SystemProps["System Properties"]
    end
    
    SpywareModule --> SensorAccess
    SpywareModule --> DataExfiltration
    SpywareModule --> DeviceInfo
    SpywareModule --> ScreenCapture
    
    SensorAccess --> Camera
    SensorAccess --> Microphone
    SensorAccess --> Location
    
    DataExfiltration --> ContentProviders
    DataExfiltration --> Clipboard
    DataExfiltration --> KeyLogging
    DataExfiltration --> FileSystem
    
    DeviceInfo --> IMEI
    DeviceInfo --> PhoneNumber
    DeviceInfo --> CallState
    DeviceInfo --> SystemProps
```
**Diagram: Spyware Detection Categories and Monitored APIs**

Sources: [modules/spyware/spyware_hooks.med:5-387]()

## Monitored API Categories

The module monitors four main categories of suspicious behavior:

| Category | Description | Potential Spyware Use |
|----------|-------------|------------------------|
| Sensor Access | Monitoring access to device sensors | Recording conversations, tracking location, taking photos without consent |
| Data Exfiltration | Monitoring data access and extraction | Stealing messages, contacts, browser history, clipboard contents |
| Device Information | Monitoring device identity data collection | Uniquely identifying and tracking the device |
| Screen Capture | Monitoring screen recording attempts | Capturing sensitive information displayed on screen |

Sources: [modules/spyware/spyware_hooks.med:7-25]()

### Sensor Access Monitoring

```mermaid
classDiagram
    class "Camera" {
        open()
        open(int)
        startPreview()
    }
    
    class "MediaRecorder" {
        setAudioSource()
        setOutputFile()
        setCamera()
        start()
        stop()
    }
    
    class "AudioRecord" {
        read()
        getActiveMicrophones()
        getAudioSource()
        startRecording()
        stop()
    }
    
    class "LocationManager" {
        getLastKnownLocation()
    }
    
    class "Location" {
        getLatitude()
        getLongitude()
    }
    
    class "LocationListener" {
        onLocationChanged()
        onProviderDisabled()
        onStatusChanged()
    }
    
    "Spyware Detection" --> "Camera" : monitors
    "Spyware Detection" --> "MediaRecorder" : monitors
    "Spyware Detection" --> "AudioRecord" : monitors
    "Spyware Detection" --> "LocationManager" : monitors
    "Spyware Detection" --> "Location" : monitors
    "Spyware Detection" --> "LocationListener" : monitors
```
**Diagram: Sensor Access APIs Monitored by Spyware Detection**

The module monitors access to:

1. **Camera APIs**:
   - Detects when applications access the camera using `Camera.open()` and `Camera.startPreview()`
   - Logs when camera recording starts through `MediaRecorder.setCamera()`

2. **Microphone/Audio Recording**:
   - Monitors audio recording via `MediaRecorder` and `AudioRecord` classes
   - Captures when applications set audio sources, start/stop recording, and read audio data
   - Detects active microphone queries

3. **Location Services**:
   - Tracks location access through `LocationManager.getLastKnownLocation()`
   - Monitors retrieval of coordinates via `Location.getLatitude()` and `Location.getLongitude()`
   - Detects location change listeners and provider status changes

Sources: [modules/spyware/spyware_hooks.med:9-11](), [modules/spyware/spyware_hooks.med:27-42](), [modules/spyware/spyware_hooks.med:133-205](), [modules/spyware/spyware_hooks.med:209-316]()

### Data Exfiltration Monitoring

```mermaid
classDiagram
    class "ContentResolver" {
        query(Uri, String[], Bundle, CancellationSignal)
        query(Uri, String[], String, String[], String, CancellationSignal)
        query(Uri, String[], String, String[], String)
    }
    
    class "Uri" {
        parse(String)
    }
    
    class "ClipboardManager" {
        getText()
        getPrimaryClip()
        hasPrimaryClip()
        hasText()
    }
    
    class "AbstractCursor" {
        getColumnIndex(String)
    }
    
    class "Cursor" {
        getColumnIndex(String)
    }
    
    class "AccessibilityNodeInfo" {
        getText()
    }
    
    class "ContextWrapper" {
        openFileInput(String)
    }
    
    "Spyware Detection" --> "ContentResolver" : monitors
    "Spyware Detection" --> "Uri" : monitors
    "Spyware Detection" --> "ClipboardManager" : monitors
    "Spyware Detection" --> "AbstractCursor" : monitors
    "Spyware Detection" --> "Cursor" : monitors
    "Spyware Detection" --> "AccessibilityNodeInfo" : monitors
    "Spyware Detection" --> "ContextWrapper" : monitors
```
**Diagram: Data Exfiltration APIs Monitored by Spyware Detection**

The module monitors:

1. **Content Provider Access**:
   - Tracks queries to content providers via `ContentResolver.query()` methods
   - Logs URI parsing through `Uri.parse()`
   - Monitors database cursor operations via `AbstractCursor` and `Cursor` classes

2. **Clipboard Monitoring**:
   - Detects clipboard access via `ClipboardManager.getText()` and `ClipboardManager.getPrimaryClip()`
   - Logs when applications check for clipboard content

3. **Keylogging Detection**:
   - Monitors accessibility service abuse through `AccessibilityNodeInfo.getText()`
   - Additional keylogging detection is available in a dedicated module

4. **File System Access**:
   - Tracks file reading operations via `ContextWrapper.openFileInput()`

Sources: [modules/spyware/spyware_hooks.med:12-13](), [modules/spyware/spyware_hooks.med:22-23](), [modules/spyware/spyware_hooks.med:45-78](), [modules/spyware/spyware_hooks.med:318-385](), [modules/spyware/keylogger.med:1-40]()

### Device Information Monitoring

```mermaid
classDiagram
    class "TelephonyManager" {
        getLine1Number()
        getSimOperator()
        getCallState()
        getDeviceId()
        getImei()
    }
    
    class "SystemProperties" {
        get(String)
    }
    
    "Spyware Detection" --> "TelephonyManager" : monitors
    "Spyware Detection" --> "SystemProperties" : monitors
```
**Diagram: Device Information APIs Monitored by Spyware Detection**

The module monitors:

1. **Telephone Information**:
   - Detects when applications retrieve the phone number via `TelephonyManager.getLine1Number()`
   - Monitors SIM operator information access
   - Logs device identifier retrieval through `getDeviceId()` and `getImei()`
   - Tracks call state monitoring

2. **System Properties**:
   - Monitors system property queries via `SystemProperties.get()`

Sources: [modules/spyware/spyware_hooks.med:15-16](), [modules/spyware/spyware_hooks.med:20](), [modules/spyware/spyware_hooks.med:97-192]()

### Screen Capture Monitoring

```mermaid
classDiagram
    class "MediaProjectionManager" {
        createScreenCaptureIntent()
        getMediaProjection(int, Intent)
    }
    
    "Spyware Detection" --> "MediaProjectionManager" : monitors
```
**Diagram: Screen Capture APIs Monitored by Spyware Detection**

The module monitors:

1. **Screen Recording**:
   - Detects creation of screen capture intents
   - Logs when media projection is initiated for screen recording

Sources: [modules/spyware/spyware_hooks.med:21](), [modules/spyware/spyware_hooks.med:79-94]()

## Implementation Details

The Spyware Detection module uses Frida's JavaScript API to hook and monitor Android API calls. For each monitored API, the module:

1. Identifies the target class (e.g., `Camera`, `MediaRecorder`, `TelephonyManager`)
2. Hooks the relevant methods
3. Implements custom functionality that logs the call and its parameters
4. Calls the original method to maintain the application's functionality

For example, the implementation for camera monitoring looks like this:

```javascript
camera.open.overload.implementation = function(){
    colorLog('[+]Call to Camera.Open',{c: Color.Red});
    return this.open();
}

camera.open.overload('int').implementation = function(cmNUm){
    colorLog('[+]Call to Camera'+cmNUm+'.Open',{c: Color.Red});
    return this.open(cmNUm);
}
```

Sources: [modules/spyware/spyware_hooks.med:27-42]()

## Usage

To use the Spyware Detection module in Medusa:

1. Start Medusa
2. Use the module manager to load the spyware detection module:
   ```
   add spyware/spyware_hooks
   ```
3. Compile and run the module against your target application
4. Monitor the console output for detected spyware behaviors

For more focused keylogging detection, you can additionally load the dedicated keylogger module:
```
add spyware/keylogger
```

Sources: [modules/spyware/spyware_hooks.med:1-6](), [modules/spyware/keylogger.med:1-7]()

## Example Output

When suspicious API calls are detected, the module logs informative messages to the console. For example:

- Camera access: `[+]Call to Camera.Open`
- Location tracking: `[i] Application is getting latitude: 37.4219983`
- Clipboard monitoring: `[i] Application is trying to retrieve text from clipboard!`
- Device information: `[i] Application asks for device IMEI`

The logs are color-coded in the console for easier identification of potentially malicious activities.

Sources: [modules/spyware/spyware_hooks.med:29-30](), [modules/spyware/spyware_hooks.med:197](), [modules/spyware/spyware_hooks.med:327](), [modules/spyware/spyware_hooks.med:180-181]()

## Advanced Functionality

### Enhanced Debugging

For more detailed analysis, the spyware detection module can be used alongside other Medusa modules:

1. **Cancel System Exit**: Prevents the target application from terminating when suspicious behavior is detected
   ```
   add helpers/cancel_system_exit
   ```

2. **Backdoor Calls**: Monitors for potential backdoor behaviors
   ```
   add backdoor/backdoor_calls
   ```

3. **Custom Hooks**: Use the scratchpad module to add your own custom hooks
   ```
   add scratchpad
   ```

Sources: [modules/helpers/cancel_system_exit.med:1-27](), [modules/backdoor/backdoor_calls.med:1-47](), [modules/scratchpad.med:1-7]()

## Integration with Other Medusa Capabilities

The Spyware Detection module works best as part of a comprehensive security analysis:

- Use with [SSL Pinning Bypass](#4.1) to inspect encrypted traffic from potential spyware
- Combine with [Intent and URI Monitoring](#4.2) to track communication between app components
- Enhance with [File System Monitoring](#4.7) to detect data storage and exfiltration attempts

## Summary

The Spyware Detection module provides comprehensive monitoring of potentially suspicious API calls that could indicate spyware behavior. By monitoring sensor access, data exfiltration attempts, device information collection, and screen capturing, security researchers can identify applications that may be covertly accessing sensitive data or monitoring user activities.

---

# Page: WebView Analysis

# WebView Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/helpers/cancel_system_exit.med](modules/helpers/cancel_system_exit.med)
- [modules/scratchpad.med](modules/scratchpad.med)
- [modules/spyware/spyware_hooks.med](modules/spyware/spyware_hooks.med)

</details>



## Purpose and Scope

This document covers the WebView analysis capabilities of the Medusa framework. WebViews are a critical component in many Android applications, allowing them to display web content without launching an external browser. From a security perspective, WebViews often introduce vulnerabilities through insecure configurations, improper handling of user input, and unsafe JavaScript interfaces. Medusa provides tools to analyze and monitor WebView behavior at runtime, enabling security researchers to identify potential risks and vulnerabilities.

For analysis of native components that may interact with WebViews, see [JNI and Native Code Analysis](#4.5). For monitoring of data transmission that occurs within WebViews, see [Encryption Monitoring](#4.6).

## Overview of WebView Analysis in Medusa

Medusa's WebView analysis capabilities focus on runtime monitoring of WebView instances, their configurations, and interactions. The framework can intercept WebView method calls, JavaScript executions, and resource loading to provide visibility into how applications use WebViews and identify potential security issues.

```mermaid
graph TD
    subgraph "Medusa WebView Analysis"
        MedusaFramework["Medusa Framework"] --> ModuleManager["Module Manager"]
        ModuleManager --> WebViewModule["WebView Analysis Module"]
    end

    subgraph "Android Application"
        WebViewComponent["WebView Component"] --> WebViewClient["WebViewClient"]
        WebViewComponent --> WebChromeClient["WebChromeClient"]
        WebViewComponent --> JSInterface["JavaScript Interfaces"]
        WebViewComponent --> URLLoading["URL Loading"]
        WebViewComponent --> FileAccess["File Access"]
        WebViewComponent --> SSLHandling["SSL Error Handling"]
    end

    WebViewModule -.-> WebViewComponent
    WebViewModule -.-> WebViewClient
    WebViewModule -.-> WebChromeClient
    WebViewModule -.-> JSInterface
    WebViewModule -.-> URLLoading
    WebViewModule -.-> FileAccess
    WebViewModule -.-> SSLHandling
```

Sources: None (High-level overview based on system architecture)

## Key WebView Components Monitored

The WebView analysis capability in Medusa focuses on monitoring several critical components and methods of the Android WebView system:

### 1. WebView Configuration

Monitors WebView settings that can impact security, including:
- JavaScript enabling/disabling
- File access permissions
- Content access controls
- Plugin support
- Database and DOM storage access

### 2. WebViewClient Methods

Tracks methods that handle navigation, resource loading, and error conditions:
- `shouldOverrideUrlLoading`: Intercepts URL navigation
- `onReceivedSslError`: Monitors SSL error handling
- `shouldInterceptRequest`: Tracks resource loading
- `onPageStarted`/`onPageFinished`: Monitors page loading lifecycle

### 3. JavaScript Interfaces

Examines JavaScript interfaces exposed to WebViews, which are often sources of vulnerabilities:
- `addJavascriptInterface` calls
- Methods exposed to JavaScript
- Data passed through these interfaces

### 4. JavaScript Execution

Monitors JavaScript execution within WebViews:
- `evaluateJavascript` calls
- `loadUrl("javascript:...")` calls
- JavaScript callbacks and events

```mermaid
classDiagram
    class "android.webkit.WebView" {
        +loadUrl(String url)
        +loadData(String data, String mimeType, String encoding)
        +addJavascriptInterface(Object obj, String name)
        +evaluateJavascript(String script, ValueCallback callback)
        +getSettings()
    }
    
    class "android.webkit.WebViewClient" {
        +shouldOverrideUrlLoading(WebView view, String url)
        +onReceivedSslError(WebView view, SslErrorHandler handler, SslError error)
        +shouldInterceptRequest(WebView view, WebResourceRequest request)
        +onPageStarted(WebView view, String url, Bitmap favicon)
        +onPageFinished(WebView view, String url)
    }
    
    class "android.webkit.WebChromeClient" {
        +onJsAlert(WebView view, String url, String message, JsResult result)
        +onJsConfirm(WebView view, String url, String message, JsResult result)
        +onJsPrompt(WebView view, String url, String message, String defaultValue, JsPromptResult result)
        +onConsoleMessage(ConsoleMessage consoleMessage)
    }
    
    class "android.webkit.WebSettings" {
        +setJavaScriptEnabled(boolean flag)
        +setAllowFileAccess(boolean allow)
        +setAllowContentAccess(boolean allow)
        +setAllowFileAccessFromFileURLs(boolean flag)
        +setAllowUniversalAccessFromFileURLs(boolean flag)
        +setDomStorageEnabled(boolean flag)
    }
    
    "android.webkit.WebView" --> "android.webkit.WebSettings" : getSettings()
    "android.webkit.WebView" --> "android.webkit.WebViewClient" : setWebViewClient()
    "android.webkit.WebView" --> "android.webkit.WebChromeClient" : setWebChromeClient()
```

Sources: None (WebView API overview based on standard Android components)

## Common WebView Security Issues Detected

Medusa's WebView analysis helps identify several common security issues:

| Security Issue | Description | Detection Method |
|----------------|-------------|------------------|
| Insecure JavaScript Interfaces | Exposing sensitive methods to JavaScript | Monitoring `addJavascriptInterface` calls |
| SSL Error Bypassing | Accepting all SSL certificates | Hooking `onReceivedSslError` handling |
| File System Exposure | Allowing access to local files | Monitoring WebView settings like `setAllowFileAccess` |
| Insecure URL Loading | Loading content from untrusted sources | Tracking URL loading and navigation |
| JavaScript Injection | Vulnerable input sanitization | Monitoring JavaScript execution and URL loading |
| Universal File Access | Allowing cross-origin access to files | Tracking `setAllowUniversalAccessFromFileURLs` settings |
| DOM Storage Risks | Insecure data storage in WebViews | Monitoring DOM storage enabling and usage |

## How WebView Analysis Works in Medusa

The WebView analysis capability in Medusa works through a series of hooks that intercept WebView interactions at runtime. This process can be broken down into several steps:

```mermaid
sequenceDiagram
    participant User as "Security Researcher"
    participant Medusa as "Medusa Framework"
    participant App as "Target Application"
    participant WebView as "WebView Component"
    participant JavaScript as "JavaScript Environment"
    
    User->>Medusa: Add WebView Analysis Module
    User->>Medusa: Compile and Run
    Medusa->>App: Inject Frida Agent
    App->>WebView: Create WebView Instance
    
    Note over Medusa,WebView: Hook WebView Configuration
    WebView->>WebView: setJavaScriptEnabled(true)
    WebView-->>Medusa: Intercept and Log Setting
    
    Note over Medusa,WebView: Monitor Content Loading
    WebView->>WebView: loadUrl("https://example.com")
    WebView-->>Medusa: Intercept and Log URL
    
    Note over Medusa,JavaScript: Monitor JavaScript Interfaces
    WebView->>WebView: addJavascriptInterface(obj, "interface")
    WebView-->>Medusa: Intercept and Log Interface Details
    
    Note over Medusa,WebView: Monitor SSL Error Handling
    WebView->>WebView: onReceivedSslError()
    WebView-->>Medusa: Intercept and Log Error Handling
    
    Note over Medusa,JavaScript: Monitor JavaScript Execution
    WebView->>JavaScript: evaluateJavascript()
    JavaScript-->>Medusa: Intercept and Log Script
    
    User->>Medusa: View Analysis Results
```

Sources: None (Functional description of Medusa's hooking mechanism)

## WebView Risk Assessment Matrix

When analyzing WebViews with Medusa, the following risk assessment matrix helps prioritize findings:

| Configuration | Low Risk | Medium Risk | High Risk |
|---------------|----------|------------|-----------|
| JavaScript | Disabled | Enabled with limited interfaces | Enabled with sensitive interfaces |
| File Access | Disabled | Enabled with restrictions | Enabled with universal access |
| SSL Handling | Strict validation | Custom handling with validation | All certificates accepted |
| Content Sources | Trusted domains only | Mixed content with checks | Any content source |
| JavaScript Evaluation | No dynamic evaluation | Limited, sanitized evaluation | Unsanitized user input in scripts |
| Local Storage | No sensitive data | Encrypted sensitive data | Unencrypted sensitive data |

## Example Use Cases

### 1. Detecting Insecure SSL Handling

WebViews should properly validate SSL certificates. Many applications override the default behavior to accept all certificates, creating security vulnerabilities:

```
// Example of what Medusa can detect:
webViewClient.onReceivedSslError(WebView view, SslErrorHandler handler, SslError error) {
    // Insecure: accepts all SSL certificates
    handler.proceed();
}
```

### 2. Identifying Vulnerable JavaScript Interfaces

JavaScript interfaces can expose sensitive native functionality to web content:

```
// Example of risky behavior Medusa monitors:
webView.addJavascriptInterface(new ExposedFunctionality(), "Android");

// Where ExposedFunctionality might contain sensitive methods like:
public class ExposedFunctionality {
    @JavascriptInterface
    public File getFile(String path) {
        return new File(path);
    }
}
```

### 3. Monitoring Dangerous WebView Settings

```
// Example of dangerous settings Medusa can detect:
WebSettings settings = webView.getSettings();
settings.setJavaScriptEnabled(true);
settings.setAllowFileAccess(true);
settings.setAllowFileAccessFromFileURLs(true);
settings.setAllowUniversalAccessFromFileURLs(true);
```

## Integration with Other Medusa Modules

WebView analysis in Medusa can be combined with other modules for comprehensive application security testing:

```mermaid
graph TD
    WebViewAnalysis["WebView Analysis"]
    SSLBypass["SSL Pinning Bypass (#4.1)"]
    Encryption["Encryption Monitoring (#4.6)"]
    FileSystem["File System Monitoring (#4.7)"]
    JNIAnalysis["JNI Analysis (#4.5)"]
    
    WebViewAnalysis -- "Detect SSL handling" --> SSLBypass
    WebViewAnalysis -- "Monitor data transmission" --> Encryption
    WebViewAnalysis -- "Track file access" --> FileSystem
    WebViewAnalysis -- "Analyze native interfaces" --> JNIAnalysis
```

Sources: None (Interdependency overview based on module system architecture)

## Conclusion

WebView analysis is a crucial component of comprehensive mobile application security testing. Medusa's WebView analysis capabilities provide visibility into how applications use WebViews, enabling identification of potential vulnerabilities and risky configurations. By monitoring WebView instantiation, configuration, content loading, and JavaScript execution, security researchers can identify and address potential security issues before they can be exploited.

---

# Page: JNI and Native Code Analysis

# JNI and Native Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [modules/JNICalls/FindClass.med](modules/JNICalls/FindClass.med)
- [modules/JNICalls/RegisterNatives.med](modules/JNICalls/RegisterNatives.med)
- [modules/JNICalls/hook_art.med](modules/JNICalls/hook_art.med)
- [modules/code_loading/native_libs.med](modules/code_loading/native_libs.med)
- [modules/encryption/cipher_1.med](modules/encryption/cipher_1.med)
- [modules/encryption/cipher_3.med](modules/encryption/cipher_3.med)
- [modules/exploits/log4j.med](modules/exploits/log4j.med)
- [modules/file_system/asset_manager.med](modules/file_system/asset_manager.med)
- [modules/helpers/de_reflector.med](modules/helpers/de_reflector.med)
- [modules/services/notification_listener.med](modules/services/notification_listener.med)

</details>



## Overview

This page documents Medusa's capabilities for analyzing native code components and JNI (Java Native Interface) interactions in Android applications. Native code analysis is critical for comprehensive security assessments as many applications implement sensitive functionality or protection mechanisms in native libraries to evade detection or improve performance.

For information about application binary analysis more broadly, see [Native Library Analysis](#2.3). For memory dumping capabilities, see [Memory Dumping](#5.2).

## Architecture

Medusa provides several components for native code analysis that work together to enable comprehensive inspection of native libraries, JNI calls, and memory operations.

```mermaid
graph TD
    subgraph "Medusa Framework"
        MedusaCore["medusa.py"]
        NativeHandler["nativeHandler Class"]
        JNIModules["JNI Analysis Modules"]
        MemoryOps["Memory Operations"]
    end
    
    subgraph "Android Application"
        JavaLayer["Java Layer"]
        NativeLibs["Native Libraries (.so files)"]
        JNIBridge["JNI Bridge"]
    end
    
    subgraph "Analysis Capabilities"
        LibraryEnum["Library Enumeration"]
        MemoryDump["Memory Dumping"]
        JNICallMonitor["JNI Call Monitoring"]
        RegisterNatives["RegisterNatives Tracing"]
        MemorySearch["Memory Search"]
        LoadMonitor["Library Loading Monitor"]
    end
    
    MedusaCore --> NativeHandler
    MedusaCore --> JNIModules
    
    NativeHandler --> LibraryEnum
    NativeHandler --> MemoryDump
    NativeHandler --> MemoryOps
    
    MemoryOps --> MemorySearch
    
    JNIModules --> JNICallMonitor
    JNIModules --> RegisterNatives
    JNIModules --> LoadMonitor
    
    JNICallMonitor --> JNIBridge
    RegisterNatives --> JNIBridge
    LibraryEnum --> NativeLibs
    MemoryDump --> NativeLibs
    LoadMonitor --> NativeLibs
    
    JavaLayer <--> JNIBridge
    JNIBridge <--> NativeLibs
```

Sources: [libraries/natives.py](), [modules/JNICalls/RegisterNatives.med](), [modules/JNICalls/FindClass.med](), [modules/JNICalls/hook_art.med](), [modules/code_loading/native_libs.med]()

## Native Library Handler

The `nativeHandler` class is the core component for native code analysis in Medusa. It provides the capability to enumerate, load, and analyze native libraries in the target application.

```mermaid
classDiagram
    class nativeHandler {
        +base_directory: str
        +modules: list
        +device: Device
        +script: Script
        +prompt_: str
        +__init__(device)
        +__getitem__(key)
        +display_help()
        +dump(session, lib, free, base_address, size, package_name)
        +form_bytes(bytes)
        +form_scan_input(scan_str)
        +getModules(package, force)
        +loadLibrary(package, libname)
        +memraw(line, autodump)
        +memops(line)
        +on_message(message, data)
        +read_memory(offset, script_in, session_in, codejs_in, prolog_in, epilog_in, payload_in, prompt, free, size)
        +scan_memory(lib, pattern, session, script)
        +write_memory(offset, script_in, session_in, codejs_in, prolog_in, epilog_in, payload_in, bytes)
    }
```

Sources: [libraries/natives.py:16-480]()

### Key Capabilities

1. **Native Library Enumeration**: The `getModules` method enumerates all native libraries loaded in a target application.

2. **Library Loading**: The `loadLibrary` method can load a specific native library into a process.

3. **Memory Operations**: Methods like `memops`, `memraw`, `read_memory`, and `write_memory` provide granular control over memory inspection and manipulation.

4. **Memory Dumping**: The `dump` method extracts the content of a native library from memory for offline analysis.

## JNI Call Monitoring

Medusa provides modules for monitoring JNI interactions between Java and native code:

| Module | Description |
|--------|-------------|
| RegisterNatives | Monitors the registration of native methods with Java classes |
| FindClass | Tracks JNI FindClass calls that load Java classes from native code |
| hook_art | Hooks various JNI functions in the Android Runtime (ART) |

### RegisterNatives Monitoring

The RegisterNatives module tracks when native methods are registered with Java classes. This is a critical point of analysis as it reveals the integration between Java and native layers.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant JNI as "JNI Layer"
    participant Medusa as "Medusa"
    
    App->>JNI: Call RegisterNatives()
    JNI->>App: Register native method
    
    Medusa->>JNI: Hook _ZN3art3JNI15RegisterNativesEP7_JNIEnvP7_jclassPK15JNINativeMethodi
    JNI-->>Medusa: Intercept call
    Medusa->>Medusa: Log class name, method name, signature, function pointer
```

Sources: [modules/JNICalls/RegisterNatives.med:18-74]()

### Native Method Resolution

When monitoring JNI calls, Medusa captures and logs important details including:

1. Java class name
2. Native method name 
3. Method signature
4. Function pointer address
5. Library containing the native implementation
6. The offset of the function within the library

This information is crucial for:
- Understanding the boundary between Java and native code
- Identifying security-sensitive operations
- Facilitating further native code analysis

## Native Library Loading Detection

The `native_libs` module monitors when applications load native libraries, which is essential for understanding dynamic code loading behaviors:

```mermaid
flowchart TD
    A["Application"]
    B["System.loadLibrary()"]
    C["System.load()"]
    D["System.mapLibraryName()"]
    E["android_dlopen_ext()"]
    F["Native Library Loaded"]
    G["Medusa Monitor"]
    
    A-->B
    A-->C
    A-->D
    B-->E
    C-->E
    E-->F
    
    G-->|Hooks|B
    G-->|Hooks|C
    G-->|Hooks|D
    G-->|Hooks|E
    E-->|Reports|G
```

Sources: [modules/code_loading/native_libs.med:5-75]()

The module monitors these key methods:

- `System.loadLibrary()`: Loads a library by name
- `System.load()`: Loads a library from a specific path
- `System.mapLibraryName()`: Maps a library name to platform-specific format
- `android_dlopen_ext()`: Native function for loading shared libraries

## Memory Operations

Medusa provides a comprehensive set of memory operations for interactive analysis of native code:

| Operation | Command | Description |
|-----------|---------|-------------|
| Read Memory | `r@offset` | Read memory at specific offset |
| Write Memory | `w@offset` | Write bytes to memory at specific offset |
| Memory Scan | `scan` | Search memory for specific pattern |
| Dump Memory | `dump` | Extract memory region to file |

### Memory Reading and Dumping Process

```mermaid
sequenceDiagram
    participant User
    participant Medusa
    participant Frida
    participant Target
    
    User->>Medusa: Execute memops command
    Medusa->>Frida: Create session
    Frida->>Target: Attach to process
    Medusa->>User: Display interactive prompt
    
    alt Read Memory
        User->>Medusa: r@offset
        Medusa->>Frida: Create read script
        Frida->>Target: Read memory
        Target-->>Frida: Return memory data
        Frida-->>Medusa: Return data
        Medusa-->>User: Display memory content
    else Dump Library
        User->>Medusa: dump
        Medusa->>Frida: Create dump script
        Frida->>Target: Read entire memory region
        Target-->>Frida: Return memory data
        Frida-->>Medusa: Return data
        Medusa->>Medusa: Save to file
        Medusa-->>User: Display dump location
    end
```

Sources: [libraries/natives.py:238-311]()

## Advanced JNI Analysis

For more advanced JNI analysis, Medusa leverages a set of tools:

### JNI Function Hooking

The `hook_art.js` script hooks into the ART runtime's JNI functions to monitor all JNI operations. This includes:

- String operations (GetStringUTFChars, NewStringUTF)
- Class operations (FindClass, GetMethodID, GetStaticMethodID)
- Field operations (GetFieldID, GetStaticFieldID)
- Method calls (Call methods)

```mermaid
graph TD
    subgraph "JNI Function Hooking"
        FindJNI["Find JNI Functions in libart.so"]
        HookFuncs["Hook JNI Functions"]
        MonitorCalls["Monitor Function Calls"]
        LogData["Log Parameters and Return Values"]
    end
    
    subgraph "Key JNI Functions"
        GetString["GetStringUTFChars"]
        NewString["NewStringUTF"]
        FindClass["FindClass"]
        GetMethod["GetMethodID"]
        GetStatic["GetStaticMethodID"]
        RegNatives["RegisterNatives"]
    end
    
    FindJNI --> HookFuncs
    HookFuncs --> MonitorCalls
    MonitorCalls --> LogData
    
    HookFuncs --> GetString
    HookFuncs --> NewString
    HookFuncs --> FindClass
    HookFuncs --> GetMethod
    HookFuncs --> GetStatic
    HookFuncs --> RegNatives
```

Sources: [modules/JNICalls/hook_art.med:5-314]()

### De-Reflection for JNI Analysis

Medusa includes a de-reflection module that can help analyze reflection-based JNI calls, which are often used to obfuscate the use of native methods:

```mermaid
graph TD
    subgraph "De-Reflection Techniques"
        RefMethods["Monitor Reflection Methods"]
        ClassForName["Class.forName()"]
        GetDeclaredMethod["getDeclaredMethod()"]
        MethodInvoke["method.invoke()"]
    end
    
    subgraph "JNI Analysis"
        JNIBridge["JNI Bridge"]
        NativeMethods["Native Methods"]
    end
    
    RefMethods --> ClassForName
    RefMethods --> GetDeclaredMethod
    RefMethods --> MethodInvoke
    
    MethodInvoke --> JNIBridge
    JNIBridge --> NativeMethods
```

Sources: [modules/helpers/de_reflector.med:5-73]()

## Usage Examples

### Enumerating Native Libraries

To enumerate native libraries in a target application:

1. Use the nativeHandler's `getModules` method
2. Specify the package name and whether to force-start the application
3. The method returns a list of loaded native libraries

### Memory Operations

To perform memory operations on a native library:

1. Use the `memops` command with package name and library name
2. An interactive prompt appears with available commands
3. Use `r@offset` to read memory at a specific offset 
4. Use `w@offset` to write to memory
5. Use `scan` to search for patterns in memory
6. Use `dump` to extract the library to a file

### Monitoring JNI Calls

To monitor JNI interactions:

1. Add the appropriate JNI modules:
   - `add JNICalls/RegisterNatives`
   - `add JNICalls/FindClass`
   - `add JNICalls/hook_art`
2. Run the application
3. Observe JNI calls in the Medusa console

### Detecting Native Library Loading

To detect when native libraries are loaded:

1. Add the native library detection module:
   - `add code_loading/native_libs`
2. Run the application
3. The module will report when libraries are loaded using System.load or related methods

## Integration with Other Capabilities

JNI and native code analysis capabilities can be combined with other Medusa features:

- **SSL Pinning Bypass**: Identify and bypass SSL pinning implemented in native code
- **Spyware Detection**: Analyze native components for spyware capabilities
- **Encryption Monitoring**: Observe encryption operations in native libraries
- **Dynamic Code Loading**: Detect loading of malicious native libraries

## Conclusion

Medusa's JNI and native code analysis capabilities provide powerful tools for understanding and analyzing the native components of Android applications. By monitoring JNI calls, inspecting memory, and analyzing native libraries, security researchers can gain deeper insights into application behavior and identify potential vulnerabilities or malicious activity.

Sources: [README.md:191-194](), [libraries/natives.py](), [modules/JNICalls/RegisterNatives.med](), [modules/JNICalls/FindClass.med](), [modules/JNICalls/hook_art.med](), [modules/code_loading/native_libs.med]()

---

# Page: Encryption Monitoring

# Encryption Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/JNICalls/RegisterNatives.med](modules/JNICalls/RegisterNatives.med)
- [modules/JNICalls/hook_art.med](modules/JNICalls/hook_art.med)
- [modules/encryption/cipher_1.med](modules/encryption/cipher_1.med)
- [modules/encryption/cipher_2.med](modules/encryption/cipher_2.med)
- [modules/encryption/cipher_3.med](modules/encryption/cipher_3.med)
- [modules/exploits/log4j.med](modules/exploits/log4j.med)

</details>



Encryption Monitoring in the Medusa framework provides the ability to intercept, analyze, and log cryptographic operations performed by mobile applications. This capability allows security researchers to examine how applications implement encryption, identify potential weaknesses in cryptographic implementations, and extract sensitive information such as encryption keys, initialization vectors (IVs), and plaintext/ciphertext data.

## Overview

The Medusa framework offers multiple modules for monitoring encryption-related activities in Android applications. These modules primarily focus on hooking into Java Cryptographic Extension (JCE) framework components, particularly the `javax.crypto.Cipher` class, which is the core class for encryption and decryption operations in Java and Android applications.

```mermaid
graph TD
    subgraph "Encryption Monitoring System"
        CipherHooks["Cipher Hooks"]
        KeyExtraction["Key & IV Extraction"]
        AlgorithmDetection["Algorithm Detection"]
        DataCapture["Plaintext/Ciphertext Capture"]
    end
    
    subgraph "Java Cryptography Architecture"
        JavaCipher["javax.crypto.Cipher"]
        SecretKeySpec["javax.crypto.spec.SecretKeySpec"]
        PBEKeySpec["javax.crypto.spec.PBEKeySpec"]
        IVParameterSpec["javax.crypto.spec.IvParameterSpec"]
        SecureRandom["java.security.SecureRandom"]
    end
    
    subgraph "Application Crypto Operations"
        Encryption["Encryption Operations"]
        Decryption["Decryption Operations"]
        KeyGeneration["Key Generation"]
    end
    
    CipherHooks --> JavaCipher
    KeyExtraction --> SecretKeySpec
    KeyExtraction --> PBEKeySpec
    KeyExtraction --> IVParameterSpec
    AlgorithmDetection --> JavaCipher
    DataCapture --> JavaCipher
    
    JavaCipher --> Encryption
    JavaCipher --> Decryption
    SecretKeySpec --> KeyGeneration
    PBEKeySpec --> KeyGeneration
    SecureRandom --> KeyGeneration
```

Sources: [modules/encryption/cipher_2.med:1-130](), [modules/encryption/cipher_1.med:1-307]()

## Core Capabilities

The encryption monitoring modules provide the following key capabilities:

1. **Algorithm Identification**: Detect and log the encryption algorithms used by applications (AES, DES, RC4, etc.)
2. **Operation Mode Detection**: Determine whether encryption or decryption is being performed
3. **Key and IV Extraction**: Capture encryption keys and initialization vectors in both hexadecimal and ASCII formats
4. **Data Interception**: Monitor both input (plaintext/ciphertext) and output (ciphertext/plaintext) data
5. **Parameter Analysis**: Examine additional cryptographic parameters and configuration settings

## Hooking Mechanism

The encryption monitoring modules hook into various methods of the `javax.crypto.Cipher` class and related cryptographic components. The primary methods targeted include:

| Method | Purpose | Information Captured |
|--------|---------|----------------------|
| `getInstance()` | Creates a Cipher instance for a specific algorithm | Algorithm type and provider |
| `init()` | Initializes Cipher with mode, key, and parameters | Operation mode, encryption key, initialization vector |
| `doFinal()` | Performs the actual encryption/decryption | Input and output data |
| `update()` | Processes chunks of data | Partial input and output data |
| `getIV()` | Retrieves the initialization vector | IV value |

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Cipher as "javax.crypto.Cipher"
    participant Medusa as "Medusa Hooks"
    
    App->>Cipher: getInstance("AES/CBC/PKCS5Padding")
    Medusa->>Medusa: Log algorithm details
    Cipher->>App: Return Cipher instance
    
    App->>Cipher: init(Cipher.ENCRYPT_MODE, secretKey, ivSpec)
    Medusa->>Medusa: Extract & log key and IV
    Medusa->>Medusa: Log operation mode (Encrypting)
    
    App->>Cipher: doFinal(plaintext)
    Medusa->>Medusa: Capture input plaintext
    Cipher->>App: Return ciphertext
    Medusa->>Medusa: Capture output ciphertext
```

Sources: [modules/encryption/cipher_2.med:13-30](), [modules/encryption/cipher_2.med:33-71](), [modules/encryption/cipher_2.med:78-127]()

## Module Implementation

Medusa provides multiple encryption monitoring modules with varying levels of detail and focus:

### 1. Basic Cipher Monitoring (cipher_1)

This module provides basic monitoring of `javax.crypto.Cipher` operations, capturing algorithm details, keys, and data.

Key hooks:
- Monitors `Cipher.getInstance()` to log algorithm types
- Hooks `Cipher.init()` to capture keys and initialization parameters
- Intercepts `Cipher.doFinal()` to log input and output data

Sources: [modules/encryption/cipher_1.med:9-259]()

### 2. Enhanced Cipher Monitoring (cipher_2)

This module offers more detailed monitoring with improved data presentation:

- Color-coded output for better readability
- ASCII representation of encryption keys for easier analysis
- Separate monitoring of encryption vs. decryption operations
- Detailed capture of both input and output data

The module specifically targets:
- Different initialization method overloads with various parameter combinations
- All variants of the `doFinal()` method to ensure complete data capture

Sources: [modules/encryption/cipher_2.med:6-127]()

### 3. Comprehensive Cipher Monitoring (cipher_3)

This is the most detailed module, providing extensive coverage of all Cipher operations:

- Hooks into virtually all methods and overloads of the Cipher class
- Captures performance metrics and timing information
- Monitors additional cryptographic components like SecureRandom
- Offers more detailed debugging information

Sources: [modules/encryption/cipher_3.med:9-445]()

## Native Code Encryption Monitoring

For applications that implement encryption in native code (C/C++), Medusa also provides complementary modules for monitoring JNI (Java Native Interface) calls related to cryptographic operations:

```mermaid
graph TD
    subgraph "Encryption Monitoring"
        JavaCipherMonitor["Java Cipher Monitoring"]
        NativeCipherMonitor["Native Cipher Monitoring"]
    end
    
    subgraph "Implementation Types"
        JavaImpl["Java-based Encryption"]
        NativeImpl["Native-based Encryption"]
        JNIBridge["JNI Bridge"]
    end
    
    subgraph "Medusa JNI Modules"
        RegisterNatives["RegisterNatives Module"]
        HookArt["Hook_Art Module"]
    end
    
    JavaCipherMonitor --> JavaImpl
    NativeCipherMonitor --> JNIBridge
    JNIBridge --> NativeImpl
    
    RegisterNatives --> JNIBridge
    HookArt --> JNIBridge
```

The JNI monitoring modules provide:
- Detection of native method registration for cryptographic functions
- Monitoring of JNI calls related to encryption/decryption
- Tracking of native library loading that might contain cryptographic implementations

Sources: [modules/JNICalls/RegisterNatives.med:20-73](), [modules/JNICalls/hook_art.med:58-312]()

## Usage Examples

### Monitoring AES Encryption

When an application performs AES encryption, the module would capture and display:

```
[+] Algorithm: AES/CBC/PKCS5Padding Operation: Encrypting
    [-] Key (hex): A1B2C3D4E5F6A1B2C3D4E5F6A1B2C3D4
        [-] Key (Ascii): ¡²ÃÔåö¡²ÃÔåö¡²ÃÔ
    [-] IV (hex): F1E2D3C4B5A6F1E2D3C4B5A6F1E2D3C4
[ -------------------- ByteArray IN (Ascii) ------------------- :
This is the secret message to encrypt]
```

### Monitoring RSA Decryption

For RSA operations, the module would show:

```
[+] Algorithm: RSA/ECB/PKCS1Padding Operation: Decrypting
    [-] Key (hex): [Long RSA key displayed in hex format]
[ -------------------- ByteArray IN (Ascii) ------------------- :
[Encrypted data in binary format]]
[ -------------------- BytesOUT (Ascii) ------------------- :
Decrypted message text]
```

## Integration with Other Modules

Encryption monitoring works in conjunction with other Medusa modules to provide comprehensive security analysis:

1. **SSL Pinning Bypass** (page 4.1): Captures encrypted HTTPS traffic after bypassing SSL certificate pinning
2. **WebView Analysis** (page 4.4): Monitors JavaScript-based cryptographic operations
3. **JNI and Native Code Analysis** (page 4.5): Detects native cryptographic implementations
4. **File System Monitoring** (page 4.7): Identifies where encrypted data is stored

## Best Practices for Analyzing Encryption

When using the encryption monitoring modules:

1. Start with the simplest module (cipher_2) for initial analysis
2. Use the more comprehensive modules if additional details are needed
3. Enable JNI monitoring if native encryption is suspected
4. Look for hardcoded encryption keys, which represent a security vulnerability
5. Check if weak encryption algorithms (DES, RC4) are being used
6. Examine how keys are generated and stored

## Conclusion

Encryption monitoring in Medusa provides powerful capabilities for analyzing how mobile applications implement cryptography. By intercepting and examining encryption operations, security researchers can identify potential vulnerabilities, extract sensitive cryptographic material, and gain deeper insights into an application's security posture.

This functionality is particularly valuable when analyzing financial applications, secure messaging apps, or any software handling sensitive data where proper encryption implementation is critical for security.

---

# Page: File System Monitoring

# File System Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/content_providers/content_provider_query.med](modules/content_providers/content_provider_query.med)
- [modules/content_providers/file_provider_implemetation.med](modules/content_providers/file_provider_implemetation.med)
- [modules/file_system/file_class.med](modules/file_system/file_class.med)
- [modules/file_system/file_monitor_and_dump.med](modules/file_system/file_monitor_and_dump.med)
- [modules/file_system/file_write.med](modules/file_system/file_write.med)
- [modules/firebase/firebase_firestore.med](modules/firebase/firebase_firestore.med)
- [modules/helpers/application_logcat.med](modules/helpers/application_logcat.med)
- [modules/ipc/binder_tracer.med](modules/ipc/binder_tracer.med)
- [modules/risky_api_calls/create_package_context.med](modules/risky_api_calls/create_package_context.med)
- [modules/risky_api_calls/risky_grant_uri_perm.med](modules/risky_api_calls/risky_grant_uri_perm.med)
- [snippets/stetho.js](snippets/stetho.js)

</details>



## Purpose and Scope

This document explains the file system monitoring capabilities in the Medusa framework. These features enable security researchers to track, intercept, and analyze all file-related operations performed by Android applications, including standard file operations, content provider queries, and file sharing through FileProvider.

For related functionality, see [Content Provider Analysis](#4.2) and [Encryption Monitoring](#4.6).

## Overview

Medusa's file system monitoring modules provide comprehensive visibility into how applications interact with the file system, including file creation, reading, writing, and accessing files through content providers. The monitoring is achieved by hooking relevant Java classes and their methods using Frida's dynamic instrumentation capabilities.

```mermaid
graph TD
    subgraph "Medusa File System Monitoring"
        FileOperations["File Operations<br>Monitor"]
        ContentProviders["Content Provider<br>Monitor"]
        FileProviders["FileProvider<br>Monitor"]
        FileContent["File Content<br>Dumper"]
    end
    
    subgraph "Target APIs"
        JavaIO["java.io<br>Classes"]
        ContentResolver["ContentResolver<br>APIs"]
        AndroidFileProvider["AndroidX FileProvider"]
        LibC["Native libc<br>File Operations"]
    end
    
    FileOperations -->|"Hooks"| JavaIO
    ContentProviders -->|"Hooks"| ContentResolver
    FileProviders -->|"Hooks"| AndroidFileProvider
    FileContent -->|"Intercepts"| JavaIO
    FileContent -->|"Optional"| LibC
    
    JavaIO -->|"Creates/Uses"| FDs["File<br>Descriptors"]
    ContentResolver -->|"Accesses"| URIs["content://<br>URIs"]
    AndroidFileProvider -->|"Maps"| FileToURI["File to URI<br>Mappings"]
    
    FDs -->|"Points to"| FSFiles["Filesystem<br>Files"]
    URIs -->|"Resolves to"| FSFiles
    FileToURI -->|"Enables sharing"| FSFiles
```

Sources: [modules/file_system/file_write.med](), [modules/file_system/file_class.med](), [modules/content_providers/content_provider_query.med](), [modules/content_providers/file_provider_implemetation.med]()

## Key Monitoring Capabilities

### Standard File Operations

The Medusa framework monitors standard Java file operations by hooking the following classes:
- `java.io.File`: File creation and manipulation
- `java.io.FileInputStream`: File reading operations
- `java.io.FileOutputStream`: File writing operations

These hooks capture file paths, read/write operations, and optionally their contents.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant FileClasses as "java.io Classes"
    participant Medusa as "Medusa Hooks"
    participant FileSystem as "File System"
    
    App->>FileClasses: Create File object
    FileClasses->>Medusa: Hook intercepts constructor
    Medusa->>FileClasses: Log file path
    FileClasses->>FileSystem: Create file reference
    
    App->>FileClasses: Open FileInputStream
    FileClasses->>Medusa: Hook intercepts stream creation
    Medusa->>FileClasses: Track file descriptor
    FileClasses->>FileSystem: Open file for reading
    
    App->>FileClasses: Read data
    FileClasses->>Medusa: Hook intercepts read call
    Medusa->>FileClasses: Log read operation and content
    FileClasses->>FileSystem: Read file content
    FileSystem-->>FileClasses: Return data
    FileClasses-->>App: Return data
    
    App->>FileClasses: Open FileOutputStream
    FileClasses->>Medusa: Hook intercepts stream creation
    Medusa->>FileClasses: Track file descriptor
    FileClasses->>FileSystem: Open file for writing
    
    App->>FileClasses: Write data
    FileClasses->>Medusa: Hook intercepts write call
    Medusa->>FileClasses: Log write operation and content
    FileClasses->>FileSystem: Write file content
```

Sources: [modules/file_system/file_write.med:6-84](), [modules/file_system/file_class.med:6-34]()

### File Descriptor Tracking

Medusa maintains a mapping between file descriptors and their corresponding file paths, allowing for comprehensive monitoring even when applications only reference file descriptors.

The framework uses several tracking dictionaries to maintain these associations:
- `TraceFD`: Maps file descriptor IDs to file paths
- `TraceFS`: Maps FileInputStream/FileOutputStream instances to file paths
- `TraceFile`: Maps File object instances to file paths
- `TraceSysFD`: Maps system-level file descriptors to file paths

This tracking enables monitoring of both Java and native file operations.

Sources: [modules/file_system/file_monitor_and_dump.med:25-29]()

### Content Provider Monitoring

Android applications often access files through Content Providers using the `content://` URI scheme. Medusa monitors these operations by hooking:

- `android.content.ContentProvider.query`: Intercepts direct queries on content providers
- `android.content.ContentResolver.query`: Intercepts client-side queries to content providers
- `android.content.ContentResolver.openFile`: Monitors file access through content providers
- `android.content.ContentResolver.openFileDescriptor`: Tracks file descriptor access

```mermaid
graph TD
    subgraph "Content Provider Operations"
        Query["ContentResolver.query()"]
        OpenFile["ContentResolver.openFile()"]
        OpenFD["ContentResolver.openFileDescriptor()"]
    end
    
    subgraph "Medusa Hooks"
        QueryHook["Query Hook"]
        OpenFileHook["OpenFile Hook"]
        OpenFDHook["OpenFileDescriptor Hook"]
    end
    
    subgraph "Data Captured"
        URI["Content URI"]
        Projection["Projection/Columns"]
        Selection["Selection/Where"]
        SortOrder["Sort Order"]
        Mode["Access Mode"]
    end
    
    Query --> QueryHook
    OpenFile --> OpenFileHook
    OpenFD --> OpenFDHook
    
    QueryHook --> URI
    QueryHook --> Projection
    QueryHook --> Selection
    QueryHook --> SortOrder
    
    OpenFileHook --> URI
    OpenFileHook --> Mode
    
    OpenFDHook --> URI
    OpenFDHook --> Mode
```

Sources: [modules/content_providers/content_provider_query.med:8-121]()

### FileProvider Monitoring

Android's `FileProvider` mechanism allows applications to securely share files with other applications. Medusa monitors the mapping between file paths and content URIs by hooking:

- `androidx.core.content.FileProvider$SimplePathStrategy.addRoot`: Logs the mapping between URI paths and file system paths
- Alternative implementations (e.g., obfuscated classes): Falls back to hooking common class names used for FileProvider

This allows for tracking how applications expose their files through content:// URIs.

Sources: [modules/content_providers/file_provider_implemetation.med:9-54]()

## Detailed File Content Monitoring

The `file_monitor_and_dump.med` module provides comprehensive monitoring of file operations with content analysis capabilities. This module:

1. Hooks standard Java file I/O classes 
2. Optionally hooks native libc functions (open, read, write)
3. Maintains mappings between file descriptors and paths
4. Configurable content dumping based on file patterns

### Configuration Options

The module supports the following configuration options:

| Option | Purpose | Default |
|--------|---------|---------|
| `printEnable` | Enable/disable data dumping | `true` |
| `printLibc` | Enable/disable libc hooks | `false` |
| `printStackTrace` | Print stack trace for each hook | `false` |
| `dump_ascii_If_Path_contains` | File patterns to dump as ASCII | `.log`, `.xml`, `.prop` |
| `dump_hex_If_Path_NOT_contains` | File patterns to exclude from hex dumps | `.png`, `/proc/self/task`, etc. |
| `dump_raw_If_Path_NOT_contains` | File patterns to exclude from libc dumps | `.png`, `/proc/self/task`, etc. |

Sources: [modules/file_system/file_monitor_and_dump.med:9-23]()

### File Content Capturing

The module can display file content in several formats:

1. ASCII text dump: For readable text-based files like XML, logs, and properties
2. Hexadecimal dump: For binary files or files with non-printable characters
3. Raw memory dump: For direct memory access via libc operations

The content display format is selected automatically based on the file path patterns configured in the module settings.

```mermaid
flowchart TD
    FileOp["File Operation<br>Detected"]
    CheckPath["Check File Path"]
    CheckPrintEnable["Check printEnable<br>Configuration"]
    
    FileOp --> CheckPrintEnable
    
    CheckPrintEnable -->|"printEnable=false"| Skip["Skip Dump"]
    CheckPrintEnable -->|"printEnable=true"| CheckPath
    
    CheckPath -->|"Matches dump_ascii pattern"| ASCIIDump["Dump as ASCII Text"]
    CheckPath -->|"Doesn't match dump_hex exclusion"| HexDump["Dump as Hexadecimal"]
    CheckPath -->|"Other cases"| Skip
    
    subgraph "For libc Operations"
        LibcOp["Libc Operation<br>Detected"]
        CheckLibcPrint["Check printLibc<br>Configuration"]
        
        LibcOp --> CheckLibcPrint
        CheckLibcPrint -->|"printLibc=false"| SkipLibc["Skip Libc Dump"]
        CheckLibcPrint -->|"printLibc=true"| CheckLibcPath["Check File Path"]
        
        CheckLibcPath -->|"Doesn't match dump_raw exclusion"| RawDump["Dump Raw Bytes"]
        CheckLibcPath -->|"Matches exclusion"| SkipLibc
    end
```

Sources: [modules/file_system/file_monitor_and_dump.med:358-404]()

### Native File Operations

For deeper visibility, the module can optionally hook native libc file operations:

- `open`: Captures file path and resulting file descriptor
- `read`: Monitors data read from file descriptors
- `write`: Monitors data written to file descriptors

This provides visibility into file operations performed at the native level, which might bypass Java's file I/O classes.

Sources: [modules/file_system/file_monitor_and_dump.med:302-354]()

## Integration with Other Medusa Features

File system monitoring integrates with other Medusa features:

1. **Application Logs**: The `helpers/application_logcat.med` module can be used alongside file monitoring to correlate file operations with application log messages.

2. **Firebase Monitoring**: The `firebase/firebase_firestore.med` module complements file monitoring by tracking cloud database operations, providing a comprehensive view of both local and remote data storage.

3. **Risky API Calls**: Modules like `risky_api_calls/risky_grant_uri_perm.med` monitor potentially dangerous file sharing mechanisms that could lead to unauthorized file access.

Sources: [modules/helpers/application_logcat.med](), [modules/firebase/firebase_firestore.med](), [modules/risky_api_calls/risky_grant_uri_perm.med]()

## Usage Examples

### Basic File Operation Monitoring

To monitor basic file operations without content dumping:

1. Launch Medusa with the target application
2. Add the `file_system/file_write` module to monitor file write operations
3. Add the `file_system/file_class` module to monitor File class operations
4. Compile and run the script against the application

This will log all file operations without capturing content, which is useful for initial reconnaissance.

### Complete File System Monitoring

For comprehensive file system monitoring, including content:

1. Launch Medusa with the target application
2. Add the `file_system/file_monitor_and_dump` module
3. Add the `content_providers/content_provider_query` module
4. Add the `content_providers/file_provider_implemetation` module
5. Compile and run the script against the application

This will provide full visibility into all file operations, including content provider access and file content.

### Custom Configuration

To customize the monitoring behavior:

1. Launch Medusa with the target application
2. Add the `file_system/file_monitor_and_dump` module
3. Modify the CONFIG object in the module code to match your requirements:
   - Adjust which file types are dumped as ASCII or hex
   - Enable/disable libc hooking
   - Enable/disable stack traces
4. Compile and run the script against the application

This allows for focused monitoring of specific file types or operations.

Sources: [modules/file_system/file_monitor_and_dump.med:9-23]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/helpers/translator.med](modules/helpers/translator.med)
- [modules/ios/URIs/deeplinks.imed](modules/ios/URIs/deeplinks.imed)
- [modules/ipc/bundle_trace_get_methods.med](modules/ipc/bundle_trace_get_methods.med)
- [modules/memory_dump/dump_dex.med](modules/memory_dump/dump_dex.med)
- [modules/memory_dump/dump_dyndex.med](modules/memory_dump/dump_dyndex.med)
- [modules/memory_dump/dump_jiagu.med](modules/memory_dump/dump_jiagu.med)
- [utils/abx_to_xml.py](utils/abx_to_xml.py)
- [utils/google_trans_new.py](utils/google_trans_new.py)
- [utils/process_file_bytes.py](utils/process_file_bytes.py)

</details>



This page documents the advanced capabilities of the Medusa framework that go beyond basic API monitoring. These features enable deeper analysis and manipulation of mobile applications, providing security researchers with powerful tools to investigate sophisticated threats and hidden functionality. For information about the core features of Medusa, see [Core Components](#2).

## Dynamic Code Loading Detection

Dynamic code loading is a technique used by applications to execute code that wasn't part of the original package. While legitimate apps may use this for feature modularization, malware often employs it to hide malicious functionality. Medusa provides robust capabilities to detect and analyze dynamically loaded code.

```mermaid
graph TD
    subgraph "Dynamic Code Loading Detection Flow"
        A["Application"] --> B["ClassLoader Implementations"]
        B --> C1["DexClassLoader"]
        B --> C2["PathClassLoader"] 
        B --> C3["DelegateLastClassLoader"]
        B --> C4["InMemoryDexClassLoader"]
        
        C1 --> D["Medusa Hooks"]
        C2 --> D
        C3 --> D
        C4 --> D
        
        D --> E["Extract DEX Files"]
        D --> F["Log Loading Events"]
        
        E --> G["/data/data/{packageName}/files/dump_*"]
    end
```

The framework intercepts constructor calls to various `ClassLoader` implementations that are commonly used to load DEX files at runtime. When these loaders are invoked, Medusa captures the loaded DEX file and writes it to the application's storage directory for further analysis.

Sources: [modules/memory_dump/dump_dyndex.med:7-106]()

## Memory Dumping

Medusa offers multiple memory dumping mechanisms to extract code and data from running applications, which is particularly valuable when analyzing obfuscated or protected applications.

### Standard DEX Dumping

The standard DEX dumping functionality targets all DEX files loaded in memory by hooking the Android Runtime (ART) `ClassLinker::DefineClass` function.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ART as "Android Runtime"
    participant Medusa as "Medusa Framework"
    participant FS as "File System"
    
    App->>ART: Load DEX file
    ART->>ART: Call DefineClass
    Medusa->>ART: Hook DefineClass
    Medusa->>Medusa: Extract DEX data
    Medusa->>FS: Write to file system
    Note over Medusa,FS: /data/data/[packageName]/files/dump_dex_[packageName]/
```

This method works by intercepting the process of defining classes from DEX files at the ART level, extracting the entire DEX file from memory, and saving it to the application's private storage directory.

Sources: [modules/memory_dump/dump_dex.med:61-117]()

### Protected Application Unpacking

Some applications use protection tools like Jiagu (360) or Legu (Tencent) that employ sophisticated techniques to hide their DEX files. Medusa provides specialized unpacking capabilities for these protection mechanisms.

```mermaid
graph TD
    A["Protected App"] --> B["libdexfile.so"]
    B --> C["_ZN3art13DexFileLoader10OpenCommonE..."]
    C --> D["Medusa Hook"]
    D --> E["Extract Magic Bytes"]
    D --> F["Calculate DEX Size"]
    D --> G["Dump to File System"]
    G --> H["/data/data/[packageName]/files/dump_dex_[packageName]/"]
```

This unpacker works by intercepting low-level DEX loading functions in the Android runtime and extracting the DEX files at the moment they're loaded, before any additional protection layers can be applied.

Sources: [modules/memory_dump/dump_jiagu.med:61-91]()

## Application Translation

Medusa includes a powerful real-time translation system to help analysts work with applications in foreign languages. This feature automatically translates UI text elements into English (or other languages if configured).

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant UI as "UI Components"
    participant Hook as "Frida Hooks"
    participant Medusa as "Medusa Core"
    participant Google as "Google Translate API"
    
    App->>UI: setText(originalText)
    UI->>Hook: Intercepted by Frida
    Hook->>Medusa: Send "trscrpt|" message with text
    Medusa->>Google: Request translation
    Google->>Medusa: Return translated text
    Medusa->>Hook: Send translation via recv()
    Hook->>UI: Apply translated text
    UI->>App: User sees translated UI
```

### Hooked UI Methods

The translation module intercepts the following UI methods:

| Class | Method | Purpose |
|-------|--------|---------|
| `android.widget.TextView` | `setText()` | Text display elements |
| `android.app.AlertDialog` | `setMessage()` | Dialog message content |
| `android.app.AlertDialog` | `setTitle()` | Dialog titles |
| `android.content.Context` | `getString()` | Resource string loading |

When text is passed to these methods, it's intercepted, sent to the Google Translate API, and replaced with the translated version before display.

Sources: [modules/helpers/translator.med:10-93](), [utils/google_trans_new.py:239-366]()

### Translation Engine

The translation functionality is powered by an implementation of the Google Translation API that supports over 100 languages. The translation engine handles the communication with Google's servers and manages language detection when needed.

Sources: [utils/google_trans_new.py:9-118]()

## Additional Advanced Features

### iOS Deep Link Analysis

For iOS applications, Medusa can monitor and analyze deep links and URL handling, which is crucial for understanding application entry points and potential attack vectors.

```mermaid
graph TD
    subgraph "iOS Deep Link Analysis"
        A["iOS App"] --> B["NSURLComponents"]
        B --> C["+ componentsWithString:"]
        B --> D["+ componentsWithURL:resolvingAgainstBaseURL:"]
        C --> E["Medusa Hook"]
        D --> E
        E --> F["Log Standard URLs"]
        E --> G["Flag Custom Schemes"]
        
        H["NSURLQueryItem"] --> I["+ queryItemWithName:value:"]
        H --> J["- initWithName:value:"]
        I --> K["Medusa Hook"]
        J --> K
        K --> L["Log Parameters"]
        K --> M["Highlight Sensitive Data"]
    end
```

This module hooks key URL handling classes and methods in iOS, allowing analysts to:
- Detect custom URI schemes (e.g., `myapp://action`)
- Monitor URL parameters and their values
- Identify potentially sensitive data in URL parameters

Sources: [modules/ios/URIs/deeplinks.imed:13-93]()

### Android IPC Tracing

For Android Inter-Process Communication (IPC) analysis, Medusa can trace the `Bundle` class methods that are commonly used to transmit data between components.

```mermaid
flowchart TD
    A["Android App"] --> B["Bundle Methods"]
    B --> C{"Method Type"}
    C --> D["getString()"]
    C --> E["getInt()"]
    C --> F["getParcelable()"]
    C --> G["Other get*() Methods"]
    
    D --> H["Medusa Hook"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Log Arguments"]
    H --> J["Log Return Values"]
```

This module dynamically identifies and hooks all `get*` methods in the `android.os.Bundle` class using reflection. Each method call is logged with its arguments and return value, providing visibility into data passed between application components.

Sources: [modules/ipc/bundle_trace_get_methods.med:9-46]()

### Binary File Analysis

Medusa includes utilities for analyzing and processing binary files commonly found in mobile applications:

#### Android Binary XML (ABX) Converter

This tool converts Android Binary XML (ABX) files to standard XML format, making them human-readable and amenable to standard XML parsing tools.

```mermaid
graph LR
    subgraph "ABX to XML Conversion"
        A["ABX Binary File"] --> B["AbxReader Class"]
        B --> C["Token Processing"]
        C --> D["Element Construction"]
        D --> E["ElementTree XML"]
    end
```

The converter handles various data types stored in ABX format, including strings, integers, booleans, and binary data, preserving the hierarchical structure of the original XML.

Sources: [utils/abx_to_xml.py:71-275]()

#### Binary File Processing

Medusa includes utilities for manipulating and decoding various binary formats, including capabilities for:
- XOR decryption
- Offset-based extraction
- Binary transformation

These tools can be particularly useful when dealing with obfuscated or encrypted files extracted from applications.

Sources: [utils/process_file_bytes.py:3-24]()

## Integration with Core Framework

All advanced features integrate with Medusa's module system, allowing them to be used individually or in combination with other analysis capabilities. They follow the same pattern of leveraging Frida for runtime instrumentation and providing results back to the user through the main console interface.

```mermaid
graph TD
    subgraph "Advanced Feature Integration"
        A["Medusa Core"] --> B["Module Manager"]
        B --> C1["Dynamic Code Loading Detection"]
        B --> C2["Memory Dumping"]
        B --> C3["Application Translation"]
        B --> C4["iOS Deep Link Analysis"]
        B --> C5["Android IPC Tracing"]
        
        C1 --> D["Frida Script Injection"]
        C2 --> D
        C3 --> D
        C4 --> D
        C5 --> D
        
        D --> E["Target Application"]
        E --> F["Analysis Results"]
        F --> A
    end
```

For more details on Medusa's module system, see [Module System](#3).

---

# Page: Dynamic Code Loading Detection

# Dynamic Code Loading Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/JNICalls/FindClass.med](modules/JNICalls/FindClass.med)
- [modules/code_loading/dynamic_code_loading.med](modules/code_loading/dynamic_code_loading.med)
- [modules/code_loading/native_libs.med](modules/code_loading/native_libs.med)
- [modules/file_system/asset_manager.med](modules/file_system/asset_manager.med)
- [modules/helpers/de_reflector.med](modules/helpers/de_reflector.med)
- [modules/helpers/regexes.med](modules/helpers/regexes.med)
- [modules/ios/helpers/dump_ios_url_scheme.imed](modules/ios/helpers/dump_ios_url_scheme.imed)
- [modules/ios/helpers/find_customlinks_ios.imed](modules/ios/helpers/find_customlinks_ios.imed)
- [modules/services/notification_listener.med](modules/services/notification_listener.med)

</details>



## Purpose and Scope

This document describes Medusa's capabilities for detecting dynamic code loading in Android applications. Dynamic code loading (DCL) is a technique where applications load code at runtime rather than at installation time. While this has legitimate uses like plugin architectures, it's also frequently employed by malicious applications to hide functionality, evade static analysis, and deliver malware payloads after installation.

Medusa provides comprehensive detection for various dynamic code loading methods, including:
- Java-based class loading mechanisms
- Native library loading operations
- Asset file operations related to code loading

For related capabilities such as memory dumping of dynamically loaded code, see [Memory Dumping](#5.2).

## Overview of Dynamic Code Loading in Android

Dynamic code loading in Android applications can be implemented through several mechanisms:

```mermaid
flowchart TD
    subgraph "Android Application"
        App["Application Code"]
        
        subgraph "Java DCL Methods"
            ClassLoaders["ClassLoaders
            - DexClassLoader
            - PathClassLoader
            - BaseDexClassLoader
            - DelegateLastClassLoader
            - InMemoryDexClassLoader"]
            
            Reflection["Reflection API"]
        end
        
        subgraph "Native DCL Methods"
            SystemLoad["System.load()
            System.loadLibrary()"]
            DlOpen["android_dlopen_ext()"]
        end
        
        subgraph "Resource Access"
            AssetManager["AssetManager
            - open()
            - openFd()
            - openNonAssetFd()"]
        end
        
        App --> ClassLoaders
        App --> Reflection
        App --> SystemLoad
        SystemLoad --> DlOpen
        App --> AssetManager
    end
    
    ExternalCode["External Code (DEX, JAR, SO files)"] --> App
```

Sources: [modules/code_loading/dynamic_code_loading.med:9-73](), [modules/code_loading/native_libs.med:8-62](), [modules/file_system/asset_manager.med:7-39]()

## Java Class Loading Detection

Medusa monitors several Android class loaders that can be used to dynamically load DEX/JAR files:

```mermaid
classDiagram
    class BaseDexClassLoader {
        +init(dexPath, optimizedDirectory, librarySearchPath, parent)
    }
    
    BaseDexClassLoader <|-- DexClassLoader
    BaseDexClassLoader <|-- PathClassLoader
    BaseDexClassLoader <|-- DelegateLastClassLoader
    BaseDexClassLoader <|-- InMemoryDexClassLoader
    
    class DexClassLoader {
        +init(dexPath, optimizedDirectory, librarySearchPath, parent)
        +loadClass()
    }
    
    class PathClassLoader {
        +init(dexPath, parent)
        +init(dexPath, librarySearchPath, parent)
    }
    
    class DelegateLastClassLoader {
        +init(dexPath, parent)
        +init(dexPath, librarySearchPath, parent)
    }
    
    class InMemoryDexClassLoader {
        // Traced but not explicitly hooked
    }
```

The module hooks the constructor methods of these class loaders to log whenever an application dynamically loads code. For each loader, Medusa captures:

- The path to the DEX file being loaded
- The optimized directory (if applicable)
- The library search path (if applicable)
- The parent class loader 

This information is essential for understanding what code is being loaded and from where.

### Implementation Details

The module hooks the following methods:

1. `DexClassLoader.$init` - Primarily used for loading classes from JAR/APK/ZIP files not installed with the application
2. `BaseDexClassLoader.$init` - Base class for DEX-based class loaders
3. `DelegateLastClassLoader.$init` (both overloads) - A specialized class loader that loads classes from its parent first
4. `PathClassLoader.$init` (both overloads) - The default class loader used by Android applications

Whenever these methods are called, Medusa logs detailed information about the loading operation, helping security analysts identify potentially suspicious behavior.

Sources: [modules/code_loading/dynamic_code_loading.med:9-73]()

## Native Library Loading Detection

In addition to Java code, Android applications can dynamically load native libraries (.so files). Medusa provides detection for both high-level Java methods and low-level native functions used for loading these libraries.

### Java Methods for Native Library Loading

The module hooks:

- `System.loadLibrary` - Loads a native library by name (e.g., "sqlite")
- `System.load` - Loads a native library by full path (e.g., "/data/data/com.example/lib.so")
- `System.mapLibraryName` - Maps a library name to its platform-specific filename

### Native Functions for Library Loading

At the native layer, Medusa hooks:

- `android_dlopen_ext` - The lower-level function that ultimately loads native libraries

The module pays special attention to libraries loaded from non-standard locations (e.g., `/data/user/`), as these could indicate potentially malicious behavior.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant SystemClass as "java.lang.System"
    participant Runtime as "java.lang.Runtime"
    participant VMStack as "dalvik.system.VMStack"
    participant Native as "Native Layer (android_dlopen_ext)"
    
    App->>SystemClass: loadLibrary("malicious")
    SystemClass->>Runtime: getRuntime().loadLibrary0()
    Runtime->>VMStack: getCallingClassLoader()
    VMStack-->>Runtime: ClassLoader
    Runtime->>Native: android_dlopen_ext()
    Native-->>Runtime: Library Handle
    Runtime-->>SystemClass: Success/Failure
    SystemClass-->>App: Success/Failure
    
    App->>SystemClass: load("/path/to/lib.so")
    SystemClass->>Native: android_dlopen_ext()
    Native-->>SystemClass: Library Handle
    SystemClass-->>App: Success/Failure
```

Sources: [modules/code_loading/native_libs.med:8-62]()

## Asset Manager Detection

Another common technique for dynamic code loading involves using the Android AssetManager to access code files packaged with the application's assets. While this has legitimate uses, it can also be leveraged for hiding malicious code.

Medusa monitors the following AssetManager methods:

- `open` (both overloads) - Opens an asset file
- `openFd` - Opens an uncompressed asset file
- `openNonAssetFd` (both overloads) - Opens a non-asset file

By monitoring these operations, Medusa can detect when applications extract or load code from their assets.

Sources: [modules/file_system/asset_manager.med:7-39]()

## Related Detection Mechanisms

### Reflection Monitoring

The `de_reflector` module complements dynamic code loading detection by monitoring reflection-based operations. Reflection is often used alongside dynamic code loading to invoke methods in dynamically loaded classes.

The module hooks:

- `Class.forName` - Used to obtain a Class object by name
- `ClassLoader.loadClass` - Loads a specific class
- `Method.invoke` - Invokes methods through reflection

By filtering out common system classes, the module focuses on detecting reflection used on application-specific or suspicious classes.

Sources: [modules/helpers/de_reflector.med:6-73]()

### Regular Expression Monitoring

The `regexes` module can help detect pattern matching that might be used to validate or filter dynamically loaded code:

- Hooks Kotlin's `Regex` constructor
- Tracks regex pattern matches
- Monitors `UriMatcher` for URI scheme handling

This is particularly useful for detecting applications that might be conditionally loading code based on pattern matches or URI schemes.

Sources: [modules/helpers/regexes.med:5-57]()

## Usage in Medusa

### Adding the Detection Modules

To monitor dynamic code loading, you can add the following modules in Medusa:

1. For Java class loading detection:
   ```
   add code_loading/dynamic_code_loading
   ```

2. For native library loading detection:
   ```
   add code_loading/native_libs
   ```

3. For asset manager operations:
   ```
   add file_system/asset_manager
   ```

4. For reflection monitoring (complementary):
   ```
   add helpers/de_reflector
   ```

### Example Output

When dynamic code loading is detected, Medusa will output information like:

For Java ClassLoaders:
```
DexClassLoader called:
dexPath=/data/user/0/com.example.app/files/payload.dex
optimizedDirectory=/data/user/0/com.example.app/cache
librarySearchPath=/data/user/0/com.example.app/lib
parent=dalvik.system.PathClassLoader
```

For Native Libraries:
```
[+] The application is loading the following library: libencryption.so
[...] Loading library: /data/user/0/com.example.app/files/lib/libcustom.so
```

For Asset Manager:
```
[+] Application is opening the asset: code/payload.dex
```

## Security Implications

Dynamic code loading detection is crucial for identifying:

1. **Malware droppers** - Initial benign-looking apps that later download malicious payloads
2. **Evasion techniques** - Malicious functionality hidden from static analysis tools
3. **Hidden functionality** - Features not evident during normal app usage or initial scanning
4. **Anti-analysis mechanisms** - Code that's loaded conditionally to evade detection

By monitoring these operations, security analysts can identify potentially malicious behavior that might otherwise go undetected through static analysis alone.

## Integration with Other Medusa Capabilities

Medusa's dynamic code loading detection works best when combined with other capabilities:

```mermaid
graph TD
    subgraph "Medusa DCL Detection Ecosystem"
        DCL["Dynamic Code Loading Detection"]
        MemDump["Memory Dumping"]
        SSL["SSL Pinning Bypass"]
        JNIAnalysis["JNI/Native Code Analysis"]
        Encryption["Encryption Monitoring"]
        
        DCL --> MemDump["Extract loaded code for analysis"]
        DCL --> JNIAnalysis["Analyze native code behavior"]
        SSL --> DCL["Monitor network sources of dynamic code"]
        Encryption --> DCL["Detect encrypted code payloads"]
    end
```

Sources: [modules/code_loading/dynamic_code_loading.med](), [modules/code_loading/native_libs.med]()

## Conclusion

Medusa's dynamic code loading detection provides comprehensive visibility into how Android applications load code at runtime. By monitoring Java class loaders, native library loading, asset manager operations, and related mechanisms like reflection, Medusa helps security analysts identify potentially suspicious behavior that might indicate malicious intent.

This capability is a crucial component of Medusa's overall mobile application security testing toolkit, especially when combined with other features like memory dumping to extract and analyze the dynamically loaded code.

---

# Page: Memory Dumping

# Memory Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/js/android_core.js](libraries/js/android_core.js)
- [libraries/js/beautifiers.js](libraries/js/beautifiers.js)
- [libraries/js/globals.js](libraries/js/globals.js)
- [libraries/js/ios_core.js](libraries/js/ios_core.js)
- [libraries/js/memops.js](libraries/js/memops.js)
- [libraries/js/native.js](libraries/js/native.js)
- [libraries/js/strace.js](libraries/js/strace.js)
- [libraries/js/utils.js](libraries/js/utils.js)
- [libraries/soc_server.py](libraries/soc_server.py)
- [modules/ios/URIs/deeplinks.imed](modules/ios/URIs/deeplinks.imed)
- [modules/ipc/bundle_trace_get_methods.med](modules/ipc/bundle_trace_get_methods.med)
- [modules/memory_dump/dump_dex.med](modules/memory_dump/dump_dex.med)
- [modules/memory_dump/dump_dyndex.med](modules/memory_dump/dump_dyndex.med)
- [modules/memory_dump/dump_jiagu.med](modules/memory_dump/dump_jiagu.med)

</details>



## Purpose and Scope

This document covers Medusa's memory dumping capabilities, which allow security researchers to extract and analyze data directly from an application's memory during runtime. Memory dumping is essential for examining protected applications, extracting encryption keys, recovering hidden code, and analyzing dynamically loaded content.

The memory dumping facilities in Medusa provide various mechanisms to dump memory from different Android application components, with particular focus on:

- Extraction of DEX files from memory
- Unpacking protected applications (e.g., those using legu or 360 jiagu)
- Dumping dynamically loaded DEX files
- General-purpose memory dumping operations at specified addresses

For information about other dynamic analysis capabilities, see related pages such as [Dynamic Code Loading Detection](#5.1).

## Memory Dumping Architecture

Medusa's memory dumping functionality works by leveraging Frida's memory access capabilities to intercept key functions and extract data from an application's memory space. The framework provides specialized modules for different types of memory dumping operations.

```mermaid
flowchart TD
    subgraph "Medusa Framework"
        Medusa["medusa.py"] --> ModuleManager["Module Manager"]
        ModuleManager --> MemDumpModules["Memory Dumping Modules"]
    end
    
    subgraph "Memory Dumping Modules"
        MemDumpModules --> DumpDex["dump_dex.med"]
        MemDumpModules --> DumpJiagu["dump_jiagu.med"]
        MemDumpModules --> DumpDyndex["dump_dyndex.med"]
    end
    
    subgraph "Target Application"
        DexLoaders["DEX Class Loaders"]
        ArtRuntime["ART Runtime"]
        ProtectedCode["Protected/Packed Code"]
        AppMemory["Application Memory"]
    end
    
    subgraph "Memory Operations"
        MemoryAPI["memops.js API"]
    end
    
    DumpDex --> ArtRuntime
    DumpJiagu --> ProtectedCode
    DumpDyndex --> DexLoaders
    MemoryAPI --> AppMemory
```

Sources: [modules/memory_dump/dump_dex.med](), [modules/memory_dump/dump_jiagu.med](), [modules/memory_dump/dump_dyndex.med](), [libraries/js/memops.js]()

## Memory Dumping Modules

Medusa provides three specialized modules for memory dumping, each targeting different aspects of an Android application:

| Module | Target | Description |
|--------|--------|-------------|
| dump_dex.med | DEX files in memory | Dumps DEX files from the application's memory by hooking the Android Runtime (ART) |
| dump_jiagu.med | Protected applications | Unpacks applications protected with legu (libshella-2.8.so) or 360 (libjiagu.so) |
| dump_dyndex.med | Dynamically loaded DEX | Dumps DEX files loaded via DexClassLoader, PathClassLoader, etc. |

Sources: [modules/memory_dump/dump_dex.med](), [modules/memory_dump/dump_jiagu.med](), [modules/memory_dump/dump_dyndex.med]()

## DEX File Dumping

### Static DEX Dumping

The `dump_dex.med` module extracts DEX files from an application's memory by hooking the Android Runtime's class loading mechanism. This approach works for all DEX files loaded by the application, including the main DEX file.

```mermaid
sequenceDiagram
    participant Medusa
    participant App as "Target App"
    participant ART as "Android Runtime"
    participant FileSystem as "File System"
    
    Medusa->>ART: Hook ClassLinker::DefineClass
    App->>ART: Load class
    ART->>Medusa: Intercept with DEX pointer and size
    Medusa->>Medusa: Extract DEX from memory
    Medusa->>FileSystem: Write DEX to /data/data/[packageName]/files/dump_dex_[packageName]/
    FileSystem-->>Medusa: File saved confirmation
    Medusa-->>App: Continue execution
```

The module primarily works by:

1. Enumerating symbols in `libart.so` to find ClassLinker::DefineClass
2. Attaching to this function to intercept class loading
3. Extracting the DEX file's memory address and size
4. Writing the memory contents to a file

The dumped DEX files are stored in `/data/data/<package_name>/files/dump_dex_<package_name>/` with filenames that reflect their order of discovery (classes.dex, classes2.dex, etc.).

Sources: [modules/memory_dump/dump_dex.med]()

### Dynamic DEX Dumping

The `dump_dyndex.med` module focuses specifically on DEX files loaded dynamically during application execution. It hooks various class loaders to capture DEX files when they are loaded.

```mermaid
flowchart TD
    subgraph "dump_dyndex.med"
        hookDex["Hook ClassLoaders"]
    end
    
    subgraph "Target ClassLoaders"
        DexClassLoader["DexClassLoader"]
        PathClassLoader["PathClassLoader"]
        DelegateLoader["DelegateLastClassLoader"]
        InMemoryLoader["InMemoryDexClassLoader"]
    end
    
    subgraph "Storage"
        FileSystem["Application Files Directory"]
    end
    
    hookDex --> DexClassLoader
    hookDex --> PathClassLoader
    hookDex --> DelegateLoader
    hookDex --> InMemoryLoader
    
    DexClassLoader -- "Dump DEX" --> FileSystem
    PathClassLoader -- "Dump DEX" --> FileSystem
    DelegateLoader -- "Dump DEX" --> FileSystem
    InMemoryLoader -- "Dump ByteBuffer" --> FileSystem
```

The module hooks the following class loaders:
- `DexClassLoader`: Used to load DEX files from the file system
- `PathClassLoader`: Android's system class loader
- `DelegateLastClassLoader`: Used for delegation-last class loading
- `InMemoryDexClassLoader`: Loads DEX files directly from memory (ByteBuffer)

When a DEX file is loaded through any of these loaders, the module captures it and writes it to the application's file directory, making it accessible for further analysis.

Sources: [modules/memory_dump/dump_dyndex.med]()

## Unpacker Capabilities

Many Android applications use packing technologies to protect their code from analysis. The `dump_jiagu.med` module specifically targets applications protected with:

- legu (libshella-2.8.so)
- 360 (libjiagu.so)

```mermaid
flowchart LR
    subgraph "dump_jiagu.med"
        hookOpenCommon["Hook _ZN3art13DexFileLoader10OpenCommonEPKhjS2_jRKNSt3__112basic_stringIcNS3_11char_traitsIcEENS3_9allocatorIcEEEEjPKNS_10OatDexFileEbbPS9_NS3_10unique_ptrINS_16DexFileContainerENS3_14default_deleteISH_EEEEPNS0_12VerifyResultE"]
    end
    
    subgraph "Protected Application"
        DexFileLoader["DexFileLoader"]
        ProtectedDEX["Protected DEX Files"]
    end
    
    subgraph "Storage"
        Output["/data/data/[packageName]/files/dump_dex_[packageName]/[size].dex"]
    end
    
    hookOpenCommon --> DexFileLoader
    DexFileLoader --> ProtectedDEX
    ProtectedDEX -- "Extract" --> Output
```

The module works by:

1. Intercepting the `DexFileLoader::OpenCommon` method in `libdexfile.so`
2. Extracting the DEX file's memory address and size
3. Dumping the DEX file to the application's files directory
4. Naming the file according to its size ([size].dex)

This approach allows for extracting the unpacked DEX files at the point when they are being loaded into memory, after the unpacking process has completed.

Sources: [modules/memory_dump/dump_jiagu.med]()

## Core Memory Operations

Beyond the specialized DEX dumping modules, Medusa provides a general-purpose memory dumping API through the `memops.js` library. This API allows for dumping arbitrary memory regions.

### Memory Dumping API

The core memory operations are exposed as RPC exports in the `memops.js` file:

```mermaid
classDiagram
    class MemoryOperations {
        +memorydump(address, size)
        +moduleaddress(lib)
    }
    
    class FridaAPI {
        +Memory.protect()
        +Memory.readByteArray()
        +Process.findModuleByName()
        +Module.findBaseAddress()
    }
    
    MemoryOperations --> FridaAPI: uses
```

- `memorydump(address, size)`: Dumps memory from a specified address with a given size
  - Sets memory protection to allow reading (`Memory.protect(ptr(address), size, "rwx")`)
  - Reads the memory (`Memory.readByteArray(ptr(address), size-1000)`)
  - Returns the memory contents as a byte array

- `moduleaddress(lib)`: Gets the base address and size of a loaded module
  - Finds the module by name (`Process.findModuleByName(lib)`)
  - Gets the module's base address (`Module.findBaseAddress(lib)`)
  - Returns the address and size as an object

Sources: [libraries/js/memops.js]()

## Usage Examples

### Example 1: Dumping DEX Files

To dump DEX files from an application's memory:

1. Launch Medusa with the target application
2. Load the `dump_dex.med` module
3. Run the module

The DEX files will be automatically extracted when classes are loaded and will be stored in the application's files directory.

### Example 2: Unpacking Protected Applications

To unpack an application protected with legu or 360 jiagu:

1. Launch Medusa with the target application
2. Load the `dump_jiagu.med` module
3. Run the module
4. Access the dumped DEX files in `/data/data/<package_name>/files/dump_dex_<package_name>/`

### Example 3: Dumping Specific Memory Regions

To dump memory from a specific address:

1. First, identify the module and get its memory address:
   ```javascript
   var moduleInfo = rpc.exports.moduleaddress("libexample.so");
   var baseAddr = moduleInfo[0].addr;
   var size = moduleInfo[0].size;
   ```

2. Then dump the memory contents:
   ```javascript
   var memoryDump = rpc.exports.memorydump(baseAddr, size);
   // Process the memory dump
   ```

This approach is useful for extracting encryption keys, native code, or other sensitive information stored in memory.

Sources: [libraries/js/memops.js](), [libraries/js/android_core.js]()

## Common Challenges and Solutions

When using memory dumping capabilities, you may encounter the following challenges:

| Challenge | Solution |
|-----------|----------|
| Access denied errors | Ensure the application has proper permissions to write to its files directory |
| Incomplete DEX files | Try using a combination of static and dynamic DEX dumping approaches |
| Memory protection issues | Use `Memory.protect()` to modify memory permissions before reading |
| Timing issues | Some protections may only unpack code at specific points; ensure hooks are placed appropriately |
| Large memory dumps | Consider dumping only the needed portions or processing data incrementally |

## Integration with Medusa

Memory dumping capabilities are seamlessly integrated into the Medusa framework through its module system. The memory dumping modules can be used alongside other modules for comprehensive application analysis.

```mermaid
flowchart TD
    subgraph "Medusa Analysis Workflow"
        InitAnalysis["Initialize Analysis"]
        LoadModules["Load Memory Dumping Modules"]
        RunAnalysis["Run Analysis"]
        ExtractData["Extract Memory Data"]
        AnalyzeData["Analyze Extracted Data"]
    end
    
    InitAnalysis --> LoadModules
    LoadModules --> RunAnalysis
    RunAnalysis --> ExtractData
    ExtractData --> AnalyzeData
    
    subgraph "Other Medusa Capabilities"
        SSL["SSL Pinning Bypass"]
        FileSystem["File System Monitoring"]
        Encryption["Encryption Monitoring"]
    end
    
    RunAnalysis --> SSL
    RunAnalysis --> FileSystem
    RunAnalysis --> Encryption
```

This integration allows for comprehensive analysis where memory dumping is one part of a larger security assessment workflow.

Sources: [libraries/js/android_core.js](), [modules/memory_dump/dump_dex.med](), [modules/memory_dump/dump_jiagu.med](), [modules/memory_dump/dump_dyndex.med]()

---

# Page: Application Translation

# Application Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/helpers/translator.med](modules/helpers/translator.med)
- [utils/abx_to_xml.py](utils/abx_to_xml.py)
- [utils/google_trans_new.py](utils/google_trans_new.py)
- [utils/process_file_bytes.py](utils/process_file_bytes.py)

</details>



## Purpose and Scope

The Application Translation system provides functionality to dynamically translate text displayed in mobile applications from any language to English during runtime analysis. This capability is particularly valuable when analyzing mobile applications with non-English interfaces, allowing security researchers to understand application workflows, alert dialogs, and user interface elements in unfamiliar languages.

This document covers the implementation, architecture, and usage of the translation capabilities in the Medusa framework. The translation system works by hooking into Android text display mechanisms and replacing original text with translated versions in real-time.

## Architecture Overview

The Application Translation system consists of two main components that work together to provide runtime translation capabilities:

1. **JavaScript Hooks**: A Frida-based module that intercepts Android text-setting methods
2. **Google Translation API Interface**: A Python component that processes translation requests

### Translation System Architecture

```mermaid
sequenceDiagram
    participant "Android App" as app
    participant "Frida Hooks" as hooks
    participant "Medusa Core" as medusa
    participant "Google Translator" as translator

    app->>hooks: setText/setTitle/setMessage
    hooks->>medusa: send("trscrpt|" + original_text)
    medusa->>translator: translate(original_text)
    translator->>medusa: translated_text
    medusa->>hooks: recv({"my_data": translated_text})
    hooks->>app: Replace with translated text
```

Sources: [modules/helpers/translator.med:5-94](), [utils/google_trans_new.py:239-367]()

### Component Interaction

```mermaid
graph TD
    subgraph "Medusa Framework"
        Medusa["medusa.py"]
        GoogleTranslator["google_trans_new.py"]
    end
    
    subgraph "Target Application"
        Frida["Frida Server"]
        TranslatorModule["translator.med Module"]
        TextView["TextView.setText()"]
        AlertDialog["AlertDialog.setMessage()"]
        AlertDialogTitle["AlertDialog.setTitle()"]
        ContextString["Context.getString()"]
    end
    
    Medusa --> |"Loads and injects"| TranslatorModule
    TranslatorModule --> |"Hooks"| TextView
    TranslatorModule --> |"Hooks"| AlertDialog
    TranslatorModule --> |"Hooks"| AlertDialogTitle
    TranslatorModule --> |"Hooks"| ContextString
    TranslatorModule --> |"Sends text via send()"| Medusa
    Medusa --> |"Requests translation"| GoogleTranslator
    GoogleTranslator --> |"Returns translated text"| Medusa
    Medusa --> |"Passes translation via recv()"| TranslatorModule
    TranslatorModule --> |"Displays translated text"| TextView
    TranslatorModule --> |"Displays translated text"| AlertDialog
    TranslatorModule --> |"Displays translated text"| AlertDialogTitle
    TranslatorModule --> |"Returns translated string"| ContextString
```

Sources: [modules/helpers/translator.med:3-94](), [utils/google_trans_new.py:239-367]()

## Implementation Details

### Translation Module

The translation module (`translator.med`) is a Medusa helper module that hooks into Android's UI components to intercept and translate text. The module targets four key methods that are commonly used to display text in Android applications:

1. `TextView.setText()`: Used to set text in TextView components
2. `AlertDialog.setMessage()`: Used to set message content in dialog boxes
3. `AlertDialog.setTitle()`: Used to set titles in dialog boxes
4. `Context.getString()`: Used to retrieve strings from resource files

Each hooked method follows the same pattern:
1. Intercept the original text
2. Send it to the Medusa framework for translation
3. Receive the translated text
4. Replace the original text with the translated version

Sources: [modules/helpers/translator.med:5-94]()

### Google Translator Implementation

The translation is performed using an implementation of Google's translation service in `google_trans_new.py`. This implementation:

1. Constructs appropriate requests to Google's translation service
2. Handles various data types and response formats
3. Supports all languages available in Google Translate (over 100 languages)

The translator is configured to work without requiring an API key, using public Google translation endpoints instead.

Sources: [utils/google_trans_new.py:239-367]()

### Supported Languages

The translation system supports all languages available in Google Translate. The following table shows a selection of the most commonly used languages and their corresponding language codes:

| Language Code | Language Name |
|--------------|---------------|
| en | English |
| zh-cn | Chinese (Simplified) |
| zh-tw | Chinese (Traditional) |
| es | Spanish |
| fr | French |
| de | German |
| ja | Japanese |
| ko | Korean |
| ru | Russian |
| ar | Arabic |
| hi | Hindi |

For a complete list of supported languages, see [utils/google_trans_new.py:9-119]().

## Usage

### Activating Translation

To use the Application Translation feature in Medusa, follow these steps:

1. Start Medusa
2. Load the translator module:
   ```
   [*] Available Modules:
       ...
       helpers/translator
       ...
   [medusa>> add helpers/translator
   ```
3. Compile and run against your target application
4. All UI text will be automatically translated to English

### Translation Workflow

When the translation module is active, it intercepts text display operations and performs the following actions:

```mermaid
flowchart TD
    A["Application calls text display method"] --> B["Frida hook intercepts call"]
    B --> C["Extract original text"]
    C --> D["Send text to Medusa with 'trscrpt|' prefix"]
    D --> E["Medusa receives text and initiates translation"]
    E --> F["Google translator translates text"]
    F --> G["Medusa returns translated text to Frida hook"]
    G --> H["Hook replaces original text with translation"]
    H --> I["User sees translated text in UI"]
```

Sources: [modules/helpers/translator.med:15-94](), [utils/google_trans_new.py:289-378]()

## Technical Implementation

### Hook Implementation

The translator module hooks into Android's text display methods using Frida's JavaScript API. For example, here's how the module hooks TextView's setText method:

```javascript
textViewClass.setText.overload('java.lang.CharSequence').implementation = function (originalTxt) {
    var string_to_send = originalTxt.toString();
    var string_to_recv = "";
    send("trscrpt|"+string_to_send); // send data to python code
    recv(function (received_json_object) {
        string_to_recv = received_json_object.my_data;
    }).wait(); 
    colorLog('Translating: ' + string_to_send +" ---> "+ string_to_recv, {c: Color.Green})
    
    var castTostring = String.$new(string_to_recv);
    
    return this.setText(castTostring);
}
```

The module uses similar hooks for `AlertDialog.setMessage()`, `AlertDialog.setTitle()`, and `Context.getString()`.

Sources: [modules/helpers/translator.med:78-93]()

### Translation Process

The translation process involves sending the original text from the Frida agent to the Medusa framework, which then uses the Google Translator to translate the text:

1. The Frida hook captures the original text
2. The text is sent to Medusa with a `trscrpt|` prefix
3. Medusa extracts the text and passes it to the Google Translator
4. The translator makes a request to Google's translation service
5. The translated text is returned to Medusa
6. Medusa sends the translated text back to the Frida agent
7. The Frida agent replaces the original text with the translated version

Sources: [utils/google_trans_new.py:289-367](), [modules/helpers/translator.med:19-25]()

## Limitations and Considerations

### Network Requirements

The translation feature requires an internet connection to function, as it uses Google's online translation services.

### Performance Impact

Using the translation module may introduce some performance overhead, as each text display operation requires:
1. Interception by Frida
2. Communication between Frida and Python
3. Network request to Google's translation service
4. Return of translated text

For applications with heavy UI elements or frequent text updates, this may cause a noticeable slowdown.

### Accuracy Considerations

Automated translation may not always be perfectly accurate, especially for:
- Technical terminology
- Context-dependent phrases
- Idiomatic expressions
- Languages with complex grammar

## Use Cases

The Application Translation feature is particularly useful in the following scenarios:

1. **Security testing of non-English applications**: Researchers can understand alerts, warnings, and information messages in unfamiliar languages.

2. **Malware analysis**: Understanding UI elements in malware targeting specific language regions.

3. **User experience evaluation**: Quickly understanding how an application behaves in different language settings.

4. **Accessibility testing**: Ensuring that applications are accessible to users who don't speak the application's primary language.

## Integration with Other Medusa Features

The Application Translation feature can be used alongside other Medusa capabilities for comprehensive application analysis:

- Combined with Intent/URI monitoring to understand the purpose of intents in translated context
- Used with Spyware Detection to properly interpret permission requests or data access notifications
- Paired with SSL Pinning Bypass to analyze network traffic and translated UI elements simultaneously

---

# Page: Use Cases

# Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/db.py](libraries/db.py)
- [libraries/libguava.py](libraries/libguava.py)
- [libraries/libmango.py](libraries/libmango.py)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [mango.py](mango.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



This page describes practical applications of the Medusa framework for Android and iOS application analysis. Medusa provides a comprehensive set of tools for dynamic analysis, making it suitable for security testing, vulnerability assessment, malware analysis, and reverse engineering.

For installation and setup instructions, see [Installation and Setup](#1.1). For details on individual components, see [Core Components](#2).

## Security Testing Use Cases

Medusa offers powerful capabilities for security assessments of mobile applications.

### SSL Pinning Bypass

SSL pinning is a technique used by applications to prevent man-in-the-middle attacks. However, when performing security assessments, bypassing SSL pinning is often necessary to analyze encrypted traffic.

**Workflow:**

1. Load the target application
2. Add the SSL pinning bypass module
3. Compile and run the script
4. Intercept HTTPS traffic with a proxy tool (e.g., Burp Suite)

```bash
medusa> use http_communications/ssl_pinning_bypass
medusa> compile
medusa> run com.example.app
```

This will automatically attempt to bypass various SSL pinning implementations, including OkHttp, TrustManager, and other common libraries.

### Identifying Vulnerable Deeplinks

Deeplinks can be a source of vulnerabilities if not properly implemented. Medusa's Mango component helps identify and test deeplinks.

1. Import the application in Mango
2. Identify deeplinks with the exposure command
3. Test each deeplink for vulnerabilities

```bash
mango> import /path/to/app.apk
mango> show exposure
mango> deeplink scheme://host/path
```

Diagram: SSL Pinning Bypass and Deeplink Testing Process

```mermaid
flowchart TB
    subgraph "SSL Pinning Bypass"
        A1["Load Application"] --> B1["Add SSL Bypass Module"]
        B1 --> C1["Compile & Run Script"]
        C1 --> D1["Intercept HTTPS Traffic"]
    end
    
    subgraph "Deeplink Analysis"
        A2["Import APK"] --> B2["Extract Deeplinks"]
        B2 --> C2["Test Each Deeplink"]
        C2 --> D2["Check for Parameter Handling"]
    end
```

Sources: [medusa.py:93-116](), [README.md:116-117](), [libraries/libmango.py:416-436]()

### Content Provider Exposure

Content providers can potentially expose sensitive data. Medusa helps identify and test exposed content providers.

1. Use Mango to identify exposed providers
2. Use modules to analyze content provider interactions

```bash
mango> show manifest_entry -e
# Look for exported content providers
```

Sources: [libraries/libmango.py:203-218](), [libraries/db.py:114-117]()

## Malware Analysis Use Cases

### Spyware Detection

Medusa includes modules specifically designed to detect spyware behavior by monitoring sensitive API calls.

**Workflow:**

1. Add the spyware detection module
2. Run the application and monitor for suspicious behavior
3. Analyze the output for indicators of spyware activity

```bash
medusa> use spyware/spyware_detection
medusa> compile
medusa> run com.suspicious.app
```

The module monitors common spyware behaviors including:
- Contact list access
- Call log exfiltration
- Camera and microphone usage
- Location tracking
- SMS message access
- Clipboard tracking

### Dynamic Code Loading Detection

Malware often uses dynamic code loading to hide malicious functionality. Medusa can help detect and analyze this behavior.

```bash
medusa> use detection/dex_loader
medusa> compile
medusa> run com.suspicious.app
```

Diagram: Malware Analysis Workflow

```mermaid
flowchart TD
    A["Select Target Application"] --> B["Add Relevant Detection Modules"]
    B --> C["Run Application with Medusa"]
    C --> D["Monitor for Suspicious API Calls"]
    D --> E["Capture Data Exfiltration Attempts"]
    E --> F["Document Findings"]
    
    subgraph "Detection Modules"
        M1["spyware_detection"]
        M2["dex_loader"]
        M3["click_fraud"]
        M4["toll_fraud"]
    end
    
    B --> M1
    B --> M2
    B --> M3
    B --> M4
```

Sources: [medusa.py:113-129](), [README.md:129-133](), [README.md:198-212]()

## Application Behavior Monitoring

### HTTP Communication Analysis

Monitor all HTTP communications made by an application to understand its network behavior.

```bash
medusa> use http_communications/okhttp3_monitoring
medusa> use http_communications/httpurlconnection_monitoring
medusa> compile
medusa> run com.example.app
```

### Encryption Monitoring

Track how applications use encryption by monitoring key generation, data encryption, and decryption operations.

```bash
medusa> use encryption/cipher_monitoring
medusa> use encryption/keystore_monitoring
medusa> compile
medusa> run com.example.app
```

### WebView Analysis

Analyze WebView usage, JavaScript bridges, and potentially dangerous JavaScript interfaces.

```bash
medusa> use webview/webview_monitoring
medusa> compile
medusa> run com.example.app
```

Diagram: Application Behavior Monitoring Components

```mermaid
flowchart LR
    A["Target Application"] --> B["Medusa Framework"]
    
    B --> C1["HTTP Monitoring"]
    B --> C2["Encryption Monitoring"]
    B --> C3["WebView Monitoring"]
    B --> C4["File Operations Monitoring"]
    B --> C5["Database Monitoring"]
    
    C1 --> D1["Network Traffic Analysis"]
    C2 --> D2["Cryptographic Operations Analysis"]
    C3 --> D3["WebView Content & JS Bridge Analysis"]
    C4 --> D4["File Access Pattern Analysis"]
    C5 --> D5["Database Query Analysis"]
```

Sources: [README.md:120-127](), [medusa.py:63-75]()

## Reverse Engineering Use Cases

### Native Library Analysis

Medusa provides powerful tools for analyzing native libraries, including function enumeration and memory operations.

**Workflow:**

1. Identify loaded libraries
2. Enumerate exported functions
3. Analyze memory regions or perform memory operations

```bash
medusa> libs -j com.example.app
medusa> enumerate com.example.app libexample.so
medusa> memops com.example.app libexample.so
```

The `memops` command launches an interactive console for working with the native library's memory:

- Read memory: `r@offset`
- Write memory: `w@offset`
- Search memory: `scan`
- Dump memory: `dump`

### JNI Call Monitoring

Monitor Java Native Interface (JNI) calls to understand how the application interacts with native code.

```bash
medusa> use jni/jni_monitoring
medusa> compile
medusa> run com.example.app
```

Diagram: Native Code Analysis Workflow

```mermaid
flowchart TD
    A["Identify Target Application"] --> B["Enumerate Loaded Libraries"]
    B --> C["Select Library for Analysis"]
    C --> D1["Enumerate Exported Functions"]
    C --> D2["Memory Operations"]
    C --> D3["JNI Call Monitoring"]
    
    D2 --> E1["Read Memory"]
    D2 --> E2["Write Memory"]
    D2 --> E3["Search Memory"]
    D2 --> E4["Dump Memory"]
    
    subgraph "Module Selection"
        F1["natives.py nativeHandler Class"]
        F2["jni/jni_monitoring Module"]
    end
    
    D1 --> F1
    D3 --> F2
```

Sources: [libraries/natives.py:16-81](), [README.md:191-196](), [medusa.py:298-309]()

## Intent and URI Monitoring

Monitor intents and URI handling to understand application workflows and potential entry points.

### Intent Monitoring

Track intents sent and received by the application to understand component interactions.

```bash
medusa> use intents/intent_monitoring
medusa> compile
medusa> run com.example.app
```

### Integration with Stheno for Intent Analysis

Medusa can be integrated with Stheno for advanced intent monitoring:

1. Add the intent module
2. Start the socket server
3. Launch Stheno and connect to Medusa

```bash
medusa> use intents/start_activity
medusa> startserver
# Then launch Stheno and click Start in the Intent Monitor menu
```

Diagram: Intent Monitoring System

```mermaid
flowchart LR
    A["Android Application"] --> B["Frida Agent"]
    B --> C["Medusa Framework"]
    C --> D["Socket Server"]
    D --> E["Stheno Client"]
    
    subgraph "Intent Flow Capture"
        F1["startActivity()"]
        F2["sendBroadcast()"]
        F3["startService()"]
    end
    
    A --> F1
    A --> F2
    A --> F3
    F1 --> B
    F2 --> B
    F3 --> B
```

Sources: [README.md:17-39](), [medusa.py:134-170](), [README.md:177-179]()

## Application Analysis with Mango

Mango is Medusa's companion tool for static analysis of Android APKs.

### APK Analysis and Entry Point Identification

1. Import the APK for analysis
2. Explore the application's attack surface
3. Identify entry points like exported components

```bash
mango> import /path/to/app.apk
mango> show exposure
mango> show manifest_entry -e
```

### Patching Applications for Analysis

Mango can patch APKs to make them debuggable, facilitating further analysis:

```bash
mango> patch /path/to/app.apk
# This sets the debuggable flag to true and signs the APK
```

Diagram: Mango Analysis Workflow

```mermaid
flowchart TD
    A["Import APK"] --> B["Database Analysis"]
    B --> C1["Manifest Analysis"]
    B --> C2["Component Enumeration"]
    B --> C3["Attack Surface Mapping"]
    
    C1 --> D1["Permissions Analysis"]
    C2 --> D2["Exported Components"]
    C3 --> D3["Deeplinks"]
    C3 --> D4["Content Providers"]
    
    subgraph "Database Operations"
        E1["Guava.full_analysis()"]
        E2["apk_db"]
    end
    
    B --> E1
    E1 --> E2
```

Sources: [mango.py:460-494](), [libraries/libguava.py:316-344](), [libraries/db.py:1-34]()

## Memory Inspection and Manipulation

### Memory Dumping

Dump the memory of native libraries or specific memory regions for further analysis:

```bash
medusa> memraw com.example.app pid base_address size
```

### Memory Operations

Perform memory operations like reading, writing, and searching through the memory of a process:

```bash
medusa> memops com.example.app libexample.so
# Interactive console:
# r@offset - Read memory at offset
# w@offset - Write memory at offset
# scan - Search memory for patterns
# dump - Dump memory to a file
```

Diagram: Memory Operations Workflow

```mermaid
flowchart TD
    A["Select Target Application"] --> B["Identify Target Memory Region"]
    B --> C1["Library Memory"]
    B --> C2["Process Memory Region"]
    
    C1 --> D1["memops Command"]
    C2 --> D2["memraw Command"]
    
    D1 --> E1["Read Operations"]
    D1 --> E2["Write Operations"]
    D1 --> E3["Search Operations"]
    D1 --> E4["Dump Operations"]
    
    D2 --> F1["Memory Region Dump"]
    
    subgraph "natives.py Implementation"
        G1["nativeHandler.memops()"]
        G2["nativeHandler.memraw()"]
        G3["nativeHandler.dump()"]
    end
    
    E1 --> G1
    E2 --> G1
    E3 --> G1
    E4 --> G3
    F1 --> G2
```

Sources: [libraries/natives.py:238-312](), [libraries/natives.py:141-237](), [medusa.py:541-544]()

## UI Manipulation and Translation

### UI Restriction Bypass

Bypass various UI restrictions like flag secure (which prevents screenshots):

```bash
medusa> use ui/flag_secure_bypass
medusa> compile
medusa> run com.example.app
```

### Application Translation

Translate the application UI by hooking setText calls:

```bash
medusa> use helpers/translator
medusa> compile
medusa> run com.example.app
```

Diagram: Translation System Architecture

```mermaid
flowchart LR
    A["Android Application"] --> B["setText() Method"]
    B --> C["Frida Hook"]
    C --> D["Medusa Translator Module"]
    D --> E["Google Translation API"]
    E --> F["Translated Text"]
    F --> G["UI Display"]
    
    subgraph "Translation Process"
        H1["Intercept Original Text"]
        H2["Send to Translation Service"]
        H3["Replace with Translated Text"]
    end
    
    C --> H1
    H1 --> H2
    H2 --> H3
    H3 --> G
```

Sources: [README.md:215-222](), [medusa.py:67-70]()

## Creating Custom Analysis Scenarios

One of Medusa's strengths is its ability to combine multiple modules for custom analysis scenarios.

### Combined Security Assessment

Combine multiple security-related modules for a comprehensive security assessment:

```bash
medusa> use http_communications/ssl_pinning_bypass
medusa> use webview/webview_monitoring
medusa> use file_system/file_monitor
medusa> use encryption/cipher_monitoring
medusa> compile
medusa> run com.example.app
```

### Custom Module Creation

Create custom modules for specific analysis needs:

1. Create a new .med file in the modules directory
2. Follow the module format with metadata and code sections
3. Add the module using the `add` command

Diagram: Custom Analysis Workflow

```mermaid
flowchart TD
    A["Identify Analysis Requirements"] --> B["Select Relevant Modules"]
    B --> C["Combine Modules"]
    C --> D["Create Custom Modules if Needed"]
    D --> E["Compile Final Script"]
    E --> F["Run Analysis"]
    F --> G["Analyze Results"]
    
    subgraph "Module Selection Process"
        H1["Security Modules"]
        H2["Monitoring Modules"]
        H3["Custom Modules"]
    end
    
    B --> H1
    B --> H2
    D --> H3
```

Sources: [medusa.py:173-185](), [README.md:161-163]()

## Automated Analysis with Recipes

Medusa supports saving and loading analysis configurations as "recipes" for repeatable analysis:

```bash
# Save the current configuration
medusa> export myanalysis.recipe

# Load a saved configuration
medusa> reload -r myanalysis.recipe
# Or at startup
$ python3 medusa.py -r myanalysis.recipe
```

For non-interactive analysis:

```bash
$ python3 medusa.py --recipe myanalysis.recipe --not-interactive --time 300 --package-name com.example.app --device emulator-5554 --save output.log
```

This allows for integration into automated testing pipelines.

Sources: [medusa.py:356-375](), [medusa.py:134-170]()

## Conclusion

Medusa's modular architecture and extensive capabilities make it suitable for a wide range of mobile application analysis scenarios. Whether performing security assessments, analyzing malware, or reverse engineering applications, Medusa provides the tools needed to gain insights into application behavior and identify potential security issues.

For more information on specific components, refer to the other sections of this documentation:
- [Core Components](#2) for details on medusa.py and mango.py
- [Module System](#3) for information on creating and managing modules
- [Security Testing Capabilities](#4) for in-depth coverage of security testing features