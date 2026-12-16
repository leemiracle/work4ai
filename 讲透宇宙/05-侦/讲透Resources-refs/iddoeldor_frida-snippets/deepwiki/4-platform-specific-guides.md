<!-- source: DeepWiki mcp.deepwiki.com · repo iddoeldor/frida-snippets · page 4 Platform-Specific Guides · fetched 2026-11-16 -->

# Platform-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of platform-specific instrumentation techniques available in the Frida Snippets repository. While Frida offers a unified JavaScript API across platforms, each operating system has unique features, security models, and APIs that require specialized approaches for effective dynamic analysis and instrumentation.

For general instrumentation techniques not specific to any platform, see [Core Instrumentation Techniques](#2). For system interaction methods like executing shell commands, see [System Interaction](#3).

## Platform Architecture Overview

### Diagram: Frida Cross-Platform Architecture

```mermaid
graph TD
    subgraph "Frida Platform Architecture"
        Developer["Developer Machine"] -->|"runs"| FridaScripts["Frida Scripts"]
        
        FridaScripts -->|"connects to"| FridaServer["Frida Server"]
        
        subgraph "Target Device"
            FridaServer -->|"instruments"| Application["Application"]
            Application -->|"uses"| Libraries["System Libraries"]
            Application -->|"accesses"| FileSystem["File System"]
            Application -->|"interacts with"| SystemServices["System Services"]
        end
        
        subgraph "Platform-Specific Components"
            AndroidComp["Android\nJava VM & Native Libs"]
            iOSComp["iOS\nObjective-C Runtime"]
            WindowsComp["Windows\nNative APIs"]
        end
        
        FridaServer --> AndroidComp
        FridaServer --> iOSComp
        FridaServer --> WindowsComp
        
        AndroidComp --> Application
        iOSComp --> Application
        WindowsComp --> Application
    end
```

Sources: [README.md:25-84]()

### Diagram: Platform-Specific Capabilities

```mermaid
graph TB
    subgraph "Platform-Specific Feature Map"
        Android["Android Instrumentation"]
        iOS["iOS Instrumentation"]
        CrossPlatform["Cross-Platform Utilities"]
        
        Android --> A1["Java Method Tracing\n(trace_class.js)"]
        Android --> A2["System Properties\n(system_property_get)"]
        Android --> A3["Native Method Detection\n(reveal_native_methods)"]
        Android --> A4["Class Enumeration"]
        Android --> A5["Binder Transactions"]
        Android --> A6["Native Library Monitoring"]
        Android --> A7["File Operations Monitoring"]
        
        iOS --> I1["OS Log Access"]
        iOS --> I2["Alert Box Creation"]
        iOS --> I3["File Access Monitoring"]
        iOS --> I4["Class Observation"]
        iOS --> I5["Application UUID Retrieval"]
        iOS --> I6["Cookie Extraction"]
        iOS --> I7["SSL Pinning Bypass"]
        
        CrossPlatform --> C1["Socket Activity Monitoring"]
        CrossPlatform --> C2["File Operation Interception"]
        CrossPlatform --> C3["Shell Command Execution"]
        CrossPlatform --> C4["Memory Operations"]
    end
```

Sources: [README.md:25-84](), [README.md:336-427](), [README.md:1964-2172]()

## Android Instrumentation

Android instrumentation with Frida Snippets provides extensive capabilities for analyzing and modifying Android applications at runtime.

### Java Runtime Instrumentation

The Frida Snippets repository includes powerful tools for instrumenting Java methods, monitoring class loading, and intercepting reflection operations:

- **Method Tracing**: Comprehensive tracing of Java method calls with argument and return value logging
- **String Operations Monitoring**: Track string building and comparison operations
- **Class Enumeration**: List loaded classes in the application
- **Java Reflection Hooking**: Intercept reflection-based method invocations
- **Constructor Hooking**: Intercept object instantiation

For more detailed information, see [Android Instrumentation](#4.1).

### Native Library Monitoring

For analyzing applications that use JNI (Java Native Interface), Frida Snippets provides tools to:

- Detect dynamic native method registrations
- Monitor native library loading
- Intercept JNI functions by address
- Print native method arguments

For more details, see [Native Library Monitoring](#4.1.1).

### System Service Access

The repository includes snippets for working with Android system services:

- **Binder Transaction Monitoring**: Intercept and analyze IPC communications
- **System Property Access**: Read system properties
- **WiFi Control**: Enable/disable WiFi programmatically
- **Proxy Configuration**: Set system-wide proxy
- **Location Services**: Modify location data

### File Operations

Frida Snippets enables comprehensive file operation monitoring:

- Track file creation
- Dump dynamically created files
- Intercept file opens
- Monitor shared preferences updates

For more information, see [File Operations Monitoring](#4.1.2).

Sources: [README.md:25-57](), [README.md:764-815](), [README.md:702-737](), [README.md:856-906](), [README.md:1166-1246]()

## iOS Instrumentation

iOS instrumentation focuses on the Objective-C runtime, system services, and security features.

### Objective-C Runtime Manipulation

The repository provides powerful tools for working with the Objective-C runtime:

- **Class Observation**: Monitor method calls on specific classes
- **Class Member Description**: Enumerate properties and methods of classes
- **Class Hierarchy Analysis**: Visualize inheritance relationships
- **Method Swizzling**: Replace method implementations at runtime

### System Services

Frida Snippets includes capabilities for interacting with iOS system services:

- **OS Log Access**: Tap into system logging
- **File Access Monitoring**: Track file operations
- **Device Properties**: Retrieve device-specific information
- **Alert Box Creation**: Display custom alert dialogs
- **Screenshot Capture**: Take programmatic screenshots

### Security Features

Several snippets address iOS security mechanisms:

- **SSL/TLS Certificate Pinning Bypass**: Circumvent certificate validation
- **Cookie Extraction**: Access and manipulate stored cookies
- **SSH Command Logging**: Monitor SSH commands

For more details on SSL/TLS certificate pinning bypass, see [SSL/TLS Certificate Pinning Bypass](#4.2.1).

Sources: [README.md:62-76](), [README.md:1964-2024](), [README.md:2037-2095](), [README.md:2119-2152](), [README.md:2162-2172](), [README.md:140-162]()

## Windows Instrumentation

The Frida Snippets repository currently contains limited Windows-specific functionality. The README indicates this with humor rather than actual content. Future versions of the repository may include more Windows-specific instrumentation techniques.

Sources: [README.md:80-84]()

## Cross-Platform Utilities

The repository includes several utilities that work across platforms with minimal modifications:

### Socket Activity Monitoring

Track network socket operations across different platforms by intercepting core socket functions:

```javascript
// Platform-specific socket library detection
Process.getModuleByName({ 
    linux: 'libc.so', 
    darwin: 'libSystem.B.dylib', 
    windows: 'ws2_32.dll' 
}[Process.platform])
```

Sources: [README.md:336-357]()

### File Operation Interception

Monitor and intercept file operations by hooking the appropriate functions on each platform:

- Android/Linux: `libc.so` open functions
- iOS: `NSFileManager` methods
- Windows: CreateFile APIs

Sources: [README.md:376-427](), [README.md:2037-2046]()

### Shell Command Execution

Execute shell commands on the target device regardless of platform through the provided Python utility.

Sources: [README.md:442-507]()

### Memory Operations

Perform memory operations like scanning, dumping, and manipulation:

- Memory segment dumping
- Pattern scanning
- Watchpoints for memory access

Sources: [README.md:2342-2396](), [README.md:247-333]()

## Platform Feature Comparison

| Feature | Android | iOS | Windows |
|---------|---------|-----|---------|
| Runtime Instrumentation | Java VM methods | Objective-C runtime | Limited |
| Native Library Access | JNI and direct hooking | Direct function hooking | Direct function hooking |
| File System Monitoring | Complete | Complete | Limited |
| Network Monitoring | Socket and HTTP | Socket and HTTP | Limited |
| UI Manipulation | Toast messages, activities | Alert boxes | Not available |
| Security Bypasses | Certificate pinning, FLAG_SECURE | Certificate pinning | Not available |
| Memory Operations | Scanning, dumping | Scanning, dumping | Scanning, dumping |

Sources: [README.md:25-84]()

## Platform Setup Requirements

### Android Setup

To use Frida on Android:

1. Install Frida Server on the target device
2. Enable USB debugging
3. Connect via ADB
4. Use the appropriate Frida client command to target the application

For Android instrumentation, additional dependencies may include:

- Android SDK tools
- Python libraries for ADB communication
- Device with appropriate permissions (rooted for some operations)

### iOS Setup

To use Frida on iOS:

1. Jailbreak the device (or use alternative deployment methods)
2. Install Frida Server
3. Connect via USB or network
4. Use the appropriate Frida client command to target the application

For iOS instrumentation, additional requirements may include:

- Jailbroken device or developer certificate
- SSH access to the device
- Knowledge of Objective-C runtime

### Windows Setup

Limited Windows-specific setup information is currently available in the repository.

Sources: [README.md:25-84]()

## Platform-Specific Script Examples

### Android Script Structure

Android scripts typically include the `Java.perform()` wrapper to ensure the Java VM is accessible:

```javascript
Java.perform(function() {
    // Android-specific instrumentation code
});
```

### iOS Script Structure

iOS scripts often use the `ObjC` namespace to interact with the Objective-C runtime:

```javascript
if (ObjC.available) {
    // iOS-specific instrumentation code
}
```

### Cross-Platform Script Structure

Scripts designed to work across platforms often include platform detection:

```javascript
if (Java.available) {
    // Android-specific code
} else if (ObjC.available) {
    // iOS-specific code
} else {
    // Generic or Windows-specific code
}
```

Sources: [README.md:25-84](), [README.md:764-815](), [README.md:1964-2172]()

## Platform-Specific Implementation Details

### Diagram: Platform Implementation Architecture

```mermaid
graph TD
    subgraph "Platform Implementation Details"
        FridaAPI["Frida Core API"]
        
        FridaAPI --> AndroidAPI["Android APIs"]
        FridaAPI --> iOSAPI["iOS APIs"]
        FridaAPI --> WinAPI["Windows APIs"]
        
        AndroidAPI --> JavaVM["Java VM Bridge"]
        AndroidAPI --> JNI["JNI Interface"]
        AndroidAPI --> AndroidSys["Android System Services"]
        
        JavaVM --> JavaHook["Java Method Hooking"]
        JNI --> NativeHook["Native Method Hooking"]
        AndroidSys --> SystemService["System Service Access"]
        
        iOSAPI --> ObjCRuntime["Objective-C Runtime"]
        iOSAPI --> iOSSys["iOS System Framework"]
        
        ObjCRuntime --> ObjCHook["Objective-C Method Swizzling"]
        iOSSys --> CocoaAPI["Cocoa Framework Access"]
        
        WinAPI --> WinNative["Windows Native APIs"]
        WinNative --> WinHook["Windows Function Hooking"]
    end
```

Sources: [README.md:25-84]()

## Conclusion

Platform-specific instrumentation with Frida Snippets offers powerful capabilities for analyzing and modifying application behavior on Android, iOS, and (to a limited extent) Windows platforms. By leveraging the platform-specific examples provided in this repository, you can effectively:

1. Instrument applications on different operating systems
2. Access platform-specific functionality
3. Bypass platform security mechanisms
4. Monitor and modify runtime behavior

For specific implementation details, refer to the child pages of this guide:
- [Android Instrumentation](#4.1)
- [iOS Instrumentation](#4.2)

---

