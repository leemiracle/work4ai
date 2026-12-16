<!-- source: DeepWiki mcp.deepwiki.com · repo Fuzion24/JustTrustMe · page 3 Xposed Framework Integration · fetched 2026-11-16 -->

# Xposed Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/libs/XposedBridgeApi.jar](app/libs/XposedBridgeApi.jar)
- [app/src/main/AndroidManifest.xml](app/src/main/AndroidManifest.xml)
- [app/src/main/assets/xposed_init](app/src/main/assets/xposed_init)
- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



## Purpose and Scope

This document explains how the JustTrustMe module integrates with the Xposed Framework to bypass SSL/TLS certificate validation in Android applications. It covers the initialization process, hook mechanisms, and how the module intercepts SSL validation methods across various Android components and libraries. For information about the specific SSL validation bypass mechanisms, see [SSL/TLS Validation Bypass Architecture](#2).

## Xposed Framework Overview

Xposed is a framework that allows modules to modify the behavior of Android applications and system components without altering their source code. JustTrustMe leverages this capability to intercept and modify SSL validation methods at runtime.

## Module Registration and Initialization

JustTrustMe registers itself with the Xposed Framework through configuration in the AndroidManifest.xml and the xposed_init file. This initialization process enables the module to receive callbacks when target applications are loaded.

```mermaid
sequenceDiagram
    participant "Xposed Framework" as XF
    participant "xposed_init file" as XI
    participant "Main class" as Main
    participant "Target Application" as App
    
    XF->>XI: Read entry point
    XI->>XF: Return "just.trust.me.Main"
    XF->>Main: Load Main class
    XF->>Main: Call handleLoadPackage(LoadPackageParam)
    Main->>XF: Register hooks using XposedHelpers
    XF->>App: Monitor method calls
    App-->>XF: Method call intercepted
    XF-->>Main: Execute hook implementation
    Main-->>App: Return modified result (bypass validation)
```

Sources:
- [app/src/main/AndroidManifest.xml:9-17]()
- [app/src/main/assets/xposed_init:1]()
- [app/src/main/java/just/trust/me/Main.java:64-69]()

## Key Integration Components

JustTrustMe's integration with Xposed is managed through several key components:

| Component | Description | File Location |
|-----------|-------------|---------------|
| `IXposedHookLoadPackage` | Interface implemented by the Main class | [Main.java:64]() |
| `handleLoadPackage()` | Primary method for setting up hooks | [Main.java:69-327]() |
| `xposed_init` | File specifying the entry point class | [xposed_init:1]() |
| Manifest meta-data | Declares module properties | [AndroidManifest.xml:9-17]() |

## Hook Mechanism

The module uses different hook strategies to intercept SSL validation methods across various components. These hooks are registered in the `handleLoadPackage()` method.

```mermaid
graph TB
    subgraph "Hook Registration Methods"
        FR["findAndHookMethod()"]
        FC["findAndHookConstructor()"]
    end
    
    subgraph "Hook Implementation Types"
        MR["XC_MethodReplacement"]
        MH["XC_MethodHook"]
        DN["DO_NOTHING"]
    end
    
    subgraph "Custom SSL Trust Components"
        TM["ImSureItsLegitTrustManager"]
        ETM["ImSureItsLegitExtendedTrustManager"]
        HV["ImSureItsLegitHostnameVerifier"]
        SF["TrustAllSSLSocketFactory"]
    end
    
    Main["Main.handleLoadPackage()"] --> FR
    Main --> FC
    
    FR --> MR
    FR --> MH
    FR --> DN
    FC --> MH
    
    MR --> TM
    MH --> ETM
    MH --> HV
    MH --> SF
```

Sources:
- [app/src/main/java/just/trust/me/Main.java:48-62]()
- [app/src/main/java/just/trust/me/Main.java:574-610]()
- [app/src/main/java/just/trust/me/Main.java:612-638]()
- [app/src/main/java/just/trust/me/Main.java:640-646]()
- [app/src/main/java/just/trust/me/Main.java:649-682]()

## Target Hook Categories

JustTrustMe hooks into various SSL/TLS validation methods across different categories of Android components and libraries:

```mermaid
graph TB
    subgraph "Main Entry Point"
        Main["handleLoadPackage(LoadPackageParam)"]
    end
    
    subgraph "Hook Categories"
        JSSE["JSSE Hooks"]
        Apache["Apache HTTP Client Hooks"]
        WebView["WebView Hooks"]
        Android["Android TrustManagerImpl Hooks"]
        ThirdParty["Third-Party Library Hooks"]
    end
    
    subgraph "Third-Party Libraries"
        OkHttp["OkHttp"]
        HttpClient["HttpClientAndroidLib"]
        XUtils["xUtils"]
    end
    
    Main --> JSSE
    Main --> Apache
    Main --> WebView
    Main --> Android
    Main --> ThirdParty
    
    ThirdParty --> OkHttp
    ThirdParty --> HttpClient
    ThirdParty --> XUtils
```

Sources:
- [app/src/main/java/just/trust/me/Main.java:75-114]() (Apache Hooks)
- [app/src/main/java/just/trust/me/Main.java:175-209]() (JSSE Hooks)
- [app/src/main/java/just/trust/me/Main.java:212-231]() (WebView Hooks)
- [app/src/main/java/just/trust/me/Main.java:264-325]() (TrustManagerImpl Hooks)
- [app/src/main/java/just/trust/me/Main.java:447-571]() (Third-Party Library Hooks)

## Multi-dex Support

JustTrustMe implements special handling for applications that use multi-dex by hooking the Application's `attach` method. This ensures the module can intercept SSL validation methods that might be loaded in secondary dex files.

```mermaid
sequenceDiagram
    participant App as "Android Application"
    participant Xposed as "Xposed Framework"
    participant Main as "JustTrustMe Main"
    participant Context as "Context Object"
    participant ThirdParty as "Third-Party Libraries"
    
    App->>Xposed: Application.attach(Context) called
    Xposed->>Main: Execute hook on attach method
    Main->>Context: Get ClassLoader
    Main->>ThirdParty: Process OkHttp hooks
    Main->>ThirdParty: Process HttpClientAndroidLib hooks
    Main->>ThirdParty: Process xUtils hooks
```

Sources:
- [app/src/main/java/just/trust/me/Main.java:246-261]()
- [app/src/main/java/just/trust/me/Main.java:447-571]()

## Hook Implementation Details

When an SSL validation method is intercepted, JustTrustMe uses one of three main strategies to bypass the validation:

1. **Replace the method entirely** (`XC_MethodReplacement`): Replace the method with a version that always returns a successful result
2. **Modify method behavior** (`XC_MethodHook`): Intercept before/after the method execution to modify its parameters or return values
3. **Do nothing** (`DO_NOTHING`): Skip the validation logic completely

For example, to bypass `checkServerTrusted` verification:

```mermaid
graph TD
    App["Android App"] --> SSLMethod["SSL Validation Method"]
    SSLMethod --> Xposed["Xposed Bridge"]
    Xposed --> Hook["JustTrustMe Hook"]
    Hook --> CustomImpl["Custom Implementation"]
    CustomImpl --> Bypass["Always Return Valid"]
    Bypass --> App
```

Sources:
- [app/src/main/java/just/trust/me/Main.java:116-121]()
- [app/src/main/java/just/trust/me/Main.java:217-223]()
- [app/src/main/java/just/trust/me/Main.java:271-277]()

## Custom Trust Implementations

JustTrustMe provides custom implementations of trust-related classes that always verify certificates as valid:

| Custom Class | Extends/Implements | Purpose |
|--------------|-------------------|---------|
| `ImSureItsLegitTrustManager` | `X509TrustManager` | Always validates certificates for API < 24 |
| `ImSureItsLegitExtendedTrustManager` | `X509ExtendedTrustManager` | Always validates certificates for API ≥ 24 |
| `ImSureItsLegitHostnameVerifier` | `HostnameVerifier` | Always verifies hostnames |
| `TrustAllSSLSocketFactory` | `SSLSocketFactory` | Creates SSL sockets that trust all certificates |

Sources:
- [app/src/main/java/just/trust/me/Main.java:574-610]()
- [app/src/main/java/just/trust/me/Main.java:612-638]()
- [app/src/main/java/just/trust/me/Main.java:640-646]()
- [app/src/main/java/just/trust/me/Main.java:649-682]()

## Xposed Module Metadata

The module declares its relationship with Xposed through metadata tags in the AndroidManifest.xml:

```xml
<meta-data
    android:name="xposedmodule"
    android:value="true"/>
<meta-data
    android:name="xposedminversion"
    android:value="30"/>
<meta-data
    android:name="xposeddescription"
    android:value="Kills SSL certificate validation"/>
```

These tags inform the Xposed Framework that this app is a module, requires at least Xposed version 30, and provides SSL certificate validation bypassing functionality.

Sources:
- [app/src/main/AndroidManifest.xml:9-17]()

## Implementation Flow

The complete flow from Xposed loading the module to bypassing SSL validation follows this sequence:

```mermaid
graph TB
    subgraph "Initialization"
        Init["Xposed reads xposed_init"]
        Load["Load Main.class"]
        Register["Register as IXposedHookLoadPackage"]
    end
    
    subgraph "Hook Setup"
        Handle["handleLoadPackage called"]
        Setup["Set up hooks for target methods"]
        Prepare["Prepare custom implementations"]
    end
    
    subgraph "Runtime Interception"
        Call["SSL validation method called"]
        Intercept["Xposed intercepts call"]
        Redirect["Redirect to custom implementation"]
        Bypass["Return 'valid' result"]
    end
    
    Init --> Load
    Load --> Register
    Register --> Handle
    Handle --> Setup
    Handle --> Prepare
    Setup --> Call
    Call --> Intercept
    Intercept --> Redirect
    Redirect --> Bypass
    Bypass --> Call
```

Sources:
- [app/src/main/assets/xposed_init:1]()
- [app/src/main/java/just/trust/me/Main.java:64-69]()
- [app/src/main/java/just/trust/me/Main.java:631-637]()

## Summary

JustTrustMe integrates with the Xposed Framework by:

1. Registering as a module through manifest metadata and xposed_init
2. Implementing the IXposedHookLoadPackage interface
3. Using handleLoadPackage to set up hooks for SSL validation methods
4. Providing custom implementations that bypass validation checks
5. Using multi-dex support to ensure all target methods are hooked
6. Employing various hook types (replacement, modification, no-op) depending on the target method

This integration allows JustTrustMe to intercept SSL validation calls across various Android components and libraries, effectively bypassing certificate validation for security testing purposes.

---

