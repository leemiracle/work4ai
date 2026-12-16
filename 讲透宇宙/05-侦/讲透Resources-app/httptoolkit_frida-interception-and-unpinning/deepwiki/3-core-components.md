<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.js](config.js)
- [native-connect-hook.js](native-connect-hook.js)
- [native-tls-hook.js](native-tls-hook.js)

</details>



This document describes the platform-agnostic core components of the Frida interception and unpinning system. These components provide the fundamental functionality for intercepting and analyzing encrypted network traffic that works across both Android and iOS platforms.

For platform-specific implementations, see [Android Implementation](#4) and [iOS Implementation](#5). For setup and configuration details, refer to [Setup and Configuration](#2).

## Overview

The system's core consists of three main platform-agnostic components:

1. **Configuration System** (`config.js`) - Defines essential parameters and utilities used by all other components
2. **TLS Hooking** (`native-tls-hook.js`) - Modifies TLS libraries to trust the configured certificate
3. **Network Connection Interception** (`native-connect-hook.js`) - Redirects socket connections to the proxy server

These components form the foundation upon which platform-specific features are built, providing consistent functionality across different mobile platforms.

## Component Architecture

```mermaid
graph TD
    subgraph "CoreComponents"
        config["config.js - Configuration System"]
        tls["native-tls-hook.js - TLS Hooking"]
        connect["native-connect-hook.js - Connection Interception"]
    end
    
    config -->|"CERT_PEM, CERT_DER"| tls
    config -->|"PROXY_HOST, PROXY_PORT"| connect
    
    subgraph "PlatformSpecificComponents"
        android["Android Implementations"]
        ios["iOS Implementations"]
    end
    
    config -->|"Configuration"| android
    config -->|"Configuration"| ios
    tls -->|"TLS Certificate Trust"| android
    tls -->|"TLS Certificate Trust"| ios
    connect -->|"Connection Redirection"| android
    connect -->|"Connection Redirection"| ios
```

Sources: [config.js:13-25](), [native-tls-hook.js:1-33](), [native-connect-hook.js:1-18]()

## Configuration System

The configuration system (`config.js`) serves as the central control point for the entire interception framework. It defines essential parameters and provides utility functions for certificate handling and module loading.

### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `CERT_PEM` | CA certificate to trust (in PEM format) | User-defined |
| `PROXY_HOST` | IP address of the proxy server | "127.0.0.1" |
| `PROXY_PORT` | Port of the proxy server | 8000 |
| `DEBUG_MODE` | Enable extra logging for debugging | false |
| `IGNORED_NON_HTTP_PORTS` | Ports to exempt from redirection | [] |

Sources: [config.js:13-33]()

### Certificate Processing

The configuration system handles parsing of the CA certificate from PEM format (human-readable) to DER format (binary) for use by internal APIs.

```mermaid
flowchart LR
    PEM["PEM Certificate\n(Text Format)"] -->|"pemToDer()"| BASE64["Base64 Data\nExtraction"]
    BASE64 -->|"decodeBase64()"| DER["CERT_DER\n(Binary Format)"]
    DER -->|"Used by"| TLS["TLS Hook\nSystem"]
    DER -->|"Used by"| CERT["Certificate\nInjections"]
```

Sources: [config.js:80-152]()

The certificate processing pipeline:

1. `pemToDer()` function validates the PEM format and extracts the base64-encoded data
2. `decodeBase64()` converts the base64 data to binary (`Uint8Array`)
3. The binary certificate is stored in `CERT_DER` for use by other components

### Module Loading System

The configuration also provides a module loading system to ensure hooks are applied at the right time:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Loader as "Module Loader"
    participant Hook as "Hook Function"
    
    App->>Loader: "Load module dynamically"
    Loader->>Loader: "Intercept dlopen()"
    
    Note over Loader: waitForModule() registers callback
    
    alt Module already loaded
        Loader->>Hook: "Module.ensureInitialized()"
        Hook->>Hook: "Apply hooks immediately"
    else Module not yet loaded
        Loader->>Hook: "Register MODULE_LOAD_CALLBACKS"
        App->>Loader: "dlopen() called with module"
        Loader->>Hook: "Execute callback when loaded"
        Hook->>Hook: "Apply hooks when ready"
    end
```

Sources: [config.js:154-199]()

This system ensures that hooks are applied as soon as modules become available, even if they're loaded dynamically during runtime.

## TLS Hooking

The TLS hooking system (`native-tls-hook.js`) modifies the certificate validation behavior of common TLS libraries to allow interception of encrypted traffic while maintaining security for other connections.

### Target Libraries

| Library | Platform | Description |
|---------|----------|-------------|
| `libboringssl.dylib` | iOS | Primary TLS implementation on iOS 11+ |
| `libsscronet.so` | Android | Chromium network stack (used by some apps) |
| `boringssl` | Both | Bundled by some apps (e.g., TikTok) |
| `libssl.so` | Android | Native OpenSSL in Android |

Sources: [native-tls-hook.js:35-40]()

### TLS Verification Flow

```mermaid
flowchart TD
    App["Mobile App"] -->|"HTTPS Request"| TLS["BoringSSL/Cronet\nTLS Library"]
    
    TLS -->|"SSL_set_custom_verify()"| Hook["Interceptor.replace\nHooked Function"]
    
    Hook -->|"Replace callback"| CustomVerify["buildVerificationCallback()\nCustom Verification"]
    
    CustomVerify -->|"Verification Request"| CertCheck["Certificate Check"]
    
    CertCheck -->|"SSL_get0_peer_certificates()"| CertStack["Certificate Stack\nProcessing"]
    
    CertStack -->|"sk_num(), sk_value()"| CertExtract["Extract Each\nCertificate"]
    
    CertExtract -->|"crypto_buffer_data()"| Compare["Compare with\nCERT_DER"]
    
    Compare -->|"Match Found"| Success["Return SSL_VERIFY_OK"]
    Compare -->|"No Match"| Fallback["Call Original\nCallback"]
```

Sources: [native-tls-hook.js:59-189]()

The TLS hook works by:

1. Monitoring for the loading of targeted TLS libraries
2. Hooking the certificate verification functions (`SSL_set_custom_verify` and `SSL_CTX_set_custom_verify`)
3. Replacing the original verification callback with a custom implementation
4. In the custom callback:
   - Extracting the certificate chain using BoringSSL APIs
   - Checking if any certificate in the chain matches our configured CA
   - Allowing connections if our CA is found
   - Otherwise, falling back to the original verification behavior

This selective approach ensures that only traffic through our proxy is affected, while maintaining normal security for all other connections.

## Network Connection Interception

The connection interception system (`native-connect-hook.js`) provides low-level redirection of network connections to the proxy server, regardless of whether applications respect system proxy settings.

### Connection Redirection Process

```mermaid
flowchart TD
    App["Application"] -->|"connect() socket call"| Hook["Interceptor.attach\non libc connect()"]
    
    Hook -->|"Extract socket info"| TypeCheck["Socket.type(fd)\nCheck socket type"]
    
    TypeCheck -->|"tcp or tcp6"| PortCheck["Check destination\nport and address"]
    TypeCheck -->|"Other types"| Ignore["Ignore non-TCP\nconnections"]
    
    PortCheck -->|"Already to proxy"| AllowDirect["Allow direct\nconnection"]
    PortCheck -->|"To ignored port"| AllowIgnored["Allow connection\nto ignored port"]
    PortCheck -->|"Intercept"| Modify["Modify connection\nparameters"]
    
    Modify -->|"Replace address"| ReplaceAddr["addrPtr.add().writeByteArray()\nSet PROXY_HOST"]
    Modify -->|"Replace port"| ReplacePort["portAddrBytes.setUint16()\nSet PROXY_PORT"]
    
    ReplaceAddr --> Redirected["Connection redirected\nto proxy"]
    ReplacePort --> Redirected
```

Sources: [native-connect-hook.js:20-112]()

The connection hook:

1. Converts `PROXY_HOST` to byte arrays for both IPv4 and IPv6
2. Finds and intercepts the system's `connect()` function in libc
3. For each connection attempt:
   - Identifies TCP/TCP6 sockets
   - Checks if the connection is already going to the proxy
   - For non-ignored ports, redirects the connection by modifying:
     - The destination port (to `PROXY_PORT`)
     - The destination address (to `PROXY_HOST`)

This ensures that all TCP connections, even from applications that bypass proxy settings, are redirected to the interception proxy.

## Integration with Platform-Specific Components

The core components provide the foundation upon which platform-specific implementations are built.

```mermaid
flowchart TD
    subgraph "CoreComponents"
        config["config.js\nCERT_PEM, PROXY_HOST, PROXY_PORT"]
        tls["native-tls-hook.js\nBoringSSL/Cronet Hooks"]
        connect["native-connect-hook.js\nlibc connect() Hook"]
    end
    
    subgraph "AndroidImplementation"
        android_proxy["android-proxy-override.js\nSystem Proxy Settings"]
        android_cert["android-system-certificate-injection.js\nTrust Store Injection"]
        android_unpin["android-certificate-unpinning.js\nFramework Unpinning"]
        android_fallback["android-certificate-unpinning-fallback.js\nDynamic Fallback"]
    end
    
    subgraph "iOSImplementation"
        ios_connect["ios-connect-hook.js\nNetwork Framework Hook"]
    end
    
    config -->|"CERT_DER"| tls
    config -->|"PROXY_HOST\nPROXY_PORT"| connect
    
    config -->|"Configuration"| android_proxy
    config -->|"CERT_PEM"| android_cert
    config -->|"Configuration"| android_unpin
    config -->|"Configuration"| android_fallback
    
    config -->|"Configuration"| ios_connect
    
    tls -->|"Certificate Trust"| android_unpin
    connect -->|"Low-level Redirection"| android_proxy
    
    tls -->|"Certificate Trust"| ios_connect
    connect -->|"Low-level Redirection"| ios_connect
```

Sources: [README.md:31-43](), [README.md:59-67]()

The core components enable consistent interception behavior across platforms, while platform-specific components handle unique aspects of each operating system:

1. Android requires multiple certificate unpinning techniques and system certificate injection
2. iOS primarily relies on network framework interception alongside the core components
3. Both platforms benefit from the low-level TLS and socket connection hooks

Together, this architecture provides a comprehensive and flexible system for intercepting and analyzing encrypted mobile traffic across different platforms and applications.

---

