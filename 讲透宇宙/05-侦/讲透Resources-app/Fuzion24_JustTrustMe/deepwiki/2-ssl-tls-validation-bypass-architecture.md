<!-- source: DeepWiki mcp.deepwiki.com · repo Fuzion24/JustTrustMe · page 2 SSL/TLS Validation Bypass Architecture · fetched 2026-11-16 -->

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

