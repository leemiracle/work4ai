<!-- source: DeepWiki mcp.deepwiki.com · repo 0xdea/frida-scripts · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to the frida-scripts repository, a comprehensive collection of Frida instrumentation scripts designed for reverse engineering and security analysis of mobile applications on iOS and Android platforms. These scripts enable dynamic analysis without requiring source code access or application modification.

For detailed information about specific components, refer to the dedicated pages on [Core Functionality](#2), [iOS Snippets](#3), and [Android Snippets](#4).

## Repository Purpose and Scope

The frida-scripts repository serves as a toolkit for security researchers, penetration testers, and reverse engineers who need to:

- Trace and intercept function calls in iOS and Android applications
- Enumerate classes and methods to identify potential analysis targets
- Bypass security controls (TouchID, SSL pinning, root detection)
- Perform low-level runtime analysis of mobile applications

The scripts leverage the Frida dynamic instrumentation framework to inject JavaScript into running processes, enabling real-time analysis and manipulation of mobile applications.

Sources: [README.md:1-12]()

## Repository Structure

The repository is organized by platform and functionality:

```mermaid
graph TD
    subgraph "frida-scripts Repository"
        README["README.md"]
        
        subgraph "Core Scripts"
            IOS_TRACE["raptor_frida_ios_trace.js"]
            ANDROID_TRACE["raptor_frida_android_trace.js"]
            IOS_ENUM["raptor_frida_ios_enum.js"]
            ANDROID_ENUM["raptor_frida_android_enum.js"]
        end
        
        subgraph "iOS Snippets"
            IOS_SNIPPETS["Various iOS-specific scripts"]
        end
        
        subgraph "Android Snippets"
            ANDROID_SNIPPETS["Various Android-specific scripts"]
        end
        
        README --> IOS_TRACE
        README --> ANDROID_TRACE
        README --> IOS_ENUM
        README --> ANDROID_ENUM
        README --> IOS_SNIPPETS
        README --> ANDROID_SNIPPETS
    end
```

Sources: [README.md:20-28]()

## Core Components

The repository contains four primary scripts that form the foundation of its functionality:

| Script | Platform | Purpose |
|--------|----------|---------|
| `raptor_frida_ios_trace.js` | iOS | Trace Objective-C methods and module functions |
| `raptor_frida_android_trace.js` | Android | Trace Java methods and native module functions |
| `raptor_frida_ios_enum.js` | iOS | Enumerate Objective-C classes and methods |
| `raptor_frida_android_enum.js` | Android | Enumerate Java classes and methods |

These core scripts are complemented by various specialized snippets for both platforms, targeting specific security features and analysis scenarios.

Sources: [README.md:20-28]()

## Functional Architecture

The diagram below illustrates how the different components of the frida-scripts repository interact with the Frida framework and target applications:

```mermaid
graph TD
    subgraph "frida-scripts Repository"
        TRACE_SCRIPTS["Tracing Scripts
        raptor_frida_ios_trace.js
        raptor_frida_android_trace.js"]
        
        ENUM_SCRIPTS["Enumeration Scripts
        raptor_frida_ios_enum.js
        raptor_frida_android_enum.js"]
        
        SNIPPETS["Specialized Snippets
        iOS and Android security bypasses
        Debugging utilities
        Low-level analysis tools"]
    end
    
    subgraph "Frida Framework"
        FRIDA["Frida Runtime"]
    end
    
    subgraph "Target Applications"
        IOS_APP["iOS Applications"]
        ANDROID_APP["Android Applications"]
    end
    
    TRACE_SCRIPTS --> FRIDA
    ENUM_SCRIPTS --> FRIDA
    SNIPPETS --> FRIDA
    
    FRIDA --> IOS_APP
    FRIDA --> ANDROID_APP
    
    ENUM_SCRIPTS -.-> |"Provides targets for"| TRACE_SCRIPTS
```

Sources: [README.md:12-15]()

## Core Capabilities

The repository provides a set of core capabilities through its scripts:

### Tracing and Interception

The tracing scripts (`raptor_frida_ios_trace.js` and `raptor_frida_android_trace.js`) allow for:
- Interception of method calls
- Logging of function arguments and return values
- Capturing backtraces
- Setting conditional hooks based on arguments

### Discovery and Enumeration

The enumeration scripts (`raptor_frida_ios_enum.js` and `raptor_frida_android_enum.js`) provide:
- Listing of available classes
- Filtering classes by name pattern
- Enumerating methods within classes
- Identifying potential targets for further analysis

### Specialized Operations

The snippet collections for iOS and Android enable:
- Security bypass (TouchID, jailbreak detection, root detection)
- Deep inspection of cryptographic operations
- File system operations monitoring
- Runtime debugging utilities

Sources: [README.md:20-28]()

## Relationship Between Components

The diagram below illustrates the logical relationship between the different script types and their practical applications:

```mermaid
flowchart TD
    subgraph "Analysis Workflow"
        direction LR
        ENUM["Enumeration
        raptor_frida_ios_enum.js
        raptor_frida_android_enum.js"] -->|"Identifies targets"| TRACE["Tracing
        raptor_frida_ios_trace.js
        raptor_frida_android_trace.js"]
        
        TRACE -->|"Reveals security mechanisms"| BYPASS["Security Bypass
        TouchID, SSL pinning, 
        Root detection, etc."]
        
        TRACE -->|"Exposes internals"| DEBUG["Debugging
        Method interception,
        Function stalking"]
    end
```

Sources: [README.md:20-28]()

## Practical Applications

The scripts in this repository can be applied to various security research and analysis tasks:

1. **Mobile Application Penetration Testing**
   - Bypassing client-side security controls
   - Testing authentication mechanisms
   - Identifying data leakage

2. **Reverse Engineering**
   - Understanding application logic
   - Extracting proprietary algorithms
   - Analyzing communication protocols

3. **Malware Analysis**
   - Tracing malicious behavior
   - Identifying C2 communication
   - Understanding obfuscation techniques

4. **Security Validation**
   - Verifying security control implementations
   - Testing secure coding practices
   - Validating cryptographic implementations

Sources: [README.md:12-15]()

## Related Resources

The repository includes a reference to a blog post explaining the usage of these scripts:
https://web.archive.org/web/20200623001844/https://techblog.mediaservice.net/2017/09/tracing-arbitrary-methods-and-function-calls-on-android-and-ios/

Additionally, the README mentions a well-maintained project called Brida that incorporates some of these scripts:
https://github.com/federicodotta/Brida

To learn more about specific aspects of the repository, refer to the following pages:
- [Core Functionality](#2) - Details on the main tracing and enumeration scripts
- [iOS Snippets](#3) - Information about iOS-specific scripts
- [Android Snippets](#4) - Coverage of Android-specific scripts

Sources: [README.md:14-18]()

---

