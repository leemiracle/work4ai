<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 5 iOS Implementation · fetched 2026-11-16 -->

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

