<!-- source: DeepWiki mcp.deepwiki.com · repo Fuzion24/JustTrustMe · page 1 Overview · fetched 2026-11-16 -->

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

