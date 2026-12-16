# Page: AppMon Overview

# AppMon Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [intruder/README.md](intruder/README.md)
- [resources/external/jetbrains.png](resources/external/jetbrains.png)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AppMon framework, covering its architecture, core components, and capabilities as a runtime security profiling tool for mobile applications. For installation instructions and quick start guidance, see [Getting Started](#2). For detailed information about specific components, refer to [Core Architecture](#3), [Application Preparation](#4), [Dynamic Analysis Tools](#5), and [Monitoring Scripts](#6).

## What is AppMon

AppMon is an automated framework for monitoring and tampering with system API calls of native macOS, iOS, and Android applications. Built on the [Frida](http://www.frida.re) dynamic instrumentation toolkit, AppMon enables security researchers and developers to perform runtime analysis of mobile applications without requiring jailbroken or rooted devices.

The framework operates as a comprehensive security testing platform that can intercept, analyze, and manipulate API calls in real-time, providing deep insights into application behavior, security implementations, and potential vulnerabilities.

**Sources:** [README.md:9-11]()

## Core Architecture Overview

AppMon follows a modular architecture centered around a Flask-based web application that orchestrates various analysis components through Frida instrumentation.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Core Framework"
        APPMON["appmon.py<br/>Main Flask Application"]
        VIEWREPORT["viewreport.py<br/>Report Viewer Interface"]
        DATABASE[("SQLite Database<br/>api_captures table")]
    end
    
    subgraph "Application Preparation"
        IPA_INSTALLER["ipa_installer.py<br/>iOS App Modification"]
        APK_BUILDER["apk_builder.py<br/>Android App Modification"]
    end
    
    subgraph "Dynamic Analysis"
        INTRUDER["intruder/appintruder.py<br/>Runtime Manipulation"]
        TRACER["tracer/android_tracer.py<br/>Method Discovery"]
        SCRIPTS["scripts/<br/>Platform Monitoring"]
    end
    
    subgraph "Target Platforms"
        IOS_APPS["iOS Applications"]
        ANDROID_APPS["Android Applications"] 
        MACOS_APPS["macOS Applications"]
    end
    
    APPMON --> DATABASE
    VIEWREPORT --> DATABASE
    
    IPA_INSTALLER --> IOS_APPS
    APK_BUILDER --> ANDROID_APPS
    
    INTRUDER --> IOS_APPS
    INTRUDER --> ANDROID_APPS
    INTRUDER --> MACOS_APPS
    
    TRACER --> ANDROID_APPS
    SCRIPTS --> IOS_APPS
    SCRIPTS --> ANDROID_APPS
    SCRIPTS --> MACOS_APPS
    
    INTRUDER --> APPMON
    TRACER --> APPMON
    SCRIPTS --> APPMON
```

**Sources:** [README.md:13-19]()

### Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Input"
        TARGET_APPS["Target Applications<br/>IPA/APK Files<br/>Live Processes"]
    end
    
    subgraph "Preparation"
        PREPARE["Application Preparation<br/>ipa_installer.py<br/>apk_builder.py"]
    end
    
    subgraph "Instrumentation"
        FRIDA_CORE["Frida Framework<br/>JavaScript Injection<br/>API Hooking"]
        MONITOR_SCRIPTS["Monitoring Scripts<br/>scripts/ios/<br/>scripts/android/"]
    end
    
    subgraph "Collection"
        JSON_DATA["JSON Payloads<br/>Timestamped Events<br/>API Call Data"]
        DB_STORAGE[("dataset Library<br/>SQLite api_captures")]
    end
    
    subgraph "Analysis"
        FLASK_API["Flask Routes<br/>/api/fetch<br/>Real-time Data"]
        WEB_UI["Web Interface<br/>monitor.html<br/>index.html"]
    end
    
    TARGET_APPS --> PREPARE
    PREPARE --> FRIDA_CORE
    FRIDA_CORE --> MONITOR_SCRIPTS
    MONITOR_SCRIPTS --> JSON_DATA
    JSON_DATA --> DB_STORAGE
    DB_STORAGE --> FLASK_API
    FLASK_API --> WEB_UI
```

**Sources:** [README.md:13-19]()

## Key Components

### AppMon Sniffer
The core interception engine that captures API calls to identify interesting operations performed by applications. Implemented through Frida JavaScript agents that hook into system APIs and application functions.

### AppMon Intruder  
Located in `intruder/appintruder.py`, this component enables runtime manipulation of API call data to modify application behavior. It provides advanced security bypass techniques and custom script injection capabilities.

### AppMon Android Tracer
The `tracer/android_tracer.py` module automatically discovers and traces Java classes, methods, arguments, and data types in Android applications, providing comprehensive runtime analysis of Android-specific APIs.

### AppMon IPA Installer
Creates and installs "inspectable" IPA files on non-jailbroken iOS devices by injecting the Frida gadget (`FridaGadget.dylib`) and handling code signing requirements.

### AppMon APK Builder  
Generates modified APK files that can be analyzed on non-rooted Android devices by injecting Frida libraries and modifying Smali bytecode while maintaining proper APK signing.

**Sources:** [README.md:13-19]()

## System Capabilities

AppMon provides comprehensive runtime analysis across multiple security domains:

| Security Domain | Capabilities | Platform Support |
|-----------------|-------------|------------------|
| **Cryptographic Operations** | Cipher usage monitoring, key management tracking, hash function analysis | iOS, Android |
| **Network Security** | HTTP/HTTPS traffic interception, SSL pinning bypass, certificate validation monitoring | iOS, Android, macOS |
| **Data Storage** | Keychain access tracking, database operations monitoring, file system activity analysis | iOS, Android |
| **Authentication** | Touch ID bypass, root detection circumvention, certificate installation monitoring | iOS, Android |
| **Inter-Process Communication** | Intent monitoring, broadcast interception, service communication tracking | Android |

### Technology Stack

```mermaid
graph TB
    subgraph "Frontend"
        HTML["HTML Templates<br/>index.html<br/>monitor.html"]
        JS["JavaScript/jQuery<br/>DataTables<br/>AJAX"]
        CSS["Bootstrap CSS<br/>Responsive UI"]
    end
    
    subgraph "Backend"
        FLASK["Flask Framework<br/>Route Handling<br/>API Endpoints"]
        FRIDA["Frida Framework<br/>Dynamic Instrumentation<br/>JavaScript Runtime"]
        DATASET["dataset Library<br/>SQLite Operations<br/>Database Abstraction"]
    end
    
    subgraph "Platform Tools"
        IOS_TOOLS["iOS Tools<br/>ios-deploy<br/>node-applesign<br/>ideviceinstaller"]
        ANDROID_TOOLS["Android Tools<br/>aapt<br/>apktool<br/>zipalign"]
    end
    
    subgraph "External Dependencies"
        XCODE["Xcode Toolchain<br/>Code Signing"]
        ANDROID_SDK["Android SDK<br/>Build Tools"]
        NODE["Node.js<br/>Package Management"]
    end
    
    HTML --> FLASK
    JS --> FLASK
    FLASK --> DATASET
    FLASK --> FRIDA
    FRIDA --> IOS_TOOLS
    FRIDA --> ANDROID_TOOLS
    IOS_TOOLS --> XCODE
    ANDROID_TOOLS --> ANDROID_SDK
```

**Sources:** Based on system architecture analysis from README and provided diagrams

## Workflow Overview

### Application Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant appmon.py as "appmon.py"
    participant Preparation as "App Preparation"
    participant Frida as "Frida Runtime"
    participant Scripts as "Monitor Scripts"
    participant Database as "SQLite DB"
    participant WebUI as "Web Interface"
    
    User->>appmon.py: Start analysis session
    appmon.py->>Preparation: Prepare target application
    Preparation->>Frida: Inject instrumentation
    Frida->>Scripts: Load monitoring scripts
    Scripts->>Database: Store API captures
    Database->>WebUI: Real-time data updates
    WebUI->>User: Display analysis results
    
    loop Runtime Analysis
        Scripts->>Database: Continuous API monitoring
        Database->>WebUI: Live data streaming
    end
```

### Security Analysis Process

1. **Application Discovery**: Identify running processes and select targets for analysis
2. **Application Preparation**: Create inspectable versions with injected instrumentation 
3. **Dynamic Instrumentation**: Hook API calls and intercept data flows using Frida
4. **Data Collection**: Capture API interactions, security events, and behavioral artifacts
5. **Real-time Analysis**: Process and visualize security-relevant information through the web interface
6. **Report Generation**: Export analysis results and security findings

**Sources:** Based on workflow analysis from system architecture diagrams

## File Structure Overview

The AppMon codebase is organized into several key directories:

- **Core Application**: `appmon.py` (main orchestrator), `viewreport.py` (reporting interface)
- **Application Preparation**: `ipa_installer.py`, `apk_builder.py` 
- **Dynamic Analysis**: `intruder/`, `tracer/`
- **Monitoring Scripts**: `scripts/ios/`, `scripts/android/`, `scripts/common/`
- **Web Interface**: HTML templates, static assets, JavaScript components
- **Database**: SQLite storage managed through the `dataset` library

This modular architecture enables extensible security analysis capabilities across multiple mobile platforms while maintaining a unified interface for researchers and security professionals.

**Sources:** Based on table of contents structure and component analysis

---

# Page: Getting Started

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ipa_installer/build.sh](ipa_installer/build.sh)
- [ipa_installer/release/FridaGadget.dylib](ipa_installer/release/FridaGadget.dylib)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive installation instructions and dependency requirements for the AppMon framework. It covers Python package dependencies, platform-specific external tools, and system requirements needed to run AppMon's runtime security profiling capabilities.

For information about setting up the development environment and build processes, see [Build and Development Setup](#7.1). For platform-specific application preparation tools, see [iOS App Preparation](#4.1) and [Android App Preparation](#4.2).

## System Requirements Overview

AppMon requires a multi-layered dependency stack that supports cross-platform mobile application analysis. The framework operates as a Flask web application with Frida-based dynamic instrumentation capabilities.

### Dependency Stack Architecture

```mermaid
graph TB
    subgraph "AppMon Core Application"
        APPMON["appmon.py"]
        VIEWREPORT["viewreport.py"]
        IPA_INSTALLER["ipa_installer.py"]
        APK_BUILDER["apk_builder.py"]
    end
    
    subgraph "Python Dependencies"
        FLASK["Flask==1.0.2"]
        FRIDA["frida==12.2.6"]
        DATASET["dataset==1.3.2"]
        SQLALCHEMY["SQLAlchemy==1.3.0"]
        JINJA2["Jinja2==2.10.1"]
        WERKZEUG["Werkzeug==0.15.3"]
    end
    
    subgraph "Platform Tools - iOS"
        IOS_DEPLOY["ios-deploy"]
        NODE_APPLESIGN["node-applesign"]
        OPTOOL["optool"]
        IDEVICEINSTALLER["ideviceinstaller"]
        FRIDA_GADGET["FridaGadget.dylib"]
    end
    
    subgraph "Platform Tools - Android"
        AAPT["aapt"]
        APKTOOL["apktool"]
        ZIPALIGN["zipalign"]
        APKSIGNER["apksigner"]
    end
    
    subgraph "System Dependencies"
        XCODE["Xcode"]
        ANDROID_SDK["Android SDK"]
        NODE_JS["Node.js"]
        HOMEBREW["Homebrew"]
    end
    
    APPMON --> FLASK
    APPMON --> FRIDA
    VIEWREPORT --> FLASK
    IPA_INSTALLER --> NODE_APPLESIGN
    IPA_INSTALLER --> OPTOOL
    APK_BUILDER --> AAPT
    APK_BUILDER --> APKTOOL
    
    FLASK --> JINJA2
    FLASK --> WERKZEUG
    DATASET --> SQLALCHEMY
    
    NODE_APPLESIGN --> NODE_JS
    IOS_DEPLOY --> NODE_JS
    OPTOOL --> XCODE
    IDEVICEINSTALLER --> HOMEBREW
    
    AAPT --> ANDROID_SDK
    APKTOOL --> ANDROID_SDK
```

Sources: [requirements.txt:1-19](), [ipa_installer/build.sh:1-17]()

## Python Dependencies

The core Python dependencies are specified in `requirements.txt` and provide the foundation for AppMon's web interface, database operations, and dynamic instrumentation capabilities.

### Core Framework Dependencies

| Package | Version | Purpose | Code Integration |
|---------|---------|---------|------------------|
| `Flask` | 1.0.2 | Web application framework | Main routes in `appmon.py`, template rendering in `viewreport.py` |
| `frida` | 12.2.6 | Dynamic instrumentation engine | Script injection across all monitoring modules |
| `dataset` | 1.3.2 | SQLite database abstraction | Data persistence for API captures and artifacts |
| `SQLAlchemy` | 1.3.0 | Database ORM | Underlying database operations via `dataset` |

### Web Framework Support Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `Jinja2` | 2.10.1 | Template engine for Flask |
| `Werkzeug` | 0.15.3 | WSGI utilities for Flask |
| `itsdangerous` | 0.24 | Secure data serialization |
| `MarkupSafe` | 1.0 | HTML/XML string escaping |

### Database and Migration Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `alembic` | 1.0.0 | Database migration management |
| `Mako` | 1.0.7 | Template library for Alembic |
| `python-editor` | 1.0.3 | Editor integration for Alembic |

### Utility Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `termcolor` | 1.1.0 | Terminal output formatting |
| `chardet` | 3.0.4 | Character encoding detection |
| `htmlentities` | 0.2.1 | HTML entity encoding/decoding |
| `banal` | 0.3.7 | Data validation utilities |
| `normality` | 0.6.1 | Text normalization |
| `python-dateutil` | 2.7.3 | Date/time parsing extensions |
| `six` | 1.11.0 | Python 2/3 compatibility |
| `Click` | 7.0 | Command-line interface utilities |

Sources: [requirements.txt:1-19]()

## Platform-Specific Dependencies

### iOS Platform Dependencies

The iOS analysis capabilities require a comprehensive toolchain for application modification, code signing, and device deployment.

```mermaid
graph LR
    subgraph "iOS Toolchain Flow"
        FRIDA_GADGET["FridaGadget.dylib<br/>Dynamic Library"]
        NODE_APPLESIGN["node-applesign<br/>Code Signing"]
        IOS_DEPLOY["ios-deploy<br/>Device Deployment"]
        OPTOOL["optool<br/>Binary Modification"]
        IDEVICEINSTALLER["ideviceinstaller<br/>App Installation"]
    end
    
    subgraph "Build Dependencies"
        XCODE["Xcode<br/>Build System"]
        HOMEBREW["Homebrew<br/>Package Manager"]
        NODE_JS["Node.js<br/>Runtime"]
        GIT["Git<br/>Source Control"]
    end
    
    subgraph "Source Repositories"
        FRIDA_RELEASES["github.com/frida/frida/releases"]
        APPLESIGN_REPO["github.com/nowsecure/node-applesign"]
        OPTOOL_REPO["github.com/alexzielenski/optool"]
        COREPARSE_REPO["github.com/beelsebob/CoreParse"]
    end
    
    FRIDA_RELEASES --> FRIDA_GADGET
    APPLESIGN_REPO --> NODE_APPLESIGN  
    OPTOOL_REPO --> OPTOOL
    COREPARSE_REPO --> OPTOOL
    
    NODE_JS --> NODE_APPLESIGN
    NODE_JS --> IOS_DEPLOY
    XCODE --> OPTOOL
    HOMEBREW --> IDEVICEINSTALLER
    GIT --> NODE_APPLESIGN
    GIT --> OPTOOL
    
    FRIDA_GADGET --> NODE_APPLESIGN
    NODE_APPLESIGN --> IOS_DEPLOY
    OPTOOL --> IDEVICEINSTALLER
```

#### iOS Dependency Installation Process

The iOS toolchain setup is automated through the build script:

1. **FridaGadget.dylib Acquisition**: Downloads latest universal iOS gadget from Frida releases
2. **node-applesign Setup**: Clones and installs specific commit (`095a38c7ab629b9103f68872b79ef53d68cb6291`)
3. **ios-deploy Installation**: Global npm package for device deployment
4. **optool Compilation**: Builds binary modification tool with CoreParse dependency
5. **ideviceinstaller Setup**: Homebrew-managed device communication tool

#### iOS System Requirements

- **macOS**: Required for Xcode and iOS development tools
- **Xcode**: Complete development environment with command-line tools
- **Homebrew**: Package manager for `ideviceinstaller`
- **Node.js**: Runtime for `node-applesign` and `ios-deploy`

Sources: [ipa_installer/build.sh:1-17]()

### Android Platform Dependencies

Android analysis requires the Android SDK build tools for APK manipulation and signing.

| Tool | Purpose | Source |
|------|---------|---------|
| `aapt` | Android Asset Packaging Tool | Android SDK |
| `apktool` | APK reverse engineering tool | Third-party |
| `zipalign` | APK optimization tool | Android SDK |
| `apksigner` | APK signing utility | Android SDK |

#### Android System Requirements

- **Android SDK**: Complete SDK with build-tools
- **Java Development Kit (JDK)**: Required for Android tools
- **Platform Tools**: ADB and related utilities

Sources: Referenced from Android app preparation requirements

## Installation Process

### 1. Python Environment Setup

```bash
# Create virtual environment (recommended)
python3 -m venv appmon-env
source appmon-env/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Platform-Specific Tool Installation

#### For iOS Analysis

```bash
cd ipa_installer
chmod +x build.sh
./build.sh
```

This script will:
- Download `FridaGadget.dylib` from the latest Frida release
- Install `node-applesign` with locked commit version
- Build `optool` with CoreParse dependencies
- Install `ios-deploy` and `ideviceinstaller`

#### For Android Analysis

Install Android SDK and ensure the following tools are in PATH:
- `aapt`
- `apktool`
- `zipalign`
- `apksigner`

### 3. Verification

Verify the installation by checking key dependencies:

```bash
# Verify Python dependencies
python -c "import flask, frida, dataset; print('Python dependencies OK')"

# Verify iOS tools (macOS only)
optool
ios-deploy --version
ideviceinstaller --help

# Verify Android tools
aapt version
apktool --version
```

Sources: [requirements.txt:1-19](), [ipa_installer/build.sh:1-17]()

## Common Installation Issues

### Frida Version Compatibility

The framework is locked to `frida==12.2.6`. Newer versions may have API changes that break compatibility with existing monitoring scripts.

### iOS Code Signing Requirements 

iOS analysis requires:
- Valid Apple Developer account for code signing
- Appropriate provisioning profiles
- Device registration for development builds

### Android Keystore Management

The framework uses `appmon.keystore` for APK signing. Ensure proper keystore generation and management for Android analysis.

Sources: [requirements.txt:7](), [ipa_installer/build.sh:4-8]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [appmon.py](appmon.py)
- [intruder/README.md](intruder/README.md)
- [resources/external/jetbrains.png](resources/external/jetbrains.png)

</details>



This document provides step-by-step instructions for running your first AppMon analysis session. It covers the essential commands and workflow to get started with runtime security profiling of mobile and desktop applications.

For detailed installation requirements and dependencies, see [Installation and Dependencies](#2.1). For advanced instrumentation techniques, see [Dynamic Analysis Tools](#5).

## Overview

AppMon enables runtime security analysis of applications across iOS, Android, and macOS platforms through dynamic instrumentation. The basic workflow involves instrumenting a target application with Frida scripts, capturing API calls and security-relevant operations, and viewing results through a web interface.

**Basic AppMon Workflow:**

```mermaid
flowchart TD
    START[["Start Analysis Session"]] --> ATTACH["frida.attach() or frida.spawn()"]
    ATTACH --> INJECT["session.create_script()"]
    INJECT --> MONITOR["JavaScript agents monitor APIs"]
    MONITOR --> CAPTURE["on_message() handler"]
    CAPTURE --> STORE["db.save_to_database()"]
    STORE --> WEB["Flask app serves /monitor/"]
    WEB --> VIEW["View results at localhost:5000"]
    
    subgraph "Target Application"
        APP["Mobile/Desktop App"]
    end
    
    subgraph "AppMon Core"
        APPMON["appmon.py"]
        DB[("SQLite Database<br/>app_dumps/*.db")]
        SCRIPTS["scripts/ directory<br/>Platform-specific JS"]
    end
    
    subgraph "Web Interface"
        FLASK["Flask routes:<br/>/ (landing)<br/>/monitor/<br/>/api/fetch"]
    end
    
    APP --> ATTACH
    APPMON --> INJECT
    SCRIPTS --> INJECT
    CAPTURE --> DB
    DB --> FLASK
```

Sources: [appmon.py:294-396](), [appmon.py:19-43](), [appmon.py:59-89]()

## Command Structure

All AppMon analysis sessions use the main `appmon.py` script with platform-specific parameters:

```bash
python appmon.py -a <APP_NAME> -p <PLATFORM> -s <SCRIPT_PATH> [OPTIONS]
```

**Core Parameters:**

| Parameter | Description | Values | Required |
|-----------|-------------|---------|----------|
| `-a` | Process name or identifier | App name, bundle ID, or PID | Yes |
| `-p` | Target platform | `ios`, `iossim`, `android`, `macos` | Yes |
| `-s` | Instrumentation scripts | File or directory path | Yes |
| `--spawn` | Launch mode | `1` (spawn) or `0` (attach) | No |
| `-o` | Output directory | Path for dumps/logs | No |
| `-r` | Report database name | Custom DB filename | No |

Sources: [appmon.py:92-141]()

## Platform-Specific Quick Start

### Android Applications

**Attach to Running App:**
```bash
python appmon.py -a com.example.app -p android -s scripts/Android/
```

**Spawn New App Instance:**
```bash
python appmon.py -a com.example.app -p android -s scripts/Android/ --spawn 1
```

The `init_session()` function handles USB device connection via `frida.get_usb_device()` and provides troubleshooting hints for common Android setup issues.

Sources: [appmon.py:294-363](), [appmon.py:330-335]()

### iOS Applications

**Non-Jailbroken Device (with prepared IPA):**
```bash
python appmon.py -a YourApp -p ios -s scripts/iOS/
```

**iOS Simulator:**
```bash
python appmon.py -a YourApp -p iossim -s scripts/iOS/
```

For non-jailbroken devices, apps must be prepared using the IPA installer tool. See [iOS App Preparation](#4.1) for details.

Sources: [appmon.py:314-321](), [appmon.py:336-346]()

### macOS Applications

```bash
python appmon.py -a "Application Name" -p macos -s scripts/MacOS/
```

Uses `frida.get_local_device()` for local macOS application attachment.

Sources: [appmon.py:322-326]()

## Execution Flow

**AppMon Session Initialization:**

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant MAIN as "appmon.py"
    participant FRIDA as "Frida Session"
    participant TARGET as "Target App"
    participant WEB as "Flask Server"
    
    CLI->>MAIN: "python appmon.py -a app -p platform -s scripts/"
    MAIN->>MAIN: "init_opts() parse arguments"
    MAIN->>MAIN: "init_session() create device connection"
    MAIN->>FRIDA: "device.attach(app_name) or device.spawn()"
    FRIDA->>TARGET: "Attach to process"
    MAIN->>MAIN: "merge_scripts() if directory provided"
    MAIN->>FRIDA: "session.create_script(injection_source)"
    FRIDA->>TARGET: "Inject JavaScript agents"
    TARGET->>MAIN: "API calls trigger on_message()"
    MAIN->>MAIN: "db.save_to_database()"
    MAIN->>WEB: "app.run() start Flask server"
    
    Note over WEB: "Access http://localhost:5000"
```

Sources: [appmon.py:365-383](), [appmon.py:184-202](), [appmon.py:143-157]()

## Viewing Results

### Web Interface Access

Once AppMon starts successfully, access the monitoring interface:

1. **Main Dashboard:** `http://localhost:5000`
   - Lists all available analysis sessions
   - Managed by the `landing_page()` route function

2. **Live Monitoring:** `http://localhost:5000/monitor/?app=<APP_NAME>`
   - Real-time API capture display
   - Served by `monitor_page()` route

3. **Data API:** `http://localhost:5000/api/fetch?app=<APP_NAME>&id=<INDEX>`
   - JSON data endpoint for programmatic access
   - Handled by `serve_json()` function

Sources: [appmon.py:71-89](), [appmon.py:59-68]()

### Database Storage

Captured data is automatically stored in SQLite databases:

- **Location:** `app_dumps/<APP_NAME>.db`
- **Format:** Structured JSON payloads with timestamps
- **Access:** Via web interface or direct database queries

The `on_message()` handler processes all instrumentation callbacks and saves them using `db.save_to_database()`.

Sources: [appmon.py:194-196](), [appmon.py:130-132]()

## Common Usage Patterns

### List Running Applications

```bash
python appmon.py -p android -ls 1
python appmon.py -p ios -ls 1
```

Uses `list_processes()` function to enumerate available targets via `session.enumerate_processes()`.

Sources: [appmon.py:174-177](), [appmon.py:369-371]()

### Custom Script Directory

```bash
python appmon.py -a com.example.app -p android -s /path/to/custom/scripts/
```

The `merge_scripts()` function automatically combines multiple JavaScript files from a directory.

Sources: [appmon.py:143-157]()

### Custom Output Location

```bash
python appmon.py -a com.example.app -p android -s scripts/Android/ -o /custom/output/path/
```

Sources: [appmon.py:130-132](), [appmon.py:191-192]()

## Troubleshooting Quick Reference

AppMon provides platform-specific troubleshooting hints through the `init_session()` function:

**Android Issues:**
- USB Debugging enabled?
- `frida-server` running on device?
- `adb` daemon running?

**iOS Issues:**
- Frida module installed from Cydia?
- FridaGadget injected via `ipa_installer`?

**iOS Simulator Issues:**
- FridaGadget integrated with Xcode project?
- Frida listening message in console logs?

Sources: [appmon.py:304-321]()

## Next Steps

After completing your first analysis session:

- **Application Preparation:** Learn about preparing non-jailbroken/non-rooted apps in [Application Preparation](#4)
- **Advanced Instrumentation:** Explore the Intruder system for custom bypasses in [Intruder System](#5.1)
- **Script Customization:** Review platform-specific monitoring capabilities in [Monitoring Scripts](#6)
- **Web Interface Features:** Discover advanced reporting features in [Web Interface](#3.3)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appmon.py](appmon.py)
- [database/__init__.py](database/__init__.py)

</details>



This document provides a comprehensive overview of AppMon's core architectural components and their interactions. It covers the main orchestration layer, data persistence mechanisms, web interface infrastructure, and the dynamic instrumentation pipeline that enables runtime security analysis.

For detailed information about individual platform preparation tools, see [Application Preparation](#4). For monitoring script implementations, see [Monitoring Scripts](#6). For development and deployment processes, see [Development and Deployment](#7).

## Core Components Overview

AppMon's architecture consists of four primary components that work together to provide runtime security analysis capabilities:

| Component | Primary File | Purpose | Key Technologies |
|-----------|--------------|---------|------------------|
| Main Orchestrator | `appmon.py` | Flask web server, Frida integration, session management | Flask, Frida |
| Database Layer | `database/__init__.py` | Data persistence, API capture storage | SQLite, Dataset |
| Web Interface | Templates + Routes | Real-time monitoring, report viewing | HTML, JavaScript, Bootstrap |
| Script Injection System | Dynamic loading | JavaScript agent deployment, message handling | Frida JavaScript API |

## Component Architecture

```mermaid
graph TB
    subgraph "AppMon Core Architecture"
        MAIN["appmon.py<br/>Main Orchestrator"]
        FLASK["Flask Web Server<br/>Routes & Templates"]
        FRIDA["Frida Integration<br/>Device & Session Management"]
        
        subgraph "Database Layer"
            DB_INIT["database/__init__.py"]
            SAVE_FUNC["save_to_database()"]
            READ_FUNC["read_from_database()"]
            SQLITE["SQLite Database<br/>api_captures table"]
        end
        
        subgraph "Web Interface"
            ROUTES["HTTP Routes<br/>/api/fetch, /monitor, /"]
            TEMPLATES["HTML Templates<br/>index.html, monitor.html"]
            STATIC["Static Assets<br/>CSS, JavaScript"]
        end
        
        subgraph "Script System"
            MERGE["merge_scripts()"]
            INJECT["generate_injection()"]
            MSG_HANDLER["on_message()"]
        end
    end
    
    subgraph "External Systems"
        DEVICE["Target Devices<br/>iOS, Android, macOS"]
        BROWSER["Web Browser<br/>User Interface"]
        SCRIPTS["JavaScript Agents<br/>Platform Scripts"]
    end
    
    MAIN --> FLASK
    MAIN --> FRIDA
    MAIN --> DB_INIT
    
    FLASK --> ROUTES
    ROUTES --> TEMPLATES
    TEMPLATES --> STATIC
    
    FRIDA --> DEVICE
    FRIDA --> SCRIPTS
    
    MERGE --> INJECT
    INJECT --> FRIDA
    MSG_HANDLER --> SAVE_FUNC
    
    SAVE_FUNC --> SQLITE
    READ_FUNC --> SQLITE
    ROUTES --> READ_FUNC
    
    BROWSER --> ROUTES
    DEVICE --> MSG_HANDLER
```

**Sources:** [appmon.py:1-396](), [database/__init__.py:1-91]()

## Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        ARGS["Command Line Arguments<br/>init_opts()"]
        SESSION_INIT["Session Initialization<br/>init_session()"]
        DEVICE_CONN["Device Connection<br/>frida.get_usb_device()"]
    end
    
    subgraph "Script Preparation"
        SCRIPT_PATH["Script Path Input<br/>-s parameter"]
        MERGE_CHECK{"Is Directory?"}
        SINGLE_SCRIPT["Single File Load"]
        MULTI_SCRIPT["merge_scripts()<br/>Combine Multiple Files"]
        MERGED_PATH["merged_script_path<br/>Temporary File"]
    end
    
    subgraph "Runtime Instrumentation"
        FRIDA_SESSION["Frida Session<br/>session.create_script()"]
        JS_INJECTION["JavaScript Injection<br/>generate_injection()"]
        ATTACH_SPAWN{"Attach or Spawn?"}
        DEVICE_ATTACH["device.attach()"]
        DEVICE_SPAWN["device.spawn()"]
    end
    
    subgraph "Message Processing"
        ON_MESSAGE["on_message()<br/>Message Handler"]
        MSG_TYPE{"Message Type"}
        SEND_TYPE["'send' Type<br/>API Capture Data"]
        ERROR_TYPE["'error' Type<br/>Script Errors"]
        DB_SAVE["save_to_database()<br/>SQLite Storage"]
    end
    
    subgraph "Web Server"
        FLASK_APP["Flask Application<br/>app.run()"]
        API_FETCH["'/api/fetch' Route<br/>serve_json()"]
        MONITOR_PAGE["'/monitor/' Route<br/>monitor_page()"]
        LANDING_PAGE["'/' Route<br/>landing_page()"]
        DB_READ["read_from_database()<br/>Data Retrieval"]
    end
    
    ARGS --> SESSION_INIT
    SESSION_INIT --> DEVICE_CONN
    
    SCRIPT_PATH --> MERGE_CHECK
    MERGE_CHECK -->|Yes| MULTI_SCRIPT
    MERGE_CHECK -->|No| SINGLE_SCRIPT
    MULTI_SCRIPT --> MERGED_PATH
    SINGLE_SCRIPT --> JS_INJECTION
    MERGED_PATH --> JS_INJECTION
    
    DEVICE_CONN --> FRIDA_SESSION
    JS_INJECTION --> FRIDA_SESSION
    FRIDA_SESSION --> ATTACH_SPAWN
    ATTACH_SPAWN -->|Attach| DEVICE_ATTACH
    ATTACH_SPAWN -->|Spawn| DEVICE_SPAWN
    
    DEVICE_ATTACH --> ON_MESSAGE
    DEVICE_SPAWN --> ON_MESSAGE
    ON_MESSAGE --> MSG_TYPE
    MSG_TYPE -->|send| SEND_TYPE
    MSG_TYPE -->|error| ERROR_TYPE
    SEND_TYPE --> DB_SAVE
    
    FRIDA_SESSION --> FLASK_APP
    FLASK_APP --> API_FETCH
    FLASK_APP --> MONITOR_PAGE
    FLASK_APP --> LANDING_PAGE
    API_FETCH --> DB_READ
```

**Sources:** [appmon.py:92-141](), [appmon.py:294-363](), [appmon.py:184-202](), [appmon.py:59-68]()

## Key Subsystems

### Session Management

The session management system handles device connections and Frida session lifecycle:

- **Device Detection**: Uses `frida.get_usb_device()`, `frida.get_remote_device()`, or `frida.get_local_device()` based on platform
- **Process Attachment**: Supports both attach (`device.attach()`) and spawn (`device.spawn()`) modes
- **Bundle ID Resolution**: Automatically resolves iOS bundle identifiers using `getBundleID()`
- **Display Name Detection**: Retrieves application display names using `getDisplayName()`

**Sources:** [appmon.py:294-363](), [appmon.py:268-292](), [appmon.py:216-266]()

### Script Injection Pipeline

The script injection system manages JavaScript agent deployment:

- **Script Merging**: `merge_scripts()` combines multiple JavaScript files from a directory
- **Injection Generation**: `generate_injection()` prepares the final script for injection  
- **Temporary File Management**: Uses `tempfile.mkdtemp()` for merged script storage
- **Script Loading**: `session.create_script()` deploys agents to target processes

**Sources:** [appmon.py:143-157](), [appmon.py:204-213](), [appmon.py:376-383]()

### Database Operations

The database layer provides structured storage for API captures:

- **Storage Format**: SQLite database with `api_captures` table
- **Data Structure**: Stores `time`, `operation`, `artifact`, `method`, `module`, `remark`
- **JSON Processing**: Handles JSON serialization/deserialization with HTML encoding
- **Query Interface**: Groups results by artifact for deduplication

**Sources:** [database/__init__.py:22-40](), [database/__init__.py:53-90]()

### Web Interface Routes

The Flask application exposes three primary routes:

| Route | Function | Purpose | Parameters |
|-------|----------|---------|------------|
| `/` | `landing_page()` | Application list and dashboard | None |
| `/monitor/` | `monitor_page()` | Real-time monitoring interface | `app` (app name) |
| `/api/fetch` | `serve_json()` | JSON data API endpoint | `id`, `app`/`reportdb` |

**Sources:** [appmon.py:77-89](), [appmon.py:71-74](), [appmon.py:59-68]()

## Integration Points

### Frida Integration
- **Device Management**: Platform-specific device connection logic
- **Script Lifecycle**: Creation, loading, message handling, and cleanup
- **Process Control**: Spawn/attach operations with error handling
- **Message Routing**: Bidirectional communication between JavaScript agents and Python

### Database Integration  
- **Automatic Persistence**: Message handler directly saves to database via `save_to_database()`
- **Web API Bridge**: Flask routes query database via `read_from_database()`
- **File Organization**: Database files stored in `app_dumps/` directory structure
- **Data Formatting**: HTML encoding and JSON processing for web display

**Sources:** [appmon.py:184-202](), [appmon.py:59-68](), [database/__init__.py:22-40](), [database/__init__.py:53-90]()

For detailed implementation specifics of each component, see [Main Orchestrator](#3.1), [Database Layer](#3.2), and [Web Interface](#3.3).

---

# Page: Main Orchestrator (appmon.py)

# Main Orchestrator (appmon.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appmon.py](appmon.py)

</details>



## Purpose and Scope

The main orchestrator serves as AppMon's central control system, coordinating dynamic instrumentation, web interface delivery, and data persistence operations. This component integrates Flask web framework with Frida dynamic instrumentation to provide a unified platform for runtime security analysis of mobile and desktop applications.

For information about the web-based report viewing interface, see [Web Interface](#3.3). For database operations and data storage mechanisms, see [Database Layer](#3.2).

## Architecture Overview

`appmon.py` functions as the primary entry point and orchestration layer, managing the interaction between multiple subsystems through a Flask web application that serves both as a user interface and API endpoint while coordinating Frida-based instrumentation sessions.

**Main Orchestrator System Architecture**
```mermaid
graph TB
    subgraph "Flask Web Application"
        ROUTES["Flask Routes"]
        STATIC["Static Assets"]
        TEMPLATES["HTML Templates"] 
    end
    
    subgraph "Command Line Interface"
        ARGPARSE["init_opts()"]
        VALIDATION["Argument Validation"]
    end
    
    subgraph "Frida Integration Layer"
        SESSION_INIT["init_session()"]
        DEVICE_MGR["Device Management"]
        SCRIPT_INJ["Script Injection"]
        MSG_HANDLER["on_message()"]
    end
    
    subgraph "Script Management"
        SCRIPT_MERGE["merge_scripts()"]
        SCRIPT_GEN["generate_injection()"]
        TEMP_FILES["Temporary Script Files"]
    end
    
    subgraph "Data Persistence"
        DB_WRITES["Database Writes"]
        OUTPUT_DIR["Output Directory Management"]
    end
    
    ARGPARSE --> SESSION_INIT
    SESSION_INIT --> DEVICE_MGR
    DEVICE_MGR --> SCRIPT_INJ
    SCRIPT_GEN --> SCRIPT_INJ
    SCRIPT_MERGE --> SCRIPT_GEN
    SCRIPT_INJ --> MSG_HANDLER
    MSG_HANDLER --> DB_WRITES
    
    ROUTES --> DB_WRITES
    ROUTES --> TEMPLATES
```

Sources: [appmon.py:1-396]()

## Flask Web Server Components

The Flask application provides three primary routes that handle web interface delivery and API data access. The web server operates concurrently with Frida instrumentation sessions to provide real-time monitoring capabilities.

### Route Handlers

| Route | Method | Function | Purpose |
|-------|--------|----------|---------|
| `/` | GET | `landing_page()` | Serves main interface with available app databases |
| `/monitor/` | GET | `monitor_page()` | Renders monitoring interface for specific applications |
| `/api/fetch` | GET | `serve_json()` | Provides JSON API for database queries |

**Flask Route and Database Integration**
```mermaid
graph LR
    subgraph "HTTP Requests"
        LANDING["/"]
        MONITOR["/monitor/"]
        API["/api/fetch"]
    end
    
    subgraph "Route Handlers"
        LANDING_FN["landing_page()"]
        MONITOR_FN["monitor_page()"]
        API_FN["serve_json()"]
    end
    
    subgraph "Data Operations"
        APP_LIST_SCAN["APP_LIST Population"]
        DB_READ["db.read_from_database()"]
        TEMPLATE_RENDER["Template Rendering"]
    end
    
    subgraph "Storage Layer"
        APP_DUMPS["app_dumps/ Directory"]
        DB_FILES["*.db Files"]
    end
    
    LANDING --> LANDING_FN
    MONITOR --> MONITOR_FN  
    API --> API_FN
    
    LANDING_FN --> APP_LIST_SCAN
    API_FN --> DB_READ
    MONITOR_FN --> TEMPLATE_RENDER
    
    APP_LIST_SCAN --> APP_DUMPS
    DB_READ --> DB_FILES
```

Sources: [appmon.py:77-89](), [appmon.py:71-74](), [appmon.py:59-68]()

### Response Header Configuration

The Flask application implements cache control headers to ensure real-time data delivery without browser caching interference through the `add_header()` decorator.

Sources: [appmon.py:46-56]()

## Frida Integration and Session Management

### Device Connection Handling

The `init_session()` function manages platform-specific device connections and implements error handling with troubleshooting guidance for common connection failures.

**Frida Session Initialization Flow**
```mermaid
flowchart TD
    START["init_session()"] 
    
    subgraph "Platform Detection"
        IOS_CHECK{"platform == 'ios'"}
        ANDROID_CHECK{"platform == 'android'"}
        IOSSIM_CHECK{"platform == 'iossim'"}
        MACOS_CHECK{"platform == 'macos'"}
    end
    
    subgraph "Device Acquisition"
        USB_DEVICE["frida.get_usb_device(3)"]
        REMOTE_DEVICE["frida.get_remote_device()"]
        LOCAL_DEVICE["frida.get_local_device()"]
    end
    
    subgraph "Session Creation"
        SPAWN_MODE{"spawn == 1"}
        DEVICE_SPAWN["device.spawn()"]
        DEVICE_ATTACH["device.attach()"]
        SESSION_ATTACH["session.attach()"]
    end
    
    subgraph "Error Handling"
        USB_ERROR["USB Connection Errors"]
        TROUBLESHOOT["Platform-specific Troubleshooting"]
    end
    
    START --> IOS_CHECK
    START --> ANDROID_CHECK
    START --> IOSSIM_CHECK
    START --> MACOS_CHECK
    
    IOS_CHECK --> USB_DEVICE
    ANDROID_CHECK --> USB_DEVICE
    IOSSIM_CHECK --> REMOTE_DEVICE
    MACOS_CHECK --> LOCAL_DEVICE
    
    USB_DEVICE --> SPAWN_MODE
    REMOTE_DEVICE --> SPAWN_MODE
    LOCAL_DEVICE --> SPAWN_MODE
    
    SPAWN_MODE --> DEVICE_SPAWN
    SPAWN_MODE --> DEVICE_ATTACH
    DEVICE_SPAWN --> SESSION_ATTACH
    
    USB_DEVICE --> USB_ERROR
    USB_ERROR --> TROUBLESHOOT
```

Sources: [appmon.py:294-363]()

### Application Metadata Extraction

The system includes specialized functions for extracting application identifiers and display names from target applications using platform-specific Frida scripts.

- `getDisplayName()`: Extracts CFBundleDisplayName (iOS) or package name (Android)
- `getBundleID()`: Retrieves bundle identifiers for iOS and macOS applications

Sources: [appmon.py:216-266](), [appmon.py:268-292]()

## Script Handling and Injection

### Script Merging System

The `merge_scripts()` function combines multiple JavaScript files from a directory into a single injection payload, enabling modular instrumentation script organization.

**Script Processing Pipeline**
```mermaid
graph TB
    subgraph "Input Sources"
        SINGLE_FILE["Single JS File"]
        SCRIPT_DIR["Script Directory"]
    end
    
    subgraph "Processing Functions"
        MERGE_SCRIPTS["merge_scripts()"]
        GENERATE_INJ["generate_injection()"]
    end
    
    subgraph "File Operations"
        WALK_DIR["os.walk() Directory Traversal"]
        READ_FILES["codecs.open() UTF-8 Reading"]
        WRITE_MERGED["Write to merged_script_path"]
    end
    
    subgraph "Temporary Storage"
        TEMP_DIR["tempfile.mkdtemp()"]
        MERGED_JS["merged.js"]
    end
    
    subgraph "Frida Integration"
        SCRIPT_CREATE["session.create_script()"]
        SCRIPT_LOAD["script.load()"]
    end
    
    SCRIPT_DIR --> MERGE_SCRIPTS
    SINGLE_FILE --> GENERATE_INJ
    
    MERGE_SCRIPTS --> WALK_DIR
    WALK_DIR --> READ_FILES
    READ_FILES --> WRITE_MERGED
    WRITE_MERGED --> TEMP_DIR
    TEMP_DIR --> MERGED_JS
    
    MERGE_SCRIPTS --> GENERATE_INJ
    GENERATE_INJ --> SCRIPT_CREATE
    SCRIPT_CREATE --> SCRIPT_LOAD
```

Sources: [appmon.py:143-157](), [appmon.py:204-213](), [appmon.py:41-42]()

## Data Flow and Persistence

### Message Processing System

The `on_message()` callback function handles all data transmission from injected Frida scripts, implementing timestamped logging and database persistence.

**Message Processing and Storage Flow**
```mermaid
sequenceDiagram
    participant JS as "Injected JavaScript"
    participant MSG as "on_message()"
    participant TIME as "Time Formatting"
    participant DB as "database.save_to_database()"
    participant FS as "File System"
    
    JS->>MSG: "message['payload']"
    MSG->>TIME: "time.strftime()"
    MSG->>FS: "Check/Create output_dir"
    MSG->>DB: "save_to_database(writePath, payload)"
    DB->>FS: "Write to *.db file"
    MSG->>MSG: "Print colored confirmation"
```

The system supports both database persistence and optional JSON file logging, with the database path constructed as `{output_dir}/{report_name}.db`.

Sources: [appmon.py:184-202]()

### Output Directory Management

The orchestrator creates and manages output directories dynamically, defaulting to `./app_dumps` when no custom path is specified through command line arguments.

Sources: [appmon.py:130-131](), [appmon.py:191-192]()

## Platform-Specific Handling

### Command Line Configuration

The `init_opts()` function processes command line arguments with platform-specific validation and provides comprehensive help text for supported operations.

| Parameter | Purpose | Platform Support |
|-----------|---------|------------------|
| `-a` | Application name/identifier | All platforms |
| `-p` | Platform type (ios/android/macos/iossim) | Platform selection |
| `-s` | Script path (file or directory) | All platforms |
| `--spawn` | Spawn vs. attach mode | All platforms |
| `-ls` | List running processes | All platforms |
| `-o` | Custom output directory | All platforms |
| `-r` | Custom report database name | All platforms |

Sources: [appmon.py:92-140]()

### Process Enumeration

The `list_processes()` function provides device process enumeration capabilities through `session.enumerate_processes()`, displaying PID and process name information in tabular format.

Sources: [appmon.py:174-177]()

## Error Handling and Cleanup

The orchestrator implements comprehensive error handling with platform-specific troubleshooting guidance and graceful cleanup through the `_exit_()` function, which removes temporary script files and terminates active sessions.

**Error Handling Coverage:**
- USB device connection failures
- Frida server communication issues  
- Application attachment/spawn failures
- Script compilation and injection errors
- Database write failures

Sources: [appmon.py:160-166](), [appmon.py:389-395]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [database/__init__.py](database/__init__.py)

</details>



## Purpose and Scope

The Database Layer provides persistent storage and retrieval mechanisms for AppMon's runtime API capture data. This layer abstracts SQLite database operations through the `dataset` library and handles the storage of instrumentation artifacts collected during dynamic analysis sessions.

For information about the main orchestrator that coordinates database operations, see [Main Orchestrator](#3.1). For details about the web interface that consumes database data, see [Web Interface](#3.3).

## Database Architecture

The AppMon database layer implements a simple but effective storage model using SQLite as the backend database engine. The architecture centers around a single table design optimized for rapid insertion and flexible querying of API capture data.

```mermaid
graph TB
    subgraph "Database Layer Components"
        SAVE_FUNC["save_to_database()"]
        READ_FUNC["read_from_database()"]
        STRINGIFY_FUNC["stringify()"]
    end
    
    subgraph "SQLite Database"
        DB_FILE["app_dumps/{session}.db"]
        API_TABLE["api_captures table"]
    end
    
    subgraph "Data Sources"
        FRIDA_JSON["Frida Script JSON"]
        INSTRUMENTATION["Instrumentation Data"]
    end
    
    subgraph "Data Consumers"
        WEB_API["Web API Endpoints"]
        REPORT_VIEW["Report Viewer"]
    end
    
    FRIDA_JSON --> SAVE_FUNC
    INSTRUMENTATION --> SAVE_FUNC
    SAVE_FUNC --> API_TABLE
    API_TABLE --> READ_FUNC
    READ_FUNC --> WEB_API
    READ_FUNC --> REPORT_VIEW
    
    SAVE_FUNC --> STRINGIFY_FUNC
    READ_FUNC --> STRINGIFY_FUNC
    
    API_TABLE --> DB_FILE
```

Sources: [database/__init__.py:22-40](), [database/__init__.py:53-90]()

## Database Schema

The `api_captures` table serves as the central repository for all instrumentation data collected during AppMon sessions. The schema is designed to accommodate diverse API capture scenarios across different platforms.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | INTEGER | Primary key, auto-generated |
| `time` | TEXT | Formatted timestamp of capture |
| `operation` | TEXT | Transaction type from `txnType` field |
| `artifact` | TEXT | JSON-serialized capture artifacts |
| `method` | TEXT | API method or function name |
| `module` | TEXT | Library or module name |
| `remark` | TEXT | Additional notes (typically empty) |

Sources: [database/__init__.py:32-37]()

## Data Storage Operations

### save_to_database Function

The `save_to_database()` function handles incoming JSON data from Frida instrumentation scripts and persists it to the SQLite database.

```mermaid
flowchart TD
    INPUT["JSON String Input"]
    PARSE["json.loads()"]
    CONNECT["dataset.connect()"]
    FORMAT_TIME["time.strftime()"]
    INSERT["table.insert()"]
    ERROR["Exception Handling"]
    
    INPUT --> PARSE
    PARSE --> CONNECT
    CONNECT --> FORMAT_TIME
    FORMAT_TIME --> INSERT
    PARSE --> ERROR
    INSERT --> ERROR
```

The function performs several key operations:

1. **JSON Parsing**: Converts newlines to HTML breaks and parses the JSON string [database/__init__.py:24]()
2. **Database Connection**: Establishes SQLite connection using dataset library [database/__init__.py:25]()
3. **Time Formatting**: Creates platform-specific timestamp formatting [database/__init__.py:27-31]()
4. **Data Insertion**: Maps JSON fields to database columns [database/__init__.py:32-37]()

The JSON-to-database field mapping:
- `txnType` → `operation`
- `artifact` → `artifact` (JSON serialized)
- `method` → `method`
- `lib` → `module`

Sources: [database/__init__.py:22-40]()

### read_from_database Function

The `read_from_database()` function retrieves stored API captures and formats them for consumption by the web interface.

```mermaid
flowchart TD
    DB_PATH["Database Path Input"]
    CONNECT["dataset.connect()"]
    QUERY["SELECT * FROM api_captures GROUP BY artifact"]
    PROCESS["Process Each Capture"]
    FORMAT_ARTIFACT["Format Artifact Data"]
    BUILD_RESULT["Build Result Array"]
    RETURN_JSON["Return JSON Response"]
    
    DB_PATH --> CONNECT
    CONNECT --> QUERY
    QUERY --> PROCESS
    PROCESS --> FORMAT_ARTIFACT
    FORMAT_ARTIFACT --> BUILD_RESULT
    BUILD_RESULT --> RETURN_JSON
    
    subgraph "Artifact Processing"
        PARSE_JSON["json.loads(artifact)"]
        EXTRACT_FIELDS["Extract name/value pairs"]
        HTML_ESCAPE["HTML entity escaping"]
        FORMAT_STRING["Build formatted string"]
    end
    
    FORMAT_ARTIFACT --> PARSE_JSON
    PARSE_JSON --> EXTRACT_FIELDS
    EXTRACT_FIELDS --> HTML_ESCAPE
    HTML_ESCAPE --> FORMAT_STRING
```

Key processing steps include:

1. **Database Query**: Groups results by artifact to eliminate duplicates [database/__init__.py:57]()
2. **Artifact Processing**: Parses JSON artifacts and extracts name/value pairs [database/__init__.py:64-80]()
3. **HTML Formatting**: Applies HTML escaping and formatting for web display [database/__init__.py:74-80]()
4. **Result Assembly**: Builds array structure compatible with DataTables jQuery plugin [database/__init__.py:88-90]()

Sources: [database/__init__.py:53-90]()

## Utility Functions

### stringify Function

The `stringify()` utility function provides consistent data type conversion for database operations.

```mermaid
graph LR
    INPUT["Input Data"]
    TYPE_CHECK{"Data Type?"}
    DICT_LIST["dict or list"]
    OTHER["Other Types"]
    JSON_DUMPS["json.dumps()"]
    STR_CONVERT["str()"]
    EXCEPTION["Exception Handling"]
    RETURN["Return Result"]
    
    INPUT --> TYPE_CHECK
    TYPE_CHECK --> DICT_LIST
    TYPE_CHECK --> OTHER
    DICT_LIST --> JSON_DUMPS
    OTHER --> STR_CONVERT
    STR_CONVERT --> EXCEPTION
    JSON_DUMPS --> RETURN
    EXCEPTION --> RETURN
```

The function handles three scenarios:
1. **Complex Types**: Dictionaries and lists are JSON-serialized [database/__init__.py:45]()
2. **Simple Types**: Other data types are converted to strings [database/__init__.py:48-49]()
3. **Error Handling**: Returns original data if conversion fails [database/__init__.py:51]()

Sources: [database/__init__.py:42-51]()

## Database File Management

AppMon creates session-specific database files in the `app_dumps/` directory with the naming convention `{session_name}.db`. The database connection string follows the pattern:

- **Write Operations**: `sqlite:///{db_path}` where `db_path` is the full path [database/__init__.py:25]()
- **Read Operations**: `sqlite:///./app_dumps/{db_path}.db` [database/__init__.py:56]()

The database layer automatically handles:
- Database creation on first write
- Table creation via dataset's automatic schema detection
- Connection management and cleanup

Sources: [database/__init__.py:25](), [database/__init__.py:56]()

## Data Format and Structure

### Input JSON Format

The database layer expects JSON input with the following structure:
```json
{
  "txnType": "operation_type",
  "artifact": [
    {
      "name": "parameter_name",
      "value": "parameter_value"
    }
  ],
  "method": "api_method_name",
  "lib": "library_name"
}
```

### Output JSON Format

The `read_from_database()` function returns data in DataTables-compatible format:
```json
{
  "data": [
    [
      "operation",
      "module", 
      "method",
      "formatted_artifact_html",
      "timestamp",
      "id",
      "remark"
    ]
  ]
}
```

Sources: [database/__init__.py:24](), [database/__init__.py:89-90]()

## Platform Compatibility

The database layer includes platform-specific time formatting to ensure consistent timestamp display across operating systems:

- **Windows**: Uses `%I:%M %p` format for 12-hour time display [database/__init__.py:29]()
- **Unix/Linux/macOS**: Uses `%l:%M %p` format for proper spacing [database/__init__.py:31]()

This ensures proper timestamp formatting regardless of the host platform running AppMon.

Sources: [database/__init__.py:27-31]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intruder/scripts/iOS/SSLPinning.js](intruder/scripts/iOS/SSLPinning.js)
- [templates/index.html](templates/index.html)
- [templates/monitor.html](templates/monitor.html)
- [viewreport.py](viewreport.py)

</details>



## Purpose and Scope

The Web Interface component provides a browser-based monitoring and analysis interface for AppMon's runtime security profiling capabilities. It consists of a Flask web application that serves real-time data visualization, historical analysis, and export functionality for captured API interactions and security artifacts.

For information about the database layer that stores the monitored data, see [Database Layer](#3.2). For details about the main orchestrator that coordinates monitoring sessions, see [Main Orchestrator (appmon.py)](#3.1).

## Architecture Overview

The web interface is implemented as a standalone Flask application in `viewreport.py` that operates independently from the main AppMon orchestrator. It provides a web-based front-end for viewing and analyzing data collected during monitoring sessions.

```mermaid
graph TB
    subgraph "Web Interface Components"
        FLASK["viewreport.py<br/>Flask Application"] 
        INDEX["templates/index.html<br/>App Selection Page"]
        MONITOR["templates/monitor.html<br/>Real-time Monitor"]
        API["/api/fetch<br/>REST API Endpoint"]
    end
    
    subgraph "Data Sources"
        DB_FILES["app_dumps/*.db<br/>SQLite Database Files"]
        DB_MODULE["database.py<br/>Database Operations"]
    end
    
    subgraph "Frontend Stack"
        DATATABLES["DataTables.js<br/>Table Management"]
        JQUERY["jQuery<br/>DOM Manipulation"]
        BOOTSTRAP["Bootstrap CSS<br/>UI Framework"]
    end
    
    FLASK --> INDEX
    FLASK --> MONITOR
    FLASK --> API
    API --> DB_MODULE
    DB_MODULE --> DB_FILES
    MONITOR --> DATATABLES
    MONITOR --> JQUERY
    INDEX --> BOOTSTRAP
    MONITOR --> BOOTSTRAP
```

Sources: [viewreport.py:1-79](), [templates/index.html:1-128](), [templates/monitor.html:1-442]()

## Component Overview

The web interface consists of three primary code components that work together to provide the monitoring experience:

| Component | File | Purpose | Key Functions |
|-----------|------|---------|---------------|
| Flask Application | `viewreport.py` | Main web server and routing | `landing_page()`, `monitor_page()`, `serve_json()` |
| Landing Page | `templates/index.html` | App selection interface | App discovery and navigation |
| Monitor Interface | `templates/monitor.html` | Real-time data visualization | DataTables integration, AJAX polling |
| Database Interface | `database.py` | Data retrieval operations | `read_from_database()` |

## User Interface Components

### Landing Page

The landing page (`templates/index.html`) provides app selection functionality by scanning the `app_dumps` directory for available database files:

```mermaid
flowchart TD
    USER["User Access"] --> LANDING["/route<br/>landing_page()"]
    LANDING --> SCAN["os.walk(app_dumps_dir)<br/>Scan for .db files"]
    SCAN --> APP_LIST["APP_LIST<br/>Global variable"]
    APP_LIST --> TEMPLATE["render_template('index.html')<br/>apps=APP_LIST"]
    TEMPLATE --> SELECT["Bootstrap Select<br/>selectpicker dropdown"]
    SELECT --> NEXT["Next Button<br/>btnNext click handler"]
    NEXT --> REDIRECT["window.location<br/>/monitor?app=<selected>"]
```

The app discovery logic iterates through database files in the `app_dumps` directory:

- Walks the directory structure using `os.walk(app_dumps_dir)` [viewreport.py:69-76]()
- Identifies `.db` files and extracts app names by removing the `.db` extension
- Populates the global `APP_LIST` variable for template rendering
- Uses Bootstrap Select component for enhanced dropdown functionality

Sources: [viewreport.py:63-77](), [templates/index.html:109-125]()

### Monitor Page

The monitor page (`templates/monitor.html`) implements the core monitoring interface using DataTables for real-time data display:

```mermaid
graph TB
    subgraph "Monitor Page Components"
        ROUTE["/monitor/<br/>monitor_page()"]
        HTML_TABLE["#tblResultView<br/>DataTables Instance"]
        AJAX_CONFIG["ajax configuration<br/>url: /api/fetch"]
        COLUMNS["Table Columns<br/>Operation|Module|Method|Artifact|Time|Sequence|Remark"]
    end
    
    subgraph "DataTables Features"
        SEARCH["Search Functionality<br/>caseInsensitive: true"]
        EXPORT["Export Buttons<br/>Copy|Excel|CSV|PDF"]
        REFRESH["Auto Refresh<br/>dt.ajax.reload()"]
        PAGINATION["Page Length Control<br/>15|30|50|100|-1 rows"]
    end
    
    subgraph "UI Enhancements"
        TRUNCATE["fnTruncateCells()<br/>Cell truncation"]
        SCROLL["Scroll Navigation<br/>back-to-top/bottom"]
        RESPONSIVE["Bootstrap Responsive<br/>CSS Framework"]
    end
    
    ROUTE --> HTML_TABLE
    HTML_TABLE --> AJAX_CONFIG
    HTML_TABLE --> COLUMNS
    HTML_TABLE --> SEARCH
    HTML_TABLE --> EXPORT
    HTML_TABLE --> REFRESH
    HTML_TABLE --> PAGINATION
    HTML_TABLE --> TRUNCATE
    HTML_TABLE --> SCROLL
    HTML_TABLE --> RESPONSIVE
```

The DataTables configuration includes:
- AJAX data source pointing to `/api/fetch` endpoint [templates/monitor.html:311-317]()
- Seven-column layout for comprehensive data display [templates/monitor.html:213-220]()
- Export functionality supporting multiple formats [templates/monitor.html:332-369]()
- Custom cell truncation using `fnTruncateCells()` plugin [templates/monitor.html:228-271]()

Sources: [templates/monitor.html:58-61](), [templates/monitor.html:310-402]()

### Data API

The `/api/fetch` endpoint serves JSON data to the monitoring interface through a REST API:

```mermaid
sequenceDiagram
    participant "DataTables" as DT
    participant "/api/fetch" as API
    participant "serve_json()" as HANDLER
    participant "database.py" as DB
    participant "SQLite Files" as SQL
    
    DT->>API: GET /api/fetch?id=<lastRowId>&app=<appName>
    API->>HANDLER: Route to serve_json()
    HANDLER->>HANDLER: request.args.get('id')<br/>request.args.get('app')
    HANDLER->>DB: read_from_database(db_name, index)
    DB->>SQL: Query SQLite database
    SQL->>DB: Return results
    DB->>HANDLER: JSON response
    HANDLER->>API: Return JSON
    API->>DT: JSON data for table population
```

The API endpoint implementation:
- Extracts query parameters `id` and `app` from the request [viewreport.py:52-53]()
- Delegates data retrieval to `database.read_from_database()` [viewreport.py:54]()
- Returns JSON response directly without additional processing [viewreport.py:56]()

Sources: [viewreport.py:50-56]()

## Frontend Technology Stack

The web interface leverages several frontend technologies integrated through CDN links:

| Technology | Version | Purpose | Integration Point |
|------------|---------|---------|-------------------|
| jQuery | 1.12.0 | DOM manipulation and AJAX | [templates/monitor.html:23]() |
| Bootstrap | 3.3.6 | Responsive UI framework | [templates/monitor.html:24]() |
| DataTables | 1.10.8+ | Advanced table features | [templates/monitor.html:26]() |
| Font Awesome | 4.4.0 | Icon set for UI elements | [templates/monitor.html:29]() |
| Bootstrap Select | 1.10.0 | Enhanced dropdown controls | [templates/index.html:23-24]() |

The DataTables configuration includes extensive plugin support:
- Column reordering and visibility controls [templates/monitor.html:324]()
- Export plugins for multiple formats [templates/monitor.html:31-33]()
- Responsive design with scroll controls [templates/monitor.html:325-326]()

Sources: [templates/monitor.html:20-34](), [templates/index.html:18-25]()

## Real-time Data Flow

The monitoring interface implements a data flow pattern that supports both manual refresh and potential auto-refresh capabilities:

```mermaid
flowchart TD
    subgraph "Client-Side Data Flow"
        LOAD["Page Load<br/>$(document).ready()"]
        INIT_DT["DataTables Initialization<br/>$('#tblResultView').DataTable()"]
        LAST_ROW["get_LastRowId()<br/>Find maximum row ID"]
        AJAX_CALL["AJAX Request<br/>d.id = get_LastRowId()"]
    end
    
    subgraph "Server-Side Processing"
        API_RECV["API Receives Request<br/>/api/fetch"]
        DB_QUERY["Database Query<br/>read_from_database()"]
        JSON_RESP["JSON Response<br/>Return data"]
    end
    
    subgraph "UI Updates"
        TABLE_UPDATE["Table Population<br/>DataTables processes JSON"]
        TRUNCATE_CELLS["Cell Truncation<br/>fnTruncateCells([30,30,30,30,30,30,30])"]
        UI_ENHANCE["UI Enhancements<br/>Search, export, pagination"]
    end
    
    LOAD --> INIT_DT
    INIT_DT --> LAST_ROW
    LAST_ROW --> AJAX_CALL
    AJAX_CALL --> API_RECV
    API_RECV --> DB_QUERY
    DB_QUERY --> JSON_RESP
    JSON_RESP --> TABLE_UPDATE
    TABLE_UPDATE --> TRUNCATE_CELLS
    TRUNCATE_CELLS --> UI_ENHANCE
```

Key functions in the data flow:
- `get_LastRowId()` determines the highest sequence number for incremental updates [templates/monitor.html:273-282]()
- AJAX configuration passes both the last row ID and app name as parameters [templates/monitor.html:313-316]()
- Manual refresh triggered through button click calls `dt.ajax.reload()` [templates/monitor.html:365-367]()

Sources: [templates/monitor.html:302-402]()

## Export and Analysis Features

The interface provides comprehensive data export capabilities through DataTables button extensions:

```mermaid
graph LR
    subgraph "Export Options"
        COPY["Copy Button<br/>copyHtml5<br/>fa-files-o"]
        EXCEL["Excel Export<br/>excelHtml5<br/>fa-file-excel-o"]
        CSV["CSV Export<br/>csvHtml5<br/>fa-file-text-o"]
        PDF["PDF Export<br/>pdfHtml5<br/>fa-file-pdf-o"]
    end
    
    subgraph "Table Controls"
        LENGTH["Page Length<br/>pageLength<br/>fa-bars"]
        COLVIS["Column Visibility<br/>colvis<br/>fa-eye-slash"]
        REFRESH["Manual Refresh<br/>dt.ajax.reload()"]
    end
    
    subgraph "Search Features"
        GLOBAL["Global Search<br/>caseInsensitive: true"]
        SMART["Smart Search<br/>smart: true"]
        COLUMN["Column Filtering<br/>(commented out)"]
    end
    
    COPY --> TABLE_DATA["Table Data"]
    EXCEL --> TABLE_DATA
    CSV --> TABLE_DATA
    PDF --> TABLE_DATA
    LENGTH --> TABLE_DISPLAY["Table Display"]
    COLVIS --> TABLE_DISPLAY
    REFRESH --> TABLE_DATA
    GLOBAL --> TABLE_DISPLAY
    SMART --> TABLE_DISPLAY
```

Export button configurations:
- Each export button uses Font Awesome icons for visual identification [templates/monitor.html:334-356]()
- Column visibility control includes `colvisRestore` for resetting column display [templates/monitor.html:361]()
- Search functionality supports case-insensitive and smart matching [templates/monitor.html:318-321]()

Additional UI enhancements include:
- Cell truncation with hover tooltips showing full content [templates/monitor.html:374]()
- Scroll-to-top and scroll-to-bottom navigation controls [templates/monitor.html:405-439]()
- Responsive table layout with fixed positioning [templates/monitor.html:137-142]()

Sources: [templates/monitor.html:332-374](), [templates/monitor.html:405-439]()

---

# Page: Application Preparation

# Application Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apk_builder/apk_builder.py](apk_builder/apk_builder.py)
- [apk_builder/appmon.keystore](apk_builder/appmon.keystore)
- [apk_builder/getlibs.sh](apk_builder/getlibs.sh)
- [ipa_installer/ipa_installer.py](ipa_installer/ipa_installer.py)

</details>



Application Preparation encompasses the tools and processes required to modify target mobile applications for dynamic analysis with AppMon. This involves injecting instrumentation libraries, modifying application binaries, and handling code signing to create inspectable versions of iOS and Android applications that can be monitored at runtime.

For information about the actual runtime monitoring and instrumentation capabilities, see [Dynamic Analysis Tools](#5). For platform-specific monitoring scripts that get executed after preparation, see [Monitoring Scripts](#6).

## Overview

AppMon's application preparation workflow transforms original mobile applications into instrumented versions that can be analyzed using Frida-based dynamic instrumentation. The preparation process differs significantly between iOS and Android platforms due to their distinct packaging formats, code signing requirements, and runtime architectures.

```mermaid
flowchart TB
    subgraph input["Input Applications"]
        OriginalIPA["Original IPA Files"]
        OriginalAPK["Original APK Files"]
    end
    
    subgraph preparation["Preparation Tools"]
        IPAInstaller["ipa_installer.py<br/>iOS Preparation"]
        APKBuilder["apk_builder.py<br/>Android Preparation"]
    end
    
    subgraph artifacts["Preparation Artifacts"]
        ModifiedIPA["Modified IPA<br/>+ FridaGadget.dylib<br/>+ Re-signed"]
        ModifiedAPK["Modified APK<br/>+ Frida Libraries<br/>+ Smali Patches"]
    end
    
    subgraph deployment["Deployment"]
        IOSDevice["iOS Device<br/>ios-deploy"]
        AndroidDevice["Android Device<br/>ADB Install"]
    end
    
    OriginalIPA --> IPAInstaller
    OriginalAPK --> APKBuilder
    
    IPAInstaller --> ModifiedIPA
    APKBuilder --> ModifiedAPK
    
    ModifiedIPA --> IOSDevice
    ModifiedAPK --> AndroidDevice
```

**Sources:** [ipa_installer/ipa_installer.py:1-225](), [apk_builder/apk_builder.py:1-222]()

## Core Preparation Components

The application preparation system consists of two main components that handle platform-specific modification workflows:

| Component | File | Purpose | Output |
|-----------|------|---------|--------|
| IPA Installer | `ipa_installer/ipa_installer.py` | iOS application modification and deployment | Re-signed IPA with FridaGadget.dylib |
| APK Builder | `apk_builder/apk_builder.py` | Android application modification and signing | Modified APK with Frida libraries |

## iOS Application Preparation Workflow

The iOS preparation process involves binary injection, code signing, and device deployment through the `ipa_installer.py` tool:

```mermaid
flowchart TD
    subgraph input["Input Processing"]
        IPAFile["IPA File Input"]
        MobileProvision["embedded.mobileprovision<br/>getMobileProvisionFile()"]
        DevIdentity["Developer Identity<br/>getDeveloperId()"]
        DeviceUUID["Device UUID<br/>getDeviceUUID()"]
    end
    
    subgraph extraction["IPA Extraction"]
        WorkDir["/tmp/appmon_ipa/<br/>work directory"]
        UnzipIPA["unzip IPA → Payload/"]
        FindExecutable["getMachOExecutable()<br/>locate main binary"]
    end
    
    subgraph injection["Library Injection"]
        FridaGadget["FridaGadget.dylib<br/>copy to app bundle"]
        OptoolInject["optool install<br/>inject load command"]
        RemoveCodeSig["remove _CodeSignature/"]
    end
    
    subgraph signing["Code Signing"]
        SignDylib["codesign FridaGadget.dylib"]
        SignApp["codesign app bundle"]
        NodeAppleSign["node-applesign<br/>ipa-resign.js"]
    end
    
    subgraph deployment["Device Deployment"]
        IOSDeploy["ios-deploy install"]
        LaunchScript["generate launch script"]
        StartApp["launch instrumented app"]
    end
    
    IPAFile --> WorkDir
    MobileProvision --> NodeAppleSign
    DevIdentity --> NodeAppleSign
    DeviceUUID --> IOSDeploy
    
    WorkDir --> UnzipIPA
    UnzipIPA --> FindExecutable
    
    FindExecutable --> FridaGadget
    FridaGadget --> OptoolInject
    OptoolInject --> RemoveCodeSig
    
    RemoveCodeSig --> SignDylib
    SignDylib --> SignApp
    SignApp --> NodeAppleSign
    
    NodeAppleSign --> IOSDeploy
    IOSDeploy --> LaunchScript
    LaunchScript --> StartApp
```

### Key iOS Preparation Functions

The iOS preparation workflow is implemented through several key functions in `ipa_installer.py`:

- `getMachOExecutable()` - Locates the main executable binary within the app bundle using `Info.plist` parsing or file type detection
- `getDeveloperId()` - Retrieves iPhone Developer identity hash for code signing
- `getMobileProvisionFile()` - Searches for and selects appropriate provisioning profiles
- `getDeviceUUID()` - Detects connected iOS device and retrieves UUID

**Sources:** [ipa_installer/ipa_installer.py:83-102](), [ipa_installer/ipa_installer.py:55-62](), [ipa_installer/ipa_installer.py:64-81](), [ipa_installer/ipa_installer.py:103-118]()

### iOS Binary Modification Process

The core iOS modification process involves precise binary manipulation:

1. **Extraction**: IPA files are unzipped to access the `Payload/` directory containing the `.app` bundle
2. **Library Injection**: `FridaGadget.dylib` is copied into the app bundle and a load command is injected using `optool`
3. **Code Signature Removal**: The existing `_CodeSignature/` directory is removed to allow re-signing
4. **Re-signing**: Both the Frida library and the entire app bundle are code-signed with developer certificates

**Sources:** [ipa_installer/ipa_installer.py:162-196]()

## Android Application Preparation Workflow

The Android preparation process involves APK decompilation, Smali bytecode modification, library injection, and APK reconstruction:

```mermaid
flowchart TD
    subgraph input["APK Analysis"]
        APKFile["APK File Input"]
        AAPTDump["aapt dump badging<br/>extract package info"]
        FindActivity["launchable-activity<br/>get main activity"]
    end
    
    subgraph decompilation["APK Decompilation"]
        ApktoolDecode["apktool decode<br/>extract APK contents"]
        SmaliPath["smali/<pkg>/<activity>.smali<br/>target bytecode file"]
        ManifestCheck["AndroidManifest.xml<br/>permission check"]
    end
    
    subgraph modification["Bytecode Modification"]
        SmaliPatch["inject System.loadLibrary<br/>frida-gadget call"]
        DirectMethods["SMALI_DIRECT_METHODS<br/>static constructor"]
        PrologueInject["SMALI_PROLOGUE<br/>method prologue"]
        AddInternet["add INTERNET permission"]
    end
    
    subgraph libraries["Library Injection"]
        FridaLibs["unzip lib.zip<br/>Frida native libraries"]
        LibDir["lib/ directory<br/>architecture-specific"]
        GetLibsScript["getlibs.sh<br/>download script"]
    end
    
    subgraph rebuild["APK Rebuild"]
        ApktoolBuild["apktool build<br/>recompile APK"]
        ZipAlign["zipalign -v -p 4<br/>optimize APK"]
        APKSigner["apksigner sign<br/>appmon.keystore"]
        Verification["signature verification"]
    end
    
    APKFile --> AAPTDump
    AAPTDump --> FindActivity
    FindActivity --> ApktoolDecode
    
    ApktoolDecode --> SmaliPath
    ApktoolDecode --> ManifestCheck
    
    SmaliPath --> SmaliPatch
    ManifestCheck --> AddInternet
    SmaliPatch --> DirectMethods
    SmaliPatch --> PrologueInject
    
    GetLibsScript --> FridaLibs
    FridaLibs --> LibDir
    
    DirectMethods --> ApktoolBuild
    PrologueInject --> ApktoolBuild
    AddInternet --> ApktoolBuild
    LibDir --> ApktoolBuild
    
    ApktoolBuild --> ZipAlign
    ZipAlign --> APKSigner
    APKSigner --> Verification
```

### Android Smali Bytecode Injection

The Android preparation process modifies Smali bytecode to load the Frida gadget library. Two injection strategies are used:

1. **Static Constructor Injection**: Creates a new `<clinit>()` method if none exists
2. **Prologue Injection**: Adds library loading code to existing method prologues

The injection targets are determined by analyzing the decompiled Smali structure:

**Sources:** [apk_builder/apk_builder.py:53-71](), [apk_builder/apk_builder.py:127-161]()

### Android Library Management

Frida native libraries are managed through the `getlibs.sh` script and `lib.zip` archive:

- **Library Download**: `getlibs.sh` retrieves the latest Frida gadget libraries for multiple Android architectures
- **Architecture Support**: Libraries are organized for `arm64`, `arm64-v8a`, `armeabi`, `armeabi-v7a`, `x86`, and `x86_64`
- **Library Injection**: Native libraries are extracted into the APK's `lib/` directory during build

**Sources:** [apk_builder/getlibs.sh:1-27](), [apk_builder/apk_builder.py:167-173]()

## Code Signing and Certificates

Both platforms require code signing to deploy modified applications:

### iOS Code Signing
- Uses developer certificates and provisioning profiles
- Requires `iPhone Developer` identity for device deployment
- Handled through `codesign` and `node-applesign` tools

### Android Code Signing
- Uses `appmon.keystore` for APK signing
- Keystore password: `appmon`
- Verification through `apksigner` tool with v1 and v2 scheme support

**Sources:** [ipa_installer/ipa_installer.py:179-186](), [apk_builder/apk_builder.py:196-208]()

## Output Artifacts

Application preparation generates several artifacts for deployment and analysis:

| Platform | Artifact | Location | Purpose |
|----------|----------|----------|---------|
| iOS | Modified IPA | `apps/<name>-injected-resigned.ipa` | Instrumented application |
| iOS | Launch Script | `apps/<name>/launch_<name>.sh` | Device deployment script |
| iOS | Extracted App | `apps/<name>/Payload/<name>.app` | Unpacked application bundle |
| Android | Modified APK | `<name>-appmon.apk` | Instrumented application |

The preparation process ensures that applications are ready for dynamic analysis with appropriate instrumentation libraries and valid code signatures for their target platforms.

**Sources:** [ipa_installer/ipa_installer.py:192-219](), [apk_builder/apk_builder.py:210-218]()

---

# Page: iOS App Preparation

# iOS App Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ipa_installer/build.sh](ipa_installer/build.sh)
- [ipa_installer/ipa_installer.py](ipa_installer/ipa_installer.py)
- [ipa_installer/release/FridaGadget.dylib](ipa_installer/release/FridaGadget.dylib)

</details>



This document covers the iOS application preparation system within AppMon, which transforms standard IPA files into instrumented versions capable of dynamic analysis. The preparation process involves injecting the Frida gadget, handling code signing, and installing the modified application on target iOS devices.

For information about Android app preparation, see [Android App Preparation](#4.2). For details about the dynamic analysis tools that work with prepared iOS apps, see [Intruder System](#5.1) and [iOS Monitoring Scripts](#6.1).

## Purpose and Scope

The iOS app preparation system enables AppMon to analyze iOS applications on non-jailbroken devices by creating modified IPA files that include the Frida instrumentation framework. This process handles the complex requirements of iOS code signing, provisioning profiles, and dynamic library injection without requiring device jailbreaking.

## Architecture Overview

The iOS preparation system consists of a main Python script that orchestrates multiple external tools to modify, re-sign, and deploy iOS applications.

```mermaid
graph TB
    subgraph "Input"
        IPA["Original IPA File"]
        MOBILEPROV["Mobile Provision File"]
        IDENTITY["Developer Identity"]
    end
    
    subgraph "ipa_installer.py Main Process"
        EXTRACT["extract_ipa()"]
        INJECT["inject_frida_gadget()"]
        RESIGN["resign_ipa()"]
        INSTALL["install_to_device()"]
    end
    
    subgraph "External Tools"
        OPTOOL["optool binary"]
        NODEAPPLESIGN["node-applesign"]
        IOSDEPLOY["ios-deploy"]
        FRIDAGADGET["FridaGadget.dylib"]
    end
    
    subgraph "Output"
        MODIFIEDIPA["Modified IPA"]
        INSTALLEDAPP["Installed App on Device"]
        LAUNCHER["Launch Script"]
    end
    
    IPA --> EXTRACT
    MOBILEPROV --> RESIGN
    IDENTITY --> RESIGN
    
    EXTRACT --> INJECT
    INJECT --> RESIGN
    RESIGN --> INSTALL
    
    OPTOOL --> INJECT
    NODEAPPLESIGN --> RESIGN
    IOSDEPLOY --> INSTALL
    FRIDAGADGET --> INJECT
    
    INSTALL --> MODIFIEDIPA
    INSTALL --> INSTALLEDAPP
    INSTALL --> LAUNCHER
```

Sources: [ipa_installer/ipa_installer.py:1-225]()

## Dependencies and Build Process

The iOS preparation system requires several external tools and libraries that are automatically installed through the build process.

### Build Dependencies

| Tool | Purpose | Installation Method |
|------|---------|-------------------|
| `FridaGadget.dylib` | Dynamic instrumentation library | Downloaded from Frida releases |
| `node-applesign` | IPA re-signing tool | Git clone + npm install |
| `ios-deploy` | iOS app deployment tool | npm global install |
| `optool` | Mach-O binary modification | Git clone + Xcode build |
| `ideviceinstaller` | iOS device management | Homebrew install |

```mermaid
graph LR
    subgraph "build.sh Process"
        START["Build Start"]
        FRIDA["Download FridaGadget.dylib"]
        NODEAPP["Setup node-applesign"]
        DEPLOY["Install ios-deploy"]
        OPTOOL["Build optool"]
        IDEVICE["Install ideviceinstaller"]
    end
    
    START --> FRIDA
    FRIDA --> NODEAPP
    NODEAPP --> DEPLOY
    DEPLOY --> OPTOOL
    OPTOOL --> IDEVICE
```

Sources: [ipa_installer/build.sh:1-17]()

## Core Workflow Components

### Command Line Interface

The `ipa_installer.py` script accepts several command-line arguments to customize the preparation process:

- `-ipa`: Absolute path to the source IPA file
- `-mobileprovision`: Path to embedded.mobileprovision file (optional)
- `-identity`: Developer identity hash for code signing (optional)
- `-uuid`: Target device UUID (optional)

Sources: [ipa_installer/ipa_installer.py:33-42]()

### Device Detection and UUID Resolution

The system automatically detects connected iOS devices using the `getDeviceUUID()` function, which leverages `ideviceinfo` and `ios-deploy` tools to identify USB-connected devices.

```mermaid
graph TD
    subgraph "Device Detection Process"
        START["getDeviceUUID()"]
        DETECT["ideviceinfo -s"]
        EXTRACT["Extract UniqueDeviceID"]
        VERIFY["ios-deploy -i uuid -c"]
        SUCCESS["Return UUID"]
        ERROR["deviceError()"]
    end
    
    START --> DETECT
    DETECT --> EXTRACT
    EXTRACT --> VERIFY
    VERIFY --> SUCCESS
    VERIFY --> ERROR
```

Sources: [ipa_installer/ipa_installer.py:103-118]()

### Mobile Provisioning Profile Resolution

The `getMobileProvisionFile()` function automatically locates mobile provisioning profiles from the Xcode DerivedData directory or prompts for manual input when multiple profiles are available.

Sources: [ipa_installer/ipa_installer.py:64-81]()

## IPA Modification Process

### File Structure Manipulation

The preparation process creates a temporary working directory structure for IPA modification:

```mermaid
graph TB
    subgraph "Working Directory Structure"
        WORKDIR["/tmp/appmon_ipa/"]
        UNZIP["unzip_filename/"]
        PAYLOAD["Payload/"]
        APP["app_name.app/"]
        EXECUTABLE["CFBundleExecutable"]
        CODESIGN["_CodeSignature/"]
        GADGET["FridaGadget.dylib"]
    end
    
    WORKDIR --> UNZIP
    UNZIP --> PAYLOAD
    PAYLOAD --> APP
    APP --> EXECUTABLE
    APP --> CODESIGN
    APP --> GADGET
```

Sources: [ipa_installer/ipa_installer.py:141-172]()

### Frida Gadget Injection

The core modification process involves several steps:

1. **IPA Extraction**: The original IPA is unzipped to access the Payload directory
2. **Code Signature Removal**: The `_CodeSignature` directory is removed to allow modification
3. **Gadget Injection**: `FridaGadget.dylib` is copied into the app bundle
4. **Mach-O Modification**: `optool` injects a load command for the Frida gadget
5. **Re-signing**: Both the gadget and app bundle are code-signed

```mermaid
sequenceDiagram
    participant Script as "ipa_installer.py"
    participant FileSystem as "File System"
    participant OptTool as "optool"
    participant CodeSign as "codesign"
    
    Script->>FileSystem: Extract IPA to temp directory
    Script->>FileSystem: Remove _CodeSignature directory
    Script->>FileSystem: Copy FridaGadget.dylib to app bundle
    Script->>OptTool: Install load command for gadget
    OptTool->>FileSystem: Modify Mach-O executable
    Script->>CodeSign: Sign FridaGadget.dylib
    Script->>CodeSign: Sign app bundle
    Script->>FileSystem: Create modified IPA
```

Sources: [ipa_installer/ipa_installer.py:162-184]()

### Mach-O Executable Detection

The `getMachOExecutable()` function locates the main executable within the app bundle using two methods:

1. **Plist Method**: Reads `CFBundleExecutable` from `Info.plist`
2. **File Analysis**: Uses the `file` command to identify Mach-O binaries

Sources: [ipa_installer/ipa_installer.py:83-102]()

## Code Signing and Re-signing Process

The re-signing process uses `node-applesign` to apply proper code signatures and provisioning profiles to the modified IPA:

### Developer Identity Resolution

The `getDeveloperId()` function identifies available "iPhone Developer" certificates from the system keychain or prompts for manual input.

Sources: [ipa_installer/ipa_installer.py:55-62]()

### Re-signing Command

The final re-signing step uses specific parameters to ensure compatibility:

```
node ipa-resign.js --without-watchapp --identity [dev_identity] --mobileprovision [provision_path] [ipa_file]
```

Sources: [ipa_installer/ipa_installer.py:186]()

## Installation and Deployment

### Device Installation

The modified IPA is installed using `ios-deploy` with specific flags for USB-only deployment:

```
sudo ios-deploy -v --no-wifi -i [uuid] -b [app_path]
```

Sources: [ipa_installer/ipa_installer.py:195]()

### Launch Script Generation

The system automatically generates a shell script for future app launches without reinstallation:

```mermaid
graph LR
    subgraph "Launch Script Generation"
        GENERATE["Generate launch_[app].sh"]
        TEMPLATE["Shell script template"]
        WRITE["Write to extracted app directory"]
        INSTRUCTIONS["Display usage instructions"]
    end
    
    GENERATE --> TEMPLATE
    TEMPLATE --> WRITE
    WRITE --> INSTRUCTIONS
```

Sources: [ipa_installer/ipa_installer.py:205-218]()

## File Paths and Naming Conventions

The system uses a consistent naming convention for generated files:

| File Type | Pattern | Example |
|-----------|---------|---------|
| Working directory | `/tmp/appmon_ipa/` | `/tmp/appmon_ipa/` |
| Injected IPA | `[name]-injected.ipa` | `MyApp-injected.ipa` |
| Re-signed IPA | `[name]-injected-resigned.ipa` | `MyApp-injected-resigned.ipa` |
| Launch script | `launch_[name].sh` | `launch_MyApp.sh` |
| Final location | `apps/[resigned-name].ipa` | `apps/MyApp-injected-resigned.ipa` |

Sources: [ipa_installer/ipa_installer.py:142-153]()

## Error Handling and Validation

The system includes error handling for common failure scenarios:

- **Device Connection**: `deviceError()` function handles USB connection issues
- **File Validation**: Checks for required files and directories
- **Code Signing**: Validates developer identities and provisioning profiles

Sources: [ipa_installer/ipa_installer.py:51-53](), [ipa_installer/ipa_installer.py:114-116]()

---

# Page: Android App Preparation

# Android App Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apk_builder/apk_builder.py](apk_builder/apk_builder.py)
- [apk_builder/appmon.keystore](apk_builder/appmon.keystore)
- [apk_builder/getlibs.sh](apk_builder/getlibs.sh)

</details>



This document covers the Android application preparation system within AppMon, which modifies APK files to enable runtime instrumentation and monitoring. The preparation process involves Smali bytecode injection, native library packaging, and APK rebuilding to create instrumentation-ready Android applications.

For iOS application preparation, see [iOS App Preparation](#4.1). For information about the dynamic analysis tools that work with prepared applications, see [Dynamic Analysis Tools](#5).

## Overview

The Android app preparation system transforms regular APK files into instrumentation-ready applications by injecting the Frida gadget and modifying the application's bytecode. This enables AppMon to perform runtime monitoring and security analysis on non-rooted Android devices.

```mermaid
flowchart TD
    subgraph "Input"
        ORIG_APK["Original APK File"]
    end
    
    subgraph "APK Analysis"
        AAPT_DUMP["aapt dump badging/permissions"]
        PKG_INFO["Package Information Extraction"]
        LAUNCH_ACT["Launchable Activity Detection"]
    end
    
    subgraph "APK Modification"
        APKTOOL_DEC["apktool decode"]
        MANIFEST_MOD["AndroidManifest.xml Modification"]
        SMALI_INJ["Smali Bytecode Injection"]
        LIB_INJ["Native Library Injection"]
    end
    
    subgraph "APK Rebuilding"
        APKTOOL_BUILD["apktool build"]
        ZIPALIGN["zipalign alignment"]
        APKSIGNER["apksigner signing"]
    end
    
    subgraph "Output"
        INST_APK["Instrumented APK"]
    end
    
    ORIG_APK --> AAPT_DUMP
    AAPT_DUMP --> PKG_INFO
    PKG_INFO --> LAUNCH_ACT
    LAUNCH_ACT --> APKTOOL_DEC
    APKTOOL_DEC --> MANIFEST_MOD
    MANIFEST_MOD --> SMALI_INJ
    SMALI_INJ --> LIB_INJ
    LIB_INJ --> APKTOOL_BUILD
    APKTOOL_BUILD --> ZIPALIGN
    ZIPALIGN --> APKSIGNER
    APKSIGNER --> INST_APK
```

**Sources:** [apk_builder/apk_builder.py:87-221]()

## Core Components

### APK Builder Script

The `apk_builder.py` script serves as the main orchestrator for the Android app preparation process. It handles the complete workflow from APK analysis to instrumented APK generation.

| Component | Function | Key Operations |
|-----------|----------|----------------|
| `apk_builder.py` | Main preparation script | APK decoding, bytecode injection, rebuilding |
| `getlibs.sh` | Library downloader | Frida gadget acquisition for all architectures |
| `appmon.keystore` | Signing keystore | APK signing with appmon credentials |

The script accepts the APK path as a command-line argument and processes it through several stages:

```mermaid
graph LR
    subgraph "apk_builder.py"
        ARG_PARSE["ArgumentParser<br/>--apk parameter"]
        FILE_CHECK["os.path.isfile()<br/>APK existence check"]
        WORK_DIR_PREP["WORK_DIR preparation<br/>/tmp/appmon_apk"]
        
        subgraph "Analysis Phase"
            AAPT_BADGING["aapt dump badging"]
            AAPT_PERMS["aapt dump permissions"]
            PKG_EXTRACT["package_name extraction"]
            LAUNCH_EXTRACT["launchable_activity extraction"]
        end
        
        subgraph "Modification Phase"
            APKTOOL_DECODE["apktool --quiet decode"]
            MANIFEST_CHECK["INTERNET permission check"]
            SMALI_PATCH["Smali bytecode patching"]
            LIB_INJECT["Native library injection"]
        end
        
        subgraph "Build Phase"
            APKTOOL_BUILD["apktool build"]
            ZIPALIGN_EXEC["zipalign -v -p 4"]
            APKSIGNER_EXEC["apksigner sign"]
        end
    end
    
    ARG_PARSE --> FILE_CHECK
    FILE_CHECK --> WORK_DIR_PREP
    WORK_DIR_PREP --> AAPT_BADGING
    AAPT_BADGING --> AAPT_PERMS
    AAPT_PERMS --> PKG_EXTRACT
    PKG_EXTRACT --> LAUNCH_EXTRACT
    LAUNCH_EXTRACT --> APKTOOL_DECODE
    APKTOOL_DECODE --> MANIFEST_CHECK
    MANIFEST_CHECK --> SMALI_PATCH
    SMALI_PATCH --> LIB_INJECT
    LIB_INJECT --> APKTOOL_BUILD
    APKTOOL_BUILD --> ZIPALIGN_EXEC
    ZIPALIGN_EXEC --> APKSIGNER_EXEC
```

**Sources:** [apk_builder/apk_builder.py:24-51](), [apk_builder/apk_builder.py:87-108]()

## Smali Bytecode Injection

The preparation process modifies the application's launchable activity by injecting Smali bytecode to load the Frida gadget library. The system identifies the main activity and injects the library loading code into the appropriate location.

### Injection Strategies

The script uses two different injection strategies depending on the existing bytecode structure:

**Direct Methods Constructor Injection:**
```smali
.method static constructor <clinit>()V
    .locals 1
    .prologue
    const-string v0, "frida-gadget"
    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    return-void
.end method
```

**Prologue Injection:**
```smali
const-string v0, "frida-gadget"
invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
```

The injection logic analyzes the Smali file structure to determine the appropriate insertion point:

```mermaid
flowchart TD
    subgraph "Smali Analysis"
        READ_SMALI["codecs.open(launchable_activity_path)"]
        FIND_DIRECT["Search for '# direct methods'"]
        FIND_VIRTUAL["Search for '# virtual methods'"]
        FIND_CONSTRUCTOR["Search for '<clinit>()V'"]
        FIND_PROLOGUE["Search for '.prologue'"]
    end
    
    subgraph "Injection Decision"
        HAS_CONSTRUCTOR{"Constructor exists?"}
        HAS_PROLOGUE{"Prologue exists?"}
    end
    
    subgraph "Code Generation"
        DIRECT_METHOD["SMALI_DIRECT_METHODS injection"]
        PROLOGUE_CODE["SMALI_PROLOGUE injection"]
    end
    
    READ_SMALI --> FIND_DIRECT
    FIND_DIRECT --> FIND_VIRTUAL
    FIND_VIRTUAL --> FIND_CONSTRUCTOR
    FIND_CONSTRUCTOR --> HAS_CONSTRUCTOR
    HAS_CONSTRUCTOR -->|Yes| FIND_PROLOGUE
    HAS_CONSTRUCTOR -->|No| DIRECT_METHOD
    FIND_PROLOGUE --> HAS_PROLOGUE
    HAS_PROLOGUE -->|Yes| PROLOGUE_CODE
    HAS_PROLOGUE -->|No| DIRECT_METHOD
```

**Sources:** [apk_builder/apk_builder.py:53-71](), [apk_builder/apk_builder.py:123-165]()

## Native Library Management

### Library Download Process

The `getlibs.sh` script automatically downloads Frida gadget libraries for all supported Android architectures from the official Frida releases:

| Architecture | Directory | Library Name |
|--------------|-----------|--------------|
| ARM64 | `arm64/` | `libfrida-gadget.so` |
| ARM64-v8a | `arm64-v8a/` | `libfrida-gadget.so` |
| ARMv7 | `armeabi-v7a/` | `libfrida-gadget.so` |
| ARMv6 | `armeabi/` | `libfrida-gadget.so` |
| x86 | `x86/` | `libfrida-gadget.so` |
| x86_64 | `x86_64/` | `libfrida-gadget.so` |

The script creates a `lib.zip` archive containing all architecture-specific libraries:

```mermaid
graph TD
    subgraph "getlibs.sh Workflow"
        API_CALL["GitHub API call<br/>frida/frida/releases/latest"]
        DOWNLOAD["wget frida-gadget libraries<br/>All architectures"]
        EXTRACT["unxz extraction<br/>XZ compressed files"]
        
        subgraph "Architecture Organization"
            CREATE_DIRS["mkdir arch directories"]
            COPY_LIBS["cp libraries to directories"]
            RENAME_LIBS["mv to libfrida-gadget.so"]
        end
        
        CLEANUP["Remove source files<br/>rm *.so list.txt"]
        ZIP_CREATE["zip -r ../lib.zip *"]
    end
    
    API_CALL --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> CREATE_DIRS
    CREATE_DIRS --> COPY_LIBS
    COPY_LIBS --> RENAME_LIBS
    RENAME_LIBS --> CLEANUP
    CLEANUP --> ZIP_CREATE
```

**Sources:** [apk_builder/getlibs.sh:1-27]()

### Library Injection

During APK modification, the script extracts the pre-packaged libraries and injects them into the APK's `lib/` directory structure:

```mermaid
graph LR
    subgraph "Library Injection Process"
        LIB_DIR_CHECK["lib_dir existence check<br/>os.path.join(WORK_DIR, package_name, 'lib')"]
        CREATE_LIB_DIR["os.makedirs(lib_dir)<br/>if not exists"]
        UNZIP_LIBS["subprocess.check_output<br/>unzip LIB_FILE_PATH"]
    end
    
    LIB_DIR_CHECK --> CREATE_LIB_DIR
    CREATE_LIB_DIR --> UNZIP_LIBS
```

**Sources:** [apk_builder/apk_builder.py:167-172]()

## APK Rebuilding and Signing

### Build Process

After modification, the APK undergoes a complete rebuild process using Android build tools:

1. **APK Building**: Uses `apktool build` to reconstruct the APK from modified components
2. **Alignment**: Applies `zipalign` for optimal memory alignment  
3. **Signing**: Signs with `apksigner` using the AppMon keystore
4. **Verification**: Validates both alignment and signature

```mermaid
sequenceDiagram
    participant Script as "apk_builder.py"
    participant ApkTool as "apktool"
    participant ZipAlign as "zipalign"
    participant ApkSigner as "apksigner"
    
    Script->>ApkTool: build package_dir
    ApkTool-->>Script: new_apk_path
    
    Script->>ZipAlign: -v -p 4 alignment
    ZipAlign-->>Script: aligned_apk_path
    
    Script->>ZipAlign: -v -c 4 verify
    ZipAlign-->>Script: alignment verification
    
    Script->>ApkSigner: sign --ks appmon.keystore
    ApkSigner-->>Script: signed_apk_path
    
    Script->>ApkSigner: verify signature
    ApkSigner-->>Script: signature verification
```

**Sources:** [apk_builder/apk_builder.py:174-213]()

### Keystore Management

The system uses a pre-generated keystore (`appmon.keystore`) for signing modified APKs. The keystore contains:

- **Alias**: `appmon`
- **Password**: `appmon`  
- **Validity**: 45 years (until 2045)
- **Organization**: AppMon APK Builder

The signing process ensures that modified APKs can be installed on devices while maintaining the necessary permissions for instrumentation.

**Sources:** [apk_builder/appmon.keystore:1-33](), [apk_builder/apk_builder.py:196-208]()

## Permissions and Manifest Modification

The preparation process automatically adds the `INTERNET` permission to applications that don't already have it, ensuring that the Frida gadget can communicate with the AppMon server:

```mermaid
flowchart TD
    CHECK_PERMS["aapt dump permissions<br/>Check INTERNET permission"]
    HAS_INTERNET{"Has INTERNET<br/>permission?"}
    READ_MANIFEST["codecs.open(manifest_file_path)<br/>Read AndroidManifest.xml"]
    INSERT_PERMISSION["Insert uses-permission<br/>android.permission.INTERNET"]
    WRITE_MANIFEST["codecs.open(manifest_file_path, 'w')<br/>Write modified manifest"]
    
    CHECK_PERMS --> HAS_INTERNET
    HAS_INTERNET -->|No| READ_MANIFEST
    HAS_INTERNET -->|Yes| READ_MANIFEST
    READ_MANIFEST --> INSERT_PERMISSION
    INSERT_PERMISSION --> WRITE_MANIFEST
```

**Sources:** [apk_builder/apk_builder.py:110-121]()

## Dependencies and Requirements

The Android app preparation system requires several external tools and dependencies:

| Tool | Purpose | Usage |
|------|---------|-------|
| `aapt` | Android Asset Packaging Tool | APK analysis and metadata extraction |
| `apktool` | APK reverse engineering tool | APK decoding and building |
| `zipalign` | APK optimization tool | Memory alignment optimization |
| `apksigner` | APK signing tool | Digital signature application |
| `unzip` | Archive extraction | Native library extraction |
| `wget` | File downloader | Frida gadget acquisition |

The system creates all modified APKs in the `/tmp/appmon_apk` working directory and outputs the final instrumented APK to the current working directory with the suffix `-appmon.apk`.

**Sources:** [apk_builder/apk_builder.py:72-73](), [apk_builder/apk_builder.py:94-98](), [apk_builder/getlibs.sh:4-6]()

---

# Page: Dynamic Analysis Tools

# Dynamic Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intruder/appintruder.py](intruder/appintruder.py)
- [intruder/scripts/iOS/installCACert.js](intruder/scripts/iOS/installCACert.js)
- [tracer/android_tracer.py](tracer/android_tracer.py)

</details>



Dynamic Analysis Tools form the core runtime instrumentation capabilities of the AppMon framework, providing real-time monitoring and security analysis of mobile applications during execution. These tools leverage the Frida dynamic instrumentation framework to inject JavaScript agents into running processes, enabling comprehensive API hooking, data interception, and behavioral analysis without requiring source code access or application recompilation.

The dynamic analysis capabilities are primarily implemented through two specialized tools: the Intruder system for advanced instrumentation and security bypass techniques, and the Android Tracer for automated method discovery and tracing. For information about platform-specific monitoring scripts that work with these tools, see [Monitoring Scripts](#6). For details about preparing applications for dynamic analysis, see [Application Preparation](#4).

## Architecture Overview

The dynamic analysis tools operate as standalone command-line utilities that integrate with the broader AppMon ecosystem through shared instrumentation techniques and data collection patterns. They serve as the primary interface between security analysts and target applications during runtime analysis.

### Dynamic Analysis Tool Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI_INTRUDER["appintruder.py<br/>Main Entry Point"]
        CLI_TRACER["android_tracer.py<br/>Tracer Entry Point"]
    end
    
    subgraph "Core Components"
        OPTS_PARSER["init_opts()<br/>Argument Processing"]
        SESSION_MGR["init_session()<br/>Device & Session Management"]
        SCRIPT_MERGER["merge_scripts()<br/>JavaScript Aggregation"]
        INJECTION_GEN["generate_injection()<br/>Payload Generation"]
    end
    
    subgraph "Frida Integration Layer"
        DEVICE_CONN["frida.get_usb_device()<br/>frida.get_local_device()"]
        PROCESS_ENUM["session.enumerate_processes()"]
        SCRIPT_CREATION["session.create_script()"]
        MESSAGE_HANDLER["on_message()<br/>Data Processing"]
    end
    
    subgraph "Target Platform Interface"
        IOS_TARGET["iOS Applications<br/>Objective-C Runtime"]
        ANDROID_TARGET["Android Applications<br/>Java/Dalvik Runtime"]
        MACOS_TARGET["macOS Applications<br/>Native Runtime"]
    end
    
    subgraph "Script Repository"
        JS_SCRIPTS["JavaScript Agents<br/>Platform-specific Hooks"]
        MERGED_TEMP["/tmp/merged.js<br/>Combined Script"]
    end
    
    %% CLI connections
    CLI_INTRUDER --> OPTS_PARSER
    CLI_TRACER --> OPTS_PARSER
    
    %% Core component flow
    OPTS_PARSER --> SESSION_MGR
    SESSION_MGR --> DEVICE_CONN
    SCRIPT_MERGER --> INJECTION_GEN
    INJECTION_GEN --> SCRIPT_CREATION
    
    %% Frida layer
    DEVICE_CONN --> PROCESS_ENUM
    SCRIPT_CREATION --> MESSAGE_HANDLER
    
    %% Target connections
    SCRIPT_CREATION --> IOS_TARGET
    SCRIPT_CREATION --> ANDROID_TARGET
    SCRIPT_CREATION --> MACOS_TARGET
    
    %% Script handling
    JS_SCRIPTS --> SCRIPT_MERGER
    SCRIPT_MERGER --> MERGED_TEMP
    MERGED_TEMP --> INJECTION_GEN
```

**Sources:** [intruder/appintruder.py:93-127](), [intruder/appintruder.py:184-240](), [tracer/android_tracer.py:33-49]()

## Data Flow During Runtime Analysis

The dynamic analysis process follows a structured workflow from target selection through data collection and reporting. The tools coordinate between the host system, target device, and injected JavaScript agents to provide comprehensive runtime visibility.

### Runtime Analysis Data Flow

```mermaid
flowchart TD
    subgraph "Target Selection"
        APP_DISCOVERY["list_processes()<br/>Process Enumeration"]
        TARGET_SELECT["Application Selection<br/>PID or Bundle ID"]
    end
    
    subgraph "Session Initialization"
        DEVICE_ATTACH["device.attach()<br/>Process Attachment"]
        SPAWN_HANDLING["device.spawn()<br/>Process Spawning"]
        BUNDLE_RESOLUTION["getBundleID()<br/>Identifier Resolution"]
    end
    
    subgraph "Script Preparation"
        SCRIPT_MERGE["merge_scripts()<br/>Combine JS Files"]
        INJECTION_BUILD["generate_injection()<br/>Create Payload"]
        TEMP_STORAGE["/tmp/merged.js<br/>Temporary Script"]
    end
    
    subgraph "Runtime Instrumentation"
        SCRIPT_INJECT["session.create_script()<br/>Agent Injection"]
        HOOK_INSTALLATION["JavaScript Agent Execution<br/>API Hook Installation"]
        PROCESS_RESUME["device.resume()<br/>Process Continuation"]
    end
    
    subgraph "Data Collection"
        API_INTERCEPT["API Call Interception<br/>Method Arguments & Returns"]
        MESSAGE_SEND["send() Calls<br/>JSON Payload Transmission"]
        MESSAGE_RECEIVE["on_message()<br/>Host-side Processing"]
    end
    
    subgraph "Analysis Output"
        CONSOLE_OUTPUT["Terminal Display<br/>Real-time Logging"]
        TRACE_GENERATION["Method Trace Files<br/>__handlers__ Directory"]
        STATUS_TRACKING["Progress Indicators<br/>Completion Signals"]
    end
    
    %% Flow connections
    APP_DISCOVERY --> TARGET_SELECT
    TARGET_SELECT --> DEVICE_ATTACH
    TARGET_SELECT --> SPAWN_HANDLING
    SPAWN_HANDLING --> BUNDLE_RESOLUTION
    
    DEVICE_ATTACH --> SCRIPT_MERGE
    BUNDLE_RESOLUTION --> SCRIPT_MERGE
    SCRIPT_MERGE --> TEMP_STORAGE
    TEMP_STORAGE --> INJECTION_BUILD
    INJECTION_BUILD --> SCRIPT_INJECT
    
    SCRIPT_INJECT --> HOOK_INSTALLATION
    HOOK_INSTALLATION --> PROCESS_RESUME
    PROCESS_RESUME --> API_INTERCEPT
    
    API_INTERCEPT --> MESSAGE_SEND
    MESSAGE_SEND --> MESSAGE_RECEIVE
    MESSAGE_RECEIVE --> CONSOLE_OUTPUT
    MESSAGE_RECEIVE --> TRACE_GENERATION
    MESSAGE_RECEIVE --> STATUS_TRACKING
```

**Sources:** [intruder/appintruder.py:61-64](), [intruder/appintruder.py:242-263](), [tracer/android_tracer.py:158-171]()

## Intruder System

The Intruder system (`appintruder.py`) serves as AppMon's primary dynamic instrumentation engine, providing comprehensive runtime analysis capabilities across iOS, Android, and macOS platforms. It functions as a command-line utility that coordinates Frida-based script injection with flexible script management and cross-platform session handling.

### Core Components

| Component | Function | Key Methods |
|-----------|----------|-------------|
| Argument Parser | Command-line interface management | `init_opts()` |
| Session Manager | Device connection and process attachment | `init_session()`, `getBundleID()` |
| Script Engine | JavaScript payload preparation and injection | `merge_scripts()`, `generate_injection()` |
| Message Handler | Runtime data processing and display | `on_message()` |

### Platform Support Matrix

The Intruder system provides differentiated capabilities based on target platform characteristics:

| Platform | Connection Method | Process Identification | Spawning Support |
|----------|------------------|----------------------|------------------|
| iOS | `frida.get_usb_device()` | Bundle ID resolution | Yes |
| Android | `frida.get_usb_device()` | Package name | Yes |
| macOS | `frida.get_local_device()` | Process name/Bundle ID | Yes |

### Session Lifecycle Management

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant INTRUDER as "appintruder.py"
    participant FRIDA as "Frida Framework"
    participant TARGET as "Target Process"
    
    CLI->>INTRUDER: "Launch with arguments"
    INTRUDER->>INTRUDER: "init_opts()<br/>Parse arguments"
    INTRUDER->>FRIDA: "get_usb_device() or<br/>get_local_device()"
    FRIDA-->>INTRUDER: "Device handle"
    
    alt Spawn Mode
        INTRUDER->>FRIDA: "device.spawn([bundle_id])"
        FRIDA-->>INTRUDER: "Process PID"
        INTRUDER->>FRIDA: "device.attach(pid)"
    else Attach Mode
        INTRUDER->>FRIDA: "device.attach(app_name)"
    end
    
    FRIDA-->>INTRUDER: "Session object"
    INTRUDER->>INTRUDER: "merge_scripts()<br/>generate_injection()"
    INTRUDER->>FRIDA: "session.create_script(payload)"
    FRIDA-->>INTRUDER: "Script object"
    INTRUDER->>FRIDA: "script.load()"
    
    opt Spawn Mode
        INTRUDER->>FRIDA: "device.resume(pid)"
    end
    
    loop Runtime Analysis
        TARGET->>FRIDA: "Hooked API calls"
        FRIDA->>INTRUDER: "on_message() callbacks"
        INTRUDER->>CLI: "Display results"
    end
    
    CLI->>INTRUDER: "SIGINT (Ctrl+C)"
    INTRUDER->>FRIDA: "script.unload()<br/>session.detach()"
    INTRUDER->>INTRUDER: "_exit_()<br/>Cleanup"
```

**Sources:** [intruder/appintruder.py:184-240](), [intruder/appintruder.py:242-263](), [intruder/appintruder.py:40-48]()

## Android Tracer

The Android Tracer (`android_tracer.py`) provides specialized capabilities for automated Java class discovery and method instrumentation on Android applications. It operates in two phases: discovery and tracing, enabling analysts to identify and monitor specific method calls within the Android runtime environment.

### Discovery Phase Architecture

The tracer implements wildcard-based search functionality to locate classes and methods within the Android application's loaded class space:

| Search Type | Trigger Condition | JavaScript Template |
|-------------|-------------------|-------------------|
| Class Enumeration | Method name empty or not provided | `Java.enumerateLoadedClassesSync()` |
| Method Discovery | Both class and method patterns provided | `Java.enumerateLoadedClasses()` with method introspection |

### Method Tracing Implementation

```mermaid
graph TB
    subgraph "Search Phase"
        PATTERN_INPUT["Class/Method Patterns<br/>Wildcard Support"]
        SEARCH_SCRIPT["build_search_script()<br/>JavaScript Generation"]
        CLASS_ENUM["Java.enumerateLoadedClasses()<br/>Runtime Discovery"]
    end
    
    subgraph "Discovery Processing"
        WILDCARD_MATCH["wildcard_search()<br/>Pattern Matching"]
        METHOD_INTROSPECT["handle.class.getMethods()<br/>Reflection Analysis"]
        OVERLOAD_COUNT["overloads.length<br/>Variant Enumeration"]
    end
    
    subgraph "Candidate Collection"
        CANDIDATE_STORE["classCandidates[]<br/>Result Storage"]
        PAYLOAD_FORMAT["JSON Payload<br/>className, methodName, overloads"]
        MESSAGE_SEND["send() to Host<br/>Discovery Results"]
    end
    
    subgraph "Trace Generation"
        OVERLOAD_ENUM["enumerate_overloads()<br/>Hook Generation"]
        TRACE_TEMPLATE["Instrumentation Template<br/>Argument Type Detection"]
        HANDLER_OUTPUT["__handlers__/<script>.js<br/>Persistent Scripts"]
    end
    
    subgraph "Runtime Tracing"
        HOOK_INSTALL["Method Hook Installation<br/>Overload-specific"]
        ARG_ANALYSIS["getType() Function<br/>Parameter Inspection"]
        TRACE_OUTPUT["Method Call Logging<br/>Caller Context"]
    end
    
    %% Flow connections
    PATTERN_INPUT --> SEARCH_SCRIPT
    SEARCH_SCRIPT --> CLASS_ENUM
    CLASS_ENUM --> WILDCARD_MATCH
    WILDCARD_MATCH --> METHOD_INTROSPECT
    METHOD_INTROSPECT --> OVERLOAD_COUNT
    
    OVERLOAD_COUNT --> CANDIDATE_STORE
    CANDIDATE_STORE --> PAYLOAD_FORMAT
    PAYLOAD_FORMAT --> MESSAGE_SEND
    
    MESSAGE_SEND --> OVERLOAD_ENUM
    OVERLOAD_ENUM --> TRACE_TEMPLATE
    TRACE_TEMPLATE --> HANDLER_OUTPUT
    
    HANDLER_OUTPUT --> HOOK_INSTALL
    HOOK_INSTALL --> ARG_ANALYSIS
    ARG_ANALYSIS --> TRACE_OUTPUT
```

**Sources:** [tracer/android_tracer.py:73-156](), [tracer/android_tracer.py:173-208](), [tracer/android_tracer.py:210-295]()

### Argument Type Detection System

The Android Tracer implements sophisticated argument type detection to provide meaningful trace output. The `getType()` function handles multiple Java type categories:

| Type Category | Detection Method | Output Format |
|---------------|------------------|---------------|
| Java Objects | `arg.getClass().toString()` | Fully qualified class name |
| Primitive Strings | `typeof arg === "string"` | "String" |
| Numbers | `typeof arg === "number"` | "Number" |
| Booleans | `typeof arg === "boolean"` | "Boolean" |
| Arrays | `arg.length` property | "Array" |
| Generic Objects | `typeof arg === "object"` | "Object" |

**Sources:** [tracer/android_tracer.py:220-288]()

## Integration with AppMon Core

The dynamic analysis tools integrate with the broader AppMon framework through standardized data formats and shared instrumentation patterns. While they operate as standalone utilities, they follow the same architectural principles used by the main AppMon orchestrator for consistency and interoperability.

### Message Protocol Compatibility

Both tools implement compatible message handling that aligns with AppMon's data collection patterns:

```mermaid
graph LR
    subgraph "JavaScript Agents"
        SEND_CALLS["send() Function Calls<br/>JSON Payloads"]
        STATUS_MSGS["Status Messages<br/>start/end Indicators"]
    end
    
    subgraph "Python Message Handlers"
        ON_MESSAGE["on_message() Function<br/>Type Classification"]
        PAYLOAD_PARSE["json.loads()<br/>Data Extraction"]
        CONSOLE_OUT["Terminal Output<br/>Formatted Display"]
    end
    
    subgraph "Data Structures"
        TRACE_FORMAT["Method Trace Format<br/>className, methodName, caller"]
        STATUS_FORMAT["Status Format<br/>type, status, payload"]
        ERROR_FORMAT["Error Format<br/>stack, message, type"]
    end
    
    SEND_CALLS --> ON_MESSAGE
    STATUS_MSGS --> ON_MESSAGE
    ON_MESSAGE --> PAYLOAD_PARSE
    PAYLOAD_PARSE --> TRACE_FORMAT
    PAYLOAD_PARSE --> STATUS_FORMAT
    PAYLOAD_PARSE --> ERROR_FORMAT
    TRACE_FORMAT --> CONSOLE_OUT
    STATUS_FORMAT --> CONSOLE_OUT
    ERROR_FORMAT --> CONSOLE_OUT
```

**Sources:** [intruder/appintruder.py:50-59](), [tracer/android_tracer.py:60-71](), [intruder/scripts/iOS/installCACert.js:29-38]()

---

# Page: Intruder System

# Intruder System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intruder/appintruder.py](intruder/appintruder.py)
- [intruder/scripts/Android/RootDetection.js](intruder/scripts/Android/RootDetection.js)
- [intruder/scripts/iOS/installCACert.js](intruder/scripts/iOS/installCACert.js)
- [intruder/scripts/iOS/touchID.js](intruder/scripts/iOS/touchID.js)

</details>



The Intruder System provides advanced dynamic instrumentation capabilities for runtime security analysis and bypass techniques. It serves as AppMon's primary engine for injecting custom JavaScript code into target applications across iOS, Android, and macOS platforms using the Frida framework.

For automated method tracing and class discovery specifically on Android, see [Android Tracer](#5.2). For platform-specific monitoring scripts, see [Monitoring Scripts](#6).

## Architecture Overview

The Intruder System operates as a standalone command-line tool that orchestrates Frida-based instrumentation through JavaScript injection and process management.

### Core Components

```mermaid
graph TB
    CLI["appintruder.py<br/>Command Line Interface"] --> ArgParser["init_opts()<br/>Argument Processing"]
    CLI --> SessionMgr["init_session()<br/>Session Management"]
    
    ArgParser --> PlatformDetect["Platform Detection<br/>ios|android|macos"]
    SessionMgr --> FridaDevice["frida.get_usb_device()<br/>frida.get_local_device()"]
    
    FridaDevice --> ProcessMgmt["Process Management<br/>spawn|attach"]
    ProcessMgmt --> ScriptInject["Script Injection<br/>generate_injection()"]
    
    ScriptInject --> ScriptMerger["merge_scripts()<br/>JavaScript Aggregation"]
    ScriptInject --> SingleScript["Single Script<br/>Direct Injection"]
    
    ScriptMerger --> MergedJS["/tmp/merged.js<br/>Temporary Script File"]
    SingleScript --> CustomJS["Custom JavaScript<br/>User-provided Script"]
    
    MergedJS --> FridaScript["session.create_script()<br/>Frida Script Object"]
    CustomJS --> FridaScript
    
    FridaScript --> MessageHandler["on_message()<br/>Runtime Communication"]
    MessageHandler --> ConsoleOutput["Terminal Output<br/>Timestamped Logs"]
```

Sources: [intruder/appintruder.py:1-275]()

### Session Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> ArgParsing : "init_opts()"
    ArgParsing --> DeviceConnection : "init_session()"
    
    DeviceConnection --> ListApps : "list_apps == 1"
    DeviceConnection --> ProcessAttach : "spawn == 0"
    DeviceConnection --> ProcessSpawn : "spawn == 1"
    
    ListApps --> [*] : "list_processes()"
    
    ProcessAttach --> SessionCreated : "device.attach(app_name)"
    ProcessSpawn --> BundleIDLookup : "getBundleID()"
    BundleIDLookup --> SpawnProcess : "device.spawn([bundleID])"
    SpawnProcess --> SessionCreated : "device.attach(pid)"
    
    SessionCreated --> ScriptGeneration : "generate_injection()"
    ScriptGeneration --> ScriptLoad : "script.load()"
    ScriptLoad --> ProcessResume : "device.resume(pid)" 
    ScriptLoad --> ActiveMonitoring : "spawn == 0"
    ProcessResume --> ActiveMonitoring
    
    ActiveMonitoring --> Detached : "on_detached()"
    ActiveMonitoring --> SignalExit : "SIGINT"
    
    Detached --> [*]
    SignalExit --> Cleanup : "_exit_()"
    Cleanup --> [*]
```

Sources: [intruder/appintruder.py:184-240](), [intruder/appintruder.py:242-275]()

## Command Line Interface

The `appintruder.py` tool provides a comprehensive CLI for targeting applications across different platforms.

### Primary Arguments

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `-a` | Process identifier | `"Twitter"` (iOS), `"com.twitter.android"` (Android), `"Twitter"` (macOS) |
| `-p` | Platform type | `"ios"`, `"android"`, `"mac"` |
| `-s` | Script path | `"/path/to/script.js"` or `"/path/to/scripts/directory"` |
| `--spawn` | Process mode | `1` (spawn new), `0` (attach existing) |
| `-ls` | List applications | `1` (list running processes), `0` (normal operation) |

### Platform-Specific Process Handling

```mermaid
graph TB
    InitSession["init_session()"] --> PlatformCheck{"Platform Type"}
    
    PlatformCheck -->|"ios/android"| USBDevice["frida.get_usb_device()"]
    PlatformCheck -->|"macos"| LocalDevice["frida.get_local_device()"]
    
    USBDevice --> SpawnCheck{"spawn == 1"}
    LocalDevice --> SpawnCheck
    
    SpawnCheck -->|"Yes + Android"| AndroidSpawn["device.spawn([app_name])"]
    SpawnCheck -->|"Yes + iOS/macOS"| BundleSpawn["getBundleID() -> device.spawn([bundleID])"]
    SpawnCheck -->|"No"| DirectAttach["device.attach(app_name)"]
    
    AndroidSpawn --> AttachPID["device.attach(pid)"]
    BundleSpawn --> AttachPID
    DirectAttach --> SessionReady["session.on('detached', on_detached)"]
    AttachPID --> SessionReady
```

Sources: [intruder/appintruder.py:184-240](), [intruder/appintruder.py:158-182]()

## Script Injection Mechanism

The Intruder System supports both single script files and directory-based script merging for complex instrumentation scenarios.

### Script Processing Pipeline

```mermaid
graph TB
    ScriptPath["script_path argument"] --> PathType{"Path Type"}
    
    PathType -->|"File"| SingleFile["os.path.isfile()"]
    PathType -->|"Directory"| MultiFile["os.path.isdir()"]
    
    SingleFile --> ReadFile["codecs.open(script_path, 'r', 'utf-8')"]
    MultiFile --> MergeScripts["merge_scripts(path)"]
    
    MergeScripts --> WalkDirectory["os.walk(path)"]
    WalkDirectory --> FilterJS["file.endswith('.js')"]
    FilterJS --> ConcatenateScripts["script_source += source"]
    ConcatenateScripts --> WriteMerged["codecs.open('/tmp/merged.js', 'w', 'utf-8')"]
    
    ReadFile --> GenerateInjection["generate_injection()"]
    WriteMerged --> GenerateInjection
    
    GenerateInjection --> FridaScript["session.create_script(injection_source)"]
    FridaScript --> ScriptLoad["script.load()"]
    ScriptLoad --> MessageBinding["script.on('message', on_message)"]
```

Sources: [intruder/appintruder.py:66-91](), [intruder/appintruder.py:250-259]()

### Script Merging Format

The `merge_scripts()` function creates consolidated JavaScript files with clear source identification:

```javascript
/* ____iOS/touchID.js____ */

[original script content]

/* ____Android/RootDetection.js____ */

[original script content]
```

Sources: [intruder/appintruder.py:66-80]()

## Platform Support and Device Management

### iOS Platform Handling

```mermaid
graph TB
    IOSDevice["frida.get_usb_device()"] --> GadgetCheck{"app_name == 'Gadget'"}
    
    GadgetCheck -->|"Yes"| GetDisplayName["getDisplayName()<br/>CFBundleDisplayName lookup"]
    GadgetCheck -->|"No"| DirectName["Use provided app_name"]
    
    GetDisplayName --> BundleScript["NSBundle.mainBundle().infoDictionary()"]
    BundleScript --> ExtractName["CFBundleDisplayName key extraction"]
    ExtractName --> UpdateName["app_name = displayName"]
    
    DirectName --> BundleIDLookup["getBundleID() for spawn"]
    UpdateName --> BundleIDLookup
    
    BundleIDLookup --> BundleIDScript["NSBundle.mainBundle().bundleIdentifier()"]
    BundleIDScript --> SpawnBundle["device.spawn([bundleID])"]
```

Sources: [intruder/appintruder.py:129-156](), [intruder/appintruder.py:158-182]()

### Android Platform Handling

Android process management relies on package names and direct spawning without bundle ID resolution.

```mermaid
graph TB
    AndroidDevice["frida.get_usb_device()"] --> SpawnMode{"spawn == 1"}
    
    SpawnMode -->|"Yes"| DirectSpawn["device.spawn([app_name])"]
    SpawnMode -->|"No"| AttachMode["device.attach(app_name)"]
    
    DirectSpawn --> AttachPID["device.attach(pid)"]
    AttachMode --> SessionActive["Active Session"]
    AttachPID --> SessionActive
    
    SessionActive --> ErrorHandling["Exception Handling"]
    ErrorHandling --> TroubleshootingHints["USB Debugging<br/>frida-server<br/>adb daemon"]
```

Sources: [intruder/appintruder.py:212-215](), [intruder/appintruder.py:193-198]()

## Security Bypass Capabilities

The Intruder System includes pre-built JavaScript modules for common security mechanism bypasses.

### Touch ID Bypass (iOS)

```mermaid
graph TB
    TouchIDScript["touchID.js"] --> APIResolver["new ApiResolver('objc')"]
    APIResolver --> EnumerateMatches["enumerateMatches()<br/>LAContext evaluatePolicy"]
    
    EnumerateMatches --> InterceptorAttach["Interceptor.attach(address)"]
    InterceptorAttach --> BlockCapture["new ObjC.Block(args[4])"]
    
    BlockCapture --> PendingBlocks["pendingBlocks.push(block)"]
    PendingBlocks --> ReplaceImplementation["block.implementation override"]
    
    ReplaceImplementation --> ForceSuccess["success = true"]
    ForceSuccess --> CallOriginal["appCallback(success, error)"]
    CallOriginal --> CleanupBlock["pendingBlocks.splice()"]
```

Sources: [intruder/scripts/iOS/touchID.js:1-54]()

### Root Detection Bypass (Android)

```mermaid
graph TB
    RootScript["RootDetection.js"] --> JavaPerform["Java.perform()"]
    JavaPerform --> FileClass["Java.use('java.io.File')"]
    JavaPerform --> RuntimeClass["Java.use('java.lang.Runtime')"]
    
    FileClass --> ExistsOverride["File.exists.implementation"]
    ExistsOverride --> BlacklistCheck["rooted_blacklist.indexOf()"]
    BlacklistCheck --> ReturnFalse["return false for root paths"]
    
    RuntimeClass --> ExecOverride["Runtime.exec.implementation"]
    ExecOverride --> SuCheck["command === 'su'"]
    SuCheck --> ReturnNull["return null for su command"]
```

Sources: [intruder/scripts/Android/RootDetection.js:1-51]()

### CA Certificate Installation (iOS)

```mermaid
graph TB
    CertScript["installCACert.js"] --> MCClasses["ObjC.classes.MCProfileServicer<br/>ObjC.classes.MCInstaller"]
    MCClasses --> CertData["PEM Certificate Data"]
    
    CertData --> NSString["NSString.stringWithString_(data)"]
    NSString --> DataEncoding["dataUsingEncoding_(NSUTF8StringEncoding)"]
    
    DataEncoding --> SharedInstaller["MCInstaller.sharedInstaller()"]
    SharedInstaller --> InstallProfile["installProfileData_options_interactionClient_outError_()"]
    
    InstallProfile --> ProgressStart["send(JSON.stringify({status: 'start'}))"]
    InstallProfile --> ProgressEnd["send(JSON.stringify({status: 'end'}))"]
```

Sources: [intruder/scripts/iOS/installCACert.js:1-39]()

## Message Handling and Communication

### Runtime Communication Protocol

```mermaid
graph TB
    JSScript["JavaScript Script"] --> SendMessage["send() function"]
    SendMessage --> FridaCore["Frida Core Transport"]
    
    FridaCore --> MessageHandler["on_message(message, data)"]
    MessageHandler --> MessageType{"message['type']"}
    
    MessageType -->|"'send'"| PayloadParse["json.loads(message['payload'])"]
    MessageType -->|"'error'"| ErrorStack["message['stack']"]
    
    PayloadParse --> StatusCheck["payload.get('status')"]
    StatusCheck -->|"'end'"| EndMessage["Done! Press Ctrl+C to continue..."]
    StatusCheck -->|"other"| RegularOutput["current_time + payload"]
    
    ErrorStack --> ErrorOutput["current_time + stack trace"]
    
    EndMessage --> ConsoleGreen["colored() green output"]
    RegularOutput --> ConsoleDefault["standard console output"]
    ErrorOutput --> ConsoleError["error console output"]
```

Sources: [intruder/appintruder.py:50-59]()

## Process Management and Cleanup

### Signal Handling and Exit Procedures

```mermaid
graph TB
    SignalInt["SIGINT (Ctrl+C)"] --> SignalHandler["signal_handler()"]
    SignalHandler --> ExitFunction["_exit_()"]
    
    ExitFunction --> ScriptUnload["script.unload()"]
    ScriptUnload --> SessionDetach["session.detach()"]
    SessionDetach --> FileCleanup["os.remove('/tmp/merged.js')"]
    
    FileCleanup --> SysExit["sys.exit(0)"]
    
    DetachedEvent["Process Detached"] --> OnDetached["on_detached()"]
    OnDetached --> WarningMessage["Process terminated warning"]
```

Sources: [intruder/appintruder.py:40-48](), [intruder/appintruder.py:265-275](), [intruder/appintruder.py:37-38]()

---

# Page: Android Tracer

# Android Tracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tracer/android_tracer.py](tracer/android_tracer.py)

</details>



The Android Tracer is a dynamic analysis tool that provides automated Java class discovery, method tracing, and argument inspection for Android applications. It leverages Frida's JavaScript injection capabilities to enumerate loaded classes, discover methods matching specified patterns, and instrument them for real-time execution monitoring.

For information about broader dynamic analysis capabilities, see [Intruder System](#5.1). For Android-specific monitoring scripts, see [Android Monitoring Scripts](#6.2).

## Overview

The Android Tracer operates as a standalone command-line tool that connects to running Android applications via Frida. It performs two-phase analysis: first discovering target classes and methods through pattern matching, then generating and injecting custom instrumentation code to trace method execution with full argument type detection.

**Key capabilities:**
- Wildcard-based class and method discovery
- Automatic method overload enumeration  
- Dynamic argument type inspection
- Real-time method execution tracing
- JavaScript instrumentation code generation

Sources: [tracer/android_tracer.py:1-325]()

## Architecture

The Android Tracer follows a discovery-then-trace workflow where class enumeration leads to targeted method instrumentation.

### Component Structure

```mermaid
graph TB
    CLI["Command Line Interface"] --> ArgParser["ArgumentParser"]
    ArgParser --> SearchGen["build_search_script()"]
    ArgParser --> AppTarget["Target Application"]
    
    SearchGen --> FridaScript["Frida JavaScript Injection"]
    FridaScript --> ClassEnum["Java.enumerateLoadedClasses()"]
    ClassEnum --> WildcardMatch["wildcard_search()"]
    
    WildcardMatch --> MessageHandler["on_message()"]
    MessageHandler --> CandidateList["classCandidates[]"]
    
    CandidateList --> OverloadEnum["enumerate_overloads()"]
    OverloadEnum --> TraceGen["build_trace_script()"]
    TraceGen --> TracerInject["Method Instrumentation"]
    
    TracerInject --> TypeDetect["getType() / checkType()"]
    TypeDetect --> TraceOutput["Method Execution Tracing"]
    
    TraceGen --> JSExport["generate_tracer_js()"]
    JSExport --> HandlersDir["__handlers__/ directory"]
```

Sources: [tracer/android_tracer.py:33-325]()

### Data Flow Architecture

```mermaid
flowchart TD
    Input["Command Line Arguments"] --> ClassPattern["Class Name Pattern"]
    Input --> MethodPattern["Method Name Pattern"] 
    Input --> AppName["Application Name"]
    
    ClassPattern --> SearchScript["JavaScript Search Script"]
    MethodPattern --> SearchScript
    
    SearchScript --> FridaSession["frida.get_usb_device().attach()"]
    FridaSession --> ClassDiscovery["Class Enumeration Phase"]
    
    ClassDiscovery --> FoundClasses["Matching Classes"]
    FoundClasses --> MethodInspection["Method Reflection"]
    MethodInspection --> OverloadCount["Overload Detection"]
    
    OverloadCount --> CandidateStorage["classCandidates List"]
    CandidateStorage --> TraceScriptGen["Trace Script Generation"]
    
    TraceScriptGen --> MethodHooks["Method Implementation Hooks"]
    MethodHooks --> ArgInspection["Argument Type Detection"]
    ArgInspection --> RuntimeTrace["Real-time Method Tracing"]
    
    RuntimeTrace --> ConsoleOutput["Colored Terminal Output"]
    TraceScriptGen --> FileOutput["Generated .js Files"]
```

Sources: [tracer/android_tracer.py:158-171](), [tracer/android_tracer.py:210-295]()

## Core Components

### Command Line Interface

The tracer accepts three primary arguments for targeting specific Android application elements:

| Argument | Purpose | Example |
|----------|---------|---------|
| `-a` | Target application process name | `com.twitter.android` |
| `-c` | Class name pattern with wildcards | `OpenSSL*SHA*` |
| `-m` | Method name pattern with wildcards | `*digest*` |

The tool enforces a minimum 3-character class name requirement to prevent overly broad searches.

Sources: [tracer/android_tracer.py:33-58]()

### Class Discovery Engine

The `build_search_script()` function generates JavaScript code for two distinct discovery modes:

**Class-only Discovery:**
```javascript
Java.enumerateLoadedClassesSync()
```
Enumerates all loaded classes and applies wildcard matching against the class pattern.

**Method Discovery:**
```javascript
Java.enumerateLoadedClasses({
  onMatch: function(name) {
    var handle = Java.use(name);
    var currentMethods = handle.class.getMethods();
  }
})
```
Discovers methods within matching classes using Java reflection.

The `wildcard_search()` function implements pattern matching by splitting on asterisks and checking substring presence in order.

Sources: [tracer/android_tracer.py:73-156]()

### Message Handling System

The `on_message()` function processes two message types from injected JavaScript:

**Class Enumeration Messages (`classEnum`):**
- Store discovered classes in `classCandidates` array
- Include class name, method name, overload count, and argument count
- Generate colored terminal output for discovered matches

**Method Trace Messages (`methodTrace`):**
- Display method execution with caller information  
- Show method signatures with argument types
- Highlight class definitions and overload indices

Sources: [tracer/android_tracer.py:60-71]()

### Overload Management

The `enumerate_overloads()` function generates individual hook implementations for each method overload:

```javascript
c_%(overloadIndx)s.%(methodName)s.overloads[i].implementation = function(a1, a2, ...) {
  var argTypes = getType(a1, a2, a3, ...);
  // Method tracing logic
  return this.%(methodName)s.overloads[i].apply(this, arguments);
}
```

Each overload receives a unique implementation that:
- Captures argument types using `getType()` helper
- Sends trace data via Frida messaging
- Preserves original method behavior through `apply()`

Sources: [tracer/android_tracer.py:173-208]()

### Type Detection System

The tracer implements comprehensive argument type detection through two helper functions:

**`checkType()` Function:**
- Detects Java object types via `getClass().toString()`
- Handles JavaScript primitives (string, number, boolean)
- Identifies arrays and generic objects
- Returns standardized type names

**`getType()` Function:**
- Processes up to 15 method arguments
- Builds type array for method signature reconstruction
- Supports variable argument count methods

Sources: [tracer/android_tracer.py:221-288]()

## Execution Workflow

### Discovery Phase

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Tracer as "android_tracer.py"
    participant Frida as "Frida Session"
    participant App as "Target Android App"
    
    CLI->>Tracer: "Execute with -a app -c class -m method"
    Tracer->>Tracer: "build_search_script(className, method)"
    Tracer->>Frida: "device.attach(appName)"
    Frida->>App: "Inject JavaScript search script"
    
    App->>App: "Java.enumerateLoadedClasses()"
    App->>App: "wildcard_search() pattern matching"
    App->>Frida: "Send classEnum messages"
    Frida->>Tracer: "on_message() callbacks"
    Tracer->>Tracer: "Populate classCandidates[]"
```

### Instrumentation Phase

```mermaid
sequenceDiagram
    participant Tracer as "android_tracer.py"  
    participant Generator as "build_trace_script()"
    participant Frida as "Frida Session"
    participant Methods as "Hooked Methods"
    
    Tracer->>Generator: "build_trace_script(classCandidates)"
    Generator->>Generator: "enumerate_overloads() for each candidate"
    Generator->>Frida: "Inject generated trace script"
    
    Frida->>Methods: "Hook method.overloads[i].implementation"
    Methods->>Methods: "Method execution occurs"
    Methods->>Frida: "Send methodTrace messages"
    Frida->>Tracer: "Display traced method calls"
```

Sources: [tracer/android_tracer.py:311-325]()

## Usage Examples

### Basic Class Discovery
```bash
python android_tracer.py -a com.example.app -c "*Crypto*"
```
Discovers all classes containing "Crypto" in their name within the target application.

### Method Tracing
```bash
python android_tracer.py -a com.example.app -c "javax.crypto.*" -m "*encrypt*"
```
Traces all methods containing "encrypt" within javax.crypto classes.

### Comprehensive Analysis
```bash
python android_tracer.py -a com.banking.app -c "*SSL*" -m "*"
```
Traces all methods in SSL-related classes for security analysis.

## Output and Artifacts

### Terminal Output
The tracer provides color-coded terminal output with:
- **Yellow**: Method names
- **Magenta**: Class names  
- **Green**: Traced method signatures
- **Blue**: Calling class information
- **Red**: Overload indices and errors

### Generated Files
JavaScript instrumentation code is saved to the `__handlers__/` directory with `.js` extensions for:
- Code review and modification
- Reuse in other Frida sessions
- Integration with broader AppMon workflows

Sources: [tracer/android_tracer.py:297-304]()

## Integration Points

The Android Tracer integrates with the broader AppMon ecosystem through:
- **Frida Framework**: Shares USB device connection and session management
- **JavaScript Generation**: Creates reusable instrumentation scripts
- **File System**: Outputs to `__handlers__/` directory for script persistence
- **Method Discovery**: Provides foundation for targeted security analysis

For integration with comprehensive security testing, see [Intruder System](#5.1). For platform-specific monitoring capabilities, see [Android Monitoring Scripts](#6.2).

Sources: [tracer/android_tracer.py:158-171](), [tracer/android_tracer.py:297-304]()

---

# Page: Monitoring Scripts

# Monitoring Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/Crypto/Cipher.js](scripts/Android/Crypto/Cipher.js)
- [scripts/Android/Crypto/Hash.js](scripts/Android/Crypto/Hash.js)
- [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js](scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js)
- [scripts/iOS/KeyChain/SecItemCopyMatching.js](scripts/iOS/KeyChain/SecItemCopyMatching.js)
- [scripts/iOS/KeyChain/SecItemUpdate.js](scripts/iOS/KeyChain/SecItemUpdate.js)
- [scripts/iOS/Logging/NSLog.js](scripts/iOS/Logging/NSLog.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js](scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js)

</details>



The monitoring scripts form the core instrumentation layer of the AppMon framework, providing platform-specific JavaScript hooks that intercept and analyze API calls in real-time. These scripts leverage Frida's dynamic instrumentation capabilities to monitor cryptographic operations, data storage activities, network communications, and security-related functions across iOS, Android, and macOS applications.

For information about how these scripts are integrated and executed, see [Dynamic Analysis Tools](#5). For details on script management and deployment, see [Intruder System](#5.1).

## Script Architecture and Data Flow

The monitoring scripts follow a standardized architecture for intercepting API calls and transmitting captured data to the AppMon core system. Each script implements platform-specific hooks while maintaining a consistent data format for analysis.

### Monitoring Script Integration Flow

```mermaid
graph TB
    subgraph "AppMon Core System"
        FRIDA_ENGINE["frida.attach()"]
        SCRIPT_LOADER["Script Loader"]
        DATA_RECEIVER["send() Handler"]
        DB_STORAGE[("SQLite Database<br/>api_captures")]
    end
    
    subgraph "Target Application Process"
        APP_RUNTIME["Application Runtime"]
        API_CALLS["API Method Calls"]
        INTERCEPTORS["Frida Interceptors"]
    end
    
    subgraph "Monitoring Scripts"
        IOS_SCRIPTS["iOS Scripts<br/>*.js files"]
        ANDROID_SCRIPTS["Android Scripts<br/>*.js files"]
        HOOK_FUNCTIONS["Hook Implementations"]
    end
    
    FRIDA_ENGINE --> SCRIPT_LOADER
    SCRIPT_LOADER --> IOS_SCRIPTS
    SCRIPT_LOADER --> ANDROID_SCRIPTS
    
    IOS_SCRIPTS --> HOOK_FUNCTIONS
    ANDROID_SCRIPTS --> HOOK_FUNCTIONS
    
    HOOK_FUNCTIONS --> INTERCEPTORS
    INTERCEPTORS --> API_CALLS
    API_CALLS --> APP_RUNTIME
    
    INTERCEPTORS --> DATA_RECEIVER
    DATA_RECEIVER --> DB_STORAGE
    
    classDef core fill:#e1f5fe
    classDef target fill:#e8f5e8
    classDef scripts fill:#fff3e0
    
    class FRIDA_ENGINE,SCRIPT_LOADER,DATA_RECEIVER,DB_STORAGE core
    class APP_RUNTIME,API_CALLS,INTERCEPTORS target
    class IOS_SCRIPTS,ANDROID_SCRIPTS,HOOK_FUNCTIONS scripts
```

Sources: [scripts/Android/Crypto/Cipher.js:81-890](), [scripts/iOS/KeyChain/SecItemCopyMatching.js:18-64]()

### Standard Payload Structure

All monitoring scripts implement a consistent JSON payload format for transmitting intercepted data:

```mermaid
graph LR
    subgraph "Payload Components"
        HEADER["Payload Header<br/>• time: timestamp<br/>• txnType: category<br/>• lib: library name<br/>• method: function name"]
        ARTIFACTS["artifact Array<br/>• name: parameter name<br/>• value: parameter data<br/>• argSeq: sequence number"]
    end
    
    subgraph "Data Categories"
        CRYPTO["Crypto<br/>Algorithm details<br/>Keys and IVs<br/>Input/Output data"]
        KEYCHAIN["KeyChain<br/>Query parameters<br/>Stored values<br/>Access patterns"]
        USERDEFAULTS["UserDefaults<br/>Key-value pairs<br/>Preference changes"]
        LOGGING["Logging<br/>Log messages<br/>Debug output"]
    end
    
    HEADER --> ARTIFACTS
    ARTIFACTS --> CRYPTO
    ARTIFACTS --> KEYCHAIN
    ARTIFACTS --> USERDEFAULTS
    ARTIFACTS --> LOGGING
```

Sources: [scripts/Android/Crypto/Cipher.js:90-103](), [scripts/iOS/KeyChain/SecItemCopyMatching.js:47-62](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:44-57]()

## Android Monitoring Implementation

Android monitoring scripts utilize Frida's `Java.perform()` function to hook into Java APIs and native Android libraries. The scripts focus on cryptographic operations, data storage, and system-level interactions.

### Cryptographic Operation Monitoring

The Android crypto monitoring scripts provide comprehensive coverage of `javax.crypto` APIs:

| Script | Target API | Monitored Operations |
|--------|------------|---------------------|
| `Cipher.js` | `javax.crypto.Cipher` | Algorithm selection, key initialization, encrypt/decrypt operations |
| `Hash.js` | `java.security.MessageDigest` | Hash algorithm usage, data input, digest output |

**Key Implementation Pattern (Android Cipher Monitoring):**

```mermaid
graph TB
    subgraph "Cipher.js Implementation"
        JAVA_PERFORM["Java.perform()"]
        CIPHER_CLASS["Java.use('javax.crypto.Cipher')"]
        
        subgraph "Method Overloads"
            GET_INSTANCE["getInstance() hooks<br/>8 overloads"]
            INIT_METHOD["init() hooks<br/>8 overloads"]  
            DO_FINAL["doFinal() hooks<br/>7 overloads"]
        end
        
        subgraph "Helper Functions"
            GET_MODE["getMode()<br/>ENCRYPT/DECRYPT"]
            NORMALIZE_KEY["normalizeKey()<br/>Extract key data"]
            BYTE_TO_HEX["byteArraytoHexString()<br/>Convert output"]
        end
    end
    
    JAVA_PERFORM --> CIPHER_CLASS
    CIPHER_CLASS --> GET_INSTANCE
    CIPHER_CLASS --> INIT_METHOD
    CIPHER_CLASS --> DO_FINAL
    
    GET_INSTANCE --> GET_MODE
    INIT_METHOD --> NORMALIZE_KEY
    DO_FINAL --> BYTE_TO_HEX
```

Sources: [scripts/Android/Crypto/Cipher.js:81-890](), [scripts/Android/Crypto/Hash.js:49-203]()

### Data Extraction and Normalization

The Android scripts implement sophisticated data extraction methods to handle different data types and object formats:

**Core Utility Functions:**

- `byteArraytoHexString()` - Converts byte arrays to hexadecimal strings [scripts/Android/Crypto/Cipher.js:21-29]()
- `normalizeInput()` - Handles various input data formats [scripts/Android/Crypto/Cipher.js:39-48]()
- `normalizeKey()` - Extracts cryptographic key information [scripts/Android/Crypto/Cipher.js:70-79]()
- `getMode()` - Translates cipher operation modes [scripts/Android/Crypto/Cipher.js:50-57]()

Sources: [scripts/Android/Crypto/Cipher.js:21-79](), [scripts/Android/Crypto/Hash.js:19-47]()

## iOS Monitoring Implementation

iOS monitoring scripts use Frida's `Interceptor.attach()` and `ObjC.Object` APIs to hook into Objective-C runtime and system frameworks. The implementation focuses on Security framework, Foundation APIs, and Core Data operations.

### Security Framework Monitoring

The iOS security monitoring provides deep visibility into keychain operations and secure storage access:

```mermaid
graph TB
    subgraph "iOS Security Monitoring"
        SEC_FRAMEWORK["Security Framework"]
        
        subgraph "Keychain Operations"
            SEC_COPY["SecItemCopyMatching<br/>Query keychain items"]
            SEC_UPDATE["SecItemUpdate<br/>Modify keychain data"]
        end
        
        subgraph "Data Processing"
            OBJC_DICT["ObjC.Object(args[0])<br/>Parse query dictionary"]
            KEY_ENUM["keyEnumerator()<br/>Iterate parameters"]
            MEMORY_READ["Memory.readUtf8String()<br/>Extract data values"]
        end
    end
    
    SEC_FRAMEWORK --> SEC_COPY
    SEC_FRAMEWORK --> SEC_UPDATE
    
    SEC_COPY --> OBJC_DICT
    SEC_UPDATE --> OBJC_DICT
    
    OBJC_DICT --> KEY_ENUM
    KEY_ENUM --> MEMORY_READ
```

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:18-64](), [scripts/iOS/KeyChain/SecItemUpdate.js:18-61]()

### Foundation Framework Integration

iOS scripts leverage Foundation framework APIs for monitoring user preferences and logging activities:

**User Defaults Monitoring:**
- Uses `ApiResolver('objc')` to locate `NSUserDefaults` methods [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:18-34]()
- Intercepts `setObject:forKey:` calls to track preference changes [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:35-61]()

**Logging Interception:**
- Hooks `NSLog` function from Foundation framework [scripts/iOS/Logging/NSLog.js:17-60]()
- Processes format string substitution for complete log reconstruction [scripts/iOS/Logging/NSLog.js:25-38]()

Sources: [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:1-61](), [scripts/iOS/Logging/NSLog.js:1-102]()

## Script Categories and Coverage

The monitoring scripts are organized into functional categories that provide comprehensive coverage of security-relevant APIs:

### iOS Script Categories

| Category | Purpose | Key Scripts |
|----------|---------|-------------|
| **KeyChain** | Secure storage monitoring | `SecItemCopyMatching.js`, `SecItemUpdate.js` |
| **UserDefaults** | Preference tracking | `NSUserDefaults_setObject_forKey.js` |
| **CoreDataIO** | Database operations | `NSManagedObjectContext_save.js` |
| **Logging** | Debug output capture | `NSLog.js` |

### Android Script Categories

| Category | Purpose | Key Scripts |
|----------|---------|-------------|
| **Crypto** | Cryptographic operations | `Cipher.js`, `Hash.js` |
| **Database** | SQLite and data storage | *(Additional scripts not shown)* |
| **Network** | HTTP and network traffic | *(Additional scripts not shown)* |
| **System** | File system and permissions | *(Additional scripts not shown)* |

### Core Data Operations Monitoring

The iOS Core Data monitoring demonstrates complex object relationship tracking:

```mermaid
graph TB
    subgraph "NSManagedObjectContext Monitoring"
        SAVE_METHOD["-[NSManagedObjectContext save:]"]
        
        subgraph "Change Tracking"
            INSERTED["insertedObjects()<br/>New entities"]
            UPDATED["updatedObjects()<br/>Modified entities"] 
            DELETED["deletedObjects()<br/>Removed entities"]
        end
        
        subgraph "Data Extraction"
            ENUMERATOR["objectEnumerator()<br/>Iterate collections"]
            DESCRIPTIONS["description()<br/>Object details"]
            LOG_STRUCTURE["Structured log output"]
        end
    end
    
    SAVE_METHOD --> INSERTED
    SAVE_METHOD --> UPDATED
    SAVE_METHOD --> DELETED
    
    INSERTED --> ENUMERATOR
    UPDATED --> ENUMERATOR
    DELETED --> ENUMERATOR
    
    ENUMERATOR --> DESCRIPTIONS
    DESCRIPTIONS --> LOG_STRUCTURE
```

Sources: [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:29-70]()

## Error Handling and Performance Considerations

The monitoring scripts implement error handling and performance optimizations to maintain application stability:

**Error Handling Patterns:**
- Try-catch blocks around data extraction operations [scripts/iOS/Logging/NSLog.js:22-54]()
- Graceful fallback for different data types [scripts/iOS/KeyChain/SecItemCopyMatching.js:38-42]()
- Skipping format string substitution on errors [scripts/iOS/Logging/NSLog.js:35-37]()

**Performance Optimizations:**
- Omitting `onLeave` handlers where not needed [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:56-60]()
- Efficient byte array to hex conversion [scripts/Android/Crypto/Cipher.js:21-29]()
- Selective API hooking to reduce overhead

Sources: [scripts/iOS/Logging/NSLog.js:52-60](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:56-61](), [scripts/Android/Crypto/Cipher.js:21-29]()

---

# Page: iOS Monitoring Scripts

# iOS Monitoring Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intruder/scripts/iOS/SSLPinning.js](intruder/scripts/iOS/SSLPinning.js)
- [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js](scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js)
- [scripts/iOS/HTTP/NSURLConnection_start.js](scripts/iOS/HTTP/NSURLConnection_start.js)
- [scripts/iOS/HTTP/setHTTPBody.js](scripts/iOS/HTTP/setHTTPBody.js)
- [scripts/iOS/KeyChain/SecItemCopyMatching.js](scripts/iOS/KeyChain/SecItemCopyMatching.js)
- [scripts/iOS/KeyChain/SecItemUpdate.js](scripts/iOS/KeyChain/SecItemUpdate.js)
- [scripts/iOS/Logging/NSLog.js](scripts/iOS/Logging/NSLog.js)
- [scripts/iOS/Plist/NSData_writeToFile_atomically.js](scripts/iOS/Plist/NSData_writeToFile_atomically.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js](scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js](scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js)
- [templates/monitor.html](templates/monitor.html)

</details>



This document covers the iOS-specific JavaScript instrumentation scripts that provide runtime monitoring capabilities for iOS applications within the AppMon framework. These scripts utilize Frida's dynamic instrumentation to intercept and monitor various iOS APIs, security features, and data operations.

For information about Android monitoring scripts, see [Android Monitoring Scripts](#6.2). For details about the intruder system's advanced instrumentation capabilities, see [Intruder System](#5.1).

## Purpose and Scope

The iOS monitoring scripts serve as the primary instrumentation layer for analyzing iOS application behavior at runtime. These scripts intercept Objective-C method calls, extract relevant security artifacts, and transmit structured data back to the AppMon core framework. The monitoring covers critical security areas including keychain operations, network communications, data storage, authentication bypasses, and application logging.

## Script Architecture and Organization

The iOS monitoring scripts are organized into functional categories, each targeting specific iOS frameworks and security domains:

```mermaid
graph TB
    subgraph "iOS Application Runtime"
        APP["Target iOS Application"]
        OBJC["Objective-C Runtime"]
        FRAMEWORKS["iOS Frameworks<br/>Security, Foundation, UIKit"]
    end
    
    subgraph "Frida Instrumentation Layer"
        RESOLVER["ApiResolver('objc')"]
        INTERCEPTOR["Interceptor.attach()"]
        NATIVE["NativeFunction wrappers"]
    end
    
    subgraph "Monitoring Script Categories"
        HTTP["HTTP Monitoring<br/>NSURLConnection_start.js<br/>setHTTPBody.js"]
        KEYCHAIN["Keychain Monitoring<br/>SecItemCopyMatching.js<br/>SecItemUpdate.js"]
        USERDEFAULTS["User Defaults<br/>NSUserDefaults_standardUserDefaults.js<br/>NSUserDefaults_setObject_forKey.js"]
        COREDATA["Core Data<br/>NSManagedObjectContext_save.js"]
        PLIST["Plist Operations<br/>NSData_writeToFile_atomically.js"]
        LOGGING["Application Logging<br/>NSLog.js"]
        SSL["SSL Pinning Bypass<br/>SSLPinning.js"]
    end
    
    subgraph "AppMon Backend"
        PAYLOAD["JSON Payload Structure"]
        DATABASE["SQLite Database"]
        WEBUI["Web Interface"]
    end
    
    APP --> OBJC
    OBJC --> FRAMEWORKS
    
    RESOLVER --> INTERCEPTOR
    INTERCEPTOR --> NATIVE
    
    FRAMEWORKS --> HTTP
    FRAMEWORKS --> KEYCHAIN
    FRAMEWORKS --> USERDEFAULTS
    FRAMEWORKS --> COREDATA
    FRAMEWORKS --> PLIST
    FRAMEWORKS --> LOGGING
    
    HTTP --> PAYLOAD
    KEYCHAIN --> PAYLOAD
    USERDEFAULTS --> PAYLOAD
    COREDATA --> PAYLOAD
    PLIST --> PAYLOAD
    LOGGING --> PAYLOAD
    SSL --> PAYLOAD
    
    PAYLOAD --> DATABASE
    DATABASE --> WEBUI
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:1-97](), [scripts/iOS/KeyChain/SecItemCopyMatching.js:1-65](), [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:1-91](), [intruder/scripts/iOS/SSLPinning.js:1-201]()

## Data Flow and Payload Structure

All iOS monitoring scripts follow a consistent data collection and transmission pattern:

```mermaid
flowchart TD
    subgraph "iOS Runtime Environment"
        TARGET_METHOD["Target Objective-C Method<br/>e.g., -[NSURLConnection start]"]
        METHOD_ARGS["Method Arguments<br/>args[0], args[1], args[2]"]
        RETURN_VALUE["Return Value<br/>retval"]
    end
    
    subgraph "Frida Script Processing"
        ONENTER["onEnter: function(args)"]
        ONLEAVE["onLeave: function(retval)"]
        DATA_EXTRACTION["Data Extraction<br/>new ObjC.Object(args[0])"]
        PAYLOAD_BUILDER["Payload Construction"]
    end
    
    subgraph "Standardized JSON Payload"
        TIME["time: new Date()"]
        TXNTYPE["txnType: 'HTTP POST'"]
        LIB["lib: 'libobjc.a.dylib'"]
        METHOD["method: method signature"]
        ARTIFACT["artifact: [data array]"]
    end
    
    subgraph "AppMon Framework"
        SEND_FUNCTION["send(JSON.stringify(payload))"]
        API_ENDPOINT["/api/fetch endpoint"]
        DB_STORAGE["api_captures table"]
    end
    
    TARGET_METHOD --> METHOD_ARGS
    TARGET_METHOD --> RETURN_VALUE
    
    METHOD_ARGS --> ONENTER
    RETURN_VALUE --> ONLEAVE
    
    ONENTER --> DATA_EXTRACTION
    ONLEAVE --> DATA_EXTRACTION
    DATA_EXTRACTION --> PAYLOAD_BUILDER
    
    PAYLOAD_BUILDER --> TIME
    PAYLOAD_BUILDER --> TXNTYPE
    PAYLOAD_BUILDER --> LIB
    PAYLOAD_BUILDER --> METHOD
    PAYLOAD_BUILDER --> ARTIFACT
    
    TIME --> SEND_FUNCTION
    TXNTYPE --> SEND_FUNCTION
    LIB --> SEND_FUNCTION
    METHOD --> SEND_FUNCTION
    ARTIFACT --> SEND_FUNCTION
    
    SEND_FUNCTION --> API_ENDPOINT
    API_ENDPOINT --> DB_STORAGE
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:74-86](), [scripts/iOS/KeyChain/SecItemCopyMatching.js:47-62](), [templates/monitor.html:312-316]()

## Security and Authentication Monitoring

### Keychain Operations

The keychain monitoring scripts intercept iOS Security framework operations to capture sensitive data access patterns:

| Script | Target Method | Monitored Data |
|--------|---------------|----------------|
| `SecItemCopyMatching.js` | `SecItemCopyMatching` | Keychain queries and retrieved values |
| `SecItemUpdate.js` | `SecItemUpdate` | Keychain data modifications |

The `SecItemCopyMatching` script demonstrates the typical interception pattern:

```javascript
// ApiResolver locates the Security framework export
Interceptor.attach(Module.findExportByName('Security', 'SecItemCopyMatching'), {
  onEnter: function(args) {
    // Extract query dictionary from args[0]
    var dict = new ObjC.Object(args[0]);
    // Store result pointer for onLeave processing
    this.result = args[1];
  },
  onLeave: function(retval) {
    // Process returned keychain data
    // Send structured payload via send()
  }
});
```

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:18-64](), [scripts/iOS/KeyChain/SecItemUpdate.js:18-60]()

### SSL Pinning Bypass

The SSL pinning bypass script implements multiple techniques to circumvent certificate validation:

| Technique | Target API | Implementation |
|-----------|------------|----------------|
| AFNetworking bypass | `AFSecurityPolicy.policyWithPinningMode:` | Replaces pinning mode with `0x0` |
| NSURLSession challenge | `URLSession:didReceiveChallenge:completionHandler:` | Auto-accepts server certificates |
| SecTrustEvaluate override | `SecTrustEvaluate` | Forces `kSecTrustResultProceed` result |
| SSL handshake modification | `SSLHandshake`, `SSLSetSessionOption` | Bypasses server authentication breaks |

Sources: [intruder/scripts/iOS/SSLPinning.js:54-201]()

## Data Storage Monitoring

### User Defaults Tracking

The User Defaults monitoring captures application preference and configuration changes:

- `NSUserDefaults_standardUserDefaults.js`: Monitors comprehensive user defaults access [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:32-91]()
- `NSUserDefaults_setObject_forKey.js`: Tracks individual preference writes [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:26-61]()

### Core Data and Plist Operations

| Data Type | Script | Monitored Operations |
|-----------|--------|---------------------|
| Core Data | `NSManagedObjectContext_save.js` | Object insertions, updates, deletions |
| Plist Files | `NSData_writeToFile_atomically.js` | Property list file writes |

Sources: [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:20-70](), [scripts/iOS/Plist/NSData_writeToFile_atomically.js:20-58]()

## Network Traffic Analysis

### HTTP Request Monitoring

The HTTP monitoring scripts capture comprehensive network activity:

- `NSURLConnection_start.js`: Intercepts network connections at initiation [scripts/iOS/HTTP/NSURLConnection_start.js:18-97]()
- `setHTTPBody.js`: Monitors HTTP request body modifications [scripts/iOS/HTTP/setHTTPBody.js:34-105]()

Both scripts implement hexadecimal encoding for binary data:

```javascript
var hexify = function (hexdump_output) {
  var hexified = " ";
  var raw_array = hexdump_output.split("\n");
  for (var a = 0; a < raw_array.length; a++) {
    var line_array = raw_array[a].split(" ");
    for (var b = 1; b < line_array.length - 1; b++) {
      if(line_array[b].length === 2){
        hexified += line_array[b];
        hexified = hexified.trim()
      }
    }
  };
  return hexified;
};
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:4-17](), [scripts/iOS/HTTP/setHTTPBody.js:20-33]()

## Application Logging Interception

The `NSLog.js` script captures application debug output and system logging:

```javascript
Interceptor.attach(NSLog, {
  onEnter: function (args) {
    var logMessage = new ObjC.Object(args[0]).toString();
    // Process format string substitutions
    logMessage = logMessage.replace(/%(@|i|[dD]|f|[sS]|[xX]|[uU]|l[dux])/gi, 
      function (match, offset, str) {
        // Handle format specifiers
      });
  }
});
```

Sources: [scripts/iOS/Logging/NSLog.js:20-60]()

## Integration with AppMon Framework

All iOS monitoring scripts integrate with the main AppMon framework through a standardized communication protocol. The scripts transmit JSON payloads via Frida's `send()` function, which are processed by the Flask backend and stored in the SQLite database for analysis through the web interface.

The payload structure ensures consistent data formatting across all monitoring categories:

```javascript
var send_data = {
  time: new Date(),
  txnType: 'HTTP POST',        // Operation category
  lib: 'libobjc.a.dylib',      // Source library
  method: 'target_method',      // Intercepted method
  artifact: [{                 // Extracted data array
    name: "description",
    value: extracted_data,
    argSeq: argument_index
  }]
};
send(JSON.stringify(send_data));
```

This standardized approach enables the web interface to uniformly display monitoring data regardless of the source iOS framework or API.

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:74-86](), [templates/monitor.html:310-317]()

---

# Page: Security and Authentication

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intruder/scripts/Android/RootDetection.js](intruder/scripts/Android/RootDetection.js)
- [intruder/scripts/iOS/SSLPinning.js](intruder/scripts/iOS/SSLPinning.js)
- [intruder/scripts/iOS/touchID.js](intruder/scripts/iOS/touchID.js)
- [templates/monitor.html](templates/monitor.html)

</details>



This page documents the security bypass and authentication circumvention capabilities implemented in AppMon's iOS monitoring scripts. These scripts enable runtime analysis of iOS applications by bypassing common security mechanisms including Touch ID authentication, SSL certificate pinning, and certificate validation.

For Android-specific security bypasses, see [6.2.1](#6.2.1). For network traffic analysis features, see [6.1.3](#6.1.3).

## Touch ID Bypass Implementation

AppMon implements Touch ID bypass through runtime manipulation of the Local Authentication framework. The bypass targets the `LAContext.evaluatePolicy:localizedReason:reply:` method to force successful authentication regardless of actual biometric verification.

```mermaid
graph TB
    subgraph "Touch ID Bypass Flow"
        APP["iOS Application"] --> LAContext["LAContext.evaluatePolicy"]
        LAContext --> HOOK["Frida Hook Implementation"]
        HOOK --> BLOCK["ObjC.Block Manipulation"]
        BLOCK --> CALLBACK["Modified Callback"]
        CALLBACK --> SUCCESS["Force Success=true"]
        SUCCESS --> APP
    end
    
    subgraph "Code Implementation"
        RESOLVER["ApiResolver('objc')"] --> ENUMERATE["enumerateMatches()"]
        ENUMERATE --> ATTACH["Interceptor.attach()"]
        ATTACH --> ONENTER["onEnter() Handler"]
        ONENTER --> BLOCKMOD["Block Implementation Override"]
    end
    
    LAContext --> RESOLVER
```

The implementation maintains a `pendingBlocks` array to prevent garbage collection of modified callback blocks during the authentication process.

**Sources:** [intruder/scripts/iOS/touchID.js:1-54]()

## SSL Pinning Circumvention Techniques

AppMon implements nine distinct SSL pinning bypass techniques to handle various iOS SSL/TLS implementation patterns. These techniques target different layers of the certificate validation stack.

### Certificate Validation Bypass Matrix

| Technique | Target API | iOS Version | Implementation |
|-----------|------------|-------------|----------------|
| #1 | `AFSecurityPolicy.policyWithPinningMode:` | All | AFNetworking 3.0+ |
| #2 | `AFSecurityPolicy.policyWithPinningMode:withPinnedCertificates:` | All | AFNetworking 3.0+ |
| #3 | `NSURLSession.didReceiveChallenge:completionHandler:` | iOS 7+ | NSURLSession delegate |
| #4 | `NSURLConnection.willSendRequestForAuthenticationChallenge:` | iOS 5+ | NSURLConnection delegate |
| #5 | `SecTrustEvaluate` | All | Security framework |
| #6 | `SSLSetSessionOption` | All | Secure Transport |
| #7 | `SSLCreateContext` | All | Secure Transport |
| #8 | `SSLHandshake` | iOS 9- | Secure Transport |
| #9 | `tls_helper_create_peer_trust` | iOS 10+ | CoreTLS |

```mermaid
graph TD
    subgraph "SSL Bypass Architecture"
        APP["iOS Application"] --> AFNET["AFNetworking Layer"]
        APP --> NSURL["NSURLSession/NSURLConnection"]
        APP --> SECTRUST["Security Framework"]
        APP --> SSL["Secure Transport"]
        APP --> CORETLS["CoreTLS (iOS 10+)"]
        
        AFNET --> TECH1["Technique #1,#2<br/>policyWithPinningMode"]
        NSURL --> TECH3["Technique #3,#4<br/>Challenge Handlers"]
        SECTRUST --> TECH5["Technique #5<br/>SecTrustEvaluate"]
        SSL --> TECH6["Technique #6,#7,#8<br/>SSL Functions"]
        CORETLS --> TECH9["Technique #9<br/>tls_helper_create_peer_trust"]
        
        TECH1 --> BYPASS["Certificate Bypass"]
        TECH3 --> BYPASS
        TECH5 --> BYPASS
        TECH6 --> BYPASS
        TECH9 --> BYPASS
    end
```

**Sources:** [intruder/scripts/iOS/SSLPinning.js:1-201]()

### Security Framework Integration

The SSL bypass implementation leverages multiple native function references:

- `SSLSetSessionOption`: Configures SSL session options [intruder/scripts/iOS/SSLPinning.js:22]()
- `tls_helper_create_peer_trust`: iOS 10+ CoreTLS peer trust creation [intruder/scripts/iOS/SSLPinning.js:26]()  
- `SSLCreateContext`: SSL context creation and configuration [intruder/scripts/iOS/SSLPinning.js:29]()
- `SecTrustEvaluate`: Certificate chain validation [intruder/scripts/iOS/SSLPinning.js:50]()

## Security Bypass Orchestration

AppMon's security bypass system integrates with the main monitoring pipeline through the Frida instrumentation framework. The bypasses operate as runtime patches applied during application execution.

```mermaid
graph LR
    subgraph "Bypass Integration Flow"
        FRIDAHOOK["Frida Hook Injection"] --> TOUCHID["touchID.js"]
        FRIDAHOOK --> SSLPIN["SSLPinning.js"]
        
        TOUCHID --> LACONTEXT["LAContext Methods"]
        SSLPIN --> MULTIPLE["9 SSL/TLS Methods"]
        
        LACONTEXT --> CONSOLE["Console Logging"]
        MULTIPLE --> CONSOLE
        
        CONSOLE --> MONITOR["monitor.html Interface"]
        MONITOR --> DATATABLE["DataTables Display"]
    end
    
    subgraph "Data Flow"
        BYPASS["Security Bypass Events"] --> JSON["JSON Payload"]
        JSON --> FLASK["/api/fetch Endpoint"]
        FLASK --> SQLITE["SQLite Database"]
        SQLITE --> UI["Web Interface"]
    end
    
    CONSOLE --> BYPASS
```

**Sources:** [intruder/scripts/iOS/touchID.js:25-52](), [intruder/scripts/iOS/SSLPinning.js:55-201](), [templates/monitor.html:310-318]()

## Implementation Architecture

### Touch ID Bypass Components

The Touch ID bypass system consists of three primary components:

1. **API Resolution**: Uses `ApiResolver('objc')` to locate Local Authentication methods
2. **Method Interception**: Employs `Interceptor.attach()` for runtime hooking  
3. **Block Manipulation**: Modifies `ObjC.Block` callback implementations

```mermaid
graph TB
    subgraph "touchID.js Implementation"
        RESOLVER["new ApiResolver('objc')"] --> ENUM["enumerateMatches('<br/>-[LAContext evaluatePolicy:localizedReason:reply:]')"]
        ENUM --> MATCH["onMatch Handler"]
        MATCH --> INTERCEPT["Interceptor.attach(match.address)"]
        INTERCEPT --> ONENTER["onEnter Function"]
        ONENTER --> BLOCK["new ObjC.Block(args[4])"]
        BLOCK --> IMPL["block.implementation Override"]
        IMPL --> FORCE["success = true"]
        
        PENDING["pendingBlocks Array"] --> PUSH["pendingBlocks.push(block)"]
        PUSH --> SPLICE["pendingBlocks.splice()"]
        BLOCK --> PUSH
        FORCE --> SPLICE
    end
```

**Sources:** [intruder/scripts/iOS/touchID.js:19-52]()

### SSL Pinning Bypass Architecture

The SSL pinning bypass implements a multi-layered approach targeting different certificate validation mechanisms:

```mermaid
graph TD
    subgraph "SSL Bypass Implementation Layers"
        AFNET_LAYER["AFNetworking Layer<br/>Techniques #1, #2"] --> POLICY["+ policyWithPinningMode:<br/>+ policyWithPinningMode:withPinnedCertificates:"]
        
        DELEGATE_LAYER["Delegate Layer<br/>Techniques #3, #4"] --> URLSESSION["-[* URLSession:didReceiveChallenge:completionHandler:]<br/>-[* connection:willSendRequestForAuthenticationChallenge:]"]
        
        SECURITY_LAYER["Security Framework<br/>Technique #5"] --> SECTRUST["SecTrustEvaluate"]
        
        TRANSPORT_LAYER["Secure Transport<br/>Techniques #6, #7, #8"] --> SSLFUNCS["SSLSetSessionOption<br/>SSLCreateContext<br/>SSLHandshake"]
        
        CORETLS_LAYER["CoreTLS Layer<br/>Technique #9"] --> TLSHELPER["tls_helper_create_peer_trust"]
        
        POLICY --> ZERO["args[2] = 0x0"]
        URLSESSION --> CREDENTIAL["NSURLCredential.credentialForTrust_"]
        SECTRUST --> PROCEED["kSecTrustResultProceed"]
        SSLFUNCS --> NOERR["noErr Return"]
        TLSHELPER --> SUCCESS["errSecSuccess"]
    end
```

**Sources:** [intruder/scripts/iOS/SSLPinning.js:54-201]()

## Error Handling and Logging

Both security bypass scripts implement comprehensive error handling with console logging for debugging and monitoring purposes. Failed bypass attempts are logged with stack traces while successful bypasses generate confirmation messages.

The bypass techniques integrate with AppMon's monitoring interface through console output that gets captured and displayed in the web interface's DataTables implementation.

**Sources:** [intruder/scripts/iOS/touchID.js:32-52](), [intruder/scripts/iOS/SSLPinning.js:65-201](), [templates/monitor.html:212-223]()

---

# Page: Data Storage Monitoring

# Data Storage Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js](scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js)
- [scripts/iOS/HTTP/setHTTPBody.js](scripts/iOS/HTTP/setHTTPBody.js)
- [scripts/iOS/KeyChain/SecItemCopyMatching.js](scripts/iOS/KeyChain/SecItemCopyMatching.js)
- [scripts/iOS/KeyChain/SecItemUpdate.js](scripts/iOS/KeyChain/SecItemUpdate.js)
- [scripts/iOS/Logging/NSLog.js](scripts/iOS/Logging/NSLog.js)
- [scripts/iOS/Plist/NSData_writeToFile_atomically.js](scripts/iOS/Plist/NSData_writeToFile_atomically.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js](scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js](scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js)

</details>



This document covers iOS data storage monitoring capabilities within the AppMon framework. The data storage monitoring system intercepts and logs various persistent storage operations including Keychain access, User Defaults modifications, Plist file operations, and Core Data transactions. For network-related data monitoring, see [Network Traffic Analysis](#6.1.3). For security-focused storage operations like Touch ID and SSL certificate handling, see [Security and Authentication](#6.1.1).

## Overview

The data storage monitoring system uses Frida-based JavaScript instrumentation to hook into iOS Foundation and Security framework APIs. It captures detailed information about data persistence operations, providing visibility into how applications store, retrieve, and modify sensitive information.

## Data Storage Monitoring Architecture

```mermaid
graph TB
    subgraph "iOS Application"
        APP["Target iOS App"]
    end
    
    subgraph "iOS Storage APIs"
        KEYCHAIN["Security Framework<br/>SecItemCopyMatching<br/>SecItemUpdate"]
        USERDEFAULTS["Foundation Framework<br/>NSUserDefaults<br/>standardUserDefaults<br/>setObject:forKey:"]
        PLIST["Foundation Framework<br/>NSData<br/>writeToFile:atomically:"]
        COREDATA["Core Data Framework<br/>NSManagedObjectContext<br/>save:"]
    end
    
    subgraph "Frida Monitoring Scripts"
        KEYCHAIN_MONITOR["SecItemCopyMatching.js<br/>SecItemUpdate.js"]
        USERDEFAULTS_MONITOR["NSUserDefaults_standardUserDefaults.js<br/>NSUserDefaults_setObject_forKey.js"]
        PLIST_MONITOR["NSData_writeToFile_atomically.js"]
        COREDATA_MONITOR["NSManagedObjectContext_save.js"]
    end
    
    subgraph "AppMon Core"
        JSON_PAYLOAD["JSON Payload<br/>Standardized Format"]
        DB_STORAGE[("SQLite Database<br/>api_captures table")]
    end
    
    APP --> KEYCHAIN
    APP --> USERDEFAULTS
    APP --> PLIST
    APP --> COREDATA
    
    KEYCHAIN --> KEYCHAIN_MONITOR
    USERDEFAULTS --> USERDEFAULTS_MONITOR
    PLIST --> PLIST_MONITOR
    COREDATA --> COREDATA_MONITOR
    
    KEYCHAIN_MONITOR --> JSON_PAYLOAD
    USERDEFAULTS_MONITOR --> JSON_PAYLOAD
    PLIST_MONITOR --> JSON_PAYLOAD
    COREDATA_MONITOR --> JSON_PAYLOAD
    
    JSON_PAYLOAD --> DB_STORAGE
```

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:1-65](), [scripts/iOS/KeyChain/SecItemUpdate.js:1-61](), [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:1-91](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:1-61](), [scripts/iOS/Plist/NSData_writeToFile_atomically.js:1-58](), [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:1-70]()

## Keychain Monitoring

The Keychain monitoring system intercepts iOS Security framework operations to track sensitive data access patterns.

### SecItemCopyMatching Hook

The `SecItemCopyMatching` function is hooked to monitor Keychain read operations. This captures attempts to retrieve stored credentials, certificates, and other sensitive data.

| Component | Description |
|-----------|-------------|
| **Target API** | `SecItemCopyMatching` from Security framework |
| **Hook Location** | [scripts/iOS/KeyChain/SecItemCopyMatching.js:18]() |
| **Data Captured** | Query parameters and retrieved data |
| **Transaction Type** | `KeyChain` |

```mermaid
sequenceDiagram
    participant App as "iOS Application"
    participant Security as "Security Framework"
    participant Hook as "SecItemCopyMatching.js"
    participant DB as "AppMon Database"
    
    App->>Security: "SecItemCopyMatching(query)"
    Security->>Hook: "onEnter: capture query dict"
    Security->>App: "return keychain data"
    Hook->>Hook: "onLeave: capture result"
    Hook->>DB: "send JSON payload"
```

The hook captures both the query dictionary containing search parameters and the returned Keychain data. Query parameters are enumerated and stored as key-value pairs [scripts/iOS/KeyChain/SecItemCopyMatching.js:20-29](), while the result is processed to handle both UTF-8 strings and binary data [scripts/iOS/KeyChain/SecItemCopyMatching.js:36-42]().

### SecItemUpdate Hook

The `SecItemUpdate` function hook monitors Keychain modification operations, tracking changes to stored sensitive data.

| Component | Description |
|-----------|-------------|
| **Target API** | `SecItemUpdate` from Security framework |
| **Hook Location** | [scripts/iOS/KeyChain/SecItemUpdate.js:18]() |
| **Data Captured** | Update attributes including `v_Data` values |
| **Transaction Type** | `KeyChain` |

The hook specifically processes the `v_Data` field containing the actual data being updated [scripts/iOS/KeyChain/SecItemUpdate.js:26-34](), handling both string and binary data formats.

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:18-64](), [scripts/iOS/KeyChain/SecItemUpdate.js:18-60]()

## User Defaults Monitoring

User Defaults monitoring tracks application preference storage and configuration changes through the `NSUserDefaults` API.

### NSUserDefaults Read Operations

The `standardUserDefaults` method hook captures when applications access their stored preferences and configuration data.

```mermaid
graph LR
    subgraph "NSUserDefaults Read Flow"
        CALL["standardUserDefaults call"]
        FILTER["Blacklist Filter<br/>UIKit, Foundation, etc."]
        EXTRACT["Extract Dictionary<br/>Representation"]
        PARSE["Parse Archived Objects<br/>NSKeyedUnarchiver"]
        SEND["Send JSON Payload"]
    end
    
    CALL --> FILTER
    FILTER --> EXTRACT
    EXTRACT --> PARSE
    PARSE --> SEND
```

The monitoring includes a blacklist mechanism to filter out system-generated User Defaults from frameworks like UIKit and Foundation [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:20-31](), focusing on application-specific data.

### NSUserDefaults Write Operations

Write operations are monitored through the `setObject:forKey:` method, capturing real-time preference modifications.

| Component | Description |
|-----------|-------------|
| **Target API** | `-[NSUserDefaults setObject:forKey:]` |
| **Hook Location** | [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:36]() |
| **Data Captured** | Key-value pairs being stored |
| **Transaction Type** | `UserDefaults` |

Sources: [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:32-91](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:26-61]()

## Plist File Monitoring

Plist (Property List) file monitoring tracks when applications write configuration or data files in the standard macOS/iOS plist format.

### NSData writeToFile Hook

The `writeToFile:atomically:` method is monitored specifically for `.plist` file extensions to capture structured data persistence.

```mermaid
flowchart TD
    NSDATA_CALL["NSData writeToFile:atomically:"]
    CHECK_EXTENSION["Check file extension<br/>matches \.plist$"]
    READ_CONTENTS["Read file contents<br/>Memory.readUtf8String"]
    CREATE_PAYLOAD["Create JSON payload<br/>txnType: 'Core Data'"]
    SEND_DATA["Send to AppMon database"]
    
    NSDATA_CALL --> CHECK_EXTENSION
    CHECK_EXTENSION -->|".plist match"| READ_CONTENTS
    CHECK_EXTENSION -->|"no match"| NSDATA_CALL
    READ_CONTENTS --> CREATE_PAYLOAD
    CREATE_PAYLOAD --> SEND_DATA
```

The hook uses a regular expression to filter only plist files [scripts/iOS/Plist/NSData_writeToFile_atomically.js:33]() and captures both the file path and complete file contents [scripts/iOS/Plist/NSData_writeToFile_atomically.js:32-38]().

Sources: [scripts/iOS/Plist/NSData_writeToFile_atomically.js:20-58]()

## Core Data Monitoring

Core Data monitoring intercepts `NSManagedObjectContext` save operations to track database-like persistent storage changes.

### NSManagedObjectContext Save Hook

The save operation hook captures detailed information about Core Data entity changes including insertions, updates, and deletions.

| Operation Type | Data Captured |
|----------------|---------------|
| **Inserted Objects** | New entities being added |
| **Updated Objects** | Existing entities being modified |
| **Deleted Objects** | Entities being removed |

```mermaid
graph TB
    subgraph "Core Data Save Monitoring"
        SAVE_CALL["NSManagedObjectContext save:"]
        GET_CHANGES["Extract Change Sets<br/>insertedObjects()<br/>updatedObjects()<br/>deletedObjects()"]
        ENUMERATE["Enumerate Objects<br/>objectEnumerator().allObjects()"]
        DESCRIBE["Get Object Descriptions<br/>description().UTF8String()"]
        LOG_STRUCTURE["Create Log Structure<br/>{inserted: [], updated: [], deleted: []}"]
        PAYLOAD["JSON Payload<br/>txnType: 'Core Data'"]
    end
    
    SAVE_CALL --> GET_CHANGES
    GET_CHANGES --> ENUMERATE
    ENUMERATE --> DESCRIBE
    DESCRIBE --> LOG_STRUCTURE
    LOG_STRUCTURE --> PAYLOAD
```

The monitoring captures comprehensive change information by accessing the managed object context's change tracking [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:33-52](), providing visibility into database-style operations.

Sources: [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:30-70]()

## Payload Structure and Data Flow

All data storage monitoring scripts follow a standardized JSON payload format for consistency across the AppMon framework.

### Standard Payload Format

```mermaid
classDiagram
    class JSONPayload {
        +Date time
        +String txnType
        +String lib
        +String method
        +Array artifact
    }
    
    class ArtifactData {
        +String name
        +Object value
        +Number argSeq
    }
    
    JSONPayload --> ArtifactData : contains array of
```

| Field | Description | Example Values |
|-------|-------------|----------------|
| **time** | Timestamp of the operation | `new Date()` |
| **txnType** | Category of operation | `KeyChain`, `UserDefaults`, `Core Data` |
| **lib** | Source framework/library | `Security`, `libobjc.a.dylib` |
| **method** | Specific API method hooked | `SecItemCopyMatching`, `setObject:forKey:` |
| **artifact** | Array of captured data objects | Varies by monitoring script |

### Data Transmission

All monitoring scripts use the same data transmission pattern:
1. Create standardized JSON payload structure
2. Populate with captured data and metadata
3. Send using `send(JSON.stringify(send_data))` [scripts/iOS/KeyChain/SecItemCopyMatching.js:62]()

This ensures consistent data format in the AppMon database for analysis and reporting through the web interface.

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:47-62](), [scripts/iOS/KeyChain/SecItemUpdate.js:37-52](), [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:74-87](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:44-57](), [scripts/iOS/Plist/NSData_writeToFile_atomically.js:40-53](), [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:53-66]()

---

# Page: Network Traffic Analysis

# Network Traffic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/iOS/HTTP/NSURLConnection_start.js](scripts/iOS/HTTP/NSURLConnection_start.js)
- [scripts/iOS/HTTP/setHTTPBody.js](scripts/iOS/HTTP/setHTTPBody.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js](scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js)

</details>



This document covers the network traffic analysis capabilities of AppMon's iOS monitoring system, specifically focusing on HTTP request interception, SSL/TLS monitoring, and network behavior analysis for iOS applications. The system uses Frida-based dynamic instrumentation to capture and analyze network communications in real-time.

For information about security bypass techniques including SSL pinning circumvention, see [Security and Authentication](#6.1.1). For data storage monitoring capabilities, see [Data Storage Monitoring](#6.1.2).

## Overview

AppMon's network traffic analysis system intercepts iOS network communications at the Objective-C framework level, capturing HTTP requests before they are transmitted over the network. The system hooks into core networking APIs to extract request metadata, headers, and payload data for security analysis.

**HTTP Request Interception Flow**

```mermaid
flowchart TD
    App["iOS Application"] --> NSURLConnection["NSURLConnection"]
    App --> NSMutableURLRequest["NSMutableURLRequest"]
    
    NSURLConnection --> start_method["-[NSURLConnection start]"]
    NSMutableURLRequest --> setHTTPBody_method["-[NSMutableURLRequest setHTTPBody:]"]
    
    start_method --> frida_interceptor["Frida Interceptor.attach()"]
    setHTTPBody_method --> frida_interceptor
    
    frida_interceptor --> data_extraction["Data Extraction Process"]
    data_extraction --> json_payload["JSON Payload Creation"]
    json_payload --> appmon_database["AppMon Database"]
    
    subgraph "Captured Data Elements"
        http_method["HTTP Method"]
        url["Request URL"]
        headers["HTTP Headers"]
        body["Request Body"]
        content_type["Content-Type"]
        cookies["HTTP Cookies"]
    end
    
    data_extraction --> http_method
    data_extraction --> url
    data_extraction --> headers
    data_extraction --> body
    data_extraction --> content_type
    data_extraction --> cookies
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:1-97](), [scripts/iOS/HTTP/setHTTPBody.js:1-105]()

## HTTP Request Interception

The network monitoring system uses two primary interception points to capture HTTP traffic:

### NSURLConnection Start Method

The system intercepts the `-[NSURLConnection start]` method to capture complete HTTP requests as they are initiated. This provides comprehensive visibility into outbound network communications.

**NSURLConnection Interception Architecture**

```mermaid
flowchart TD
    ApiResolver["ApiResolver('objc')"] --> enumerate_matches["enumerateMatches()"]
    enumerate_matches --> nsurlconnection_start["'-[NSURLConnection start]'"]
    
    nsurlconnection_start --> interceptor_attach["Interceptor.attach()"]
    interceptor_attach --> onEnter["onEnter callback"]
    
    onEnter --> objc_object["new ObjC.Object(args[0])"]
    objc_object --> original_request["conn.originalRequest()"]
    
    original_request --> extract_url["req.URL()"]
    original_request --> extract_method["req.HTTPMethod()"]
    original_request --> extract_headers["req.allHTTPHeaderFields()"]
    original_request --> extract_body["req.HTTPBody()"]
    original_request --> extract_content_type["req.HTTPContentType()"]
    original_request --> extract_cookies["req.HTTPExtraCookies()"]
    
    extract_url --> format_data["Data Formatting"]
    extract_method --> format_data
    extract_headers --> format_data
    extract_body --> format_data
    extract_content_type --> format_data
    extract_cookies --> format_data
    
    format_data --> send_json["send(JSON.stringify())"]
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:18-24](), [scripts/iOS/HTTP/NSURLConnection_start.js:25-97]()

### NSMutableURLRequest HTTP Body Setting

The system also monitors the `-[NSMutableURLRequest setHTTPBody:]` method to capture HTTP request bodies as they are configured, providing additional coverage for request payload analysis.

**Key Implementation Details:**

| Component | Function | Code Reference |
|-----------|----------|----------------|
| `ApiResolver` | Resolves Objective-C method addresses | [scripts/iOS/HTTP/NSURLConnection_start.js:2]() |
| `Interceptor.attach()` | Hooks into method execution | [scripts/iOS/HTTP/NSURLConnection_start.js:26]() |
| `ObjC.Object` | Wraps native objects for JavaScript access | [scripts/iOS/HTTP/NSURLConnection_start.js:29]() |
| `hexify()` | Converts binary data to hexadecimal | [scripts/iOS/HTTP/NSURLConnection_start.js:4-17]() |

Sources: [scripts/iOS/HTTP/setHTTPBody.js:34-42](), [scripts/iOS/HTTP/setHTTPBody.js:43-97]()

## Data Capture and Formatting

The network monitoring system extracts and formats various components of HTTP requests for analysis:

### Request Data Extraction

**HTTP Request Data Processing Pipeline**

```mermaid
flowchart TD
    http_request["HTTP Request Object"] --> extract_components["Component Extraction"]
    
    extract_components --> url_component["URL Component"]
    extract_components --> method_component["Method Component"]
    extract_components --> headers_component["Headers Component"]
    extract_components --> body_component["Body Component"]
    
    url_component --> format_url["HTTPMethod + URL string"]
    method_component --> format_url
    
    headers_component --> enumerate_headers["keyEnumerator() iteration"]
    enumerate_headers --> header_string["key: value pairs"]
    
    body_component --> check_content_type{"Content-Type Check"}
    check_content_type -->|"multipart/form-data"| hex_encoding["Hexadecimal Encoding"]
    check_content_type -->|"text/plain"| utf8_encoding["UTF-8 String Encoding"]
    
    hex_encoding --> hexify_function["hexify() function"]
    utf8_encoding --> memory_read["Memory.readUtf8String()"]
    
    hexify_function --> body_formatted["Formatted Body Data"]
    memory_read --> body_formatted
    
    format_url --> combine_data["Combine URL + Headers + Body"]
    header_string --> combine_data
    body_formatted --> combine_data
    
    combine_data --> data_raw["Complete HTTP Request String"]
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:30-72](), [scripts/iOS/HTTP/setHTTPBody.js:45-81]()

### Binary Data Handling

The system includes a `hexify()` function to handle binary data that cannot be represented as UTF-8 strings:

**Binary Data Processing:**

| Processing Step | Implementation | Purpose |
|----------------|----------------|----------|
| Content-Type Detection | `value.toString().indexOf('multipart/form-data;')` | Identify binary content |
| Memory Reading | `Memory.readByteArray(HTTPBody.bytes(), HTTPBody.length())` | Extract raw bytes |
| Hexadecimal Conversion | `hexify(hexdump(buf))` | Convert to readable format |
| UTF-8 Fallback | `Memory.readUtf8String()` with try-catch | Handle text content |

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:4-17](), [scripts/iOS/HTTP/NSURLConnection_start.js:51-69]()

## JSON Payload Structure

The captured network data is structured into a standardized JSON format for storage and analysis:

**JSON Payload Schema:**

```mermaid
classDiagram
    class JSONPayload {
        +Date time
        +String txnType
        +String lib
        +String method
        +Array~Artifact~ artifact
    }
    
    class Artifact {
        +String name
        +String value
        +Number argSeq
    }
    
    JSONPayload --> Artifact : contains
    
    note for JSONPayload : "txnType: 'HTTP POST'"
    note for JSONPayload : "lib: 'libobjc.a.dylib'"
    note for Artifact : "name: 'HTTP Request'"
    note for Artifact : "value: URL + Headers + Body"
```

**Standard Payload Structure:**

| Field | Value | Description |
|-------|-------|-------------|
| `time` | `new Date()` | Timestamp of capture |
| `txnType` | `'HTTP POST'` | Transaction type identifier |
| `lib` | `'libobjc.a.dylib'` | Source library |
| `method` | Method signature | Intercepted Objective-C method |
| `artifact[0].name` | `'HTTP Request'` | Data type descriptor |
| `artifact[0].value` | Request string | Complete HTTP request data |
| `artifact[0].argSeq` | `1` | Argument sequence number |

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:74-86](), [scripts/iOS/HTTP/setHTTPBody.js:83-95]()

## Method-Specific Implementations

### NSURLConnection Start Monitoring

The `-[NSURLConnection start]` interceptor captures requests at the connection initiation point:

**Key Features:**
- Complete request metadata extraction
- Binary and text body handling
- Header enumeration and formatting
- Content-type specific processing

**Implementation Pattern:**
```javascript
// Method resolution and attachment
resolver.enumerateMatches('-[NSURLConnection start]', { ... });
Interceptor.attach(NSURLConnection_start.address, { onEnter: function(args) { ... } });
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:18-97]()

### NSMutableURLRequest HTTP Body Monitoring

The `-[NSMutableURLRequest setHTTPBody:]` interceptor captures request body modifications:

**Key Features:**
- HTTP body content extraction
- Request object property access
- Identical data formatting pipeline
- Same JSON payload structure

**Implementation Pattern:**
```javascript
// Method resolution and attachment
resolver.enumerateMatches('-[NSMutableURLRequest setHTTPBody:]', { ... });
Interceptor.attach(NSMutableURLRequest_setHTTPBody.address, { onEnter: function(args) { ... } });
```

Sources: [scripts/iOS/HTTP/setHTTPBody.js:34-105]()

## Performance Considerations

The network monitoring scripts are optimized for minimal performance impact:

**Optimization Strategies:**

| Strategy | Implementation | Benefit |
|----------|----------------|---------|
| onLeave Omission | Commented out `onLeave` callbacks | Reduced overhead |
| Selective Data Processing | Content-type based encoding decisions | Efficient processing |
| Direct Memory Access | `Memory.readUtf8String()` and `Memory.readByteArray()` | Fast data extraction |
| Conditional Formatting | Only process non-empty request data | Avoid unnecessary work |

**Performance Notes:**
- `onLeave` callbacks are intentionally omitted to reduce performance overhead
- Binary data processing only occurs when `multipart/form-data` content type is detected
- Empty or undefined request data is filtered out before JSON serialization

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:90-96](), [scripts/iOS/HTTP/setHTTPBody.js:98-104]()

---

# Page: Android Monitoring Scripts

# Android Monitoring Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/Crypto/Cipher.js](scripts/Android/Crypto/Cipher.js)
- [scripts/Android/Crypto/Hash.js](scripts/Android/Crypto/Hash.js)
- [scripts/Android/Database/DB.js](scripts/Android/Database/DB.js)
- [scripts/Android/FileSystem/Storage.js](scripts/Android/FileSystem/Storage.js)
- [scripts/Android/Network/HTTP.js](scripts/Android/Network/HTTP.js)
- [scripts/Android/SQLiteDatabase/SQLiteDatabase.js](scripts/Android/SQLiteDatabase/SQLiteDatabase.js)

</details>



This document covers the Android-specific JavaScript instrumentation scripts that provide runtime monitoring of security-critical APIs on Android applications. These scripts implement Frida-based hooks to intercept and log cryptographic operations, network traffic, database access, and file system operations.

For iOS-specific monitoring capabilities, see [iOS Monitoring Scripts](#6.1). For detailed coverage of specific Android monitoring domains, see [Cryptographic Operations](#6.2.1), [Network and Communication](#6.2.2), and [Data Storage and File System](#6.2.3).

## Architecture Overview

The Android monitoring scripts operate as JavaScript agents injected into target Android applications through the Frida dynamic instrumentation framework. Each script targets specific Android API classes and methods to intercept security-relevant operations.

```mermaid
graph TD
    subgraph "AppMon Core"
        APPMON["appmon.py<br/>Main Orchestrator"]
        FRIDA_SRV["Frida Server<br/>Device Agent"]
    end
    
    subgraph "Target Android App"
        APP_PROC["Application Process<br/>Dalvik/ART Runtime"]
        JAVA_APIS["Android Java APIs<br/>javax.crypto.*<br/>android.database.*<br/>java.security.*"]
    end
    
    subgraph "JavaScript Monitoring Scripts"
        CIPHER_JS["Cipher.js<br/>javax.crypto.Cipher hooks"]
        HASH_JS["Hash.js<br/>MessageDigest hooks"] 
        HTTP_JS["HTTP.js<br/>HttpURLConnection hooks"]
        SQLITE_JS["SQLiteDatabase.js<br/>SQLite operation hooks"]
        STORAGE_JS["Storage.js<br/>ContextWrapper hooks"]
        DB_JS["DB.js<br/>Database context hooks"]
    end
    
    subgraph "Data Collection"
        JSON_PAYLOAD["JSON Payloads<br/>Structured event data"]
        DB_STORAGE[("SQLite Database<br/>api_captures table")]
    end
    
    APPMON --> FRIDA_SRV
    FRIDA_SRV --> APP_PROC
    APP_PROC --> JAVA_APIS
    
    CIPHER_JS --> JAVA_APIS
    HASH_JS --> JAVA_APIS
    HTTP_JS --> JAVA_APIS
    SQLITE_JS --> JAVA_APIS
    STORAGE_JS --> JAVA_APIS
    DB_JS --> JAVA_APIS
    
    CIPHER_JS --> JSON_PAYLOAD
    HASH_JS --> JSON_PAYLOAD
    HTTP_JS --> JSON_PAYLOAD
    SQLITE_JS --> JSON_PAYLOAD
    STORAGE_JS --> JSON_PAYLOAD
    DB_JS --> JSON_PAYLOAD
    
    JSON_PAYLOAD --> DB_STORAGE
    DB_STORAGE --> APPMON
```

**Sources:** [scripts/Android/Crypto/Cipher.js:1-890](), [scripts/Android/Crypto/Hash.js:1-204](), [scripts/Android/Network/HTTP.js:1-114](), [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:1-1400](), [scripts/Android/FileSystem/Storage.js:1-71](), [scripts/Android/Database/DB.js:1-56]()

## Script Categories and Coverage

The Android monitoring scripts are organized into functional categories based on the Android APIs they target:

| Category | Script File | Primary Classes Monitored | Key Operations |
|----------|-------------|---------------------------|----------------|
| Cryptographic | `Cipher.js` | `javax.crypto.Cipher`, `java.security.SecureRandom` | `getInstance()`, `init()`, `doFinal()`, `setSeed()` |
| Cryptographic | `Hash.js` | `java.security.MessageDigest` | `digest()`, `update()` |
| Network | `HTTP.js` | `com.android.okhttp.internal.http.HttpURLConnectionImpl` | `getInputStream()`, `getOutputStream()` |
| Database | `SQLiteDatabase.js` | `android.database.sqlite.SQLiteDatabase` | `execSQL()`, `query()`, `insert()`, `openDatabase()` |
| Storage | `Storage.js` | `android.content.ContextWrapper` | `getCacheDir()`, `getDataDir()` |
| Database Context | `DB.js` | `android.content.ContextWrapper` | `openOrCreateDatabase()`, `databaseList()`, `deleteDatabase()` |

**Sources:** [scripts/Android/Crypto/Cipher.js:82-889](), [scripts/Android/Crypto/Hash.js:49-203](), [scripts/Android/Network/HTTP.js:25-113](), [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:49-1400](), [scripts/Android/FileSystem/Storage.js:19-71](), [scripts/Android/Database/DB.js:19-56]()

## Instrumentation Architecture

Each monitoring script follows a consistent pattern for intercepting Android API calls and generating structured event data:

```mermaid
graph LR
    subgraph "Java API Interception"
        API_CALL["Android API Call<br/>e.g. Cipher.init()"]
        FRIDA_HOOK["Frida Hook<br/>Method Override"]
        ORIG_METHOD["Original Method<br/>this.method.apply()"]
    end
    
    subgraph "Data Processing"
        EXTRACT["Data Extraction<br/>Arguments & Return Values"]
        NORMALIZE["Data Normalization<br/>byteArraytoHexString()<br/>normalizeInput()"]
        PAYLOAD["JSON Payload Construction<br/>Structured Artifacts"]
    end
    
    subgraph "Data Transmission"
        SEND_FUNC["send() Function<br/>Frida IPC"]
        APPMON_CORE["AppMon Core<br/>Flask Application"]
    end
    
    API_CALL --> FRIDA_HOOK
    FRIDA_HOOK --> EXTRACT
    EXTRACT --> NORMALIZE
    NORMALIZE --> PAYLOAD
    PAYLOAD --> SEND_FUNC
    SEND_FUNC --> APPMON_CORE
    FRIDA_HOOK --> ORIG_METHOD
    ORIG_METHOD --> API_CALL
```

**Sources:** [scripts/Android/Crypto/Cipher.js:87-105](), [scripts/Android/Crypto/Hash.js:52-82](), [scripts/Android/Network/HTTP.js:38-92]()

## Payload Structure and Data Format

All monitoring scripts generate standardized JSON payloads with consistent structure for event logging:

```mermaid
graph TD
    subgraph "Payload Header"
        TIME["time: new Date()"]
        TXN_TYPE["txnType: 'Crypto'|'HTTP'|'SQLiteDatabase'|'Storage'"]
        LIB["lib: Java class name"]
        METHOD["method: Intercepted method name"]
    end
    
    subgraph "Payload Body"
        ARTIFACTS["artifact: Array of data objects"]
        DATA_OBJ["Individual artifact:<br/>{name, value, argSeq}"]
    end
    
    subgraph "Data Processing Functions"
        BYTE_TO_HEX["byteArraytoHexString()<br/>Convert byte arrays to hex"]
        HEX_TO_ASCII["hexToAscii()<br/>Convert hex to ASCII"]
        NORMALIZE["normalizeInput()<br/>Standardize data formats"]
    end
    
    TIME --> ARTIFACTS
    TXN_TYPE --> ARTIFACTS  
    LIB --> ARTIFACTS
    METHOD --> ARTIFACTS
    ARTIFACTS --> DATA_OBJ
    
    BYTE_TO_HEX --> DATA_OBJ
    HEX_TO_ASCII --> DATA_OBJ
    NORMALIZE --> DATA_OBJ
```

**Sources:** [scripts/Android/Crypto/Cipher.js:90-103](), [scripts/Android/Crypto/Hash.js:58-80](), [scripts/Android/Network/HTTP.js:74-87](), [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:56-69]()

## Key Monitoring Areas

### Cryptographic Operations Monitoring

The cryptographic monitoring scripts target the Java Cryptography Architecture (JCA) APIs to capture encryption/decryption operations:

- **Cipher Operations**: `javax.crypto.Cipher` class methods including `getInstance()`, `init()`, and `doFinal()`
- **Message Digesting**: `java.security.MessageDigest` operations for hash computations
- **Secure Random**: `java.security.SecureRandom` seed operations

**Sources:** [scripts/Android/Crypto/Cipher.js:81-889](), [scripts/Android/Crypto/Hash.js:49-203]()

### Network Traffic Monitoring  

HTTP traffic monitoring focuses on OkHttp implementation classes commonly used in Android applications:

- **HTTP Connections**: `com.android.okhttp.internal.http.HttpURLConnectionImpl` and `com.android.okhttp.internal.huc.HttpURLConnectionImpl`
- **Request/Response Capture**: Complete HTTP request and response data including headers and body content
- **Stream Processing**: Input/output stream monitoring for data transmission

**Sources:** [scripts/Android/Network/HTTP.js:25-113]()

### Database and Storage Monitoring

Database monitoring covers both SQLite operations and Android context-based storage access:

- **SQLite Database Operations**: Direct `android.database.sqlite.SQLiteDatabase` method calls
- **Context-based Database Access**: `android.content.ContextWrapper` database methods
- **Storage Directory Access**: Cache and data directory retrieval operations

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:49-1400](), [scripts/Android/FileSystem/Storage.js:19-71](), [scripts/Android/Database/DB.js:19-56]()

## Method Overload Handling

Many Android monitoring scripts implement comprehensive overload coverage to handle all possible method signatures:

```mermaid
graph TD
    subgraph "Cipher.init() Overloads"
        INIT_0["init.overloads[0]<br/>opmode, cert_or_key, params_or_random"]
        INIT_1["init.overloads[1]<br/>Same pattern"]
        INIT_2["init.overloads[2]<br/>Same pattern"]
        INIT_N["init.overloads[N]<br/>Up to 8 overloads"]
    end
    
    subgraph "Common Implementation Pattern"
        EXTRACT_ARGS["Extract Arguments<br/>opmode, cert_or_key, params"]
        BUILD_PAYLOAD["Build JSON Payload<br/>Operation Mode, Key, Random Value"]
        SEND_DATA["send(JSON.stringify(send_data))"]
        CALL_ORIG["return this.init.overloads[N].apply()"]
    end
    
    INIT_0 --> EXTRACT_ARGS
    INIT_1 --> EXTRACT_ARGS  
    INIT_2 --> EXTRACT_ARGS
    INIT_N --> EXTRACT_ARGS
    
    EXTRACT_ARGS --> BUILD_PAYLOAD
    BUILD_PAYLOAD --> SEND_DATA
    BUILD_PAYLOAD --> CALL_ORIG
```

**Sources:** [scripts/Android/Crypto/Cipher.js:146-490](), [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:268-349]()

---

# Page: Cryptographic Operations

# Cryptographic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/Crypto/Cipher.js](scripts/Android/Crypto/Cipher.js)
- [scripts/Android/Crypto/Hash.js](scripts/Android/Crypto/Hash.js)

</details>



This section documents the Android cryptographic operations monitoring capabilities within AppMon's instrumentation framework. These scripts provide real-time visibility into cryptographic API usage, algorithm selection, key management, and data transformations performed by Android applications during runtime analysis.

For network-related cryptographic monitoring such as SSL/TLS operations, see [Network and Communication](#6.2.2). For monitoring cryptographic data storage operations, see [Data Storage and File System](#6.2.3).

## Monitoring Architecture

The cryptographic operations monitoring system uses Frida-based JavaScript instrumentation to hook into Android's Java Cryptography Architecture (JCA) APIs. The monitoring captures cryptographic operations in real-time and forwards structured data to the AppMon collection system.

### Cryptographic API Instrumentation Flow

```mermaid
flowchart TD
    subgraph "Android Application Runtime"
        APP["Android App"] --> CIPHER["javax.crypto.Cipher"]
        APP --> DIGEST["java.security.MessageDigest"]
        APP --> RANDOM["java.security.SecureRandom"]
    end
    
    subgraph "AppMon Instrumentation Layer"
        CIPHER_JS["Cipher.js"] --> CIPHER
        HASH_JS["Hash.js"] --> DIGEST
        CIPHER_JS --> RANDOM
    end
    
    subgraph "Method Interception"
        CIPHER_JS --> GET_INSTANCE["getInstance()"]
        CIPHER_JS --> INIT["init()"]
        CIPHER_JS --> DO_FINAL["doFinal()"]
        
        HASH_JS --> MD_DIGEST["digest()"]
        HASH_JS --> MD_UPDATE["update()"]
        CIPHER_JS --> SET_SEED["setSeed()"]
    end
    
    subgraph "Data Processing"
        GET_INSTANCE --> NORM["Data Normalization"]
        INIT --> NORM
        DO_FINAL --> NORM
        MD_DIGEST --> NORM
        MD_UPDATE --> NORM
        SET_SEED --> NORM
        
        NORM --> JSON_PAYLOAD["JSON Payload Creation"]
    end
    
    subgraph "AppMon Framework"
        JSON_PAYLOAD --> SEND_FUNC["send() Function"]
        SEND_FUNC --> APPMON_CORE["AppMon Core"]
        APPMON_CORE --> DATABASE["SQLite Database"]
    end
```

Sources: [scripts/Android/Crypto/Cipher.js:81-889](), [scripts/Android/Crypto/Hash.js:49-203]()

## Cipher Operations Monitoring

The `Cipher.js` script provides comprehensive monitoring of symmetric and asymmetric encryption operations through the `javax.crypto.Cipher` class. It captures all major cipher lifecycle events including instantiation, initialization, and data processing operations.

### Monitored Cipher Methods

| Method | Purpose | Captured Data |
|--------|---------|---------------|
| `getInstance()` | Cipher algorithm selection | Transformation string, provider details |
| `init()` | Cipher initialization | Operation mode, cryptographic keys, random values |
| `doFinal()` | Final encryption/decryption | Algorithm details, IV, block size, output data |

### Cipher Data Extraction Components

```mermaid
graph TB
    subgraph "Helper Functions"
        BYTE_TO_HEX["byteArraytoHexString()"]
        HEX_TO_ASCII["hexToAscii()"]
        NORMALIZE_INPUT["normalizeInput()"]
        GET_MODE["getMode()"]
        NORMALIZE_KEY["normalizeKey()"]
        GET_RANDOM["getRandomValue()"]
    end
    
    subgraph "Cipher Method Hooks"
        GET_INST_HOOK["getInstance() Hook"]
        INIT_HOOK["init() Hook"] 
        DO_FINAL_HOOK["doFinal() Hook"]
    end
    
    subgraph "Data Capture"
        ALGORITHM["Algorithm Detection"]
        OPERATION_MODE["Operation Mode"]
        KEY_MATERIAL["Key Material"]
        IV_DATA["Initialization Vector"]
        OUTPUT_DATA["Encrypted/Decrypted Data"]
    end
    
    GET_INST_HOOK --> ALGORITHM
    INIT_HOOK --> GET_MODE
    INIT_HOOK --> NORMALIZE_KEY
    INIT_HOOK --> GET_RANDOM
    DO_FINAL_HOOK --> BYTE_TO_HEX
    
    GET_MODE --> OPERATION_MODE
    NORMALIZE_KEY --> KEY_MATERIAL
    GET_RANDOM --> KEY_MATERIAL
    BYTE_TO_HEX --> IV_DATA
    BYTE_TO_HEX --> OUTPUT_DATA
```

Sources: [scripts/Android/Crypto/Cipher.js:21-79](), [scripts/Android/Crypto/Cipher.js:87-144](), [scripts/Android/Crypto/Cipher.js:146-492](), [scripts/Android/Crypto/Cipher.js:494-844]()

### Cipher Initialization Monitoring

The `init()` method monitoring captures critical security parameters during cipher setup. The script handles multiple overloads of the `init()` method to ensure comprehensive coverage of different initialization patterns.

**Key Data Points Captured:**
- **Operation Mode**: Determines if cipher is in ENCRYPT (1) or DECRYPT (2) mode via `getMode()` function
- **Key Material**: Extracts and normalizes cryptographic keys using `normalizeKey()` function
- **Random Values**: Captures initialization parameters and secure random seeds via `getRandomValue()`

The monitoring implementation covers 8 different `init()` overloads to handle various parameter combinations used by Android applications.

Sources: [scripts/Android/Crypto/Cipher.js:50-57](), [scripts/Android/Crypto/Cipher.js:70-79](), [scripts/Android/Crypto/Cipher.js:146-492]()

## Hash Operations Monitoring

The `Hash.js` script monitors message digest operations through the `java.security.MessageDigest` class, capturing hash algorithm usage and data processing patterns.

### MessageDigest Method Interception

```mermaid
flowchart LR
    subgraph "Application Calls"
        APP_UPDATE["app.update()"]
        APP_DIGEST["app.digest()"]
    end
    
    subgraph "MessageDigest Hooks"
        UPDATE_HOOK["update() Hook"]
        DIGEST_HOOK["digest() Hook"]
    end
    
    subgraph "Data Extraction"
        RAW_DATA["Raw Input Data"]
        ALGORITHM["Hash Algorithm"]
        DIGEST_OUTPUT["Hash Digest"]
    end
    
    subgraph "Processing Functions"
        UPDATE_INPUT["updateInput()"]
        BYTE_TO_HEX["byteArraytoHexString()"]
    end
    
    APP_UPDATE --> UPDATE_HOOK
    APP_DIGEST --> DIGEST_HOOK
    
    UPDATE_HOOK --> UPDATE_INPUT
    DIGEST_HOOK --> BYTE_TO_HEX
    
    UPDATE_INPUT --> RAW_DATA
    DIGEST_HOOK --> ALGORITHM
    BYTE_TO_HEX --> DIGEST_OUTPUT
```

Sources: [scripts/Android/Crypto/Hash.js:52-114](), [scripts/Android/Crypto/Hash.js:116-202]()

### Hash Data Processing

The hash monitoring system captures both incremental data updates and final digest computation:

**Update Operations**: Monitor calls to `update()` methods that feed data into the hash algorithm
- Handles 4 different overloads for various input types (byte arrays, ByteBuffers, etc.)
- Normalizes input data using `updateInput()` helper function
- Captures raw data before hashing for analysis

**Digest Operations**: Monitor final hash computation via `digest()` methods
- Captures the selected hash algorithm (MD5, SHA-1, SHA-256, etc.)
- Records the final hash digest in hexadecimal format
- Handles both parameterless and input-parameter variants

Sources: [scripts/Android/Crypto/Hash.js:38-47](), [scripts/Android/Crypto/Hash.js:19-28]()

## Data Capture Format

All cryptographic monitoring scripts use a standardized JSON payload format for data transmission to the AppMon framework. This ensures consistent data structure across different cryptographic operation types.

### Standard Payload Structure

```javascript
{
  "time": "2024-01-01T00:00:00.000Z",
  "txnType": "Crypto",
  "lib": "javax.crypto.Cipher",
  "method": "init",
  "artifact": [
    {
      "name": "Operation Mode",
      "value": "ENCRYPT",
      "argSeq": 0
    },
    {
      "name": "Key",
      "value": "a1b2c3d4...",
      "argSeq": 0
    }
  ]
}
```

### Payload Components

| Field | Purpose | Values |
|-------|---------|---------|
| `time` | Timestamp of operation | ISO 8601 format |
| `txnType` | Operation category | Always "Crypto" |
| `lib` | Java library class | `javax.crypto.Cipher`, `java.security.MessageDigest`, etc. |
| `method` | Specific method called | `getInstance`, `init`, `doFinal`, `digest`, `update`, `setSeed` |
| `artifact` | Array of captured data | Key-value pairs with operation-specific details |

Sources: [scripts/Android/Crypto/Cipher.js:90-103](), [scripts/Android/Crypto/Hash.js:58-80]()

## SecureRandom Monitoring

The cipher monitoring script also instruments `java.security.SecureRandom` operations to track entropy and seed management:

**Seed Monitoring**: Captures calls to `setSeed()` methods that initialize the random number generator
- Monitors both long-value and byte-array seed variants
- Records seed values for randomness analysis
- Tracks seed sources and patterns

This monitoring helps identify weak random number generation practices and provides visibility into cryptographic entropy sources used by applications.

Sources: [scripts/Android/Crypto/Cipher.js:846-888]()

## Integration with AppMon Framework

The cryptographic monitoring scripts integrate with the broader AppMon system through the `send()` function, which transmits captured data to the main orchestrator for storage and analysis. The data flows into AppMon's SQLite database where it can be queried and analyzed through the web interface.

The consistent `txnType: 'Crypto'` tagging allows the AppMon system to categorize and filter cryptographic events separately from other monitored operations like network traffic or file system access.

Sources: [scripts/Android/Crypto/Cipher.js:103](), [scripts/Android/Crypto/Hash.js:80]()

---

# Page: Network and Communication

# Network and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/Bluetooth/Bluetooth.js](scripts/Android/Bluetooth/Bluetooth.js)
- [scripts/Android/Database/DB.js](scripts/Android/Database/DB.js)
- [scripts/Android/FileSystem/Storage.js](scripts/Android/FileSystem/Storage.js)
- [scripts/Android/IPC/IPC.js](scripts/Android/IPC/IPC.js)
- [scripts/Android/Network/HTTP.js](scripts/Android/Network/HTTP.js)
- [scripts/Android/WebView/WebView.js](scripts/Android/WebView/WebView.js)

</details>



This document covers the Android network and communication monitoring capabilities within the AppMon framework. The monitoring scripts in this category capture HTTP traffic, WebView operations, and inter-process communication (IPC) activities during runtime analysis of Android applications.

For information about cryptographic operations monitoring, see [Cryptographic Operations](#6.2.1). For database and file system monitoring, see [Data Storage and File System](#6.2.3).

## Overview

The network and communication monitoring system consists of three primary components that instrument different aspects of Android application communication:

- **HTTP Traffic Monitoring**: Intercepts HTTP requests and responses through OkHttp library hooks
- **WebView Instrumentation**: Monitors web content loading, JavaScript execution, and authentication within WebViews
- **Inter-Process Communication Tracking**: Captures Intent broadcasts, activity launches, and service interactions

## HTTP Traffic Monitoring

### Architecture

The HTTP monitoring system hooks into Android's OkHttp implementation to capture network traffic at the URLConnection level.

**HTTP Traffic Interception Flow**

```mermaid
flowchart TD
    APP["Android Application"] --> OKHTTP["OkHttp Library"]
    OKHTTP --> URLCONN["HttpURLConnectionImpl"]
    URLCONN --> GETOUT["getOutputStream()"]
    URLCONN --> GETIN["getInputStream()"]
    
    GETOUT --> REQ_HOOK["Request Hook"]
    GETIN --> RESP_HOOK["Response Hook"]
    
    REQ_HOOK --> REQ_DATA["Request Data Capture"]
    RESP_HOOK --> RESP_DATA["Response Data Capture"]
    
    REQ_DATA --> JSON_REQ["JSON Payload"]
    RESP_DATA --> JSON_RESP["JSON Payload"]
    
    JSON_REQ --> APPMON["AppMon Backend"]
    JSON_RESP --> APPMON
    
    REQ_DATA --> REQ_DETAILS["• Headers\n• Body\n• Method\n• URL"]
    RESP_DATA --> RESP_DETAILS["• Headers\n• Body\n• Status"]
```

Sources: [scripts/Android/Network/HTTP.js:1-114]()

### Implementation Details

The HTTP monitoring is implemented in `HttpURLConnectionImpl` class hooks with fallback support for different OkHttp versions.

| Component | Class | Method | Purpose |
|-----------|--------|---------|---------|
| Request Capture | `HttpURLConnectionImpl` | `getOutputStream()` | Captures outgoing HTTP request headers and preparation |
| Response Capture | `HttpURLConnectionImpl` | `getInputStream()` | Captures incoming HTTP response headers and body |
| Header Processing | Various | `getHeaderFields()`, `getRequestProperties()` | Extracts HTTP headers from request/response |
| Body Reading | `BufferedReader` | `readLine()` | Streams response body content |

**HTTP Data Capture Structure**

```mermaid
graph TB
    subgraph "HTTP Request Flow"
        REQ_START["getOutputStream() called"]
        REQ_PROPS["Extract Request Properties"]
        REQ_HEADERS["Format Request Headers"]
        REQ_STORE["Store Request Data"]
    end
    
    subgraph "HTTP Response Flow"
        RESP_START["getInputStream() called"]
        RESP_HEADERS["Extract Response Headers"]
        RESP_BODY["Read Response Body"]
        RESP_FORMAT["Format Response Data"]
    end
    
    subgraph "Data Payload"
        JSON_STRUCT["JSON Structure"]
        PAYLOAD_HEADER["• time\n• txnType: 'HTTP'\n• lib: 'HttpURLConnectionImpl'\n• method: 'getInputStream'"]
        PAYLOAD_BODY["• Request/Response combined\n• URL and method\n• Headers and body"]
    end
    
    REQ_START --> REQ_PROPS --> REQ_HEADERS --> REQ_STORE
    RESP_START --> RESP_HEADERS --> RESP_BODY --> RESP_FORMAT
    REQ_STORE --> JSON_STRUCT
    RESP_FORMAT --> JSON_STRUCT
    JSON_STRUCT --> PAYLOAD_HEADER
    JSON_STRUCT --> PAYLOAD_BODY
```

Sources: [scripts/Android/Network/HTTP.js:38-92](), [scripts/Android/Network/HTTP.js:94-112]()

## WebView Instrumentation

### WebView Operations Monitoring

The WebView monitoring system captures all web-related activities within Android WebView components, including URL navigation, content loading, and JavaScript interactions.

**WebView Monitoring Coverage**

```mermaid
graph TD
    subgraph "WebView Class Hooks"
        WEBVIEW["android.webkit.WebView"]
        
        WEBVIEW --> LOAD_URL["loadUrl()"]
        WEBVIEW --> LOAD_DATA["loadData()"]
        WEBVIEW --> LOAD_BASE["loadDataWithBaseURL()"]
        WEBVIEW --> POST_URL["postUrl()"]
        WEBVIEW --> ADD_JS["addJavascriptInterface()"]
        WEBVIEW --> EVAL_JS["evaluateJavascript()"]
        WEBVIEW --> SAVE_PASS["savePassword()"]
        WEBVIEW --> SET_AUTH["setHttpAuthUsernamePassword()"]
        WEBVIEW --> GET_AUTH["getHttpAuthUsernamePassword()"]
        WEBVIEW --> POST_MSG["postWebMessage()"]
    end
    
    subgraph "Captured Data"
        URL_DATA["URL Navigation Data"]
        JS_DATA["JavaScript Execution Data"]
        AUTH_DATA["Authentication Data"]
        MSG_DATA["Web Messaging Data"]
    end
    
    LOAD_URL --> URL_DATA
    LOAD_DATA --> URL_DATA
    LOAD_BASE --> URL_DATA
    POST_URL --> URL_DATA
    
    ADD_JS --> JS_DATA
    EVAL_JS --> JS_DATA
    
    SAVE_PASS --> AUTH_DATA
    SET_AUTH --> AUTH_DATA
    GET_AUTH --> AUTH_DATA
    
    POST_MSG --> MSG_DATA
```

Sources: [scripts/Android/WebView/WebView.js:46-455]()

### WebView Security Monitoring

The WebView hooks capture security-sensitive operations that could indicate potential vulnerabilities or malicious behavior.

| Operation | Security Concern | Captured Data |
|-----------|------------------|---------------|
| `addJavascriptInterface()` | JavaScript bridge exposure | Object reference, interface name |
| `evaluateJavascript()` | Dynamic script execution | JavaScript code content |
| `savePassword()` | Credential storage | Host, username, password |
| `setHttpAuthUsernamePassword()` | HTTP authentication | Host, realm, credentials |
| `loadDataWithBaseURL()` | Content injection | Base URL, data content, MIME type |

Sources: [scripts/Android/WebView/WebView.js:199-230](), [scripts/Android/WebView/WebView.js:324-413]()

## Inter-Process Communication (IPC)

### IPC Components Architecture

The IPC monitoring system hooks into the Android Context system to track component interactions and Intent-based communications.

**IPC Monitoring System**

```mermaid
graph TB
    subgraph "ContextWrapper Hooks"
        CONTEXT["android.content.ContextWrapper"]
        
        CONTEXT --> SEND_BCAST["sendBroadcast()"]
        CONTEXT --> SEND_STICKY["sendStickyBroadcast()"]
        CONTEXT --> START_ACT["startActivity()"]
        CONTEXT --> START_SVC["startService()"]
        CONTEXT --> STOP_SVC["stopService()"]
        CONTEXT --> REG_REC["registerReceiver()"]
    end
    
    subgraph "Intent Analysis"
        INTENT_STR["Intent String"]
        INTENT_EXTRAS["Intent Extras"]
        INTENT_FLAGS["Intent Flags"]
        PERMISSIONS["Permissions"]
    end
    
    subgraph "Component Types"
        BROADCAST["Broadcast Messages"]
        ACTIVITIES["Activity Launches"]
        SERVICES["Service Operations"]
        RECEIVERS["Receiver Registration"]
    end
    
    SEND_BCAST --> BROADCAST
    SEND_STICKY --> BROADCAST
    START_ACT --> ACTIVITIES
    START_SVC --> SERVICES
    STOP_SVC --> SERVICES
    REG_REC --> RECEIVERS
    
    BROADCAST --> INTENT_STR
    ACTIVITIES --> INTENT_STR
    SERVICES --> INTENT_STR
    
    INTENT_STR --> INTENT_EXTRAS
    INTENT_EXTRAS --> INTENT_FLAGS
    INTENT_FLAGS --> PERMISSIONS
```

Sources: [scripts/Android/IPC/IPC.js:17-257]()

### IPC Data Capture Details

The IPC monitoring captures comprehensive details about inter-component communications:

**Broadcast Operations**
- `sendBroadcast()`: Regular broadcast messages with optional receiver permissions
- `sendStickyBroadcast()`: Persistent broadcast messages that remain after sending

**Component Lifecycle Operations**
- `startActivity()`: Activity launches with Intent data and optional Bundle parameters
- `startService()`: Service startup operations
- `stopService()`: Service shutdown operations

**Intent Data Structure**
Each IPC operation captures:
- Intent string representation via `toString()`
- Intent extras Bundle via `getExtras()`
- Intent flags via `getFlags()`
- Receiver permissions (where applicable)

Sources: [scripts/Android/IPC/IPC.js:22-104](), [scripts/Android/IPC/IPC.js:146-221]()

## Data Flow and Integration

### Common Monitoring Pattern

All network and communication monitoring scripts follow a standardized data capture and reporting pattern:

**Monitoring Script Data Flow**

```mermaid
flowchart LR
    subgraph "Instrumentation Layer"
        JAVA_HOOK["Java.perform()"]
        CLASS_HOOK["Class Hook"]
        METHOD_HOOK["Method Override"]
    end
    
    subgraph "Data Capture"
        EXTRACT["Extract Arguments"]
        FORMAT["Format Data"]
        TIMESTAMP["Add Timestamp"]
    end
    
    subgraph "Payload Structure"
        JSON_HEADER["JSON Header"]
        JSON_BODY["JSON Body"]
        ARTIFACT_ARRAY["Artifact Array"]
    end
    
    subgraph "Transmission"
        STRINGIFY["JSON.stringify()"]
        SEND_FUNC["send() function"]
        APPMON_BACKEND["AppMon Backend"]
    end
    
    JAVA_HOOK --> CLASS_HOOK --> METHOD_HOOK
    METHOD_HOOK --> EXTRACT --> FORMAT --> TIMESTAMP
    TIMESTAMP --> JSON_HEADER --> JSON_BODY --> ARTIFACT_ARRAY
    ARTIFACT_ARRAY --> STRINGIFY --> SEND_FUNC --> APPMON_BACKEND
```

Sources: [scripts/Android/Network/HTTP.js:74-87](), [scripts/Android/IPC/IPC.js:27-55](), [scripts/Android/WebView/WebView.js:51-64]()

### Integration with AppMon Core

The captured network and communication data integrates with the main AppMon system through the standardized JSON payload format and the global `send()` function that transmits data to the Flask backend for storage and analysis.

Sources: [scripts/Android/Network/HTTP.js:87](), [scripts/Android/IPC/IPC.js:55](), [scripts/Android/WebView/WebView.js:64]()

---

# Page: Data Storage and File System

# Data Storage and File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/FileSystem/IO.js](scripts/Android/FileSystem/IO.js)
- [scripts/Android/SQLiteDatabase/SQLiteDatabase.js](scripts/Android/SQLiteDatabase/SQLiteDatabase.js)
- [scripts/Android/Syscall/libc.js](scripts/Android/Syscall/libc.js)

</details>



## Purpose and Scope

This document covers the Android data storage and file system monitoring capabilities within the AppMon framework. These monitoring scripts instrument SQLite database operations, file system access, and low-level system calls to provide comprehensive visibility into an application's storage behavior.

For network and communication monitoring, see [Network and Communication](#6.2.2). For cryptographic operations monitoring, see [Cryptographic Operations](#6.2.1).

## Architecture Overview

The data storage and file system monitoring system consists of three primary JavaScript instrumentation modules that hook into different layers of the Android storage stack:

```mermaid
graph TB
    subgraph "AppMon Core"
        MAIN["appmon.py"]
        DB[("SQLite Database<br/>api_captures")]
    end
    
    subgraph "Frida JavaScript Agents"
        SQLITE["SQLiteDatabase.js<br/>Database Operations"]
        FILEIO["IO.js<br/>File I/O Operations"] 
        SYSCALL["libc.js<br/>System Calls"]
    end
    
    subgraph "Android System Layers"
        SQLITEDB["android.database.sqlite.SQLiteDatabase"]
        CONTEXTWRAPPER["android.content.ContextWrapper"]
        LIBC["libc.so"]
    end
    
    subgraph "Target Android App"
        APP["Application Code"]
    end
    
    APP --> SQLITEDB
    APP --> CONTEXTWRAPPER
    APP --> LIBC
    
    SQLITE --> SQLITEDB
    FILEIO --> CONTEXTWRAPPER
    SYSCALL --> LIBC
    
    SQLITE --> MAIN
    FILEIO --> MAIN
    SYSCALL --> MAIN
    
    MAIN --> DB
```

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:1-1581](), [scripts/Android/FileSystem/IO.js:1-110](), [scripts/Android/Syscall/libc.js:1-181]()

## Database Operations Monitoring

The `SQLiteDatabase.js` script provides comprehensive monitoring of Android SQLite operations by hooking into the `android.database.sqlite.SQLiteDatabase` class. It captures all major database interactions including queries, insertions, updates, and database management operations.

### Monitored Database Methods

| Method Category | Methods | Purpose |
|-----------------|---------|---------|
| Query Operations | `query`, `rawQuery`, `queryWithFactory`, `rawQueryWithFactory` | SELECT statements and result retrieval |
| Data Modification | `insert`, `insertOrThrow`, `insertWithOnConflict`, `update`, `updateWithOnConflict` | INSERT and UPDATE operations |
| SQL Execution | `execSQL`, `compileStatement`, `validateSql` | Direct SQL execution and preparation |
| Database Management | `openDatabase`, `openOrCreateDatabase`, `getPath`, `create` | Database lifecycle management |

### Database Monitoring Flow

```mermaid
graph LR
    subgraph "Application Layer"
        APP_CODE["Application<br/>Database Calls"]
    end
    
    subgraph "SQLiteDatabase.js Hooks"
        EXEC_SQL["execSQL<br/>Lines 54-109"]
        INSERT["insert<br/>Lines 139-177"]
        QUERY["query<br/>Lines 430-898"]
        UPDATE["update<br/>Lines 1419-1467"]
        OPEN_DB["openDatabase<br/>Lines 269-350"]
        GET_PATH["getPath<br/>Lines 113-135"]
    end
    
    subgraph "Data Capture"
        PAYLOAD["JSON Payload<br/>txnType: 'SQLiteDatabase'"]
        CURSOR_DATA["Cursor Data<br/>Column Names & Values"]
    end
    
    APP_CODE --> EXEC_SQL
    APP_CODE --> INSERT
    APP_CODE --> QUERY
    APP_CODE --> UPDATE
    APP_CODE --> OPEN_DB
    APP_CODE --> GET_PATH
    
    EXEC_SQL --> PAYLOAD
    INSERT --> PAYLOAD
    QUERY --> PAYLOAD
    QUERY --> CURSOR_DATA
    UPDATE --> PAYLOAD
    OPEN_DB --> PAYLOAD
    GET_PATH --> PAYLOAD
    
    PAYLOAD --> SEND["send() to AppMon"]
    CURSOR_DATA --> SEND
```

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:50-1581]()

### Query Result Processing

The database monitoring script includes sophisticated cursor processing that extracts both column metadata and actual data values from query results:

```mermaid
graph TD
    CURSOR["Cursor Object<br/>from Query"]
    
    GET_COLUMNS["getColumnCount()<br/>getColumnName()"]
    MOVE_FIRST["moveToFirst()"]
    
    CURSOR --> GET_COLUMNS
    CURSOR --> MOVE_FIRST
    
    GET_COLUMNS --> COLUMN_LOOP["For each column<br/>Lines 522-544"]
    MOVE_FIRST --> COLUMN_LOOP
    
    COLUMN_LOOP --> CHECK_NULL["isNull(i)"]
    CHECK_NULL --> TRY_STRING["getString()<br/>Lines 527-528"]
    CHECK_NULL --> TRY_BLOB["getBlob()<br/>Lines 530-533"]
    
    TRY_STRING --> OUTPUT["queryOutput String"]
    TRY_BLOB --> NORMALIZE["normalize()<br/>Lines 29-38"]
    NORMALIZE --> OUTPUT
    
    OUTPUT --> ARTIFACT["artifact.push()<br/>Returned Columns"]
```

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:518-548](), [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:29-38]()

## File System Access Monitoring

The `IO.js` script monitors file operations through the `android.content.ContextWrapper` class, which provides the primary interface for Android applications to access private file storage.

### Monitored File Operations

| Method | Purpose | Data Captured |
|--------|---------|---------------|
| `openFileInput` | Read access to app private files | File name |
| `openFileOutput` | Write access to app private files | File name, output mode |
| `deleteFile` | File deletion operations | File name |

### File I/O Monitoring Implementation

```mermaid
graph TB
    subgraph "ContextWrapper Hooks"
        OPEN_INPUT["openFileInput<br/>Lines 24-48"]
        OPEN_OUTPUT["openFileOutput<br/>Lines 52-81"] 
        DELETE["deleteFile<br/>Lines 85-105"]
    end
    
    subgraph "Payload Structure"
        HEADER["txnType: 'File I/O'<br/>lib: 'android.content.ContextWrapper'"]
        FILENAME["artifact: fileName"]
        MODE["artifact: mode (output only)"]
    end
    
    subgraph "Error Handling"
        EXCEPTION["FileNotFoundException<br/>for missing files"]
    end
    
    OPEN_INPUT --> HEADER
    OPEN_OUTPUT --> HEADER
    DELETE --> HEADER
    
    OPEN_INPUT --> FILENAME
    OPEN_OUTPUT --> FILENAME
    OPEN_OUTPUT --> MODE
    DELETE --> FILENAME
    
    OPEN_INPUT --> EXCEPTION
```

**Sources:** [scripts/Android/FileSystem/IO.js:22-106]()

## System Call Monitoring

The `libc.js` script monitors low-level file system operations by intercepting native system calls in `libc.so`. This provides visibility into file permission and ownership changes that occur below the Java layer.

### Monitored System Calls

| System Call | Purpose | Parameters Captured |
|-------------|---------|-------------------|
| `chmod` | Change file permissions | Pathname, mode |
| `fchmod` | Change file permissions by descriptor | File descriptor, mode |
| `chown` | Change file ownership | Pathname, owner, group |

### System Call Interception Architecture

```mermaid
graph LR
    subgraph "Native Layer"
        LIBC["libc.so<br/>System Library"]
    end
    
    subgraph "Frida Interceptors"
        CHMOD_INT["chmod Interceptor<br/>Lines 47-86"]
        FCHMOD_INT["fchmod Interceptor<br/>Lines 90-129"]
        CHOWN_INT["chown Interceptor<br/>Lines 133-180"]
    end
    
    subgraph "Data Extraction"
        ON_ENTER["onEnter:<br/>Capture Arguments"]
        ON_LEAVE["onLeave:<br/>Capture Return Value"]
    end
    
    subgraph "Payload Generation"
        SYSCALL_PAYLOAD["txnType: 'syscall'<br/>lib: 'libc.so'"]
        STATUS["Status: Success/Error<br/>Based on return value"]
    end
    
    LIBC --> CHMOD_INT
    LIBC --> FCHMOD_INT  
    LIBC --> CHOWN_INT
    
    CHMOD_INT --> ON_ENTER
    CHMOD_INT --> ON_LEAVE
    FCHMOD_INT --> ON_ENTER
    FCHMOD_INT --> ON_LEAVE
    CHOWN_INT --> ON_ENTER
    CHOWN_INT --> ON_LEAVE
    
    ON_ENTER --> SYSCALL_PAYLOAD
    ON_LEAVE --> STATUS
    STATUS --> SYSCALL_PAYLOAD
```

**Sources:** [scripts/Android/Syscall/libc.js:47-180]()

## Data Payload Structure

All monitoring scripts follow a consistent JSON payload structure for sending captured data to the AppMon core system:

### Common Payload Format

```mermaid
graph TB
    PAYLOAD["JSON Payload"]
    
    subgraph "Header Fields"
        TIME["time: new Date()"]
        TXN_TYPE["txnType: Operation Category"]
        LIB["lib: Target Library/Class"]
        METHOD["method: Hooked Method Name"]
    end
    
    subgraph "Body Structure"
        ARTIFACT_ARRAY["artifact: []"]
        ARTIFACT_ITEM["Individual Artifact:<br/>{name, value, argSeq}"]
    end
    
    PAYLOAD --> TIME
    PAYLOAD --> TXN_TYPE
    PAYLOAD --> LIB
    PAYLOAD --> METHOD
    PAYLOAD --> ARTIFACT_ARRAY
    
    ARTIFACT_ARRAY --> ARTIFACT_ITEM
```

### Transaction Types by Script

| Script | txnType Value | Library Target |
|--------|---------------|----------------|
| SQLiteDatabase.js | `'SQLiteDatabase'` | `'android.database.sqlite.SQLiteDatabase'` |
| IO.js | `'File I/O'` | `'android.content.ContextWrapper'` |
| libc.js | `'syscall'` | `'libc.so'` |

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:57-69](), [scripts/Android/FileSystem/IO.js:27-39](), [scripts/Android/Syscall/libc.js:55-67]()

## Integration with AppMon Core

The monitoring scripts send captured data to the AppMon core system using Frida's `send()` function. This data flows through the main orchestrator and is stored in the SQLite database for analysis and reporting.

### Data Flow Integration

```mermaid
graph TB
    subgraph "JavaScript Agents"
        DB_SCRIPT["SQLiteDatabase.js<br/>send(JSON.stringify)"]
        IO_SCRIPT["IO.js<br/>send(JSON.stringify)"]
        SYS_SCRIPT["libc.js<br/>send(JSON.stringify)"]
    end
    
    subgraph "Frida Bridge"
        FRIDA_SEND["Frida send() Function"]
    end
    
    subgraph "AppMon Core"
        ORCHESTRATOR["appmon.py<br/>Message Handler"]
        API_CAPTURES["api_captures Table<br/>SQLite Database"]
    end
    
    DB_SCRIPT --> FRIDA_SEND
    IO_SCRIPT --> FRIDA_SEND
    SYS_SCRIPT --> FRIDA_SEND
    
    FRIDA_SEND --> ORCHESTRATOR
    ORCHESTRATOR --> API_CAPTURES
    
    API_CAPTURES --> WEB_UI["Web Interface<br/>Real-time Monitoring"]
```

The captured storage and file system data becomes part of the comprehensive security analysis provided by the AppMon framework, enabling security researchers to understand how applications handle sensitive data persistence and file system interactions.

**Sources:** [scripts/Android/SQLiteDatabase/SQLiteDatabase.js:69](), [scripts/Android/FileSystem/IO.js:41](), [scripts/Android/Syscall/libc.js:84]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [ipa_installer/build.sh](ipa_installer/build.sh)
- [ipa_installer/release/FridaGadget.dylib](ipa_installer/release/FridaGadget.dylib)

</details>



This section covers the build processes, development environment setup, continuous integration workflows, and contribution guidelines for the AppMon framework. It provides technical details for developers who want to contribute to the project or set up their own development environment.

For information about the core AppMon architecture and components, see [Core Architecture](#3). For details about application preparation tools that utilize these build processes, see [Application Preparation](#4).

## Build and Development Setup

The AppMon framework requires a comprehensive development environment with platform-specific tools for iOS and Android application modification. The build system automates the installation and configuration of external dependencies required for dynamic instrumentation and application repackaging.

### iOS Development Environment Setup

The iOS build process is primarily handled through the build script located at [ipa_installer/build.sh:1-17](). This script establishes the complete toolchain required for iOS application modification and deployment.

```mermaid
flowchart TD
    START["build.sh execution"]
    MKDIR["mkdir apps"]
    FRIDA_DL["Download Frida Gadget"]
    FRIDA_EXTRACT["Extract FridaGadget.dylib"]
    
    subgraph "Tool Installation"
        APPLESIGN["Clone node-applesign"]
        APPLESIGN_BUILD["npm install node-applesign"]
        IOS_DEPLOY["npm install -g ios-deploy"]
        OPTOOL_CLONE["Clone optool repository"]
        OPTOOL_DEPS["Update optool submodules"]
        COREPARSE["Clone CoreParse dependency"]
        OPTOOL_BUILD["xcodebuild optool project"]
        IDEVICE["brew install ideviceinstaller"]
    end
    
    START --> MKDIR
    MKDIR --> FRIDA_DL
    FRIDA_DL --> FRIDA_EXTRACT
    FRIDA_EXTRACT --> APPLESIGN
    APPLESIGN --> APPLESIGN_BUILD
    APPLESIGN_BUILD --> IOS_DEPLOY
    IOS_DEPLOY --> OPTOOL_CLONE
    OPTOOL_CLONE --> OPTOOL_DEPS
    OPTOOL_DEPS --> COREPARSE
    COREPARSE --> OPTOOL_BUILD
    OPTOOL_BUILD --> IDEVICE
```

**iOS Build Dependencies and Process**

The build script performs the following operations in sequence:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Create `apps` directory | Workspace for application processing |
| 2 | Download latest Frida gadget | Dynamic instrumentation library for iOS |
| 3 | Clone `node-applesign` at commit `095a38c7` | Code signing and IPA modification |
| 4 | Install `ios-deploy` globally | iOS application deployment to devices |
| 5 | Clone `optool` with submodules | Mach-O binary manipulation tool |
| 6 | Build `optool` with Xcode | Compile binary modification utilities |
| 7 | Install `ideviceinstaller` via Homebrew | iOS device communication |

The script specifically targets the Frida gadget for iOS universal architecture and ensures reproducible builds by pinning specific commit hashes for critical dependencies like `node-applesign` and `CoreParse`.

**Key Build Components:**

- **FridaGadget.dylib**: Downloaded from the latest Frida release and renamed for consistency [ipa_installer/build.sh:4-8]()
- **node-applesign**: Pinned to commit `095a38c7ab629b9103f68872b79ef53d68cb6291` [ipa_installer/build.sh:9]()
- **optool**: Built from source with modified SDK settings for compatibility [ipa_installer/build.sh:15-16]()

Sources: [ipa_installer/build.sh:1-17]()

## Continuous Integration

The AppMon project implements automated code quality analysis through GitHub Actions workflows. The continuous integration system focuses on security analysis and code quality assurance for both Python and JavaScript components.

### CodeQL Analysis Workflow

The primary CI pipeline is defined in [.github/workflows/codeql-analysis.yml:1-72]() and provides comprehensive static analysis capabilities.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Push to master branch"]
        PR["Pull request to master"]
        SCHEDULE["Weekly schedule (Tuesdays 21:00)"]
    end
    
    subgraph "GitHub Actions Workflow"
        CHECKOUT["actions/checkout@v2"]
        HEAD_CHECK["Conditional: git checkout HEAD^2"]
        CODEQL_INIT["github/codeql-action/init@v1"]
        AUTOBUILD["github/codeql-action/autobuild@v1"]
        ANALYSIS["github/codeql-action/analyze@v1"]
    end
    
    subgraph "Language Matrix"
        JS_ANALYSIS["JavaScript Analysis"]
        PY_ANALYSIS["Python Analysis"]
    end
    
    subgraph "Analysis Scope"
        SECURITY["Security vulnerability detection"]
        QUALITY["Code quality assessment"]
        PATTERNS["Pattern analysis"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    SCHEDULE --> CHECKOUT
    
    CHECKOUT --> HEAD_CHECK
    HEAD_CHECK --> CODEQL_INIT
    CODEQL_INIT --> JS_ANALYSIS
    CODEQL_INIT --> PY_ANALYSIS
    JS_ANALYSIS --> AUTOBUILD
    PY_ANALYSIS --> AUTOBUILD
    AUTOBUILD --> ANALYSIS
    
    ANALYSIS --> SECURITY
    ANALYSIS --> QUALITY
    ANALYSIS --> PATTERNS
```

**Workflow Configuration Details:**

The CodeQL workflow operates with the following specifications:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Trigger Events** | `push`, `pull_request`, `schedule` | Comprehensive coverage of code changes |
| **Target Branch** | `master` | Primary development branch protection |
| **Schedule** | `0 21 * * 2` (Tuesdays 9 PM UTC) | Regular security scanning |
| **Languages** | `['javascript', 'python']` | Core AppMon technologies |
| **Runner** | `ubuntu-latest` | Standardized build environment |

**Workflow Steps:**

1. **Repository Checkout**: Uses `actions/checkout@v2` with `fetch-depth: 2` for PR analysis [.github/workflows/codeql-analysis.yml:33-37]()
2. **PR Head Checkout**: Conditional step for pull request events [.github/workflows/codeql-analysis.yml:41-42]()
3. **CodeQL Initialization**: Configures analysis for JavaScript and Python [.github/workflows/codeql-analysis.yml:45-48]()
4. **Autobuild**: Automatic dependency resolution and build [.github/workflows/codeql-analysis.yml:56-57]()
5. **Security Analysis**: Comprehensive vulnerability and quality assessment [.github/workflows/codeql-analysis.yml:70-71]()

The workflow includes provisions for custom queries and manual build processes if the autobuild fails, ensuring flexibility for complex build requirements [.github/workflows/codeql-analysis.yml:49-68]().

Sources: [.github/workflows/codeql-analysis.yml:1-72]()

### Development Workflow Integration

The CI system integrates with the broader AppMon development workflow by providing automated quality gates for code contributions. The matrix strategy ensures both the Python backend components and JavaScript instrumentation scripts undergo thorough analysis.

```mermaid
graph LR
    subgraph "Development Process"
        DEV["Developer Contribution"]
        PR_CREATE["Create Pull Request"]
        CI_TRIGGER["CodeQL Analysis Triggered"]
        REVIEW["Code Review Process"]
        MERGE["Merge to Master"]
    end
    
    subgraph "Quality Gates"
        JS_GATE["JavaScript Security Analysis"]
        PY_GATE["Python Security Analysis"]
        BUILD_GATE["Autobuild Verification"]
    end
    
    subgraph "Scheduled Maintenance"
        WEEKLY["Weekly Security Scan"]
        VULNS["Vulnerability Detection"]
        ALERTS["Security Alerts"]
    end
    
    DEV --> PR_CREATE
    PR_CREATE --> CI_TRIGGER
    CI_TRIGGER --> JS_GATE
    CI_TRIGGER --> PY_GATE
    CI_TRIGGER --> BUILD_GATE
    JS_GATE --> REVIEW
    PY_GATE --> REVIEW
    BUILD_GATE --> REVIEW
    REVIEW --> MERGE
    
    MERGE --> WEEKLY
    WEEKLY --> VULNS
    VULNS --> ALERTS
```

The continuous integration system ensures that all code modifications to the AppMon framework undergo security analysis before integration, maintaining the integrity of the dynamic instrumentation capabilities and protecting against potential vulnerabilities in the codebase.

Sources: [.github/workflows/codeql-analysis.yml:8-15](), [.github/workflows/codeql-analysis.yml:22-29]()

---

# Page: Build and Development Setup

# Build and Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ipa_installer/build.sh](ipa_installer/build.sh)
- [ipa_installer/release/FridaGadget.dylib](ipa_installer/release/FridaGadget.dylib)
- [requirements.txt](requirements.txt)

</details>



This document covers the development environment setup, build processes, and tool dependencies required for contributing to the AppMon framework. It provides detailed instructions for setting up a complete development environment capable of building, modifying, and extending AppMon's mobile application security analysis capabilities.

For information about installation and runtime dependencies for end users, see [Installation and Dependencies](#2.1). For details about the continuous integration pipeline and automated testing, see [Continuous Integration](#7.2).

## Prerequisites and System Requirements

AppMon development requires a mixed-platform environment to support iOS, Android, and macOS application analysis. The development setup varies significantly based on the target platforms you intend to support.

### Core Development Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.6+ | Core framework runtime |
| Node.js | Latest LTS | iOS toolchain dependencies |
| Xcode | Latest stable | iOS code signing and deployment |
| Android SDK | API Level 28+ | Android application building |
| Git | Latest | Source code management |
| Homebrew | Latest (macOS) | Package management |

### Platform-Specific Requirements

**iOS Development:**
- macOS system (required for Xcode)
- Valid Apple Developer certificates
- iOS device or simulator access

**Android Development:**
- Java Development Kit (JDK) 8 or 11
- Android Studio or standalone SDK tools
- Android Debug Bridge (ADB)

Sources: [ipa_installer/build.sh:9-17]()

## Python Environment Setup

AppMon uses a specific set of Python dependencies defined in the requirements file. The framework is built around Flask for the web interface and Frida for dynamic instrumentation.

### Dependency Installation

```bash
pip install -r requirements.txt
```

### Core Dependencies Analysis

```mermaid
graph TD
    subgraph "Web Framework Stack"
        Flask["Flask==1.0.2"]
        Jinja2["Jinja2==2.10.1"]
        Werkzeug["Werkzeug==0.15.3"]
        MarkupSafe["MarkupSafe==1.0"]
        Click["Click==7.0"]
        itsdangerous["itsdangerous==0.24"]
    end
    
    subgraph "Dynamic Instrumentation"
        Frida["frida==12.2.6"]
    end
    
    subgraph "Database Layer"
        dataset["dataset==1.3.2"]
        SQLAlchemy["SQLAlchemy==1.3.0"]
        alembic["alembic==1.0.0"]
    end
    
    subgraph "Utility Libraries"
        termcolor["termcolor==1.1.0"]
        chardet["chardet==3.0.4"]
        htmlentities["htmlentities==0.2.1"]
        six["six==1.11.0"]
        python_dateutil["python-dateutil==2.7.3"]
    end
    
    subgraph "Data Processing"
        banal["banal==0.3.7"]
        normality["normality==0.6.1"]
        python_editor["python-editor==1.0.3"]
        Mako["Mako==1.0.7"]
    end
    
    Flask --> Jinja2
    Flask --> Werkzeug
    Flask --> MarkupSafe
    Flask --> Click
    Flask --> itsdangerous
    
    dataset --> SQLAlchemy
    alembic --> SQLAlchemy
    alembic --> Mako
    
    python_dateutil --> six
```

**Development Environment Dependencies**

The core dependencies serve specific architectural purposes:

- **Flask Stack**: Provides the web interface for `appmon.py` and `viewreport.py`
- **Frida**: Enables dynamic instrumentation across all monitoring scripts
- **dataset/SQLAlchemy**: Powers the database abstraction layer for API capture storage
- **Utility Libraries**: Support text processing, date handling, and terminal output formatting

Sources: [requirements.txt:1-20]()

## iOS Development Tools Setup

iOS application preparation requires a complex toolchain for IPA modification, code signing, and Frida gadget injection. The build script automates the installation of these dependencies.

### iOS Toolchain Installation

```mermaid
flowchart TD
    start["build.sh execution"]
    
    subgraph "Frida Gadget Setup"
        download_frida["Download latest frida-gadget-ios-universal.dylib"]
        extract_frida["Extract and rename to FridaGadget.dylib"]
    end
    
    subgraph "Code Signing Tools"
        clone_applesign["Clone node-applesign repository"]
        checkout_applesign["Checkout commit 095a38c7ab629b9103f68872b79ef53d68cb6291"]
        install_applesign["npm install dependencies"]
    end
    
    subgraph "iOS Deployment Tools"
        install_ios_deploy["npm install -g ios-deploy"]
        install_ideviceinstaller["brew install ideviceinstaller"]
    end
    
    subgraph "Binary Modification Tools"
        clone_optool["Clone optool repository"]
        setup_coreparse["Setup CoreParse submodule"]
        checkout_coreparse["Checkout CoreParse commit 1be510abdfffb33544272cd2ce82d4b0b3260723"]
        build_optool["xcodebuild -project optool.xcodeproj"]
        install_optool["Copy optool binary to bin/"]
    end
    
    start --> download_frida
    download_frida --> extract_frida
    extract_frida --> clone_applesign
    clone_applesign --> checkout_applesign
    checkout_applesign --> install_applesign
    install_applesign --> install_ios_deploy
    install_ios_deploy --> clone_optool
    clone_optool --> setup_coreparse
    setup_coreparse --> checkout_coreparse
    checkout_coreparse --> build_optool
    build_optool --> install_optool
    install_optool --> install_ideviceinstaller
```

**Tool Dependencies Breakdown**

| Tool | Version | Purpose |
|------|---------|---------|
| `FridaGadget.dylib` | Latest from GitHub | Runtime instrumentation library |
| `node-applesign` | commit `095a38c7` | IPA code signing and certificate management |
| `ios-deploy` | Latest npm | iOS application deployment |
| `optool` | Built from source | Mach-O binary modification |
| `ideviceinstaller` | Latest brew | iOS device application installation |

### Build Script Execution

The iOS development environment is configured by running:

```bash
cd ipa_installer
chmod +x build.sh
./build.sh
```

**Critical Build Steps:**

1. **Frida Gadget Download**: Fetches the latest iOS universal Frida gadget from GitHub releases
2. **Dependency Pinning**: Uses specific commits for `node-applesign` and `CoreParse` to ensure reproducible builds
3. **Xcode Project Modification**: Updates SDK root path for macOS compatibility
4. **Binary Compilation**: Builds `optool` for Mach-O manipulation

Sources: [ipa_installer/build.sh:1-17]()

## Development Environment Configuration

### Directory Structure

AppMon follows a modular directory structure that separates platform-specific tools, monitoring scripts, and core framework components:

```mermaid
graph TD
    subgraph "AppMon Repository Structure"
        root["/"]
        
        subgraph "Core Framework"
            appmon_py["appmon.py"]
            viewreport_py["viewreport.py"]
            requirements_txt["requirements.txt"]
        end
        
        subgraph "Application Preparation"
            ipa_installer_dir["ipa_installer/"]
            build_sh["ipa_installer/build.sh"]
            apk_builder_dir["apk_builder/"]
        end
        
        subgraph "Dynamic Analysis"
            intruder_dir["intruder/"]
            tracer_dir["tracer/"]
            scripts_dir["scripts/"]
        end
        
        subgraph "Development Files"
            gitignore[".gitignore"]
            github_dir[".github/"]
        end
        
        subgraph "Runtime Artifacts"
            app_dumps["app_dumps/"]
            pycache["__pycache__/"]
            build_artifacts["build/"]
        end
    end
    
    root --> appmon_py
    root --> viewreport_py
    root --> requirements_txt
    root --> ipa_installer_dir
    root --> apk_builder_dir
    root --> intruder_dir
    root --> tracer_dir
    root --> scripts_dir
    root --> gitignore
    root --> github_dir
    
    ipa_installer_dir --> build_sh
```

### Git Configuration

The development environment excludes common Python and platform-specific artifacts from version control:

**Python Artifacts**: `__pycache__/`, `*.pyc`, `.pytest_cache/`, `venv/`
**Build Artifacts**: `build/`, `dist/`, `*.egg-info/`
**IDE Configuration**: `.spyderproject`, `.ropeproject`
**Environment Files**: `.env`, `.venv`, `ENV/`

Sources: [.gitignore:1-72]()

## Development Workflow

### Local Development Setup

1. **Repository Clone**:
   ```bash
   git clone https://github.com/dpnishant/appmon.git
   cd appmon
   ```

2. **Python Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Platform Tools** (if developing iOS features):
   ```bash
   cd ipa_installer
   ./build.sh
   cd ..
   ```

4. **Verification**:
   ```bash
   python appmon.py --help
   ```

### Testing Changes

AppMon can be tested in development mode by running the Flask application directly:

```bash
python appmon.py
```

This starts the development server with debugging enabled, allowing real-time code changes and immediate feedback.

### Code Organization Principles

- **Separation of Concerns**: Platform-specific code isolated in dedicated directories
- **Modular Scripts**: Individual JavaScript instrumentation files for specific APIs
- **Configuration Management**: Centralized dependency management through `requirements.txt`
- **Build Automation**: Platform setup automated through shell scripts

Sources: [ipa_installer/build.sh:1-17](), [requirements.txt:1-20](), [.gitignore:1-72]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)

</details>



This document covers the automated continuous integration and quality assurance processes implemented for the AppMon framework. The CI system focuses primarily on static security analysis through GitHub's CodeQL scanning capabilities, providing automated vulnerability detection and code quality assessment.

For information about development environment setup and build processes, see [Build and Development Setup](#7.1). For broader deployment considerations, see [Development and Deployment](#7).

## Overview

The AppMon project implements a lightweight continuous integration strategy centered around automated security analysis. The CI system uses GitHub Actions to perform static code analysis on both Python and JavaScript components of the framework, ensuring code quality and identifying potential security vulnerabilities before they reach production.

The CI pipeline is designed to integrate seamlessly with the development workflow, triggering analysis on code changes while also providing scheduled scans for ongoing security monitoring.

**CI Workflow Architecture**

```mermaid
flowchhart TD
    subgraph "Trigger Events"
        PUSH["Push to master"]
        PR["Pull Request to master"] 
        SCHEDULE["Scheduled: Tuesday 21:00 UTC"]
    end
    
    subgraph "GitHub Actions Workflow"
        CHECKOUT["Checkout repository"]
        MATRIX["Matrix Strategy"]
        INIT["Initialize CodeQL"]
        BUILD["Autobuild"]
        ANALYZE["Perform CodeQL Analysis"]
    end
    
    subgraph "Language Analysis"
        PYTHON["Python Analysis"]
        JAVASCRIPT["JavaScript Analysis"]
    end
    
    subgraph "Analysis Targets"
        CORE["Core Python modules<br/>appmon.py, viewreport.py"]
        SCRIPTS["JavaScript instrumentation<br/>iOS/Android scripts"]
        TOOLS["Build tools<br/>ipa_installer.py, apk_builder.py"]
        WEB["Web interface components<br/>HTML templates, JS"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    SCHEDULE --> CHECKOUT
    
    CHECKOUT --> MATRIX
    MATRIX --> INIT
    INIT --> BUILD
    BUILD --> ANALYZE
    
    MATRIX --> PYTHON
    MATRIX --> JAVASCRIPT
    
    PYTHON --> CORE
    PYTHON --> TOOLS
    JAVASCRIPT --> SCRIPTS
    JAVASCRIPT --> WEB
```

Sources: [.github/workflows/codeql-analysis.yml:1-72]()

## CodeQL Workflow Configuration

The continuous integration system is implemented through a single GitHub Actions workflow that performs comprehensive static analysis using CodeQL. The workflow configuration demonstrates a security-focused approach to code quality assurance.

### Workflow Definition

The CI workflow is defined in the `codeql-analysis.yml` file and named "CodeQL" [.github/workflows/codeql-analysis.yml:6](). The workflow implements a matrix strategy to analyze multiple programming languages simultaneously, ensuring comprehensive coverage of the AppMon codebase.

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| **Workflow Name** | `CodeQL` | Identifies the security analysis workflow |
| **Runner Environment** | `ubuntu-latest` | Provides consistent Linux-based analysis environment |
| **Strategy** | `fail-fast: false` | Ensures all language analyses complete independently |
| **Languages** | `['javascript', 'python']` | Covers both backend Python and frontend/script JavaScript |

### Trigger Conditions

The workflow implements multiple trigger mechanisms to ensure comprehensive code coverage and regular security monitoring:

**Event-Based Triggers**

```mermaid
graph LR
    subgraph "Repository Events"
        PUSH_EVENT["push:<br/>branches: [master]"]
        PR_EVENT["pull_request:<br/>branches: [master]"]
    end
    
    subgraph "Scheduled Events"
        CRON_EVENT["schedule:<br/>cron: '0 21 * * 2'<br/>(Tuesday 21:00 UTC)"]
    end
    
    subgraph "Workflow Execution"
        CODEQL_JOB["CodeQL Analysis Job"]
    end
    
    PUSH_EVENT --> CODEQL_JOB
    PR_EVENT --> CODEQL_JOB
    CRON_EVENT --> CODEQL_JOB
```

Sources: [.github/workflows/codeql-analysis.yml:8-15]()

The trigger configuration ensures:
- **Immediate Analysis**: Every push to master branch triggers security scanning [.github/workflows/codeql-analysis.yml:9-10]()
- **Pull Request Validation**: All pull requests are analyzed before merge [.github/workflows/codeql-analysis.yml:11-13]()
- **Regular Monitoring**: Weekly scheduled scans detect newly discovered vulnerabilities [.github/workflows/codeql-analysis.yml:14-15]()

## Analysis Process

The CodeQL analysis process follows a structured pipeline that handles both compiled and interpreted languages within the AppMon framework. The process is designed to automatically detect and analyze the diverse components of the security profiling system.

### Repository Preparation

The workflow begins with repository checkout and branch handling logic. For pull request events, the system performs additional steps to ensure analysis targets the correct code version:

```mermaid
sequenceDiagram
    participant "GitHub Actions" as GHA
    participant "Repository" as REPO
    participant "CodeQL" as CQL
    
    GHA->>REPO: "Checkout repository (fetch-depth: 2)"
    
    alt Pull Request Event
        GHA->>REPO: "git checkout HEAD^2"
        Note over GHA,REPO: Analyze PR head instead of merge commit
    end
    
    GHA->>CQL: "Initialize CodeQL tools"
    CQL->>CQL: "Setup analysis for ['javascript', 'python']"
    
    GHA->>CQL: "Autobuild compiled languages"
    Note over CQL: Attempts automatic build detection
    
    CQL->>CQL: "Perform static analysis"
    CQL->>GHA: "Generate security findings"
```

Sources: [.github/workflows/codeql-analysis.yml:31-42]()

### Language-Specific Analysis

The matrix strategy enables parallel analysis of different language components within the AppMon framework:

| Language | Analysis Target | Key Components |
|----------|----------------|----------------|
| **Python** | Backend infrastructure | `appmon.py`, `viewreport.py`, `ipa_installer.py`, `apk_builder.py` |
| **JavaScript** | Instrumentation scripts | iOS monitoring scripts, Android analysis scripts, web interface |

The CodeQL initialization step configures analysis parameters for each language [.github/workflows/codeql-analysis.yml:44-52](), with support for custom queries and configuration files if needed.

### Build and Analysis Execution

The autobuild step attempts to automatically detect and build any compiled components [.github/workflows/codeql-analysis.yml:54-57](). For the AppMon framework, this primarily handles dependency resolution and ensures all Python modules are properly available for analysis.

The final analysis step [.github/workflows/codeql-analysis.yml:70-71]() performs comprehensive static analysis, including:
- **Vulnerability Detection**: Identification of common security patterns and anti-patterns
- **Data Flow Analysis**: Tracking of sensitive data through the application
- **API Usage Analysis**: Validation of external library and framework usage
- **Code Quality Assessment**: Detection of maintainability and reliability issues

Sources: [.github/workflows/codeql-analysis.yml:54-71]()

## Integration with Development Workflow

The continuous integration system is designed to integrate seamlessly with the AppMon development process while maintaining focus on security and code quality. The CI configuration supports both immediate feedback for developers and ongoing security monitoring.

The fail-fast strategy is disabled [.github/workflows/codeql-analysis.yml:23]() to ensure that analysis failures in one language don't prevent analysis of other components, providing comprehensive coverage even when partial failures occur.

This approach ensures that the security analysis capabilities of AppMon itself are maintained through rigorous automated testing of the framework's codebase, supporting the tool's mission as a runtime security profiling system.

Sources: [.github/workflows/codeql-analysis.yml:1-72]()