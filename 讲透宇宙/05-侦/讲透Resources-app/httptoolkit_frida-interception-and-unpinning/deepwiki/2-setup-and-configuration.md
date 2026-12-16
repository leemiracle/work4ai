<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 2 Setup and Configuration · fetched 2026-11-16 -->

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

