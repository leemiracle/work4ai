<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · page 1 AppMon Overview · fetched 2026-11-16 -->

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

