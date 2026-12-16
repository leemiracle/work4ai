# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/AndroidManifest.xml](app/src/main/AndroidManifest.xml)
- [app/src/main/assets/xposed_init](app/src/main/assets/xposed_init)
- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



## Purpose and Scope

JustTrustMe is an Xposed module designed to bypass SSL/TLS certificate validation in Android applications. It works by intercepting and modifying certificate validation methods across the Android system and popular networking libraries, effectively disabling SSL certificate verification. This tool is primarily intended for security testing, debugging encrypted network traffic, and bypassing certificate pinning implementations in Android applications.

This overview document describes the high-level architecture, core components, and operational mechanisms of JustTrustMe. For details about specific hook implementations, see [SSL/TLS Validation Bypass Architecture](#2), and for information about the Xposed framework integration, see [Xposed Framework Integration](#3).

Sources: [app/src/main/java/just/trust/me/Main.java:64-683](), [app/src/main/AndroidManifest.xml:9-17]()

## System Architecture

JustTrustMe intercepts SSL/TLS certificate validation calls by leveraging the Xposed Framework's ability to hook into method calls across the Android system. When an application attempts to validate a certificate, the module replaces the standard validation logic with custom implementations that always return successful validation results, regardless of certificate validity.

```mermaid
graph TD
    subgraph "Android Environment"
        A["Android Application"] -->|"HTTPS Request"| B["SSL/TLS Validation"]
        B -->|"Intercepts"| C["Xposed Framework"]
        C -->|"Hooks Method Calls"| D["JustTrustMe Module"]
        D -->|"Returns Always Valid"| B
        B -->|"Proceeds with Connection"| E["Remote Server"]
    end

    subgraph "JustTrustMe Components"
        D --> F["Custom Trust Managers"]
        D --> G["Hostname Verifiers"]
        D --> H["SSL Socket Factories"]
    end
    
    F --> F1["ImSureItsLegitTrustManager"]
    F --> F2["ImSureItsLegitExtendedTrustManager"]
    G --> G1["ImSureItsLegitHostnameVerifier"]
    H --> H1["TrustAllSSLSocketFactory"]
```

Sources: [app/src/main/java/just/trust/me/Main.java:64-69](), [app/src/main/java/just/trust/me/Main.java:612-682]()

## Core Components

The module consists of several key components that work together to bypass different aspects of SSL/TLS certificate validation:

```mermaid
classDiagram
    class Main {
        <<IXposedHookLoadPackage>>
        +handleLoadPackage(LoadPackageParam)
        +hasTrustManagerImpl()
        +hasDefaultHTTPClient()
        +getEmptySSLFactory()
        +getSCCM()
        +getTSCCM(HttpParams)
        +getCCM(Object, HttpParams)
        +processXutils(ClassLoader)
        +processOkHttp(ClassLoader)
        +processHttpClientAndroidLib(ClassLoader)
    }
    
    class ImSureItsLegitTrustManager {
        <<X509TrustManager>>
        +checkClientTrusted(X509Certificate[], String)
        +checkServerTrusted(X509Certificate[], String)
        +getAcceptedIssuers()
    }
    
    class ImSureItsLegitExtendedTrustManager {
        <<X509ExtendedTrustManager>>
        +checkClientTrusted()
        +checkServerTrusted()
        +getAcceptedIssuers()
    }
    
    class ImSureItsLegitHostnameVerifier {
        <<HostnameVerifier>>
        +verify(String, SSLSession)
    }
    
    class TrustAllSSLSocketFactory {
        <<SSLSocketFactory>>
        +createSocket()
    }
    
    Main --> ImSureItsLegitTrustManager : creates
    Main --> ImSureItsLegitExtendedTrustManager : creates
    Main --> ImSureItsLegitHostnameVerifier : creates
    Main --> TrustAllSSLSocketFactory : creates
```

Sources: [app/src/main/java/just/trust/me/Main.java:575-682](), [app/src/main/java/just/trust/me/Main.java:612-638](), [app/src/main/java/just/trust/me/Main.java:640-646](), [app/src/main/java/just/trust/me/Main.java:649-682]()

### Main Components Description

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Main** | Core class implementing Xposed's hook interface | [Main.java:64-683]() |
| **ImSureItsLegitTrustManager** | X509TrustManager implementation that bypasses certificate validation | [Main.java:612-630]() |
| **ImSureItsLegitExtendedTrustManager** | Extended trust manager for Android N and above | [Main.java:575-610]() |
| **ImSureItsLegitHostnameVerifier** | HostnameVerifier that always returns true | [Main.java:640-646]() |
| **TrustAllSSLSocketFactory** | SSLSocketFactory that creates sockets with no certificate validation | [Main.java:649-682]() |

Sources: [app/src/main/java/just/trust/me/Main.java:64-683]()

## Hooked Validation Mechanisms

JustTrustMe targets multiple SSL/TLS validation mechanisms throughout the Android ecosystem:

```mermaid
graph LR
    A["JustTrustMe"] --> B["Core Android SSL/TLS"]
    A --> C["WebView Components"]
    A --> D["Third-Party Libraries"]
    
    subgraph "Core Android SSL/TLS"
        B1["TrustManagerFactory"]
        B2["X509TrustManager"]
        B3["SSLContext"]
        B4["HttpsURLConnection"]
    end
    
    subgraph "WebView Components"
        C1["WebViewClient.onReceivedSslError"]
        C2["WebViewClient.onReceivedError"]
    end
    
    subgraph "Third-Party Libraries"
        D1["OkHttp"]
        D2["Apache HTTP Client"]
        D3["xUtils"]
        D4["httpclientandroidlib"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    C --> C1
    C --> C2
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

Sources: [app/src/main/java/just/trust/me/Main.java:75-174](), [app/src/main/java/just/trust/me/Main.java:176-244](), [app/src/main/java/just/trust/me/Main.java:212-231](), [app/src/main/java/just/trust/me/Main.java:447-572]()

## Certificate Validation Bypass Flow

The following sequence diagram demonstrates how JustTrustMe intercepts and bypasses SSL certificate validation:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant SSL as "SSL/TLS Validation"
    participant JTM as "JustTrustMe"
    participant Server as "HTTPS Server"
    
    App->>Server: Initiate HTTPS Connection
    Server->>App: Present SSL Certificate
    App->>SSL: Validate Certificate
    SSL->>JTM: Xposed Hook Intercepts Call
    JTM-->>SSL: Replace with Custom Trust Manager
    SSL->>JTM: Call checkServerTrusted()
    JTM-->>SSL: Return "Valid" (Empty Implementation)
    SSL-->>App: Certificate Validation Successful
    App->>Server: Complete HTTPS Connection
    
    Note over App,Server: Connection Established Despite Invalid/Untrusted Certificate
```

Sources: [app/src/main/java/just/trust/me/Main.java:575-630](), [app/src/main/java/just/trust/me/Main.java:179-192]()

## Implementation Approach

JustTrustMe's implementation approach can be categorized into three main strategies:

1. **Method Replacement**: Completely replaces certain validation methods with implementations that return successful validation results.

2. **Method Hooking**: Intercepts method calls and modifies parameters or return values to bypass validation.

3. **Custom Implementations**: Provides custom implementations of trust managers, hostname verifiers, and socket factories that always validate certificates.

| Target Type | Hook Strategy | Examples |
|-------------|--------------|----------|
| Core Android Components | Method Replacement & Hooking | TrustManagerFactory, HttpsURLConnection |
| WebView Components | Method Replacement | WebViewClient.onReceivedSslError |
| Third-Party Libraries | Method Hooking | OkHttp, Apache HTTP Client |

Sources: [app/src/main/java/just/trust/me/Main.java:69-326]()

## Module Configuration and Initialization

JustTrustMe is registered as an Xposed module through its manifest and initialization file:

```mermaid
graph TD
    A["AndroidManifest.xml"] -->|"Declares"| B["Xposed Module Metadata"]
    C["xposed_init"] -->|"Specifies Entry Point"| D["just.trust.me.Main"]
    D -->|"Implements"| E["IXposedHookLoadPackage"]
    E -->|"Calls"| F["handleLoadPackage()"]
    F -->|"Sets Up"| G["SSL/TLS Validation Hooks"]
```

Sources: [app/src/main/AndroidManifest.xml:9-17](), [app/src/main/assets/xposed_init:1](), [app/src/main/java/just/trust/me/Main.java:64-69]()

## Security Implications

It's important to note that JustTrustMe fundamentally breaks the security provided by SSL/TLS certificates. While useful for debugging and security testing, it poses significant security risks if used in production environments. For more details on security implications, see [Security Implications](#6).

Sources: [app/src/main/AndroidManifest.xml:15-17]()

---

# Page: SSL/TLS Validation Bypass Architecture

# SSL/TLS Validation Bypass Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/libs/XposedBridgeApi.jar](app/libs/XposedBridgeApi.jar)
- [app/src/main/assets/xposed_init](app/src/main/assets/xposed_init)
- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



## Purpose and Scope

This document describes the architecture and implementation details of the SSL/TLS certificate validation bypass mechanisms in the JustTrustMe Xposed module. It explains how the module intercepts and bypasses certificate validation across various Android components and popular networking libraries.

For information about specific hooks for core Android SSL/TLS validation, see [Core Android SSL/TLS Hooks](#2.1). For information about third-party library hooks, see [Third-Party Library Hooks](#2.2).

## High-Level Architecture Overview

JustTrustMe systematically intercepts certificate validation functions throughout the Android platform and replaces them with implementations that always report successful validation, regardless of the actual certificate validity.

### SSL/TLS Bypass System Architecture

```mermaid
graph TD
    A["Xposed Framework"] --> B["JustTrustMe Module<br>Main.java"]
    B --> C["handleLoadPackage()"]
    C --> D["Hook Categories"]
    
    D --> E["Core Android<br>SSL/TLS Hooks"]
    D --> F["WebView<br>Hooks"]
    D --> G["Third-Party<br>Library Hooks"]
    D --> H["Android<br>TrustManagerImpl Hooks"]
    
    E --> E1["TrustManagerFactory"]
    E --> E2["HttpsURLConnection"]
    E --> E3["SSLContext"]
    E --> E4["X509TrustManagerExtensions"]
    
    F --> F1["WebViewClient.onReceivedSslError"]
    F --> F2["WebViewClient.onReceivedError"]
    
    G --> G1["OkHttp CertificatePinner"]
    G --> G2["Apache HttpClient"]
    G --> G3["xUtils RequestParams"]
    
    H --> H1["checkServerTrusted Methods"]
    H --> H2["checkTrusted Methods"]
    
    subgraph "Custom Trust Implementations"
        I["ImSureItsLegitTrustManager"]
        J["ImSureItsLegitExtendedTrustManager"]
        K["ImSureItsLegitHostnameVerifier"]
        L["TrustAllSSLSocketFactory"]
    end
    
    E1 -.-> I
    E1 -.-> J
    E2 -.-> K
    E3 -.-> I
    E3 -.-> J
    G3 -.-> K
    G2 -.-> L
```

Sources: [app/src/main/java/just/trust/me/Main.java:64-327]()

## Hooking Mechanisms

The module uses Xposed Framework to hook into various certificate validation methods across the Android system:

### Core Android SSL/TLS Hooking

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant SSL as "SSL/TLS Validation Process"
    participant JTM as "JustTrustMe"
    participant NIO as "Network I/O"
    
    App->>SSL: Validate certificate
    SSL->>JTM: Interception via Xposed
    Note over JTM: Replace with no-op implementation
    JTM-->>App: Always report "Valid"
    App->>NIO: Proceed with connection
```

The module hooks into the following core Android SSL/TLS validation components:

1. **TrustManagerFactory**: Intercepts `getTrustManagers()` to return custom trust managers that bypass validation
2. **HttpsURLConnection**: Intercepts various methods like `setHostnameVerifier()` to prevent custom verification
3. **SSLContext**: Intercepts `init()` to inject custom trust managers
4. **X509TrustManagerExtensions**: Intercepts `checkServerTrusted()` to always return valid

Sources: [app/src/main/java/just/trust/me/Main.java:116-123](), [app/src/main/java/just/trust/me/Main.java:175-210](), [app/src/main/java/just/trust/me/Main.java:234-244]()

### WebView Hooking

The module hooks into WebView's SSL error handling to bypass certificate validation in WebView components:

1. **WebViewClient.onReceivedSslError**: Modified to always call `handler.proceed()`, bypassing any SSL errors
2. **WebViewClient.onReceivedError**: Replaced with a no-op implementation that ignores errors

Sources: [app/src/main/java/just/trust/me/Main.java:212-231]()

### Third-Party Library Hooking

The module hooks into popular networking libraries through a multidex-aware approach:

```mermaid
graph TD
    A["Application.attach() Hook"] --> B["processOkHttp()"]
    A --> C["processHttpClientAndroidLib()"]
    A --> D["processXutils()"]
    
    B --> B1["OkHttp 2.5<br>CertificatePinner.check()"]
    B --> B2["OkHttp 3.x<br>CertificatePinner.check()"]
    B --> B3["OkHttp 3.x<br>OkHostnameVerifier.verify()"]
    B --> B4["OkHttp 4.2.0+<br>CertificatePinner variants"]
    
    C --> C1["AbstractVerifier.verify()"]
    
    D --> D1["RequestParams.setSslSocketFactory()"]
    D --> D2["RequestParams.setHostnameVerifier()"]
```

Sources: [app/src/main/java/just/trust/me/Main.java:247-262](), [app/src/main/java/just/trust/me/Main.java:424-572]()

### TrustManagerImpl Hooking

For newer Android versions, the module hooks directly into the `TrustManagerImpl` class to bypass certificate validation at a lower level:

1. **checkServerTrusted**: Multiple overloaded methods are hooked
2. **checkTrusted**: Various implementations are hooked with different parameter combinations

Sources: [app/src/main/java/just/trust/me/Main.java:264-325]()

## Custom Trust Implementations

The module provides several custom implementations that bypass certificate validation:

### Trust Manager Implementations

| Implementation | Extends/Implements | Purpose | Android Version |
|----------------|-------------------|---------|----------------|
| ImSureItsLegitTrustManager | X509TrustManager | Empty implementation of certificate validation methods | All versions |
| ImSureItsLegitExtendedTrustManager | X509ExtendedTrustManager | Extended empty implementation for newer API levels | API 24+ (Nougat) |
| ImSureItsLegitHostnameVerifier | HostnameVerifier | Always returns true for hostname verification | All versions |
| TrustAllSSLSocketFactory | SSLSocketFactory | Creates SSL sockets with custom trust managers that trust all certificates | All versions |

Sources: [app/src/main/java/just/trust/me/Main.java:575-682]()

### Trust Manager Selection Logic

The module selects the appropriate trust manager based on the Android version:

```mermaid
graph TD
    A["getTrustManager()"] --> B{"Android version >= N (API 24)?"}
    B -->|Yes| C["Return ImSureItsLegitExtendedTrustManager"]
    B -->|No| D["Return ImSureItsLegitTrustManager"]
```

Sources: [app/src/main/java/just/trust/me/Main.java:632-638]()

## Apache HTTP Client Hooks

The module hooks Apache HTTP Client's connection management to inject custom SSL socket factories:

1. **DefaultHttpClient constructors**: Hooked to replace connection managers with custom ones that trust all certificates
2. **SSLSocketFactory**: Hooked to replace with a custom implementation that trusts all certificates
3. **isSecure**: Hooked to always return true

Sources: [app/src/main/java/just/trust/me/Main.java:75-173]()

## Validation Bypass Flow

The following sequence diagram illustrates how certificate validation is bypassed for a typical HTTPS connection:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant SSL as "SSL/TLS Stack"
    participant TM as "TrustManager"
    participant JTM as "JustTrustMe Module"
    participant Server as "HTTPS Server"
    
    App->>Server: Initiate HTTPS connection
    Server->>App: Present SSL certificate
    App->>SSL: Validate certificate
    SSL->>TM: Call checkServerTrusted()
    TM->>JTM: Xposed intercepts call
    Note over JTM: Replace with custom implementation
    JTM-->>App: Return "Valid" (bypassed)
    App->>Server: Proceed with connection
    
    Note over App,Server: Secure connection established<br>regardless of certificate validity
```

Sources: [app/src/main/java/just/trust/me/Main.java:177-192](), [app/src/main/java/just/trust/me/Main.java:612-629]()

## Helper Methods

The module includes several helper methods to support the validation bypassing:

1. **hasTrustManagerImpl()**: Checks if the TrustManagerImpl class is available
2. **hasDefaultHTTPClient()**: Checks if DefaultHttpClient class is available
3. **getEmptySSLFactory()**: Creates an SSLSocketFactory with custom trust managers
4. **getSCCM()**: Creates a SingleClientConnManager that trusts all certificates
5. **getTSCCM()**: Creates a ThreadSafeClientConnManager that trusts all certificates
6. **getCCM()**: Determines which connection manager to use based on class type

Sources: [app/src/main/java/just/trust/me/Main.java:331-422]()

## Multi-dex Support

The module handles applications with multiple DEX files by hooking into the `Application.attach()` method, which allows it to obtain classloaders for all DEX files:

Sources: [app/src/main/java/just/trust/me/Main.java:247-262]()

## Summary

The SSL/TLS Validation Bypass Architecture achieves comprehensive certificate validation bypassing through:

1. Systematic hooking of all certificate validation points across Android core components and libraries
2. Custom implementations that always return successful validation results
3. Version-adaptive strategies to handle different Android API levels
4. Multi-dex support to ensure complete coverage in all application components

This architecture ensures that SSL/TLS certificate validation is bypassed comprehensively, allowing connections to succeed regardless of certificate validity, chain errors, or hostname mismatches.

Sources: [app/src/main/java/just/trust/me/Main.java:64-683](), [app/src/main/assets/xposed_init:1]()

---

# Page: Core Android SSL/TLS Hooks

# Core Android SSL/TLS Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



## Purpose and Scope

This document details how JustTrustMe intercepts and modifies core Android SSL/TLS certificate validation mechanisms. It focuses on the hooks applied to the fundamental Java Secure Socket Extension (JSSE) APIs, TrustManager implementations, and SSLContext components built into the Android platform. For information about hooks applied to third-party libraries like OkHttp and Apache HTTP Client, see [Third-Party Library Hooks](#2.2).

## Overview

The core Android platform provides several security mechanisms to verify SSL/TLS certificates during secure connections. JustTrustMe systematically hooks into these mechanisms to bypass certificate validation, enabling traffic inspection through man-in-the-middle proxies.

```mermaid
graph TD
    subgraph "JustTrustMe Core Hooks Architecture"
        A["IXposedHookLoadPackage Implementation"]
        B["handleLoadPackage()"]
        
        subgraph "JSSE Hooks"
            C1["TrustManagerFactory.getTrustManagers()"]
            C2["HttpsURLConnection Methods"]
        end
        
        subgraph "Android TrustManagerImpl Hooks"
            D1["checkServerTrusted()"]
            D2["checkTrusted()"]
        end
        
        subgraph "SSLContext Hooks"
            E1["SSLContext.init()"]
        end
        
        subgraph "Custom Implementations"
            F1["ImSureItsLegitTrustManager"]
            F2["ImSureItsLegitExtendedTrustManager"]
        end
    end
    
    A --> B
    B --> C1
    B --> C2
    B --> D1
    B --> D2
    B --> E1
    
    C1 --> F1
    C1 --> F2
    E1 --> F1
    E1 --> F2
```

Sources: [app/src/main/java/just/trust/me/Main.java:175-210](), [app/src/main/java/just/trust/me/Main.java:233-244](), [app/src/main/java/just/trust/me/Main.java:264-325]()

## Hook Points in Core Android SSL/TLS Infrastructure

JustTrustMe targets specific methods in the Android SSL/TLS infrastructure to completely bypass certificate validation. The following diagram shows the key hook points:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant HTTPS as "HttpsURLConnection"
    participant TMF as "TrustManagerFactory"
    participant TM as "TrustManager"
    participant TMI as "TrustManagerImpl"
    participant SSL as "SSLContext"
    participant JTM as "JustTrustMe"
    
    App->>HTTPS: Create secure connection
    HTTPS->>TMF: Get trust managers
    TMF->>JTM: Intercepted by hook
    JTM-->>TMF: Return custom TrustManager
    App->>HTTPS: setHostnameVerifier()
    HTTPS->>JTM: Intercepted by hook
    JTM-->>HTTPS: Do nothing
    App->>HTTPS: setSSLSocketFactory()
    HTTPS->>JTM: Intercepted by hook
    JTM-->>HTTPS: Do nothing
    App->>SSL: init(KeyManager[], TrustManager[], SecureRandom)
    SSL->>JTM: Intercepted by hook
    JTM-->>SSL: Replace with custom TrustManager
    App->>TM: checkServerTrusted()
    TM->>TMI: Forward to implementation
    TMI->>JTM: Intercepted by hook
    JTM-->>App: Always return success
```

Sources: [app/src/main/java/just/trust/me/Main.java:177-194](), [app/src/main/java/just/trust/me/Main.java:196-209](), [app/src/main/java/just/trust/me/Main.java:233-244](), [app/src/main/java/just/trust/me/Main.java:264-325]()

## JSSE Hooks

Java Secure Socket Extension (JSSE) provides a framework and implementation for secure socket communications. JustTrustMe hooks into key JSSE components to bypass certificate validation.

### TrustManagerFactory Hooks

The `TrustManagerFactory` is responsible for providing trust managers that validate server certificates. JustTrustMe intercepts the `getTrustManagers()` method and replaces the system trust managers with a custom implementation that trusts all certificates.

```
Hook: TrustManagerFactory.getTrustManagers()
Effect: Returns a custom TrustManager that approves all certificates
```

Sources: [app/src/main/java/just/trust/me/Main.java:177-194]()

### HttpsURLConnection Hooks

`HttpsURLConnection` is a commonly used class for HTTPS connections in Android. JustTrustMe hooks into several methods that could otherwise enforce certificate validation:

| Method | Hook Effect | Line Reference |
|--------|------------|----------------|
| `setDefaultHostnameVerifier()` | Prevents setting a default hostname verifier | 197-199 |
| `setSSLSocketFactory()` | Prevents setting a custom SSL socket factory | 203-204 |
| `setHostnameVerifier()` | Prevents setting a hostname verifier | 208-209 |

Sources: [app/src/main/java/just/trust/me/Main.java:196-209]()

## SSLContext Hooks

`SSLContext` is a factory for SSL socket factories and provides the foundation for secure connections. JustTrustMe hooks into the `init` method to inject its custom trust manager:

```
Hook: SSLContext.init(KeyManager[] km, TrustManager[] tm, SecureRandom random)
Effect: Sets km to null, replaces tm with custom TrustManager, sets random to null
```

This ensures that even if an application doesn't directly use `HttpsURLConnection` or doesn't call `getTrustManagers()`, the SSL connections will still use the module's custom trust manager.

Sources: [app/src/main/java/just/trust/me/Main.java:233-244]()

## TrustManagerImpl Hooks

On newer Android devices, certificate validation is handled by the `TrustManagerImpl` class. JustTrustMe hooks into various methods of this class to bypass certificate validation:

| Method | Parameters | Hook Effect |
|--------|------------|-------------|
| `checkServerTrusted` | `X509Certificate[], String` | Returns 0 (success) |
| `checkServerTrusted` | `X509Certificate[], String, String` | Returns empty list of certificates |
| `checkServerTrusted` | `X509Certificate[], String, SSLSession` | Returns empty list of certificates |
| `checkTrusted` | `X509Certificate[], String, SSLSession, SSLParameters, boolean` | Returns empty list of certificates |
| `checkTrusted` | `X509Certificate[], byte[], byte[], String, String, boolean` | Returns empty list of certificates |

Sources: [app/src/main/java/just/trust/me/Main.java:264-325]()

## X509TrustManagerExtensions Hook

Android added the `X509TrustManagerExtensions` class to provide additional certificate validation functionality. JustTrustMe hooks into its `checkServerTrusted` method:

```
Hook: X509TrustManagerExtensions.checkServerTrusted(X509Certificate[], String, String)
Effect: Returns the unvalidated certificate chain
```

Sources: [app/src/main/java/just/trust/me/Main.java:116-121]()

## Network Security Config Hook

For Android 7.0 and later, Android introduced Network Security Configuration that provides a way to customize certificate validation. JustTrustMe disables certificate pinning checks:

```
Hook: NetworkSecurityTrustManager.checkPins(List)
Effect: Does nothing, bypassing certificate pinning
```

Sources: [app/src/main/java/just/trust/me/Main.java:123]()

## Custom Trust Implementations

To facilitate certificate validation bypasses, JustTrustMe implements several custom classes that always approve certificates:

| Class | Extends/Implements | Purpose |
|-------|-------------------|---------|
| `ImSureItsLegitTrustManager` | `X509TrustManager` | Empty implementation for Android < 7.0 |
| `ImSureItsLegitExtendedTrustManager` | `X509ExtendedTrustManager` | Empty implementation for Android >= 7.0 |
| `ImSureItsLegitHostnameVerifier` | `HostnameVerifier` | Always returns true for any hostname |

The `getTrustManager()` helper method returns the appropriate trust manager implementation based on the Android version:

```mermaid
graph TD
    A["getTrustManager()"]
    B["Android Version Check"]
    C["ImSureItsLegitExtendedTrustManager"]
    D["ImSureItsLegitTrustManager"]
    
    A --> B
    B -->|">= Android N"| C
    B -->|"< Android N"| D
```

Sources: [app/src/main/java/just/trust/me/Main.java:575-638](), [app/src/main/java/just/trust/me/Main.java:612-638](), [app/src/main/java/just/trust/me/Main.java:640-646]()

## Compatibility Considerations

JustTrustMe includes conditionals to handle differences in Android versions:

1. For Android N (API 24) and above, it uses `X509ExtendedTrustManager` which has additional methods
2. For older Android versions, it uses the standard `X509TrustManager`
3. The module checks for the presence of `TrustManagerImpl` using the `hasTrustManagerImpl()` method before attempting to hook it

Sources: [app/src/main/java/just/trust/me/Main.java:331-339](), [app/src/main/java/just/trust/me/Main.java:632-638]()

## Summary

JustTrustMe systematically hooks into all core Android SSL/TLS validation mechanisms to ensure that regardless of how an application implements secure connections, certificate validation will be bypassed. This is achieved through:

1. Replacing trust managers with custom implementations
2. Preventing applications from setting their own hostname verifiers and SSL socket factories
3. Intercepting certificate validation methods at various levels of the SSL/TLS stack
4. Handling differences in Android versions to maintain compatibility

These hooks work together to create a comprehensive certificate validation bypass that enables HTTPS traffic inspection across all Android applications.

---

# Page: Third-Party Library Hooks

# Third-Party Library Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



## Purpose and Scope

This document provides a detailed explanation of how JustTrustMe bypasses SSL/TLS certificate validation in popular third-party networking libraries used by Android applications. These hooks complement the core Android SSL/TLS hooks (described in [Core Android SSL/TLS Hooks](#2.1)) by targeting library-specific validation implementations that might otherwise circumvent system-level bypasses.

## Overview

JustTrustMe targets specific certificate validation mechanisms in third-party networking libraries including:

1. OkHttp (multiple versions)
2. xUtils HTTP library
3. httpclientandroidlib (Apache HTTP Client port)

These libraries often implement their own certificate validation and pinning mechanisms that operate independently from Android's system SSL handling.

```mermaid
flowchart TB
    subgraph "Application Loading Process"
        A["Android App Start"] --> B["App.attach()"]
        B --> C["JustTrustMe Hook"]
        C --> D["Process Third-Party Libraries"]
    end
    
    subgraph "Third-Party Library Hooks"
        D --> E["processOkHttp()"]
        D --> F["processXutils()"]
        D --> G["processHttpClientAndroidLib()"]
    end
    
    subgraph "Bypass Results"
        E --> H["OkHttp Certificate Pinning Bypassed"]
        F --> I["xUtils SSL Validation Bypassed"]
        G --> J["Apache HTTP Client Validation Bypassed"]
    end
```

Sources: [app/src/main/java/just/trust/me/Main.java:247-261]()

## Hook Registration Process

Third-party library hooks are registered during the `android.app.Application.attach` method, which ensures all classes are available for hooking, especially in multi-dex applications.

```mermaid
sequenceDiagram
    participant App as "Android Application"
    participant XP as "Xposed Framework"
    participant JTM as "JustTrustMe Module"
    participant OkHttp as "OkHttp Library"
    participant xUtils as "xUtils Library"
    participant Apache as "httpclientandroidlib"
    
    App->>XP: Start Application
    XP->>JTM: handleLoadPackage()
    JTM->>XP: Hook Application.attach()
    App->>JTM: Application.attach() called
    JTM->>JTM: processOkHttp(ClassLoader)
    JTM->>OkHttp: Hook certificate validation methods
    JTM->>JTM: processXutils(ClassLoader)
    JTM->>xUtils: Hook SSL socket factory & hostname verifier
    JTM->>JTM: processHttpClientAndroidLib(ClassLoader)
    JTM->>Apache: Hook AbstractVerifier.verify()
    JTM->>App: Continue application execution
```

Sources: [app/src/main/java/just/trust/me/Main.java:247-261]()

## OkHttp Hooks

OkHttp is one of the most popular networking libraries for Android, with built-in certificate pinning capabilities. JustTrustMe targets different versions of OkHttp with version-specific hooks.

### Targeted Mechanisms

| OkHttp Version | Targeted Classes & Methods | Hook Type |
|----------------|----------------------------|-----------|
| 2.5 | `com.squareup.okhttp.CertificatePinner.check` | Method replacement (return true) |
| 3.x | `okhttp3.CertificatePinner.check` | DO_NOTHING |
| 3.x | `okhttp3.internal.tls.OkHostnameVerifier.verify` (two overloads) | Method replacement (return true) |
| 4.2.0+ | `okhttp3.CertificatePinner.check$okhttp` | DO_NOTHING |
| 4.2.0+ | `okhttp3.CertificatePinner.check` | DO_NOTHING |

```mermaid
classDiagram
    class processOkHttp {
        +void processOkHttp(ClassLoader classLoader)
    }
    
    class OkHttp2 {
        +CertificatePinner.check(String, List)
    }
    
    class OkHttp3 {
        +CertificatePinner.check(String, List)
        +OkHostnameVerifier.verify(String, SSLSession)
        +OkHostnameVerifier.verify(String, X509Certificate)
    }
    
    class OkHttp4 {
        +CertificatePinner.check$okhttp(String, Function0)
        +CertificatePinner.check(String, List)
    }
    
    processOkHttp --> OkHttp2 : Hooks
    processOkHttp --> OkHttp3 : Hooks
    processOkHttp --> OkHttp4 : Hooks
```

Sources: [app/src/main/java/just/trust/me/Main.java:447-556]()

### Implementation Details

1. **Dynamic Class Loading**: The module first attempts to load classes using the application's ClassLoader
2. **Version Detection**: Different hooks are applied based on which version of OkHttp is present
3. **Exception Handling**: Gracefully handles cases where specific classes/methods are not found

For OkHttp 2.5 and the hostname verifier methods in OkHttp 3.x, the module replaces the original methods with implementations that always return `true`. For other hooks, it uses Xposed's `DO_NOTHING` approach to effectively bypass the validation completely.

```mermaid
flowchart TD
    A["processOkHttp()"] --> B{"OkHttp 2.5\npresent?"}
    B -->|Yes| C["Hook CertificatePinner.check\nReplace with return true"]
    B -->|No| D{"OkHttp 3.x\npresent?"}
    D -->|Yes| E["Hook CertificatePinner.check\nwith DO_NOTHING"]
    D -->|Yes| F["Hook OkHostnameVerifier.verify\nReplace with return true"]
    D -->|No| G{"OkHttp 4.2.0+\npresent?"}
    G -->|Yes| H["Hook CertificatePinner.check$okhttp\nwith DO_NOTHING"]
    G -->|Yes| I["Hook CertificatePinner.check\nwith DO_NOTHING"]
```

Sources: [app/src/main/java/just/trust/me/Main.java:447-556]()

## xUtils Hooks

xUtils is a popular Chinese Android library that provides HTTP request functionality. JustTrustMe hooks into its SSL configuration methods.

### Targeted Mechanisms

| Method | Purpose | Hook Implementation |
|--------|---------|---------------------|
| `org.xutils.http.RequestParams.setSslSocketFactory` | Configures SSL socket factory | Replace with custom trusted factory |
| `org.xutils.http.RequestParams.setHostnameVerifier` | Sets hostname verification logic | Replace with always-allow verifier |

```mermaid
classDiagram
    class processXutils {
        +void processXutils(ClassLoader classLoader)
    }
    
    class RequestParams {
        +setSslSocketFactory(SSLSocketFactory)
        +setHostnameVerifier(HostnameVerifier)
    }
    
    class TrustAllComponents {
        +ImSureItsLegitHostnameVerifier
        +EmptySSLFactory
    }
    
    processXutils --> RequestParams : Hooks
    processXutils ..> TrustAllComponents : Uses
```

Sources: [app/src/main/java/just/trust/me/Main.java:424-445]()

### Implementation Details

For xUtils, the module:
1. Checks if the library is present in the application
2. Hooks `setSslSocketFactory` to replace the provided factory with `getEmptySSLFactory()` that trusts all certificates
3. Hooks `setHostnameVerifier` to replace it with an instance of `ImSureItsLegitHostnameVerifier` that always returns true

The module uses a "beforeHookedMethod" approach, modifying the parameters before the original method executes.

Sources: [app/src/main/java/just/trust/me/Main.java:424-445]()

## httpclientandroidlib Hooks

httpclientandroidlib is a repackaged version of Apache HTTP Client specifically ported for Android. JustTrustMe targets its hostname verification system.

### Targeted Mechanism

The module hooks the `ch.boye.httpclientandroidlib.conn.ssl.AbstractVerifier.verify` method, which is responsible for hostname validation against the certificate.

```mermaid
classDiagram
    class processHttpClientAndroidLib {
        +void processHttpClientAndroidLib(ClassLoader classLoader)
    }
    
    class AbstractVerifier {
        +verify(String, String[], String[], boolean)
    }
    
    processHttpClientAndroidLib --> AbstractVerifier : "Hooks with DO_NOTHING"
```

Sources: [app/src/main/java/just/trust/me/Main.java:558-572]()

### Implementation Details

The AbstractVerifier hook uses Xposed's `DO_NOTHING` replacement, which:
1. Prevents execution of the original method's body
2. Returns the default value for the method's return type (null for Objects, false for boolean, 0 for numbers)
3. Effectively bypasses any validation without having to create a complete replacement method

Sources: [app/src/main/java/just/trust/me/Main.java:558-572]()

## Library Detection Logic

JustTrustMe uses try-catch blocks to handle cases where libraries might not be present in an application. This approach provides several benefits:

1. Avoids errors when hooking non-existent classes
2. Allows the module to work on any application regardless of which libraries it uses
3. Provides helpful debug logs indicating which libraries were found or not found

```mermaid
flowchart TD
    A["App.attach() hook"] --> B["processOkHttp(classLoader)"]
    A --> C["processXutils(classLoader)"]
    A --> D["processHttpClientAndroidLib(classLoader)"]
    
    B --> B1{"Try loading\nOkHttp classes"}
    B1 -->|Success| B2["Apply OkHttp hooks"]
    B1 -->|Fail| B3["Log: OkHttp not found"]
    
    C --> C1{"Try loading\nxUtils classes"}
    C1 -->|Success| C2["Apply xUtils hooks"]
    C1 -->|Fail| C3["Log: xUtils not found"]
    
    D --> D1{"Try loading\nhttpclientandroidlib"}
    D1 -->|Success| D2["Apply Apache hooks"]
    D1 -->|Fail| D3["Log: httpclientandroidlib not found"]
```

Sources: [app/src/main/java/just/trust/me/Main.java:447-572]()

## Integration with Custom Trust Components

The third-party library hooks leverage the same custom trust implementations that are used for the core Android SSL/TLS hooks:

- `ImSureItsLegitTrustManager` and `ImSureItsLegitExtendedTrustManager` - Trust managers that perform no validation
- `ImSureItsLegitHostnameVerifier` - Hostname verifier that always returns true
- `TrustAllSSLSocketFactory` - SSLSocketFactory that trusts all certificates

For more details on these implementations, see [Custom Trust Implementations](#2.3).

Sources: [app/src/main/java/just/trust/me/Main.java:574-682]()

## Technical Implementation Challenges

### Multi-dex Support

JustTrustMe hooks `Application.attach()` to ensure all libraries are properly hooked in multi-dex applications. Without this approach, hooks might fail if the libraries are loaded in secondary dex files.

### Version Compatibility

The module handles different versions of the same library (particularly OkHttp) by:
1. Attempting to hook newer versions first
2. Falling back to older versions
3. Using flexible exception handling to gracefully manage absent methods/classes

### Method Parameter Modification

For xUtils, the module demonstrates a different hooking approach by intercepting methods before they execute and replacing their parameters, rather than replacing the entire method.

Sources: [app/src/main/java/just/trust/me/Main.java:247-261](), [app/src/main/java/just/trust/me/Main.java:424-556]()

---

# Page: Custom Trust Implementations

# Custom Trust Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



## Purpose and Scope

This document details the custom SSL/TLS certificate validation bypass implementations in the JustTrustMe module. These custom classes form the core of the module's functionality by replacing legitimate certificate validation mechanisms with implementations that always trust all certificates. For information about how these implementations are hooked into Android systems, see [Core Android SSL/TLS Hooks](#2.1) and [Third-Party Library Hooks](#2.2).

## Overview of Trust Implementations

JustTrustMe includes several custom classes that bypass SSL/TLS validation. These classes implement standard Java and Android interfaces for certificate validation but with modified behavior that accepts all certificates as valid regardless of their actual validity.

```mermaid
classDiagram
    class "X509TrustManager" {
        <<interface>>
        +checkClientTrusted(X509Certificate[], String)
        +checkServerTrusted(X509Certificate[], String)
        +getAcceptedIssuers() X509Certificate[]
    }
    
    class "X509ExtendedTrustManager" {
        <<class>>
        +checkClientTrusted(X509Certificate[], String, Socket)
        +checkServerTrusted(X509Certificate[], String, Socket)
        +checkClientTrusted(X509Certificate[], String, SSLEngine)
        +checkServerTrusted(X509Certificate[], String, SSLEngine)
    }
    
    class "HostnameVerifier" {
        <<interface>>
        +verify(String, SSLSession) boolean
    }
    
    class "SSLSocketFactory" {
        <<class>>
        +createSocket() Socket
        +createSocket(Socket, String, int, boolean) Socket
    }
    
    class "ImSureItsLegitTrustManager" {
        <<class>>
        +checkClientTrusted(X509Certificate[], String)
        +checkServerTrusted(X509Certificate[], String)
        +checkServerTrusted(X509Certificate[], String, String) List~X509Certificate~
        +getAcceptedIssuers() X509Certificate[]
    }
    
    class "ImSureItsLegitExtendedTrustManager" {
        <<class>>
        +checkClientTrusted(X509Certificate[], String, Socket)
        +checkServerTrusted(X509Certificate[], String, Socket)
        +checkClientTrusted(X509Certificate[], String, SSLEngine)
        +checkServerTrusted(X509Certificate[], String, SSLEngine)
        +checkClientTrusted(X509Certificate[], String)
        +checkServerTrusted(X509Certificate[], String)
        +getAcceptedIssuers() X509Certificate[]
    }
    
    class "ImSureItsLegitHostnameVerifier" {
        <<class>>
        +verify(String, SSLSession) boolean
    }
    
    class "TrustAllSSLSocketFactory" {
        <<class>>
        +TrustAllSSLSocketFactory(KeyStore)
        +createSocket() Socket
        +createSocket(Socket, String, int, boolean) Socket
    }
    
    X509TrustManager <|-- ImSureItsLegitTrustManager
    X509ExtendedTrustManager <|-- ImSureItsLegitExtendedTrustManager
    HostnameVerifier <|-- ImSureItsLegitHostnameVerifier
    SSLSocketFactory <|-- TrustAllSSLSocketFactory
```

Sources: [app/src/main/java/just/trust/me/Main.java:575-682]()

## Custom Trust Managers

The JustTrustMe module implements two versions of custom trust managers, each targeting different Android API levels:

### ImSureItsLegitTrustManager

This class implements the standard `X509TrustManager` interface for older Android versions. It overrides the certificate validation methods to do nothing, effectively accepting all certificates:

1. `checkClientTrusted()` - Empty implementation, accepts all client certificates
2. `checkServerTrusted()` - Empty implementation, accepts all server certificates
3. `getAcceptedIssuers()` - Returns an empty array of certificates

Sources: [app/src/main/java/just/trust/me/Main.java:612-630]()

### ImSureItsLegitExtendedTrustManager

For Android N (API 24) and above, this extended trust manager class is used. It extends the `X509ExtendedTrustManager` class and provides additional validation bypass methods for newer Android versions:

1. Standard trust validation methods
2. Socket-specific validation methods 
3. SSLEngine-specific validation methods

All methods are implemented with empty bodies, causing all certificates to be accepted without validation.

Sources: [app/src/main/java/just/trust/me/Main.java:575-610]()

### Trust Manager Factory

A helper method `getTrustManager()` determines which trust manager to use based on the Android version:

```mermaid
flowchart TD
    A["getTrustManager()"] --> B{"Android Version >= N?"}
    B -->|"Yes"| C["Return ImSureItsLegitExtendedTrustManager"]
    B -->|"No"| D["Return ImSureItsLegitTrustManager"]
```

Sources: [app/src/main/java/just/trust/me/Main.java:632-638]()

## Custom Hostname Verification

### ImSureItsLegitHostnameVerifier

This class implements the `HostnameVerifier` interface to bypass hostname verification in SSL/TLS connections:

1. Simply returns `true` for all hostname verification requests
2. Allows connections to proceed regardless of whether the hostname in the certificate matches the server's hostname

Sources: [app/src/main/java/just/trust/me/Main.java:640-646]()

## Custom SSL Socket Factory

### TrustAllSSLSocketFactory

This class extends the Apache `SSLSocketFactory` class to create SSL sockets that trust all certificates:

1. Creates an internal `TrustManager` that accepts all certificates
2. Initializes an `SSLContext` with this trust manager
3. Uses this context to create SSL sockets that bypass certificate validation

The socket factory is particularly useful for hooking into Apache HTTP client libraries.

Sources: [app/src/main/java/just/trust/me/Main.java:649-682]()

## Integration with Hook System

The custom trust implementations are used throughout the module to replace legitimate validation implementations. Below is a diagram of how these custom classes are integrated into the hook system:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Hook as "Xposed Hook"
    participant Custom as "Custom Trust Implementations"
    participant SSL as "SSL/TLS Connection"
    
    App->>SSL: Initiate SSL/TLS connection
    SSL->>Hook: Invoke certificate validation
    Hook->>Custom: Replace with custom implementation
    Note over Custom: ImSureItsLegitTrustManager<br>ImSureItsLegitHostnameVerifier<br>TrustAllSSLSocketFactory
    Custom-->>SSL: Return "valid" result
    SSL-->>App: Connection established
```

Sources: [app/src/main/java/just/trust/me/Main.java:179-192](), [app/src/main/java/just/trust/me/Main.java:198-209](), [app/src/main/java/just/trust/me/Main.java:234-244]()

## Usage in Hooking Methods

The following table shows how and where the custom trust implementations are used in the module:

| Target System | Hook Method | Custom Implementation Used |
|---------------|-------------|----------------------------|
| TrustManagerFactory | getTrustManagers() | ImSureItsLegitTrustManager or ImSureItsLegitExtendedTrustManager |
| HttpsURLConnection | setHostnameVerifier() | ImSureItsLegitHostnameVerifier |
| SSLContext | init() | ImSureItsLegitTrustManager or ImSureItsLegitExtendedTrustManager |
| Apache HTTP Client | constructor hooks | TrustAllSSLSocketFactory |
| OkHttp | various certificate validation hooks | ImSureItsLegitHostnameVerifier |
| xUtils | setSslSocketFactory(), setHostnameVerifier() | CustomSSLSocketFactory, ImSureItsLegitHostnameVerifier |

Sources: [app/src/main/java/just/trust/me/Main.java:234-244](), [app/src/main/java/just/trust/me/Main.java:435-441](), [app/src/main/java/just/trust/me/Main.java:369-370]()

## Implementation Details

### Trust Manager Version Compatibility

The module handles Android version compatibility by using different trust manager implementations based on the device's API level:

```mermaid
flowchart TD
    A["Main.getTrustManager()"] --> B{"Is Android N+<br>(API 24+)?"}
    B -->|"Yes"| C["Create ImSureItsLegitExtendedTrustManager"]
    B -->|"No"| D["Create ImSureItsLegitTrustManager"]
    C --> E["Return Trust Manager"]
    D --> E
```

Sources: [app/src/main/java/just/trust/me/Main.java:632-638]()

### Common Usage Patterns

Throughout the codebase, the custom trust implementations are used in several common patterns:

1. **Direct replacement** - The original trust manager is directly replaced with the custom implementation
2. **Method interception** - Certificate validation methods are hooked to bypass their validation logic
3. **Factory initialization** - Custom factories are created that utilize the trust-all implementations

These patterns ensure that all possible certificate validation paths are bypassed.

Sources: [app/src/main/java/just/trust/me/Main.java:146-152](), [app/src/main/java/just/trust/me/Main.java:234-244](), [app/src/main/java/just/trust/me/Main.java:369-370]()

---

# Page: Xposed Framework Integration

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/build.gradle](app/build.gradle)
- [build.gradle](build.gradle)
- [build.sh](build.sh)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the build system used by the JustTrustMe Xposed module. It covers the Gradle configuration files, build process, and dependencies required to build the module into a deployable APK. For information about the Xposed Framework integration, see [Xposed Framework Integration](#3).

## Build System Overview

JustTrustMe uses Gradle as its build system. The project follows a standard Android Gradle project structure with configuration spread across multiple files that define how the module should be compiled, packaged, and signed.

The build system serves these key purposes:
- Configuring application properties (package name, versions, SDK targets)
- Managing dependencies
- Building and signing the APK

```mermaid
graph TD
    A["Root build.gradle"] --> B["Gradle Plugin Configuration"]
    A --> C["Repository Configuration"]
    
    D["app/build.gradle"] --> E["App Configuration"]
    D --> F["Build Types"]
    D --> G["Dependencies"]
    
    H["gradle-wrapper.properties"] --> I["Gradle Version"]
    
    J["build.sh"] --> K["Build Process Automation"]
    J --> L["APK Signing"]
    
    E --> E1["SDK Versions"]
    E --> E2["App Metadata"]
    E --> E3["Legacy Library Configuration"]
```

Sources: [build.gradle](), [app/build.gradle](), [gradle/wrapper/gradle-wrapper.properties](), [build.sh]()

## Gradle Configuration

### Root Build Configuration

The root `build.gradle` file sets up the project-wide build environment:

```mermaid
graph LR
    A["build.gradle"] --> B["Repository Configuration"]
    A --> C["Gradle Plugin Version"]
    
    B --> B1["google()"]
    B --> B2["jcenter()"]
    
    C --> C1["com.android.tools.build:gradle:7.2.1"]
```

The root configuration:
- Configures repositories (Google and JCenter) for dependency resolution
- Specifies Android Gradle plugin version 7.2.1
- Sets up repository configuration for all project modules

Sources: [build.gradle:3-21]()

### App-Level Build Configuration

The app-level `build.gradle` contains application-specific configurations:

```mermaid
graph TD
    A["app/build.gradle"] --> B["Android Configuration"]
    A --> C["Dependencies"]
    
    B --> B1["SDK Versions"]
    B --> B2["Application ID & Version"]
    B --> B3["Build Types"]
    B --> B4["Legacy Library Support"]
    
    B1 --> B1A["compileSdkVersion: 30"]
    B1 --> B1B["minSdkVersion: 16"]
    B1 --> B1C["targetSdkVersion: 30"]
    
    B2 --> B2A["applicationId: 'just.trust.me'"]
    B2 --> B2B["versionCode: 3"]
    B2 --> B2C["versionName: '.3'"]
    
    B3 --> B3A["release (minifyEnabled: false)"]
    
    C --> C1["compileOnly: Local JAR files"]
    C --> C2["implementation: Apache HTTP components"]
```

Key configurations include:
- **Application ID**: `just.trust.me`
- **SDK Versions**:
  - Compile SDK: 30
  - Minimum SDK: 16
  - Target SDK: 30
- **Version Information**:
  - Version Code: 3
  - Version Name: .3
- **Build Types**:
  - Release configuration with code minification disabled
- **Special Configuration**:
  - Addition of the legacy Apache HTTP library support

Sources: [app/build.gradle:3-21]()

### Gradle Wrapper

The Gradle Wrapper ensures developers use a consistent Gradle version, specified in `gradle-wrapper.properties`:

| Property | Value |
|----------|-------|
| distributionUrl | https://services.gradle.org/distributions/gradle-7.3.3-all.zip |
| distributionBase | GRADLE_USER_HOME |
| distributionPath | wrapper/dists |
| zipStoreBase | GRADLE_USER_HOME |
| zipStorePath | wrapper/dists |

This configuration specifies Gradle version 7.3.3 with the full distribution package that includes documentation and source code.

Sources: [gradle/wrapper/gradle-wrapper.properties]()

## Dependencies

JustTrustMe has minimal external dependencies:

```mermaid
graph TD
    A["Dependencies"] --> B["Local JAR Dependencies"]
    A --> C["External Dependencies"]
    
    B --> B1["Libraries in 'libs' folder"]
    C --> C1["org.apache.httpcomponents:httpcore:4.4.2"]
    
    D["Legacy Libraries"] --> D1["org.apache.http.legacy"]
```

The module includes:
- **Local dependencies**: JAR files in the 'libs' directory (likely containing Xposed API)
- **External dependencies**: Apache HTTP Core 4.4.2 
- **Legacy libraries**: Apache HTTP legacy support is explicitly enabled

Sources: [app/build.gradle:23-26](), [app/build.gradle:20]()

## Build Process

The build process is automated through a shell script (`build.sh`) that orchestrates the build and signing steps:

```mermaid
sequenceDiagram
    participant BS as "build.sh"
    participant GW as "Gradle Wrapper"
    participant G as "Gradle Build System"
    participant AP as "APK Processor"
    
    BS->>GW: Execute "./gradlew assembleRelease"
    GW->>G: Invoke Gradle build with release configuration
    G->>G: Compile, package resources, and create unsigned APK
    G-->>BS: Return unsigned APK
    BS->>BS: Copy to "bin/JustTrustMe.apk"
    BS->>AP: Call "signapk" to sign the APK
    AP-->>BS: Return signed APK
```

The build script performs these operations:
1. Sets the output path to `bin/JustTrustMe.apk`
2. Creates the `bin` directory if it doesn't exist
3. Executes Gradle's `assembleRelease` task to build the release APK
4. Copies the unsigned APK to the specified output path
5. Signs the APK using an external tool called `signapk`

Sources: [build.sh]()

## Build System Architecture

The following diagram illustrates the complete build system architecture and the relationships between all components:

```mermaid
graph TB
    subgraph "Configuration Files"
        A["build.gradle (Root)"]
        B["app/build.gradle"]
        C["gradle/wrapper/gradle-wrapper.properties"]
    end
    
    subgraph "Build Process"
        D["build.sh"]
        E["gradlew (Gradle Wrapper)"]
        F["Gradle Build System"]
    end
    
    subgraph "Outputs"
        G["app-release-unsigned.apk"]
        H["JustTrustMe.apk (Signed)"]
    end
    
    A --> F
    B --> F
    C --> E
    E --> F
    
    D --> E
    F --> G
    D --> G
    G --> H
    
    I["External Sign Tool (signapk)"] --> H
    D --> I
    
    A --> A1["Repositories Configuration"]
    A --> A2["Plugin Version"]
    
    B --> B1["SDK Configuration"]
    B --> B2["App Configuration"]
    B --> B3["Dependencies"]
    
    C --> C1["Gradle Version: 7.3.3"]
```

Sources: [build.gradle](), [app/build.gradle](), [gradle/wrapper/gradle-wrapper.properties](), [build.sh]()

## Build Configuration Relationship to Code

This diagram shows how the build configuration components relate to the actual code implementation:

```mermaid
graph LR
    subgraph "Build Configuration"
        A["app/build.gradle"] 
        B["applicationId: 'just.trust.me'"]
        C["Apache HTTP dependencies"]
    end
    
    subgraph "Code Implementation"
        D["Main.java (Xposed Module)"]
        E["HTTP/HTTPS Interception"]
        F["Apache HttpClient Hooks"]
    end
    
    A -- "configures" --> B
    A -- "defines" --> C
    
    B -- "defines package for" --> D
    C -- "enables" --> F
    F -- "implemented in" --> D
    D -- "contains" --> E
```

Sources: [app/build.gradle:6](), [app/build.gradle:20](), [app/build.gradle:25]()

## Conclusion

The JustTrustMe module uses a straightforward Gradle-based build system typical of Android applications. Its configuration spans multiple Gradle files that specify the application metadata, dependencies, and build process. The automated build script (`build.sh`) simplifies the build and signing process, producing a ready-to-install APK file.

Understanding this build system is crucial for developers who want to modify, extend, or build the JustTrustMe module from source code.

---

# Page: Gradle Configuration

# Gradle Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/build.gradle](app/build.gradle)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)

</details>



## Purpose and Scope

This document describes the Gradle build system configuration used in the JustTrustMe module. It covers the project and app-level Gradle files, dependencies, Android-specific settings, and how these components work together to enable the module's compilation and packaging. For information about the actual build process execution, see [Build Process](#4.2).

## Gradle Configuration Overview

The JustTrustMe module uses Gradle as its build system, with the configuration spread across multiple files. These configurations define how the module is built, what dependencies it uses, and the Android-specific settings required for the Xposed module.

```mermaid
graph TD
    A["build.gradle (Root)"] --> B["app/build.gradle"]
    A --> C["gradle.properties"]
    
    B --> D["Android Configuration"]
    B --> E["Dependencies"]
    
    D --> D1["SDK Versions"]
    D --> D2["Application ID"]
    D --> D3["Build Types"]
    
    E --> E1["Xposed Framework"]
    E --> E2["Apache HTTP Components"]
    
    style A fill:#ddd,stroke:#333,stroke-width:1px
    style B fill:#ddd,stroke:#333,stroke-width:2px
```

Sources: [build.gradle](), [app/build.gradle]()

## Project-Level Gradle Configuration

The project-level Gradle file (`build.gradle`) serves as the top-level configuration, setting up repositories and defining the Gradle plugin version used for the build system.

### Gradle Plugin and Repositories

The module uses Gradle plugin version 7.2.1, configured in the root `build.gradle` file. Both Google's Maven repository and JCenter are used as dependency sources.

```mermaid
graph LR
    A["build.gradle"] --> B["Plugin: gradle:7.2.1"]
    A --> C["Repositories"]
    
    C --> D["google()"]
    C --> E["jcenter()"]
    
    A --> F["allprojects Repositories"]
    F --> G["google()"]
    F --> H["jcenter()"]
```

Sources: [build.gradle:3-21]()

## App-Level Gradle Configuration

The app-level Gradle file (`app/build.gradle`) contains the specific configuration for the JustTrustMe module, including Android settings, build types, and dependencies.

### Android Configuration

The module targets Android API level 30 (Android 11) while maintaining compatibility with devices running API level 16 (Android 4.1) and above. It is identified by the application ID `just.trust.me` and is currently at version `.3` (versionCode 3).

```
applicationId: just.trust.me
compileSdkVersion: 30
minSdkVersion: 16
targetSdkVersion: 30
versionCode: 3
versionName: .3
```

The build configuration also specifies that the release build type should not use code minification (`minifyEnabled false`), which helps ensure that the Xposed hooks function properly.

Sources: [app/build.gradle:3-20]()

### HTTP Legacy Library Integration

The module explicitly includes the legacy Apache HTTP library, which is necessary for some of the SSL/TLS hooks that target older HTTP implementations:

```
useLibrary 'org.apache.http.legacy'
```

This allows the module to interact with the legacy HTTP APIs that have been deprecated in newer Android versions but are still used by many applications.

Sources: [app/build.gradle:20]()

### Dependencies

The module has minimal dependencies, focusing only on what is needed for the SSL/TLS interception functionality:

```mermaid
graph TD
    A["Dependencies"] --> B["compileOnly fileTree<br>dir: 'libs'<br>include: '*.jar'"]
    A --> C["implementation<br>'org.apache.httpcomponents:httpcore:4.4.2'"]
    
    B --> D["Xposed Framework JARs"]
    C --> E["Apache HTTP Core"]
```

The key dependencies are:
- **Local JAR files**: These are included with `compileOnly` scope, which means they're only used during compilation but not packaged in the final APK. This is typical for Xposed module development where the Xposed Framework APIs are provided by the system at runtime.
- **Apache HTTP Components**: The module implements version 4.4.2 of the Apache HTTP Core library, which is used for hooking into certain HTTP client implementations.

Sources: [app/build.gradle:23-26]()

## Gradle Properties

The `gradle.properties` file contains project-wide Gradle settings. In the JustTrustMe module, this file primarily contains commented-out default settings and optional configurations:

- JVM arguments for the daemon process (commented out)
- Parallel execution settings (commented out)
- HTTP proxy settings (commented out)

The commented proxy settings (`systemProp.http.proxyHost` and `systemProp.http.proxyPort`) indicate that the developers may have used a proxy for development or testing, which is common when working with security-related applications.

Sources: [gradle.properties:1-18]()

## Integration with Xposed Framework

The Gradle configuration does not explicitly show the Xposed Framework integration, as this is typically handled through:

1. The existence of Xposed API JAR files in the `libs` directory
2. The declaration in the AndroidManifest.xml file (not shown in the provided files)
3. The `xposed_init` file in the resources

```mermaid
graph LR
    A["app/build.gradle"] --> B["compileOnly 'libs/*.jar'"]
    B --> C["Xposed API"]
    C --> D["AndroidManifest.xml<br>Xposed Meta-data"]
    C --> E["resources/META-INF/xposed_init"]
    E --> F["Main.java"]
```

The `compileOnly` configuration for the JAR files indicates that the Xposed framework APIs are expected to be provided by the system at runtime, which is standard practice for Xposed modules.

Sources: [app/build.gradle:24]()

## Practical Implications

The Gradle configuration demonstrates that JustTrustMe is a simple, focused Xposed module with minimal dependencies. The configuration highlights several important aspects:

1. **Broad Compatibility**: Supporting Android API 16 through 30 allows the module to work on a wide range of devices.

2. **Minimal External Dependencies**: Only using the Apache HTTP Core library keeps the module lightweight.

3. **No Code Minification**: By disabling minification (`minifyEnabled false`), the module ensures that its Xposed hooks are not renamed or optimized out during the build process.

4. **Legacy HTTP Support**: Explicitly including the `org.apache.http.legacy` library enables the module to hook into APIs that were deprecated but are still used by many applications.

## Summary

The Gradle configuration for JustTrustMe is straightforward and focused on the module's specific needs. It sets up a broad compatibility range, includes necessary dependencies for HTTP hooking, and ensures that the build process doesn't interfere with the Xposed hooks' functionality.

The configuration is maintained across three main files:
- `build.gradle` (root level)
- `app/build.gradle` (application level)
- `gradle.properties` (project-wide settings)

These settings collectively define how the JustTrustMe module is built and what components it integrates with to achieve its SSL/TLS certificate validation bypass functionality.

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/build.gradle](app/build.gradle)
- [build.sh](build.sh)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



## Purpose and Scope

This document explains the process of building and signing the JustTrustMe Xposed module. It covers the build tools, configuration, automation, and steps involved in generating the final APK file. For information about the specific Gradle configurations used, see [Gradle Configuration](#4.1).

## Build System Overview

JustTrustMe uses a Gradle-based build system to compile and package the module into an Android APK. The build process is automated through a shell script that handles both building and signing.

```mermaid
graph TD
    subgraph "Build Process Components"
        A["Source Code"] --> B["Gradle Build System"]
        B --> C["Unsigned APK"]
        C --> D["Signing Process"]
        D --> E["Signed APK: JustTrustMe.apk"]
    end
    
    subgraph "Build Configuration"
        F["app/build.gradle"] --> B
        G["gradle-wrapper.properties"] --> B
        H["build.sh"] --> |"Automates"| B
        H --> |"Automates"| D
    end
```

Sources: [app/build.gradle](), [gradle/wrapper/gradle-wrapper.properties](), [build.sh]()

## Build Tools

The project uses the following build tools and utilities:

| Component | Version/Description | Purpose |
|-----------|---------------------|---------|
| Gradle | 7.3.3 | Build automation tool |
| Android Plugin | com.android.application | Android build plugin |
| signapk | Custom utility | Signs the APK |

Sources: [gradle/wrapper/gradle-wrapper.properties](), [app/build.gradle](), [build.sh]()

## Build Configuration Details

The Android application is configured with the following properties:

| Property | Value | Description |
|----------|-------|-------------|
| applicationId | just.trust.me | Unique identifier for the app |
| minSdkVersion | 16 | Minimum Android version supported |
| targetSdkVersion | 30 | Target Android version |
| versionCode | 3 | Integer version number |
| versionName | .3 | User-visible version string |
| minifyEnabled | false | Code shrinking disabled |

Sources: [app/build.gradle:4-11](), [app/build.gradle:13-17]()

## Build Process Workflow

```mermaid
flowchart TD
    A["Initialize Build"] --> B["Create bin directory"]
    B --> C["Execute Gradle assembleRelease task"]
    C --> D["Generate unsigned APK"]
    D --> E["Copy APK to bin/JustTrustMe.apk"]
    E --> F["Sign APK using signapk utility"]
    F --> G["Final signed APK"]

    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
```

Sources: [build.sh:1-3]()

### Build Script Analysis

The `build.sh` script automates the entire build process with these key steps:

1. Sets the output path for the final APK (`bin/JustTrustMe.apk`)
2. Creates the `bin` directory if it doesn't exist
3. Executes the Gradle assembleRelease task to build the unsigned APK
4. Copies the unsigned APK from Gradle's output directory to the bin directory
5. Signs the APK using the external `signapk` utility

The script contains a commented-out ADB installation command, which suggests it was used for testing during development.

Sources: [build.sh:1-5]()

## Gradle Task Execution

```mermaid
graph TD
    subgraph "assembleRelease Task Execution"
        A["assembleRelease"] --> B["compileReleaseSources"]
        B --> C["processReleaseResources"]
        C --> D["packageRelease"]
        D --> E["app-release-unsigned.apk"]
    end
    
    subgraph "Post-Gradle Processing"
        E --> F["Copy to bin/JustTrustMe.apk"]
        F --> G["Sign APK with signapk"]
        G --> H["Final JustTrustMe.apk"]
    end
```

Sources: [build.sh:3](), [app/build.gradle:13-17]()

## APK Signing Process

The signing process uses a custom `signapk` utility, which is assumed to be in the system path. This utility signs the APK with a developer certificate, allowing it to be installed on Android devices.

The build configuration deliberately disables minification for release builds, which means the code is not obfuscated or optimized. This approach maintains readability and debuggability of the module.

```mermaid
sequenceDiagram
    participant BS as "build.sh"
    participant G as "Gradle"
    participant SP as "signapk"
    participant APK as "JustTrustMe.apk"
    
    BS->>G: "./gradlew assembleRelease"
    G->>BS: "app-release-unsigned.apk"
    BS->>BS: "Copy to bin/JustTrustMe.apk"
    BS->>SP: "signapk bin/JustTrustMe.apk"
    SP->>APK: "Sign APK"
```

Sources: [build.sh:1-3](), [app/build.gradle:13-16]()

## Build Artifacts

The build process generates the following key artifacts:

| Artifact | Location | Description |
|----------|----------|-------------|
| Unsigned APK | app/build/outputs/apk/app-release-unsigned.apk | Initial build output |
| Signed APK | bin/JustTrustMe.apk | Final installable application |

The `.gitignore` file is configured to exclude build outputs and generated files from version control, including the `app/build/` directory and the `bin/` directory where the final APK is placed.

Sources: [build.sh:1-3](), [.gitignore:1-11]()

## Dependencies

The module uses minimal dependencies:

1. Xposed framework libraries (included as JARs in the `libs` directory)
2. Apache HTTP core (version 4.4.2)
3. Apache HTTP legacy library (included via `useLibrary` directive)

These dependencies are crucial for the module's functionality, as it needs to interact with HTTP and HTTPS connections to bypass SSL certificate validation.

Sources: [app/build.gradle:20-26]()

---

# Page: Android Manifest and Resources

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

# Page: Security Implications

# Security Implications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/AndroidManifest.xml](app/src/main/AndroidManifest.xml)
- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



## Purpose and Scope

This document examines the security implications of the JustTrustMe module, a tool designed to bypass SSL/TLS certificate validation in Android applications. It outlines the potential security risks, vulnerability scenarios, legitimate use cases, and recommendations for safe usage. For technical implementation details of how the module works, see [SSL/TLS Validation Bypass Architecture](#2).

## Overview of Security Impact

JustTrustMe fundamentally compromises the SSL/TLS security model by bypassing certificate validation checks that normally protect applications from network-based attacks. This modification affects the entire Android security stack, from core platform components to third-party networking libraries.

```mermaid
flowchart TB
    subgraph "Normal Certificate Validation"
        A1["App Request"] --> B1["Certificate Validation"]
        B1 -->|"Valid Certificate"| C1["Secure Connection"]
        B1 -->|"Invalid Certificate"| D1["Connection Refused"]
    end
    
    subgraph "With JustTrustMe Active"
        A2["App Request"] --> B2["Certificate Validation\n(Bypassed)"]
        B2 -->|"Any Certificate"| C2["Connection Established"]
    end
    
    style A1 stroke-width:1px
    style B1 stroke-width:1px
    style C1 stroke-width:1px
    style D1 stroke-width:1px
    style A2 stroke-width:1px
    style B2 stroke-width:1px
    style C2 stroke-width:1px
```

Sources: [app/src/main/java/just/trust/me/Main.java:612-630](), [app/src/main/java/just/trust/me/Main.java:640-646](), [app/src/main/AndroidManifest.xml:16-17]()

## Critical Vulnerabilities Introduced

### Man-in-the-Middle (MITM) Attack Vulnerability

By installing JustTrustMe, applications become vulnerable to MITM attacks. The module creates custom implementations that completely bypass certificate validation, allowing attackers to present fraudulent certificates that would normally be rejected.

```mermaid
sequenceDiagram
    participant "User App" as App
    participant "MITM Attacker" as Attacker
    participant "Legitimate Server" as Server
    
    Note over App,Server: With JustTrustMe installed
    
    App->>Attacker: Request to server.com
    Attacker->>Server: Forward request
    Server->>Attacker: Response with data
    Attacker->>App: Modified response with malicious data
    Note right of App: App accepts invalid certificate
    Note right of App: Traffic can be viewed/modified
    
    Note over App,Server: Normal behavior (without JustTrustMe)
    
    App->>Attacker: Request to server.com
    Attacker->>App: Present fake certificate
    Note right of App: Certificate validation fails
    App->>App: Connection terminated
```

Sources: [app/src/main/java/just/trust/me/Main.java:575-610](), [app/src/main/java/just/trust/me/Main.java:649-682]()

### Affected Security Components

The module systematically disables multiple security mechanisms by replacing them with implementations that always indicate validation success.

| Component Type | Affected Implementation | Security Impact |
|----------------|-------------------------|----------------|
| X509TrustManager | Replaced with ImSureItsLegitTrustManager | No certificate chain validation |
| X509ExtendedTrustManager | Replaced with ImSureItsLegitExtendedTrustManager | No certificate chain validation (API ≥24) |
| HostnameVerifier | Replaced with ImSureItsLegitHostnameVerifier | No hostname verification |
| SSLSocketFactory | Replaced with TrustAllSSLSocketFactory | Always creates "trusted" connections |
| WebViewClient | Method overrides | No SSL error handling |
| Certificate Pinning | Method replacements | Pinning checks bypassed |

Sources: [app/src/main/java/just/trust/me/Main.java:160-165](), [app/src/main/java/just/trust/me/Main.java:217-223](), [app/src/main/java/just/trust/me/Main.java:452-467]()

## Attack Surface Expansion

JustTrustMe expands the attack surface by modifying the behavior of several security mechanisms across different layers of network communication.

```mermaid
graph TD
    subgraph "Affected Security Layers"
        A["Network Communication"]
        
        B["HTTPS Connections"]
        C["WebView Connections"]
        D["Library Connections"]
        
        E["Certificate Validation"]
        F["Hostname Verification"]
        G["Certificate Pinning"]
        H["SSL Error Handling"]
        
        A --> B
        A --> C
        A --> D
        
        B --> E
        B --> F
        B --> G
        B --> H
        
        C --> E
        C --> F
        C --> H
        
        D --> E
        D --> F
        D --> G
    end
    
    I["JustTrustMe Module"] --> E
    I --> F
    I --> G
    I --> H
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
    style I stroke-width:1px
```

Sources: [app/src/main/java/just/trust/me/Main.java:69-327]()

## Security Risk Categories

### Data Confidentiality Risks

When TLS certificate validation is bypassed:

1. Sensitive data transmitted via HTTPS can be intercepted and viewed by attackers
2. Authentication credentials can be compromised
3. Session tokens can be stolen and used for account takeover

### Data Integrity Risks

1. Attackers can modify data in transit between client and server
2. API responses can be tampered with to return malicious data
3. Application updates or downloads can be replaced with malicious versions

### API and Service Risks

1. API keys and service credentials transmitted over modified connections can be compromised
2. OAuth flows can be intercepted and tokens stolen
3. Backend services can be accessed using captured authentication materials

Sources: [app/src/main/java/just/trust/me/Main.java:233-244](), [app/src/main/java/just/trust/me/Main.java:452-554]()

## Technical Implementation of Security Bypass

JustTrustMe systematically disables certificate validation throughout the entire network stack using several methods:

### Core SSL/TLS Validation Bypass

The module creates custom implementations of security interfaces that perform no actual validation:

```mermaid
classDiagram
    class "X509TrustManager" {
        +checkClientTrusted()
        +checkServerTrusted()
        +getAcceptedIssuers()
    }
    
    class "ImSureItsLegitTrustManager" {
        +checkClientTrusted() // Empty implementation
        +checkServerTrusted() // Empty implementation
        +getAcceptedIssuers() // Returns empty array
    }
    
    class "HostnameVerifier" {
        +verify()
    }
    
    class "ImSureItsLegitHostnameVerifier" {
        +verify() // Always returns true
    }
    
    "X509TrustManager" <|-- "ImSureItsLegitTrustManager"
    "HostnameVerifier" <|-- "ImSureItsLegitHostnameVerifier"
```

Sources: [app/src/main/java/just/trust/me/Main.java:612-630](), [app/src/main/java/just/trust/me/Main.java:640-646]()

### Certificate Pinning Bypass

The module specifically targets certificate pinning implementations in popular libraries like OkHttp:

1. For OkHttp versions 2.x, 3.x, and 4.x, the module replaces or nullifies certificate pinning checks
2. For other libraries (Apache, xUtils), similar bypasses are implemented

Sources: [app/src/main/java/just/trust/me/Main.java:447-556]()

## Legitimate Use Cases

Despite the security risks, JustTrustMe does have legitimate use cases:

| Use Case | Description | Security Considerations |
|----------|-------------|-------------------------|
| Development and Testing | Testing apps with self-signed certificates in dev environments | Use only on development devices in controlled environments |
| Network Debugging | Inspecting HTTPS traffic to diagnose issues | Use only temporarily and on non-production devices |
| Security Research | Analyzing apps for security vulnerabilities | Use with proper authorization and ethical considerations |
| Penetration Testing | Testing app resistance to MITM attacks | Requires explicit client authorization |

## Recommended Alternatives

For most legitimate use cases, safer alternatives exist:

1. **Proper development certificates**: Configure development environments with trusted development certificates
2. **Proxy-aware clients**: Modify applications to trust proxy certificates only in debug builds
3. **Charles/Burp certificate installation**: Install proxy certificates at the OS level rather than bypassing validation entirely
4. **Debug-only certificate pinning**: Implement conditional certificate pinning that can be disabled in debug builds

## Best Practices for Using JustTrustMe

If using JustTrustMe is necessary:

1. **Isolated Environment**: Use only on development devices, never on personal or production devices
2. **Temporary Usage**: Enable only when needed, disable immediately after use
3. **Awareness**: Understand that all HTTPS traffic is vulnerable while the module is active
4. **Network Monitoring**: Be aware of network environment when using the module
5. **Application-Specific**: Consider using more targeted solutions that only affect specific applications

## Conclusion

JustTrustMe fundamentally compromises the SSL/TLS security model in Android applications by universally bypassing certificate validation. While useful for specific development and testing scenarios, it presents significant security risks that make it inappropriate for general use or installation on production devices.

The comprehensive nature of this bypass—disabling security across the entire network stack from core platform components to third-party libraries—means that its usage should be limited to controlled environments with a clear understanding of the security implications.

Sources: [app/src/main/java/just/trust/me/Main.java:64-683](), [app/src/main/AndroidManifest.xml:1-19]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/androidTest/java/me/trust/just/justtrustme/ApplicationTest.java](app/src/androidTest/java/me/trust/just/justtrustme/ApplicationTest.java)
- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



This page documents methods and procedures for testing the JustTrustMe module to ensure it correctly bypasses SSL/TLS certificate validation in Android applications. For information on how the module's hooks are implemented, see [SSL/TLS Validation Bypass Architecture](#2).

## Testing Prerequisites

Before testing JustTrustMe, ensure you have the following prerequisites configured:

- Android device or emulator with root access
- Xposed Framework installed and activated
- JustTrustMe module installed and enabled in Xposed Installer
- Test application(s) that use SSL/TLS certificate validation
- Network traffic interceptor (such as Burp Suite, Charles Proxy, or mitmproxy)

Sources: [app/src/main/java/just/trust/me/Main.java:64-66]()

## Testing Architecture Overview

The following diagram illustrates the overall architecture for testing the JustTrustMe module:

```mermaid
flowchart TD
    subgraph "Testing Environment"
        A["Test Android Device"]
        B["Proxy Server (Burp Suite/Charles)"]
        C["Test Applications"]
        D["Log Monitoring (Logcat)"]
    end
    
    subgraph "JustTrustMe Components"
        E["Main.handleLoadPackage()"]
        F["SSL/TLS Hooks"]
        G["Custom Trust Implementations"]
    end
    
    A --> C
    C --> F
    F --> G
    E --> F
    A <--> B
    A --> D
    D --> |"Verify Log Messages"| E
    
    class E,F,G implementation;
    classDef implementation fill:#fff,stroke:#000;
```

Sources: [app/src/main/java/just/trust/me/Main.java:69-327]()

## Installation Verification

To verify that JustTrustMe is properly installed and functioning, check for the following indicators:

1. **Xposed Installer Status**: Ensure JustTrustMe appears as "Active" in Xposed Installer
2. **Log Output**: Monitor logcat for JustTrustMe's initialization messages

```mermaid
sequenceDiagram
    participant User
    participant Xposed as "Xposed Installer"
    participant JTM as "JustTrustMe Module"
    participant LogCat as "Android Logcat"
    
    User->>Xposed: Enable JustTrustMe module
    User->>Xposed: Reboot device
    Xposed->>JTM: Load module
    JTM->>LogCat: Log initialization ("Hooking...")
    User->>LogCat: Verify logs for "JustTrustMe" tag
    Note over User,LogCat: Check for messages like<br>"Hooking TrustManagerFactory.getTrustManagers()"
```

Use the following commands to monitor JustTrustMe's initialization logs:

```
adb logcat -s "JustTrustMe"
```

Look for messages like:
- `Hooking DefaultHTTPClient for: [package]`
- `Hooking TrustManagerFactory.getTrustManagers() for: [package]`
- `Hooking WebViewClient.onReceivedSslError(...) for: [package]`

Sources: [app/src/main/java/just/trust/me/Main.java:66-327]()

## Testing Certificate Bypass Functionality

### Component Testing Map

The following diagram maps the testing points to corresponding code components in the JustTrustMe module:

```mermaid
graph TD
    subgraph "Testing Categories"
        A["Core Android SSL/TLS Testing"]
        B["WebView Testing"]
        C["Third-Party Library Testing"]
    end
    
    subgraph "Code Components"
        D["TrustManagerFactory Hooks"]
        E["SSLContext Hooks"]
        F["WebViewClient Hooks"]
        G["OkHttp Hooks"]
        H["Apache HttpClient Hooks"]
        I["xUtils Hooks"]
    end
    
    A --> D
    A --> E
    B --> F
    C --> G
    C --> H
    C --> I
    
    D --> |"Lines 179-193"| J["Main.java"]
    E --> |"Lines 234-244"| J
    F --> |"Lines 217-231"| J
    G --> |"Lines 447-556"| J
    H --> |"Lines 76-172"| J
    I --> |"Lines 424-444"| J
```

Sources: [app/src/main/java/just/trust/me/Main.java:76-556]()

### Testing Core Android SSL/TLS Hooks

To test that JustTrustMe correctly hooks into core Android SSL/TLS validation components:

1. Configure a proxy server with a self-signed certificate
2. Set up Android device to use this proxy
3. Run an application that uses standard Android SSL/TLS libraries
4. Verify that the application connects without certificate errors

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `TrustManagerFactory.getTrustManagers()` | [Main.java:179-193]() | Returns a custom trust manager that always verifies certificates |
| `SSLContext.init()` | [Main.java:234-244]() | Replaces trust managers with custom implementations |
| `HttpsURLConnection` methods | [Main.java:196-209]() | Prevents setting legitimate verifiers |

Sources: [app/src/main/java/just/trust/me/Main.java:179-244]()

### Testing WebView Hooks

To test WebView certificate validation bypass:

1. Create or use an app with WebView components
2. Direct the WebView to an HTTPS site with an invalid certificate
3. Verify that the page loads without certificate errors

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `WebViewClient.onReceivedSslError()` | [Main.java:217-224]() | Calls `proceed()` on the `SslErrorHandler` |
| `WebViewClient.onReceivedError()` | [Main.java:230-231]() | Does nothing, ignoring the error |

Sources: [app/src/main/java/just/trust/me/Main.java:217-231]()

### Testing Third-Party Library Hooks

#### OkHttp Testing

To test OkHttp certificate validation bypass:

1. Use an app that implements OkHttp for network requests
2. Configure a proxy with an invalid certificate
3. Monitor the network requests to verify successful connections

**Verification points:**

| OkHttp Version | Hook Target | Location in Code | Expected Behavior |
|----------------|-------------|------------------|-------------------|
| 2.x | `CertificatePinner.check()` | [Main.java:456-467]() | Always returns true |
| 3.x | `CertificatePinner.check()` | [Main.java:477-483]() | Does nothing |
| 3.x | `OkHostnameVerifier.verify()` | [Main.java:492-502]() | Always returns true |
| 4.2.0+ | `CertificatePinner.check$okhttp()` | [Main.java:532-537]() | Does nothing |

Sources: [app/src/main/java/just/trust/me/Main.java:447-556]()

#### Apache HttpClient Testing

To test Apache HttpClient certificate validation bypass:

1. Use an app that implements Apache HttpClient
2. Configure a proxy with an invalid certificate
3. Monitor network requests to verify successful connections

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `DefaultHttpClient` constructors | [Main.java:80-113]() | Replace connection manager with custom implementation |
| `SSLSocketFactory` | [Main.java:129-165]() | Replace with custom implementation that trusts all certificates |
| `isSecure()` | [Main.java:173]() | Does nothing, allowing connections to be considered secure |

Sources: [app/src/main/java/just/trust/me/Main.java:76-173]()

#### xUtils Testing

To test xUtils certificate validation bypass:

1. Use an app that implements xUtils for network requests
2. Configure a proxy with an invalid certificate
3. Monitor network requests to verify successful connections

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `RequestParams.setSslSocketFactory()` | [Main.java:428-434]() | Replaces with empty SSL factory |
| `RequestParams.setHostnameVerifier()` | [Main.java:435-441]() | Replaces with custom verifier that always returns true |

Sources: [app/src/main/java/just/trust/me/Main.java:424-444]()

## Testing Process Flow

The following diagram illustrates the process flow for testing each component:

```mermaid
flowchart LR
    A["Configure Proxy<br>with Invalid Cert"] --> B["Setup Test App"]
    B --> C["Install JustTrustMe"]
    C --> D["Enable Module<br>in Xposed"]
    D --> E["Reboot Device"]
    E --> F["Run Test App"]
    F --> G["Execute Network Request"]
    G --> H["Monitor Logcat"]
    G --> I["Inspect Proxy Traffic"]
    H & I --> J["Verify Successful<br>Connection"]
    
    subgraph "Verification Types"
        K["Core Android SSL/TLS"]
        L["WebView"]
        M["Third-Party Libraries"]
    end
    
    J --> K & L & M
```

Sources: [app/src/main/java/just/trust/me/Main.java:69-556]()

## Troubleshooting

If testing shows that certificate validation is still occurring despite JustTrustMe being installed, check the following:

1. **Xposed Module Status**: Ensure the module is properly enabled and the device has been rebooted
2. **Log Messages**: Check logcat for any error messages from JustTrustMe
3. **App-Specific Issues**: Some apps may implement certificate validation methods not hooked by JustTrustMe
4. **Android Version Compatibility**: Verify JustTrustMe works with your Android version

**Common Issues and Solutions:**

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Module not hooking app | Multi-dex app structure | Check logs to see if multi-dex support is working [Main.java:246-261]() |
| SSL errors in WebView | Custom WebViewClient implementation | Verify WebView hooks are being applied [Main.java:217-231]() |
| OkHttp still validating | Newer OkHttp version | Check if the appropriate version hook is missing [Main.java:447-556]() |
| Module shows in logs but not working | Custom trust implementation | App may be using a validation method not currently hooked |

Sources: [app/src/main/java/just/trust/me/Main.java:246-261](), [app/src/main/java/just/trust/me/Main.java:217-231](), [app/src/main/java/just/trust/me/Main.java:447-556]()

## Testing Tools

For effective testing of JustTrustMe, the following tools are recommended:

1. **Proxy Tools**:
   - Burp Suite
   - Charles Proxy
   - mitmproxy

2. **Monitoring Tools**:
   - Android Logcat
   - Xposed Log

3. **Test Applications**:
   - SSLTest (custom app that tests various SSL validation methods)
   - Various banking or security-focused apps that implement certificate pinning

Sources: [app/src/main/java/just/trust/me/Main.java:64-683]()