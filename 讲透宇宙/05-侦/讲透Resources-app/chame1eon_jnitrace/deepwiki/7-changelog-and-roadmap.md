<!-- source: DeepWiki mcp.deepwiki.com · repo chame1eon/jnitrace · page 7 Changelog and Roadmap · fetched 2026-11-16 -->

# Changelog and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose

This document provides a comprehensive overview of jnitrace's version history and potential future development directions. It covers all major and minor releases, highlighting key features, improvements, and bug fixes introduced in each version. The roadmap section discusses potential future enhancements based on current development patterns.

For information about installation and usage, see [Usage Guide](#5), and for development details, see [Development](#6).

## Release History Overview

The jnitrace project has evolved significantly since its early versions, with three major version releases (1.x, 2.x, and 3.x) and numerous minor releases that have added functionality, fixed bugs, and improved performance.

```mermaid
timeline
    title "jnitrace Version Timeline"
    section 1.x Series
        1.2.0 : "Added arm64 support"
        1.3.0 : "Added JavaVM interception"
    section 2.x Series
        2.0.0 : "Major refactoring to TypeScript"
              : "Added method filtering"
              : "Added custom script support"
        2.1.0 : "Added library export filtering"
        2.2.0 : "Improved backtrace with debug symbols"
    section 3.x Series
        3.0.0 : "Extracted engine to separate project"
        3.1.0 : "Added Frida 14 & QuickJS support"
        3.2.0 : "Added remote Frida server support"
        3.3.0 : "Added UTF-8 jstring display"
        3.3.1 : "Verified Frida 16 compatibility"
```

Sources: [CHANGELOG.md:1-118]()

## Detailed Changelog

### 3.x Series - Engine Extraction and Modern Frida Support

#### 3.3.1 (Current)
- Security vulnerability fixes in dependencies
- Verified compatibility with Frida 16

#### 3.3.0
- Added support for displaying UTF-8 values of jstring objects during tracing
- Improved visibility of string content in JNI calls

#### 3.2.0/3.2.1/3.2.2
- Added support for connecting to remote Frida servers
- Fixed output timing issues
- Fixed REPL flag processing

#### 3.1.0
- Added support for Frida 14 and QuickJS
- Updated TypeScript code to fix linting errors

#### 3.0.0-3.0.8
- Major architectural change: extracted the tracing engine to a separate project (jnitrace-engine)
- Addressed multiple issues with JNI reference handling
- Fixed JavaVM call labeling
- Updated dependency versions for security

Sources: [CHANGELOG.md:3-51]()

### 2.x Series - TypeScript Refactoring and Advanced Features

#### 2.2.0-2.2.3
- Improved backtrace output with debug symbols
- Fixed issues with array element handling
- Enhanced backtrace formatting and alignment

#### 2.1.0
- Added library export filtering capabilities
- Improved object data association with output

#### 2.0.0
- Complete codebase refactoring to TypeScript
- Added JavaVM struct tracing by default
- Implemented method filtering (include/exclude)
- Added support for custom Frida scripts (pre/post loading)
- Added JSON export functionality
- Improved handling of floating-point values on x86
- Added support for displaying jvalue* and va_list values
- Fixed arm 32-bit device crashes

Sources: [CHANGELOG.md:52-87]()

### 1.x Series - Initial Releases

#### 1.3.0-1.3.5
- Added support for jvalue array argument extraction
- Added version command argument
- Implemented JavaVM interception with shadow JavaVM
- Improved backtrace output for variadic functions
- Enhanced boolean value display
- Various bug fixes

#### 1.2.0-1.2.1
- Added arm64 architecture support
- Modified dlopen interception for Android 7+ compatibility
- Fixed variadic argument method interception

Sources: [CHANGELOG.md:88-118]()

## Release Patterns Analysis

```mermaid
graph TD
    subgraph "Release Focus Areas"
        A["Architecture & Platform Support"]
        B["Feature Enhancement"]
        C["Bug Fixes & Stability"]
        D["Security Updates"]
    end

    subgraph "Development Progression"
        E["1.x: Foundation & Platform Support"]
        F["2.x: Feature Expansion & UI Improvements"]
        G["3.x: Modularization & Modern Frida Support"]
    end

    A --> E
    B --> F
    B --> G
    C --> E
    C --> F
    C --> G
    D --> G
```

Sources: [CHANGELOG.md:1-118]()

### Key Observations

1. **Platform Support Evolution**: Early releases focused on expanding architecture support (arm64, x86) and ensuring compatibility with different Android versions.

2. **Feature Expansion**: The 2.x series introduced significant new features like method filtering, export filtering, and improved data visualization.

3. **Architectural Changes**: The 3.x series represents a significant architectural change with the extraction of the core engine into a separate project to improve maintainability and enable API usage.

4. **Security and Dependency Management**: Recent releases show increased attention to dependency updates and security vulnerability fixes.

5. **Regular Bug Fixes**: Throughout all versions, bug fixes have been consistently released to address user-reported issues and edge cases.

Sources: [CHANGELOG.md:1-118](), [README.md:67-86]()

## Current Status

The current version (3.3.1) offers:

- Full support for modern Frida versions (up to 16)
- Comprehensive JNI API tracing with customizable filtering
- Remote Frida server support
- UTF-8 string display
- JSON export for post-processing
- Pre/post custom script loading
- Separated engine allowing programmatic API usage
- Support for all major Android architectures

Sources: [CHANGELOG.md:3-6](), [README.md:1-86]()

## Roadmap and Future Directions

While there is no officially published roadmap, based on the development patterns and recent changes, the following areas are likely directions for future development:

```mermaid
graph LR
    subgraph "Potential Future Developments"
        A["Enhanced Performance"]
        B["Expanded Data Analysis"]
        C["UI Improvements"]
        D["Integration Capabilities"]
        E["Engine API Enhancements"]
    end

    A --> A1["Optimized tracing for high-volume JNI calls"]
    A --> A2["Reduced overhead in complex applications"]
    
    B --> B1["Advanced pattern recognition in JNI usage"]
    B --> B2["Statistical analysis of JNI call patterns"]
    
    C --> C1["Interactive trace visualization"]
    C --> C2["Improved filtering UI"]
    
    D --> D1["Integration with other analysis tools"]
    D --> D2["Plugin system for custom analyzers"]
    
    E --> E1["Extended jnitrace-engine capabilities"]
    E --> E2["More flexible API for custom instrumentation"]
```

### Likely Areas of Future Development

1. **Performance Optimization**
   - Further optimizations for high-volume JNI applications
   - Reduced overhead in memory-constrained environments

2. **Enhanced Analysis Capabilities**
   - More sophisticated pattern detection in JNI usage
   - Statistical analysis of call frequencies and relationships
   - Deeper integration with Android framework understanding

3. **Extended Engine API**
   - Additional hooks and customization points in jnitrace-engine
   - More comprehensive data capture options
   - Enhanced programmatic control over tracing behavior

4. **UI and Usability Improvements**
   - More interactive trace visualization
   - Improved filtering capabilities
   - Enhanced backtrace representation

5. **Integration Capabilities**
   - Better integration with other Android analysis tools
   - Extended export formats for third-party processing
   - Plugin system for custom analyzers

6. **Modern Android Support**
   - Ongoing updates for compatibility with newer Android versions
   - Support for changes in the Android Runtime (ART)
   - Adaptation to changes in Frida's capabilities

Sources: [CHANGELOG.md:1-118](), [README.md:67-86]()

## Version Compatibility Table

| jnitrace Version | Frida Version Support | Key Feature Additions |
|------------------|------------------------|------------------------|
| 3.3.1 (Current)  | Up to Frida 16        | Security fixes |
| 3.3.0            | Frida 14+             | UTF-8 jstring display |
| 3.2.0            | Frida 14+             | Remote Frida server support |
| 3.1.0            | Frida 14+ (QuickJS)   | QuickJS support |
| 3.0.0            | Frida 12.5.0+         | Separated engine (jnitrace-engine) |
| 2.0.0            | Frida 12+             | TypeScript refactoring, method filtering |
| 1.3.0+           | Early Frida versions  | JavaVM interception |
| 1.2.0            | Early Frida versions  | arm64 support |

Sources: [CHANGELOG.md:3-118]()

## Contributing to Future Development

For developers interested in contributing to jnitrace's future development, please refer to the [Development](#6) and [Building from Source](#6.1) sections for information on setting up a development environment and building the project.

The project structure is designed to allow for extensions and enhancements, with the core functionality now separated into the jnitrace-engine project for improved maintainability and API use.

Sources: [README.md:88-98]()