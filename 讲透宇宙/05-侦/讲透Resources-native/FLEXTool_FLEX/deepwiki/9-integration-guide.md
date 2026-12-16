<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 9 Integration Guide · fetched 2026-11-16 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Classes/Headers/FLEXFileBrowserController.h](Classes/Headers/FLEXFileBrowserController.h)
- [FLEX.podspec](FLEX.podspec)
- [Package.swift](Package.swift)
- [README.md](README.md)
- [generate-spm-headers.sh](generate-spm-headers.sh)

</details>



This document covers how to integrate FLEX into your iOS project and configure it for development use. It includes installation methods, basic setup, configuration options, and strategies for excluding FLEX from release builds.

For information about customizing FLEX's behavior and extending its functionality, see [Configuration and Settings](#7.2). For details about the core architecture and public APIs, see [FLEXManager](#2.1).

## Integration Methods Overview

FLEX supports multiple integration approaches to accommodate different project setups and dependency management preferences. The choice depends on your existing toolchain and project requirements.

### Integration Decision Flow

```mermaid
flowchart TD
    Start["Need to integrate FLEX"] --> HasPM{"Using package manager?"}
    
    HasPM -->|Yes| PMType{"Which package manager?"}
    HasPM -->|No| Manual["Manual Integration"]
    
    PMType --> CocoaPods["CocoaPods Integration"]
    PMType --> SPM["Swift Package Manager"]
    PMType --> Carthage["Carthage Integration"]
    PMType --> Buck["Buck Integration"]
    
    CocoaPods --> ConfigPods["Configure Podfile"]
    SPM --> ConfigSPM["Configure Package.swift"]
    Carthage --> ConfigCart["Configure Cartfile"]
    Buck --> ConfigBuck["Configure BUCK files"]
    Manual --> ConfigManual["Add source files"]
    
    ConfigPods --> DebugOnly{"Debug builds only?"}
    ConfigSPM --> DebugOnly
    ConfigCart --> DebugOnly
    ConfigBuck --> DebugOnly
    ConfigManual --> DebugOnly
    
    DebugOnly -->|Yes| ExcludeRelease["Configure Release Exclusion"]
    DebugOnly -->|No| BasicUsage["Add Usage Code"]
    ExcludeRelease --> BasicUsage
    
    BasicUsage --> TestIntegration["Test Integration"]
```

Sources: [README.md:135-234](), [FLEX.podspec:1-59](), [Package.swift:1-108]()

## Package Manager Integration

### CocoaPods Integration

CocoaPods provides the most straightforward integration with automatic debug-only configuration:

```ruby
# Podfile
pod 'FLEX', :configurations => ['Debug']
```

**Key Benefits:**
- Automatic exclusion from release builds
- No additional build configuration required
- Standard dependency management

**Configuration Details:**
- Minimum iOS version: 9.0
- Current version: 5.22.10
- Supports all standard CocoaPods features

### Swift Package Manager Integration

Add FLEX as a dependency in your `Package.swift`:

```swift
dependencies: [
    .package(url: "https://github.com/FLEXTool/FLEX.git", .upToNextMajor(from: "4.3.0"))
]
```

**Platform Requirements:**
- iOS 12+ (Swift 5.9+)
- iOS 11+ (Swift 5.7+)  
- iOS 10+ (older Swift versions)

**Release Exclusion:** Configure `Excluded Source File Names` in Build Settings to `FLEX*` for Release configuration.

### Carthage Integration

Add to your `Cartfile`:

```
github "flipboard/FLEX"
```

**Release Exclusion Strategy:**
1. Do not embed `FLEX.framework` in all builds
2. Add conditional build script phase:

```shell
if [ "$CONFIGURATION" == "Debug" ]; then
  /usr/local/bin/carthage copy-frameworks
fi
```

Sources: [README.md:139-233](), [FLEX.podspec:31-42](), [Package.swift:10-16]()

## Manual Integration

### Source File Integration

For projects that don't use package managers:

1. Add all files in `Classes/` directory to your Xcode project
2. Ensure files are added to Debug target only
3. Configure warning flags in Build Settings

**Required Warning Flags:**
- `-Wno-deprecated-declarations`
- `-Wno-strict-prototypes` 
- `-Wno-unsupported-availability-guard`

**Framework Dependencies:**
- Foundation, UIKit, CoreGraphics
- ImageIO, QuartzCore, WebKit
- Security, SceneKit
- Libraries: libz, libsqlite3, libstdc++

Sources: [README.md:159-170](), [FLEX.podspec:35-42]()

## Basic Setup and Usage

### FLEX Architecture Integration

```mermaid
graph TB
    subgraph "Host Application"
        AppDelegate["App Delegate"]
        ViewController["View Controllers"]
        DebugGesture["Debug Gesture/Shortcut"]
    end
    
    subgraph "FLEX Integration Layer"
        FLEXManager["FLEXManager.sharedManager"]
        ShowExplorer["showExplorer()"]
        HideExplorer["hideExplorer()"]
    end
    
    subgraph "FLEX Core System"
        FLEXWindow["FLEXWindow"]
        ExplorerVC["FLEXExplorerViewController"]
        Toolbar["FLEX Toolbar"]
    end
    
    subgraph "Debug Features"
        NetworkMonitor["Network Monitoring"]
        ObjectExplorer["Object Exploration"]
        ViewHierarchy["View Hierarchy"]
        FileSystem["File Browser"]
    end
    
    AppDelegate --> FLEXManager
    ViewController --> FLEXManager
    DebugGesture --> ShowExplorer
    
    FLEXManager --> ShowExplorer
    FLEXManager --> HideExplorer
    
    ShowExplorer --> FLEXWindow
    FLEXWindow --> ExplorerVC
    ExplorerVC --> Toolbar
    
    ExplorerVC --> NetworkMonitor
    ExplorerVC --> ObjectExplorer
    ExplorerVC --> ViewHierarchy
    ExplorerVC --> FileSystem
```

Sources: [README.md:33-67]()

### Basic Usage Patterns

**Objective-C Integration:**
```objc
#if DEBUG
#import "FLEXManager.h"
#endif

- (void)handleDebugGesture:(UITapGestureRecognizer *)tapRecognizer {
#if DEBUG
    if (tapRecognizer.state == UIGestureRecognizerStateRecognized) {
        [[FLEXManager sharedManager] showExplorer];
    }
#endif
}
```

**Swift Integration:**
```swift
#if DEBUG
import FLEX
#endif

func handleDebugGesture() {
    #if DEBUG
    FLEXManager.shared.showExplorer()
    #endif
}
```

**Simulator Keyboard Shortcuts:**
- Press `f` to toggle FLEX toolbar
- Press `?` for full shortcut list
- Custom shortcuts via `registerSimulatorShortcutWithKey:modifiers:action:description:`

Sources: [README.md:39-67](), [README.md:96-99]()

## Release Build Exclusion Strategies

### Platform-Specific Exclusion Methods

```mermaid
graph TD
    IntegrationMethod{"Integration Method"} --> CocoaPods["CocoaPods"]
    IntegrationMethod --> SPM["Swift Package Manager"]
    IntegrationMethod --> Carthage["Carthage"]
    IntegrationMethod --> Manual["Manual/Buck"]
    
    CocoaPods --> PodsConfig["Podfile Configuration"]
    PodsConfig --> PodsDebugOnly[":configurations => ['Debug']"]
    
    SPM --> SPMConfig["Build Settings"]
    SPMConfig --> SPMExclude["Excluded Source File Names: FLEX*"]
    
    Carthage --> CartConfig["Build Scripts"]
    CartConfig --> CartConditional["Conditional copy-frameworks script"]
    
    Manual --> ManualConfig["Build Settings"]
    ManualConfig --> ManualExclude["Excluded Source File Names: FLEX*"]
    
    PodsDebugOnly --> AutoExclusion["Automatic Release Exclusion"]
    SPMExclude --> ManualExclusion["Manual Build Configuration"]
    CartConditional --> ManualExclusion
    ManualExclude --> ManualExclusion
```

### CocoaPods Exclusion

Most straightforward approach - automatic exclusion:

```ruby
pod 'FLEX', :configurations => ['Debug']
```

No additional configuration required.

### Swift Package Manager Exclusion

Configure in Xcode Build Settings:
1. Navigate to `Build Settings > Build Options > Excluded Source File Names`
2. Set Release configuration value to `FLEX*`

### Carthage Exclusion

Multi-step process:
1. Add framework path to Framework Search Paths: `$(PROJECT_DIR)/Carthage/Build/iOS`
2. Create conditional Run Script Phase:
```shell
if [ "$CONFIGURATION" == "Debug" ]; then
  /usr/local/bin/carthage copy-frameworks
fi
```
3. Add `$(SRCROOT)/Carthage/Build/iOS/FLEX.framework` as script input file

### Manual Integration Exclusion

Same as SPM - use `Excluded Source File Names` build setting with `FLEX*` pattern for Release builds.

Sources: [README.md:192-233]()

## Advanced Configuration

### Compiler and Build Settings

FLEX requires specific compiler configurations for optimal operation:

**C++ Language Standard:** `gnu++11` (required for `FLEXSwiftInternal.mm`)

**Warning Suppression Flags:**
- `-Wno-unsupported-availability-guard`
- `-Wno-deprecated-declarations`
- `-Wno-strict-prototypes`

**Header Search Paths:** Automatically configured by package managers, but manual integration requires proper path setup.

### Public API Headers

Key public headers for integration:

| Header Category | Files |
|----------------|-------|
| Core Management | `FLEXManager.h` |
| UI Controllers | `FLEXTableViewController.h`, `FLEXExplorerViewController.h` |
| Utilities | `FLEXMacros.h`, `FLEXAlert.h`, `FLEXResources.h` |
| Extensions | `FLEXGlobalsEntry.h`, `FLEXShortcut.h` |
| File Browser | `FLEXFileBrowserController.h` |

Sources: [FLEX.podspec:43-58](), [Package.swift:37-43](), [generate-spm-headers.sh:27-65]()

## Troubleshooting Integration Issues

### Common Integration Problems

| Issue | Symptom | Solution |
|-------|---------|----------|
| Build Errors | Undefined symbols | Check framework dependencies |
| Warning Flood | Excessive compiler warnings | Add warning suppression flags |
| Release Crash | App crashes in release | Verify FLEX exclusion configuration |
| Missing Headers | Import errors | Check public header configuration |

### Debug Integration Verification

Verify successful integration:

1. **Build Success:** Project builds without errors in Debug configuration
2. **Runtime Availability:** `FLEXManager.sharedManager` accessible in debug code
3. **UI Appearance:** FLEX toolbar appears when `showExplorer` is called
4. **Release Exclusion:** Release builds succeed without FLEX references

### Framework Dependencies

FLEX requires these system frameworks:
- **Core:** Foundation, UIKit, CoreGraphics
- **Media:** ImageIO, QuartzCore, WebKit  
- **System:** Security, SceneKit
- **Libraries:** libz, libsqlite3, libstdc++

Missing dependencies will cause linker errors during build.

Sources: [FLEX.podspec:35-42](), [Package.swift:46-53](), [README.md:235-239]()