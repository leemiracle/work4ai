# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This documentation covers the Frida-based mobile interception and unpinning system, a set of scripts designed to facilitate Man-in-the-Middle (MitM) interception of encrypted HTTP(S) traffic on mobile devices. The system provides capabilities for redirecting network traffic, bypassing certificate validation, and defeating certificate pinning on both Android and iOS platforms.

For specific setup instructions, see [Setup and Configuration](#2). For in-depth explanations of the core components, see [Core Components](#3).

## Purpose and Scope

The Frida Interception and Unpinning system serves to enable inspection and modification of otherwise secure mobile application traffic. It accomplishes this through several coordinated mechanisms:

1. Network traffic redirection to a proxy server
2. Certificate trust establishment in system and application trust stores
3. Certificate pinning bypass for various implementations
4. Fallback mechanisms for obfuscated pinning implementations

The system is modular, allowing individual components to be used independently or in combination depending on specific requirements.

Sources: [README.md:5-14]()

## System Architecture Overview

### System Components Diagram

```mermaid
flowchart TD
    subgraph "Configuration"
        config["config.js\n(CERT_PEM, PROXY_HOST, PROXY_PORT, DEBUG_MODE)"]
    end

    subgraph "Cross-Platform Components"
        native_connect["native-connect-hook.js\n(libc connect() hook)"]
        native_tls["native-tls-hook.js\n(BoringSSL validation hook)"]
    end

    subgraph "Platform-Specific Components"
        subgraph "Android"
            android_proxy["android-proxy-override.js"]
            android_cert["android-system-certificate-injection.js"]
            android_unpin["android-certificate-unpinning.js"]
            android_fallback["android-certificate-unpinning-fallback.js"]
        end
        
        subgraph "iOS"
            ios_connect["ios-connect-hook.js"]
        end
    end

    config --> native_connect
    config --> native_tls
    config --> android_proxy
    config --> android_cert
    config --> android_unpin
    config --> android_fallback
    config --> ios_connect
```

Sources: [README.md:70-95]()

The architecture is centered around a configuration file (`config.js`) that defines essential parameters like certificate information and proxy details. The system is divided into cross-platform components that work on both Android and iOS, and platform-specific components that address unique aspects of each platform's security model.

## Interception Workflow

### Traffic Interception Flow

```mermaid
sequenceDiagram
    participant App as "Mobile App"
    participant FridaHooks as "Frida Hooks"
    participant Proxy as "HTTP Proxy"
    participant Remote as "Remote Server"
    
    Note over FridaHooks: Load config and platform hooks
    
    App->>+FridaHooks: Network connection attempt
    
    alt Connection Redirection
        FridaHooks->>FridaHooks: native-connect-hook.js or ios-connect-hook.js intercepts
        Note over FridaHooks: Redirect socket connection to proxy
    else Android System Proxy
        FridaHooks->>FridaHooks: android-proxy-override.js sets system proxy
    end
    
    alt Certificate Trust
        FridaHooks->>FridaHooks: native-tls-hook.js modifies BoringSSL validation
        Note over FridaHooks: Trust configured CA certificate
    else Android Certificate Injection
        FridaHooks->>FridaHooks: android-system-certificate-injection.js
        Note over FridaHooks: Inject CA into system trust stores
    end
    
    alt Certificate Pinning Bypass
        FridaHooks->>FridaHooks: android-certificate-unpinning.js
        Note over FridaHooks: Disable known pinning implementations
    else Fallback Mechanisms
        FridaHooks->>FridaHooks: android-certificate-unpinning-fallback.js
        Note over FridaHooks: Auto-detect and patch unknown implementations
    end
    
    FridaHooks->>+Proxy: Redirected connection
    Proxy->>+Remote: Forward request
    Remote->>-Proxy: Response
    Proxy->>-FridaHooks: Forward response
    FridaHooks->>-App: Return data to app
```

Sources: [README.md:16-43](), [README.md:96-129]()

The workflow begins when a mobile application attempts to make a network connection. The Frida hooks intercept this connection, redirect it to the configured proxy server, and bypass certificate validation mechanisms to allow the proxy to inspect and modify the traffic.

## Key Components

### Configuration System

The `config.js` file serves as the central configuration point for all scripts, defining:

- `CERT_PEM`: CA certificate to be trusted, in PEM format
- `PROXY_HOST`: IP address of the proxy server
- `PROXY_PORT`: Port number of the proxy server
- `DEBUG_MODE`: Toggle for verbose logging

This configuration is loaded first and referenced by all other components.

Sources: [README.md:85-94]()

### Certificate Bypass Components

#### Cross-Platform Components Table

| Component | Primary Function | Implementation Details |
|-----------|------------------|------------------------|
| `native-connect-hook.js` | Connection redirection | Hooks libc connect() system calls to redirect TCP connections to the proxy |
| `native-tls-hook.js` | Certificate validation bypass | Modifies BoringSSL validation to trust the configured CA certificate |

Sources: [README.md:96-110]()

#### Platform-Specific Components Diagram

```mermaid
flowchart LR
    subgraph "Android Certificate Handling"
        direction TB
        android_cert["android-system-certificate-injection.js\n(System trust store injection)"]
        android_unpin["android-certificate-unpinning.js\n(Known pinning bypass)"]
        android_fallback["android-certificate-unpinning-fallback.js\n(Dynamic fallback mechanism)"]
        
        android_unpin --> android_fallback
    end
    
    subgraph "Android Proxy Handling"
        android_proxy["android-proxy-override.js\n(System proxy settings)"]
    end
    
    subgraph "iOS Specific Hooks"
        ios_connect["ios-connect-hook.js\n(iOS Network Framework hook)"]
    end
```

Sources: [README.md:112-137]()

### Android Implementation

The Android implementation consists of four main scripts:

1. **Proxy Override**: Ensures all well-behaved traffic uses the proxy by modifying system settings
2. **System Certificate Injection**: Adds the CA certificate to Android's trust stores
3. **Certificate Unpinning**: Disables various certificate pinning implementations
4. **Certificate Unpinning Fallback**: Provides dynamic fallback mechanisms for unhandled cases

Android requires more extensive handling due to the variety of certificate pinning implementations commonly used in Android applications.

Sources: [README.md:112-128]()

### iOS Implementation

iOS implementation is more streamlined, primarily consisting of:

1. **iOS Connect Hook**: Captures network traffic by hooking the iOS Network Framework
2. **Native TLS Hook**: Modifies BoringSSL validation (which is the primary certificate validation mechanism on iOS)

The iOS implementation is simpler because most iOS applications use the system's built-in networking and TLS implementations.

Sources: [README.md:130-137]()

## Usage Scenarios

The system supports several usage patterns:

1. **Full Interception**: Using all components to capture and inspect all traffic
2. **Selective Component Use**: Using only specific components (e.g., certificate unpinning only)
3. **Debugging and Testing**: Identifying and reverse engineering certificate pinning implementations

### Component Combination Example

```mermaid
flowchart TD
    subgraph "Minimal Setup (Unpinning Only)"
        config1["config.js"] --> unpin1["android-certificate-unpinning.js"]
    end
    
    subgraph "Complete Android Setup"
        config2["config.js"] --> native_connect["native-connect-hook.js"]
        config2 --> native_tls["native-tls-hook.js"]
        config2 --> android_proxy["android-proxy-override.js"]
        config2 --> android_cert["android-system-certificate-injection.js"]
        config2 --> android_unpin["android-certificate-unpinning.js"]
        android_unpin --> android_fallback["android-certificate-unpinning-fallback.js"]
    end
    
    subgraph "Complete iOS Setup"
        config3["config.js"] --> ios_connect["ios-connect-hook.js"]
        config3 --> ios_native_tls["native-tls-hook.js"]
        config3 --> ios_native_connect["native-connect-hook.js"]
    end
```

Sources: [README.md:70-81](), [README.md:16-68]()

## Summary

The Frida Interception and Unpinning system provides a comprehensive solution for mobile application traffic analysis. By combining low-level network hooks, certificate trust modifications, and pinning bypasses, it enables full visibility into otherwise secure communications. The modular design allows for flexibility in implementation, supporting both complete traffic interception and targeted functionality testing.

---

# Page: Setup and Configuration

# Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.js](config.js)

</details>



This page provides detailed instructions for setting up and configuring the Frida interception and unpinning scripts to intercept encrypted mobile traffic on Android and iOS devices. For information about the system's overall architecture and purpose, see [Overview](#1).

## Configuration File Overview

The core of the setup process is the `config.js` file, which defines essential variables used by all other scripts in the system.

```mermaid
flowchart TD
    subgraph "config.js"
        A["CERT_PEM"] --> E["Certificate Processing"]
        B["PROXY_HOST"] --> F["Proxy Configuration"]
        C["PROXY_PORT"] --> F
        D["DEBUG_MODE"] --> G["Logging System"]
        H["IGNORED_NON_HTTP_PORTS"] --> I["Connection Filter"]
    end

    E --> J["pemToDer()"]
    J --> K["CERT_DER"]
    
    F --> L["Traffic Redirection"]
    G --> M["Diagnostic Output"]
    I --> N["Port Exclusion"]
    
    K --> O["Certificate Injection"]
    K --> P["TLS Validation Override"]
    L --> Q["Socket Connection Hooks"]
```

Sources: [config.js:13-33]()

## Essential Configuration Parameters

The following parameters must be configured before using the scripts:

| Parameter | Description | Example Value | Required For |
|-----------|-------------|---------------|-------------|
| `CERT_PEM` | CA certificate in PEM format | `-----BEGIN CERTIFICATE-----\n...` | All interception scenarios |
| `PROXY_HOST` | IP address of proxy server | `127.0.0.1` | Traffic redirection |
| `PROXY_PORT` | Port number of proxy server | `8000` | Traffic redirection |

Sources: [config.js:13-22]()

### Certificate Format Requirements

The `CERT_PEM` parameter must contain a valid CA certificate in PEM format with:
- Header: `-----BEGIN CERTIFICATE-----`
- Base64-encoded certificate data
- Footer: `-----END CERTIFICATE-----`

The system validates this format and converts it to DER format internally using the `pemToDer` function.

Sources: [config.js:14-18](), [config.js:129-152]()

## Optional Configuration Parameters

| Parameter | Description | Default | Usage |
|-----------|-------------|---------|-------|
| `DEBUG_MODE` | Enable detailed logging | `false` | Set to `true` for troubleshooting |
| `IGNORED_NON_HTTP_PORTS` | Ports to exclude from redirection | `[]` | Add port numbers for non-HTTP traffic to bypass |

Sources: [config.js:25-33]()

## Platform-Specific Setup

```mermaid
flowchart LR
    subgraph "Setup Process"
        A["1. Configure config.js"] --> B["2. Start Frida on Device"]
        B --> C["3. Launch App with Scripts"]
    end
    
    subgraph "Android Scripts"
        D["config.js"]
        E["native-connect-hook.js"]
        F["native-tls-hook.js"]
        G["android-proxy-override.js"]
        H["android-system-certificate-injection.js"]
        I["android-certificate-unpinning.js"]
        J["android-certificate-unpinning-fallback.js"]
    end
    
    subgraph "iOS Scripts"
        K["config.js"]
        L["ios-connect-hook.js"]
        M["native-tls-hook.js"]
        N["native-connect-hook.js"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    
    C --> K
    C --> L
    C --> M
    C --> N
```

Sources: [README.md:16-67]()

### Android Setup

1. Start your MitM proxy and note its port number and CA certificate
2. Configure `config.js` with your certificate and proxy details
3. Install and start Frida on your Android device or emulator
4. Launch the app with the following Frida command:

```bash
frida -U \
    -l ./config.js \
    -l ./native-connect-hook.js \
    -l ./native-tls-hook.js \
    -l ./android/android-proxy-override.js \
    -l ./android/android-system-certificate-injection.js \
    -l ./android/android-certificate-unpinning.js \
    -l ./android/android-certificate-unpinning-fallback.js \
    -f $PACKAGE_ID
```

Sources: [README.md:16-43]()

### iOS Setup

1. Start your MitM proxy and note its port number and CA certificate
2. Configure `config.js` with your certificate and proxy details
3. Install and start Frida on your jailbroken iOS device
4. Launch the app with the following Frida command:

```bash
frida -U \
    -l ./config.js \
    -l ./ios/ios-connect-hook.js \
    -l ./native-tls-hook.js \
    -l ./native-connect-hook.js \
    -f $APP_ID
```

Sources: [README.md:45-67]()

## Script Selection Guide

Depending on your requirements, you can select specific scripts to include:

| Script | Purpose | When to Use |
|--------|---------|-------------|
| `config.js` | Core configuration | Always required, load first |
| `native-connect-hook.js` | Low-level connection redirection | For bypassing proxy settings |
| `native-tls-hook.js` | BoringSSL certificate validation override | For TLS interception |
| `android-proxy-override.js` | System proxy configuration | For well-behaved Android apps |
| `android-system-certificate-injection.js` | CA injection into system trust stores | For Android TLS interception |
| `android-certificate-unpinning.js` | Disable certificate pinning | For apps with pinning |
| `android-certificate-unpinning-fallback.js` | Handle unknown pinning mechanisms | For obfuscated apps |
| `ios-connect-hook.js` | iOS-specific connection hooks | For iOS connection redirection |

Sources: [README.md:70-83](), [README.md:85-143]()

## Configuration Validation and Processing

The configuration system performs several validation steps:

1. Certificate format validation
2. PEM to DER conversion for internal use
3. Module loading setup for dynamic library hooks

```mermaid
flowchart TD
    A["config.js loaded"] --> B["Certificate Format Check"]
    B --> C{"Valid PEM?"}
    C -->|Yes| D["Extract Base64 Data"]
    C -->|No| E["Error: Invalid Certificate"]
    D --> F["Convert to DER Format"]
    F --> G["Store as CERT_DER"]
    
    H["Setup Module Loader"] --> I["Register dlopen Hooks"]
    I --> J["Initialize waitForModule()"]
    
    G --> K["Ready for Frida Hooks"]
    J --> K
```

Sources: [config.js:61-68](), [config.js:129-152](), [config.js:154-199]()

## Advanced Configuration

### Debugging Mode

Setting `DEBUG_MODE` to `true` enables detailed logging:

```javascript
const DEBUG_MODE = true;
```

When enabled, the scripts output additional information about hook installations and certificate validation attempts.

Sources: [config.js:25-58]()

### Excluding Ports from Redirection

To prevent certain connections from being redirected through the proxy:

```javascript
const IGNORED_NON_HTTP_PORTS = [5353, 53];
```

This is useful for excluding DNS traffic or other non-HTTP services that might be affected by redirection.

Sources: [config.js:27-33]()

### Testing IP Connectivity

For environments where determining the optimal proxy IP is challenging, use the provided utility script:

```bash
frida -U -l ./utilities/test-ip-connectivity.js -f $PACKAGE_ID
```

This script tests connectivity to a list of candidate IP addresses and reports the first reachable one.

Sources: [README.md:138-143]()

## Troubleshooting

### Certificate Issues

If you encounter certificate-related errors:
- Verify the certificate begins with `-----BEGIN CERTIFICATE-----`
- Ensure the certificate ends with `-----END CERTIFICATE-----`
- Confirm the content between headers is valid base64-encoded data

### Proxy Connection Problems

If the application cannot connect to your proxy:
- Verify the `PROXY_HOST` is reachable from your device
- Ensure the `PROXY_PORT` is correct and not blocked by firewalls
- For Android, consider using ADB port forwarding:
  ```bash
  adb reverse tcp:$PORT tcp:$PORT
  ```

Sources: [README.md:24-25](), [config.js:61-68]()

## Summary

This page has covered the essential configuration parameters, platform-specific setup procedures, and advanced configuration options for the Frida interception and unpinning system. For more details about the individual components and how they work, see [Core Components](#3).

---

# Page: Core Components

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

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.js](config.js)

</details>



## Purpose and Scope

The Configuration System serves as the central hub for all settings and parameters used by the Frida interception and unpinning scripts. This document details how configuration values are defined, validated, and processed for use by other components. It also covers the certificate format handling system and the module loading mechanisms that enable dynamic interception of libraries.

For information about how the configuration values are used in TLS hooking, see [TLS Hooking](#3.2). For details about network connection interception, see [Network Connection Interception](#3.3).

## Configuration Parameters

The configuration system is centered around the `config.js` file, which defines the following key parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `CERT_PEM` | CA certificate in PEM format | Must be provided by user |
| `PROXY_HOST` | Intercepting proxy address | '127.0.0.1' |
| `PROXY_PORT` | Intercepting proxy port | 8000 |
| `DEBUG_MODE` | Enable extra logging | false |
| `IGNORED_NON_HTTP_PORTS` | Ports to exempt from redirection | [] |

These parameters are used throughout the system:

```mermaid
flowchart TD
    subgraph "config.js"
        CERT_PEM["CERT_PEM"]
        PROXY_HOST["PROXY_HOST"]
        PROXY_PORT["PROXY_PORT"]
        DEBUG_MODE["DEBUG_MODE"]
        IGNORED_PORTS["IGNORED_NON_HTTP_PORTS"]
        
        CERT_PEM --> CERT_DER["CERT_DER (derived)"]
    end
    
    subgraph "TLS Hooking"
        native_tls["native-tls-hook.js"]
    end
    
    subgraph "Connection Interception"
        native_connect["native-connect-hook.js"]
        android_proxy["android-proxy-override.js"]
        ios_connect["ios-connect-hook.js"]
    end
    
    subgraph "Certificate Handling"
        android_cert["android-system-certificate-injection.js"]
        android_unpin["android-certificate-unpinning.js"]
    end
    
    CERT_PEM --> native_tls
    CERT_DER --> android_cert
    CERT_PEM --> android_unpin
    
    PROXY_HOST --> native_connect
    PROXY_PORT --> native_connect
    PROXY_HOST --> android_proxy
    PROXY_PORT --> android_proxy
    PROXY_HOST --> ios_connect
    PROXY_PORT --> ios_connect
    
    DEBUG_MODE --> native_tls
    DEBUG_MODE --> native_connect
    DEBUG_MODE --> android_proxy
    DEBUG_MODE --> ios_connect
    
    IGNORED_PORTS --> native_connect
```

Sources: [config.js:13-33]()

## Certificate Handling System

The configuration system includes robust handling for the CA certificate, which is critical for TLS interception. It converts the PEM certificate format (used by most tools) to the DER format (used by internal APIs).

```mermaid
flowchart LR
    subgraph "Certificate Conversion Process"
        CERT_PEM["CERT_PEM (String)"]
        validation["PEM Format Validation"]
        extraction["Base64 Data Extraction"]
        decoding["Base64 Decoding"]
        CERT_DER["CERT_DER (Uint8Array)"]
        
        CERT_PEM --> validation
        validation --> extraction
        extraction --> decoding
        decoding --> CERT_DER
    end
    
    subgraph "Used By"
        boringssl["BoringSSL Hooks"]
        android_cert["Android System Certificate"]
    end
    
    CERT_DER --> boringssl
    CERT_DER --> android_cert
```

The conversion process involves:

1. Validating that the certificate is in proper PEM format with header/footer markers
2. Extracting the base64-encoded data between the markers
3. Decoding the base64 data to binary DER format

The system implements its own base64 decoder since Frida's JavaScript environment lacks standard base64 decoding functions like `atob()` or Node.js `Buffer`.

Sources: [config.js:60-152]()

## Module Loading System

A key feature of the configuration system is its ability to dynamically detect when specific native libraries are loaded and execute callbacks in response. This is crucial for hooking native functions at the right time.

```mermaid
flowchart TD
    subgraph "Module Loading System"
        waitForModule["waitForModule(moduleName, callback)"]
        MODULE_LOAD_CALLBACKS["MODULE_LOAD_CALLBACKS object"]
        dlopen_intercept["dlopen function interceptor"]
        
        waitForModule -->|"Try immediate load"| immediate["Module.ensureInitialized()"]
        immediate -->|"Success"| callback1["Execute callback"]
        immediate -->|"Failure"| fallback["Module.load()"]
        fallback -->|"Success"| callback2["Execute callback"]
        fallback -->|"Failure"| register["Register in MODULE_LOAD_CALLBACKS"]
        
        register --> MODULE_LOAD_CALLBACKS
        dlopen_intercept -->|"Module loaded"| check["Check MODULE_LOAD_CALLBACKS"]
        check -->|"Match found"| execute["Execute callback and remove from registry"]
    end
    
    subgraph "Used By"
        tls_hooks["TLS library hooks"]
        system_libs["System library interception"]
    end
    
    waitForModule --> tls_hooks
    waitForModule --> system_libs
```

The module loading system provides:

1. The `waitForModule(moduleName, callback)` function:
   - Tries to immediately access the module
   - Registers a callback for later if the module isn't available yet

2. An interception mechanism for `dlopen` calls:
   - Monitors when new libraries are loaded
   - Executes registered callbacks when their target modules become available

This allows the system to hook libraries like BoringSSL immediately after they're loaded, ensuring that security bypasses are in place before any certificate validation occurs.

Sources: [config.js:154-199]()

## Utility Functions

The configuration system includes several utility functions that support its operation:

| Function | Purpose |
|----------|---------|
| `decodeBase64(input)` | Converts base64 string to raw bytes (Uint8Array) |
| `pemToDer(input)` | Converts PEM certificate format to DER binary format |
| `waitForModule(moduleName, callback)` | Registers a callback for when a module is loaded |
| `getModuleName(nameOrPath)` | Extracts a module name from a full path |

These utilities enable the configuration system to process certificates and dynamically respond to module loading events, which are essential for the interception and unpinning functionality.

Sources: [config.js:80-177]()

## Configuration Validation

The system performs simple validation checks to ensure the configuration is usable:

1. Certificate validation:
   - Checks if the certificate has been replaced from the template value
   - Verifies PEM format with proper BEGIN/END CERTIFICATE markers
   - Confirms the certificate contains valid base64 data

2. Debug mode configuration:
   - When enabled, adds extra logging output with clear markers
   - Provides separation between script initialization and app runtime logs

These validations help prevent common configuration errors and provide clear error messages when the configuration is incomplete.

Sources: [config.js:42-68]()

## Integration with Other Components

The configuration parameters are imported by other scripts in the system, creating a centralized configuration approach. This ensures that all components use consistent settings.

```mermaid
flowchart LR
    subgraph "Configuration System"
        config["config.js"]
    end
    
    subgraph "Platform-Agnostic Components"
        native_tls["native-tls-hook.js"]
        native_connect["native-connect-hook.js"]
    end
    
    subgraph "Android Components"
        android_proxy["android-proxy-override.js"]
        android_cert["android-system-certificate-injection.js"]
        android_unpin["android-certificate-unpinning.js"]
        android_fallback["android-certificate-unpinning-fallback.js"]
    end
    
    subgraph "iOS Components"
        ios_connect["ios-connect-hook.js"]
    end
    
    config -->|"Import parameters"| native_tls
    config -->|"Import parameters"| native_connect
    config -->|"Import parameters"| android_proxy
    config -->|"Import parameters"| android_cert
    config -->|"Import parameters"| android_unpin
    config -->|"Import parameters"| android_fallback
    config -->|"Import parameters"| ios_connect
    
    CERT_HANDLING["Certificate Format Handling"] -.->|"Used by"| native_tls
    CERT_HANDLING -.->|"Used by"| android_cert
    
    MODULE_LOADING["Module Loading System"] -.->|"Used by"| native_tls
    MODULE_LOADING -.->|"Used by"| native_connect
```

The configuration system acts as the foundation for all other components, providing both the runtime parameters and the supporting utilities needed for their operation.

Sources: [config.js:1-199]()

---

# Page: TLS Hooking

# TLS Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-tls-hook.js](native-tls-hook.js)

</details>



This document explains how the system hooks into Transport Layer Security (TLS) libraries to bypass certificate validation, allowing encrypted traffic to be intercepted by a proxy. This component is critical for inspecting HTTPS traffic from applications that would otherwise reject connections using self-signed certificates. For information about how network connections are intercepted and redirected to the proxy, see [Network Connection Interception](#3.3).

## Overview

TLS hooking is a core component that ensures applications trust our configured certificate authority (CA), enabling successful interception of encrypted traffic. Rather than completely disabling TLS validation (which would be insecure), the system implements a relaxed but controlled validation mechanism that specifically trusts connections secured by our designated CA.

```mermaid
flowchart TD
    A["Mobile Application"] -->|"HTTPS Request"| B["TLS Handshake"]
    B -->|"Without Hooking"| C["Certificate Validation<br>(Would Reject)"]
    B -->|"With Hooking"| D["Hooked Certificate<br>Validation"]
    D -->|"Certificate Chain<br>Contains Our CA"| E["Connection Accepted"]
    D -->|"No Match"| F["Default Validation<br>Behavior"]
    C -->|"Pinning Failure"| G["Connection Rejected"]
    F -->|"Valid Certificate"| E
    F -->|"Invalid Certificate"| G
    E -->|"Encrypted Traffic"| H["Proxy Server"]
```

Sources: [native-tls-hook.js:1-33]()

## Target Libraries

The TLS hooking mechanism targets multiple libraries across different platforms to ensure comprehensive coverage for various applications. Each library is hooked as soon as it's loaded by the application.

| Library | Platform | Purpose | 
|---------|----------|---------|
| `libboringssl.dylib` | iOS | Primary TLS implementation for iOS 11+ |
| `libsscronet.so` | Android | Chromium network stack (used by TikTok and others) |
| `boringssl` | iOS | Bundled by some apps directly |
| `libssl.so` | Android | Native OpenSSL implementation |

The system detects when these libraries are loaded and applies the appropriate hooks:

```mermaid
flowchart LR
    A["Application Launch"] --> B["Module Loading"]
    B --> C{"Target Library<br>Detection"}
    C --> D["libboringssl.dylib<br>(iOS)"]
    C --> E["libsscronet.so<br>(Android)"]
    C --> F["boringssl<br>(Bundled)"]
    C --> G["libssl.so<br>(Android OpenSSL)"]
    D --> H["Apply TLS Hooks"]
    E --> H
    F --> H
    G --> H
    H --> I["Intercept Certificate<br>Validation Calls"]
```

Sources: [native-tls-hook.js:35-57]()

## Certificate Validation Hooking Process

The TLS hooking process works by replacing the custom verification callbacks used by TLS libraries. When an application attempts to validate a certificate chain, our custom validator intercepts the process.

### Hooking Mechanism

The system hooks into key functions that handle certificate validation:

1. `SSL_set_custom_verify` - Sets verification callback for a specific SSL connection
2. `SSL_CTX_set_custom_verify` - Sets verification callback for an SSL context (applies to all connections)

```mermaid
sequenceDiagram
    participant App as Application
    participant SSL as SSL Library
    participant Hook as TLS Hook
    participant Real as Original Validator
    
    App->>SSL: Initiate TLS connection
    SSL->>Hook: Check certificate validity
    Hook->>Hook: Extract peer certificates
    Hook->>Hook: Compare against trusted CA
    
    alt Certificate chain contains our CA
        Hook->>App: SSL_VERIFY_OK (Accept connection)
    else Certificate chain does not contain our CA
        Hook->>Real: Fall back to original validator
        Real->>Hook: Validation result
        Hook->>App: Pass through original result
    end
```

Sources: [native-tls-hook.js:173-196]()

## Certificate Validation Implementation

The validation implementation performs a pragmatic check: it accepts any certificate chain that contains the exact CA certificate configured in the system. This intentionally relaxed validation is suitable for controlled testing environments but not for production security.

### Validation Algorithm

```mermaid
flowchart TD
    A["SSL Connection"] --> B["Get Peer Certificates"]
    B --> C["Iterate Through Certificate Chain"]
    C --> D{"Certificate Matches<br>Our CA?"}
    D -->|"Yes"| E["Accept Connection<br>(SSL_VERIFY_OK)"]
    D -->|"No"| F{"More Certificates<br>in Chain?"}
    F -->|"Yes"| C
    F -->|"No"| G["Fall Back to Original<br>Validation Callback"]
    G --> H["Return Original<br>Validation Result"]
```

The implementation includes:

1. Extracting the certificate chain using `SSL_get0_peer_certificates`
2. For each certificate in the chain:
   - Checking if the certificate matches the configured CA certificate
   - If there's a match, immediately accepting the connection
3. If no match is found, falling back to the original validation callback

The certificate comparison is performed by:

1. Comparing certificate length
2. Performing a byte-by-byte comparison of certificate data

Sources: [native-tls-hook.js:99-171]()

### Thread Safety Considerations

The implementation includes a thread safety mechanism to prevent issues when multiple threads attempt to validate certificates simultaneously:

1. Tracking threads currently performing validation
2. Waiting for ongoing validations to complete before starting a new one
3. Ensuring a thread doesn't deadlock itself if it re-enters the validation process

Sources: [native-tls-hook.js:106-119]()

## Low-Level Certificate Handling

The implementation directly interacts with BoringSSL's internal structures and functions to access and validate certificates:

```mermaid
flowchart LR
    A["SSL Connection"] --> B["SSL_get0_peer_certificates()"]
    B --> C["STACK_OF(CRYPTO_BUFFER)"]
    C --> D["sk_num()"]
    D --> E["Count Certificates"]
    C --> F["sk_value()"]
    F --> G["Individual Certificate"]
    G --> H["CRYPTO_BUFFER_len()"]
    H --> I["Certificate Size"]
    G --> J["CRYPTO_BUFFER_data()"]
    J --> K["Certificate Data"]
    K --> L["Compare With CA"]
```

Key functions used:

1. Certificate Chain Access:
   - `SSL_get0_peer_certificates` - Get the peer certificate chain
   - `sk_num` - Get the number of certificates in the stack
   - `sk_value` - Get a certificate from the stack

2. Certificate Data Access:
   - `CRYPTO_BUFFER_len` - Get the length of the certificate data
   - `CRYPTO_BUFFER_data` - Get a pointer to the certificate data

Sources: [native-tls-hook.js:60-90]()

## PSK Identity Handling

The TLS hook also patches the `SSL_get_psk_identity` function, which is required for certain verification paths:

```mermaid
flowchart LR
    A["SSL Connection"] --> B["SSL_get_psk_identity()"]
    B -->|"Original"| C["Return PSK Identity"]
    B -->|"Hooked"| D["Return Placeholder Value"]
```

This ensures that any code that checks the PSK identity doesn't fail the connection. The function is replaced to always return a placeholder value ("PSK_IDENTITY_PLACEHOLDER").

Sources: [native-tls-hook.js:200-209]()

## Platform Considerations

### iOS

- BoringSSL (`libboringssl.dylib`) is the primary target on iOS as Apple has used it since iOS 11 (2017)
- The implementation warns if the library cannot be hooked, as this would prevent TLS interception
- Special handling for iOS callbacks that can reject connections independently of return values

### Android

- Multiple libraries (Cronet, native OpenSSL) are targeted for broader compatibility
- Different callback behavior compared to iOS - Cronet assumes its callback is always called

Sources: [native-tls-hook.js:48-56](), [native-tls-hook.js:121-127]()

## Integration with Other System Components

TLS hooking works in conjunction with other components of the certificate bypassing system:

```mermaid
flowchart TD
    A["Mobile App"] --> B["Establish HTTPS Connection"]
    
    subgraph "Certificate Bypassing System"
        C["TLS Hooking<br>(native-tls-hook.js)"]
        D["Certificate Unpinning<br>(Platform-Specific)"]
        E["System Certificate Injection<br>(Android)"]
    end
    
    B --> C
    B --> D
    B --> E
    
    C --> F["Trust Connections<br>Using Our CA"]
    D --> G["Disable App<br>Certificate Pinning"]
    E --> H["Add CA to<br>System Store"]
    
    F --> I["Successful HTTPS<br>Interception"]
    G --> I
    H --> I
```

The TLS hooking component is responsible for the low-level certificate validation bypass, while other components handle:

- Certificate unpinning specific to the platform (see [Certificate Unpinning](#4.1))
- System certificate injection on Android (see [System Certificate Injection](#4.3))
- Network connection redirection (see [Network Connection Interception](#3.3))

Sources: [native-tls-hook.js:1-33]()

## Limitations

The TLS hooking implementation has several intentional limitations:

1. It does not reject certificates with the wrong hostname
2. It does not validate certificate expiration
3. It performs an exact match against the CA certificate, not a proper certificate chain validation

These limitations make it suitable for controlled testing environments but not for production security contexts.

Sources: [native-tls-hook.js:129-138]()

---

# Page: Network Connection Interception

# Network Connection Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-connect-hook.js](native-connect-hook.js)

</details>



## Purpose and Scope

This document details the network connection interception system, which redirects application traffic to a proxy for inspection. The interception mechanism works at the socket level to capture network connections even from applications that ignore system proxy settings. This approach ensures comprehensive traffic capture, regardless of how applications establish their connections.

For information about TLS certificate handling and validation bypassing, see [TLS Hooking](#3.2). For platform-specific proxy implementation details, see [Android Proxy Override](#4.4) and [iOS Connection Hooking](#5.1).

## Overview

The network connection interception system functions by hooking into the native socket API, specifically the `connect()` function found in libc. This low-level approach ensures that all TCP connections can be redirected, regardless of whether the application respects system proxy settings.

```mermaid
flowchart LR
    subgraph "Application"
        App["Mobile App"]
    end

    subgraph "Frida Interception"
        Hook["native-connect-hook.js"]
    end

    subgraph "Network"
        Proxy["Proxy Server"]
        Target["Target Server"]
    end

    App -->|"1. connect(target_ip, target_port)"| Hook
    Hook -->|"2. Modified connect(proxy_ip, proxy_port)"| Proxy
    Proxy -->|"3. Forward connection"| Target
    Target -->|"4. Response"| Proxy
    Proxy -->|"5. Response"| App
```

Sources: [native-connect-hook.js:1-18]()

## Socket Interception Mechanism

The interception mechanism hooks into the native `connect()` function of the operating system's C library (libc). This function is the common final pathway for all TCP socket connections, making it an ideal interception point.

```mermaid
flowchart TD
    A["Application Socket API"] -->|"Socket creation"| B["socket()"]
    B --> C["connect(sockfd, addr, addrlen)"]
    
    subgraph "Frida Hook"
        D["Interceptor.attach()"]
        E["onEnter Handler"]
        F["Check Socket Type"]
        G["Extract Address & Port"]
        H["Should Be Intercepted?"]
        I["Modify Destination"]
    end
    
    C -->|"Intercept"| D
    D --> E
    E --> F
    F -->|"TCP/TCP6 only"| G
    G --> H
    H -->|"Yes"| I
    I -->|"Modified call"| J["Native connect()"]
    H -->|"No"| J
    F -->|"Other socket types"| J
    
    J -->|"Connection established"| K["Connected Socket"]
```

Sources: [native-connect-hook.js:24-105]()

### Technical Implementation

The implementation cross-platform compatibility is achieved by finding the appropriate `connect()` function export in the system libraries:

```mermaid
flowchart LR
    connectFn["connectFn"]
    
    subgraph "Platform Detection"
        Android["libc.so"]
        Linux["libc.so.6"]
        iOS["libsystem_kernel.dylib"]
    end
    
    connectFn -.->|"Find on Android"| Android
    connectFn -.->|"Find on Linux"| Linux
    connectFn -.->|"Find on iOS"| iOS
    
    Android -->|"connect"| Hook["Hook Function"]
    Linux -->|"connect"| Hook
    iOS -->|"connect"| Hook
    
    Hook -->|"Interceptor.attach()"| Intercept["Intercept Connections"]
```

Sources: [native-connect-hook.js:24-32]()

## Address Interception and Modification

When a connection is intercepted, the system performs these key operations:

1. Extracts socket file descriptor and determines socket type
2. Obtains original destination address and port
3. Checks if the connection should be intercepted (based on port)
4. Rewrites the destination address and port to point to the proxy

The system handles both IPv4 and IPv6 addresses differently due to their structure:

| Address Type | Structure | Modification |
|--------------|-----------|--------------|
| IPv4 | 4 bytes offset by 4 (2 for family, 2 for port) | Replace with proxy IPv4 address |
| IPv6 | 16 bytes offset by 8 (2 for family, 2 for port, 4 for flowinfo) | Replace with IPv6-mapped version of proxy address |

Sources: [native-connect-hook.js:33-92]()

### Address Handling

The system includes utility functions to handle different IP address formats:

```mermaid
flowchart TD
    A["getReadableAddress()"] -->|"IPv4 detection"| B{"isIPv6?"}
    B -->|"No"| C["Format as a.b.c.d"]
    B -->|"Yes"| D{"Is IPv4-mapped?"}
    D -->|"Yes"| E["Format as ::ffff:a.b.c.d"]
    D -->|"No"| F["Format as IPv6 hex"]
    
    G["areArraysEqual()"] -->|"Compare IP addresses"| H["Check if already intercepted"]
```

Sources: [native-connect-hook.js:114-140]()

## Detailed Connection Interception Flow

The following diagram illustrates the detailed decision flow that occurs when a connection is intercepted:

```mermaid
flowchart TD
    Start["Socket connect() call"] --> CheckType{"Socket Type?"}
    
    CheckType -->|"TCP/TCP6"| ExtractInfo["Extract address and port"]
    CheckType -->|"Other"| Allow["Allow unmodified connection"]
    
    ExtractInfo --> CheckIfProxy{"Is already connecting\nto proxy?"}
    CheckIfProxy -->|"Yes"| Allow
    CheckIfProxy -->|"No"| CheckPort{"Should intercept\nthis port?"}
    
    CheckPort -->|"No (in ignore list)"| Allow
    CheckPort -->|"Yes"| Intercept["Intercept connection"]
    
    Intercept --> ModifyPort["Modify port to PROXY_PORT"]
    ModifyPort --> ModifyAddr{"Address type?"}
    
    ModifyAddr -->|"IPv4"| ModIPv4["Replace with PROXY_HOST_IPv4_BYTES"]
    ModifyAddr -->|"IPv6"| ModIPv6["Replace with PROXY_HOST_IPv6_BYTES"]
    
    ModIPv4 --> Continue["Continue with modified connection"]
    ModIPv6 --> Continue
    Continue --> End["Connect to proxy instead"]
```

Sources: [native-connect-hook.js:33-105]()

## Integration with Configuration System

The connection hooking system relies on several configuration parameters defined in the central configuration system:

| Parameter | Purpose |
|-----------|---------|
| `PROXY_HOST` | The hostname or IP address of the proxy server |
| `PROXY_PORT` | The port number of the proxy server |
| `IGNORED_NON_HTTP_PORTS` | Ports to exclude from interception (likely not HTTP/HTTPS) |
| `DEBUG_MODE` | Enables additional logging for debugging |

These parameters allow customization of the interception behavior to match specific requirements.

Sources: [native-connect-hook.js:20-22](), [native-connect-hook.js:46](), [native-connect-hook.js:66-69]()

## System Architecture Context

The connection interception component fits into the larger system architecture as follows:

```mermaid
flowchart TD
    subgraph "Core Components"
        config["config.js"]
        native_connect["native-connect-hook.js"]
        native_tls["native-tls-hook.js"]
    end
    
    subgraph "Platform-Specific"
        android["Android Components"]
        ios["iOS Components"]
    end
    
    subgraph "Connection Flow"
        app["Mobile Application"]
        proxy["Proxy Server"]
        target["Target Servers"]
    end
    
    config -->|"Provides configuration"| native_connect
    native_connect -->|"Complements"| native_tls
    native_connect -->|"Used by"| android
    native_connect -->|"Used by"| ios
    
    app -->|"Network request"| native_connect
    native_connect -->|"Redirect"| proxy
    proxy -->|"Forward"| target
```

Sources: [native-connect-hook.js:1-18]()

## Usage Considerations

The network connection interception system provides several important benefits:

1. **Universal Coverage**: Works with applications that ignore proxy settings (such as Flutter apps)
2. **Complementary Function**: Works alongside proxy configuration to ensure maximum compatibility
3. **Transparent Operation**: Applications are unaware their connections are being redirected
4. **Cross-Platform**: Functions on both Android and iOS with the same core mechanism

However, it's important to note:

- This mechanism only redirects traffic; it doesn't address certificate validation (that's handled by the TLS hooking components)
- Only TCP connections are intercepted; UDP and Unix socket communications pass through unchanged
- Applications might behave differently if they detect unexpected connection behavior

Sources: [native-connect-hook.js:1-18](), [native-connect-hook.js:93-94]()

---

# Page: Android Implementation

# Android Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android/android-certificate-unpinning-fallback.js](android/android-certificate-unpinning-fallback.js)
- [android/android-certificate-unpinning.js](android/android-certificate-unpinning.js)
- [android/android-proxy-override.js](android/android-proxy-override.js)
- [android/android-system-certificate-injection.js](android/android-system-certificate-injection.js)

</details>



This page provides an overview of the Android-specific components in the Frida interception and unpinning system. These components work together to intercept HTTPS traffic on Android by overriding proxy settings, injecting certificates into the system trust store, and bypassing certificate pinning techniques. For information about the core, platform-agnostic components, see [Core Components](#3).

## Overview

The Android implementation consists of four primary components:

1. **Proxy Override** - Forces all traffic through the configured proxy
2. **System Certificate Injection** - Adds the intercept certificate to the system trust store
3. **Certificate Unpinning** - Disables various certificate pinning implementations
4. **Fallback Certificate Unpinning** - Dynamically handles unknown certificate validation methods

These components can be used together or individually, depending on the interception requirements. When used together, they provide a comprehensive solution for intercepting encrypted HTTPS traffic from Android applications, even when certificate pinning is employed.

```mermaid
flowchart TD
    subgraph "Android Implementation Components"
        A["android-proxy-override.js"] --> |"Routes traffic to proxy"| P("Proxy Redirection")
        B["android-system-certificate-injection.js"] --> |"Injects certificate"| T("Trust Store Modification")
        C["android-certificate-unpinning.js"] --> |"Disables known pinning"| U("Certificate Unpinning")
        D["android-certificate-unpinning-fallback.js"] --> |"Handles unknowns"| F("Dynamic Certificate Exception Handling")
    end

    P --> |"Sends traffic to"| PROXY["Configured Proxy (PROXY_HOST:PROXY_PORT)"]
    T --> |"Trusts"| CERT["Certificate (CERT_PEM)"]
    U --> |"Patches"| LIBS["Common Libraries (OkHttp, Trustkit, etc)"]
    F --> |"Monitors and patches"| ERRORS["Certificate Validation Errors"]

    PROXY --> |"Intercepts"| TRAFFIC["HTTPS Traffic"]
    CERT --> |"Enables"| MITM["TLS Interception"]
    LIBS --> |"Allows"| MITM
    ERRORS --> |"Auto-fixes"| MITM
```

Sources: [README.md:111-114](), [android/android-proxy-override.js:1-21](), [android/android-system-certificate-injection.js:1-21](), [android/android-certificate-unpinning.js:1-24](), [android/android-certificate-unpinning-fallback.js:1-25]()

## Android Proxy Override

The proxy override component ensures all HTTP and HTTPS traffic from the application is routed through the specified proxy. This is implemented at multiple levels to maximize coverage:

1. **System Properties** - Sets Java system properties used by networking APIs
2. **ConnectivityManager** - Overrides the default proxy at the Android system level
3. **ProxySelector** - Intercepts all proxy selection decisions in the application

```mermaid
flowchart LR
    subgraph "android-proxy-override.js"
        SP["System Properties"]
        CM["ConnectivityManager"]
        PS["ProxySelector"]
    end

    SP -->|"Sets"| SYS_PROPS["http.proxyHost
                            http.proxyPort
                            https.proxyHost
                            https.proxyPort"]
    
    CM -->|"Returns"| PROXY_INFO["ProxyInfo(PROXY_HOST, PROXY_PORT, '')"]
    
    PS -->|"Rewrites all implementations of"| SELECT["select()"]
    
    SELECT -->|"Returns"| PROXY_LIST["Collections.singletonList(proxy)"]
    
    NET["Network Requests"] -->|"Use"| SYS_PROPS
    NET -->|"Query"| CM
    NET -->|"Call"| PS
    
    SYS_PROPS -->|"Direct to"| PROXY["Proxy Server"]
    PROXY_INFO -->|"Direct to"| PROXY
    PROXY_LIST -->|"Direct to"| PROXY
```

Sources: [android/android-proxy-override.js:22-97]()

The proxy override component implements protection against applications trying to reset or modify proxy settings. System properties related to proxy configuration are monitored, and any attempts to change them are blocked to maintain the interception proxy settings.

## System Certificate Injection

This component injects the intercepting certificate into Android's system trust store, enabling successful validation of HTTPS connections through the proxy without modifying application code.

```mermaid
flowchart TD
    subgraph "android-system-certificate-injection.js"
        PC["Parse Certificate"]
        TCI["Modify TrustedCertificateIndex"]
    end
    
    CERT_PEM["CERT_PEM from config.js"] -->|"Input"| PC
    PC -->|"Creates"| X509["X.509 Certificate"]
    
    X509 -->|"Injected into"| TCI
    
    TCI -->|"Hooks"| INIT["$init() Constructor"]
    TCI -->|"Hooks"| RESET["reset() Method"]
    
    INIT -->|"Automatically adds certificate during"| CACHE_INIT["Trust Cache Initialization"]
    RESET -->|"Re-adds certificate after"| CACHE_RESET["Trust Cache Reset"]
    
    subgraph "Target Classes"
        C1["com.android.org.conscrypt.TrustedCertificateIndex"]
        C2["org.conscrypt.TrustedCertificateIndex"]
        C3["org.apache.harmony.xnet.provider.jsse.TrustedCertificateIndex"]
    end
    
    TCI -->|"Modifies"| C1
    TCI -->|"Modifies"| C2
    TCI -->|"Modifies"| C3
```

Sources: [android/android-system-certificate-injection.js:22-88]()

The system certificate injection works by directly modifying the TrustedCertificateIndex classes, which are used by Conscrypt (Android's TLS implementation) to cache trusted certificates. By injecting the certificate early in the application lifecycle, this ensures that all TLS connections will trust the certificate by default, without requiring changes to individual TLS client implementations.

## Certificate Unpinning

Certificate pinning is a security technique used by applications to validate specific certificates rather than trusting the entire system certificate store. The certificate unpinning component disables these checks in common libraries and frameworks to allow interception.

```mermaid
flowchart TD
    subgraph "android-certificate-unpinning.js"
        PINNING_FIXES["PINNING_FIXES Dictionary"]
        HOOK_LOGIC["Hook Application Logic"]
    end
    
    PINNING_FIXES -->|"Defines patches for"| LIBRARIES["Multiple Library Implementations"]
    
    subgraph "Target Libraries"
        direction LR
        L1["Native HttpsURLConnection"]
        L2["Native SSLContext"]
        L3["OkHttp v3"]
        L4["SquareUp OkHttp"]
        L5["Trustkit"]
        L6["Appcelerator"]
        L7["PhoneGap/Cordova"]
        L8["IBM WorkLight"]
        L9["Netty"]
        L10["Appmattus Cert Transparency"]
    end
    
    HOOK_LOGIC -->|"Dynamically applies patches to"| LIBRARIES
    
    LIBRARIES -->|"Uses"| PATCH_METHODS["Patch Methods:
                                        NO_OP
                                        RETURN_TRUE
                                        CHECK_OUR_TRUST_MANAGER_ONLY"]
    
    CERT["Custom X509TrustManager"] -->|"Built with"| CERT_PEM["CERT_PEM from config.js"]
    CERT -->|"Used by"| PATCH_METHODS
```

Sources: [android/android-certificate-unpinning.js:26-539]()

The certificate unpinning component implements a declarative approach to handling multiple certificate pinning techniques. It defines a comprehensive set of patches in the `PINNING_FIXES` object, which maps class names to method modifications. For each class, the relevant methods are identified and replaced with implementations that allow the custom certificate to pass validation.

Key strategies for unpinning include:
- Replacing validation methods with no-operation (`NO_OP`) functions
- Forcing validation methods to return `true`
- Replacing certificate checkers with a custom implementation that trusts the provided certificate

## Fallback Certificate Unpinning

The fallback unpinning mechanism serves as a safety net for handling certificate pinning techniques that are unknown or obfuscated. It monitors for certificate validation exceptions and dynamically generates patches for the methods that triggered them.

```mermaid
flowchart TD
    subgraph "android-certificate-unpinning-fallback.js" 
        HOOK["Hook TLS Exceptions"]
        DETECT["Detect Validation Failures"]
        ANALYZE["Analyze Stack Trace"]
        PATCH["Generate Dynamic Patch"]
    end
    
    HOOK -->|"Monitors"| EXCEPTIONS["SSLPeerUnverifiedException
                                    CertificateException"]
    
    EXCEPTIONS -->|"Triggers"| DETECT
    DETECT -->|"Extracts"| ERROR_MSG["Error Message"]
    DETECT -->|"Examines"| ANALYZE
    
    ANALYZE -->|"Identifies"| FAILING_CLASS["Failing Class"]
    ANALYZE -->|"Identifies"| FAILING_METHOD["Failing Method"]
    
    FAILING_CLASS -->|"Input to"| PATCH
    FAILING_METHOD -->|"Input to"| PATCH
    
    PATCH -->|"Creates"| PATCHED_METHOD["Patched Method Implementation"]
    
    subgraph "Recognition Patterns"
        P1["OkHttp Check Method"]
        P2["Appmattus OkHttp Intercept Method"]
        P3["X509TrustManager"]
    end
    
    ERROR_MSG -->|"Matched against"| P1
    ERROR_MSG -->|"Matched against"| P2
    FAILING_CLASS -->|"Matched against"| P3
    
    P1 -->|"Determines"| PATCH_TYPE["Patch Type"]
    P2 -->|"Determines"| PATCH_TYPE
    P3 -->|"Determines"| PATCH_TYPE
    
    PATCH_TYPE -->|"Informs"| PATCH
```

Sources: [android/android-certificate-unpinning-fallback.js:27-242]()

The fallback certificate unpinning mechanism works as follows:

1. **Exception Monitoring**: Hooks into TLS certificate exceptions (`SSLPeerUnverifiedException` and `CertificateException`).
2. **Error Analysis**: When an exception is thrown, extracts the error message and analyzes the stack trace to identify the source of the validation failure.
3. **Pattern Recognition**: Attempts to recognize the failing method based on signature patterns:
   - OkHttp certificate pinning checks
   - Appmattus certificate transparency interceptors
   - X509TrustManager implementations
4. **Dynamic Patching**: Generates and applies appropriate patches based on the recognized pattern.

The fallback mechanism is designed to handle the first failure but patch subsequent validation attempts, making it particularly useful for heavily obfuscated applications where standard unpinning techniques fail.

## Execution Flow

The following diagram illustrates how the Android implementation components work together in a typical HTTPS interception scenario:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Proxy as "Proxy Override"
    participant Cert as "System Certificate Injection"
    participant Unpin as "Certificate Unpinning"
    participant Fallback as "Fallback Unpinning"
    participant Interceptor as "Proxy Interceptor"
    participant Server as "Remote Server"
    
    Note over App,Server: Initialization Phase
    Cert->>Cert: Inject certificate into TrustedCertificateIndex
    Unpin->>Unpin: Hook known pinning libraries
    Proxy->>Proxy: Override system proxy settings
    Fallback->>Fallback: Hook certificate exceptions
    
    Note over App,Server: Connection Phase
    App->>App: Initiate HTTPS request
    App->>Proxy: Get proxy configuration
    Proxy->>App: Return PROXY_HOST:PROXY_PORT
    App->>Interceptor: Send request via proxy
    
    Note over App,Server: TLS Handshake Phase
    Interceptor->>App: Present intercepting certificate
    App->>Cert: Validate certificate
    Cert->>App: Certificate trusted (injected)
    
    Note over App,Server: Certificate Pinning Phase
    App->>Unpin: Perform pinning validation
    Unpin->>App: Validation bypassed
    
    Note over App,Server: Request Processing Phase
    App->>Interceptor: Complete HTTPS request
    Interceptor->>Server: Forward request to actual server
    Server->>Interceptor: Send response
    Interceptor->>App: Return response
    
    Note over App,Server: Error Handling Phase
    alt Unknown Pinning Method
        App->>App: Certificate validation fails
        App->>Fallback: Throw certificate exception
        Fallback->>Fallback: Analyze and patch method
        App->>App: Retry request (succeeds)
    end
```

Sources: [README.md:16-43](), [android/android-proxy-override.js](), [android/android-system-certificate-injection.js](), [android/android-certificate-unpinning.js](), [android/android-certificate-unpinning-fallback.js]()

## Integration with Core Components

The Android implementation relies on the core components for configuration and additional functionality. The following table shows the relationships between Android-specific and core components:

| Android Component | Depends On Core Components | Purpose |
|-------------------|----------------------------|---------|
| Proxy Override | `config.js` (PROXY_HOST, PROXY_PORT) | Gets proxy configuration to override system settings |
| System Certificate Injection | `config.js` (CERT_PEM) | Gets certificate to inject into trust store |
| Certificate Unpinning | `config.js` (CERT_PEM, DEBUG_MODE) | Gets certificate for trust validation and debug settings |
| Fallback Unpinning | `config.js` (DEBUG_MODE), Certificate Unpinning | Gets debug settings and uses certificate unpinning utilities |
| All Components | `native-connect-hook.js` | Works alongside low-level socket redirection |
| All Components | `native-tls-hook.js` | Works alongside low-level TLS interception |

Sources: [README.md:30-42](), [README.md:70-81]()

## Technical Implementation Details

### Custom Trust Manager Implementation

A critical part of the Android unpinning system is the creation of a custom trust manager that only trusts the provided certificate:

```mermaid
flowchart TD
    subgraph "Custom Trust Manager Creation"
        CERT_PEM["CERT_PEM from config.js"] -->|"Parse"| X509_CERT["X.509 Certificate"]
        X509_CERT -->|"Store in"| KEYSTORE["Java KeyStore"]
        KEYSTORE -->|"Initialize"| TMF["TrustManagerFactory"]
        TMF -->|"Get"| TMS["TrustManagers[]"]
        TMS -->|"Find"| X509TM["X509TrustManager"]
    end
    
    X509TM -->|"Used by"| UNPIN["Certificate Unpinning"]
    X509TM -->|"Used by"| FALLBACK["Fallback Unpinning"]
    
    subgraph "Usage in Pinning Bypasses"
        UNPIN -->|"Replace validation with"| OUR_VALIDATION["Our validation logic"]
        FALLBACK -->|"Patch methods to use"| OUR_VALIDATION
    end
```

Sources: [android/android-certificate-unpinning.js:26-69]()

The custom trust manager implementation ensures that our certificate is trusted while maintaining standard validation for all other certificates. This approach is more secure than disabling certificate validation entirely, as it only allows interception by the designated proxy.

### Certificate Unpinning Targets

The certificate unpinning component targets a wide range of libraries and frameworks that implement certificate pinning:

| Library/Framework | Target Class | Methods Hooked | Unpinning Approach |
|-------------------|--------------|----------------|-------------------|
| HttpsURLConnection | `javax.net.ssl.HttpsURLConnection` | `setDefaultHostnameVerifier`, `setSSLSocketFactory`, `setHostnameVerifier` | No-operation |
| SSLContext | `javax.net.ssl.SSLContext` | `init` | Replace trust managers |
| Conscrypt | `com.android.org.conscrypt.CertPinManager` | `isChainValid`, `checkChainPinning` | Return true, no-operation |
| Android Network Security Config | `android.security.net.config.NetworkSecurityConfig` | `$init` | Remove pin sets |
| OkHttp (Android) | `com.android.okhttp.*` | Various | Replace with default verifiers |
| OkHttp v3 | `okhttp3.CertificatePinner` | `check` variants | No-operation |
| SquareUp OkHttp | `com.squareup.okhttp.CertificatePinner` | `check` variants | No-operation |
| TrustKit | `com.datatheorem.android.trustkit.pinning.PinningTrustManager` | `checkServerTrusted` | Use custom trust manager |
| Appcelerator | `appcelerator.https.PinningTrustManager` | `checkServerTrusted` | Use custom trust manager |
| PhoneGap/Cordova | Multiple | Multiple | Various approaches |
| IBM WorkLight | Multiple | Multiple | Various approaches |
| Netty | `io.netty.handler.ssl.util.FingerprintTrustManagerFactory` | `checkTrusted` | No-operation |
| Appmattus | `com.appmattus.certificatetransparency.*` | Multiple | Various approaches |

Sources: [android/android-certificate-unpinning.js:81-432]()

The implementation follows a declarative approach, with a central `PINNING_FIXES` dictionary that maps class names to method modifications. This design makes it easy to add support for new libraries and frameworks as they become available.

## Usage and Limitations

The Android implementation is most effective when all components are used together, but individual components can be used separately for specific use cases:

```mermaid
flowchart TD
    subgraph "Usage Scenarios"
        US1["Full Interception"]
        US2["Unpinning Only"]
        US3["Proxy Override Only"]
        US4["Certificate Injection Only"]
    end
    
    US1 -->|"Uses"| COMPONENTS1["All Components:
                              - android-proxy-override.js
                              - android-system-certificate-injection.js
                              - android-certificate-unpinning.js
                              - android-certificate-unpinning-fallback.js
                              - native-connect-hook.js
                              - native-tls-hook.js"]
    
    US2 -->|"Uses"| COMPONENTS2["Unpinning Components:
                               - android-certificate-unpinning.js
                               - android-certificate-unpinning-fallback.js"]
    
    US3 -->|"Uses"| COMPONENTS3["Proxy Components:
                               - android-proxy-override.js
                               - native-connect-hook.js"]
    
    US4 -->|"Uses"| COMPONENTS4["Certificate Components:
                               - android-system-certificate-injection.js
                               - native-tls-hook.js"]
    
    subgraph "Limitations"
        L1["First request may fail with fallback unpinning"]
        L2["Some frameworks (e.g., Flutter) need native hooks"]
        L3["Heavy obfuscation may require additional analysis"]
    end
```

Sources: [README.md:16-43](), [README.md:70-81](), [android/android-certificate-unpinning-fallback.js:10-19]()

### Limitations and Considerations

1. **Fallback Unpinning Behavior**: The fallback unpinning mechanism operates by detecting failures, which means the first request with an unknown pinning technique will fail, but subsequent requests should succeed.

2. **Framework Support**: Some frameworks, particularly those with native networking implementations like Flutter, may not respect system proxy settings and require additional hooks via `native-connect-hook.js`.

3. **Obfuscation**: Heavily obfuscated applications may use custom or renamed certificate pinning implementations that are difficult to detect automatically. In these cases, the fallback mechanism provides diagnostic information to assist with manual analysis.

4. **Maintenance**: As certificate pinning techniques evolve, new implementations may need to be added to the `PINNING_FIXES` dictionary to maintain effectiveness.

Overall, the Android implementation provides a robust and comprehensive approach to intercepting HTTPS traffic from Android applications, with mechanisms to handle both known and unknown certificate pinning techniques.

---

# Page: Certificate Unpinning

# Certificate Unpinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/android-certificate-unpinning-fallback.js](android/android-certificate-unpinning-fallback.js)
- [android/android-certificate-unpinning.js](android/android-certificate-unpinning.js)

</details>



## Purpose and Scope

This document describes the certificate unpinning mechanisms implemented for Android in the Frida Interception and Unpinning system. Certificate unpinning is a critical component that allows the interception of encrypted traffic by disabling additional certificate validation protections (known as "certificate pinning") that mobile applications may implement beyond standard TLS. This document focuses specifically on the Android-specific unpinning implementations; for information about iOS-specific implementations, see [iOS Implementation](#5), and for general TLS hooking mechanisms, see [TLS Hooking](#3.2).

## Certificate Pinning Overview

Certificate pinning is a security technique used by mobile applications to prevent man-in-the-middle attacks by restricting which certificates are trusted, typically by hardcoding specific certificate information into the application. While this enhances security in production, it prevents legitimate traffic analysis during development and testing.

```mermaid
flowchart TD
    subgraph "Normal Certificate Validation"
        A1["App"] --> B1["TLS Connection"]
        B1 --> C1["OS Trust Store"]
        C1 --> D1["Valid Certificate?"]
        D1 -->|"Yes"| E1["Connection Established"]
        D1 -->|"No"| F1["Connection Rejected"]
    end
    
    subgraph "Certificate Pinning"
        A2["App"] --> B2["TLS Connection"]
        B2 --> C2["OS Trust Store"]
        C2 --> D2["Valid Certificate?"]
        D2 -->|"Yes"| E2["Additional Pinning Checks"]
        D2 -->|"No"| F2["Connection Rejected"]
        E2 -->|"Pass"| G2["Connection Established"]
        E2 -->|"Fail"| H2["Connection Rejected"]
    end
    
    subgraph "With Unpinning"
        A3["App"] --> B3["TLS Connection"]
        B3 --> C3["OS Trust Store + Injected Cert"]
        C3 --> D3["Valid Certificate?"]
        D3 -->|"Yes"| E3["Bypassed Pinning Checks"]
        D3 -->|"No"| F3["Connection Rejected"]
        E3 --> G3["Connection Established"]
    end
```

Sources: [android/android-certificate-unpinning.js:1-24]()

## Unpinning Architecture

The Android certificate unpinning system consists of two main components:

1. **Primary Unpinning Module**: Targets known certificate pinning implementations and hooks specific methods
2. **Fallback Unpinning Module**: Catches and patches unknown pinning mechanisms dynamically

These components work together to comprehensively disable certificate pinning in Android applications, allowing intercepted traffic to be redirected to a proxy while maintaining TLS security.

```mermaid
flowchart TB
    subgraph "Android Certificate Unpinning"
        direction TB
        config["config.js"]
        
        subgraph "Primary Unpinning"
            direction TB
            cert_trust["X509TrustManager Creation"]
            hook_libs["Library-Specific Hooks"]
            hook_libs --> |"Uses"| cert_trust
        end
        
        subgraph "Fallback Unpinning"
            direction TB
            exc_hook["TLS Exception Hooking"]
            method_detect["Dynamic Method Detection"]
            auto_patch["Automatic Patching"]
            exc_hook --> method_detect --> auto_patch
        end
        
        config --> Primary
        config --> Fallback
    end
    
    app["Android Application"] --> |"HTTPS Request"| unpinning
    unpinning["Unpinning System"] --> |"Modified Request"| proxy["Proxy"]
    proxy --> |"Forwarded Request"| server["Remote Server"]
```

Sources: [android/android-certificate-unpinning.js:37-539](), [android/android-certificate-unpinning-fallback.js:37-242]()

## Primary Unpinning Implementation

The primary unpinning module ([android-certificate-unpinning.js]()) systematically targets known certificate pinning implementations across various libraries and frameworks. It works by:

1. Creating a custom trust manager that trusts only the specified certificate
2. Hooking specific methods that implement certificate pinning
3. Replacing these methods with implementations that either do nothing, return true, or use the custom trust manager

### Trust Manager Creation

The system creates a custom X509TrustManager that trusts only the certificate provided in the configuration:

```mermaid
flowchart LR
    config["CERT_PEM from config.js"] --> certBytes["Convert to bytes"]
    certBytes --> trustedCert["Build X509Certificate"]
    trustedCert --> keyStore["Create KeyStore"]
    keyStore --> trustManagerFactory["Create TrustManagerFactory"]
    trustManagerFactory --> x509TrustManager["Get X509TrustManager"]
```

Sources: [android/android-certificate-unpinning.js:26-69]()

### Library Coverage

The primary unpinning module targets a comprehensive set of certificate pinning implementations:

| Category | Libraries/Frameworks |
|----------|----------------------|
| Native Android | HttpsURLConnection, SSLContext, Conscrypt CertPinManager, NetworkSecurityConfig |
| HTTP Clients | OkHttp (v2, v3), SquareUp OkHttp |
| Mobile Frameworks | Trustkit, Appcelerator, PhoneGap, Cordova, IBM WorkLight |
| Security Libraries | CWAC-Netsecurity, Netty, Appmattus Certificate Transparency |

Sources: [android/android-certificate-unpinning.js:81-432]()

### Hooking Mechanism

The system uses a declarative approach to define which methods to hook and how to transform them:

```mermaid
classDiagram
    class PINNING_FIXES {
        +Object methodDefinitions
    }
    
    class TargetClass {
        +String methodName
        +String[] overload
        +Function replacement
        +Function getMethod
    }
    
    class ReplacementFunction {
        +Function(targetMethod): newImplementation
    }
    
    PINNING_FIXES *-- TargetClass : contains
    TargetClass *-- ReplacementFunction : uses
```

Sources: [android/android-certificate-unpinning.js:72-80](), [android/android-certificate-unpinning.js:434-538]()

## Fallback Unpinning Mechanism

The fallback unpinning module ([android-certificate-unpinning-fallback.js]()) acts as a safety net, capturing certificate validation failures that weren't prevented by the primary module. It:

1. Hooks standard TLS exception constructors (`SSLPeerUnverifiedException` and `CertificateException`)
2. When an exception is thrown, analyzes the stack trace to identify the method responsible
3. Attempts to recognize the method pattern and dynamically patch it
4. Logs detailed information about unrecognized patterns for manual analysis

```mermaid
sequenceDiagram
    participant App as Android App
    participant Primary as Primary Unpinning
    participant TLS as TLS Connection
    participant Fallback as Fallback Unpinning
    
    App->>Primary: HTTPS Request
    Primary->>TLS: Apply known unpinning patches
    
    alt Known pinning mechanism
        TLS->>App: Connection established
    else Unknown pinning mechanism
        TLS->>Fallback: Throw TLS exception
        Fallback->>Fallback: Analyze stack trace
        Fallback->>Fallback: Identify failing method
        
        alt Recognized pattern
            Fallback->>Fallback: Apply dynamic patch
            Fallback->>App: Future connections succeed
        else Unrecognized pattern
            Fallback->>Fallback: Log detailed information
        end
    end
```

Sources: [android/android-certificate-unpinning-fallback.js:1-25](), [android/android-certificate-unpinning-fallback.js:110-220]()

### Recognized Patterns

The fallback module can automatically recognize and patch several types of certificate validation mechanisms:

1. OkHttp certificate checks
2. Appmattus OkHttp interceptors
3. X509TrustManager implementations

For each recognized pattern, it applies an appropriate patch that either bypasses the check or uses the custom trust manager.

Sources: [android/android-certificate-unpinning-fallback.js:58-108]()

## Technical Implementation Details

### Standard Hook Replacements

The system provides several standard hook replacements for different scenarios:

| Replacement | Purpose |
|-------------|---------|
| `NO_OP` | Does nothing, used for methods that should be bypassed entirely |
| `RETURN_TRUE` | Always returns true, used for validation checks |
| `CHECK_OUR_TRUST_MANAGER_ONLY` | Uses only our custom trust manager |

Sources: [android/android-certificate-unpinning.js:72-79]()

### Patching Process

The patching process follows these steps:

1. Iterate through all target classes defined in `PINNING_FIXES`
2. Check if each class exists in the application
3. For each existing class, iterate through the defined methods to patch
4. For each method, get all matching method implementations (considering overloads)
5. Apply the defined replacement to each implementation
6. In debug mode, log information about successful and failed patches

Sources: [android/android-certificate-unpinning.js:442-538]()

## Integration with Other System Components

The certificate unpinning module works in conjunction with other components of the system:

```mermaid
flowchart TB
    subgraph "Android Components"
        direction TB
        cert_unpin["Certificate Unpinning"]
        fallback["Fallback Unpinning"]
        sys_cert["System Certificate Injection"]
        proxy_override["Proxy Override"]
    end
    
    subgraph "Core Components"
        direction TB
        config["Configuration"]
        tls_hook["TLS Hooking"]
        connect_hook["Network Connection Interception"]
    end
    
    config --> cert_unpin
    config --> fallback
    
    cert_unpin --> tls_hook
    fallback --> cert_unpin
    
    sys_cert --> cert_unpin
    
    tls_hook --> connect_hook
    connect_hook --> proxy_override
```

The certificate unpinning components rely on configuration from `config.js` and work alongside system certificate injection to ensure that the proxy's certificate is trusted. For more details about system certificate injection, see [System Certificate Injection](#4.3).

Sources: [android/android-certificate-unpinning.js:1-24](), [android/android-certificate-unpinning-fallback.js:1-25]()

## Practical Considerations

### Debug Mode

When `DEBUG_MODE` is enabled in the configuration:

- The system logs detailed information about each patch being applied
- It logs each time a patched method is called during execution
- The fallback module provides verbose output about any TLS exceptions and patching attempts

This can be valuable for troubleshooting unpinning issues or understanding which pinning mechanisms an application is using.

Sources: [android/android-certificate-unpinning.js:513-518](), [android/android-certificate-unpinning-fallback.js:113-132]()

### Limitations

While the unpinning system is comprehensive, there are some limitations to be aware of:

1. The fallback module may not be able to identify all unknown pinning mechanisms
2. The first request with an unknown pinning mechanism will fail before the fallback module can patch it
3. Heavily obfuscated applications may require manual analysis and custom patches
4. Some applications may implement custom pinning mechanisms that aren't covered by the standard hooks

For particularly challenging applications, you may need to develop custom unpinning hooks or use the logs from the fallback module to guide manual reverse engineering efforts.

Sources: [android/android-certificate-unpinning-fallback.js:10-19]()

---

# Page: Fallback Certificate Unpinning

# Fallback Certificate Unpinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/android-certificate-unpinning-fallback.js](android/android-certificate-unpinning-fallback.js)

</details>



## Purpose and Scope

This document details the fallback certificate unpinning mechanism used in the Frida interception system. This component serves as a last line of defense when standard, targeted unpinning methods fail to disable certificate pinning in mobile applications. It's particularly effective for handling:

1. Unknown or custom certificate pinning implementations
2. Heavily obfuscated applications where standard methods can't be identified
3. Third-party libraries where pinning methods have been renamed or modified

For information about primary certificate unpinning techniques, see [Certificate Unpinning](#4.1).

## Overview

The fallback unpinning system uses a reactive approach rather than the proactive approach used by standard unpinning methods. Instead of attempting to identify and hook known implementations beforehand, it monitors for TLS errors that occur during certificate validation, analyzes the error context, and dynamically patches the methods that caused the failures.

```mermaid
flowchart TD
    A["Mobile App Certificate Validation"] --> B{"Standard Unpinning\nSuccessful?"}
    B -->|"Yes"| C["Traffic Flows to Proxy"]
    B -->|"No"| D["TLS Error Thrown"]
    D --> E["Fallback System\nIntercepts Error"]
    E --> F["Analyze Stack Trace"]
    F --> G["Identify Error Source"]
    G --> H["Pattern Match Error Source"]
    H --> I{"Recognized\nPattern?"}
    I -->|"Yes"| J["Apply Appropriate Patch"]
    I -->|"No"| K["Log Details for\nManual Analysis"]
    J --> L["Retry Request"]
    L --> C
```

Sources: [android/android-certificate-unpinning-fallback.js:9-19]()

## Error Interception Mechanism

The fallback system hooks into the constructors of common TLS error classes to intercept them when they're thrown. When such an error occurs, the system:

1. Captures the error details
2. Examines the stack trace to identify the source method
3. Analyzes the method signature to determine its purpose
4. Applies an appropriate patch if a known pattern is recognized

```mermaid
sequenceDiagram
    participant App as "Mobile App"
    participant Method as "Pinning Method"
    participant Error as "TLS Error Class"
    participant Fallback as "Fallback Unpinning System"
    
    App->>Method: Certificate validation
    Method->>Error: Throw SSLPeerUnverifiedException
    Error->>Fallback: Error constructor intercepted
    Fallback->>Fallback: Extract stack trace
    Fallback->>Fallback: Identify throwing method
    Fallback->>Fallback: Pattern match method
    Fallback->>Method: Apply appropriate patch
    Note over Method: Method now bypassed
    Fallback->>Error: Continue error creation
    Error->>App: Return error (first time only)
    App->>Method: Retry certificate validation
    Method->>App: Validation bypassed
```

Sources: [android/android-certificate-unpinning-fallback.js:110-220](), [android/android-certificate-unpinning-fallback.js:223-234]()

## Target Error Types

The system specifically monitors for two key types of exceptions that commonly indicate certificate pinning failures:

| Exception Class | Purpose | When Thrown |
|-----------------|---------|-------------|
| `javax.net.ssl.SSLPeerUnverifiedException` | Indicates certificate chain validation failure | When server certificate doesn't match expected certificate(s) |
| `java.security.cert.CertificateException` | Indicates invalid certificate | When certificate doesn't meet application's validation criteria |

When these exceptions are detected, the fallback system hooks their constructors to intercept and analyze the errors before they propagate back to the application.

Sources: [android/android-certificate-unpinning-fallback.js:223-234]()

## Pattern Matching System

The fallback system uses several signature-based detectors to identify different types of pinning implementations:

```mermaid
flowchart TD
    A["Error Context"] --> B{"Pattern Matching"}
    
    B --> C{"isX509TrustManager?"}
    C -->|"Yes"| D["Apply Trust\nManager Bypass"]
    
    B --> E{"isOkHttpCheckMethod?"}
    E -->|"Yes"| F["Apply OkHttp\nPinning Bypass"]
    
    B --> G{"isAppmattusOkHttpInterceptMethod?"}
    G -->|"Yes"| H["Apply Appmattus\nInterceptor Bypass"]
    
    D --> I["Fallback Patch Applied"]
    F --> I
    H --> I
    
    C -->|"No"| J["Unrecognized Pattern"]
    E -->|"No"| J
    G -->|"No"| J
    
    J --> K["Log for Manual Analysis"]
```

Sources: [android/android-certificate-unpinning-fallback.js:42-108](), [android/android-certificate-unpinning-fallback.js:143-212]()

### X509TrustManager Detection

Identifies methods that implement the standard X509TrustManager interface, focusing on the `checkServerTrusted` method. It recognizes both the base and extended implementations based on their argument signatures.

```
Base method: checkServerTrusted(X509Certificate[], String)
Extended method: checkServerTrusted(X509Certificate[], String, String)
```

Sources: [android/android-certificate-unpinning-fallback.js:42-56](), [android/android-certificate-unpinning-fallback.js:161-205]()

### OkHttp Certificate Pinning Detection

Recognizes OkHttp's certificate pinning implementation based on the characteristic error message it generates: "Certificate pinning failure!" followed by the peer certificate chain details.

Sources: [android/android-certificate-unpinning-fallback.js:58-61](), [android/android-certificate-unpinning-fallback.js:143-149]()

### Appmattus Certificate Transparency Detection

Identifies the Appmattus certificate transparency interceptor based on its error message ("Certificate transparency failed") and by analyzing its method signature and parameter types to confirm it's an OkHttp interceptor.

Sources: [android/android-certificate-unpinning-fallback.js:63-108](), [android/android-certificate-unpinning-fallback.js:149-161]()

## Patching Strategies

The fallback system employs different patching strategies depending on the type of pinning implementation detected:

### X509TrustManager Implementations

For standard X509TrustManager implementations, the system:

1. For base methods: Delegates certificate validation to the default custom trust manager (which accepts the proxy certificate)
2. For extended methods: Ignores the hostname parameter and returns the certificate chain as valid if it passes the custom trust manager

Sources: [android/android-certificate-unpinning-fallback.js:171-198]()

### OkHttp Certificate Pinner

For OkHttp's certificate pinning implementation, the system replaces the method with an empty implementation that simply returns without validation, effectively disabling pinning.

Sources: [android/android-certificate-unpinning-fallback.js:145-148]()

### Appmattus Certificate Transparency

For Appmattus certificate transparency interceptors, the system:

1. Identifies the necessary chain and request handling methods
2. Replaces the interceptor with an implementation that passes the request through without certificate transparency validation

Sources: [android/android-certificate-unpinning-fallback.js:154-159]()

## Implementation Details

The fallback system uses Java reflection through Frida to examine class structures and method signatures. Key utility functions include:

| Function | Purpose |
|----------|---------|
| `getFields` | Extracts fields from a Java class via reflection |
| `getMethods` | Extracts methods from a Java class via reflection |
| `getFridaValues` | Converts Java reflection results to Frida-friendly name/value pairs |
| `matchOkHttpChain` | Analyzes OkHttp chain objects to locate request and proceed methods |
| `buildUnhandledErrorPatcher` | Creates error interceptors that analyze and patch throwing methods |

Sources: [android/android-certificate-unpinning-fallback.js:27-35](), [android/android-certificate-unpinning-fallback.js:81-108](), [android/android-certificate-unpinning-fallback.js:110-220]()

```mermaid
classDiagram
    class "SSLPeerUnverifiedException" {
        +$init()
    }
    
    class "CertificateException" {
        +$init()
    }
    
    class "ErrorPatcher" {
        +analyzeStackTrace()
        +identifyMethod()
        +patternMatch()
        +applyPatch()
    }
    
    class "X509TrustManager" {
        +checkServerTrusted()
    }
    
    class "OkHttpCertificatePinner" {
        +check()
    }
    
    class "AppmattusInterceptor" {
        +intercept()
    }
    
    "SSLPeerUnverifiedException" --> "ErrorPatcher" : hooked by
    "CertificateException" --> "ErrorPatcher" : hooked by
    "ErrorPatcher" --> "X509TrustManager" : may patch
    "ErrorPatcher" --> "OkHttpCertificatePinner" : may patch
    "ErrorPatcher" --> "AppmattusInterceptor" : may patch
```

Sources: [android/android-certificate-unpinning-fallback.js:110-234]()

## Limitations and Considerations

The fallback certificate unpinning system has several important limitations:

1. **First-request failure**: Since the system only detects pinning after an error has occurred, the first connection attempt will always fail. Subsequent attempts may succeed after the patch is applied.

2. **Limited coverage**: The system only recognizes specific patterns. New or highly customized pinning implementations might not be detected.

3. **Potential for false positives**: Aggressively patching methods based on error signatures could potentially modify methods that aren't actually related to certificate pinning.

4. **Debugging aid**: When automatic patching fails, the system logs detailed information about the failing method, providing valuable data for manual reverse engineering and patching.

Sources: [android/android-certificate-unpinning-fallback.js:17-19](), [android/android-certificate-unpinning-fallback.js:205-211]()

## Integration with Other Components

The fallback unpinning system works alongside the primary certificate unpinning mechanisms to provide comprehensive coverage. While the primary mechanisms target known implementations proactively, the fallback system catches and handles unexpected or obfuscated implementations reactively.

```mermaid
flowchart LR
    A["Mobile App"] --> B["Primary Certificate\nUnpinning"]
    B --> C{"Certificate\nValidation"}
    C -->|"Success"| D["Proxy\nInterception"]
    C -->|"Failure"| E["Fallback Certificate\nUnpinning"]
    E --> F{"Pattern\nRecognized?"}
    F -->|"Yes"| G["Apply Patch"]
    G --> H["Retry Request"]
    H --> D
    F -->|"No"| I["Connection\nFailure"]
```

Sources: [android/android-certificate-unpinning-fallback.js:3-19]()

## Conclusion

The fallback certificate unpinning system provides a robust last line of defense against certificate pinning implementations that evade standard unpinning methods. By monitoring for characteristic TLS errors and dynamically patching the methods that throw them, it can handle unknown and obfuscated pinning techniques, greatly improving the overall effectiveness of the interception and unpinning system.

While it isn't guaranteed to work in all cases, it provides valuable diagnostic information even when automatic patching fails, making it an essential component of the Android interception and unpinning toolkit.

---

# Page: System Certificate Injection

# System Certificate Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/android-system-certificate-injection.js](android/android-system-certificate-injection.js)

</details>



## Purpose and Scope

This document explains the Android System Certificate Injection component, which enables interception of HTTPS traffic by injecting a custom certificate authority (CA) into Android's system trust store. This ensures that encrypted connections to proxied services can be successfully established without certificate validation errors.

This module specifically targets the internal workings of Conscrypt (Android's standard TLS implementation) to make the system inherently trust the interception certificate. For information about bypassing certificate pinning mechanisms that exist on top of system trust, see [Certificate Unpinning](#4.1) and [Fallback Certificate Unpinning](#4.2).

## Technical Overview

The System Certificate Injection module works by manipulating Android's trusted certificate cache at runtime. It uses Frida to hook into Conscrypt's `TrustedCertificateIndex` class, which serves as the internal cache for trusted certificates. By injecting the interception certificate directly into this index during initialization, all TLS connections that rely on the system's trust validation will accept the interception certificate.

### Certificate Injection Workflow

```mermaid
flowchart TD
    subgraph "Certificate Injection Process"
        A["config.js (CERT_PEM)"] --> B["Parse Certificate"]
        B --> C["Hook TrustedCertificateIndex"]
        C --> D["Override $init method"]
        C --> E["Override reset method"]
        D --> F["Auto-inject certificate on initialization"]
        E --> G["Re-inject certificate after reset"]
    end

    subgraph "Effect on TLS Connections"
        H["Android App"] --> I["TLS Connection"]
        I --> J["TrustManagerImpl"]
        J --> K["TrustedCertificateIndex"]
        K --> L{{"Is certificate trusted?"}}
        L -->|"Without injection: No"| M["Connection Failure"]
        L -->|"With injection: Yes"| N["Connection Success"]
        K -.->|"Certificate pre-cached"| O["Our certificate"]
    end
```

Sources: [android/android-system-certificate-injection.js:22-88]()

### Integration in Certificate Validation Architecture

```mermaid
flowchart LR
    A["Android App"] --> B["HTTPS Request"]
    
    subgraph "Certificate Validation"
        C["X509TrustManager"] --> D["TrustManagerImpl"]
        D --> E["TrustedCertificateIndex"]
        E --> F["Certificate Verification"]
    end
    
    B --> C
    
    subgraph "Our Injection Point"
        G["android-system-certificate-injection.js"] --> H["Hook TrustedCertificateIndex.$init"]
        G --> I["Hook TrustedCertificateIndex.reset"]
        H --> J["index(our_cert)"]
        I --> J
    end
    
    J -.->|"Pre-populates"| E
    F -->|"Result: Certificate Trusted"| K["Successful Connection"]
```

Sources: [android/android-system-certificate-injection.js:39-78]()

## Implementation Details

### Certificate Parsing

The module first creates a JVM representation of the supplied certificate:

1. The certificate is provided as a PEM-encoded string via the `CERT_PEM` configuration parameter
2. The PEM is converted to bytes and parsed using Java's `CertificateFactory`
3. This produces an X.509 certificate object that can be used within the Java security APIs

Sources: [android/android-system-certificate-injection.js:22-37]()

### TrustedCertificateIndex Hooking

The module hooks into three potential implementations of the `TrustedCertificateIndex` class:

| Class Path | Purpose |
|------------|---------|
| `com.android.org.conscrypt.TrustedCertificateIndex` | Primary implementation in modern Android versions |
| `org.conscrypt.TrustedCertificateIndex` | Alternative implementation (possibly used in some variants) |
| `org.apache.harmony.xnet.provider.jsse.TrustedCertificateIndex` | Legacy implementation from Apache Harmony version |

For each implementation, two methods are hooked:

1. **Constructor (`$init`)**: Modified to immediately add our certificate to the index during initialization
2. **`reset` method**: Modified to re-add our certificate after any reset operation

Sources: [android/android-system-certificate-injection.js:43-80]()

### Hook Implementation

The hooks use Frida's method overriding capabilities to insert the certificate into the trust index:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Index as "TrustedCertificateIndex"
    participant Hook as "Frida Hook"
    
    App->>+Index: Create new instance ($init)
    Index->>+Hook: Intercepted by hook
    Hook->>Hook: Call original $init
    Hook->>Index: index(our_certificate)
    Hook->>-App: Return initialized index
    
    App->>+Index: reset()
    Index->>+Hook: Intercepted by hook
    Hook->>Hook: Call original reset()
    Hook->>Index: index(our_certificate)
    Hook->>-App: Return reset result
```

Sources: [android/android-system-certificate-injection.js:63-78]()

## Integration with the Interception System

The System Certificate Injection module is a key component in the certificate trust chain modification strategy. It works alongside other components to ensure complete interception capability:

```mermaid
flowchart TD
    subgraph "Certificate Trust Chain Modification"
        A["TLS Hooking<br>(native-tls-hook.js)"] --> B["Low-level SSL/TLS library hooks"]
        C["System Certificate Injection<br>(android-system-certificate-injection.js)"] --> D["System-level certificate trust"]
        E["Certificate Unpinning<br>(android-certificate-unpinning.js)"] --> F["Application-specific pinning bypass"]
    end
    
    G["Network Traffic"] --> H["TLS Handshake"]
    H --> I{"Certificate Verification"}
    I --> J["Certificate Accepted"]
    J --> K["Traffic Intercepted"]
    
    B -.->|"Affects"| I
    D -.->|"Affects"| I
    F -.->|"Affects"| I
```

Sources: [android/android-system-certificate-injection.js:6-14]()

### Technical Benefits

1. **Broad Compatibility**: Works with standard Android APIs for HTTPS and TLS connections
2. **Minimal Footprint**: Targets the cache mechanism rather than replacing entire trust managers
3. **Efficiency**: Certificate is pre-validated and cached, avoiding repeated validation checks
4. **Persistence**: Maintains trust even when the index is reset

## Limitations

This approach specifically targets Android's Conscrypt implementation. While it effectively adds the certificate to the system's trusted certificate store for most applications, it has some limitations:

1. Does not handle standalone certificate pinning implementations that perform additional validation
2. Works specifically on Android 7 and above (on earlier versions, other mechanisms would be required)
3. Only addresses the system's certificate validation, not network-level SSL/TLS interception

For complete interception of HTTPS traffic, this module should be used in conjunction with [Certificate Unpinning](#4.1) to handle application-specific certificate validation implementations.

Sources: [android/android-system-certificate-injection.js:11-14]()

---

# Page: Proxy Override

# Proxy Override

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/android-proxy-override.js](android/android-proxy-override.js)

</details>



## Purpose and Scope

The Android Proxy Override system ensures that all HTTP and HTTPS traffic from Android applications is redirected through a specified proxy server for inspection, even when applications attempt to bypass system proxy settings. This component focuses on manipulating proxy configuration at multiple levels within the Android environment to maximize the chance of successful traffic interception.

For information about lower-level network connection interception that bypasses proxy settings entirely, see [Network Connection Interception](#3.3). For information about certificate unpinning which enables inspection of HTTPS traffic, see [Certificate Unpinning](#4.1).

Sources: [android/android-proxy-override.js:1-20]()

## System Overview

The Proxy Override component employs multiple complementary mechanisms to ensure comprehensive proxy enforcement:

```mermaid
flowchart TD
    subgraph "Android App"
        direction TB
        A["Network Request"]
        
        subgraph "Network Stack"
            direction TB
            B["java.net.ProxySelector"]
            C["System Properties"]
            D["ConnectivityManager"]
        end
        
        A --> B
        A --> C
        A --> D
    end
    
    E["Proxy Override Script"]
    F["HTTP Proxy\n(PROXY_HOST:PROXY_PORT)"]
    
    E -->|"Override"| B
    E -->|"Override"| C
    E -->|"Override"| D
    
    B --> F
    C --> F
    D --> F
    
    F -->|"Forward"| G["Internet"]
```

The system intercepts proxy configuration at three distinct levels to ensure maximum coverage:

1. System properties used by Java networking code
2. Android ConnectivityManager proxy settings
3. All implementations of ProxySelector

Sources: [android/android-proxy-override.js:22-97]()

## Implementation Details

### System Property Configuration

The script sets JVM system properties to define global proxy settings for both HTTP and HTTPS traffic:

```mermaid
flowchart LR
    A["System.setProperty()"] -->|"http.proxyHost"| B["PROXY_HOST"]
    A -->|"http.proxyPort"| C["PROXY_PORT"]
    A -->|"https.proxyHost"| B
    A -->|"https.proxyPort"| C
    D["System.clearProperty()"] -->|"http.nonProxyHosts"| E["(removed)"]
    D -->|"https.nonProxyHosts"| E
```

These properties serve as the default proxy configuration for Java's networking stack and are particularly important for WebView configurations.

Sources: [android/android-proxy-override.js:23-31]()

### Preventing Property Resets

Android internals may attempt to reset proxy properties to match device configuration. The script prevents this by intercepting and controlling access to these properties:

```mermaid
flowchart TD
    A["controlledSystemProperties"] -->|"contains"| B["proxy-related\nsystem properties"]
    C["System.clearProperty()"] --> D{"Property\nin controlled\nlist?"}
    E["System.setProperty()"] --> D
    D -->|"Yes"| F["Block operation\nreturn current value"]
    D -->|"No"| G["Allow operation\nto proceed"]
```

The implementation overrides the `clearProperty` and `setProperty` methods of the `java.lang.System` class to maintain control over the proxy configuration.

Sources: [android/android-proxy-override.js:33-56]()

### ConnectivityManager Proxy Configuration

The script directly configures the Android application's proxy settings through the ConnectivityManager:

```mermaid
flowchart LR
    A["ConnectivityManager.getDefaultProxy()"] -->|"override"| B["Return custom ProxyInfo"]
    B -->|"creates"| C["ProxyInfo(PROXY_HOST, PROXY_PORT, '')"]
```

This ensures that any component querying the system for proxy information will receive the configured proxy.

Sources: [android/android-proxy-override.js:58-64]()

### Overriding ProxySelectors

The most comprehensive approach involves overriding all implementations of the `java.net.ProxySelector` class to ensure they return the configured proxy regardless of their original logic:

```mermaid
flowchart TD
    A["Enumerate all methods matching\n'*!select(java.net.URI): java.util.List'"] --> B["Filter for classes implementing\njava.net.ProxySelector"]
    B --> C["For each ProxySelector implementation"]
    C --> D["Override select() method"]
    D --> E["Return singleton list\ncontaining target proxy"]
    
    F["Target Proxy"] -->|"created with"| G["java.net.Proxy(ProxyType.HTTP,\nInetSocketAddress(PROXY_HOST, PROXY_PORT))"]
    E -->|"uses"| F
```

This approach uses Java reflection to find all implementations of `ProxySelector` and forces them to return a fixed proxy configuration, ensuring even custom proxy selection logic is bypassed.

Sources: [android/android-proxy-override.js:66-96]()

## Integration with Other Components

The Android Proxy Override works in conjunction with other components in the system:

```mermaid
flowchart TD
    A["config.js"] -->|"Provides"| B["PROXY_HOST\nPROXY_PORT\nDEBUG_MODE"]
    
    B --> C["Android Proxy Override"]
    
    C -->|"Complements"| D["Native Connect Hook"]
    C -->|"Enables"| E["Certificate Unpinning"]
    
    subgraph "Network Traffic Flow"
        F["App Network Request"] --> G["Proxy-Aware Requests"]
        F --> H["Direct Socket Connections"]
        G -->|"Captured by"| C
        H -->|"Captured by"| D
        C --> I["HTTP Proxy"]
        D --> I
    end
```

While the Proxy Override handles standard proxy-aware traffic, the native connect hook ([Network Connection Interception](#3.3)) captures traffic from applications that bypass proxy settings entirely, such as those built with Flutter or using custom networking stacks.

Sources: [android/android-proxy-override.js:10-14]()

## Technical Details

The implementation employs several key Java classes:

| Class | Role |
|-------|------|
| `java.lang.System` | Provides access to system properties |
| `android.net.ConnectivityManager` | Manages network connections and proxy settings |
| `android.net.ProxyInfo` | Stores proxy configuration details |
| `java.net.ProxySelector` | Base class for proxy selection mechanisms |
| `java.net.Proxy` | Represents a proxy connection |
| `java.net.InetSocketAddress` | Represents an IP socket address (IP address + port) |
| `java.util.Collections` | Provides utility methods for collections |

The script identifies all classes implementing `ProxySelector` by using Frida's `enumerateMethods` API to find method signatures matching the ProxySelector pattern and then verifies implementation inheritance using Java's type system.

Sources: [android/android-proxy-override.js:58-93]()

## Limitations

The Android Proxy Override has some limitations:

1. Applications using custom networking stacks that bypass the Java networking API may not respect these proxy settings
2. Native code network connections aren't affected by these overrides
3. Some applications may detect proxy usage and refuse to function

These limitations are addressed by the complementary [Network Connection Interception](#3.3) component, which intercepts connections at a lower level.

Sources: [android/android-proxy-override.js:10-14]()

## Summary

The Android Proxy Override provides a robust, multi-layered approach to ensuring Android applications route their traffic through a specified proxy. By simultaneously targeting system properties, the ConnectivityManager, and all ProxySelector implementations, it maximizes the chance of successful interception even when applications attempt to use custom proxy configurations.

---

# Page: iOS Implementation

# iOS Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ios/ios-connect-hook.js](ios/ios-connect-hook.js)

</details>



This document covers the iOS-specific components of the Frida interception and unpinning system. It explains how the system redirects iOS network traffic to a proxy and bypasses certificate pinning for inspection of encrypted traffic on iOS devices. The iOS implementation requires fewer components than the Android equivalent, as iOS has a more centralized networking architecture.

## iOS Interception Architecture

The iOS implementation uses a combination of platform-specific and cross-platform hooks to achieve comprehensive traffic interception:

```mermaid
flowchart TD
    subgraph "Configuration"
        config["config.js"]
    end

    subgraph "Cross-Platform Components"
        nativeTLS["native-tls-hook.js"]
        nativeConnect["native-connect-hook.js"]
    end

    subgraph "iOS-Specific Components"
        iosConnect["ios-connect-hook.js"]
    end

    app["iOS Application"] --> iosConnect
    app --> nativeTLS
    app --> nativeConnect
    
    config --> nativeTLS
    config --> nativeConnect
    config --> iosConnect
    
    iosConnect --> proxy["Proxy Server"]
    nativeConnect --> proxy
    
    proxy --> internet["Internet"]
```

**iOS Interception Architecture Diagram**

Sources: [README.md:46-67]()

## Key Components

The iOS implementation consists of three main components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `ios-connect-hook.js` | iOS-specific network traffic redirection | Hooks the Network Framework's `nw_connection_create` function |
| `native-connect-hook.js` | Cross-platform socket redirection | Hooks libc socket functions |
| `native-tls-hook.js` | Certificate validation bypass | Hooks BoringSSL APIs used by iOS |

Sources: [README.md:96-110](), [ios/ios-connect-hook.js:1-40]()

## Network Framework Interception

A crucial aspect of the iOS implementation is the interception of connections made through Apple's Network Framework:

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant NF as "Network Framework"
    participant Hook as "ios-connect-hook.js"
    participant Proxy as "Proxy Server"
    participant Target as "Target Server"
    
    App->>NF: nw_connection_create(endpoint, params)
    NF->>Hook: Intercept nw_connection_create
    Hook->>Hook: Replace endpoint with proxy address
    Hook->>NF: Modified nw_connection_create call
    NF->>Proxy: Connect to proxy instead of target
    Proxy->>Target: Forward connection to actual target
```

**Network Framework Interception Flow**

The iOS implementation hooks the `nw_connection_create` function from libnetwork.dylib. This is a critical iOS networking API introduced in iOS 12+ that applications use to establish network connections. When an application calls this function:

1. The hook intercepts the call
2. It creates a new endpoint pointing to the configured proxy using `nw_endpoint_create_host`
3. It substitutes this new endpoint for the original destination
4. The connection is established to the proxy instead of the original destination

This approach ensures that all network traffic initiated through Network Framework is redirected to the proxy, even for applications that intentionally ignore system proxy settings (such as Flutter apps).

Sources: [ios/ios-connect-hook.js:21-40]()

## BoringSSL Bypassing

iOS uses BoringSSL for TLS certificate validation. The `native-tls-hook.js` component hooks into this validation process:

```mermaid
flowchart TD
    subgraph "Certificate Validation Process"
        verify["SSL_CTX_verify_callback"]
        callback["Custom Certificate Validator"]
    end
    
    subgraph "SSL Connection"
        clientHello["Client Hello"]
        serverCert["Server Certificate"]
    end
    
    subgraph "Hook Mechanism"
        boringHook["native-tls-hook.js"]
        certConfig["CERT_PEM from config.js"]
    end
    
    clientHello --> serverCert
    serverCert --> verify
    verify --> callback
    
    boringHook --> verify
    certConfig --> boringHook
    
    callback -->|"Normal Cert"| normalPath["Standard Validation"]
    callback -->|"Proxy Cert"| bypassPath["Trust Certificate"]
```

**BoringSSL Certificate Validation Bypass**

The `native-tls-hook.js` component modifies the certificate validation process to trust the configured proxy CA certificate. This is particularly effective on iOS since most applications rely on the system's BoringSSL implementation for HTTPS connections.

Sources: [README.md:104-110]()

## System Architecture and Data Flow

The complete iOS interception system works through multiple layers:

```mermaid
flowchart TD
    subgraph "iOS App Process"
        app["iOS Application"]
        
        subgraph "Network APIs"
            nwFramework["Network Framework\nnw_connection_create()"]
            socketsAPI["BSD Sockets API\nconnect()"]
        end
        
        subgraph "Frida Hooks"
            iosConnectHook["ios-connect-hook.js\nHooks nw_connection_create()"]
            nativeConnectHook["native-connect-hook.js\nHooks connect()"]
            nativeTLSHook["native-tls-hook.js\nHooks SSL_CTX_verify_callback()"]
        end
    end
    
    subgraph "Network Path"
        proxy["HTTP(S) Proxy"]
        target["Target Server"]
    end
    
    app -->|"High-level APIs"| nwFramework
    app -->|"Low-level APIs"| socketsAPI
    
    nwFramework --> iosConnectHook
    socketsAPI --> nativeConnectHook
    
    iosConnectHook -->|"Redirected connection"| proxy
    nativeConnectHook -->|"Redirected connection"| proxy
    
    app -->|"TLS Handshake"| nativeTLSHook
    nativeTLSHook -->|"Modified validation"| proxy
    
    proxy --> target
```

**iOS Interception System Architecture**

When an iOS application attempts to establish a network connection:

1. If it uses the Network Framework, `ios-connect-hook.js` redirects the connection to the proxy
2. If it uses lower-level socket APIs, `native-connect-hook.js` handles the redirection
3. When the TLS handshake occurs, `native-tls-hook.js` ensures the proxy's certificate is trusted

This multi-layered approach ensures comprehensive coverage of all network traffic, regardless of which APIs the application uses.

Sources: [README.md:46-67](), [ios/ios-connect-hook.js:1-40]()

## Usage and Configuration

The iOS implementation requires:

1. A jailbroken iOS device with Frida installed
2. Configuration in `config.js` with:
   - `CERT_PEM`: The proxy's CA certificate in PEM format
   - `PROXY_HOST`: The proxy server's address
   - `PROXY_PORT`: The proxy server's port

To intercept traffic from an iOS application:

```bash
frida -U \
    -l ./config.js \
    -l ./ios/ios-connect-hook.js \
    -l ./native-tls-hook.js \
    -l ./native-connect-hook.js \
    -f $APP_ID
```

Where `$APP_ID` is the bundle identifier of the target application.

Sources: [README.md:46-67]()

## Comparison with Android Implementation

The iOS implementation is more streamlined than its Android counterpart:

| Feature | iOS | Android |
|---------|-----|---------|
| Network Redirection | Network Framework hook + libc hook | Proxy settings override + libc hook |
| Certificate Trust | BoringSSL hook | System certificate injection + multiple unpinning techniques |
| Certificate Unpinning | Handled via BoringSSL hook | Dedicated unpinning modules with fallback mechanisms |
| Complexity | Lower (3 components) | Higher (6+ components) |

This difference in complexity stems from iOS's more centralized approach to networking and certificate validation, compared to Android's more diverse ecosystem of networking libraries and certificate pinning techniques.

Sources: [README.md:16-67]()

## Limitations

The iOS implementation has some limitations:

1. It requires a jailbroken device (unlike some Android interception techniques)
2. It does not include the adaptive fallback mechanisms present in the Android implementation
3. It may require manual certificate installation for some applications with highly customized certificate validation

These limitations are generally mitigated by iOS's more centralized networking architecture, which makes comprehensive interception possible with fewer components.

Sources: [README.md:46-67]()

---

# Page: iOS Connection Hooking

# iOS Connection Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios/ios-connect-hook.js](ios/ios-connect-hook.js)

</details>



## Purpose and Scope

This page details the implementation of iOS-specific network connection interception, which redirects TCP connections to a configured proxy server at the Network Framework level. This component ensures that all network traffic from iOS applications is captured and redirected to the proxy, even for applications that ignore system proxy settings or deliberately bypass proxy configuration (like Flutter apps). For information about cross-platform network connection interception, see [Network Connection Interception](#3.3).

Sources: [ios/ios-connect-hook.js:1-19]()

## Technical Overview

iOS applications use Apple's Network Framework for network connectivity. The `ios-connect-hook.js` script hooks into this framework at a low level to intercept all outgoing connection attempts before they reach their intended destination.

Unlike Android, which has multiple methods for connection interception, iOS connection hooking focuses on a single critical function: `nw_connection_create`, which is responsible for creating network connections in iOS 12 and later. By intercepting this function, we can modify the destination endpoint of any network connection before it is established.

Sources: [ios/ios-connect-hook.js:21-23]()

## Implementation Architecture

The implementation works by hooking the `nw_connection_create` function from the `libnetwork.dylib` library. When an application attempts to create a network connection, the hook intercepts the call and replaces the intended destination endpoint with the configured proxy server.

```mermaid
flowchart TD
    subgraph "iOS Application"
        A["App Network Request"]
    end
    
    subgraph "Network Framework"
        B["nw_connection_create()"]
        C["Original Endpoint"]
        D["Replaced Endpoint"]
    end
    
    subgraph "Frida Hook"
        E["ios-connect-hook.js"]
        F["Interceptor.attach()"]
        G["nw_endpoint_create_host()"]
    end
    
    subgraph "Configuration"
        H["PROXY_HOST"]
        I["PROXY_PORT"]
    end
    
    A --> B
    B --> C
    E --> F
    F --> B
    F -.replaces endpoint.-> C
    G --> D
    H --> G
    I --> G
    D --> B
```

Sources: [ios/ios-connect-hook.js:22-30](), [ios/ios-connect-hook.js:35-40]()

## Code Implementation Details

The implementation consists of three main components:

1. **Locating the target functions**: The script finds the `nw_connection_create` function to hook and the `nw_endpoint_create_host` function to create a new endpoint.

2. **Preparing the proxy configuration**: The script allocates memory for the proxy host and port strings provided in the configuration.

3. **Attaching the interceptor**: An interceptor is attached to the `nw_connection_create` function that replaces the endpoint parameter with a new endpoint pointing to the proxy.

```mermaid
sequenceDiagram
    participant App as iOS Application
    participant NF as Network Framework
    participant Frida as Frida Hook
    participant Proxy as HTTP Proxy
    participant Remote as Remote Server
    
    App->>+NF: Call nw_connection_create(endpoint, parameters)
    NF->>+Frida: Intercept call
    Frida->>Frida: Create new endpoint with PROXY_HOST and PROXY_PORT
    Frida->>-NF: Replace endpoint parameter
    NF->>+Proxy: Establish connection to proxy
    Proxy->>+Remote: Forward traffic to original destination
    Remote->>-Proxy: Response
    Proxy->>-NF: Forward response
    NF->>-App: Return connection/data
```

Sources: [ios/ios-connect-hook.js:31-40]()

## Function Details

### nw_connection_create

This is the primary Network Framework function that creates network connections in iOS. The hook targets this function to intercept all connection attempts.

```
nw_connection_create(endpoint, parameters) → nw_connection_t
```

- **endpoint**: The original destination endpoint (hostname/IP and port)
- **parameters**: Connection parameters

### nw_endpoint_create_host

This function is used to create a new endpoint with the proxy's host and port, which will replace the original endpoint.

```
nw_endpoint_create_host(hostname, port) → nw_endpoint_t
```

- **hostname**: The proxy hostname (PROXY_HOST)
- **port**: The proxy port (PROXY_PORT)

Sources: [ios/ios-connect-hook.js:26-30]()

## Integration with Other Components

iOS Connection Hooking is just one part of the overall traffic interception system. While it successfully redirects connections to the proxy, it does not handle certificate trust issues. For this reason, it's typically used in conjunction with:

1. **TLS Hooking**: To bypass certificate validation and allow the proxy's certificates to be trusted
2. **Regular Proxy Configuration**: As a fallback and for applications that properly respect proxy settings

The following table summarizes how iOS Connection Hooking complements other interception mechanisms:

| Feature | iOS Connection Hooking | Regular Proxy Configuration | TLS Hooking |
|---------|------------------------|----------------------------|-------------|
| Redirects traffic | ✓ | ✓ | ✗ |
| Works with proxy-ignoring apps | ✓ | ✗ | ✗ |
| Handles certificate trust | ✗ | ✗ | ✓ |
| App awareness of proxy | ✗ | ✓ | ✗ |

Sources: [ios/ios-connect-hook.js:10-14]()

## Limitations and Considerations

1. **Certificate Trust**: This hook only redirects connections; it doesn't help with making applications trust the proxy's certificates.
2. **Application Behavior**: Since applications are unaware they're connecting to a proxy, they might behave differently than if they were configured to use a proxy intentionally.
3. **iOS Version**: This implementation is designed for iOS 12 and later, which introduced the Network Framework API being hooked.

Sources: [ios/ios-connect-hook.js:10-14]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utilities/test-ip-connectivity.js](utilities/test-ip-connectivity.js)

</details>



This page documents the utility scripts included in the Frida Interception and Unpinning repository. These utilities provide supplementary functionality to assist with the setup and operation of the main interception and unpinning features. The utilities are designed to help users diagnose issues and streamline the configuration process when working with mobile applications.

Currently, the repository includes one primary utility: the IP Connectivity Testing script. This section will explain its purpose, functionality, and usage.

## IP Connectivity Testing Utility

The IP Connectivity Testing utility provides a way to determine which IP addresses can successfully connect to your proxy server from the target mobile device. This is particularly useful in scenarios where you have multiple potential IP addresses for your proxy server and need to determine which one works best with the target device.

### Purpose and Use Cases

This utility is designed to address a common challenge in mobile traffic interception: identifying the correct IP address to use for the proxy configuration. Since mobile devices might be on different networks or have varying routing configurations, the optimal IP address to reach your proxy server isn't always obvious.

Primary use cases include:
- Initial setup and configuration
- Automated testing environments
- Troubleshooting connectivity issues
- Cross-network testing scenarios

The utility is typically run before the main interception scripts to ensure proper connectivity configuration.

Sources: [utilities/test-ip-connectivity.js:1-11]()

### How It Works

The utility attempts to establish socket connections to each specified IP address on the target port. It works through a simple process:

```mermaid
flowchart TD
    A["Configuration
    (IP_ADDRESSES_TO_TEST & TARGET_PORT)"] --> B["Validate Config"]
    B --> C["Test Each IP Address in Parallel"]
    C --> D{"Connection
    Successful?"}
    D -->|"Yes"| E["Send 'connected' Message
    with Working IP Address"]
    D -->|"No"| F["Continue Testing Other IPs"]
    F --> G{"All Tests
    Complete?"}
    G -->|"Yes (No Success)"| H["Send 'connection-failed' Message"]
    G -->|"No"| C
```

The script returns the first successful IP address it finds, or a failure message if none of the specified addresses work.

Sources: [utilities/test-ip-connectivity.js:27-68]()

### Implementation Details

The implementation uses Frida's Socket API to test connectivity asynchronously. Key components include:

1. **Configuration Variables**:
   - `IP_ADDRESSES_TO_TEST`: An array of IP addresses to check
   - `TARGET_PORT`: The port to attempt connections on

2. **Test Function**:
   The `testAddress` function attempts to establish a socket connection and returns a boolean indicating success or failure.

3. **Parallel Testing**:
   The script tests all IP addresses in parallel, using async/await for each test.

4. **Result Handling**:
   - When a successful connection is found, a message is sent with the IP address and port
   - If all tests fail, a 'connection-failed' message is sent

```mermaid
sequenceDiagram
    participant User as "User/Controller Script"
    participant Utility as "IP Connectivity Test Utility"
    participant Socket as "Frida Socket API"
    participant Device as "Target Device Network"
    
    User->>Utility: Configure IP addresses and port
    Utility->>Utility: Validate configuration
    loop For each IP address
        Utility->>Socket: "Socket.connect({ host: ip, port })"
        Socket->>Device: Attempt connection
        Device-->>Socket: Connection result
        Socket-->>Utility: Success/failure
        
        alt Connection successful
            Utility->>User: "send({ type: 'connected', ip, port })"
            Note over Utility,User: First successful IP is reported
        else All connections failed
            Utility->>User: "send({ type: 'connection-failed' })"
        end
    end
```

Sources: [utilities/test-ip-connectivity.js:35-43](), [utilities/test-ip-connectivity.js:45-68]()

### Usage Example

To use the IP Connectivity Testing utility:

1. Modify the script to specify the IP addresses you want to test:
   ```javascript
   const IP_ADDRESSES_TO_TEST = [
       "192.168.1.100",
       "10.0.0.5",
       "172.16.0.10"
   ];
   ```

2. Set the target port to test against:
   ```javascript
   const TARGET_PORT = 8080;
   ```

3. Load and run the script with Frida before injecting your main interception scripts
4. Wait for the 'connected' message with the working IP, or 'connection-failed' if none work
5. Use the successful IP address in your main configuration

This script is particularly useful as part of a bootstrapping process where you need to determine the correct configuration parameters before injecting your main interception code.

Sources: [utilities/test-ip-connectivity.js:13-18]()

## Integration with Main System

The IP Connectivity Testing utility is designed to be used as a precursor to the main interception process. It helps establish the correct network configuration before attempting traffic interception.

```mermaid
flowchart LR
    A["Run IP Connectivity Test"] --> B{"Found
    Working IP?"}
    B -->|"Yes"| C["Configure Main System
    with Working IP"]
    B -->|"No"| D["Troubleshoot Network
    Configuration"]
    C --> E["Initialize Core Components"]
    E --> F["Start Traffic Interception"]
    
    subgraph "Pre-Setup Phase"
        A
        B
        D
    end
    
    subgraph "Main System"
        C
        E
        F
    end
```

After identifying a working IP address, you would use it to configure the proxy settings in the main configuration system ([Configuration System](#3.1)) before proceeding with the interception and unpinning operations.

Sources: [utilities/test-ip-connectivity.js:1-11]()

---

# Page: IP Connectivity Testing

# IP Connectivity Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utilities/test-ip-connectivity.js](utilities/test-ip-connectivity.js)

</details>



## Introduction

The IP Connectivity Testing utility is a specialized Frida script designed to determine which IP addresses are accessible from a target mobile device. This document explains how the utility works, its configuration, and its role in the setup process for the mobile traffic interception system.

The connectivity testing script functions as a pre-setup tool that helps identify the correct IP address to use for your proxy server connection, ensuring that the device can communicate with your interception proxy before attempting to redirect actual application traffic.

## Purpose and Use Cases

The primary purpose of this utility is to solve a common problem in mobile traffic interception: determining which IP address should be used to reach the proxy server from the target device. This is particularly useful in scenarios such as:

- Testing across different networks where IP addresses might change
- Configuring automated test environments where network topology is unknown
- Working with devices that have multiple network interfaces
- Troubleshooting connection issues in the main interception system

This script can be run before deploying the main interception components (see [Core Components](#3)) to ensure connectivity is possible.

## How It Works

### Connectivity Test Process

```mermaid
flowchart TD
    A["Configure Test Parameters"] --> B["Test First IP Address"]
    B --> C{"Connection\nSuccessful?"}
    C -->|"Yes"| D["Report Success\nwith connected IP"]
    C -->|"No"| E["Try Next IP Address"]
    E --> F{"More\nAddresses?"}
    F -->|"Yes"| C
    F -->|"No"| G["Report All\nConnections Failed"]
```

Sources: [utilities/test-ip-connectivity.js:35-68]()

### Configuration

The script requires two main configuration parameters:

1. `IP_ADDRESSES_TO_TEST`: An array of IP addresses to check for connectivity
2. `TARGET_PORT`: The port number on which the proxy is listening

Example configuration:

```javascript
const IP_ADDRESSES_TO_TEST = [
    '192.168.1.100',
    '10.0.2.2',
    '172.17.0.1'
];

const TARGET_PORT = 8080;
```

Sources: [utilities/test-ip-connectivity.js:13-17]()

### Test Implementation Details

The script implements a systematic approach to test each IP address:

1. For each IP address in the list, the script attempts to create a socket connection
2. The first successful connection triggers a success message with the working IP address
3. If all connections fail, a failure message is sent

```mermaid
sequenceDiagram
    participant Frida as "Frida Script"
    participant Socket as "Socket API"
    participant Host as "Host System"
    
    Note over Frida: Load test-ip-connectivity.js
    
    loop For each IP in IP_ADDRESSES_TO_TEST
        Frida->>Socket: "Socket.connect({host: ip, port})"
        Socket->>Host: "Attempt connection"
        
        alt Connection successful
            Host->>Socket: "Connection established"
            Socket->>Frida: "Return socket object"
            Frida->>Frida: "Close socket"
            Frida->>Host: "send({type: 'connected', ip, port})"
            Note over Frida: Exit testing loop
        else Connection failed
            Host->>Socket: "Connection error"
            Socket->>Frida: "Throw exception"
            Frida->>Frida: "Continue to next IP"
        end
    end
    
    opt All connections failed
        Frida->>Host: "send({type: 'connection-failed'})"
    end
```

Sources: [utilities/test-ip-connectivity.js:35-68]()

## Integration with System Workflow

The IP connectivity testing utility is typically used as the first step in deploying the interception system:

```mermaid
flowchart LR
    A["Run IP\nConnectivity Test"] --> B{"Test\nSuccessful?"}
    B -->|"Yes"| C["Configure main\ninterception with\nworking IP"]
    C --> D["Deploy certificate\nunpinning scripts"]
    D --> E["Begin traffic\ninterception"]
    B -->|"No"| F["Troubleshoot\nnetwork connectivity"]
    F --> A
```

Sources: [utilities/test-ip-connectivity.js:1-11]()

## Technical Implementation

The core functionality revolves around the `testAddress` function which attempts to establish a socket connection to each IP address:

```javascript
async function testAddress(ip, port) {
    try {
        const socket = await Socket.connect({ host: ip, port });
        socket.close();
        return true;
    } catch (e) {
        return false;
    }
}
```

When a connection succeeds, the script immediately sends a message indicating success:

```javascript
send({
    type: 'connected',
    ip,
    port: TARGET_PORT
});
```

If all tests complete without a successful connection, it sends a failure message:

```javascript
send({
    type: 'connection-failed'
});
```

Sources: [utilities/test-ip-connectivity.js:35-67]()

## Usage Guidelines

To use the IP connectivity testing utility:

1. Modify the `IP_ADDRESSES_TO_TEST` array to include all potential IP addresses for your proxy
2. Set the `TARGET_PORT` to match your proxy server's listening port
3. Run the script on the target device using Frida
4. Wait for the 'connected' message to identify the working IP address
5. Use the successful IP address to configure your main interception script

The script will throw an error if no IP addresses are provided or if the target port is not set.

## Execution and Output

When executed, the script will send one of two types of messages back to the host system:

| Message Type | Structure | Description |
|--------------|-----------|-------------|
| Success | `{type: 'connected', ip: '192.168.1.100', port: 8080}` | Indicates successful connection to the specified IP and port |
| Failure | `{type: 'connection-failed'}` | Indicates all connection attempts failed |

These messages can be captured by your Frida client code to determine the next steps in your automation flow.

Sources: [utilities/test-ip-connectivity.js:46-67]()

## Summary

The IP Connectivity Testing utility is a crucial component for ensuring that the target device can reach your proxy server before attempting to intercept and redirect traffic. By testing connectivity to multiple potential IP addresses, it helps identify the correct network path to use for your interception proxy, facilitating a smoother setup process for the main traffic interception system.

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)

</details>



This document describes the build and deployment process for the Frida interception and unpinning scripts. The primary purpose is to explain how individual script components are combined into deployable artifacts, the automated CI/CD pipeline in place, and how to manually build the scripts if needed.

For information about the actual configuration of these scripts once built, see [Setup and Configuration](#2).

## Build Process Overview

The frida-interception-and-unpinning project follows a concatenation-based build process. Individual JavaScript modules are combined into a single comprehensive script file that can be directly loaded into Frida. This approach offers several advantages:

- Simplified deployment (only one file needs to be loaded)
- Reduced overhead when loading scripts into Frida
- Preservation of the modular development structure while providing a convenient deployment artifact

```mermaid
flowchart TB
    subgraph "Source Files"
        A["config.js"] --> COMBINED
        B["native-connect-hook.js"] --> COMBINED
        C["android/android-proxy-override.js"] --> COMBINED
        D["android/android-system-certificate-injection.js"] --> COMBINED
        E["android/android-certificate-unpinning.js"] --> COMBINED
        F["android/android-certificate-unpinning-fallback.js"] --> COMBINED
    end
    
    COMBINED["Build Process (Concatenation)"] --> OUTPUT["android-frida-interception-script.js"]
    
    subgraph "Output"
        OUTPUT
    end
```

Sources: [.github/workflows/ci.yml:13-23]()

## CI/CD Pipeline

The project utilizes GitHub Actions to automate the build and deployment process. The pipeline is configured to build the combined script on every push and pull request, ensuring the script can be successfully created with each code change.

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub as "GitHub Repository"
    participant CI as "GitHub Actions"
    participant Releases as "GitHub Releases"
    
    Developer->>GitHub: Push commit or PR
    GitHub->>CI: Trigger CI workflow
    Note over CI: Build combined script
    CI->>CI: Concatenate script files
    CI->>GitHub: Upload artifact
    
    alt Tagged Release (v*)
        Developer->>GitHub: Push tag (v*)
        GitHub->>CI: Trigger CI workflow
        CI->>CI: Build combined script
        CI->>Releases: Publish script to releases
    end
```

The CI workflow performs these key steps:

1. Checkout the repository code
2. Build the combined Android script using a simple concatenation process
3. Upload the resulting script as a build artifact
4. On tagged releases (tags starting with "v"), publish the script to GitHub Releases

Sources: [.github/workflows/ci.yml:1-47]()

## Build Artifact Structure

The build process generates a single JavaScript file that contains all necessary components for intercepting and unpinning mobile traffic. The file structure maintains the original order of the components, which is important for proper execution:

```mermaid
flowchart TD
    subgraph "android-frida-interception-script.js"
        A["Configuration Section"]
        B["Native Connection Hooks"]
        C["Android Proxy Override"]
        D["Android Certificate Injection"]
        E["Android Certificate Unpinning"]
        F["Android Certificate Unpinning Fallbacks"]
        
        A --> B --> C --> D --> E --> F
    end
```

Sources: [.github/workflows/ci.yml:17-23]()

## Manual Build Instructions

If you need to build the script manually, you can follow these steps:

1. Ensure you have the basic Unix tools installed, particularly `paste`
2. Create a build directory if it doesn't exist
3. Concatenate the required files in the correct order

Here's the command sequence to build the Android script manually:

```bash
mkdir -p ./build/

paste -sd'\n' ./config.js \
  ./native-connect-hook.js \
  ./android/android-proxy-override.js \
  ./android/android-system-certificate-injection.js \
  ./android/android-certificate-unpinning.js \
  ./android/android-certificate-unpinning-fallback.js \
  > ./build/android-frida-interception-script.js
```

This command concatenates all the necessary files with newlines between them and outputs the result to the specified file in the build directory.

Sources: [.github/workflows/ci.yml:13-23]()

## Deployment and Usage

After building the script, you need to:

1. Configure the built script by setting the required variables at the top of the file:
   - `CERT_PEM`: Your certificate in PEM format
   - `PROXY_HOST`: The hostname of your proxy server
   - `PROXY_PORT`: The port of your proxy server
   - Other optional configuration parameters as needed

2. Load the script into Frida using one of the following methods:
   - From Frida CLI: `frida -U -l ./build/android-frida-interception-script.js -f [target-app]`
   - From a Frida-based tool like Objection
   - Programmatically through the Frida API

### Release Artifacts

For official releases, pre-built scripts are available in the GitHub Releases section of the repository. These contain the same concatenated content but are versioned according to the release tag. The naming convention for these files is:

`android-frida-interception-script-refs/tags/v{version}.js`

Note that these pre-built scripts still require configuration by setting the `CERT_PEM`, `PROXY_HOST`, and `PROXY_PORT` variables in the file.

Sources: [.github/workflows/ci.yml:31-46]()

## Current Limitations

The current build pipeline only produces a combined script for Android. There is no automated build for iOS scripts or a combined cross-platform script. If iOS support is needed, the respective iOS scripts would need to be manually combined or loaded separately.

| Platform | Automated Build | Release Artifact |
|----------|----------------|--------------------|
| Android  | Yes            | android-frida-interception-script.js |
| iOS      | No             | N/A                |

Sources: [.github/workflows/ci.yml:13-23]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android/android-certificate-unpinning-fallback.js](android/android-certificate-unpinning-fallback.js)
- [config.js](config.js)

</details>



This document covers advanced techniques, customization options, and troubleshooting for the Frida interception and unpinning scripts. It assumes you've already completed the basic setup as described in the [Overview](#1) and [Setup and Configuration](#2) pages.

## Selective Script Usage

While the basic setup demonstrates using all scripts together, you can selectively load specific scripts to achieve targeted functionality based on your requirements.

### Script Dependencies

```mermaid
flowchart TB
    subgraph "Core"
        config["config.js"] --> native_tls["native-tls-hook.js"]
        config --> native_connect["native-connect-hook.js"]
    end
    
    subgraph "Android"
        native_connect --> android_proxy["android-proxy-override.js"]
        config --> android_cert["android-system-certificate-injection.js"]
        config --> android_unpin["android-certificate-unpinning.js"]
        android_unpin --> android_fallback["android-certificate-unpinning-fallback.js"]
    end
    
    subgraph "iOS"
        config --> ios_connect["ios-connect-hook.js"]
        ios_connect --> native_connect
    end
    
    classDef mandatory fill:#f5f5f5,stroke:#333
    class config mandatory
```

Sources: [README.md:61-108](), [config.js:1-199]()

### Common Script Combinations

| Scenario | Recommended Scripts | Notes |
|----------|---------------------|-------|
| Certificate unpinning only | `config.js`, `android-certificate-unpinning.js` | When proxy configuration is handled separately |
| Minimal Android interception | `config.js`, `native-connect-hook.js`, `android-proxy-override.js` | Basic traffic redirection without unpinning |
| iOS interception without BoringSSL | `config.js`, `ios-connect-hook.js`, `native-connect-hook.js` | For apps not using BoringSSL |
| Full Android with selective fallback | All Android scripts except `android-certificate-unpinning-fallback.js` | When auto-patching might cause issues |

Sources: [README.md:74-81]()

## Advanced Configuration Options

The `config.js` file contains several configuration options beyond the basic ones covered in the setup guide.

### Non-HTTP Traffic Exclusion

You can exclude specific ports from being redirected by the native connect hook:

```mermaid
flowchart LR
    A["Mobile App"] --> B{"Port Check"}
    B -->|"Port in IGNORED_NON_HTTP_PORTS"| C["Direct Connection"]
    B -->|"Other ports"| D["Redirected to Proxy"]
    
    style B stroke-width:2px
```

Configure this by adding port numbers to the `IGNORED_NON_HTTP_PORTS` array in `config.js`:

Sources: [config.js:27-33]()

### Dynamic Module Loading

The configuration system includes a sophisticated module loading mechanism that waits for specific libraries to be loaded before applying hooks:

```mermaid
flowchart TD
    subgraph "Module Loading System"
        A["waitForModule()"] --> B{"Module Already Loaded?"}
        B -->|"Yes"| C["Call Callback Immediately"]
        B -->|"No"| D["Register Callback for Later"]
        D --> E["Monitor dlopen() Calls"]
        E --> F{"Target Module Loaded?"}
        F -->|"Yes"| G["Call Registered Callback"]
        F -->|"No"| E
    end
```

Sources: [config.js:154-199]()

## Customizing Certificate Handling

### Certificate Format Conversion

The scripts include utility functions to convert certificates between formats:

```mermaid
flowchart LR
    A["PEM Certificate"] -->|"pemToDer()"| B["DER Binary"]
    C["Base64 String"] -->|"decodeBase64()"| D["Raw Bytes"]
```

These functions are defined in `config.js` and can be reused in your own custom scripts:

Sources: [config.js:80-152]()

## Platform-Specific Advanced Techniques

### Android Fallback Unpinning

For heavily obfuscated Android apps, the fallback unpinning system provides an automatic patching mechanism:

```mermaid
sequenceDiagram
    participant App as "Mobile App"
    participant Fallback as "Fallback Unpinning"
    participant TLS as "TLS Libraries"
    
    App->>TLS: First HTTPS Request
    TLS->>Fallback: Throws SSLPeerUnverifiedException
    Fallback->>Fallback: Identify Throwing Method
    Fallback->>Fallback: Generate Dynamic Patch
    Note over Fallback: Apply patch based on method signature
    App->>TLS: Subsequent HTTPS Requests
    TLS->>App: Success (Bypassed)
```

The fallback system works by:

1. Monitoring for specific TLS-related exceptions
2. Analyzing the stack trace to identify the method causing the exception
3. Dynamically generating and applying a patch based on the method signature

Sources: [android/android-certificate-unpinning-fallback.js:10-42](), [android/android-certificate-unpinning-fallback.js:110-220]()

### Automatic Method Detection

The fallback system can automatically detect and patch:

| Method Type | Detection Technique | Patching Approach |
|-------------|---------------------|-------------------|
| OkHttp certificate check | Error message pattern matching | Return void |
| Appmattus OkHttp interceptor | Argument type analysis | Forward request to chain |
| X509TrustManager implementations | Interface assignment check | Delegate to default trust manager |

Sources: [android/android-certificate-unpinning-fallback.js:42-108](), [android/android-certificate-unpinning-fallback.js:222-234]()

## Troubleshooting Common Issues

### Diagnosing Certificate Problems

If you're encountering certificate-related issues:

1. Enable `DEBUG_MODE` in `config.js` to get detailed logging:
   ```javascript
   const DEBUG_MODE = true;
   ```

2. Look for specific exception patterns in the logs:
   - `SSLPeerUnverifiedException` indicates certificate pinning
   - `CertificateException` suggests general certificate trust issues

3. Monitor the fallback auto-patcher output for unsupported pinning mechanisms:
   ```
   !!! --- Unexpected TLS failure --- !!!
   ```

Sources: [config.js:24-25](), [android/android-certificate-unpinning-fallback.js:113-131]()

### Testing IP Connectivity

Use the included IP connectivity testing utility to verify network connectivity:

```mermaid
flowchart TD
    A["test-ip-connectivity.js"] --> B["Test Multiple IP Addresses"]
    B --> C{"Connection Successful?"}
    C -->|"Yes"| D["Report First Working IP"]
    C -->|"No"| E["Try Next IP"]
    E --> C
```

This is particularly useful when you're not sure which IP address the device should use to reach your proxy server.

Sources: [README.md:138-143]()

## Advanced Hooking Techniques

### Targeting Specific Libraries

For more targeted interception, you can modify the hooks to apply only to specific libraries instead of all TLS connections:

```mermaid
flowchart TB
    subgraph "Selective Hooking"
        A["Identify Target Library"] --> B["Use waitForModule()"]
        B --> C["Apply Specific Hooks"]
        C --> D["Monitor for Success/Failure"]
    end
```

By using the `waitForModule` function, you can ensure hooks are only applied when the target library is loaded:

Sources: [config.js:154-172]()

### Custom Certificate Verification

To implement custom certificate verification rules rather than simply bypassing all checks:

1. Create a custom X509TrustManager implementation
2. Apply selective verification logic
3. Use it in hooks instead of the default trust-all implementation

This allows for more granular control over which certificates are accepted.

Sources: [android/android-certificate-unpinning-fallback.js:175-197]()

## Security Considerations

When using these scripts, be aware of the security implications:

1. **Scope control**: Consider using selective script loading to minimize the security impact
2. **Temporary privileges**: Apply hooks only when needed and remove them afterwards
3. **Data sensitivity**: Be cautious with the intercepted data, as it may contain sensitive information

## Known Limitations

- The fallback unpinning system requires at least one initial request failure before applying patches
- Some heavily obfuscated apps may require manual analysis and custom hooks
- Network Framework interception on iOS may not capture all traffic types
- The scripts primarily target HTTPS traffic; other encrypted protocols may require additional hooks

Sources: [android/android-certificate-unpinning-fallback.js:16-19](), [README.md:16-18]()