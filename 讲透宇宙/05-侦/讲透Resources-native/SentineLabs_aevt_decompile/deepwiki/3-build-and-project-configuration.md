<!-- source: DeepWiki mcp.deepwiki.com · repo SentineLabs/aevt_decompile · page 3 Build and Project Configuration · fetched 2026-11-16 -->

# Build and Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile.xcodeproj/project.pbxproj](aevt_decompile.xcodeproj/project.pbxproj)

</details>



This page provides an architectural overview of how the Xcode project and associated build metadata are structured for the `aevt_decompile` codebase. The project is organized as a standard macOS command-line utility project configured via an Xcode project bundle.

As a parent page, this section covers high-level concepts and structural relationships. For detailed implementation breakdown of individual build settings, target definitions, and IDE workspace metadata, refer to the following child pages:
- [Xcode Target and Build Settings](#3.1)
- [Workspace and IDE Metadata](#3.2)

## Xcode Target and Build Settings

The core project configuration is defined within the project control file `aevt_decompile.xcodeproj/project.pbxproj` [aevt_decompile.xcodeproj/project.pbxproj:1-203]. The build system defines a single native tool target named `aevt_decompile` [aevt_decompile.xcodeproj/project.pbxproj:67-84] that compiles the single-file Objective-C implementation `main.m` into a standalone command-line executable.

Build phases for the target consist of source compilation (`PBXSourcesBuildPhase`), framework linking (`PBXFrameworksBuildPhase`), and a copy files phase (`PBXCopyFilesBuildPhase`) [aevt_decompile.xcodeproj/project.pbxproj:71-75]. Configurations are partitioned into `Debug` and `Release` profiles [aevt_decompile.xcodeproj/project.pbxproj:128-187], enforcing strict Clang analyzer warnings, Automatic Reference Counting (`CLANG_ENABLE_OBJC_ARC`), and targeting macOS 10.15 (`MACOSX_DEPLOYMENT_TARGET = 10.15`) [aevt_decompile.xcodeproj/project.pbxproj:180].

Target Architecture and Build Phases
```mermaid
graph TD
  Proj["PBXProject \"Project object\""] --> Target["PBXNativeTarget \"aevt_decompile\""]
  Target --> SrcPhase["PBXSourcesBuildPhase \"Sources\""]
  Target --> FwkPhase["PBXFrameworksBuildPhase \"Frameworks\""]
  Target --> CopyPhase["PBXCopyFilesBuildPhase \"CopyFiles\""]
  SrcPhase --> BuildFile["PBXBuildFile \"main.m in Sources\""]
  BuildFile --> FileRef["PBXFileReference \"main.m\""]
```
Sources: `aevt_decompile.xcodeproj/project.pbxproj` [aevt_decompile.xcodeproj/project.pbxproj:1-203]

For a deep dive into the target definition, build phases, and compiler settings, see [Xcode Target and Build Settings](#3.1).

## Workspace and IDE Metadata

In addition to the core project file, the Xcode project bundle and workspace directories contain supporting metadata files that govern build configurations, user schemes, and environment sanity checks. These components ensure that Xcode correctly initializes the project container and tracks local user-specific scheme states without altering core compilation logic.

The configuration lists link build attributes directly to target specifications, defining optimization flags and developer attributes such as `INSTALL_OWNER` [aevt_decompile.xcodeproj/project.pbxproj:179].

Build Configuration Hierarchy
```mermaid
graph TD
  TargetConf["Build configuration list for PBXNativeTarget"] --> DebugConfig["XCBuildConfiguration \"Debug\""]
  TargetConf --> RelConfig["XCBuildConfiguration \"Release\""]
  DebugConfig --> Settings["BuildSettings \"MACOSX_DEPLOYMENT_TARGET = 10.15\""]
  RelConfig --> Settings
```
Sources: `aevt_decompile.xcodeproj/project.pbxproj` [aevt_decompile.xcodeproj/project.pbxproj:67-187]

For a complete breakdown of workspace data files and scheme management, see [Workspace and IDE Metadata](#3.2).

---

