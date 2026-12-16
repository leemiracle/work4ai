<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 8 Build System and Distribution · fetched 2026-11-16 -->

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Classes/Info.plist](Classes/Info.plist)
- [FLEX.xcodeproj/project.pbxproj](FLEX.xcodeproj/project.pbxproj)
- [FLEX.xcodeproj/project.xcworkspace/contents.xcworkspacedata](FLEX.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme](FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme)
- [FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme](FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme)

</details>



This document covers the build system configuration, project structure, and distribution mechanisms for the FLEX framework. It details the Xcode project setup, build targets, dependency management, and continuous integration configuration.

For information about integrating FLEX into your project, see [Integration Guide](#9). For details about the project's internal structure and organization, see [Project Structure](#8.1).

## Project Organization

The FLEX project is organized as an Xcode framework project with a clear separation between framework code, tests, and build configuration. The project uses a standard iOS framework structure with support for both static and dynamic linking.

```mermaid
graph TB
    subgraph "Xcode Project Structure"
        PROJ["FLEX.xcodeproj"]
        WORKSPACE["FLEX.xcworkspace"]
        SCHEMES["Build Schemes"]
    end
    
    subgraph "Build Targets"
        FRAMEWORK["FLEX.framework<br/>Main Framework Target"]
        TESTS["FLEXTests.xctest<br/>Test Bundle Target"]
    end
    
    subgraph "Build Configuration"
        PBXPROJ["project.pbxproj<br/>Build Settings & File References"]
        INFOPLIST["Classes/Info.plist<br/>Framework Metadata"]
        TRAVIS[".travis.yml<br/>CI Configuration"]
    end
    
    subgraph "Build Schemes"
        FLEXSCHEME["FLEX.xcscheme<br/>Framework Build Scheme"]
        TESTSCHEME["FLEXTests.xcscheme<br/>Test Execution Scheme"]
    end
    
    PROJ --> FRAMEWORK
    PROJ --> TESTS
    PROJ --> PBXPROJ
    PROJ --> INFOPLIST
    
    SCHEMES --> FLEXSCHEME
    SCHEMES --> TESTSCHEME
    
    FRAMEWORK --> PBXPROJ
    TESTS --> PBXPROJ
```

**Sources:** [FLEX.xcodeproj/project.pbxproj:1-244](), [FLEX.xcodeproj/project.xcworkspace/contents.xcworkspacedata:1-8](), [Classes/Info.plist:1-27]()

## Build Targets and Configuration

The FLEX framework consists of two primary build targets with distinct purposes and configurations.

### Framework Target (FLEX.framework)

The main framework target compiles all FLEX source code into a distributable framework. The target includes comprehensive header visibility management and dependency linking.

| Configuration | Value |
|---------------|--------|
| Product Name | FLEX.framework |
| Bundle Identifier | `$(PRODUCT_BUNDLE_IDENTIFIER)` |
| Framework Type | Dynamic Framework |
| Deployment Target | iOS |
| Header Visibility | Public, Private, Project |

The framework target includes system library dependencies:
- `libz.dylib` for compression functionality
- `libsqlite3.dylib` for database operations

```mermaid
graph LR
    subgraph "Framework Target Build Process"
        SOURCES["Source Files<br/>Objective-C/C++"]
        HEADERS["Header Files<br/>Public/Private"]
        RESOURCES["Resources<br/>LICENSE, etc."]
        DEPENDENCIES["System Libraries<br/>libz.dylib, libsqlite3.dylib"]
    end
    
    subgraph "Build Phases"
        COMPILE["Compile Sources<br/>~200+ .m/.mm files"]
        COPYHEADERS["Copy Headers<br/>Public/Private separation"]
        COPYRESOURCES["Copy Bundle Resources<br/>LICENSE file"]
        LINKLIBS["Link Binary With Libraries<br/>System frameworks"]
    end
    
    SOURCES --> COMPILE
    HEADERS --> COPYHEADERS
    RESOURCES --> COPYRESOURCES
    DEPENDENCIES --> LINKLIBS
    
    COMPILE --> FRAMEWORK["FLEX.framework"]
    COPYHEADERS --> FRAMEWORK
    COPYRESOURCES --> FRAMEWORK
    LINKLIBS --> FRAMEWORK
```

**Sources:** [FLEX.xcodeproj/project.pbxproj:104-105](), [FLEX.xcodeproj/project.pbxproj:128-129](), [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme:15-22]()

### Test Target (FLEXTests.xctest)

The test target provides unit testing capabilities with specialized configuration for testing FLEX functionality without automatic initialization.

| Configuration | Value |
|---------------|--------|
| Product Name | FLEXTests.xctest |
| Bundle Type | Test Bundle |
| Host Application | None (Unit Tests) |
| Environment Variable | `FLEX_SKIP_INIT` |

The test scheme includes a critical environment variable `FLEX_SKIP_INIT` that prevents automatic FLEX initialization during testing, allowing controlled testing scenarios.

**Sources:** [FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme:24-28](), [FLEX.xcodeproj/project.pbxproj:13-14]()

## Header Visibility and API Management

FLEX implements a three-tier header visibility system to control API exposure and maintain clean public interfaces.

### Public Headers

Public headers define the external API available to framework consumers. These headers are copied to the framework bundle and accessible via `#import <FLEX/HeaderName.h>`.

```mermaid
graph TD
    subgraph "Public API Headers"
        FLEX_H["FLEX.h<br/>Main Framework Header"]
        MANAGER["FLEXManager.h<br/>Central Coordinator"]
        EXPLORER["FLEXObjectExplorer.h<br/>Object Introspection"]
        FACTORY["FLEXObjectExplorerFactory.h<br/>Explorer Creation"]
    end
    
    subgraph "Public Utility Headers"
        RUNTIME["FLEXRuntime+UIKitHelpers.h<br/>Runtime Utilities"]
        MIRROR["FLEXMirror.h<br/>Reflection Engine"]
        PROPERTY["FLEXProperty.h<br/>Property Metadata"]
        METHOD["FLEXMethod.h<br/>Method Metadata"]
    end
    
    subgraph "Public UI Headers"
        TOOLBAR["FLEXExplorerToolbar.h<br/>Toolbar Interface"]
        NAVIGATION["FLEXNavigationController.h<br/>Custom Navigation"]
        EXTENSIONS["CALayer+FLEX.h<br/>Category Extensions"]
    end
    
    FLEX_H --> MANAGER
    FLEX_H --> EXPLORER
    FLEX_H --> FACTORY
```

**Sources:** [FLEX.xcodeproj/project.pbxproj:22-23](), [FLEX.xcodeproj/project.pbxproj:130-131](), [FLEX.xcodeproj/project.pbxproj:25-26]()

### Private Headers

Private headers expose internal APIs used within the framework but not intended for external consumption. These headers are included in the framework bundle but marked as private.

Key private headers include:
- `FLEXArgumentInputView.h` - Argument input system
- `FLEXNetworkObserver.h` - Network monitoring internals
- `FLEXSystemLogViewController.h` - System log display
- `FLEXFileBrowserController.h` - File browser implementation

**Sources:** [FLEX.xcodeproj/project.pbxproj:65-66](), [FLEX.xcodeproj/project.pbxproj:102-103](), [FLEX.xcodeproj/project.pbxproj:91-92]()

### Project Headers

Project headers are internal implementation details not exposed in the framework bundle. These headers contain implementation-specific classes and utilities.

## Continuous Integration

The project uses Travis CI for automated building and testing across multiple schemes and configurations.

### Travis CI Configuration

The Travis CI setup validates both the main framework and example application builds to ensure distribution quality.

```yaml
language: objective-c
xcode_workspace: FLEX.xcworkspace
xcode_sdk: iphonesimulator
matrix:
  include:
    - xcode_scheme: UICatalog
    - xcode_scheme: FLEX
```

The CI configuration includes:
- Multi-scheme building (FLEX framework and UICatalog example)
- iOS Simulator SDK targeting
- Formatted output via `xcpretty`
- Parallel build matrix execution

**Sources:** [.travis.yml:1-12]()

## Framework Metadata and Versioning

The framework metadata is defined in the standard iOS framework `Info.plist` configuration file.

### Bundle Configuration

| Key | Value | Purpose |
|-----|-------|---------|
| `CFBundleExecutable` | `$(EXECUTABLE_NAME)` | Framework executable name |
| `CFBundleIdentifier` | `$(PRODUCT_BUNDLE_IDENTIFIER)` | Bundle identifier |
| `CFBundlePackageType` | `FMWK` | Framework package type |
| `CFBundleShortVersionString` | `1.0` | Marketing version |
| `CFBundleVersion` | `$(CURRENT_PROJECT_VERSION)` | Build version |

The framework uses build system variables for dynamic configuration, allowing version and identifier management through Xcode build settings rather than hardcoded values.

**Sources:** [Classes/Info.plist:1-27]()

## Build System Dependencies

FLEX requires specific system libraries and frameworks to provide its full functionality.

### System Library Dependencies

The framework links against essential system libraries:

```mermaid
graph LR
    subgraph "FLEX Framework Dependencies"
        FLEX["FLEX.framework"]
        LIBZ["libz.dylib<br/>Compression Support"]
        SQLITE["libsqlite3.dylib<br/>Database Operations"]
        FOUNDATION["Foundation.framework<br/>Base System APIs"]
        UIKIT["UIKit.framework<br/>User Interface"]
    end
    
    FLEX --> LIBZ
    FLEX --> SQLITE
    FLEX --> FOUNDATION
    FLEX --> UIKIT
```

- **libz.dylib**: Provides compression functionality for network request/response handling
- **libsqlite3.dylib**: Enables SQLite database inspection capabilities
- **Foundation.framework**: Core system APIs and data structures
- **UIKit.framework**: User interface components and view hierarchy access

**Sources:** [FLEX.xcodeproj/project.pbxproj:104-105](), [FLEX.xcodeproj/project.pbxproj:128-129]()

## Build Phases and Compilation

The framework build process consists of multiple coordinated phases that compile source code, process headers, and package resources.

### Source Compilation

FLEX compiles approximately 200+ source files across different languages:
- Objective-C implementation files (`.m`)
- Objective-C++ implementation files (`.mm`)
- C implementation files (`.c`)

Special compilation flags are applied to specific files:
- `FLEXNewRootClass.m` is compiled with `-fno-objc-arc` to disable ARC for specific memory management requirements

### Header Processing

The build system processes headers into three categories:
1. **Public Headers**: Copied to framework bundle's `Headers` directory
2. **Private Headers**: Copied to framework bundle's `PrivateHeaders` directory  
3. **Project Headers**: Remain internal to build process

### Resource Bundling

The framework includes essential resources:
- `LICENSE` file for legal compliance
- Framework metadata via `Info.plist`

**Sources:** [FLEX.xcodeproj/project.pbxproj:220-221](), [FLEX.xcodeproj/project.pbxproj:12-13]()

---

