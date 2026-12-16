<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 8 Version Information · fetched 2026-11-16 -->

# Version Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libxhook/jni/xh_version.c](libxhook/jni/xh_version.c)
- [xhookwrapper/xhook/build.gradle](xhookwrapper/xhook/build.gradle)

</details>



This document details xHook's versioning system, how version information is defined within the codebase, and how application developers can access version information at runtime. For information about building and integrating xHook into your projects, see [Build and Integration](#6).

## Versioning Scheme

xHook follows a semantic versioning scheme with three components:

- **MAJOR**: Incremented for incompatible API changes
- **MINOR**: Incremented for backward-compatible functionality additions
- **PATCH** (referred to as EXTRA in the code): Incremented for backward-compatible bug fixes

The current version of xHook is **1.2.0**.

```mermaid
graph TD
    subgraph "Semantic Version Structure"
        Major["MAJOR (1)"]
        Minor["MINOR (2)"]
        Extra["EXTRA/PATCH (0)"]
        Combined["Combined Version: 1.2.0"]
        
        Major -->|"Shifted left by 16 bits"| Combined
        Minor -->|"Shifted left by 8 bits"| Combined
        Extra -->|"Added directly"| Combined
    end
```

Sources: [libxhook/jni/xh_version.c:26-28](), [libxhook/jni/xh_version.c:30]()

## Version Implementation

The version information is defined in two primary locations within the codebase:

1. **Native Library**: In `xh_version.c`, where version components are defined as macros and combined into an integer value
2. **Java Wrapper**: In `build.gradle`, where the version string is defined for the Android library

```mermaid
classDiagram
    class XhVersionConstants {
        +XH_VERSION_MAJOR: 1
        +XH_VERSION_MINOR: 2
        +XH_VERSION_EXTRA: 0
        +XH_VERSION: ((MAJOR << 16) | (MINOR << 8) | EXTRA)
        +XH_VERSION_STR: "1.2.0"
        +XH_VERSION_ARCH: "arm|aarch64|x86|x86_64"
        +XH_VERSION_STR_FULL: "libxhook 1.2.0 (arch)"
    }
    
    class XhVersionAPI {
        +unsigned int xh_version()
        +const char* xh_version_str()
        +const char* xh_version_str_full()
    }
    
    class BuildSystem {
        +version: "1.2.0"
        +groupId: "com.qiyi.xhook"
        +artifactId: "xhook"
    }
    
    XhVersionConstants ..> XhVersionAPI: provides values
    BuildSystem ..> "Android Library": defines version for
```

Sources: [libxhook/jni/xh_version.c:22-66](), [xhookwrapper/xhook/build.gradle:4](), [xhookwrapper/xhook/build.gradle:38-40]()

### Native Version Definition

In the native code, the version is defined using macros and combined into a single integer:

```c
#define XH_VERSION_MAJOR 1  
#define XH_VERSION_MINOR 2
#define XH_VERSION_EXTRA 0

#define XH_VERSION ((XH_VERSION_MAJOR << 16) | (XH_VERSION_MINOR <<  8) | (XH_VERSION_EXTRA))
```

The version number is encoded as a 32-bit unsigned integer where:
- Major version occupies bits 16-23
- Minor version occupies bits 8-15
- Extra/patch version occupies bits 0-7

This encoding allows for easy comparison of version numbers using integer comparison operators.

Sources: [libxhook/jni/xh_version.c:26-30]()

### Architecture-Specific Versioning

xHook includes architecture information in its version string, with support for:

| Architecture | Identifier in Version String |
|--------------|------------------------------|
| ARM 32-bit   | arm                          |
| ARM 64-bit   | aarch64                      |
| x86 32-bit   | x86                          |
| x86 64-bit   | x86_64                       |
| Other        | unknown                      |

This allows applications to identify which architecture variant of the library they're using.

Sources: [libxhook/jni/xh_version.c:39-49]()

### Version String Formatting

xHook provides two string representations of its version:

1. **Basic version string**: Just the version number (e.g., "1.2.0")
2. **Full version string**: Includes library name and architecture (e.g., "libxhook 1.2.0 (arm)")

```c
#define XH_VERSION_STR XH_VERSION_TO_STR(XH_VERSION_MAJOR) "." \
                       XH_VERSION_TO_STR(XH_VERSION_MINOR) "." \
                       XH_VERSION_TO_STR(XH_VERSION_EXTRA)

#define XH_VERSION_STR_FULL "libxhook "XH_VERSION_STR" ("XH_VERSION_ARCH")"
```

Sources: [libxhook/jni/xh_version.c:35-37](), [libxhook/jni/xh_version.c:51]()

## Retrieving Version Information

Applications using xHook can retrieve version information at runtime through three API functions:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XHook as "xHook Library"
    
    App->>XHook: xh_version()
    XHook-->>App: Returns unsigned int (0x010200 for v1.2.0)
    
    App->>XHook: xh_version_str()
    XHook-->>App: Returns "1.2.0"
    
    App->>XHook: xh_version_str_full()
    XHook-->>App: Returns "libxhook 1.2.0 (arch)"
```

The API functions are:

1. **`unsigned int xh_version()`**: Returns the numeric representation of the version (e.g., `0x010200` for version 1.2.0)
2. **`const char *xh_version_str()`**: Returns the version as a string (e.g., "1.2.0")
3. **`const char *xh_version_str_full()`**: Returns the full version string with architecture information (e.g., "libxhook 1.2.0 (arm)")

These functions can be useful for:
- Logging which version of xHook is being used
- Ensuring compatibility with specific versions
- Implementing version-dependent logic

Sources: [libxhook/jni/xh_version.c:53-66]()

## Java Wrapper Version Information

The Java wrapper library (Android AAR package) also maintains version information in its build configuration:

```gradle
def version = "1.2.0"

// Later used in the pom configuration
pom.version = "$version"
pom.artifactId = "xhook"
pom.groupId = "com.qiyi.xhook"
```

This version number is used when publishing the library through Maven repositories and should match the native library version to ensure consistency.

Sources: [xhookwrapper/xhook/build.gradle:4](), [xhookwrapper/xhook/build.gradle:38-40]()

## Version Compatibility Considerations

When using xHook in your applications, consider the following:

1. **API Compatibility**: Major version changes may introduce incompatible API changes
2. **Binary Compatibility**: Ensure the native library version matches the Java wrapper version
3. **Architecture Compatibility**: Use the appropriate architecture variant for your target devices
4. **Android Version Compatibility**: The current version supports Android API level 14 and above

The current version (1.2.0) is compiled with:
- Minimum SDK version: 14
- Target SDK version: 29
- Java compatibility: 1.6

Sources: [xhookwrapper/xhook/build.gradle:9-11](), [xhookwrapper/xhook/build.gradle:13-16]()

## Checking Version Compatibility

When implementing version checks in your application, you can use code like this:

```c
// Check if xHook version is at least 1.2.0
if (xh_version() >= 0x010200) {
    // Use features available in 1.2.0 and above
} else {
    // Fall back to older approach
}

// Log the version being used
const char *version = xh_version_str_full();
// Log the version string
```

This allows your application to adapt to different versions of xHook if necessary.

Sources: [libxhook/jni/xh_version.c:53-56](), [libxhook/jni/xh_version.c:64-66]()