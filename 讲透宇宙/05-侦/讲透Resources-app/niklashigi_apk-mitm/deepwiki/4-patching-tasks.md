<!-- source: DeepWiki mcp.deepwiki.com · repo niklashigi/apk-mitm · page 4 Patching Tasks · fetched 2026-11-16 -->

# Patching Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tasks/apply-patches.ts](src/tasks/apply-patches.ts)
- [src/tasks/copy-certificate-file.ts](src/tasks/copy-certificate-file.ts)

</details>



## Purpose and Overview

The Patching Tasks system is responsible for modifying Android APK files to enable HTTPS traffic inspection. This page describes the core patching operations that transform a standard APK into one that allows intercepting encrypted HTTPS communications. For information on how these tasks are integrated into the overall APK patching process, see [APK Patching Process](#3.2).

The patching tasks modify various components of an Android application to:
- Configure the app to trust user-supplied certificates
- Disable built-in certificate verification mechanisms
- Ensure proper system configuration for traffic interception

Sources: [src/tasks/apply-patches.ts:1-53]()

## Patching Task Organization

The patching process is organized as a series of discrete tasks that are executed sequentially on a decompiled APK. These tasks are orchestrated by the central `applyPatches` function.

```mermaid
flowchart TD
    subgraph "applyPatches function"
        APFunc["applyPatches()"]
        APFunc --> ModifyManifest["Modify AndroidManifest.xml"]
        APFunc --> CopyCert["Copy Certificate File"]
        APFunc --> CreateNetSec["Create Network Security Config"]
        APFunc --> DisablePinning["Disable Certificate Pinning"]
    end
    
    ModifyManifest --> |"sets"| UsesAppBundle["context.usesAppBundle"]
    CopyCert --> |"conditional on"| CertificatePath["certificatePath parameter"]
    
    subgraph "Parameters"
        decodeDir["decodeDir: path to decoded APK"]
        debuggable["debuggable: enable debug mode"]
        certificatePath["certificatePath: custom certificate"]
        mapsApiKey["mapsApiKey: Google Maps API key"]
    end
    
    decodeDir --> APFunc
    debuggable --> APFunc
    certificatePath --> APFunc
    mapsApiKey --> APFunc
```

The `applyPatches` function creates a series of Listr tasks that represent each patching operation. It accepts the path to the decoded APK directory and configuration options that modify its behavior:

- `debuggable`: Flag to enable debug mode in the patched APK
- `certificatePath`: Optional path to a custom certificate to be included in the app
- `mapsApiKey`: Optional Google Maps API key to inject

Sources: [src/tasks/apply-patches.ts:9-53]()

## Core Patching Tasks

The patching process consists of four main tasks, each responsible for a specific modification to the APK:

### 1. Manifest Modification

This task modifies the `AndroidManifest.xml` file to:
- Set the `android:networkSecurityConfig` attribute to point to the custom network security configuration
- Optionally set the `android:debuggable` flag
- Optionally inject a Google Maps API key if provided
- Store whether the app uses app bundles in the context for later tasks

```mermaid
flowchart LR
    subgraph "Manifest Modification"
        direction TB
        MM["modifyManifest()"]
        MM --> ReadManifest["Read AndroidManifest.xml"]
        ReadManifest --> ParseXML["Parse XML"]
        ParseXML --> AddNetSecConfig["Add networkSecurityConfig attribute"]
        AddNetSecConfig --> SetDebuggable["Set debuggable flag (if enabled)"]
        SetDebuggable --> InjectMapsKey["Inject Maps API key (if provided)"]
        InjectMapsKey --> DetectAppBundle["Detect App Bundle usage"]
        DetectAppBundle --> WriteManifest["Write modified manifest"]
    end
```

This task runs first because it establishes the foundation for the security configuration that other tasks will build upon.

Sources: [src/tasks/apply-patches.ts:22-33]()

### 2. Certificate File Integration

If a certificate path is provided, this task copies the certificate file to the correct location within the APK structure:

```mermaid
flowchart LR
    subgraph "Certificate File Integration"
        direction TB
        CF["copyCertificateFile()"]
        CF --> CreateRawDir["Create res/raw directory"]
        CreateRawDir --> CopyFile["Copy certificate to res/raw/"]
    end
    
    CertPath["Certificate File Path"] --> CF
    DecodeDir["Decoded APK Directory"] --> CF
```

The certificate file is placed in the `res/raw/` directory of the APK, where it can be referenced by the Network Security Configuration. This task is skipped if no certificate path is provided.

Sources: [src/tasks/apply-patches.ts:34-39](), [src/tasks/copy-certificate-file.ts:1-18]()

### 3. Network Security Configuration

This task creates or replaces the app's Network Security Configuration file:

```mermaid
flowchart LR
    subgraph "Network Security Configuration"
        direction TB
        NSC["createNetworkSecurityConfig()"]
        NSC --> CreateXmlFile["Create nsc_mitm.xml file"]
        CreateXmlFile --> ConfigureTrustAnchors["Configure trust anchors"]
        ConfigureTrustAnchors --> EnableClearText["Enable cleartext traffic"]
        EnableClearText --> AllowUserCerts["Allow user certificates"]
        AllowUserCerts --> IncludeCert["Include custom certificate (if provided)"]
    end
```

The Network Security Configuration is an XML file that configures the app's network security policy. The patched configuration:
- Allows user-installed certificates to be trusted
- Enables cleartext (HTTP) traffic if necessary
- References the custom certificate if one was provided

This file is created at `res/xml/nsc_mitm.xml` and is referenced by the modified AndroidManifest.xml from the first task.

Sources: [src/tasks/apply-patches.ts:40-47]()

### 4. Certificate Pinning Bypass

This task disables certificate pinning mechanisms in the app's code:

```mermaid
flowchart TB
    subgraph "Certificate Pinning Bypass"
        direction TB
        DP["disableCertificatePinning()"]
        DP --> FindSmaliFiles["Find Smali Files"]
        FindSmaliFiles --> ProcessFiles["Process Files"]
        
        ProcessFiles --> IdentifyPinning["Identify Pinning Mechanisms"]
        IdentifyPinning --> PatchOkHttp["Patch OkHttp CertificatePinner"]
        IdentifyPinning --> PatchTrustManager["Patch X509TrustManager"]
        IdentifyPinning --> PatchSocketFactory["Patch SSLSocketFactory"]
        IdentifyPinning --> PatchCustomImpl["Patch Custom Implementations"]
        
        PatchOkHttp --> ModifySmali["Modify Smali Code"]
        PatchTrustManager --> ModifySmali
        PatchSocketFactory --> ModifySmali
        PatchCustomImpl --> ModifySmali
    end
```

Certificate pinning is a security technique used by apps to prevent MITM attacks by hardcoding trusted certificate information. This task scans the app's decompiled code (in Smali format) and applies various patches to disable these pinning mechanisms, including:

- Patching OkHttp's `CertificatePinner` class
- Modifying implementations of `X509TrustManager`
- Patching custom SSL socket factories
- Disabling other common certificate validation mechanisms

This is the most complex patching task as it needs to handle various pinning implementations across different libraries and custom code.

Sources: [src/tasks/apply-patches.ts:48-51]()

## Patching Task Dependencies and Flow

The patching tasks have dependencies and must be executed in a specific order to work correctly.

```mermaid
graph TD
    subgraph "Patching Task Flow"
        A["1. Modify Manifest"] -->|"Configures app to use"| B["3. Network Security Config"]
        C["2. Copy Certificate"] -->|"Makes certificate available to"| B
        B -->|"Allows trust of non-system CA"| D["4. Disable Certificate Pinning"]
    end
    
    subgraph "Input Files"
        AM["AndroidManifest.xml"]
        CERT["User Certificate (optional)"]
    end
    
    subgraph "Output Files"
        NSC["res/xml/nsc_mitm.xml"]
        RAWCERT["res/raw/<certificate>"]
        MODSMALI["Modified Smali Files"]
        MODAM["Modified AndroidManifest.xml"]
    end
    
    AM --> A
    A --> MODAM
    CERT --> C
    C --> RAWCERT
    B --> NSC
    D --> MODSMALI
```

The tasks execute in this order because:

1. **Manifest Modification** must happen first to configure the app to use the custom network security configuration and set other app-wide properties

2. **Certificate File Integration** copies the certificate file (if provided) to the location where it can be referenced by the network security configuration

3. **Network Security Configuration** creates the security policy that enables the app to trust user certificates and the custom certificate

4. **Certificate Pinning Bypass** modifies code that would otherwise bypass the network security configuration settings by implementing certificate pinning at the code level

This ordering ensures that all mechanisms that might prevent HTTPS inspection are properly disabled.

Sources: [src/tasks/apply-patches.ts:21-52]()

## Technical Implementation

The patching tasks are implemented using the Listr task library, which provides a structured way to:
- Execute tasks sequentially
- Display progress and status
- Handle errors and task dependencies

Each task is defined with a title for user feedback and a task function that performs the actual patching operation:

| Task | Title | Function | Conditional |
|------|-------|----------|-------------|
| 1 | Modifying app manifest | `modifyManifest()` | Always runs |
| 2 | Copying certificate file | `copyCertificateFile()` | Only if `certificatePath` is provided |
| 3 | Replacing network security config | `createNetworkSecurityConfig()` | Always runs |
| 4 | Disabling certificate pinning | `disableCertificatePinning()` | Always runs |

The `applyPatches` function returns the configured Listr task list, which is then executed by the caller, typically as part of a larger APK patching process.

Sources: [src/tasks/apply-patches.ts:21-52]()

## Patching Task Context Sharing

The patching tasks can share information through a context object. For example, the manifest modification task sets a `usesAppBundle` flag in the context that can be used by subsequent tasks or the calling process:

```mermaid
sequenceDiagram
    participant Caller as "Calling Process"
    participant AP as "applyPatches()"
    participant MM as "modifyManifest()"
    participant CF as "copyCertificateFile()"
    participant NSC as "createNetworkSecurityConfig()"
    participant DP as "disableCertificatePinning()"
    
    Caller->>AP: Execute with options
    AP->>MM: Execute
    MM-->>AP: Set context.usesAppBundle
    
    AP->>CF: Execute if certificatePath provided
    AP->>NSC: Execute
    AP->>DP: Execute
    
    AP-->>Caller: Return with updated context
```

This context sharing allows tasks to influence the behavior of subsequent tasks or provide information back to the calling process.

Sources: [src/tasks/apply-patches.ts:24-32]()

## Related Pages

For more detailed information about each individual patching task, refer to these specific pages:

- [Certificate Pinning Bypass](#4.1)
- [Manifest Modification](#4.2)
- [Network Security Configuration](#4.3)
- [Certificate File Integration](#4.4)

For information on how these tasks are integrated into the overall APK patching process, see [APK Patching Process](#3.2).

---

