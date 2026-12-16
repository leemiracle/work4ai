<!-- source: DeepWiki mcp.deepwiki.com · repo Fuzion24/JustTrustMe · page 5 Android Manifest and Resources · fetched 2026-11-16 -->

# Android Manifest and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/AndroidManifest.xml](app/src/main/AndroidManifest.xml)
- [app/src/main/res/values-w820dp/dimens.xml](app/src/main/res/values-w820dp/dimens.xml)
- [app/src/main/res/values/dimens.xml](app/src/main/res/values/dimens.xml)

</details>



This document describes the Android Manifest configuration and resources used by the JustTrustMe Xposed module. The manifest file defines the module's identity and metadata for proper Xposed framework integration, while the resources provide minimal UI support. This page focuses exclusively on these configuration components, not their implementation in code.

For information about how the module integrates with the Xposed framework, see [Xposed Framework Integration](#3).

## Android Manifest Structure

The AndroidManifest.xml file for JustTrustMe is minimal but contains essential declarations required for functioning as an Xposed module:

### Manifest Configuration Diagram

```mermaid
graph TD
    A["AndroidManifest.xml"] -->|declares| B["package: just.trust.me"]
    A -->|configures| C["Application Element"]
    C -->|contains| D["Xposed Metadata Entries"]
    
    C -->|specifies| C1["allowBackup=true"]
    C -->|references| C2["app_name (@string)"]
    C -->|references| C3["AppTheme (@style)"]
    
    D -->|declares| D1["xposedmodule = true"]
    D -->|requires| D2["xposedminversion = 30"]
    D -->|describes as| D3["Kills SSL certificate validation"]
```

Sources: [app/src/main/AndroidManifest.xml:1-19]()

The manifest has a simple structure with:
- Package name declaration (`just.trust.me`)
- Basic application settings
- No activities, services, receivers, or other components
- Critical Xposed module metadata entries

### Xposed Module Metadata

The manifest includes three key metadata entries that define the application's role as an Xposed module:

| Metadata Key | Value | Purpose |
|--------------|-------|---------|
| `xposedmodule` | `true` | Identifies the application as an Xposed module |
| `xposedminversion` | `30` | Specifies minimum required Xposed framework version |
| `xposeddescription` | "Kills SSL certificate validation" | Describes module functionality |

Sources: [app/src/main/AndroidManifest.xml:9-17]()

These metadata entries are essential for the Xposed Installer application to:
1. Recognize JustTrustMe as a valid Xposed module
2. Verify compatibility with the installed Xposed framework
3. Display a description to users in the Xposed Installer interface

## Resource Files

The module includes minimal resource files that appear to be default values created during project initialization:

### Resource Structure Diagram

```mermaid
graph TD
    A["res/"] -->|contains| B["values/"]
    A -->|contains| C["values-w820dp/"]
    
    B -->|contains| B1["dimens.xml"]
    C -->|contains| C1["dimens.xml (large screens)"]
    
    B1 -->|defines| B11["activity_horizontal_margin: 16dp"]
    B1 -->|defines| B12["activity_vertical_margin: 16dp"]
    
    C1 -->|defines| C11["activity_horizontal_margin: 64dp"]
```

Sources:
- [app/src/main/res/values/dimens.xml:1-5]()
- [app/src/main/res/values-w820dp/dimens.xml:1-6]()

### Dimension Resources

The module contains two dimension resource files with standard margin values:

1. **Default dimensions** (`values/dimens.xml`):
   - `activity_horizontal_margin`: 16dp
   - `activity_vertical_margin`: 16dp

2. **Large screen dimensions** (`values-w820dp/dimens.xml`):
   - `activity_horizontal_margin`: 64dp (for screens wider than 820dp)

These dimension resources have minimal impact on the module's functionality since JustTrustMe doesn't implement any UI activities or layouts. They appear to be standard resources created by the Android project template.

## Integration with Module Operation

The AndroidManifest.xml plays a crucial role in the module's integration with the Xposed framework and its functionality:

### Manifest-to-Module Integration Diagram

```mermaid
graph TD
    A["AndroidManifest.xml"] -->|identifies as| B["Xposed Module"]
    
    B -->|enables loading by| C["Xposed Framework"]
    C -->|reads| D["assets/xposed_init"]
    D -->|points to| E["Main class"]
    
    E -->|implements| F["IXposedHookLoadPackage"]
    E -->|contains| G["handleLoadPackage()"]
    G -->|sets up| H["SSL Validation Hooks"]
```

Sources: [app/src/main/AndroidManifest.xml:9-17]()

The manifest serves as the entry point for Xposed framework integration:

1. The Xposed framework identifies applications with `xposedmodule=true` metadata
2. When found, it reads the `assets/xposed_init` file to locate the entry point class
3. The framework loads this class and calls its hook setup methods
4. This enables the module to intercept and modify SSL validation calls

## Build System Integration

The manifest and resources are integrated with the build system as shown:

### Build Integration Diagram

```mermaid
graph TD
    A["build.gradle"] -->|configures| B["AndroidManifest.xml"]
    A -->|processes| C["Resource Files"]
    
    B -->|packaged into| D["JustTrustMe.apk"]
    C -->|compiled into| D
    
    D -->|installed on| E["Android Device"]
    E -->|recognized by| F["Xposed Installer"]
    F -->|enables| G["SSL/TLS Bypass Functionality"]
```

During the build process:
1. Gradle reads and processes the manifest and resource files
2. They are packaged into the final APK
3. When installed, the Xposed Installer recognizes the module through its manifest metadata

For more details about the build system configuration, see [Build System](#4).

## Summary

The Android Manifest and resources in JustTrustMe serve these key purposes:

1. Identify the application as an Xposed module with specific version requirements
2. Provide a description of the module's functionality for the Xposed Installer
3. Define minimal UI resources (though they have little impact on core functionality)

While the manifest is minimal in structure, it is essential for proper Xposed framework integration, enabling the module to hook into and bypass SSL/TLS certificate validation across Android applications.

---

