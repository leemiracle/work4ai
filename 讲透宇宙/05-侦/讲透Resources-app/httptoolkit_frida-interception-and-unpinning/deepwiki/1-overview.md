<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 1 Overview · fetched 2026-11-16 -->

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

