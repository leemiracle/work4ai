<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [intruder/README.md](intruder/README.md)
- [requirements.txt](requirements.txt)
- [resources/external/jetbrains.png](resources/external/jetbrains.png)

</details>



This page provides an introduction to AppMon and guides you through the initial setup process. It covers the framework's purpose, architecture overview, system requirements, and high-level installation steps to get you started with runtime security profiling of mobile applications.

For detailed installation instructions, see [Installation and Dependencies](#2.1). For step-by-step usage instructions, see [Quick Start Guide](#2.2).

## What is AppMon?

AppMon is an automated framework for monitoring and tampering with system API calls of native macOS, iOS, and Android applications. Built on top of the Frida dynamic instrumentation toolkit, AppMon enables security researchers and penetration testers to analyze application behavior in real-time without requiring jailbroken or rooted devices.

### Core Capabilities

AppMon provides several key functionalities:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| **AppMon Sniffer** | API call interception | Monitor system calls, network traffic, cryptographic operations |
| **AppMon Intruder** | Runtime manipulation | Modify API call parameters, bypass security controls |
| **Android Tracer** | Java class analysis | Automatic method tracing, argument inspection |
| **IPA Installer** | iOS app preparation | Create inspectable IPAs for non-jailbroken devices |
| **APK Builder** | Android app preparation | Generate instrumented APKs for non-rooted devices |

Sources: [README.md:9-19]()

## Architecture Overview

The following diagram illustrates AppMon's high-level architecture and how its components interact:

### Main Framework Components

```mermaid
graph TB
    subgraph "Core Framework"
        appmon["appmon.py<br/>Flask Web Server<br/>Main Orchestrator"]
        viewreport["viewreport.py<br/>Report Viewer<br/>Web Interface"]
        database[("Database<br/>SQLite Storage<br/>api_captures")]
    end
    
    subgraph "App Preparation Tools"
        ipa_installer["ipa_installer.py<br/>iOS IPA Modification<br/>FridaGadget Injection"]
        apk_builder["apk_builder.py<br/>Android APK Builder<br/>Smali Bytecode Injection"]
    end
    
    subgraph "Dynamic Analysis"
        intruder["intruder/appintruder.py<br/>Runtime Instrumentation<br/>Security Bypass"]
        tracer["tracer/android_tracer.py<br/>Java Method Tracing<br/>Class Discovery"]
        scripts["scripts/<br/>Platform Scripts<br/>JS Instrumentation"]
    end
    
    subgraph "Target Platforms"
        ios_apps["iOS Applications<br/>Non-jailbroken"]
        android_apps["Android Applications<br/>Non-rooted"]
        macos_apps["macOS Applications<br/>Native Apps"]
    end
    
    %% Core connections
    appmon --> database
    viewreport --> database
    
    %% Preparation workflow
    ipa_installer --> ios_apps
    apk_builder --> android_apps
    
    %% Analysis workflow
    intruder --> appmon
    tracer --> appmon
    scripts --> appmon
    
    %% Target connections
    intruder --> ios_apps
    intruder --> android_apps
    intruder --> macos_apps
    tracer --> android_apps
    scripts --> ios_apps
    scripts --> android_apps
    scripts --> macos_apps
```

Sources: [README.md:13-19](), [requirements.txt:1-19]()

### Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Input Phase"
        original_apps["Original Apps<br/>IPA/APK Files"]
        live_apps["Live Applications<br/>Running Processes"]
    end
    
    subgraph "Preparation Phase"
        frida_injection["Frida Injection<br/>FridaGadget.dylib<br/>Frida libraries"]
        code_signing["Code Signing<br/>appmon.keystore<br/>iOS certificates"]
    end
    
    subgraph "Instrumentation Engine"
        frida_core["Frida Framework<br/>JavaScript Agents<br/>API Hooking"]
        monitoring_scripts["Monitoring Scripts<br/>Platform-specific<br/>Security Analysis"]
    end
    
    subgraph "Data Processing"
        flask_api["Flask API<br/>/api/fetch<br/>Data Endpoints"]
        dataset_db["Dataset Library<br/>SQLite Operations<br/>api_captures table"]
    end
    
    subgraph "Output Phase"
        web_interface["Web Interface<br/>Real-time Monitoring<br/>Historical Analysis"]
        security_reports["Security Reports<br/>Vulnerability Detection<br/>Behavior Analysis"]
    end
    
    %% Flow connections
    original_apps --> frida_injection
    frida_injection --> code_signing
    code_signing --> frida_core
    live_apps --> frida_core
    
    frida_core --> monitoring_scripts
    monitoring_scripts --> flask_api
    flask_api --> dataset_db
    dataset_db --> web_interface
    web_interface --> security_reports
```

Sources: [requirements.txt:5-7](), [README.md:9-19]()

## System Requirements

Before installing AppMon, ensure your system meets the following requirements:

### Operating System Support
- **macOS**: 10.12 or later (for iOS app analysis)
- **Linux**: Ubuntu 18.04+ or equivalent
- **Windows**: Windows 10 with WSL2 (limited support)

### Development Tools
- **Python**: 3.6 or later
- **Node.js**: 12.0 or later (for iOS toolchain)
- **Xcode**: Latest version (macOS only, for iOS development)
- **Android SDK**: Latest version (for Android development)

### Hardware Requirements
- **RAM**: Minimum 4GB, recommended 8GB+
- **Storage**: 2GB free space for framework and dependencies
- **USB**: For device connection and debugging

Sources: [requirements.txt:1-19]()

## Installation Overview

AppMon installation involves several steps to set up the core framework and platform-specific tools:

### Core Dependencies Installation

1. **Python Environment Setup**
   ```bash
   pip install -r requirements.txt
   ```
   Key packages include:
   - `Flask==1.0.2` - Web framework
   - `frida==12.2.6` - Dynamic instrumentation
   - `dataset==1.3.2` - Database abstraction

2. **Platform-Specific Tools**
   - iOS: Xcode command line tools, `ios-deploy`, `node-applesign`
   - Android: Android SDK, `aapt`, `apktool`, `zipalign`

3. **Framework Verification**
   ```bash
   python appmon.py --help
   ```

For complete installation instructions with troubleshooting steps, see [Installation and Dependencies](#2.1).

Sources: [requirements.txt:1-19]()

## Quick Start Workflow

Once installed, the typical AppMon workflow follows these phases:

### 1. Application Preparation
```mermaid
graph LR
    original["Original App<br/>IPA/APK"]
    prepare["Preparation Tool<br/>ipa_installer.py<br/>apk_builder.py"]
    instrumented["Instrumented App<br/>Frida-enabled"]
    
    original --> prepare
    prepare --> instrumented
```

### 2. Analysis Session
```mermaid
graph LR
    start["Start AppMon<br/>python appmon.py"]
    target["Select Target<br/>Choose Application"]
    monitor["Monitor APIs<br/>Real-time Analysis"]
    report["Generate Report<br/>Security Findings"]
    
    start --> target
    target --> monitor
    monitor --> report
```

### 3. Results Review
- Access web interface at `http://localhost:5000`
- Review captured API calls in real-time
- Export findings for further analysis

For detailed step-by-step instructions, see [Quick Start Guide](#2.2).

Sources: [README.md:15-19]()

## Framework Components Deep Dive

### Core Orchestrator (`appmon.py`)
The main application server that coordinates all framework activities. It provides:
- Flask web server for user interface
- Frida session management
- Database operations coordination
- API endpoint handling

### Report Viewer (`viewreport.py`)
Web-based interface for analyzing captured data:
- Real-time API call monitoring
- Historical data visualization
- Export and filtering capabilities

### Application Preparation Tools
- **`ipa_installer.py`**: Modifies iOS applications to inject Frida gadgets
- **`apk_builder.py`**: Rebuilds Android applications with instrumentation libraries

### Dynamic Analysis Components
- **`intruder/appintruder.py`**: Advanced runtime manipulation and security bypass
- **`tracer/android_tracer.py`**: Automated Java class and method discovery
- **`scripts/`**: Platform-specific JavaScript instrumentation

Sources: [README.md:13-19]()

## Next Steps

After completing the basic setup:

1. **Learn the Installation Process**: Follow [Installation and Dependencies](#2.1) for detailed setup instructions
2. **Try Your First Analysis**: Use [Quick Start Guide](#2.2) to analyze your first application
3. **Explore Core Components**: Read [Core Architecture](#3) to understand the framework internals
4. **Platform-Specific Setup**: Configure tools for your target platform in [Application Preparation](#4)
5. **Advanced Analysis**: Learn about monitoring scripts in [Monitoring Scripts](#6)

For comprehensive usage examples and advanced features, explore the remaining sections of this documentation.

---

