<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 10 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tests/doTests.py](Tests/doTests.py)

</details>



This document covers the testing framework and development workflow for the class-dump project. The testing infrastructure provides comprehensive validation of class-dump functionality across different platforms, architectures, and binary types through automated comparison testing.

For information about the command-line interface and usage patterns, see [Command Line Interface](#8). For details about specific utility tools, see [Utility Applications](#9).

## Testing Framework Overview

The class-dump project uses a comprehensive Python-based testing framework that validates functionality by comparing output between different versions of the tool. The primary testing infrastructure is implemented in `Tests/doTests.py`, which provides automated testing across multiple platforms and architectures.

### Test Framework Architecture

```mermaid
graph TB
    doTests["doTests.py<br/>Main Test Controller"]
    
    subgraph "Platform Detection"
        xcodebuild["xcodebuild<br/>SDK Detection"]
        sdkPaths["SDK Path Resolution"]
        developerRoot["Developer Root Discovery"]
    end
    
    subgraph "Test Data Sources"
        macFrameworks["mac_frameworks()<br/>System & Xcode Frameworks"]
        macApps["mac_apps()<br/>Applications"]
        macBundles["mac_bundles()<br/>Bundles & Plugins"]
        iosFrameworks["build_ios_paths()<br/>iOS SDK Frameworks"]
    end
    
    subgraph "Binary Analysis"
        archDetection["--list-arches<br/>Architecture Detection"]
        binaryTypes["Framework/App/Bundle<br/>Classification"]
    end
    
    subgraph "Test Execution"
        oldCD["OLD_CD<br/>Reference Version"]
        newCD["NEW_CD<br/>Version Under Test"]
        testOutput["Test Output Generation"]
    end
    
    subgraph "Result Comparison"
        testDirOld["TESTDIR_OLD<br/>/tmp/cdt/old"]
        testDirNew["TESTDIR_NEW<br/>/tmp/cdt/new"]
        diffTool["ksdiff<br/>Visual Comparison"]
    end
    
    doTests --> xcodebuild
    doTests --> macFrameworks
    doTests --> macApps
    doTests --> macBundles
    doTests --> iosFrameworks
    
    macFrameworks --> archDetection
    macApps --> archDetection
    macBundles --> archDetection
    iosFrameworks --> archDetection
    
    archDetection --> oldCD
    archDetection --> newCD
    
    oldCD --> testDirOld
    newCD --> testDirNew
    
    testDirOld --> diffTool
    testDirNew --> diffTool
```

Sources: [Tests/doTests.py:1-292]()

### Test Configuration Constants

The testing framework uses several key configuration constants that define the test environment:

| Constant | Purpose | Default Value |
|----------|---------|---------------|
| `TESTDIR` | Base test directory | `/tmp/cdt` |
| `TESTDIR_OLD` | Reference output directory | `/tmp/cdt/old` |
| `TESTDIR_NEW` | New version output directory | `/tmp/cdt/new` |
| `OLD_CD` | Reference class-dump binary | `~/Unix/bin/class-dump-3.5` |
| `NEW_CD` | Development class-dump binary | `/Local/nygard/Debug/class-dump` |
| `ARCH_CD` | Architecture detection binary | `/Local/nygard/Debug/class-dump` |

Sources: [Tests/doTests.py:45-58]()

## Test Data Source Discovery

The testing framework automatically discovers test targets from system locations, providing comprehensive coverage of real-world binaries.

### Platform-Specific Path Discovery

```mermaid
flowchart TD
    platformCheck{Platform Type}
    
    platformCheck -->|macOS| macPaths["Mac Path Discovery"]
    platformCheck -->|iOS| iosPaths["iOS Path Discovery"]
    
    macPaths --> macFrameworkPaths["mac_frameworks()<br/>System & Xcode Frameworks"]
    macPaths --> macAppPaths["mac_apps()<br/>Applications"]
    macPaths --> macBundlePaths["mac_bundles()<br/>Bundles & Plugins"]
    
    iosPaths --> iosFrameworkPaths["build_ios_paths()<br/>SDK Frameworks"]
    
    subgraph "Mac Framework Locations"
        sysFrameworks["/System/Library/Frameworks"]
        privFrameworks["/System/Library/PrivateFrameworks"]
        devFrameworks["developer_root/Library/Frameworks"]
        xcodeFrameworks["developer_root/../Frameworks"]
    end
    
    subgraph "Mac Application Locations"
        apps["/Applications"]
        utilities["/Applications/Utilities"]
        coreServices["/System/Library/CoreServices"]
        userApps["~/Applications"]
    end
    
    subgraph "iOS Framework Locations"
        iosSystemFrameworks["sdk_root/System/Library/Frameworks"]
        iosPrivateFrameworks["sdk_root/System/Library/PrivateFrameworks"]
    end
    
    macFrameworkPaths --> sysFrameworks
    macFrameworkPaths --> privFrameworks
    macFrameworkPaths --> devFrameworks
    macFrameworkPaths --> xcodeFrameworks
    
    macAppPaths --> apps
    macAppPaths --> utilities
    macAppPaths --> coreServices
    macAppPaths --> userApps
    
    iosFrameworkPaths --> iosSystemFrameworks
    iosFrameworkPaths --> iosPrivateFrameworks
```

Sources: [Tests/doTests.py:66-115]()

### Test Target Filtering

The framework applies filtering to exclude problematic binaries:

```python
apps = [app for app in apps if not os.path.basename(app).startswith("Hopper")]
```

This filtering removes applications that may cause issues during testing, such as reverse engineering tools that might interfere with the analysis process.

Sources: [Tests/doTests.py:196]()

## Architecture Detection and Testing

The testing framework handles multi-architecture binaries by detecting available architectures and testing each one separately.

### Architecture Detection Process

```mermaid
sequenceDiagram
    participant TF as "Test Framework"
    participant ARCH_CD as "class-dump --list-arches"
    participant Binary as "Target Binary"
    participant TestGen as "Test Generation"
    
    TF->>ARCH_CD: Execute with --list-arches
    ARCH_CD->>Binary: Analyze Mach-O headers
    Binary-->>ARCH_CD: Return architecture list
    ARCH_CD-->>TF: Architecture string (space-separated)
    
    Note over TF: Parse architecture list
    
    loop For each architecture
        TF->>TestGen: Generate test for architecture
        Note over TestGen: Create OLD_CD and NEW_CD test runs
        TestGen-->>TF: Test output files
    end
    
    Note over TF: Handle "none" case for non-Mach-O files
```

Sources: [Tests/doTests.py:217-250]()

The architecture detection uses the `--list-arches` option to determine which architectures are present in each binary:

```python
proc = Popen([ARCH_CD, "--list-arches", path], shell=False, stdout=PIPE)
arches = proc.stdout.readline().rstrip().split(" ")
```

For each detected architecture, the framework generates separate test runs with the `--arch` option to ensure architecture-specific functionality is validated.

Sources: [Tests/doTests.py:217-218]()

## Test Execution Workflow

The testing process follows a systematic approach to generate comparable output from both reference and development versions of class-dump.

### Test Command Generation

```mermaid
graph LR
    subgraph "Command Construction"
        baseCmd["Base Command"]
        archOpt["Architecture Option"]
        platformOpts["Platform Options"]
        finalCmd["Final Command"]
    end
    
    subgraph "Output File Naming"
        baseName["Binary Base Name"]
        extension["Binary Extension"]
        architecture["Architecture"]
        outputName["Output Filename"]
    end
    
    subgraph "Execution Context"
        oldVersion["OLD_CD Reference"]
        newVersion["NEW_CD Development"]
        outputDir["Output Directory"]
    end
    
    baseCmd --> archOpt
    archOpt --> platformOpts
    platformOpts --> finalCmd
    
    baseName --> outputName
    extension --> outputName
    architecture --> outputName
    
    finalCmd --> oldVersion
    finalCmd --> newVersion
    outputName --> outputDir
    
    oldVersion --> outputDir
    newVersion --> outputDir
```

Sources: [Tests/doTests.py:224-250]()

### Command Option Handling

The framework applies different options based on the testing platform:

| Platform | Reference Options | Development Options |
|----------|-------------------|-------------------|
| macOS | `[]` (empty) | `[]` (empty) |
| iOS | `[]` (empty) | `["--sdk-root", sdk_root]` |

For iOS testing, the SDK root path is automatically detected using `xcodebuild -version -sdk iphoneos Path` and passed to the development version to ensure proper symbol resolution.

Sources: [Tests/doTests.py:171-183]()

## Test Output Organization

The testing framework organizes output files in a structured manner that facilitates comparison and analysis.

### Output File Naming Convention

Test output files follow a consistent naming pattern:

- Single architecture: `{basename}-{extension}.txt`
- Multi-architecture: `{basename}-{architecture}-{extension}.txt`
- No architecture info: `{basename}-{extension}.txt`

This naming scheme allows for easy identification of test results and automated comparison between reference and development versions.

Sources: [Tests/doTests.py:227-248]()

### Directory Structure

```mermaid
graph TB
    testDir["TESTDIR<br/>/tmp/cdt"]
    
    testDir --> oldDir["TESTDIR_OLD<br/>/tmp/cdt/old"]
    testDir --> newDir["TESTDIR_NEW<br/>/tmp/cdt/new"]
    testDir --> new32Dir["TESTDIR_NEW_32<br/>/tmp/cdt/new32"]
    testDir --> new64Dir["TESTDIR_NEW_64<br/>/tmp/cdt/new64"]
    
    oldDir --> oldOutput["Reference Version Output<br/>basename-arch-ext.txt"]
    newDir --> newOutput["Development Version Output<br/>basename-arch-ext.txt"]
    new32Dir --> arch32Output["32-bit Architecture Links"]
    new64Dir --> arch64Output["64-bit Architecture Links"]
    
    oldOutput -.-> comparison["Automated Comparison"]
    newOutput -.-> comparison
```

Sources: [Tests/doTests.py:45-49](), [Tests/doTests.py:204-206]()

## Development Workflow Integration

The testing framework integrates with common development tools to provide seamless validation during development.

### Automated Comparison

After test execution, the framework automatically launches a visual diff tool to compare results:

```python
Popen("ksdiff %s %s" % (TESTDIR_OLD, TESTDIR_NEW), shell=True)
```

This integration with `ksdiff` (Kaleidoscope's command-line tool) provides immediate visual feedback on differences between reference and development versions.

Sources: [Tests/doTests.py:258]()

### SDK Integration

The framework provides seamless integration with Xcode's SDK system:

```python
# Show available SDKs
subprocess.call(shlex.split("xcodebuild -showsdks"))

# Get SDK path
sdk_root = subprocess.check_output(shlex.split("xcodebuild -version -sdk %s Path" % args.sdk))
```

This allows developers to easily test against different SDK versions and ensures compatibility across iOS and macOS platforms.

Sources: [Tests/doTests.py:145](), [Tests/doTests.py:151]()

## Command Line Interface

The testing framework provides several command-line options for different testing scenarios:

| Option | Purpose | Usage |
|--------|---------|-------|
| `--show-sdks` | List available SDKs | `./doTests.py --show-sdks` |
| `--sdk <version>` | Specify SDK version | `./doTests.py --sdk macosx10.15` |
| `--ios` | Test iOS targets | `./doTests.py --ios` |

The framework supports testing against specific SDKs and platforms, enabling targeted validation of changes that might affect specific environments.

Sources: [Tests/doTests.py:137-146]()

---

